"""Project list (SPEC-API-2, REQ-API-009).

Official shape (API 7.1): GET {org}/_apis/projects answers {count, value: [{id, name,
description, state, visibility}]}
https://learn.microsoft.com/en-us/rest/api/azure/devops/core/projects/list?view=azure-devops-rest-7.1
Supuesto documentado: real Azure DevOps has no sprint, hours or Jira counterpart on a project,
so the simulator adds a simulator-only property `x-console` with the fictitious summary the
console shows; the real reader computes those values in a later epic (E4/E6)."""

import re

from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer
from tools.sim.seed import load_seed

WELL_FORMED = "wellFormed"


def _project(raw: dict[str, object]) -> dict[str, object]:
    summary = raw.get("console", {})
    return {
        "id": raw["id"],
        "name": raw["name"],
        "description": summary.get("description", "") if isinstance(summary, dict) else "",
        "state": WELL_FORMED,
        "visibility": "private",
        "x-console": summary,
    }


def _list(_request: Request, match: re.Match[str]) -> Response:
    organisation = next(
        (o for o in load_seed()["organisations"] if o["name"] == match["org"]), None
    )
    if organisation is None:
        return Response(HTTP_NOT_FOUND, {"message": "organisation not found"})
    value = [_project(p) for p in organisation["projects"]]
    return Response(HTTP_OK, {"count": len(value), "value": value})


def register(server: SimServer) -> None:
    server.route("GET", r"/(?P<org>[^/]+)/_apis/projects", _list)
