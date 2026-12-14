"""REQ-PY-008: a configuration file that breaks its schema is reported with the wrong field."""

import shutil
from pathlib import Path

from adopm_store.validate import SCHEMAS_DIR, kind_of, validate_file

EXAMPLES = SCHEMAS_DIR / "examples"


def place(tmp_path: Path, example: str, target: str) -> Path:
    dest = tmp_path / target
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(EXAMPLES / example, dest)
    return dest


def test_REQ_PY_008_a_valid_file_has_no_errors(tmp_path: Path) -> None:
    assert validate_file(place(tmp_path, "dictionary.valid.yaml", "dictionary.yaml")) == []


def test_REQ_PY_008_an_invalid_file_names_the_wrong_field(tmp_path: Path) -> None:
    errors = validate_file(place(tmp_path, "dictionary.invalid.yaml", "dictionary.yaml"))
    assert [e.split(":")[0] for e in errors] == ["meanings.0.doneFor"]


def test_REQ_PY_008_the_folder_picks_the_schema(tmp_path: Path) -> None:
    errors = validate_file(place(tmp_path, "tenant.invalid.yaml", "tenants/a.yaml"))
    assert errors[0].startswith("credentials.read:")


def test_REQ_PY_008_json_plans_are_read(tmp_path: Path) -> None:
    plan = tmp_path / "plans" / "p.json"
    plan.parent.mkdir()
    plan.write_text('{"stage": "nope"}')
    assert any(e.startswith("stage:") for e in validate_file(plan))


def test_REQ_PY_008_files_that_are_not_configuration_are_ignored(tmp_path: Path) -> None:
    other = tmp_path / "notes.yaml"
    other.write_text("a: [")
    assert kind_of(other) is None
    assert validate_file(other) == []
