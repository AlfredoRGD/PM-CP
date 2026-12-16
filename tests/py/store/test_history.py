"""REQ-STO-003: each configuration save is one git commit with date and reason."""

import subprocess
from datetime import date
from pathlib import Path

from adopm_store.history import commit_save


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return result.stdout


def test_REQ_STO_003_two_saves_produce_two_commits_with_date_and_reason(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q")
    (tmp_path / "projects.yaml").write_text("a: 1\n")
    commit_save(tmp_path, reason="alta de proyecto", day=date(2026, 12, 16))
    (tmp_path / "projects.yaml").write_text("a: 2\n")
    commit_save(tmp_path, reason="cambio de alias", day=date(2026, 12, 17))

    subjects = _git(tmp_path, "log", "--format=%s").splitlines()

    assert subjects == ["2026-12-17 cambio de alias", "2026-12-16 alta de proyecto"]
