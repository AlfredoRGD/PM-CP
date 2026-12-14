"""REQ-STO-001: the store validates each configuration file against its schema."""

import shutil
from pathlib import Path

import pytest
from adopm_store.load import ConfigError, load_config

EXAMPLES = Path(__file__).resolve().parents[3] / "schemas" / "examples"


def test_REQ_STO_001_a_valid_example_loads_from_any_directory(tmp_path: Path) -> None:
    shutil.copy(EXAMPLES / "project.valid.yaml", tmp_path / "cs-level.yaml")
    assert isinstance(load_config(tmp_path / "cs-level.yaml", "project"), dict)


def test_REQ_STO_001_an_invalid_file_fails_naming_path_and_reason(tmp_path: Path) -> None:
    target = tmp_path / "bad.yaml"
    shutil.copy(EXAMPLES / "project.invalid.yaml", target)
    with pytest.raises(ConfigError) as error:
        load_config(target, "project")
    assert str(target) in str(error.value)
    assert "write_enabled" in str(error.value)
