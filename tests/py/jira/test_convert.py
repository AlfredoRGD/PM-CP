"""REQ-STO-011: Jira responses become domain models; no raw response crosses the port."""

from typing import Any

import httpx
import pytest
from adopm_jira.convert import (
    JiraField,
    JiraIssue,
    JiraSprint,
    JiraStatus,
    field_from_jira,
    issue_from_jira,
    name_from_jira,
    sprint_from_jira,
    status_from_jira,
)
from adopm_jira.metadata import read_fields, read_priorities, read_sprints, read_statuses
from adopm_jira.search import read_issue
from adopm_jira.transport import JiraTransport

from tools.sim.common import Request
from tools.sim.jira.app import create_jira_server

FIRST_SPRINT_ID = 1


def make_transport() -> JiraTransport:
    sim = create_jira_server()

    def handle(request: httpx.Request) -> httpx.Response:
        path = request.url.raw_path.decode()
        answer = sim.dispatch(Request(request.method, path, {}, request.content))
        return httpx.Response(answer.status, json=answer.body)

    return JiraTransport("https://jira.ejemplo.test", transport=httpx.MockTransport(handle))


def test_REQ_STO_011_a_seed_issue_becomes_a_jira_issue() -> None:
    issue = issue_from_jira(read_issue(make_transport(), "R-12"))
    assert issue == JiraIssue(
        "R-12", "R-12 (ejemplo)", "Por hacer", "Alta", "Story", "Persona A", "Sprint 1 (ejemplo)"
    )


def test_REQ_STO_011_an_unknown_field_is_ignored_not_returned() -> None:
    raw: dict[str, Any] = read_issue(make_transport(), "R-12")
    raw["fields"]["customfield_99999"] = "secreto"
    assert "secreto" not in repr(issue_from_jira(raw))


def test_REQ_STO_011_a_missing_required_field_is_an_explicit_error() -> None:
    with pytest.raises(ValueError, match="summary"):
        issue_from_jira({"key": "R-1", "fields": {}})


def test_REQ_STO_011_statuses_keep_their_category() -> None:
    statuses = [status_from_jira(raw) for raw in read_statuses(make_transport())]
    assert statuses[2] == JiraStatus("Hecho", "done")


def test_REQ_STO_011_fields_and_sprints_and_names() -> None:
    transport = make_transport()
    fields = [field_from_jira(raw) for raw in read_fields(transport)]
    assert JiraField("customfield_10020", "Sprint", True) in fields
    sprint = sprint_from_jira(read_sprints(transport, 1)[0])
    assert sprint == JiraSprint(FIRST_SPRINT_ID, "Sprint 1 (ejemplo)", "closed")
    assert [name_from_jira(raw) for raw in read_priorities(transport)] == ["Alta", "Media", "Baja"]
