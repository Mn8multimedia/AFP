"""Versioned Savia review rules. Only explicit product presentation fields can vary."""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

from .providers import AssetError


def load_brand():
    raw = Path(__file__).with_name("savia.json").read_bytes()
    kit = json.loads(raw)
    kit["sha256"] = hashlib.sha256(raw).hexdigest()
    for family in kit["families"].values():
        if set(family) != {"name", "accent", "setting", "motion", "labels"}:
            raise AssetError("Unexpected family field. Global rules cannot be overridden.")
    return kit


def check(kit, text, proposed=False):
    terms = kit["global"]["evidence"]
    if proposed:
        terms = terms + kit["proposal"]["additionalEvidence"]
    normalized = re.sub(r"[\s‐‑–—-]+", " ", unicodedata.normalize("NFKC", text).casefold())
    hits = []
    for term in terms:
        phrase = re.escape(term.replace("-", " "))
        if re.search(r"(?<!\w)" + phrase + r"(?!\w)", normalized):
            hits.append(f"Evidence needed for “{term}”. Remove the claim or document its support.")
    return hits


def preflight(kit, campaign, locales):
    for locale in locales:
        if locale not in campaign.message or locale not in ("en", "es-MX"):
            raise AssetError(f"No supported render copy for {locale}")
        for p in campaign.products:
            if p.id not in kit["families"]:
                raise AssetError(f"Missing Savia family for {p.id}")
            label = kit["families"][p.id]["labels"].get(locale, p.name)
            issues = check(kit, label + " " + campaign.message[locale])
            if issues:
                raise AssetError(f"{p.id} · {locale} · " + " ".join(issues))

def recheck(manifest, kit):
    """Evaluate recorded copy against another kit without mutating the snapshot."""
    snapshot = json.loads(manifest.read_text(encoding="utf8"))
    results = []
    for row in snapshot["items"]:
        issues = check(kit, row["name"] + " " + row["message"])
        if row["product"] not in kit["families"]:
            issues.append("Missing product family. Map the product before approval.")
        results.append({"product": row["product"], "slot": row["slot"],
                        "locale": row.get("locale", "en"), "issues": issues})
    return {"campaign": snapshot["brief"]["campaign_id"],
            "originalKit": (snapshot.get("brand") or {}).get("sha256"),
            "checkedKit": kit["sha256"], "version": kit["version"],
            "checked": len(results), "flagged": sum(bool(r["issues"]) for r in results),
            "scope": "Listed terms and family membership only", "results": results}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Check saved copy against the current Savia kit")
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(recheck(args.manifest, load_brand()), ensure_ascii=False, indent=2))
