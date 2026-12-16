"""REQ-PY-005: each configuration schema accepts its valid example and rejects its invalid
example, reporting the path of the wrong field."""

import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator, FormatChecker

SCHEMAS = Path(__file__).resolve().parents[2] / "schemas"
WRONG_FIELD = {
    "tenant": "credentials.read",
    "project": "write_enabled",
    "dictionary": "meanings.0.doneFor",
    "fieldmap": "fields.0.situation",
    "mapping": "pairs.0.itemId",
    "pending": "manualJira.0",
    "plan": "stage",
    "audit": "rejected",
    "connections-config": "organizations.org-a-ejemplo.clientId",
}


def validator(kind: str) -> Draft202012Validator:
    schema = json.loads((SCHEMAS / f"{kind}.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def example(kind: str, variant: str) -> Any:
    return yaml.safe_load((SCHEMAS / "examples" / f"{kind}.{variant}.yaml").read_text())


def test_REQ_PY_005_every_schema_has_a_valid_and_an_invalid_example() -> None:
    kinds = sorted(p.name.removesuffix(".schema.json") for p in SCHEMAS.glob("*.schema.json"))
    assert kinds == sorted(WRONG_FIELD)
    for kind in kinds:
        assert {f"{kind}.valid.yaml", f"{kind}.invalid.yaml"} <= {
            p.name for p in (SCHEMAS / "examples").iterdir()
        }


@pytest.mark.parametrize("kind", WRONG_FIELD)
def test_REQ_PY_005_the_valid_example_passes(kind: str) -> None:
    assert list(validator(kind).iter_errors(example(kind, "valid"))) == []


@pytest.mark.parametrize("kind", WRONG_FIELD)
def test_REQ_PY_005_the_invalid_example_fails_at_the_wrong_field(kind: str) -> None:
    errors = list(validator(kind).iter_errors(example(kind, "invalid")))
    assert [".".join(str(p) for p in e.absolute_path) for e in errors] == [WRONG_FIELD[kind]]
