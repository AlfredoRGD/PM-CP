"""REQ-PY-007 / 008 / 009 / 010: the Git hooks reject defects and the installer activates them.

Each hook runs in a throwaway Git repository. Its tools come from this repository, found
from the hook's own real path, so only the staged files of the throwaway repository are judged.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GITHOOKS = ROOT / "scripts" / "githooks"
GOOD_PY = "def double(value: int) -> int:\n    return value * 2\n"
BAD_FORMAT = "def double(value:int)->int:\n  return value*2\n"
# Built in parts so the repository's own secret scan does not flag this fixture.
LEAKED_KEY = "password = " + '"hunter2' + 'hunter2"\n'
# Built in two parts so this file itself carries no suppression marker.
SUPPRESSED = "// eslint-" + "disable-next-line\n"
BAD_TENANT = (ROOT / "schemas" / "examples" / "tenant.invalid.yaml").read_text()
GOOD_TENANT = (ROOT / "schemas" / "examples" / "tenant.valid.yaml").read_text()


def run(
    args: list[str], cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args, cwd=cwd, capture_output=True, text=True, env={**os.environ, **(env or {})}
    )


def repo_with_hook(tmp_path: Path, hook: str) -> Path:
    """A Git repository whose only hook is a symlink to one of this repository's hooks."""
    repo = tmp_path / "repo"
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    (hooks / hook).symlink_to(GITHOOKS / hook)
    repo.mkdir()
    for step in (
        ["init", "-q"],
        ["config", "user.email", "t@example.com"],
        ["config", "user.name", "t"],
    ):
        run(["git", *step], repo)
    run(["git", "config", "core.hooksPath", str(hooks)], repo)
    return repo


def commit(repo: Path, name: str, content: str) -> subprocess.CompletedProcess[str]:
    target = repo / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)
    run(["git", "add", name], repo)
    return run(["git", "commit", "-q", "-m", "x"], repo)


@pytest.mark.parametrize(
    ("name", "content", "check"),
    [
        ("a.py", BAD_FORMAT, "format"),
        ("a.py", "import os\n\n\n" + GOOD_PY, "lint"),
        ("a.txt", LEAKED_KEY, "secrets"),
        ("a.txt", SUPPRESSED, "suppression"),
    ],
)
def test_REQ_PY_007_the_pre_commit_rejects_each_seeded_defect(
    tmp_path: Path, name: str, content: str, check: str
) -> None:
    result = commit(repo_with_hook(tmp_path, "pre-commit"), name, content)
    assert result.returncode != 0
    assert check in result.stdout + result.stderr


def test_REQ_PY_007_the_pre_commit_accepts_clean_files(tmp_path: Path) -> None:
    result = commit(repo_with_hook(tmp_path, "pre-commit"), "a.py", GOOD_PY)
    assert result.returncode == 0, result.stdout + result.stderr


def test_REQ_PY_008_an_invalid_configuration_file_is_rejected_with_its_field(
    tmp_path: Path,
) -> None:
    result = commit(repo_with_hook(tmp_path, "pre-commit"), "tenants/a.yaml", BAD_TENANT)
    assert result.returncode != 0
    assert "credentials.read" in result.stdout + result.stderr


def test_REQ_PY_008_a_valid_configuration_file_is_accepted(tmp_path: Path) -> None:
    result = commit(repo_with_hook(tmp_path, "pre-commit"), "tenants/a.yaml", GOOD_TENANT)
    assert result.returncode == 0, result.stdout + result.stderr


def push_with_fake_pnpm(tmp_path: Path, exit_code: int) -> subprocess.CompletedProcess[str]:
    """Runs the pre-push hook with a stand-in `pnpm` so the full check is not run here."""
    repo = repo_with_hook(tmp_path, "pre-push")
    fake = tmp_path / "bin"
    fake.mkdir()
    pnpm = fake / "pnpm"
    pnpm.write_text(f'#!/usr/bin/env bash\necho "pnpm $*"\nexit {exit_code}\n')
    pnpm.chmod(0o755)
    return run(
        [str(GITHOOKS / "pre-push"), "origin", "none"],
        repo,
        {"PATH": f"{fake}{os.pathsep}{os.environ['PATH']}"},
    )


def test_REQ_PY_009_a_failing_check_rejects_the_push(tmp_path: Path) -> None:
    result = push_with_fake_pnpm(tmp_path, 1)
    assert result.returncode != 0
    assert "pnpm check" in result.stdout


def test_REQ_PY_009_a_green_check_lets_the_push_through(tmp_path: Path) -> None:
    assert push_with_fake_pnpm(tmp_path, 0).returncode == 0


def test_REQ_PY_010_the_installer_activates_the_hooks_and_is_idempotent(tmp_path: Path) -> None:
    repo = tmp_path / "clone"
    shutil.copytree(ROOT / "scripts", repo / "scripts")
    run(["git", "init", "-q"], repo)
    for _ in range(2):
        assert run(["bash", "scripts/install-hooks.sh"], repo).returncode == 0
        path = run(["git", "config", "core.hooksPath"], repo).stdout.strip()
        assert path == "scripts/githooks"
    for hook in ("pre-commit", "pre-push", "commit-msg"):
        assert os.access(repo / path / hook, os.X_OK)
