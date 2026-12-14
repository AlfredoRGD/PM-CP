"""REQ-SIM-008: the simulator creates iterations, adds them to a team and keeps capacity."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

PROJECT = "/org-a/proj-1/_apis"
NODES = PROJECT + "/wit/classificationnodes/Iterations"
TEAM_ITERATIONS = PROJECT + "/work/teamsettings/iterations"
SEED_ITERATION = "it-1"
SEED_COUNT = 1
START = "2026-01-05T00:00:00Z"
FINISH = "2026-01-16T00:00:00Z"


def call(base_url: str, method: str, path: str, body: Any = None) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    payload = json.dumps(body).encode() if body is not None else None
    connection.request(method, path, payload)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def create_sprint(base_url: str, name: str = "Sprint 2") -> dict[str, Any]:
    attributes = {"startDate": START, "finishDate": FINISH}
    status, node = call(base_url, "POST", NODES, {"name": name, "attributes": attributes})
    assert status == HTTPStatus.CREATED
    return dict(node)


def test_REQ_SIM_008_creating_an_iteration_returns_the_classification_node(base_url: str) -> None:
    node = create_sprint(base_url)
    assert node["name"] == "Sprint 2"
    assert node["structureType"] == "iteration"
    assert node["path"] == "\\Proyecto 1 (ejemplo)\\Iteration\\Sprint 2"
    assert node["attributes"] == {"startDate": START, "finishDate": FINISH}
    assert node["identifier"]


def test_REQ_SIM_008_a_node_can_be_created_under_another_one(base_url: str) -> None:
    create_sprint(base_url, "Release 1")
    status, child = call(base_url, "POST", NODES + "/Release%201", {"name": "Sprint 3"})
    assert status == HTTPStatus.CREATED
    assert child["path"].endswith("\\Release 1\\Sprint 3")
    assert call(base_url, "POST", NODES + "/Nope", {"name": "X"})[0] == HTTPStatus.NOT_FOUND


def test_REQ_SIM_008_a_duplicate_name_is_a_conflict(base_url: str) -> None:
    create_sprint(base_url)
    assert call(base_url, "POST", NODES, {"name": "Sprint 2"})[0] == HTTPStatus.CONFLICT


def test_REQ_SIM_008_an_added_iteration_appears_in_the_team_iterations(base_url: str) -> None:
    _, before = call(base_url, "GET", TEAM_ITERATIONS)
    assert len(before["values"]) == SEED_COUNT
    node = create_sprint(base_url)
    status, added = call(base_url, "POST", TEAM_ITERATIONS, {"id": node["identifier"]})
    assert status == HTTPStatus.OK
    assert added["id"] == node["identifier"]
    assert added["path"] == "Proyecto 1 (ejemplo)\\Sprint 2"
    _, after = call(base_url, "GET", TEAM_ITERATIONS)
    assert [it["name"] for it in after["values"]] == ["Sprint 1 (ejemplo)", "Sprint 2"]
    assert after["values"][1]["attributes"] == {"startDate": START, "finishDate": FINISH}


def test_REQ_SIM_008_iterations_stay_in_the_team_that_added_them(base_url: str) -> None:
    node = create_sprint(base_url)
    call(base_url, "POST", TEAM_ITERATIONS, {"id": node["identifier"]})
    other = "/org-a/proj-2/_apis/work/teamsettings/iterations"
    _, values = call(base_url, "GET", other)
    assert values["values"] == []


def test_REQ_SIM_008_adding_an_unknown_iteration_is_not_found(base_url: str) -> None:
    status, _ = call(base_url, "POST", TEAM_ITERATIONS, {"id": "no-such-iteration"})
    assert status == HTTPStatus.NOT_FOUND
