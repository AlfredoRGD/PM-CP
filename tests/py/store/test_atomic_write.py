"""REQ-STO-002: saving never leaves a partial file at the target path."""

import os
from pathlib import Path

import pytest
from adopm_store.write import write_atomic


def test_REQ_STO_002_a_save_writes_the_content(tmp_path: Path) -> None:
    target = tmp_path / "cs-level.yaml"
    write_atomic(target, "id: a\n")
    assert target.read_text() == "id: a\n"
    assert list(tmp_path.iterdir()) == [target]


def test_REQ_STO_002_a_cut_before_the_rename_keeps_the_previous_content(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "cs-level.yaml"
    target.write_text("old\n")

    def cut(*_args: object) -> None:
        raise OSError("cut")

    monkeypatch.setattr(os, "replace", cut)
    with pytest.raises(OSError):
        write_atomic(target, "new\n")
    assert target.read_text() == "old\n"
    assert list(tmp_path.iterdir()) == [target]


def test_REQ_STO_002_a_cut_on_a_new_file_leaves_no_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def cut(*_args: object) -> None:
        raise OSError("cut")

    monkeypatch.setattr(os, "replace", cut)
    with pytest.raises(OSError):
        write_atomic(tmp_path / "new.yaml", "x\n")
    assert list(tmp_path.iterdir()) == []
