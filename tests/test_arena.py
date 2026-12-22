import json
from pathlib import Path

import pytest
from PIL import Image

from pipeline.arena import build, derivatives, receive, SLOTS, contrast
from pipeline.providers import AssetError, Mock, OpenAIImages

BRIEF = Path(__file__).resolve().parents[1] / "briefs/example.yaml"


def test_preflight_no_spend(tmp_path):
    api = OpenAIImages()
    jobs = build(tmp_path, BRIEF, ["1x1", "9x16", "16x9"], api, plan=True)
    assert len(jobs) == 6
    assert len({j["request"]["size"] for j in jobs}) == 3
    with pytest.raises(AssetError, match="Missing art"):
        build(tmp_path, BRIEF, ["1x1"], api)
    assert not (tmp_path / "outputs").exists()


def test_native_and_supplied(tmp_path):
    native = tmp_path / "image.png"
    Image.new("RGB", (90, 160), "green").save(native)
    prompt = tmp_path / "prompt.txt"
    prompt.write_text("synthetic receipt test")
    supplied = tmp_path / "assets/bamboo_toothbrush/hero.png"
    supplied.parent.mkdir(parents=True)
    supplied.write_bytes(native.read_bytes())
    args = ["citrus_cleaner", "9x16", native, prompt]
    for receipt in [args, None]:
        result = build(tmp_path, BRIEF, ["9x16"], OpenAIImages(), receive_args=receipt)
        data = json.loads((result/"manifest.json").read_text(encoding="utf8"))
        assert data["api"]["attempts"] == 0
        assert [r["source"] for r in data["items"]] == ["native reuse", "existing"]
        assert data["items"][0]["prompt"] == prompt.read_text()
        assert (result/"citrus_cleaner/9x16/master.png").read_bytes() == native.read_bytes()
        assert all(r["boxes"] and r["contrast"] >= 4.5 for r in data["items"])
    with pytest.raises(AssetError):
        receive(tmp_path, native, "wrong aspect", "16x9")


def test_variant_cached(tmp_path):
    for expected in ["generated", "cache"]:
        run = build(tmp_path, BRIEF, ["16x9"], Mock(), variant="new light", product="citrus_cleaner")
        row = json.loads((run/"manifest.json").read_text(encoding="utf8"))["items"][0]
        assert row["source"] == expected and row["evidence"] == "SYNTHETIC"
        assert row["width"] == 1536 and row["height"] == 1024
        assert row["prompt"].endswith("new light")


def test_transparent_delivery(tmp_path):
    image = Image.new("RGBA", (100,100), (20,40,60,120))
    files = derivatives(image, tmp_path)
    assert set(files) == {"png","avif","webp"}
    assert files["png"]["rgb_rmse"] == 0
