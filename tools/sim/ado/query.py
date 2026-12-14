"""WIQL subset (SPEC-SIM-1, REQ-SIM-003).

Official route: POST {org}/{project}/{team}/_apis/wit/wiql, body {"query": ...}, answer 200
with queryType, columns and workItems [{id, url}] (the team segment is optional)
https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/wiql/query-by-wiql?view=azure-devops-rest-7.1
The page documents only the 200 answer, so answering 400 to a query outside the subset is a
supuesto documentado, as is matching System.IterationPath by exact path.
Only `[Field] = 'value'` conditions joined by AND on four fields are accepted."""

import json
import re

from tools.sim.ado.state import AdoState, ProjectState
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer

HTTP_BAD_REQUEST = 400
ALLOWED_FIELDS = (
    "System.IterationPath",
    "System.State",
    "System.WorkItemType",
    "System.AssignedTo",
)
WHERE = re.compile(r"\bwhere\b(?P<conditions>.*)$", re.IGNORECASE | re.DOTALL)
CONDITION = re.compile(r"\s*\[(?P<field>[\w.]+)\]\s*=\s*'(?P<value>[^']*)'\s*")
AND = re.compile(r"\bAND\b", re.IGNORECASE)


class QueryError(ValueError):
    """The query is outside the supported subset."""


def parse_conditions(query: str) -> dict[str, str]:
    where = WHERE.search(query)
    if not where or not where["conditions"].strip():
        raise QueryError("only queries with a WHERE clause are supported")
    conditions: dict[str, str] = {}
    for part in AND.split(where["conditions"]):
        parsed = CONDITION.fullmatch(part)
        if not parsed:
            raise QueryError(f"unsupported condition: {part.strip()!r}; only [Field] = 'value'")
        if parsed["field"] not in ALLOWED_FIELDS:
            raise QueryError(f"field {parsed['field']} is not supported: use {ALLOWED_FIELDS}")
        conditions[parsed["field"]] = parsed["value"]
    return conditions


def matching_ids(project: ProjectState, conditions: dict[str, str]) -> list[int]:
    return sorted(
        item.id
        for item in project.items.values()
        if all(item.fields.get(field) == value for field, value in conditions.items())
    )


def register(server: SimServer, state: AdoState) -> None:
    def run_query(request: Request, match: re.Match[str]) -> Response:
        project = state.project(match["org"], match["project"])
        if project is None:
            return Response(HTTP_NOT_FOUND, {"message": "project not found"})
        try:
            conditions = parse_conditions(json.loads(request.body or b"{}").get("query", ""))
        except (QueryError, json.JSONDecodeError) as error:
            return Response(HTTP_BAD_REQUEST, {"message": str(error)})
        columns = [{"referenceName": "System.Id", "name": "ID"}]
        work_items = [{"id": item_id} for item_id in matching_ids(project, conditions)]
        body = {"queryType": "flat", "columns": columns, "workItems": work_items}
        return Response(HTTP_OK, body)

    server.route(
        "POST",
        r"/(?P<org>[^/]+)/(?P<project>[^/]+)(?:/[^/]+)?/_apis/wit/wiql",
        run_query,
    )
