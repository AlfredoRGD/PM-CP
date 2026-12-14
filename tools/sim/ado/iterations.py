"""Iterations: classification nodes and team iterations (SPEC-SIM-1, REQ-SIM-008).

Create a node: POST {org}/{project}/_apis/wit/classificationnodes/Iterations/{path}, body
{name, attributes{startDate, finishDate}}, answers 201 with the node
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/classification-nodes/create-or-update?view=azure-devops-rest-7.1
Add to a team: POST {org}/{project}/{team}/_apis/work/teamsettings/iterations, body {id}
https://learn.microsoft.com/en-us/rest/api/azure/devops/work/iterations/post-team-iteration?view=azure-devops-rest-7.1
List: GET the same URL, answers {values: [{id, name, attributes, url}]}
https://learn.microsoft.com/en-us/rest/api/azure/devops/work/iterations/list?view=azure-devops-rest-7.1
The `{team}` segment is optional; without it the project's first team is used. Supuestos
documentados: only the Iterations structure group exists (Areas answers 404); a duplicate
sibling name answers 409 and adding an already-added iteration answers 409 (the pages do not
state those codes); adding answers 200 as the page's status table says (its sample says 201);
`$timeframe` is not supported (the server strips the query string)."""

import json
import re
import uuid
from typing import Any
from urllib.parse import unquote

from tools.sim.ado import capacity
from tools.sim.ado.sprintdata import (
    PROJECT_BASE,
    ROOT,
    TEAM,
    IterationNode,
    ProjectData,
    Sprints,
)
from tools.sim.ado.state import AdoState
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer

HTTP_CREATED = 201
HTTP_CONFLICT = 409
GROUP = "Iterations"


def _node_body(node: IterationNode, request: Request, project: str) -> dict[str, Any]:
    host = request.headers.get("host", "127.0.0.1")
    segments = node.path.removeprefix("\\").split("\\")[2:]
    tail = "/".join(segments)
    return {
        "identifier": node.identifier,
        "name": node.name,
        "structureType": "iteration",
        "hasChildren": False,
        "path": node.path,
        "attributes": node.attributes,
        "url": f"http://{host}/{project}/_apis/wit/classificationNodes/{GROUP}/{tail}",
    }


def _team_iteration(node: IterationNode, request: Request, project: str, team: str) -> Any:
    host = request.headers.get("host", "127.0.0.1")
    return {
        "id": node.identifier,
        "name": node.name,
        "path": node.team_path,
        "attributes": node.attributes,
        "url": f"http://{host}/{project}/{team}/_apis/work/teamsettings/iterations/{node.identifier}",
    }


def _find_parent(data: ProjectData, tail: str) -> str | None:
    """Classification path of the parent named by the URL tail, or None when it is unknown."""
    root = f"\\{data.name}\\{ROOT}"
    path = "".join(f"\\{segment}" for segment in unquote(tail).split("/") if segment)
    full = root + path
    known = {root, *(node.path for node in data.nodes.values())}
    return full if full in known else None


class _Iterations:
    def __init__(self, sprints: Sprints) -> None:
        self.sprints = sprints

    def create_node(self, request: Request, match: re.Match[str]) -> Response:
        data = self.sprints.project(match)
        if data is None or match["group"] != GROUP:
            return Response(HTTP_NOT_FOUND, {"message": "classification node not found"})
        parent = _find_parent(data, match["path"] or "")
        if parent is None:
            return Response(HTTP_NOT_FOUND, {"message": "parent node not found"})
        body = json.loads(request.body or b"{}")
        path = f"{parent}\\{body['name']}"
        if any(node.path == path for node in data.nodes.values()):
            return Response(HTTP_CONFLICT, {"message": "a node with that name exists"})
        node = IterationNode(str(uuid.uuid4()), body["name"], path)
        node.attributes = {**node.attributes, **body.get("attributes", {})}
        data.nodes[node.identifier] = node
        return Response(HTTP_CREATED, _node_body(node, request, match["org"]))

    def list_team(self, request: Request, match: re.Match[str]) -> Response:
        found = self.sprints.team(match)
        if found is None:
            return Response(HTTP_NOT_FOUND, {"message": "team not found"})
        data, team = found
        values = [
            _team_iteration(data.nodes[i], request, match["org"], team.id) for i in team.iterations
        ]
        return Response(HTTP_OK, {"values": values})

    def add_to_team(self, request: Request, match: re.Match[str]) -> Response:
        found = self.sprints.team(match)
        if found is None:
            return Response(HTTP_NOT_FOUND, {"message": "team not found"})
        data, team = found
        identifier = json.loads(request.body or b"{}").get("id")
        if identifier not in data.nodes:
            return Response(HTTP_NOT_FOUND, {"message": "iteration not found"})
        if identifier in team.iterations:
            return Response(HTTP_CONFLICT, {"message": "iteration already in the team"})
        team.iterations.append(identifier)
        node = data.nodes[identifier]
        return Response(HTTP_OK, _team_iteration(node, request, match["org"], team.id))


def register(server: SimServer, state: AdoState) -> None:
    sprints = Sprints(state)
    handlers = _Iterations(sprints)
    nodes = PROJECT_BASE + r"/_apis/wit/classificationnodes/(?P<group>[^/]+)(?:/(?P<path>.+))?"
    server.route("POST", nodes, handlers.create_node)
    team_iterations = PROJECT_BASE + TEAM + r"/_apis/work/teamsettings/iterations"
    server.route("GET", team_iterations, handlers.list_team)
    server.route("POST", team_iterations, handlers.add_to_team)
    capacity.register(server, sprints)
