"""REQ-AUT-012: `access.list` and `access.check` answer in the shape of the connections port,
validate against the contract schema, and no token appears in any response or log. The sources
are the simulator's; fictitious values only (Art. VIII)."""

import json
import logging
from collections.abc import Iterator
from http import HTTPStatus
from pathlib import Path
from typing import Any

import pytest
from adopm_api.app import create_app
from adopm_api.connections import ConnectionSpec, ConnectionsRegistry, basic_authorization
from adopm_api.sessions import SessionStore
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

from tools.sim.ado.app import create_ado_server
from tools.sim.tokens.registry import READ, TokenRegistry

CONTRACT = json.loads(Path("docs/api/openapi.json").read_text(encoding="utf-8"))
UNKNOWN_CREDENTIAL = "inventado-de-ejemplo"
ORGANISATION = "org-a-ejemplo"


def validate(instance: Any, schema_ref: dict[str, Any]) -> None:
    Draft202012Validator({**schema_ref, "components": CONTRACT["components"]}).validate(instance)


def spec(connection_id: str, system: str, probe_url: str) -> ConnectionSpec:
    return ConnectionSpec(
        id=connection_id,
        system=system,
        scope="Ámbito de ejemplo",
        projects=("Proyecto de ejemplo",),
        access_method="Token de ejemplo",
        access_detail="Detalle de ejemplo",
        permission="Solo lectura" if system == "Jira" else "Lectura",
        permission_detail="Detalle de permiso de ejemplo",
        probe_url=probe_url,
    )


@pytest.fixture
def source() -> Iterator[tuple[str, TokenRegistry]]:
    registry = TokenRegistry()
    server = create_ado_server(registry)
    yield f"http://127.0.0.1:{server.start()}", registry
    server.stop()


def client_for(url: str, source_token: str) -> TestClient:
    catalogue = [
        spec("ado-ejemplo", "Azure DevOps", f"{url}/{ORGANISATION}/_apis/projects"),
        spec("jira-ejemplo", "Jira", f"{url}/{ORGANISATION}/_apis/projects"),
    ]
    store = SessionStore()
    connections = ConnectionsRegistry(catalogue, basic_authorization)
    client = TestClient(
        create_app(sessions=store, connections=connections), base_url="http://127.0.0.1"
    )
    client.headers["Authorization"] = f"Bearer {store.open(source_token)}"
    return client


def test_REQ_AUT_012_list_answers_the_contract_shape_with_nothing_verified_yet(
    source: tuple[str, TokenRegistry],
) -> None:
    url, registry = source
    response = TestClient(create_app(sessions=SessionStore()), base_url="http://127.0.0.1").get(
        "/connections"
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED  # still behind the session
    listed = client_for(url, registry.issue(READ)).get("/connections")
    assert listed.status_code == HTTPStatus.OK
    validate(
        listed.json(),
        CONTRACT["paths"]["/connections"]["get"]["responses"]["200"]["content"]["application/json"][
            "schema"
        ],
    )
    assert [c["id"] for c in listed.json()] == ["ado-ejemplo", "jira-ejemplo"]
    assert {c["status"] for c in listed.json()} == {"unverified"}


def test_REQ_AUT_012_check_with_a_valid_token_is_connected_and_list_remembers_it(
    source: tuple[str, TokenRegistry],
) -> None:
    url, registry = source
    client = client_for(url, registry.issue(READ))
    checked = client.post("/connections/ado-ejemplo/check")
    assert checked.status_code == HTTPStatus.OK
    schema = CONTRACT["paths"]["/connections/{connectionId}/check"]["post"]["responses"]["200"]
    validate(checked.json(), schema["content"]["application/json"]["schema"])
    assert checked.json()["id"] == "ado-ejemplo"
    assert checked.json()["status"] == "connected"
    statuses = {c["id"]: c["status"] for c in client.get("/connections").json()}
    assert statuses == {"ado-ejemplo": "connected", "jira-ejemplo": "unverified"}


def test_REQ_AUT_012_check_with_an_unknown_token_is_expired_with_a_reason(
    source: tuple[str, TokenRegistry],
) -> None:
    url, _ = source
    checked = client_for(url, UNKNOWN_CREDENTIAL).post("/connections/ado-ejemplo/check")
    assert checked.json()["status"] == "expired"
    assert checked.json()["reason"]


def test_REQ_AUT_012_an_unknown_connection_is_refused(source: tuple[str, TokenRegistry]) -> None:
    url, registry = source
    refused = client_for(url, registry.issue(READ)).post("/connections/no-such/check")
    assert refused.status_code == HTTPStatus.NOT_FOUND


def test_REQ_AUT_012_no_token_appears_in_any_response_or_log(
    source: tuple[str, TokenRegistry], caplog: pytest.LogCaptureFixture
) -> None:
    url, registry = source
    token = registry.issue(READ)
    caplog.set_level(logging.DEBUG)
    client = client_for(url, token)
    bodies = [
        client.get("/connections").text,
        client.post("/connections/ado-ejemplo/check").text,
        client_for(url, UNKNOWN_CREDENTIAL).post("/connections/ado-ejemplo/check").text,
    ]
    everything = "".join(bodies) + caplog.text
    assert token not in everything
    assert UNKNOWN_CREDENTIAL not in everything
