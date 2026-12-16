"""Validated load of configuration files (REQ-STO-001)."""

import json
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

# Schemas live at the repository root (ADR-0006); callers may point elsewhere.
SCHEMAS_DIR = Path(__file__).resolve().parents[4] / "schemas"


class ConfigError(Exception):
    """A configuration file does not satisfy its schema."""


def load_config(path: Path, kind: str, schemas: Path = SCHEMAS_DIR) -> Any:
    schema = json.loads((schemas / f"{kind}.schema.json").read_text())
    data = yaml.safe_load(path.read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    if errors:
        reasons = "; ".join(
            f"{'.'.join(str(p) for p in e.absolute_path) or '(root)'}: {e.message}" for e in errors
        )
        raise ConfigError(f"{path}: {reasons}")
    return data
