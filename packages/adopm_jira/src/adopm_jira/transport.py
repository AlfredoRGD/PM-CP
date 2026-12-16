"""Jira HTTP transport, read-only (SPEC-STORE-1, REQ-STO-009, Constitution Art. VII, ADR-0010).

Only GET on an allow-list of routes can leave the client; anything else fails locally.
Errors are builtin exceptions on purpose: a custom Exception subclass would expose the inherited
`add_note` and trip the write-verb check of REQ-PY-006. PermissionError = refused locally;
ConnectionError = the call failed."""

import re
from typing import Any

import httpx

DEFAULT_TIMEOUT_SECONDS = 10.0
ALLOWED_METHODS = frozenset({"GET"})
# Supuesto documentado: Jira Cloud REST v3 and Agile 1.0 routes; ids are restricted to
# [A-Za-z0-9-] so a path cannot climb out of the list or carry a host or query.
ALLOWED_ROUTES = tuple(
    re.compile(pattern)
    for pattern in (
        r"/rest/api/3/search/jql",
        r"/rest/api/3/issue/[A-Za-z0-9-]+",
        r"/rest/api/3/(status|priority|issuetype|field)",
        r"/rest/agile/1\.0/board/\d+/sprint",
        r"/rest/agile/1\.0/sprint/\d+",
    )
)


class JiraTransport:
    def __init__(
        self,
        base_url: str,
        *,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._client = httpx.Client(base_url=base_url, timeout=timeout, transport=transport)

    def request(
        self, method: str, path: str, params: dict[str, str] | None = None
    ) -> httpx.Response:
        if method.upper() not in ALLOWED_METHODS:
            raise PermissionError(f"{method}: Jira is read-only")
        if not any(route.fullmatch(path) for route in ALLOWED_ROUTES):
            raise PermissionError(f"{path}: route not allowed")
        try:
            return self._client.request("GET", path, params=params)
        except httpx.HTTPError as error:
            raise ConnectionError(f"GET {path}: {error}") from None

    def get_json(self, path: str, params: dict[str, str] | None = None) -> Any:
        response = self.request("GET", path, params)
        if response.is_error:
            raise ConnectionError(f"GET {path}: status {response.status_code}")
        return response.json()
