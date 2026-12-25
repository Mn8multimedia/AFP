import json
from pathlib import Path

import pytest
from PIL import Image

from pipeline.arena import build
from pipeline.brand import check, load_brand
from pipeline.providers import AssetError, OpenAIImages

STUDIO = Path(__file__).resolve().parents[1] / "briefs/studio.yaml"


def test_claim_change_and_spanish():
    kit = load_brand()
    assert not check(kit, "Biodegradable care.")
    assert check(kit, "Biodegradable care.", True)
    assert check(kit, "SIN PLÁSTICO")
    assert check(kit, "Non‑toxic")
    assert not check(kit, "Fresh starts, every day.")


def test_preflight_blocks_before_spending(tmp_path):
    brief = tmp_path / "brief.yaml"
    brief.write_text(STUDIO.read_text(encoding="utf8").replace("Un nuevo comienzo", "Sin plástico"), encoding="utf8")
    with pytest.raises(AssetError, match="es-MX.*Evidence"):
        build(tmp_path, brief, ["1x1"], OpenAIImages(), savia=True)
    assert not (tmp_path / "outputs").exists()


def test_family_and_locale_isolation(tmp_path):
    for pid in ("citrus_cleaner", "bamboo_toothbrush"):
        src = tmp_path / "assets" / pid / "sample.webp"
        src.parent.mkdir(parents=True)
        Image.new("RGB", (50,50), "green").save(src)
    run = build(tmp_path, STUDIO, ["1x1"], OpenAIImages(), savia=True)
    snap = json.loads((run / "manifest.json").read_text(encoding="utf8"))
    assert len(snap["items"]) == 4 and snap["api"]["attempts"] == 0
    assert len({r["brandHash"] for r in snap["items"]}) == 1
    assert len({r["files"]["png"]["sha256"] for r in snap["items"]}) == 4
    for row in snap["items"]:
        assert (run/row["product"]/row["slot"]/row["locale"]/"art.png").is_file()
        assert row["message"] == snap["brief"]["message"][row["locale"]]
        assert row["contrast"] > 4.5 and len(row["boxes"]) == 4


def test_policy_recheck_without_regeneration(tmp_path):
    from pipeline.brand import recheck
    path = tmp_path / "manifest.json"
    original = json.dumps({"brief": {"campaign_id": "test"}, "items": [
        {"name": "Cleaner", "message": "Biodegradable care.", "product": "citrus_cleaner",
         "slot": "1x1", "locale": "en"}]})
    path.write_text(original, encoding="utf8")
    kit = load_brand()
    assert recheck(path, kit)["flagged"] == 0
    kit["global"]["evidence"] += kit["proposal"]["additionalEvidence"]
    assert recheck(path, kit)["flagged"] == 1
    assert path.read_text(encoding="utf8") == original


def test_google_uses_wide_savia_sources(tmp_path):
    images = tmp_path / "frontend/public/immersive"
    images.mkdir(parents=True)
    for name in ("citrus", "patio"):
        Image.new("RGB", (320, 180), "green").save(images / f"{name}.webp")
    run = build(tmp_path, STUDIO, ["google"], OpenAIImages(), savia=True)
    rows = json.loads((run / "manifest.json").read_text(encoding="utf8"))["items"]
    assert len(rows) == 4
    for row in rows:
        assert row["origin"] == "Savia landscape" and not row["boxes"]
        assert (row["w"], row["h"]) == (1200, 628)
    Image.new("RGB", (320, 320)).save(images / "citrus.webp")
    with pytest.raises(AssetError, match="landscape proportions"):
        build(tmp_path, STUDIO, ["google"], OpenAIImages(), savia=True)
