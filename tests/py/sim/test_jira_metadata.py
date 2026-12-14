"""REQ-SIM-012: the Jira simulator serves statuses, priorities, types, fields and sprints."""

from http import HTTPStatus

import pytest

from tests.py.sim.test_jira import base_url, get

__all__ = ["base_url"]


@pytest.mark.parametrize("path", ["status", "priority", "issuetype", "field"])
def test_REQ_SIM_012_metadata_lists_are_served(base_url: str, path: str) -> None:
    status, body = get(base_url, f"/rest/api/3/{path}")
    assert status == HTTPStatus.OK
    assert isinstance(body, list)
    assert all(item["id"] and item["name"] for item in body)


def test_REQ_SIM_012_every_issue_status_is_a_listed_status(base_url: str) -> None:
    _, statuses = get(base_url, "/rest/api/3/status")
    _, found = get(base_url, "/rest/api/3/search/jql?maxResults=100&fields=status")
    listed = {s["name"] for s in statuses}
    assert {i["fields"]["status"]["name"] for i in found["issues"]} <= listed


def test_REQ_SIM_012_the_board_lists_its_sprints_paginated(base_url: str) -> None:
    status, body = get(base_url, "/rest/agile/1.0/board/1/sprint")
    assert status == HTTPStatus.OK
    assert body["isLast"] is True
    assert {s["state"] for s in body["values"]} == {"closed", "active"}


def test_REQ_SIM_012_a_sprint_is_served_by_id_and_unknown_is_404(base_url: str) -> None:
    status, body = get(base_url, "/rest/agile/1.0/sprint/2")
    assert (status, body["name"]) == (HTTPStatus.OK, "Sprint 2 (ejemplo)")
    assert get(base_url, "/rest/agile/1.0/sprint/99")[0] == HTTPStatus.NOT_FOUND
