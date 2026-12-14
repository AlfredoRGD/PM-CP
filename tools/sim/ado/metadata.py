"""Scrum work item type metadata (SPEC-SIM-1, REQ-SIM-002).

Official shape: GET {org}/{project}/_apis/wit/workitemtypes (API 7.1)
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/work-item-types/list?view=azure-devops-rest-7.1
A type has no `states` key: its states are the keys of `transitions`, and the key "" is the
initial pseudo-state. The simulator allows every transition between states (the configurable
rules arrive with REQ-SIM-006). Which Scrum types get the state Deployed, and the Delivery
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


def _states(name: str) -> list[str]:
    states = SCRUM_STATES[name]
    return [*states, DEPLOYED] if name in DEPLOYED_TYPES else states


def _work_item_type(name: str) -> dict[str, Any]:
    states = _states(name)
    transitions = {
        state: [{"to": other, "actions": None} for other in states if other != state]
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


def register(server: SimServer, state: AdoState) -> None:
    def project_exists(match: re.Match[str]) -> bool:
        return state.project(match["org"], match["project"]) is not None

    def list_types(_request: Request, match: re.Match[str]) -> Response:
        if not project_exists(match):
            return Response(HTTP_NOT_FOUND, {"message": "project not found"})
        value = [_work_item_type(name) for name in SCRUM_STATES]
        return Response(HTTP_OK, {"count": len(value), "value": value})

    def one_type(_request: Request, match: re.Match[str]) -> Response:
        if not project_exists(match) or match["type"] not in SCRUM_STATES:
            return Response(HTTP_NOT_FOUND, {"message": "work item type not found"})
        return Response(HTTP_OK, _work_item_type(match["type"]))

    base = r"/(?P<org>[^/]+)/(?P<project>[^/]+)/_apis/wit/workitemtypes"
    server.route("GET", base, list_types)
    server.route("GET", base + r"/(?P<type>[^/]+)", one_type)
