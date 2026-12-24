"""REQ-API-010: every contract operation without an implementation answers «no implementado»
with its operation name and no data."""

import json
from http import HTTPStatus
from pathlib import Path

import pytest
from adopm_api.app import create_app
from adopm_api.reserved_routes import RESERVED_OPERATIONS
from adopm_api.sessions import SessionStore
from fastapi.testclient import TestClient

CONTRACT = json.loads(Path("docs/api/openapi.json").read_text(encoding="utf-8"))
IMPLEMENTED = {("GET", "/session"), ("POST", "/session"), ("DELETE", "/session")}
IMPLEMENTED |= {("GET", "/portfolio/projects")}
IMPLEMENTED |= {("GET", "/connections"), ("POST", "/connections/{connectionId}/check")}
IMPLEMENTED |= {("PUT", "/connections/jira/token"), ("PUT", "/connections/{organization}/entra")}
CONTRACT_OPERATIONS = {
    (method.upper(), path): item["operationId"]
    for path, methods in CONTRACT["paths"].items()
    for method, item in methods.items()
}


def test_REQ_API_010_the_reserved_list_is_the_contract_minus_the_implemented() -> None:
    reserved = {(m, p): o for m, p, o in RESERVED_OPERATIONS}
    expected = {k: v for k, v in CONTRACT_OPERATIONS.items() if k not in IMPLEMENTED}
    assert reserved == expected


@pytest.mark.parametrize(("method", "path", "operation"), RESERVED_OPERATIONS)
def test_REQ_API_010_a_reserved_operation_names_itself_and_carries_no_data(
    method: str, path: str, operation: str
) -> None:
    store = SessionStore()
    client = TestClient(create_app(sessions=store), base_url="http://127.0.0.1")
    client.headers["Authorization"] = f"Bearer {store.open()}"
    concrete = path.replace("{", "").replace("}", "")
    response = client.request(method, concrete)
    assert response.status_code == HTTPStatus.NOT_IMPLEMENTED
    assert response.json() == {"error": "not_implemented", "operation": operation}
