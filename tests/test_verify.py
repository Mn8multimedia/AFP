import hashlib
import json
from zipfile import ZipFile

import pytest

from pipeline.verify import verify


def package(root, extra="social/p.png", damaged=False):
    path = root / "campaign.zip"
    rows = []
    with ZipFile(path, "w") as z:
        for name in ["website/index.html", "presentations/deck.html",
                     "reports/assets.json", "reports/delivery.json", extra]:
            z.writestr(name, b"y" if damaged else b"x")
            rows.append(dict(path=name, bytes=1, sha256=hashlib.sha256(b"x").hexdigest()))
        z.writestr("manifest.json", json.dumps(dict(id="test", files=rows)))
    return path


def test_readback_and_no_overwrite(tmp_path):
    target = tmp_path / "opened"
    path = package(tmp_path)
    assert verify(path, target) == ("test", 6)
    with pytest.raises(FileExistsError):
        verify(path, target)


@pytest.mark.parametrize("extra", ["../evil", "/absolute", "X:/test", "nul.txt",
                                    "website/INDEX.HTML", "a\\b"])
def test_bad_path(tmp_path, extra):
    with pytest.raises(ValueError):
        verify(package(tmp_path, extra))


def test_damage(tmp_path):
    with pytest.raises(ValueError, match="Digest"):
        verify(package(tmp_path, damaged=True))
