"""Jira search and issue reads (SPEC-STORE-1, REQ-STO-010). Read-only: GET through the transport."""

from collections.abc import Iterator, Sequence
from typing import Any

from adopm_jira.transport import JiraTransport

SEARCH_PATH = "/rest/api/3/search/jql"
DEFAULT_PAGE_SIZE = 50


def field_params(fields: Sequence[str] | None) -> dict[str, str]:
    return {"fields": ",".join(fields)} if fields else {}


def search_issues(
    transport: JiraTransport,
    jql: str,
    *,
    fields: Sequence[str] | None = None,
    page_size: int = DEFAULT_PAGE_SIZE,
) -> Iterator[dict[str, Any]]:
    """Yield every issue of the query, following `nextPageToken` until the last page."""
    params = {"jql": jql, "maxResults": str(page_size), **field_params(fields)}
    while True:
        page = transport.get_json(SEARCH_PATH, params)
        yield from page["issues"]
        token = page.get("nextPageToken")
        if page.get("isLast", token is None) or token is None:
            return
        params = {**params, "nextPageToken": token}


def read_issue(
    transport: JiraTransport, key: str, *, fields: Sequence[str] | None = None
) -> dict[str, Any]:
    issue: dict[str, Any] = transport.get_json(f"/rest/api/3/issue/{key}", field_params(fields))
    return issue
