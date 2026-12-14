"""Work item update with JSON Patch and the revision guard (SPEC-SIM-1, REQ-SIM-005, REQ-SIM-007).

Official route: PATCH {org}/{project}/_apis/wit/workitems/{id}, content type
application/json-patch+json, body an array of {op, path, value}; answers 200 with the work item
(id, rev, fields, relations, url)
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/work-items/update?view=azure-devops-rest-7.1
The page shows `{"op": "test", "path": "/rev", "value": N}` as the revision guard but does not
document the failure. Supuestos documentados: a failed guard answers 412 (what the real service
is known to answer; not on the page), an unsupported operation or path answers 400, an unknown
item 404, and the patch is atomic (any failure leaves the item unchanged). Relations follow the
page's samples: add at /relations/-, remove at /relations/{index}, change a comment at
/relations/{index}/attributes/comment. Every accepted patch appends a revision, relation changes
included. The simulator does not create the inverse link on the target item.

Validate-only (REQ-SIM-006): the query parameter `validateOnly` "Indicate if you only want to
validate the changes without saving the work item"; the sample says the title is not patched and
Rev not increased https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/work-items/update?view=azure-devops-rest-7.1
The page documents no errors and its sample returns the unchanged item. Supuestos documentados:
validate-only runs the same checks as a real update (revision guard, patch, state transitions)
and answers the would-be item without saving it; a forbidden state transition answers 400 with
a message, in both modes."""

import json
import re
from typing import Any

from tools.sim.ado.metadata import TransitionRules, transition_error
from tools.sim.ado.state import AdoState, Fields, WorkItem
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer

HTTP_BAD_REQUEST = 400
HTTP_PRECONDITION_FAILED = 412
# Relation names accepted by `add`: the official reference names of the relation types
# https://learn.microsoft.com/en-us/azure/devops/boards/queries/link-type-reference
RELATION_TYPES = ("System.LinkTypes.Hierarchy-Forward", "System.LinkTypes.Related", "Hyperlink")
FIELD_PATH = re.compile(r"/fields/(?P<name>[\w.]+)")
RELATION_PATH = re.compile(r"/relations/(?P<index>-|\d+)(?P<comment>/attributes/comment)?")


class PatchError(ValueError):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


def _bad(message: str) -> PatchError:
    return PatchError(HTTP_BAD_REQUEST, message)


def _patch_field(fields: Fields, op: dict[str, Any], name: str) -> None:
    if op["op"] in ("add", "replace"):
        fields[name] = op.get("value")
    elif op["op"] == "remove":
        fields.pop(name, None)
    else:
        raise _bad(f"operation {op['op']} is not supported on fields")


def _relation(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("rel") not in RELATION_TYPES:
        raise _bad(f"relation rel must be one of {RELATION_TYPES}")
    if not value.get("url"):
        raise _bad("a relation needs a url")
    return {"rel": value["rel"], "url": value["url"], "attributes": value.get("attributes", {})}


def _patch_relation(
    relations: list[dict[str, Any]], op: dict[str, Any], path: re.Match[str]
) -> None:
    index = path["index"]
    if index == "-" and op["op"] == "add" and not path["comment"]:
        relations.append(_relation(op.get("value")))
        return
    if index == "-" or int(index) >= len(relations):
        raise _bad(f"relation {index} does not exist")
    if op["op"] == "remove" and not path["comment"]:
        del relations[int(index)]
    elif op["op"] == "replace" and path["comment"]:
        relations[int(index)]["attributes"]["comment"] = op.get("value")
    else:
        raise _bad(f"operation {op['op']} is not supported on {op['path']}")


def apply_patch(
    fields: Fields, relations: list[dict[str, Any]], rev: int, ops: Any
) -> tuple[Fields, list[dict[str, Any]]]:
    """Apply the operations to copies; raises PatchError and leaves the originals untouched."""
    if not isinstance(ops, list) or not all(isinstance(op, dict) for op in ops):
        raise _bad("the body must be a JSON Patch array")
    new_fields = dict(fields)
    new_relations = [{**r, "attributes": dict(r["attributes"])} for r in relations]
    for op in ops:
        path = str(op.get("path", ""))
        if op.get("op") == "test" and path == "/rev":
            if op.get("value") != rev:
                raise PatchError(HTTP_PRECONDITION_FAILED, f"rev is {rev}, not {op.get('value')}")
        elif field_path := FIELD_PATH.fullmatch(path):
            _patch_field(new_fields, op, field_path["name"])
        elif relation_path := RELATION_PATH.fullmatch(path):
            _patch_relation(new_relations, op, relation_path)
        else:
            raise _bad(f"unsupported operation {op.get('op')} on {path!r}")
    return new_fields, new_relations


def work_item_body(item: WorkItem, request: Request, org: str) -> dict[str, Any]:
    host = request.headers.get("host", "127.0.0.1")
    return {
        "id": item.id,
        "rev": item.rev,
        "fields": item.fields,
        "relations": item.relations,
        "url": f"http://{host}/{org}/_apis/wit/workItems/{item.id}",
    }


STATE_FIELD = "System.State"
TYPE_FIELD = "System.WorkItemType"


def _check_transition(rules: TransitionRules, item: WorkItem, fields: Fields) -> None:
    old, new = item.fields.get(STATE_FIELD), fields.get(STATE_FIELD)
    if old is None or new is None:
        return
    message = transition_error(rules, str(item.fields[TYPE_FIELD]), str(old), str(new))
    if message:
        raise _bad(message)


def register(server: SimServer, state: AdoState, rules: TransitionRules) -> None:
    def find(match: re.Match[str]) -> WorkItem | None:
        project = state.project(match["org"], match["project"])
        return project.items.get(int(match["id"])) if project else None

    def read(request: Request, match: re.Match[str]) -> Response:
        item = find(match)
        if item is None:
            return Response(HTTP_NOT_FOUND, {"message": "work item not found"})
        return Response(HTTP_OK, work_item_body(item, request, match["org"]))

    def update(request: Request, match: re.Match[str]) -> Response:
        item = find(match)
        if item is None:
            return Response(HTTP_NOT_FOUND, {"message": "work item not found"})
        try:
            ops = json.loads(request.body or b"[]")
            fields, relations = apply_patch(item.fields, item.relations, item.rev, ops)
            _check_transition(rules, item, fields)
        except json.JSONDecodeError as error:
            return Response(HTTP_BAD_REQUEST, {"message": str(error)})
        except PatchError as error:
            return Response(error.status, {"message": str(error)})
        if request.query.get("validateOnly", "").lower() == "true":
            preview = WorkItem(item.id, [*item.revisions, fields], relations)
            return Response(HTTP_OK, work_item_body(preview, request, match["org"]))
        item.revisions.append(fields)
        item.relations = relations
        return Response(HTTP_OK, work_item_body(item, request, match["org"]))

    path = r"/(?P<org>[^/]+)/(?P<project>[^/]+)/_apis/wit/(?i:workitems)/(?P<id>\d+)"
    server.route("GET", path, read)
    server.route("PATCH", path, update)
