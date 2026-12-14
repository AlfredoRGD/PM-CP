"""Batch read and per-item history (SPEC-SIM-1, REQ-SIM-004).

Batch: POST {org}/{project}/_apis/wit/workitemsbatch, body {ids (max 200), fields, errorPolicy}
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/work-items/get-work-items-batch?view=azure-devops-rest-7.1
History: GET {org}/{project}/_apis/wit/workItems/{id}/revisions
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/revisions/list?view=azure-devops-rest-7.1
Both answer {count, value: [{id, rev, fields, url}]} (the batch page's schema says an array but
its sample shows this envelope). Supuestos documentados: a missing id answers 404 under
errorPolicy fail (the page does not state the default nor the code; the simulator defaults to
fail) and more than 200 ids answers 400; $top/$skip of the history are not supported."""

import json
import re
from typing import Any

from tools.sim.ado.state import AdoState, Fields, WorkItem
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer

HTTP_BAD_REQUEST = 400
MAX_BATCH = 200
OMIT = "omit"


def _representation(item: WorkItem, rev: int, fields: Fields, request: Request, org: str) -> Any:
    host = request.headers.get("host", "127.0.0.1")
    return {
        "id": item.id,
        "rev": rev,
        "fields": fields,
        "url": f"http://{host}/{org}/_apis/wit/workItems/{item.id}",
    }


def _envelope(value: list[Any]) -> Response:
    return Response(HTTP_OK, {"count": len(value), "value": value})


def _select(fields: Fields, wanted: list[str] | None) -> Fields:
    if not wanted:
        return fields
    return {name: fields[name] for name in wanted if name in fields}


def register(server: SimServer, state: AdoState) -> None:
    def batch(request: Request, match: re.Match[str]) -> Response:
        project = state.project(match["org"], match["project"])
        if project is None:
            return Response(HTTP_NOT_FOUND, {"message": "project not found"})
        body = json.loads(request.body or b"{}")
        ids: list[int] = body.get("ids", [])
        if len(ids) > MAX_BATCH:
            return Response(HTTP_BAD_REQUEST, {"message": f"at most {MAX_BATCH} ids per batch"})
        missing = [item_id for item_id in ids if item_id not in project.items]
        if missing and body.get("errorPolicy") != OMIT:
            return Response(HTTP_NOT_FOUND, {"message": f"work items not found: {missing}"})
        items = [project.items[item_id] for item_id in ids if item_id in project.items]
        wanted = body.get("fields")
        return _envelope(
            [
                _representation(i, i.rev, _select(i.fields, wanted), request, match["org"])
                for i in items
            ]
        )

    def history(request: Request, match: re.Match[str]) -> Response:
        project = state.project(match["org"], match["project"])
        item = project.items.get(int(match["id"])) if project else None
        if item is None:
            return Response(HTTP_NOT_FOUND, {"message": "work item not found"})
        return _envelope(
            [
                _representation(item, rev, fields, request, match["org"])
                for rev, fields in enumerate(item.revisions, start=1)
            ]
        )

    base = r"/(?P<org>[^/]+)/(?P<project>[^/]+)/_apis/wit"
    server.route("POST", base + r"/workitemsbatch", batch)
    server.route("GET", base + r"/workItems/(?P<id>\d+)/revisions", history)
