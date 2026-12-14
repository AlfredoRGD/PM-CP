"""Jira Cloud simulator: current user, paginated search, issues (SPEC-SIM-1, REQ-SIM-012).

Shapes follow the Jira Cloud REST API v3 reference (fetched pages were navigation-only, so the
field-level shapes below are "supuesto documentado", from the reference's public examples):
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-myself/
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-search/
  (GET /rest/api/3/search/jql: `nextPageToken`, `maxResults`, `fields`; reply `issues`,
  `nextPageToken`, `isLast`; the token is absent on the last page. `jql` is accepted and
  ignored: supuesto documentado.)
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-workflow-statuses/
  and its siblings -issue-priorities/, -issue-types/, -issue-fields/ (plain arrays of
  {id, name, ...}; supuesto documentado)
- https://developer.atlassian.com/cloud/jira/software/rest/api-group-board/ and -sprint/ (paged
  `{maxResults, startAt, isLast, values}`; sprint `state` is future|active|closed; the board's
  single page is supuesto documentado)
- Errors use `{"errorMessages": [...], "errors": {}}`.

The common server drops the query string before routing, so this server keeps it in the path
and the routes match it."""

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

from tools.sim.common import (
    HTTP_METHODS,
    HTTP_NOT_FOUND,
    HTTP_OK,
    LOOPBACK,
    Handler,
    Request,
    Response,
    SimServer,
    health,
)

SEED_FILE = Path(__file__).parent.parent / "seed" / "jira.json"
HTTP_BAD_REQUEST = 400
HTTP_FORBIDDEN = 403
WRITE_METHODS = ("POST", "PUT", "PATCH", "DELETE")
DEFAULT_PAGE_SIZE = 50
TOKEN_PREFIX = "page-"  # opaque to clients; carries the offset of the next issue
METADATA_ROUTES = {
    "status": "statuses",
    "priority": "priorities",
    "issuetype": "issueTypes",
    "field": "fields",
}
QUERY = r"(?:\?(?P<query>.*))?"


def load_jira_seed() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    return data


def error(status: int, message: str) -> Response:
    return Response(status, {"errorMessages": [message], "errors": {}})


def render_issue(raw: dict[str, Any], seed: dict[str, Any]) -> dict[str, Any]:
    by_name = {
        "status": {s["name"]: s for s in seed["statuses"]},
        "priority": {p["name"]: p for p in seed["priorities"]},
        "issuetype": {t["name"]: t for t in seed["issueTypes"]},
    }
    sprint = next((s for s in seed["sprints"] if s["id"] == raw["sprint"]), None)
    fields = {
        "summary": raw["summary"],
        "status": by_name["status"][raw["status"]],
        "priority": by_name["priority"][raw["priority"]],
        "issuetype": by_name["issuetype"][raw["issuetype"]],
        "assignee": {"displayName": raw["assignee"]},
        "customfield_10020": [sprint] if sprint else [],
    }
    return {"id": raw["id"], "key": raw["key"], "fields": fields}


def select_fields(issue: dict[str, Any], requested: str | None) -> dict[str, Any]:
    if not requested:
        return issue
    wanted = set(requested.split(","))
    return {**issue, "fields": {k: v for k, v in issue["fields"].items() if k in wanted}}


def query_of(match: re.Match[str]) -> dict[str, list[str]]:
    return parse_qs(match.group("query") or "")


def first(query: dict[str, list[str]], name: str) -> str | None:
    return query[name][0] if name in query else None


def parse_offset(token: str | None) -> int | None:
    if token is None:
        return 0
    if token.startswith(TOKEN_PREFIX) and token[len(TOKEN_PREFIX) :].isdigit():
        return int(token[len(TOKEN_PREFIX) :])
    return None


class JiraServer(SimServer):
    """SimServer that routes on path plus query string (see module docstring)."""

    def start(self, port: int = 0) -> int:
        sim = self

        class _Handler(BaseHTTPRequestHandler):
            def _serve(self) -> None:
                length = int(self.headers.get("Content-Length") or 0)
                headers = {key.lower(): value for key, value in self.headers.items()}
                request = Request(self.command, self.path, headers, self.rfile.read(length))
                response = sim.dispatch(request)
                payload = json.dumps(response.body).encode()
                self.send_response(response.status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *_args: Any) -> None:
                """Keep test output quiet."""

        for verb in HTTP_METHODS:
            setattr(_Handler, f"do_{verb}", _Handler._serve)

        self._server = ThreadingHTTPServer((LOOPBACK, port), _Handler)
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return int(self._server.server_address[1])


class JiraHandlers:
    """Read handlers over the seed."""

    def __init__(self, seed: dict[str, Any]) -> None:
        self.seed = seed
        self.writes = 0

    def myself(self, _request: Request, _match: re.Match[str]) -> Response:
        return Response(HTTP_OK, self.seed["user"])

    def listing(self, key: str) -> Handler:
        def handler(_request: Request, _match: re.Match[str]) -> Response:
            return Response(HTTP_OK, self.seed[key])

        return handler

    def search(self, _request: Request, match: re.Match[str]) -> Response:
        query = query_of(match)
        offset = parse_offset(first(query, "nextPageToken"))
        size = first(query, "maxResults")
        if offset is None or (size is not None and not size.isdigit()):
            return error(HTTP_BAD_REQUEST, "Invalid nextPageToken or maxResults.")
        limit = int(size) if size else DEFAULT_PAGE_SIZE
        issues = self.seed["issues"]
        body: dict[str, Any] = {
            "issues": [
                select_fields(render_issue(raw, self.seed), first(query, "fields"))
                for raw in issues[offset : offset + limit]
            ],
            "isLast": offset + limit >= len(issues),
        }
        if not body["isLast"]:
            body["nextPageToken"] = f"{TOKEN_PREFIX}{offset + limit}"
        return Response(HTTP_OK, body)

    def issue(self, _request: Request, match: re.Match[str]) -> Response:
        key = match.group("key").upper()
        raw = next((i for i in self.seed["issues"] if i["key"] == key), None)
        if raw is None:
            return error(HTTP_NOT_FOUND, "Issue does not exist or you do not have permission.")
        rendered = render_issue(raw, self.seed)
        return Response(HTTP_OK, select_fields(rendered, first(query_of(match), "fields")))

    def reject_write(self, _request: Request, _match: re.Match[str]) -> Response:
        """Jira is read-only (Art. VII, REQ-SIM-013): refuse, count, touch nothing."""
        self.writes += 1
        return error(HTTP_FORBIDDEN, "This simulator is read-only; the write was rejected.")

    def write_count(self, _request: Request, _match: re.Match[str]) -> Response:
        """Test-only route: how many writes were rejected."""
        return Response(HTTP_OK, {"writes": self.writes})

    def board_sprints(self, _request: Request, _match: re.Match[str]) -> Response:
        values = self.seed["sprints"]
        page = {"maxResults": len(values), "startAt": 0, "isLast": True, "values": values}
        return Response(HTTP_OK, page)

    def sprint(self, _request: Request, match: re.Match[str]) -> Response:
        found = next((s for s in self.seed["sprints"] if str(s["id"]) == match.group("id")), None)
        if found is None:
            return error(HTTP_NOT_FOUND, "Sprint does not exist or you do not have permission.")
        return Response(HTTP_OK, found)


def create_jira_server(seed: dict[str, Any] | None = None) -> JiraServer:
    handlers = JiraHandlers(seed if seed is not None else load_jira_seed())
    server = JiraServer()
    server.route("GET", r"/health", health)
    server.route("GET", rf"/rest/api/3/myself{QUERY}", handlers.myself)
    server.route("GET", rf"/rest/api/3/search/jql{QUERY}", handlers.search)
    server.route("GET", rf"/rest/api/3/issue/(?P<key>[A-Za-z0-9-]+){QUERY}", handlers.issue)
    for path, key in METADATA_ROUTES.items():
        server.route("GET", rf"/rest/api/3/{path}{QUERY}", handlers.listing(key))
    server.route("GET", rf"/rest/agile/1.0/board/\d+/sprint{QUERY}", handlers.board_sprints)
    server.route("GET", rf"/rest/agile/1.0/sprint/(?P<id>\d+){QUERY}", handlers.sprint)
    server.route("GET", r"/__sim/write-count", handlers.write_count)
    for method in WRITE_METHODS:
        server.route(method, r".*", handlers.reject_write)
    return server
