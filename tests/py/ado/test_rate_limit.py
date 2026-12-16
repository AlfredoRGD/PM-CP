"""REQ-STO-007: on a 429 the transport waits Retry-After, reads the limit headers and completes."""

import httpx
import pytest
from adopm_ado.transport import AdoTransport, AdoTransportError

RETRY_AFTER = 3
LIMIT = 10
REMAINING = 4
MAX_WAITS_BOUND = 20


def make(handler: httpx.MockTransport, waits: list[float]) -> AdoTransport:
    return AdoTransport("https://ado.ejemplo.test", None, transport=handler, sleep=waits.append)


def test_REQ_STO_007_waits_the_retry_after_time_and_completes() -> None:
    answers = [429, 429, 200]

    def handle(request: httpx.Request) -> httpx.Response:
        status = answers.pop(0)
        headers = (
            {"Retry-After": str(RETRY_AFTER)} if status == httpx.codes.TOO_MANY_REQUESTS else {}
        )
        return httpx.Response(status, json={"ok": True}, headers=headers)

    waits: list[float] = []
    assert make(httpx.MockTransport(handle), waits).get_json("/org/_apis/projects") == {"ok": True}
    assert waits == [RETRY_AFTER, RETRY_AFTER]


def test_REQ_STO_007_without_limiting_no_wait_occurs() -> None:
    waits: list[float] = []
    transport = make(httpx.MockTransport(lambda r: httpx.Response(200, json={})), waits)
    transport.get_json("/org/_apis/projects")
    assert waits == []


def test_REQ_STO_007_reads_the_limit_headers() -> None:
    headers = {"X-RateLimit-Limit": str(LIMIT), "X-RateLimit-Remaining": str(REMAINING)}
    transport = make(
        httpx.MockTransport(lambda r: httpx.Response(200, json={}, headers=headers)), []
    )
    transport.get_json("/org/_apis/projects")
    assert (transport.rate_limit, transport.rate_limit_remaining) == (LIMIT, REMAINING)


def test_REQ_STO_007_gives_up_after_a_bounded_number_of_waits() -> None:
    def handle(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, headers={"Retry-After": "1"})

    waits: list[float] = []
    with pytest.raises(AdoTransportError):
        make(httpx.MockTransport(handle), waits).get_json("/org/_apis/projects")
    assert 0 < len(waits) < MAX_WAITS_BOUND


def test_REQ_STO_007_post_waits_too() -> None:
    answers = [429, 200]

    def handle(request: httpx.Request) -> httpx.Response:
        status = answers.pop(0)
        return httpx.Response(status, json={"ok": 1}, headers={"Retry-After": "2"})

    waits: list[float] = []
    assert make(httpx.MockTransport(handle), waits).post_json("/p", {"ids": [1]}) == {"ok": 1}
    assert waits == [2]
