import base64
import json
import os
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import httpx
import pytest
from PIL import Image

from pipeline.assets import resolve
from pipeline.providers import Mock, OpenAIImages
from pipeline.schema import load_brief

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def campaign():
    return load_brief(ROOT / "briefs/example.yaml")


def picture(size=1024, color="blue"):
    stream = BytesIO()
    Image.new("RGB", (size, size), color).save(stream, "PNG")
    return stream.getvalue()


@pytest.fixture
def master(tmp_path, campaign):
    file = tmp_path / "assets" / campaign.products[0].id / "hero.png"
    file.parent.mkdir(parents=True)
    file.write_bytes(picture(35))
    return file


def test_reuse_and_cache(tmp_path, campaign, master):
    original = master.read_bytes()
    first = resolve(campaign, Mock(), tmp_path)
    supplied, created = first["assets"]
    assert supplied["source"] == "existing" and supplied["width"] == 35
    assert created["source"] == "generated" and created["evidence"] == "SYNTHETIC"
    assert first["metrics"]["attempts"] == first["metrics"]["cache_misses"] == 1
    second = resolve(campaign, Mock(), tmp_path)
    assert second["metrics"]["attempts"] == 0
    assert second["metrics"]["cache_hits"] == second["metrics"]["reused"] == 1
    cached = second["assets"][1]
    assert cached["source"] == "cache" and cached["origin"] == "mock"
    assert cached["sha256"] == created["sha256"]
    assert cached["bytes"] == (tmp_path / cached["path"]).stat().st_size
    assert master.read_bytes() == original


def test_explicit_overrides_cache(tmp_path, campaign, master):
    resolve(campaign, Mock(), tmp_path)
    campaign.products[1].asset = master.relative_to(tmp_path / "assets").as_posix()
    report = resolve(campaign, OpenAIImages(), tmp_path)
    assert report["metrics"]["reused"] == 2


@pytest.mark.parametrize("locks", [1, 10])
def test_cache_lock_never_repeats_generation(tmp_path, campaign, monkeypatch, locks):
    rename = Path.rename
    calls = 0

    def locked(path, destination):
        nonlocal calls
        calls += 1
        if calls <= locks:
            error = PermissionError()
            error.winerror = 5
            raise error
        return rename(path, destination)

    monkeypatch.setattr(Path, "rename", locked)
    metrics = resolve(campaign, Mock(), tmp_path)["metrics"]
    if locks == 1:
        assert calls == 3
        assert metrics["generated"] == metrics["attempts"] == 2
        assert resolve(campaign, Mock(), tmp_path)["metrics"]["cache_hits"] == 2
    else:
        assert calls == 4
        assert metrics["attempts"] == metrics["failures"] == 1
        assert not list((tmp_path / ".cache").iterdir())


def test_deterministic(tmp_path, campaign):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    assert resolve(campaign, Mock(), a)["assets"] == resolve(campaign, Mock(), b)["assets"]


def test_cache_settings(tmp_path, campaign, master):
    def key(provider, quality="low"):
        return resolve(campaign, provider, tmp_path, quality)["assets"][1]["cache_key"]

    other = Mock()
    other.model = "v2"
    keys = {key(Mock()), key(Mock(), "high"), key(other), key(OpenAIImages())}
    campaign.products[1].visual_style = "midnight"
    keys.add(key(Mock()))
    assert len(keys) == 5


@pytest.mark.parametrize("bad", ["../outside", r"..\outside", "/absolute", "C:/foo"])
def test_traversal_after_validation(tmp_path, campaign, bad):
    campaign.products[1].asset = bad
    result = resolve(campaign, Mock(), tmp_path)
    assert result["metrics"]["failures"] == 1 and result["metrics"]["attempts"] == 0


@pytest.mark.parametrize("name", ["assets", ".cache"])
def test_link_escape(tmp_path, campaign, name):
    outside = tmp_path / "outside"
    outside.mkdir()
    root = tmp_path / "project"
    root.mkdir()
    link = root / name
    try:
        link.symlink_to(outside, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        subprocess.run(["cmd.exe", "/c", "mklink", "/J", str(link), str(outside)], check=True)
    result = resolve(campaign, Mock(), root)
    assert result["metrics"]["failures"] == 1 and result["metrics"]["attempts"] == 0
    assert not list(outside.iterdir())


def test_invalid_input_not_regenerated(tmp_path, campaign, master):
    master.write_bytes(b"bad")
    result = resolve(campaign, Mock(), tmp_path)
    assert result["metrics"]["failures"] == 1 and result["metrics"]["attempts"] == 0


def test_corrupt_cache(tmp_path, campaign, master):
    row = resolve(campaign, Mock(), tmp_path)["assets"][1]
    (tmp_path / row["path"]).write_bytes(picture(color="red"))
    result = resolve(campaign, Mock(), tmp_path)
    assert "integrity" in result["assets"][1]["error"]
    assert result["metrics"]["attempts"] == 0


def test_no_consent_or_key(tmp_path, campaign, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    for approved, message in [(False, "disabled"), (True, "OPENAI_API_KEY")]:
        report = resolve(campaign, OpenAIImages(allow_paid=approved), tmp_path)
        assert message in report["assets"][0]["error"]
        assert report["metrics"]["attempts"] == 0


@pytest.mark.parametrize("status", [200, 401, 429, 500, "timeout", "malformed"])
def test_openai_transport(tmp_path, campaign, master, monkeypatch, status):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-secret")
    monkeypatch.setattr("pipeline.providers.time.sleep", lambda _: None)
    calls = []

    def intercept(request):
        calls.append(request)
        assert str(request.url) == "https://api.openai.com/v1/images/generations"
        assert request.headers["Authorization"] == "Bearer offline-secret"
        payload = json.loads(request.content)
        assert payload["n"] == 1 and payload["size"] == "1024x1024"
        assert payload["model"] == "gpt-image-1.5"
        if status == "timeout":
            raise httpx.ReadTimeout("offline-secret")
        if status == "malformed":
            return httpx.Response(200, json={"data": []})
        if status == 200 and len(calls) > 1:
            encoded = base64.b64encode(picture()).decode()
            return httpx.Response(200, json={"data": [{"b64_json": encoded}]})
        return httpx.Response(429 if status == 200 else status, text="offline-secret")

    provider = OpenAIImages(allow_paid=True, transport=httpx.MockTransport(intercept))
    result = resolve(campaign, provider, tmp_path)
    stats = result["metrics"]
    assert "offline-secret" not in json.dumps(result)
    assert stats["attempts"] == len(calls) == (2 if status in (429, 200) else 1)
    assert stats["retries"] == len(calls) - 1
    assert stats["failed_attempts"] == len(calls) - int(status == 200)
    assert stats["failures"] == int(status != 200)
    row = result["assets"][1]
    assert row["provider"] == "openai"
    if status == 200:
        assert row["source"] == "generated"
        assert row["evidence"] == "SYNTHETIC"
        assert resolve(campaign, OpenAIImages(), tmp_path)["metrics"]["cache_hits"] == 0
        assert resolve(campaign, provider, tmp_path)["metrics"]["cache_hits"] == 1
    else:
        assert "source" not in row and not list((tmp_path / ".cache").iterdir())


def test_cli_cache(tmp_path):
    cmd = [sys.executable, "-m", "pipeline", str(ROOT / "briefs/example.yaml"), "--resolve", "mock"]
    for expected in (2, 0):
        output = subprocess.check_output(cmd, cwd=tmp_path, env={**os.environ, "PYTHONPATH": str(ROOT)})
        assert json.loads(output)["metrics"]["attempts"] == expected


def test_missing_reference_preserves_default(tmp_path, campaign, master):
    campaign.products[0].asset = "missing.png"
    assert resolve(campaign, Mock(), tmp_path)["metrics"]["reused"] == 1


def test_linked_file(tmp_path, campaign, master):
    target = tmp_path / "elsewhere.png"
    target.write_bytes(master.read_bytes())
    link = tmp_path / "assets" / "linked.png"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("File symlinks require OS support")
    campaign.products[1].asset = "linked.png"
    result = resolve(campaign, Mock(), tmp_path)
    assert result["metrics"]["failures"] == 1
    assert result["metrics"]["attempts"] == 0


def test_openai_cli_safe_default(tmp_path):
    cmd = [sys.executable, "-m", "pipeline", str(ROOT / "briefs/example.yaml"),
           "--resolve", "openai"]
    env = {**os.environ, "PYTHONPATH": str(ROOT), "OPENAI_API_KEY": "offline-secret"}
    result = subprocess.run(cmd, cwd=tmp_path, env=env, capture_output=True, text=True)
    assert result.returncode == 1
    assert json.loads(result.stdout)["metrics"]["attempts"] == 0
    assert "offline-secret" not in result.stdout + result.stderr
