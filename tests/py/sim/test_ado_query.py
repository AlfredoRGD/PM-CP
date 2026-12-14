"""REQ-SIM-003: a WIQL subset filtering by iteration, state, type or assignee returns the
matching ids; any other field is rejected."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

WIQL_PATH = "/org-a/proj-1/_apis/wit/wiql"
SPRINT = "Proyecto 1 (ejemplo)\\Sprint 1 (ejemplo)"


def wiql(base_url: str, where: str, path: str = WIQL_PATH) -> tuple[int, Any]:
    query = f"Select [System.Id] From WorkItems Where {where}"
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request("POST", path, json.dumps({"query": query}).encode())
    response = connection.getresponse()
    return response.status, json.loads(response.read())


def ids(base_url: str, where: str) -> list[int]:
    status, body = wiql(base_url, where)
    assert status == HTTPStatus.OK
    assert body["queryType"] == "flat"
    return sorted(item["id"] for item in body["workItems"])


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def test_REQ_SIM_003_filters_by_iteration(base_url: str) -> None:
    assert ids(base_url, f"[System.IterationPath] = '{SPRINT}'") == [1, 2, 3]


def test_REQ_SIM_003_filters_by_state(base_url: str) -> None:
    assert ids(base_url, "[System.State] = 'Committed'") == [2]


def test_REQ_SIM_003_filters_by_type(base_url: str) -> None:
    assert ids(base_url, "[System.WorkItemType] = 'Delivery'") == [3]


def test_REQ_SIM_003_filters_by_assignee(base_url: str) -> None:
    assert ids(base_url, "[System.AssignedTo] = 'Persona A'") == [1, 3]


def test_REQ_SIM_003_filters_combine_with_and(base_url: str) -> None:
    where = "[System.AssignedTo] = 'Persona A' AND [System.State] = 'New'"
    assert ids(base_url, where) == [1]


def test_REQ_SIM_003_a_team_segment_is_accepted(base_url: str) -> None:
    status, body = wiql(base_url, "[System.State] = 'New'", "/org-a/proj-1/team-1/_apis/wit/wiql")
    assert status == HTTPStatus.OK
    assert [item["id"] for item in body["workItems"]] == [1]


def test_REQ_SIM_003_another_field_is_rejected(base_url: str) -> None:
    status, body = wiql(base_url, "[System.Title] = 'R-12 (ejemplo)'")
    assert status == HTTPStatus.BAD_REQUEST
    assert "System.Title" in body["message"]


def test_REQ_SIM_003_another_operator_or_a_missing_where_is_rejected(base_url: str) -> None:
    assert wiql(base_url, "[System.State] <> 'New'")[0] == HTTPStatus.BAD_REQUEST
    assert wiql(base_url, "")[0] == HTTPStatus.BAD_REQUEST


def test_REQ_SIM_003_an_unknown_project_is_404(base_url: str) -> None:
    status, _ = wiql(base_url, "[System.State] = 'New'", "/org-a/nope/_apis/wit/wiql")
    assert status == HTTPStatus.NOT_FOUND
