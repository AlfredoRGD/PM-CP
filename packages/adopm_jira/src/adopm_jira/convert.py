"""Jira responses to domain models (SPEC-STORE-1, REQ-STO-011). Read-only values.

Only the fields the models name are read; any other field is dropped, so no raw response
crosses the port. The models live here, not in adopm_core, because the task's file list does
not include core (see RUN_LOG). Supuesto documentado: the sprint of an issue sits in
`customfield_10020` (the simulator's id; a real site's id is found by discovery, REQ-STO-013)."""

from dataclasses import dataclass
from typing import Any

SPRINT_FIELD = "customfield_10020"
REQUIRED_FIELDS = ("summary", "status", "priority", "issuetype")


@dataclass(frozen=True)
class JiraIssue:
    key: str
    summary: str
    status: str
    priority: str
    issue_type: str
    assignee: str | None
    sprint: str | None


@dataclass(frozen=True)
class JiraStatus:
    name: str
    category: str


@dataclass(frozen=True)
class JiraField:
    id: str
    name: str
    custom: bool


@dataclass(frozen=True)
class JiraSprint:
    id: int
    name: str
    state: str


def name_from_jira(raw: dict[str, Any]) -> str:
    """The name of a priority or issue type."""
    name: str = raw["name"]
    return name


def _required(fields: dict[str, Any], name: str) -> Any:
    if name not in fields:
        raise ValueError(f"issue field {name} is missing")
    return fields[name]


def issue_from_jira(raw: dict[str, Any]) -> JiraIssue:
    fields = raw["fields"]
    summary, status, priority, issue_type = (_required(fields, n) for n in REQUIRED_FIELDS)
    assignee = fields.get("assignee")
    sprints = fields.get(SPRINT_FIELD) or []
    return JiraIssue(
        raw["key"],
        summary,
        status["name"],
        priority["name"],
        issue_type["name"],
        assignee["displayName"] if assignee else None,
        sprints[-1]["name"] if sprints else None,
    )


def status_from_jira(raw: dict[str, Any]) -> JiraStatus:
    return JiraStatus(raw["name"], raw["statusCategory"]["key"])


def field_from_jira(raw: dict[str, Any]) -> JiraField:
    return JiraField(raw["id"], raw["name"], raw["custom"])


def sprint_from_jira(raw: dict[str, Any]) -> JiraSprint:
    return JiraSprint(raw["id"], raw["name"], raw["state"])
