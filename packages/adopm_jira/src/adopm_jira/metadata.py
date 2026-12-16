"""Jira metadata reads: statuses, priorities, issue types, fields, sprints (REQ-STO-010).
Read-only: GET through the transport."""

from typing import Any

from adopm_jira.transport import JiraTransport


def read_statuses(transport: JiraTransport) -> list[dict[str, Any]]:
    return _listing(transport, "/rest/api/3/status")


def read_priorities(transport: JiraTransport) -> list[dict[str, Any]]:
    return _listing(transport, "/rest/api/3/priority")


def read_issue_types(transport: JiraTransport) -> list[dict[str, Any]]:
    return _listing(transport, "/rest/api/3/issuetype")


def read_fields(transport: JiraTransport) -> list[dict[str, Any]]:
    return _listing(transport, "/rest/api/3/field")


def read_sprints(transport: JiraTransport, board_id: int) -> list[dict[str, Any]]:
    """All sprints of a board, following `startAt` until the page says it is the last."""
    sprints: list[dict[str, Any]] = []
    while True:
        page = transport.get_json(
            f"/rest/agile/1.0/board/{board_id}/sprint", {"startAt": str(len(sprints))}
        )
        sprints.extend(page["values"])
        if page["isLast"] or not page["values"]:
            return sprints


def read_sprint(transport: JiraTransport, sprint_id: int) -> dict[str, Any]:
    sprint: dict[str, Any] = transport.get_json(f"/rest/agile/1.0/sprint/{sprint_id}")
    return sprint


def _listing(transport: JiraTransport, path: str) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = transport.get_json(path)
    return entries
