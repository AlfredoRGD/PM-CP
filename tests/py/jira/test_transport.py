"""REQ-STO-009: the Jira transport sends only GET to allow-listed routes (Constitution Art. VII)."""

import httpx
import pytest
from adopm_jira.transport import JiraTransport

ALLOWED_ROUTES = (
    "/rest/api/3/search/jql",
    "/rest/api/3/issue/R-12",
    "/rest/api/3/status",
    "/rest/api/3/priority",
    "/rest/api/3/issuetype",
    "/rest/api/3/field",
    "/rest/agile/1.0/board/7/sprint",
    "/rest/agile/1.0/sprint/42",
)
WRITE_METHODS = ("POST", "PUT", "PATCH", "DELETE", "post", "Delete")
FORBIDDEN_ROUTES = (
    "/rest/api/3/issue",
    "/rest/api/3/issue/R-12/transitions",
    "/rest/api/3/issue/R-12/comment",
    "/rest/api/3/user",
    "/rest/api/3/issue/../user",
    "/rest/api/3/status?x=1",
    "https://otro.ejemplo.test/rest/api/3/status",
    "//otro.ejemplo.test/rest/api/3/status",
)


class Wire:
    """Counts what actually leaves the client."""

    def __init__(self) -> None:
        self.sent: list[httpx.Request] = []
        self.transport = JiraTransport(
            "https://jira.ejemplo.test", transport=httpx.MockTransport(self.handle)
        )

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.sent.append(request)
        return httpx.Response(200, json={"ok": True})


@pytest.mark.parametrize("route", ALLOWED_ROUTES)
def test_REQ_STO_009_a_get_on_an_allowed_route_is_sent(route: str) -> None:
    wire = Wire()
    assert wire.transport.get_json(route) == {"ok": True}
    assert [r.method for r in wire.sent] == ["GET"]


@pytest.mark.parametrize("method", WRITE_METHODS)
def test_REQ_STO_009_a_write_method_fails_before_leaving_the_client(method: str) -> None:
    wire = Wire()
    with pytest.raises(PermissionError, match="read-only"):
        wire.transport.request(method, "/rest/api/3/issue/R-12")
    assert wire.sent == []


@pytest.mark.parametrize("route", FORBIDDEN_ROUTES)
def test_REQ_STO_009_a_route_outside_the_list_fails_before_leaving_the_client(
    route: str,
) -> None:
    wire = Wire()
    with pytest.raises(PermissionError, match="not allowed"):
        wire.transport.get_json(route)
    assert wire.sent == []


def test_REQ_STO_009_an_error_status_fails_explicitly() -> None:
    transport = JiraTransport(
        "https://jira.ejemplo.test",
        transport=httpx.MockTransport(lambda r: httpx.Response(401)),
    )
    with pytest.raises(ConnectionError, match="401"):
        transport.get_json("/rest/api/3/status")
