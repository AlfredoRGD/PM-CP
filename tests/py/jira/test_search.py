"""REQ-STO-010: the Jira reader walks search results with nextPageToken and reads issues."""

import httpx
import pytest
from adopm_jira.search import read_issue, search_issues
from adopm_jira.transport import JiraTransport

from tools.sim.common import Request
from tools.sim.jira.app import create_jira_server

PAGE_SIZE = 3
TOTAL_ISSUES = 7  # the seed has seven issues: pages of 3, 3 and 1
PAGES = 3


class Wire:
    """The Jira simulator answering in-process through a mock transport (no sockets)."""

    def __init__(self) -> None:
        self.sim = create_jira_server()
        self.sent: list[httpx.Request] = []
        self.transport = JiraTransport(
            "https://jira.ejemplo.test", transport=httpx.MockTransport(self.handle)
        )

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.sent.append(request)
        path = request.url.raw_path.decode()
        answer = self.sim.dispatch(Request(request.method, path, {}, request.content))
        return httpx.Response(answer.status, json=answer.body)


def test_REQ_STO_010_search_walks_three_pages_without_duplicates() -> None:
    wire = Wire()
    issues = list(search_issues(wire.transport, "project = R", page_size=PAGE_SIZE))
    keys = [issue["key"] for issue in issues]
    assert len(keys) == TOTAL_ISSUES
    assert len(set(keys)) == TOTAL_ISSUES
    assert len(wire.sent) == PAGES
    assert "nextPageToken" not in wire.sent[0].url.params
    assert wire.sent[1].url.params["nextPageToken"] == "page-3"


def test_REQ_STO_010_search_requests_only_the_asked_fields() -> None:
    wire = Wire()
    issues = list(search_issues(wire.transport, "project = R", fields=("summary", "status")))
    assert set(issues[0]["fields"]) == {"summary", "status"}
    assert wire.sent[0].url.params["fields"] == "summary,status"


def test_REQ_STO_010_read_issue_returns_the_issue() -> None:
    wire = Wire()
    issue = read_issue(wire.transport, "R-12")
    assert issue["key"] == "R-12"
    assert issue["fields"]["summary"] == "R-12 (ejemplo)"


def test_REQ_STO_010_read_issue_unknown_key_fails_as_connection_error() -> None:
    with pytest.raises(ConnectionError, match="404"):
        read_issue(Wire().transport, "R-999")
