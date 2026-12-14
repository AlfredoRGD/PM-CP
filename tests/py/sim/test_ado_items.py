"""REQ-SIM-004: the simulator reads work items in batches and returns each item's history."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

BATCH_PATH = "/org-a/proj-1/_apis/wit/workitemsbatch"
MAX_BATCH = 200
BATCH_SIZE = 3
REVISIONS = [1, 2, 3]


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


def test_REQ_SIM_004_a_batch_of_n_ids_returns_n_items(base_url: str) -> None:
    status, body = call(base_url, "POST", BATCH_PATH, {"ids": [3, 1, 2]})
    assert status == HTTPStatus.OK
    assert body["count"] == len(body["value"]) == BATCH_SIZE
    assert [item["id"] for item in body["value"]] == [3, 1, 2]
    assert body["value"][1]["rev"] == 1
    assert body["value"][1]["fields"]["System.Title"] == "R-12 (ejemplo)"


def test_REQ_SIM_004_fields_limits_the_returned_fields(base_url: str) -> None:
    fields = ["System.Id", "System.State"]
    _, body = call(base_url, "POST", BATCH_PATH, {"ids": [2], "fields": fields})
    assert body["value"][0]["fields"] == {"System.Id": 2, "System.State": "Committed"}


def test_REQ_SIM_004_a_missing_id_fails_unless_the_policy_is_omit(base_url: str) -> None:
    assert call(base_url, "POST", BATCH_PATH, {"ids": [1, 99]})[0] == HTTPStatus.NOT_FOUND
    status, body = call(base_url, "POST", BATCH_PATH, {"ids": [1, 99], "errorPolicy": "omit"})
    assert status == HTTPStatus.OK
    assert [item["id"] for item in body["value"]] == [1]


def test_REQ_SIM_004_more_than_200_ids_is_rejected(base_url: str) -> None:
    ids = list(range(MAX_BATCH + 1))
    assert call(base_url, "POST", BATCH_PATH, {"ids": ids})[0] == HTTPStatus.BAD_REQUEST


def test_REQ_SIM_004_history_lists_the_revisions_in_order(base_url: str) -> None:
    status, body = call(base_url, "GET", "/org-a/proj-1/_apis/wit/workItems/2/revisions")
    assert status == HTTPStatus.OK
    assert body["count"] == len(body["value"]) == len(REVISIONS)
    assert [rev["rev"] for rev in body["value"]] == REVISIONS
    assert [rev["fields"]["System.State"] for rev in body["value"]] == [
        "New",
        "Approved",
        "Committed",
    ]
    assert body["value"][1]["fields"]["System.AssignedTo"] == "Persona A"
    assert body["value"][2]["fields"]["System.AssignedTo"] == "Persona B"


def test_REQ_SIM_004_history_of_an_unknown_item_is_404(base_url: str) -> None:
    status, _ = call(base_url, "GET", "/org-a/proj-1/_apis/wit/workItems/99/revisions")
    assert status == HTTPStatus.NOT_FOUND
