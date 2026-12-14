"""REQ-API-011: the real answers of the implemented operations validate against the response
schemas of the contract document, and an answer that breaks its schema fails the check."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from adopm_ado.projects import AdoProjectReader
from adopm_api.app import create_app
from adopm_api.sessions import SessionStore
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, ValidationError

from tools.sim.ado.app import create_ado_server
from tools.sim.tokens.app import create_token_server
from tools.sim.tokens.registry import TokenRegistry

CONTRACT = json.loads(Path("docs/api/openapi.json").read_text(encoding="utf-8"))
ORGANISATIONS = ("org-a-ejemplo", "org-b-ejemplo")


def check(instance: Any, operation: dict[str, Any]) -> None:
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    wrapped = {**schema, "components": CONTRACT["components"]}
    Draft202012Validator(wrapped).validate(instance)


@pytest.fixture
def servers() -> Iterator[tuple[str, str]]:
    ado, issuer = create_ado_server(), create_token_server(TokenRegistry())
    yield f"http://127.0.0.1:{ado.start()}", f"http://127.0.0.1:{issuer.start()}"
    ado.stop()
    issuer.stop()


def test_REQ_API_011_real_answers_validate_against_the_contract(servers: tuple[str, str]) -> None:
    ado_url, issuer_url = servers
    app = create_app(
        sessions=SessionStore(),
        issuer_url=issuer_url,
        projects=AdoProjectReader(ado_url, ORGANISATIONS),
    )
    client = TestClient(app, base_url="http://127.0.0.1")
    opened = client.post("/session").json()
    check(opened, CONTRACT["paths"]["/session"]["post"])
    client.headers["Authorization"] = f"Bearer {opened['sessionToken']}"
    check(client.get("/session").json(), CONTRACT["paths"]["/session"]["get"])
    check(client.get("/portfolio/projects").json(), CONTRACT["paths"]["/portfolio/projects"]["get"])


def test_REQ_API_011_an_answer_that_breaks_its_schema_fails_the_check() -> None:
    broken = {"displayName": "", "initials": "UD", "organization": "X", "secondFactorDone": True}
    with pytest.raises(ValidationError):
        check(broken, CONTRACT["paths"]["/session"]["get"])
