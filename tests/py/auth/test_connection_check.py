"""REQ-AUT-008 / REQ-AUT-009: a connection check returns status, latency and reason, and an
operation that needs a connection does not start when it is not usable. Failures are forced
with the simulator (and tiny simulator-style servers); fictitious values only (Art. VIII)."""

import base64
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from adopm_auth.check import (
    ConnectionCheck,
    ConnectionNotUsableError,
    ConnectionStatus,
    check_connection,
    requires_connection,
)

from tools.sim.ado.app import create_ado_server
from tools.sim.common import HTTP_OK, Response, SimServer
from tools.sim.tokens.registry import READ, TokenRegistry

PROJECTS = "/org-a-ejemplo/_apis/projects"
UNUSED_PORT_URL = "http://127.0.0.1:1"
UNKNOWN_CREDENTIAL = "inventado"
HTTP_FORBIDDEN = 403
HTTP_SERVER_ERROR = 500
MILLISECONDS = 1000
ARGUMENT = 21


def basic(token: str) -> str:
    return "Basic " + base64.b64encode(f":{token}".encode()).decode()


class Fixed:
    """A tiny server whose one route always answers `status` (a forced failure)."""

    def __init__(self, status: int) -> None:
        self.server = SimServer()
        self.server.route("GET", PROJECTS, lambda _r, _m: Response(status, {"message": "forzado"}))
        self.url = f"http://127.0.0.1:{self.server.start()}"


@pytest.fixture
def forced() -> Iterator[Callable[[int], str]]:
    started: list[Fixed] = []

    def start(status: int) -> str:
        fixed = Fixed(status)
        started.append(fixed)
        return fixed.url

    yield start
    for fixed in started:
        fixed.server.stop()


def test_REQ_AUT_008_a_valid_token_against_the_simulator_is_ok() -> None:
    registry = TokenRegistry()
    server = create_ado_server(registry)
    try:
        url = f"http://127.0.0.1:{server.start()}{PROJECTS}"
        result = check_connection(url, basic(registry.issue(READ)))
    finally:
        server.stop()
    assert result.status is ConnectionStatus.OK
    assert result.reason is None
    assert result.latency_ms >= 0


def test_REQ_AUT_008_a_token_the_simulator_does_not_know_is_expired() -> None:
    registry = TokenRegistry()
    server = create_ado_server(registry)
    try:
        url = f"http://127.0.0.1:{server.start()}{PROJECTS}"
        result = check_connection(url, basic(UNKNOWN_CREDENTIAL))
    finally:
        server.stop()
    assert result.status is ConnectionStatus.EXPIRED
    assert result.reason


def test_REQ_AUT_008_a_forbidden_answer_is_denied(forced: Callable[[int], str]) -> None:
    result = check_connection(forced(HTTP_FORBIDDEN) + PROJECTS, basic(UNKNOWN_CREDENTIAL))
    assert result.status is ConnectionStatus.DENIED
    assert result.reason


def test_REQ_AUT_008_an_unreachable_source_is_offline() -> None:
    result = check_connection(UNUSED_PORT_URL + PROJECTS, basic(UNKNOWN_CREDENTIAL))
    assert result.status is ConnectionStatus.OFFLINE
    assert result.reason


def test_REQ_AUT_008_a_server_error_leaves_the_connection_unverified(
    forced: Callable[[int], str],
) -> None:
    result = check_connection(forced(HTTP_SERVER_ERROR) + PROJECTS, basic(UNKNOWN_CREDENTIAL))
    assert result.status is ConnectionStatus.UNVERIFIED
    assert result.reason


def test_REQ_AUT_008_latency_is_measured_in_milliseconds_with_the_injected_clock(
    forced: Callable[[int], str],
) -> None:
    ticks = iter([10.0, 10.25])
    result = check_connection(
        forced(HTTP_OK) + PROJECTS, basic(UNKNOWN_CREDENTIAL), clock=lambda: next(ticks)
    )
    assert result.latency_ms == 0.25 * MILLISECONDS


def test_REQ_AUT_008_no_reason_carries_the_token(forced: Callable[[int], str]) -> None:
    for status in (HTTP_FORBIDDEN, HTTP_SERVER_ERROR):
        result = check_connection(forced(status) + PROJECTS, basic("valor-de-ejemplo"))
        assert "valor-de-ejemplo" not in (result.reason or "")


def down(status: ConnectionStatus) -> Callable[[], ConnectionCheck]:
    return lambda: ConnectionCheck(status, 1.0, None if status is ConnectionStatus.OK else "caida")


def test_REQ_AUT_009_an_operation_does_not_start_when_the_connection_is_down() -> None:
    started: list[str] = []

    @requires_connection(down(ConnectionStatus.OFFLINE))
    def operation(item: str) -> None:
        started.append(item)

    with pytest.raises(ConnectionNotUsableError) as refused:
        operation("trabajo-ejemplo")
    assert started == []
    assert refused.value.check.status is ConnectionStatus.OFFLINE


def test_REQ_AUT_009_an_operation_with_a_usable_connection_runs_and_returns() -> None:
    @requires_connection(down(ConnectionStatus.OK))
    def operation(value: int) -> Any:
        return value * 2

    assert operation(ARGUMENT) == ARGUMENT * 2
