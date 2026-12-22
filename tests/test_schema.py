import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from pipeline.schema import Campaign, load_brief

EXAMPLE = Path(__file__).resolve().parents[1] / "briefs" / "example.yaml"


@pytest.fixture
def data():
    return yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))


def test_example():
    assert len(load_brief(EXAMPLE).products) == 2


def test_localized_copy_and_asset(data):
    data["message"]["es-MX"] = "Cada día, un nuevo comienzo."
    data["products"][0]["asset"] = "cleaner/hero.png"
    assert Campaign.model_validate(data).message["es-MX"].startswith("Cada")


def test_one_product(data):
    data["products"].pop()
    with pytest.raises(ValidationError, match="at least 2"):
        Campaign.model_validate(data)


def test_duplicate(data):
    data["products"][1]["id"] = data["products"][0]["id"]
    with pytest.raises(ValidationError, match="duplicate product ID"):
        Campaign.model_validate(data)


def test_missing_message(data):
    del data["message"]
    with pytest.raises(ValidationError, match="message"):
        Campaign.model_validate(data)


def test_blank(data):
    data["message"]["en"] = " "
    data["products"][0]["description"] = ""
    with pytest.raises(ValidationError) as caught:
        Campaign.model_validate(data)
    assert caught.value.error_count() == 2


@pytest.mark.parametrize("bad", ["../escape", r"C:\temp", "a/b", "con", "..", "A"])
@pytest.mark.parametrize("field", ["campaign_id", "id"])
def test_unsafe_id(data, field, bad):
    target = data if field == "campaign_id" else data["products"][0]
    target[field] = bad
    with pytest.raises(ValidationError, match=field):
        Campaign.model_validate(data)


@pytest.mark.parametrize("asset", ["../file", "/absolute", r"..\hero.png", "C:/a", "nul.png"])
def test_unsafe_asset(data, asset):
    data["products"][0]["asset"] = asset
    with pytest.raises(ValidationError, match="relative asset"):
        Campaign.model_validate(data)


def run_cli(path):
    return subprocess.run([sys.executable, "-m", "pipeline", str(path)],
                          capture_output=True, text=True, cwd=EXAMPLE.parents[1])


def test_cli_valid():
    result = run_cli(EXAMPLE)
    assert result.returncode == 0
    assert "2 products" in result.stdout


@pytest.mark.parametrize(("source", "expected"), [("products: [", "Invalid YAML"), ("{}", "message")])
def test_cli_invalid(tmp_path, source, expected):
    path = tmp_path / "bad.yaml"
    path.write_text(source, encoding="utf-8")
    result = run_cli(path)
    assert result.returncode == 2
    assert expected in result.stderr
    assert "Traceback" not in result.stderr
