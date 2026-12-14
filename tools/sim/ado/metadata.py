"""Scrum work item type metadata (SPEC-SIM-1, REQ-SIM-002).

Official shape: GET {org}/{project}/_apis/wit/workitemtypes (API 7.1)
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/work-item-types/list?view=azure-devops-rest-7.1
A type has no `states` key: its states are the keys of `transitions`, and the key "" is the
initial pseudo-state. By default the simulator allows every transition between states; the
rules can be configured per type (TransitionRules, REQ-SIM-006) and then both this metadata and
updates follow them. Which Scrum types get the state Deployed, and the Delivery
type's states, are a supuesto documentado (the spec only asks for them to exist)."""

import re
from typing import Any

from tools.sim.ado.state import AdoState
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer

DEPLOYED = "Deployed"
INITIAL = ""
SCRUM_STATES: dict[str, list[str]] = {
    "Epic": ["New", "In Progress", "Done", "Removed"],
    "Feature": ["New", "In Progress", "Done", "Removed"],
    "Product Backlog Item": ["New", "Approved", "Committed", "Done", "Removed"],
    "Bug": ["New", "Approved", "Committed", "Done", "Removed"],
    "Task": ["To Do", "In Progress", "Done", "Removed"],
    "Impediment": ["Open", "Closed"],
    "Delivery": ["New", "Approved", "Committed", "Done", "Removed"],
}
DEPLOYED_TYPES = ("Product Backlog Item", "Bug", "Delivery")
FIELDS = {
    "System.Id": "ID",
    "System.Title": "Title",
    "System.WorkItemType": "Work Item Type",
    "System.State": "State",
    "System.IterationPath": "Iteration Path",
    "System.AssignedTo": "Assigned To",
    "System.TeamProject": "Team Project",
}


# Per work item type, the target states allowed from each state; a type or state left out of the
# mapping allows every transition (REQ-SIM-006).
TransitionRules = dict[str, dict[str, list[str]]]


def _states(name: str) -> list[str]:
    states = SCRUM_STATES[name]
    return [*states, DEPLOYED] if name in DEPLOYED_TYPES else states


def allowed_targets(rules: TransitionRules, name: str, state: str) -> list[str]:
    configured = rules.get(name, {}).get(state)
    others = [other for other in _states(name) if other != state]
    return others if configured is None else [to for to in others if to in configured]


def transition_error(rules: TransitionRules, name: str, old: str, new: str) -> str | None:
    """The message for a forbidden or unknown target state, or None when the change is fine."""
    if new == old:
        return None
    if new not in _states(name):
        return f"State {new!r} does not exist for {name}"
    if new not in allowed_targets(rules, name, old):
        return f"Transition from {old!r} to {new!r} is not allowed for {name}"
    return None


def _work_item_type(name: str, rules: TransitionRules) -> dict[str, Any]:
    states = _states(name)
    transitions = {
        state: [{"to": other, "actions": None} for other in allowed_targets(rules, name, state)]
        for state in states
    }
    transitions[INITIAL] = [{"to": states[0], "actions": None}]
    return {
        "name": name,
        "referenceName": f"Simulator.{name.replace(' ', '')}",
        "isDisabled": False,
        "fields": [
            {"referenceName": ref, "name": label, "alwaysRequired": ref == "System.Title"}
            for ref, label in FIELDS.items()
        ],
        "transitions": transitions,
    }


def register(server: SimServer, state: AdoState, rules: TransitionRules) -> None:
    def project_exists(match: re.Match[str]) -> bool:
        return state.project(match["org"], match["project"]) is not None

    def list_types(_request: Request, match: re.Match[str]) -> Response:
        if not project_exists(match):
            return Response(HTTP_NOT_FOUND, {"message": "project not found"})
        value = [_work_item_type(name, rules) for name in SCRUM_STATES]
        return Response(HTTP_OK, {"count": len(value), "value": value})

    def one_type(_request: Request, match: re.Match[str]) -> Response:
        if not project_exists(match) or match["type"] not in SCRUM_STATES:
            return Response(HTTP_NOT_FOUND, {"message": "work item type not found"})
        return Response(HTTP_OK, _work_item_type(match["type"], rules))

    base = r"/(?P<org>[^/]+)/(?P<project>[^/]+)/_apis/wit/workitemtypes"
    server.route("GET", base, list_types)
    server.route("GET", base + r"/(?P<type>[^/]+)", one_type)
