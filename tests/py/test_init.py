"""REQ-PY-011 / REQ-PY-012: `adopm init` makes a valid folder and never touches a used one."""

from pathlib import Path

import pytest
from adopm_store.cli import main
from adopm_store.validate import validate_file

FOLDERS = ["tenants", "projects", "plans", "audit"]
FILES = ["fieldmap.yaml", "pending.yaml"]


def snapshot(folder: Path) -> dict[str, str]:
    return {str(p.relative_to(folder)): p.read_text() for p in folder.rglob("*") if p.is_file()}


def test_REQ_PY_011_init_creates_the_folders_and_valid_files(tmp_path: Path) -> None:
    target = tmp_path / "work"
    assert main(["init", str(target)]) == 0
    assert all((target / name).is_dir() for name in FOLDERS)
    for name in FILES:
        assert validate_file(target / name) == []


def test_REQ_PY_011_init_accepts_an_empty_existing_folder(tmp_path: Path) -> None:
    assert main(["init", str(tmp_path)]) == 0
    assert all((tmp_path / name).exists() for name in FILES)


def test_REQ_PY_012_init_leaves_a_used_folder_untouched(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "mine.txt").write_text("keep")
    before = snapshot(tmp_path)
    assert main(["init", str(tmp_path)]) != 0
    assert snapshot(tmp_path) == before
    assert not any((tmp_path / name).exists() for name in FOLDERS)
    assert "no está vacía" in capsys.readouterr().err
