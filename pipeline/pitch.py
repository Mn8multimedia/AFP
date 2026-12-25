"""Build the local V1 showcase without copying private intake records."""
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from .arena import build, digest
from .assets import contained
from .brand import load_brand, recheck
from .providers import AssetError, OpenAIImages

SLOTS = "1x1 9x16 16x9 4x5 reels google linkedin 3x1".split()


def publish_local(root, run):
    manifest = run / "manifest.json"
    data = json.loads(manifest.read_text(encoding="utf8"))
    kit = load_brand()
    audit = recheck(manifest, kit)
    if audit["flagged"] or audit["originalKit"] != kit["sha256"]:
        raise AssetError("Check brand rules before preparing the pitch")
    folder = contained(root, "frontend/public/pitch")
    folder.mkdir(exist_ok=True, parents=True)
    expected = {(p, s, lang) for p in kit["families"] for s in SLOTS for lang in ("en", "es-MX")}
    cards = []
    for row in data["items"]:
        key = row["product"], row["slot"], row["locale"]
        if key not in expected or row["brandHash"] != kit["sha256"]:
            raise AssetError("Unexpected placement or policy")
        expected.remove(key)
        card = {k: row[k] for k in ("product", "slot", "locale", "placement", "w", "h",
                                      "aspect_ratio", "contrast", "message", "name", "review", "source")}
        for fmt in ("png", "webp"):
            blob = contained(run, "/".join((*key, "art." + fmt))).read_bytes()
            sha = digest(blob)
            if sha != row["files"][fmt]["sha256"] or len(blob) != row["files"][fmt]["bytes"]:
                raise AssetError("Derivative changed")
            card[fmt] = {"bytes": len(blob), "sha256": sha}
            path = contained(folder, sha + "." + fmt)
            if not path.exists():
                with path.open("xb") as stream:
                    stream.write(blob)
            if digest(path.read_bytes()) != sha:
                raise AssetError("Invalid pitch copy")
        cards.append(card)
    if expected:
        raise AssetError("Incomplete pitch")
    payload = dict(cards=cards, campaign=audit["campaign"], version=kit["version"],
                   policy=kit["sha256"], built=data["built"], rules=kit["global"],
                   families=kit["families"])
    with NamedTemporaryFile(dir=folder, delete=False) as tmp:
        tmp.write(json.dumps(payload).encode())
    Path(tmp.name).replace(folder / "index.json")


if __name__ == "__main__":
    root = Path.cwd()
    run = build(root, root / "briefs/collection.yaml", SLOTS,
                OpenAIImages(model="gpt-image-2", allow_paid=False), savia=True)
    publish_local(root, run)
    print(run)
