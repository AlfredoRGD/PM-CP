"""REQ-SIM-007: work item creation (rev 1) and relation operations visible in the read."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

BASE = "/org-a/proj-1/_apis/wit/workitems"
CHILD = "System.LinkTypes.Hierarchy-Forward"
RELATED = "System.LinkTypes.Related"
HYPERLINK = "Hyperlink"
REV_AFTER_THREE_PATCHES = 4


def call(base_url: str, method: str, path: str, body: Any = None) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    payload = json.dumps(body).encode() if body is not None else None
    connection.request(method, path, payload, {"Content-Type": "application/json-patch+json"})
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def title(value: str) -> list[dict[str, Any]]:
    return [{"op": "add", "path": "/fields/System.Title", "value": value}]


def add_relation(rel: str, url: str, comment: str | None = None) -> dict[str, Any]:
    value: dict[str, Any] = {"rel": rel, "url": url}
    if comment:
        value["attributes"] = {"comment": comment}
    return {"op": "add", "path": "/relations/-", "value": value}


def test_REQ_SIM_007_create_returns_a_new_item_at_rev_1(base_url: str) -> None:
    for path in (f"{BASE}/$Task", f"{BASE}/%24Task"):
        status, body = call(base_url, "POST", path, title("Tarea nueva"))
        assert status == HTTPStatus.OK
        assert body["rev"] == 1
        assert body["fields"]["System.WorkItemType"] == "Task"
        assert body["fields"]["System.State"] == "To Do"
        assert body["fields"]["System.Title"] == "Tarea nueva"
    _, read = call(base_url, "GET", f"{BASE}/{body['id']}")
    assert read["fields"]["System.Title"] == "Tarea nueva"


def test_REQ_SIM_007_created_ids_are_new(base_url: str) -> None:
    first = call(base_url, "POST", f"{BASE}/$Task", title("A"))[1]["id"]
    second = call(base_url, "POST", f"{BASE}/$Task", title("B"))[1]["id"]
    assert {first, second}.isdisjoint({1, 2, 3})
    assert first != second


def test_REQ_SIM_007_create_rejects_an_unknown_type_and_a_missing_title(base_url: str) -> None:
    assert call(base_url, "POST", f"{BASE}/$Nope", title("x"))[0] == HTTPStatus.NOT_FOUND
    assert call(base_url, "POST", f"{BASE}/$Task", [])[0] == HTTPStatus.BAD_REQUEST


def test_REQ_SIM_007_relations_are_added_changed_and_removed(base_url: str) -> None:
    ops = [
        add_relation(CHILD, "http://x/_apis/wit/workItems/2"),
        add_relation(RELATED, "http://x/_apis/wit/workItems/3", "ver también"),
        add_relation(HYPERLINK, "https://example.invalid/doc"),
    ]
    status, body = call(base_url, "PATCH", f"{BASE}/1", ops)
    assert status == HTTPStatus.OK
    assert [r["rel"] for r in body["relations"]] == [CHILD, RELATED, HYPERLINK]
    change = [{"op": "replace", "path": "/relations/1/attributes/comment", "value": "otro"}]
    assert call(base_url, "PATCH", f"{BASE}/1", change)[0] == HTTPStatus.OK
    remove = [{"op": "remove", "path": "/relations/0"}]
    assert call(base_url, "PATCH", f"{BASE}/1", remove)[0] == HTTPStatus.OK
    _, read = call(base_url, "GET", f"{BASE}/1")
    assert [r["rel"] for r in read["relations"]] == [RELATED, HYPERLINK]
    assert read["relations"][0]["attributes"]["comment"] == "otro"
    assert read["rev"] == REV_AFTER_THREE_PATCHES


def test_REQ_SIM_007_an_invalid_relation_is_rejected(base_url: str) -> None:
    bad = [add_relation("Nope", "http://x/1")]
    assert call(base_url, "PATCH", f"{BASE}/1", bad)[0] == HTTPStatus.BAD_REQUEST
    missing = [{"op": "remove", "path": "/relations/5"}]
    assert call(base_url, "PATCH", f"{BASE}/1", missing)[0] == HTTPStatus.BAD_REQUEST


def test_REQ_SIM_007_create_accepts_relations(base_url: str) -> None:
    ops = [*title("Con vínculo"), add_relation(HYPERLINK, "https://example.invalid/doc")]
    _, body = call(base_url, "POST", f"{BASE}/$Task", ops)
    assert [r["rel"] for r in body["relations"]] == [HYPERLINK]
