"""REQ-SIM-006: validate-only updates and the configurable state transition rules."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server
from tools.sim.common import SimServer

ITEM = "/org-a/proj-1/_apis/wit/workitems/1"
REV_AFTER_UPDATE = 2
PBI_RULES = {"Product Backlog Item": {"New": ["Approved"]}}


def call(base_url: str, method: str, path: str, body: Any = None) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request(
        method,
        path,
        json.dumps(body).encode() if body is not None else None,
        {"Content-Type": "application/json-patch+json"},
    )
    response = connection.getresponse()
    return response.status, json.loads(response.read())


def to_state(state: str) -> list[dict[str, Any]]:
    return [
        {"op": "test", "path": "/rev", "value": 1},
        {"op": "add", "path": "/fields/System.State", "value": state},
    ]


@pytest.fixture
def served() -> Iterator[tuple[SimServer, str]]:
    server = create_ado_server(transitions=PBI_RULES)
    yield server, f"http://127.0.0.1:{server.start()}"
    server.stop()


def test_REQ_SIM_006_a_forbidden_transition_validate_only_reports_and_changes_nothing(
    served: tuple[SimServer, str],
) -> None:
    _, base = served
    status, body = call(
        base, "PATCH", ITEM + "?validateOnly=true&api-version=7.1", to_state("Done")
    )
    assert status == HTTPStatus.BAD_REQUEST
    assert "New" in body["message"] and "Done" in body["message"]
    _, item = call(base, "GET", ITEM)
    assert item["rev"] == 1
    assert item["fields"]["System.State"] == "New"


def test_REQ_SIM_006_a_forbidden_transition_without_validate_only_is_rejected(
    served: tuple[SimServer, str],
) -> None:
    _, base = served
    status, _ = call(base, "PATCH", ITEM, to_state("Done"))
    assert status == HTTPStatus.BAD_REQUEST
    _, item = call(base, "GET", ITEM)
    assert item["fields"]["System.State"] == "New"


def test_REQ_SIM_006_an_allowed_transition_validate_only_returns_result_without_saving(
    served: tuple[SimServer, str],
) -> None:
    _, base = served
    status, body = call(base, "PATCH", ITEM + "?validateOnly=True", to_state("Approved"))
    assert status == HTTPStatus.OK
    assert body["fields"]["System.State"] == "Approved"
    _, item = call(base, "GET", ITEM)
    assert item["rev"] == 1
    assert item["fields"]["System.State"] == "New"


def test_REQ_SIM_006_an_allowed_transition_without_validate_only_is_saved(
    served: tuple[SimServer, str],
) -> None:
    _, base = served
    status, body = call(base, "PATCH", ITEM, to_state("Approved"))
    assert status == HTTPStatus.OK
    assert body["rev"] == REV_AFTER_UPDATE


def test_REQ_SIM_006_default_rules_allow_every_transition() -> None:
    server = create_ado_server()
    base = f"http://127.0.0.1:{server.start()}"
    try:
        status, _ = call(base, "PATCH", ITEM + "?validateOnly=true", to_state("Done"))
        assert status == HTTPStatus.OK
    finally:
        server.stop()


def test_REQ_SIM_006_a_stale_rev_is_still_reported_in_validate_only(
    served: tuple[SimServer, str],
) -> None:
    _, base = served
    ops = [{"op": "test", "path": "/rev", "value": 9}]
    status, _ = call(base, "PATCH", ITEM + "?validateOnly=true", ops)
    assert status == HTTPStatus.PRECONDITION_FAILED
