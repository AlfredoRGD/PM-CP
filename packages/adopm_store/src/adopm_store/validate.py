"""Validate a configuration file against its schema (REQ-PY-008)."""

import json
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

SCHEMAS_DIR = Path(__file__).resolve().parents[4] / "schemas"
# File name (or folder, for plans and tenants) decides the schema; see the working folder layout.
KIND_BY_NAME = {
    "dictionary.yaml": "dictionary",
    "fieldmap.yaml": "fieldmap",
    "mapping.yaml": "mapping",
    "pending.yaml": "pending",
}
KIND_BY_FOLDER = {"tenants": "tenant", "projects": "project", "plans": "plan", "audit": "audit"}


def kind_of(path: Path) -> str | None:
    """Schema kind of a configuration file, or None when the file is not configuration."""
    if path.name in KIND_BY_NAME:
        return KIND_BY_NAME[path.name]
    if path.suffix in {".yaml", ".json"}:
        return KIND_BY_FOLDER.get(path.parent.name)
    return None


def load(path: Path) -> Any:
    text = path.read_text()
    return json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)


def validate_file(path: Path) -> list[str]:
    """Errors as 'field.path: reason'; empty when valid or when the file is not configuration."""
    kind = kind_of(path)
    if kind is None:
        return []
    schema = json.loads((SCHEMAS_DIR / f"{kind}.schema.json").read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return [
        f"{'.'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}"
        for e in validator.iter_errors(load(path))
    ]
