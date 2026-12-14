"""REQ-SIM-014: the token issuer emits read and write tokens; the ADO simulator refuses changes
made with a read token."""

import base64
import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server
from tools.sim.tokens.app import create_token_server
from tools.sim.tokens.registry import TokenRegistry

ITEM = "/org-a/proj-1/_apis/wit/workitems/1"
RETITLE = [{"op": "add", "path": "/fields/System.Title", "value": "Cambiado"}]


UNKNOWN_CREDENTIAL = "invented"


def call(
    port: int, method: str, path: str, body: Any = None, token: str | None = None
) -> tuple[int, Any]:
    headers = {"Content-Type": "application/json-patch+json"}
    if token is not None:
        headers["Authorization"] = "Basic " + base64.b64encode(f":{token}".encode()).decode()
    connection = http.client.HTTPConnection(f"127.0.0.1:{port}")
    connection.request(
        method, path, json.dumps(body).encode() if body is not None else None, headers
    )
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def ports() -> Iterator[tuple[int, int]]:
    registry = TokenRegistry()
    issuer, ado = create_token_server(registry), create_ado_server(registry)
    yield issuer.start(), ado.start()
    issuer.stop()
    ado.stop()


def issue(ports: tuple[int, int], scope: str) -> str:
    _status, body = call(ports[0], "POST", "/token", {"scope": scope})
    return str(body["token"])


def title(ports: tuple[int, int], token: str) -> str:
    _status, body = call(ports[1], "GET", ITEM, token=token)
    return str(body["fields"]["System.Title"])


def test_REQ_SIM_014_issuer_answers_health_and_emits_distinct_tokens(
    ports: tuple[int, int],
) -> None:
    assert call(ports[0], "GET", "/health")[0] == HTTPStatus.OK
    assert issue(ports, "read") != issue(ports, "read")
    assert call(ports[0], "POST", "/token", {"scope": "admin"})[0] == HTTPStatus.BAD_REQUEST


def test_REQ_SIM_014_read_token_reads_but_its_change_is_refused_and_data_stays(
    ports: tuple[int, int],
) -> None:
    token = issue(ports, "read")
    before = title(ports, token)
    status, _ = call(ports[1], "PATCH", ITEM, RETITLE, token)
    assert status == HTTPStatus.FORBIDDEN
    assert title(ports, token) == before


def test_REQ_SIM_014_read_token_may_use_the_posts_that_only_read(ports: tuple[int, int]) -> None:
    token = issue(ports, "read")
    status, _ = call(
        ports[1], "POST", "/org-a/proj-1/_apis/wit/workitemsbatch", {"ids": [1]}, token
    )
    assert status == HTTPStatus.OK


def test_REQ_SIM_014_read_token_cannot_create_iterations_or_change_capacity(
    ports: tuple[int, int],
) -> None:
    token = issue(ports, "read")
    node = "/org-a/proj-1/_apis/wit/classificationnodes/Iterations"
    assert call(ports[1], "POST", node, {"name": "S9"}, token)[0] == HTTPStatus.FORBIDDEN
    days = "/org-a/proj-1/_apis/work/teamsettings/iterations/x/teamdaysoff"
    assert call(ports[1], "PATCH", days, {}, token)[0] == HTTPStatus.FORBIDDEN


def test_REQ_SIM_014_write_token_applies_the_change(ports: tuple[int, int]) -> None:
    token = issue(ports, "write")
    status, _ = call(ports[1], "PATCH", ITEM, RETITLE, token)
    assert status == HTTPStatus.OK
    assert title(ports, token) == "Cambiado"


def test_REQ_SIM_014_missing_or_unknown_token_is_refused(ports: tuple[int, int]) -> None:
    assert call(ports[1], "GET", ITEM)[0] == HTTPStatus.UNAUTHORIZED
    assert call(ports[1], "GET", ITEM, token=UNKNOWN_CREDENTIAL)[0] == HTTPStatus.UNAUTHORIZED
    assert call(ports[1], "PATCH", ITEM, RETITLE, "invented")[0] == HTTPStatus.UNAUTHORIZED


def test_REQ_SIM_014_without_a_registry_the_ado_simulator_checks_nothing() -> None:
    server = create_ado_server()
    try:
        assert call(server.start(), "GET", ITEM)[0] == HTTPStatus.OK
    finally:
        server.stop()


def test_REQ_SIM_014_the_health_route_needs_no_token() -> None:
    server = create_ado_server(TokenRegistry())
    port = server.start()
    try:
        connection = http.client.HTTPConnection("127.0.0.1", port)
        connection.request("GET", "/health")
        assert connection.getresponse().status == HTTPStatus.OK
    finally:
        server.stop()
