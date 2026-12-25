import pytest

from pipeline.scaffold import create


def test_scaffold(tmp_path):
    folder = create(tmp_path, "fresh")
    assert (folder / "decisions/status.md").is_file()
    assert (folder / "inputs/products").is_dir()
    assert (folder / "releases").is_dir()
    with pytest.raises(FileExistsError):
        create(tmp_path, "fresh")
    with pytest.raises(ValueError):
        create(tmp_path, "../outside")
