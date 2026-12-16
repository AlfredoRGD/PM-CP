"""Azure DevOps responses to domain models (SPEC-STORE-1, REQ-STO-011).

Only the fields the models name are read; any other field is dropped, so no raw response
crosses the port. A missing required field is an explicit error naming it."""

from typing import Any

from adopm_core.models import Iteration, WorkItem
from adopm_core.projects import JiraCounterpart, Project

REQUIRED_FIELDS = (
    "System.WorkItemType",
    "System.State",
    "System.Title",
    "System.IterationPath",
)
ASSIGNED_TO = "System.AssignedTo"


def _required(fields: dict[str, Any], name: str) -> str:
    if name not in fields:
        raise ValueError(f"work item field {name} is missing")
    value: str = fields[name]
    return value


def _assignee(fields: dict[str, Any]) -> str | None:
    assigned = fields.get(ASSIGNED_TO)
    # Real Azure DevOps sends an identity object; the simulator sends the display name.
    return assigned["displayName"] if isinstance(assigned, dict) else assigned


def work_item_from_ado(raw: dict[str, Any]) -> WorkItem:
    fields = raw["fields"]
    kind, state, title, path = (_required(fields, name) for name in REQUIRED_FIELDS)
    return WorkItem(raw["id"], raw["rev"], kind, state, title, path, _assignee(fields))


def iteration_from_ado(raw: dict[str, Any]) -> Iteration:
    attributes = raw.get("attributes") or {}
    return Iteration(
        raw["id"], raw["name"], attributes.get("startDate"), attributes.get("finishDate")
    )


def project_from_ado(raw: dict[str, Any]) -> Project:
    """Supuesto documentado: the summary comes from the simulator-only `x-console` property
    (see tools/sim/ado/projects.py); the real aggregation is E6."""
    summary = raw["x-console"]
    jira = summary["jira"]
    return Project(
        id=summary["id"],
        name=summary["name"],
        description=summary["description"],
        organization=summary["organization"],
        current_sprint=summary["currentSprint"],
        capacity_hours=summary["capacityHours"],
        estimated_hours=summary["estimatedHours"],
        jira=JiraCounterpart(jira["name"], jira["unpairedItems"]) if jira else None,
    )
