"""REQ-PY-002 / REQ-PY-004: the single check runs every step, and each step fails on a seeded
error and passes without it.

Seeded runs happen in an empty temporary folder with explicit, isolated settings, so neither
the repository nor user-level configuration can make them pass or fail.
"""

import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ["adopm_core", "adopm_store", "adopm_ado", "adopm_jira", "adopm_rail", "adopm_api"]
GOOD = "def double(value: int) -> int:\n    return value * 2\n"
SEEDED = {
    "format": (
        ["ruff", "format", "--isolated", "--check"],
        "def double(value:int)->int:\n  return value*2\n",
    ),
    "lint": (["ruff", "check", "--isolated"], "import os\n\n\n" + GOOD),
    "types": (
        ["mypy", "--strict", "--config-file", "empty.ini"],
        'def double(value: int) -> int:\n    return "x"\n',
    ),
}
PYTEST = ["pytest", "-q", "-p", "no:cacheprovider"]
COVERED_TEST = (
    "from rules import double\n\n\ndef test_double() -> None:\n    assert double(2) == 4\n"
)


def run(args: list[str], folder: Path, target: str) -> subprocess.CompletedProcess[str]:
    (folder / "empty.ini").write_text("[mypy]\n")
    command = [sys.executable, "-m", *args, target]
    return subprocess.run(command, cwd=folder, capture_output=True, text=True, check=False)


def test_REQ_PY_002_the_single_check_runs_every_step() -> None:
    scripts = json.loads((ROOT / "package.json").read_text())["scripts"]
    steps = scripts["check:py"].split(" && ")
    assert steps == [
        "uv run ruff format --check .",
        "uv run ruff check .",
        "uv run mypy",
        "uv run pytest",
        "uv run coverage report --include='packages/adopm_core/*' --fail-under=90",
    ]
    assert scripts["check"].endswith(" && pnpm check:py")


@pytest.mark.parametrize("kind", SEEDED)
def test_REQ_PY_002_a_seeded_error_fails_the_check(kind: str, tmp_path: Path) -> None:
    args, source = SEEDED[kind]
    (tmp_path / "seeded.py").write_text(source)
    assert run(args, tmp_path, "seeded.py").returncode == 1


@pytest.mark.parametrize("kind", SEEDED)
def test_REQ_PY_002_the_same_check_passes_without_the_error(kind: str, tmp_path: Path) -> None:
    args, _ = SEEDED[kind]
    (tmp_path / "clean.py").write_text(GOOD)
    assert run(args, tmp_path, "clean.py").returncode == 0


def test_REQ_PY_002_a_failing_test_fails_and_a_passing_one_passes(tmp_path: Path) -> None:
    (tmp_path / "test_seeded.py").write_text("def test_seeded() -> None:\n    assert 1 == 2\n")
    (tmp_path / "test_clean.py").write_text("def test_clean() -> None:\n    assert 1 == 1\n")
    failing = run(PYTEST, tmp_path, "test_seeded.py")
    assert failing.returncode == 1 and "1 failed" in failing.stdout
    assert run(PYTEST, tmp_path, "test_clean.py").returncode == 0


def test_REQ_PY_004_coverage_below_90_percent_fails_and_full_coverage_passes(
    tmp_path: Path,
) -> None:
    floor = [*PYTEST, "--cov=rules", "--cov-fail-under=90"]
    (tmp_path / "test_rules.py").write_text(COVERED_TEST)
    (tmp_path / "rules.py").write_text(
        GOOD + "\n\ndef unused(value: int) -> int:\n    return -value\n"
    )
    low = run(floor, tmp_path, "test_rules.py")
    assert low.returncode == 1 and "Required test coverage of 90% not reached" in low.stdout
    (tmp_path / "rules.py").write_text(GOOD)
    assert run(floor, tmp_path, "test_rules.py").returncode == 0


def test_REQ_PY_004_coverage_is_measured_for_each_of_the_six_packages() -> None:
    config = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert sorted(config["tool"]["coverage"]["run"]["source"]) == sorted(PACKAGES)
