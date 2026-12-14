"""REQ-SIM-010 / REQ-SIM-011: rate limiting and failures provoked by a test header."""

import http.client
import re
import time
from collections.abc import Iterator
from http import HTTPStatus

import pytest

from tools.sim.common import FAIL_HEADER, SimServer, health

LIMIT = 2
RETRY_AFTER = 7
TINY_DELAY = 0.2


@pytest.fixture
def server() -> Iterator[SimServer]:
    sim = SimServer()
    sim.route("GET", "/health", health)
    sim.delay_seconds = TINY_DELAY
    yield sim
    sim.stop()


def call(
    sim: SimServer, port: int, headers: dict[str, str] | None = None
) -> http.client.HTTPResponse:
    connection = http.client.HTTPConnection(f"{sim.address}:{port}")
    connection.request("GET", "/health", headers=headers or {})
    return connection.getresponse()


def test_REQ_SIM_010_without_rate_limiting_no_limit_headers_are_sent(server: SimServer) -> None:
    port = server.start()
    response = call(server, port)
    assert response.status == HTTPStatus.OK
    assert not [name for name, _ in response.getheaders() if name.lower().startswith("x-ratelimit")]
    assert response.getheader("Retry-After") is None


def test_REQ_SIM_010_limit_headers_then_429_with_retry_after(server: SimServer) -> None:
    server.enable_rate_limit(LIMIT, RETRY_AFTER)
    port = server.start()
    first = call(server, port)
    assert first.status == HTTPStatus.OK
    assert first.getheader("X-RateLimit-Limit") == str(LIMIT)
    assert first.getheader("X-RateLimit-Remaining") == str(LIMIT - 1)
    assert re.fullmatch(r"\d+", first.getheader("X-RateLimit-Reset") or "")
    assert call(server, port).getheader("X-RateLimit-Remaining") == "0"
    blocked = call(server, port)
    assert blocked.status == HTTPStatus.TOO_MANY_REQUESTS
    assert blocked.getheader("Retry-After") == str(RETRY_AFTER)
    assert blocked.getheader("X-RateLimit-Remaining") == "0"


def test_REQ_SIM_011_a_500_header_gives_a_500_and_only_that(server: SimServer) -> None:
    port = server.start()
    response = call(server, port, {FAIL_HEADER: "500"})
    assert response.status == HTTPStatus.INTERNAL_SERVER_ERROR
    assert response.getheader("Retry-After") is None
    assert call(server, port).status == HTTPStatus.OK


def test_REQ_SIM_011_a_cut_header_closes_the_connection_without_answer(server: SimServer) -> None:
    port = server.start()
    with pytest.raises((http.client.RemoteDisconnected, ConnectionError)):
        call(server, port, {FAIL_HEADER: "cut"})
    assert call(server, port).status == HTTPStatus.OK


def test_REQ_SIM_011_a_delay_header_delays_and_then_answers_normally(server: SimServer) -> None:
    port = server.start()
    started = time.monotonic()
    response = call(server, port, {FAIL_HEADER: "delay"})
    assert time.monotonic() - started >= TINY_DELAY
    assert response.status == HTTPStatus.OK


def test_REQ_SIM_011_failures_do_not_trigger_without_the_header(server: SimServer) -> None:
    port = server.start()
    started = time.monotonic()
    assert call(server, port).status == HTTPStatus.OK
    assert time.monotonic() - started < TINY_DELAY
