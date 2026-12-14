"""REQ-API-008: sign-in obtains a read token from the simulator's issuer and returns a session
token; sign-out invalidates it; no issued token appears in a response or a log."""

import logging
from collections.abc import Iterator
from http import HTTPStatus

import pytest
from adopm_api.app import DEFAULT_ISSUER_URL, create_app
from fastapi.testclient import TestClient

from tools.sim.tokens.app import create_token_server
from tools.sim.tokens.registry import READ, TokenRegistry

SESSION_FIELDS = {"displayName", "initials", "organization", "secondFactorDone"}
UNUSED_PORT_URL = "http://127.0.0.1:1"


class RecordingRegistry(TokenRegistry):
    def __init__(self) -> None:
        super().__init__()
        self.issued: list[str] = []

    def issue(self, scope: str) -> str:
        token = super().issue(scope)
        self.issued.append(token)
        return token


class Issuer:
    def __init__(self) -> None:
        self.registry = RecordingRegistry()
        self.server = create_token_server(self.registry)
        self.url = f"http://127.0.0.1:{self.server.start()}"

    @property
    def issued(self) -> list[str]:
        return self.registry.issued


@pytest.fixture
def issuer() -> Iterator[Issuer]:
    running = Issuer()
    yield running
    running.server.stop()


def client_for(url: str) -> TestClient:
    return TestClient(create_app(issuer_url=url), base_url="http://127.0.0.1")


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def sign_in(client: TestClient) -> str:
    response = client.post("/session")
    assert response.status_code == HTTPStatus.OK
    return str(response.json()["sessionToken"])


def test_REQ_API_008_the_default_issuer_is_the_one_of_pnpm_sim() -> None:
    assert DEFAULT_ISSUER_URL == "http://127.0.0.1:8103"


def test_REQ_API_008_sign_in_asks_the_issuer_for_a_read_token(issuer: Issuer) -> None:
    sign_in(client_for(issuer.url))
    assert [issuer.registry.scope_of(token) for token in issuer.issued] == [READ]


def test_REQ_API_008_sign_in_returns_a_session_in_the_shape_of_the_front(issuer: Issuer) -> None:
    body = client_for(issuer.url).post("/session").json()
    assert body.keys() >= SESSION_FIELDS
    assert body["secondFactorDone"] is True
    assert body["sessionToken"] not in issuer.issued


def test_REQ_API_008_the_session_token_opens_the_current_session(issuer: Issuer) -> None:
    client = client_for(issuer.url)
    token = sign_in(client)
    response = client.get("/session", headers=bearer(token))
    assert response.status_code == HTTPStatus.OK
    assert response.json().keys() == SESSION_FIELDS


def test_REQ_API_008_sign_out_makes_the_session_token_stop_working(issuer: Issuer) -> None:
    client = client_for(issuer.url)
    token = sign_in(client)
    assert client.delete("/session", headers=bearer(token)).status_code == HTTPStatus.OK
    assert client.get("/session", headers=bearer(token)).status_code == HTTPStatus.UNAUTHORIZED


def test_REQ_API_008_no_issued_token_appears_in_a_response_or_a_log(
    issuer: Issuer, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    client = client_for(issuer.url)
    token = sign_in(client)
    bodies = [
        client.post("/session").text,
        client.get("/session", headers=bearer(token)).text,
        client.delete("/session", headers=bearer(token)).text,
    ]
    assert issuer.issued
    visible = " ".join(bodies) + caplog.text
    assert all(issued not in visible for issued in issuer.issued)


def test_REQ_API_008_an_unreachable_issuer_answers_bad_gateway() -> None:
    response = client_for(UNUSED_PORT_URL).post("/session")
    assert response.status_code == HTTPStatus.BAD_GATEWAY


def test_REQ_API_008_the_issuer_token_is_not_in_the_projects_answer_or_the_logs(
    issuer: Issuer, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    client = client_for(issuer.url)
    opened = client.post("/session").json()
    client.headers["Authorization"] = f"Bearer {opened['sessionToken']}"
    # The default reader points at a simulator that is not running here: the 502 path.
    response = client.get("/portfolio/projects")
    assert response.status_code == HTTPStatus.BAD_GATEWAY
    for secret in issuer.issued:
        assert secret not in response.text
        assert secret not in caplog.text
