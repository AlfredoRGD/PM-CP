"""Work item creation (SPEC-SIM-1, REQ-SIM-007).

Official route: POST {org}/{project}/_apis/wit/workitems/${type}, content type
application/json-patch+json, body an array of `add` operations on /fields/...; answers 200 with
the work item at rev 1
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/work-items/create?view=azure-devops-rest-7.1
The page documents only the 200 answer. Supuestos documentados: `$` may arrive as %24; an unknown
type answers 404 and a missing System.Title (the type's required field) answers 400; the
initial state is the first state of the type; the new id is one above the highest id of the
simulator. Relations may be added in the same patch (same operations as the update)."""

import json
import re

from tools.sim.ado.metadata import SCRUM_STATES
from tools.sim.ado.state import AdoState, WorkItem
from tools.sim.ado.update import HTTP_BAD_REQUEST, PatchError, apply_patch, work_item_body
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer


def register(server: SimServer, state: AdoState) -> None:
    def create(request: Request, match: re.Match[str]) -> Response:
        project = state.project(match["org"], match["project"])
        kind = match["type"]
        if project is None or kind not in SCRUM_STATES:
            return Response(HTTP_NOT_FOUND, {"message": "project or work item type not found"})
        item_id = state.next_id()
        initial = {
            "System.Id": item_id,
            "System.TeamProject": project.name,
            "System.WorkItemType": kind,
            "System.State": SCRUM_STATES[kind][0],
        }
        try:
            fields, relations = apply_patch(initial, [], 0, json.loads(request.body or b"[]"))
        except json.JSONDecodeError as error:
            return Response(HTTP_BAD_REQUEST, {"message": str(error)})
        except PatchError as error:
            return Response(error.status, {"message": str(error)})
        if not fields.get("System.Title"):
            return Response(HTTP_BAD_REQUEST, {"message": "System.Title is required"})
        item = WorkItem(item_id, [fields], relations)
        project.items[item_id] = item
        return Response(HTTP_OK, work_item_body(item, request, match["org"]))

    path = r"/(?P<org>[^/]+)/(?P<project>[^/]+)/_apis/wit/(?i:workitems)/(?:\$|%24)(?P<type>[^/]+)"
    server.route("POST", path, create)
