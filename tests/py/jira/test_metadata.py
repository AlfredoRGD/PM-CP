"""REQ-STO-010: each Jira metadata read (statuses, priorities, types, fields, sprints) is tested."""

from collections.abc import Callable
from typing import Any

import httpx
import pytest
from adopm_jira.metadata import (
    read_fields,
    read_issue_types,
    read_priorities,
    read_sprint,
    read_sprints,
    read_statuses,
)
from adopm_jira.transport import JiraTransport

from tools.sim.common import Request
from tools.sim.jira.app import create_jira_server

BOARD_ID = 1
KNOWN_SPRINT_ID = 1
UNKNOWN_SPRINT_ID = 999
STATUS_COUNT = 3
PRIORITY_COUNT = 3
ISSUE_TYPE_COUNT = 3
FIELD_COUNT = 6
SPRINT_COUNT = 2


def make_transport() -> JiraTransport:
    """The Jira simulator answering in-process through a mock transport (no sockets)."""
    sim = create_jira_server()

    def handle(request: httpx.Request) -> httpx.Response:
        path = request.url.raw_path.decode()
        answer = sim.dispatch(Request(request.method, path, {}, request.content))
        return httpx.Response(answer.status, json=answer.body)

    return JiraTransport("https://jira.ejemplo.test", transport=httpx.MockTransport(handle))


@pytest.mark.parametrize(
    ("read", "expected"),
    [
        (read_statuses, STATUS_COUNT),
        (read_priorities, PRIORITY_COUNT),
        (read_issue_types, ISSUE_TYPE_COUNT),
        (read_fields, FIELD_COUNT),
    ],
)
def test_REQ_STO_010_each_listing_returns_its_named_entries(
    read: Callable[[JiraTransport], list[dict[str, Any]]], expected: int
) -> None:
    entries = read(make_transport())
    assert len(entries) == expected
    assert all(entry["name"] for entry in entries)


def test_REQ_STO_010_board_sprints_are_read() -> None:
    sprints = read_sprints(make_transport(), BOARD_ID)
    assert len(sprints) == SPRINT_COUNT
    assert {sprint["state"] for sprint in sprints} <= {"future", "active", "closed"}


def test_REQ_STO_010_one_sprint_is_read_by_id() -> None:
    assert read_sprint(make_transport(), KNOWN_SPRINT_ID)["name"] == "Sprint 1 (ejemplo)"


def test_REQ_STO_010_unknown_sprint_fails_as_connection_error() -> None:
    with pytest.raises(ConnectionError, match="404"):
        read_sprint(make_transport(), UNKNOWN_SPRINT_ID)
