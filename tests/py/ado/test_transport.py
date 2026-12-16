"""REQ-STO-005: the Azure DevOps transport sets a timeout and a request id and redacts tokens."""

import base64
import logging

import httpx
import pytest
from adopm_ado.transport import AdoTransport, AdoTransportError

CREDENTIAL = "tok-secreto-de-ejemplo"
TIMEOUT = 7.5


def make(handler: httpx.MockTransport, token: str | None = CREDENTIAL) -> AdoTransport:
    return AdoTransport("https://ado.ejemplo.test", token, timeout=TIMEOUT, transport=handler)


def test_REQ_STO_005_every_request_carries_a_timeout_and_a_distinct_request_id() -> None:
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"ok": True})

    transport = make(httpx.MockTransport(handle))
    assert transport.get_json("/org/_apis/projects") == {"ok": True}
    transport.get_json("/org/_apis/projects")
    assert all(r.extensions["timeout"]["read"] == TIMEOUT for r in seen)
    ids = [r.headers["X-Request-Id"] for r in seen]
    assert all(ids) and ids[0] != ids[1]


def test_REQ_STO_005_the_token_is_sent_as_basic_but_never_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    basic = base64.b64encode(f":{CREDENTIAL}".encode()).decode()

    def handle(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == f"Basic {basic}"
        return httpx.Response(200, json={})

    with caplog.at_level(logging.DEBUG):
        make(httpx.MockTransport(handle)).get_json("/org/_apis/projects")
    assert caplog.records
    assert CREDENTIAL not in caplog.text and basic not in caplog.text


def test_REQ_STO_005_a_timeout_ends_the_call_without_leaking_the_token(
    caplog: pytest.LogCaptureFixture,
) -> None:
    def handle(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout(f"slow {CREDENTIAL}", request=request)

    with caplog.at_level(logging.DEBUG), pytest.raises(AdoTransportError) as failure:
        make(httpx.MockTransport(handle)).get_json("/org/_apis/projects")
    assert CREDENTIAL not in str(failure.value) and CREDENTIAL not in caplog.text


def test_REQ_STO_005_an_error_status_fails_explicitly() -> None:
    transport = make(httpx.MockTransport(lambda r: httpx.Response(503)), token=None)
    with pytest.raises(AdoTransportError, match="503"):
        transport.get_json("/org/_apis/projects")
