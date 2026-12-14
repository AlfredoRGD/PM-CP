"""Pull requests linked to work items (SPEC-SIM-1, REQ-SIM-009).

Official shapes (API 7.1): a pull request is {pullRequestId, status, title, repository{id, name},
sourceRefName, targetRefName, url}
https://learn.microsoft.com/en-us/rest/api/azure/devops/git/pull-requests/get-pull-request?view=azure-devops-rest-7.1
and a pull request's work items are {count, value: [{id (string), url}]}
https://learn.microsoft.com/en-us/rest/api/azure/devops/git/pull-request-work-items/list?view=azure-devops-rest-7.1
A work item links to a pull request with an `ArtifactLink` relation whose url is
vstfs:///Git/PullRequestId/{projectId}%2F{repositoryId}%2F{pullRequestId} and attribute
name "Pull Request" (link type: https://learn.microsoft.com/en-us/azure/devops/boards/queries/link-type-reference).
Supuestos documentados: the official way to see an item's links is `$expand=relations` on the
item, which needs a query string the server strips, so the simulator adds
GET {org}/{project}/_apis/wit/workItems/{id}/pullrequests answering {count, value: [relation
+ pullRequest]}; only merged (status completed) pull requests are listed, as the spec says an
unmerged item shows none (real Azure DevOps links active pull requests too)."""

import re
from typing import Any

from tools.sim.ado.state import AdoState
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer
from tools.sim.seed import load_seed

MERGED = "completed"
PROJECT_BASE = r"/(?P<org>[^/]+)/(?P<project>[^/]+)/_apis"
REPOSITORY = PROJECT_BASE + r"/git/repositories/(?P<repo>[^/]+)"


def _pull_request(raw: dict[str, Any], request: Request, org: str) -> dict[str, Any]:
    host = request.headers.get("host", "127.0.0.1")
    repository = raw["repository"]
    return {
        "pullRequestId": raw["id"],
        "status": raw["status"],
        "title": raw["title"],
        "repository": repository,
        "sourceRefName": raw["sourceRefName"],
        "targetRefName": raw["targetRefName"],
        "url": f"http://{host}/{org}/_apis/git/repositories/{repository['id']}"
        f"/pullRequests/{raw['id']}",
    }


def _relation(raw: dict[str, Any], project_id: str, pull_request: dict[str, Any]) -> Any:
    artifact = f"{project_id}%2F{raw['repository']['id']}%2F{raw['id']}"
    return {
        "rel": "ArtifactLink",
        "url": f"vstfs:///Git/PullRequestId/{artifact}",
        "attributes": {"name": "Pull Request"},
        "pullRequest": pull_request,
    }


def _envelope(value: list[Any]) -> Response:
    return Response(HTTP_OK, {"count": len(value), "value": value})


class _PullRequests:
    def __init__(self, state: AdoState) -> None:
        self.state = state
        self.by_project: dict[str, list[dict[str, Any]]] = {
            project["id"]: project.get("pullRequests", [])
            for org in load_seed()["organisations"]
            for project in org["projects"]
        }

    def _find(self, match: re.Match[str]) -> dict[str, Any] | None:
        project = self.state.project(match["org"], match["project"])
        found = self.by_project.get(project.id, []) if project else []
        wanted = int(match["id"])
        return next(
            (r for r in found if r["id"] == wanted and r["repository"]["id"] == match["repo"]),
            None,
        )

    def of_item(self, request: Request, match: re.Match[str]) -> Response:
        project = self.state.project(match["org"], match["project"])
        if project is None or int(match["id"]) not in project.items:
            return Response(HTTP_NOT_FOUND, {"message": "work item not found"})
        merged = [
            raw
            for raw in self.by_project.get(project.id, [])
            if raw["status"] == MERGED and int(match["id"]) in raw["workItems"]
        ]
        return _envelope(
            [
                _relation(raw, project.id, _pull_request(raw, request, match["org"]))
                for raw in merged
            ]
        )

    def get(self, request: Request, match: re.Match[str]) -> Response:
        raw = self._find(match)
        if raw is None:
            return Response(HTTP_NOT_FOUND, {"message": "pull request not found"})
        return Response(HTTP_OK, _pull_request(raw, request, match["org"]))

    def work_items(self, request: Request, match: re.Match[str]) -> Response:
        raw = self._find(match)
        if raw is None:
            return Response(HTTP_NOT_FOUND, {"message": "pull request not found"})
        host = request.headers.get("host", "127.0.0.1")
        refs = [
            {"id": str(item), "url": f"http://{host}/{match['org']}/_apis/wit/workItems/{item}"}
            for item in raw["workItems"]
        ]
        return _envelope(refs)


def register(server: SimServer, state: AdoState) -> None:
    handlers = _PullRequests(state)
    server.route("GET", PROJECT_BASE + r"/wit/workItems/(?P<id>\d+)/pullrequests", handlers.of_item)
    pull_request = REPOSITORY + r"/(?i:pullrequests)/(?P<id>\d+)"
    server.route("GET", pull_request, handlers.get)
    server.route("GET", pull_request + "/workitems", handlers.work_items)
