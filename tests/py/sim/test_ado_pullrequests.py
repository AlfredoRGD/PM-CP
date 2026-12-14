"""REQ-SIM-009: work items link to pull requests with their target branch."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

PROJECT = "/org-a/proj-1/_apis"
MERGED_ITEM = 3
UNMERGED_ITEM = 2
NO_PR_ITEM = 1
MERGED_PR = 101
ACTIVE_PR = 102


def call(base_url: str, method: str, path: str) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request(method, path)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def item_prs(base_url: str, item: int) -> tuple[int, Any]:
    return call(base_url, "GET", f"{PROJECT}/wit/workItems/{item}/pullrequests")


def test_REQ_SIM_009_a_merged_item_shows_its_pull_request_and_target_branch(base_url: str) -> None:
    status, body = item_prs(base_url, MERGED_ITEM)
    assert status == HTTPStatus.OK
    assert body["count"] == len(body["value"]) == 1
    link = body["value"][0]
    assert link["rel"] == "ArtifactLink"
    assert link["attributes"]["name"] == "Pull Request"
    assert link["url"] == "vstfs:///Git/PullRequestId/proj-1%2Frepo-1%2F101"
    assert link["pullRequest"]["pullRequestId"] == MERGED_PR
    assert link["pullRequest"]["status"] == "completed"
    assert link["pullRequest"]["targetRefName"] == "refs/heads/main"


def test_REQ_SIM_009_an_unmerged_item_shows_no_pull_request(base_url: str) -> None:
    for item in (UNMERGED_ITEM, NO_PR_ITEM):
        status, body = item_prs(base_url, item)
        assert status == HTTPStatus.OK
        assert body == {"count": 0, "value": []}


def test_REQ_SIM_009_an_unknown_item_is_not_found(base_url: str) -> None:
    assert item_prs(base_url, 99)[0] == HTTPStatus.NOT_FOUND


def test_REQ_SIM_009_a_pull_request_reads_with_its_target_branch(base_url: str) -> None:
    path = f"{PROJECT}/git/repositories/repo-1/pullrequests/{ACTIVE_PR}"
    status, body = call(base_url, "GET", path)
    assert status == HTTPStatus.OK
    assert body["status"] == "active"
    assert body["targetRefName"] == "refs/heads/release/1"
    assert body["repository"]["id"] == "repo-1"
    assert call(base_url, "GET", path.replace("repo-1", "repo-9"))[0] == HTTPStatus.NOT_FOUND


def test_REQ_SIM_009_a_pull_request_lists_its_linked_work_items(base_url: str) -> None:
    path = f"{PROJECT}/git/repositories/repo-1/pullRequests/{MERGED_PR}/workitems"
    status, body = call(base_url, "GET", path)
    assert status == HTTPStatus.OK
    assert [ref["id"] for ref in body["value"]] == [str(MERGED_ITEM)]
    assert body["count"] == 1
