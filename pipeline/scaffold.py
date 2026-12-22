"""Create an empty customer-owned workspace without changing existing projects."""
import argparse
from pathlib import Path

from .assets import contained
from .schema import safe_id

FOLDERS = ("brief", "inputs/products", "inputs/logos", "inputs/references",
           "inputs/brand", "generated/images", "generated/models", "generated/motion",
           "design/tokens", "design/approved", "outputs/social", "outputs/web",
           "outputs/experiences", "outputs/presentations", "profiles", "reports",
           "decisions", "handoffs", "releases")


def create(root: Path, project: str):
    folder = contained(root.resolve(), "projects/" + safe_id(project))
    folder.mkdir(parents=True, exist_ok=False)
    for name in FOLDERS:
        (folder / name).mkdir(parents=True, exist_ok=True)
    (folder / "decisions" / "status.md").write_text(
        "# " + project + "\n\nAccepted revision pending. Rights and legal review pending.\n"
        "Record date, owner, assigned work, scope, source evidence, decision, "
        "test outcome, limitations, next action and recovery reference.\n", encoding="utf8")
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("project", type=safe_id)
    print(create(Path.cwd(), parser.parse_args().project))
