"""Jira Cloud simulator: current user, paginated search, issues (SPEC-SIM-1, REQ-SIM-012).

Shapes follow the Jira Cloud REST API v3 reference (fetched pages were navigation-only, so the
field-level shapes below are "supuesto documentado", from the reference's public examples):
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-myself/
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-search/
  (GET /rest/api/3/search/jql: `nextPageToken`, `maxResults`, `fields`; reply `issues`,
  `nextPageToken`, `isLast`; the token is absent on the last page. `jql` is accepted and
  ignored: supuesto documentado.)
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/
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
    Request,
    Response,
    SimServer,
    health,
)

SEED_FILE = Path(__file__).parent.parent / "seed" / "jira.json"
HTTP_BAD_REQUEST = 400
DEFAULT_PAGE_SIZE = 50
TOKEN_PREFIX = "page-"  # opaque to clients; carries the offset of the next issue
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


def create_jira_server() -> JiraServer:
    seed = load_jira_seed()
    server = JiraServer()

    def myself(_request: Request, _match: re.Match[str]) -> Response:
        return Response(HTTP_OK, seed["user"])

    def search(_request: Request, match: re.Match[str]) -> Response:
        query = query_of(match)
        offset = parse_offset(first(query, "nextPageToken"))
        size = first(query, "maxResults")
        if offset is None or (size is not None and not size.isdigit()):
            return error(HTTP_BAD_REQUEST, "Invalid nextPageToken or maxResults.")
        limit = int(size) if size else DEFAULT_PAGE_SIZE
        page = seed["issues"][offset : offset + limit]
        body: dict[str, Any] = {
            "issues": [
                select_fields(render_issue(raw, seed), first(query, "fields")) for raw in page
            ],
            "isLast": offset + limit >= len(seed["issues"]),
        }
        if not body["isLast"]:
            body["nextPageToken"] = f"{TOKEN_PREFIX}{offset + limit}"
        return Response(HTTP_OK, body)

    def issue(_request: Request, match: re.Match[str]) -> Response:
        key = match.group("key")
        raw = next((i for i in seed["issues"] if i["key"] in (key, key.upper())), None)
        if raw is None:
            return error(
                HTTP_NOT_FOUND, "Issue does not exist or you do not have permission to see it."
            )
        rendered = render_issue(raw, seed)
        return Response(HTTP_OK, select_fields(rendered, first(query_of(match), "fields")))

    server.route("GET", r"/health", health)
    server.route("GET", rf"/rest/api/3/myself{QUERY}", myself)
    server.route("GET", rf"/rest/api/3/search/jql{QUERY}", search)
    server.route("GET", rf"/rest/api/3/issue/(?P<key>[A-Za-z0-9-]+){QUERY}", issue)
    return server
