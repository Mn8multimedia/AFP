"""Build the local presentation and a separate, isolated missing-asset example."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .assets import contained, resolve
from .compose import export
from .providers import Mock
from .schema import load_brief


def main():
    root = Path.cwd()
    brief = load_brief(root / "briefs/collection.yaml")
    report = resolve(brief, Mock(), root)
    if report["metrics"]["reused"] != len(brief.products):
        raise SystemExit("Restore all supplied studio masters before exporting the demo.")
    export(brief, report, root, hub=True)
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        cold = resolve(brief, Mock(), scratch)
        warm = resolve(brief, Mock(), scratch)
        sample = cold["assets"][0]
        for name, data in [
            ("synthetic.png", (scratch / sample["path"]).read_bytes()),
            ("fixture.json", json.dumps({"cold": cold, "warm": warm}, indent=2).encode()),
        ]:
            path = contained(root, "frontend/public/run/" + name)
            if path.exists() and path.stat().st_nlink > 1:
                raise SystemExit("Refusing to replace a hard-linked fixture.")
            path.write_bytes(data)
    print("Saved supplied campaign and separate SYNTHETIC cold/warm runs.")


if __name__ == "__main__":
    main()
