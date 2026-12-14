"""REQ-SIM-002: the Azure DevOps simulator serves the Scrum metadata plus the state Deployed
and the type Delivery."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

TYPES_PATH = "/org-a/proj-1/_apis/wit/workitemtypes"
SCRUM_TYPES = {"Epic", "Feature", "Product Backlog Item", "Bug", "Task", "Impediment"}
SCRUM_PBI_STATES = {"New", "Approved", "Committed", "Done", "Removed"}


def get_json(base_url: str, path: str) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request("GET", path)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def by_name(base_url: str) -> dict[str, Any]:
    status, body = get_json(base_url, TYPES_PATH)
    assert status == HTTPStatus.OK
    assert body["count"] == len(body["value"])
    return {item["name"]: item for item in body["value"]}


def test_REQ_SIM_002_lists_the_scrum_types_plus_delivery(base_url: str) -> None:
    names = set(by_name(base_url))
    assert SCRUM_TYPES | {"Delivery"} <= names


def test_REQ_SIM_002_states_are_the_transition_keys_and_include_deployed(base_url: str) -> None:
    types = by_name(base_url)
    pbi_states = set(types["Product Backlog Item"]["transitions"]) - {""}
    assert SCRUM_PBI_STATES | {"Deployed"} <= pbi_states
    assert "Deployed" in types["Delivery"]["transitions"]


def test_REQ_SIM_002_types_expose_their_fields(base_url: str) -> None:
    fields = {f["referenceName"] for f in by_name(base_url)["Bug"]["fields"]}
    assert {"System.Title", "System.State", "System.IterationPath", "System.AssignedTo"} <= fields


def test_REQ_SIM_002_one_type_by_name(base_url: str) -> None:
    status, body = get_json(base_url, f"{TYPES_PATH}/Delivery")
    assert status == HTTPStatus.OK
    assert body["name"] == "Delivery"


def test_REQ_SIM_002_unknown_type_or_project_is_404(base_url: str) -> None:
    assert get_json(base_url, f"{TYPES_PATH}/Nope")[0] == HTTPStatus.NOT_FOUND
    assert get_json(base_url, "/org-a/nope/_apis/wit/workitemtypes")[0] == HTTPStatus.NOT_FOUND
