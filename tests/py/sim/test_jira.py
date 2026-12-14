"""REQ-SIM-012: the Jira simulator serves the current user, paginated search and issues."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.jira.app import create_jira_server

PAGE_SIZE = 3


def get(base_url: str, path: str) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request("GET", path)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_jira_server()
    port = server.start()
    yield f"http://127.0.0.1:{port}"
    server.stop()


def test_REQ_SIM_012_myself_returns_the_current_user(base_url: str) -> None:
    status, body = get(base_url, "/rest/api/3/myself")
    assert status == HTTPStatus.OK
    assert body["displayName"] == "Persona A"
    assert body["accountId"]


def test_REQ_SIM_012_search_follows_next_page_token_without_duplicates(base_url: str) -> None:
    keys: list[str] = []
    path = f"/rest/api/3/search/jql?jql=project%3DR&maxResults={PAGE_SIZE}"
    pages = 0
    while True:
        _, body = get(base_url, path)
        pages += 1
        assert len(body["issues"]) <= PAGE_SIZE
        keys += [issue["key"] for issue in body["issues"]]
        if body["isLast"]:
            assert "nextPageToken" not in body
            break
        path = (
            f"/rest/api/3/search/jql?maxResults={PAGE_SIZE}&nextPageToken={body['nextPageToken']}"
        )
    assert pages > 1
    assert len(keys) == len(set(keys))
    _, everything = get(base_url, "/rest/api/3/search/jql?maxResults=100")
    assert keys == [issue["key"] for issue in everything["issues"]]


def test_REQ_SIM_012_an_issue_is_served_by_key(base_url: str) -> None:
    status, body = get(base_url, "/rest/api/3/issue/R-12")
    assert status == HTTPStatus.OK
    assert body["key"] == "R-12"
    assert body["fields"]["summary"] == "R-12 (ejemplo)"
    assert body["fields"]["status"]["name"]


def test_REQ_SIM_012_an_unknown_issue_is_404_with_error_messages(base_url: str) -> None:
    status, body = get(base_url, "/rest/api/3/issue/R-9999")
    assert status == HTTPStatus.NOT_FOUND
    assert body["errorMessages"]


def test_REQ_SIM_012_an_invalid_page_token_is_400(base_url: str) -> None:
    status, _ = get(base_url, "/rest/api/3/search/jql?nextPageToken=garbage")
    assert status == HTTPStatus.BAD_REQUEST
