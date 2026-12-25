"""Build the bundled offline examples with the active Python environment."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio", action="store_true", help="also rebuild the Studio snapshots and frontend")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    npm = shutil.which("npm") if args.studio else None
    if args.studio and not npm:
        parser.error("Studio requires Node and npm. See docs/wiki/setup.md.")
    if args.studio and not (root / "frontend/node_modules").is_dir():
        parser.error("Run npm ci in frontend first. See docs/wiki/setup.md.")

    def run(*command, cwd=root):
        subprocess.run(command, cwd=cwd, check=True)

    run(sys.executable, "-m", "pipeline", "briefs/collection.yaml", "--resolve", "mock", "--export", "outputs")
    print(root / "outputs/spring_refresh_2027/index.html", flush=True)
    if args.studio:
        for module in ("pipeline.demo", "pipeline.pitch"):
            run(sys.executable, "-m", module)
        run(npm, "run", "build", cwd=root / "frontend")
        print("From frontend run npm run preview -- --host 127.0.0.1 --port 5267 --strictPort")


if __name__ == "__main__":
    main()
