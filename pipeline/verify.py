"""Check locally produced Studio ZIPs. Digests establish integrity, not publisher trust."""
import argparse
import hashlib
import json
import re
from pathlib import Path, PureWindowsPath
from zipfile import ZipFile, BadZipFile


def verify(archive: Path, destination: Path | None = None):
    with ZipFile(archive) as z:
        names = z.namelist()
        if (len(names) > 256 or len(set(n.lower() for n in names)) != len(names)
                or sum(f.file_size for f in z.infolist()) > 1024**3):
            raise ValueError("Duplicate or oversized archive.")
        for name in names:
            if any(not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", part)
                   or part.endswith(".") or PureWindowsPath(part).is_reserved()
                   for part in name.split("/")):
                raise ValueError("Unsafe entry name.")
        if z.getinfo("manifest.json").file_size > 4_000_000:
            raise ValueError("Oversized manifest.")
        manifest = json.loads(z.read("manifest.json"))
        files = manifest["files"]
        expected = {f["path"] for f in files}
        if (len(files)+1 != len(names) or expected | {"manifest.json"} != set(names)
                or not {"website/index.html", "presentations/deck.html",
                        "reports/assets.json", "reports/delivery.json"} <= expected):
            raise ValueError("Archive inventory mismatch.")
        for item in files:
            raw = z.read(item["path"])
            if len(raw) != item["bytes"] or hashlib.sha256(raw).hexdigest() != item["sha256"]:
                raise ValueError("Digest or length mismatch.")
        if destination:
            destination.mkdir(exist_ok=False)
            for name in names:
                target = destination / name
                target.parent.mkdir(exist_ok=True, parents=True)
                raw = z.read(name)
                with target.open("xb") as out:
                    out.write(raw)
                if target.read_bytes() != raw:
                    raise ValueError("Disk readback mismatch.")
        return manifest["id"], len(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--extract", type=Path, help="New directory in a trusted folder")
    args = parser.parse_args()
    try:
        release, count = verify(args.archive, args.extract)
    except (ValueError, KeyError, TypeError, OSError, BadZipFile) as exc:
        parser.error(f"Verification failed: {exc}")
    print(f"Verified {release} ({count} files)")


if __name__ == "__main__":
    main()
