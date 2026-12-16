"""REQ-AUT-013 (routes): `access.saveJiraToken` sends the token to the keychain and
`access.saveEntraIds` writes identifiers that validate against their schema; the token never
reaches an answer, a file or a log. Doubles and fictitious values only (Art. VIII)."""

import json
import logging
from datetime import UTC, datetime
from http import HTTPStatus
from pathlib import Path
from typing import Any

import pytest
from adopm_api.app import create_app
from adopm_api.connections_config import ConnectionsConfig
from adopm_api.sessions import SessionStore
from adopm_auth.keychain import MemoryKeyring, read_credential
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

CONTRACT = json.loads(Path("docs/api/openapi.json").read_text(encoding="utf-8"))
CONFIG_SCHEMA = json.loads(
    Path("schemas/connections-config.schema.json").read_text(encoding="utf-8")
)
NOW = datetime(2026, 1, 1, tzinfo=UTC)
SECRET_VALUE = "valor-de-ejemplo-0002"
TENANT = "11111111-2222-3333-4444-555555555555"
CLIENT = "66666666-7777-8888-9999-000000000000"
ORGANISATION = "org-a-ejemplo"
TOKEN_PATH = "/connections/jira/token"
ENTRA_ROUTE = "/connections/{organization}/entra"
ENTRA_PATH = ENTRA_ROUTE.replace("{organization}", ORGANISATION)


def receipt_schema(path: str) -> dict[str, Any]:
    response = CONTRACT["paths"][path]["put"]["responses"]["200"]
    schema: dict[str, Any] = response["content"]["application/json"]["schema"]
    return {**schema, "components": CONTRACT["components"]}


def body_schema(path: str) -> dict[str, Any]:
    body = CONTRACT["paths"][path]["put"]["requestBody"]
    schema: dict[str, Any] = body["content"]["application/json"]["schema"]
    return {**schema, "components": CONTRACT["components"]}


class Console:
    def __init__(self, tmp_path: Path) -> None:
        self.keyring = MemoryKeyring()
        self.entra_path = tmp_path / "config" / "connections.json"
        config = ConnectionsConfig(self.keyring, self.entra_path, lambda: NOW)
        store = SessionStore()
        self.client = TestClient(
            create_app(sessions=store, connections_config=config), base_url="http://127.0.0.1"
        )
        self.client.headers["Authorization"] = f"Bearer {store.open()}"


def test_REQ_AUT_013_the_jira_token_route_saves_to_the_keychain_only(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    console = Console(tmp_path)
    body = {"token": SECRET_VALUE}
    Draft202012Validator(body_schema(TOKEN_PATH)).validate(body)
    response = console.client.put(TOKEN_PATH, json=body)
    assert response.status_code == HTTPStatus.OK
    Draft202012Validator(receipt_schema(TOKEN_PATH)).validate(response.json())
    assert response.json() == {"savedAt": NOW.isoformat()}
    assert read_credential(console.keyring, "jira", NOW).token == SECRET_VALUE
    assert SECRET_VALUE not in response.text
    assert SECRET_VALUE not in caplog.text
    assert not console.entra_path.exists()


def test_REQ_AUT_013_the_entra_route_writes_identifiers_that_validate(tmp_path: Path) -> None:
    console = Console(tmp_path)
    body = {"tenantId": TENANT, "clientId": CLIENT}
    Draft202012Validator(body_schema(ENTRA_ROUTE)).validate(body)
    response = console.client.put(ENTRA_PATH, json=body)
    assert response.status_code == HTTPStatus.OK
    Draft202012Validator(receipt_schema(ENTRA_ROUTE)).validate(response.json())
    saved = json.loads(console.entra_path.read_text(encoding="utf-8"))
    Draft202012Validator(CONFIG_SCHEMA).validate(saved)
    assert saved["organizations"][ORGANISATION] == body


def test_REQ_AUT_013_identifiers_that_are_not_guids_are_refused(tmp_path: Path) -> None:
    console = Console(tmp_path)
    response = console.client.put(ENTRA_PATH, json={"tenantId": "no-guid", "clientId": CLIENT})
    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json() == {"error": "invalid_entra_ids"}
    assert not console.entra_path.exists()


@pytest.mark.parametrize("path", [TOKEN_PATH, ENTRA_PATH])
@pytest.mark.parametrize(
    "body",
    [{}, {"tokn": SECRET_VALUE}, {"token": ""}, {"token": SECRET_VALUE, "extra": SECRET_VALUE}],
)
def test_REQ_AUT_013_a_bad_body_is_refused_without_echoing_it(
    tmp_path: Path, path: str, body: dict[str, str]
) -> None:
    console = Console(tmp_path)
    response = console.client.put(path, json=body)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response.json() == {"error": "invalid_body"}
    assert SECRET_VALUE not in response.text
    assert console.keyring.get_password("consola-pm", "jira") is None
    assert not console.entra_path.exists()


def test_REQ_AUT_013_a_body_that_is_not_json_is_refused_without_echoing_it(
    tmp_path: Path,
) -> None:
    console = Console(tmp_path)
    response = console.client.put(TOKEN_PATH, content=SECRET_VALUE)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert SECRET_VALUE not in response.text


@pytest.mark.parametrize("path", [TOKEN_PATH, ENTRA_PATH])
def test_REQ_AUT_013_saving_needs_a_session(tmp_path: Path, path: str) -> None:
    console = Console(tmp_path)
    del console.client.headers["Authorization"]
    response = console.client.put(path, json={"token": SECRET_VALUE})
    assert response.status_code == HTTPStatus.UNAUTHORIZED
