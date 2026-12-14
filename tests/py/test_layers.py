"""REQ-PY-003: the layer rules hold, and a seeded forbidden import breaks them naming both
packages. The seed goes into a temporary copy of the packages, never into the repository."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ["adopm_core", "adopm_store", "adopm_ado", "adopm_jira", "adopm_rail", "adopm_api"]


def lint_imports(pythonpath: str | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, **({"PYTHONPATH": pythonpath} if pythonpath else {})}
    command = ["lint-imports", str(ROOT / ".importlinter"), "--no-cache"]
    return subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=False)


def test_REQ_PY_003_the_core_packages_follow_the_layer_rules() -> None:
    result = lint_imports()
    assert result.returncode == 0, result.stdout


def test_REQ_PY_003_a_seeded_forbidden_import_fails_naming_both(tmp_path: Path) -> None:
    for name in PACKAGES:
        shutil.copytree(ROOT / "packages" / name / "src" / name, tmp_path / name)
    with (tmp_path / "adopm_core" / "__init__.py").open("a") as module:
        module.write("import adopm_api  # seeded\n")
    result = lint_imports(pythonpath=str(tmp_path))
    assert result.returncode == 1
    assert "adopm_core -> adopm_api" in result.stdout


def test_REQ_PY_003_only_the_api_may_use_the_write_rail(tmp_path: Path) -> None:
    for name in PACKAGES:
        shutil.copytree(ROOT / "packages" / name / "src" / name, tmp_path / name)
    with (tmp_path / "adopm_jira" / "__init__.py").open("a") as module:
        module.write("import adopm_rail  # seeded\n")
    result = lint_imports(pythonpath=str(tmp_path))
    assert result.returncode == 1
    assert "adopm_jira -> adopm_rail" in result.stdout
