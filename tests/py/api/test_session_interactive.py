"""REQ-AUT-014 (API side): where a real sign-in is configured, `POST /session` waits for the
interactive sign-in and answers success, cancellation and timeout distinctly; the source token
never reaches the answer. Doubles only (Art. VIII); the real sign-in is H-05/H-06."""

from datetime import UTC, datetime, timedelta
from http import HTTPStatus

import pytest
from adopm_api.session_routes import session_router
from adopm_api.sessions import SessionStore
from adopm_auth.acquire import AcquireResult, Outcome
from adopm_core.credentials import AccessToken
from fastapi import FastAPI
from fastapi.testclient import TestClient

SOURCE_VALUE = "valor-de-ejemplo-0003"
UNUSED_ISSUER = "http://127.0.0.1:1"


def client_for(result: AcquireResult) -> tuple[TestClient, SessionStore]:
    store = SessionStore()
    app = FastAPI()
    app.include_router(session_router(store, UNUSED_ISSUER, interactive=lambda: result))
    return TestClient(app, base_url="http://127.0.0.1"), store


def test_REQ_AUT_014_success_opens_a_session_with_the_token_kept_inside() -> None:
    token = AccessToken(SOURCE_VALUE, datetime.now(UTC) + timedelta(hours=1))
    client, store = client_for(AcquireResult(Outcome.SUCCESS, token))
    response = client.post("/session")
    assert response.status_code == HTTPStatus.OK
    session = response.json()["sessionToken"]
    assert store.source_token(session) == SOURCE_VALUE
    assert SOURCE_VALUE not in response.text


@pytest.mark.parametrize(
    ("outcome", "status", "error"),
    [
        (Outcome.CANCELLED, HTTPStatus.CONFLICT, "sign_in_cancelled"),
        (Outcome.TIMED_OUT, HTTPStatus.GATEWAY_TIMEOUT, "sign_in_timeout"),
    ],
)
def test_REQ_AUT_014_cancellation_and_timeout_answer_their_own_error(
    outcome: Outcome, status: HTTPStatus, error: str
) -> None:
    client, _ = client_for(AcquireResult(outcome))
    response = client.post("/session")
    assert response.status_code == status
    assert response.json() == {"error": error}
