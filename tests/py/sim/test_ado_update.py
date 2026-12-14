"""REQ-SIM-005: JSON Patch updates guarded by a `test` operation on /rev."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

ITEM = "/org-a/proj-1/_apis/wit/workitems/1"
REV_AFTER_UPDATE = 2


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


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def retitle(rev: int, title: str) -> list[dict[str, Any]]:
    return [
        {"op": "test", "path": "/rev", "value": rev},
        {"op": "add", "path": "/fields/System.Title", "value": title},
    ]


def test_REQ_SIM_005_a_matching_rev_applies_and_increments_it(base_url: str) -> None:
    status, body = call(base_url, "PATCH", ITEM, retitle(1, "Nuevo título"))
    assert status == HTTPStatus.OK
    assert body["rev"] == REV_AFTER_UPDATE
    assert body["fields"]["System.Title"] == "Nuevo título"
    _, history = call(base_url, "GET", ITEM.replace("workitems", "workItems") + "/revisions")
    assert [r["fields"]["System.Title"] for r in history["value"]] == [
        "R-12 (ejemplo)",
        "Nuevo título",
    ]


def test_REQ_SIM_005_a_stale_rev_is_rejected_and_the_item_is_unchanged(base_url: str) -> None:
    status, _ = call(base_url, "PATCH", ITEM, retitle(7, "Nuevo título"))
    assert status == HTTPStatus.PRECONDITION_FAILED
    _, item = call(base_url, "GET", ITEM)
    assert item["rev"] == 1
    assert item["fields"]["System.Title"] == "R-12 (ejemplo)"


def test_REQ_SIM_005_a_failing_operation_leaves_the_item_unchanged(base_url: str) -> None:
    ops = [*retitle(1, "Nuevo título"), {"op": "add", "path": "/bogus", "value": 1}]
    assert call(base_url, "PATCH", ITEM, ops)[0] == HTTPStatus.BAD_REQUEST
    _, item = call(base_url, "GET", ITEM)
    assert (item["rev"], item["fields"]["System.Title"]) == (1, "R-12 (ejemplo)")


def test_REQ_SIM_005_replace_and_remove_fields(base_url: str) -> None:
    ops = [
        {"op": "replace", "path": "/fields/System.State", "value": "Approved"},
        {"op": "remove", "path": "/fields/System.AssignedTo"},
    ]
    _, body = call(base_url, "PATCH", ITEM, ops)
    assert body["fields"]["System.State"] == "Approved"
    assert "System.AssignedTo" not in body["fields"]


def test_REQ_SIM_005_an_unknown_item_is_404(base_url: str) -> None:
    status, _ = call(base_url, "PATCH", "/org-a/proj-1/_apis/wit/workitems/99", retitle(1, "x"))
    assert status == HTTPStatus.NOT_FOUND
