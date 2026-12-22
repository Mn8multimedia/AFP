import json
from pathlib import Path

import pytest
from PIL import Image

from pipeline.assets import resolve
from pipeline.compose import FORMATS, AssetError, export, render
from pipeline.providers import Mock
from pipeline.schema import load_brief


def test_bilingual_exports(tmp_path):
    brief = load_brief(Path(__file__).parents[1] / "briefs/studio.yaml")
    run = resolve(brief, Mock(), tmp_path)
    folder = tmp_path / export(brief, run, tmp_path)
    saved = json.loads((folder / "manifest.json").read_text("utf-8"))
    assert len(saved["assets"]) == 2
    page = (folder / "index.html").read_text("utf-8")
    assert page.count("<article>") == 12
    for asset in saved["assets"]:
        for row in asset["outputs"]:
            assert row["aspect_ratio"] == row["ratio"].replace("x", ":")
            assert f'src="{row["file"]}"' in page
            assert f'<strong>{row["aspect_ratio"]}</strong>' in page
    for item in saved["assets"]:
        assert item["evidence"] == "SYNTHETIC"
        assert len(item["outputs"]) == 6
        for ratio, size in FORMATS.items():
            files = [folder / item["product"] / ratio / f"{lang}.png" for lang in brief.message]
            assert len(files) == 2 and files[0].read_bytes() != files[1].read_bytes()
            for file in files:
                with Image.open(file) as image:
                    assert image.size == size
                    image.verify()


def test_oversize_copy_fails():
    with pytest.raises(AssetError, match="does not fit"):
        render(Image.new("RGB", (64, 64)), FORMATS["1x1"], "W"*300, "test")


def test_collection_labels(tmp_path):
    brief = load_brief(Path(__file__).parents[1] / "briefs/collection.yaml")
    folder = tmp_path / export(brief, resolve(brief, Mock(), tmp_path), tmp_path)
    assets = json.loads((folder / "manifest.json").read_text("utf-8"))["assets"]
    assert len(assets) == 3
    for asset in assets:
        labels = {out["locale"]: out["label"] for out in asset["outputs"]}
        assert labels["en"] != labels["es-MX"]
        if asset["product"] == "hibiscus_wash":
            assert labels["es-MX"] == "Gel de baño de hibisco"
