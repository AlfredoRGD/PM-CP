"""REQ-PY-001: the workspace installs from its lockfile and every core package imports."""

import importlib
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = [
    "adopm_core",
    "adopm_store",
    "adopm_ado",
    "adopm_jira",
    "adopm_rail",
    "adopm_api",
    "adopm_auth",
]


@pytest.mark.parametrize("name", PACKAGES)
def test_REQ_PY_001_each_core_package_imports(name: str) -> None:
    assert importlib.import_module(name).__doc__


def test_REQ_PY_001_workspace_members_are_exactly_the_six_packages() -> None:
    found = sorted(
        p.name for p in (ROOT / "packages").iterdir() if (p / "pyproject.toml").is_file()
    )
    assert found == sorted(PACKAGES)


def test_REQ_PY_001_lockfile_pins_every_package() -> None:
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    locked = {p["name"] for p in lock["package"]}
    assert {n.replace("_", "-") for n in PACKAGES} <= locked
