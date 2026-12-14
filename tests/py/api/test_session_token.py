"""REQ-API-007: every request other than the health check and the sign-in needs a valid session
token sent as `Authorization: Bearer <token>`."""

from http import HTTPStatus

from adopm_api.app import create_app
from adopm_api.sessions import SessionStore
from fastapi.testclient import TestClient

PROTECTED = "/session"
WRONG_CREDENTIAL = "not-a-real-session-value"


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def client_with(store: SessionStore) -> TestClient:
    return TestClient(create_app(sessions=store), base_url="http://127.0.0.1")


def test_REQ_API_007_refuses_a_request_without_a_token() -> None:
    response = client_with(SessionStore()).get(PROTECTED)
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_REQ_API_007_refuses_a_wrong_token() -> None:
    store = SessionStore()
    store.open()
    response = client_with(store).get(PROTECTED, headers=bearer(WRONG_CREDENTIAL))
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_REQ_API_007_refuses_a_malformed_authorization_header() -> None:
    store = SessionStore()
    token = store.open()
    response = client_with(store).get(PROTECTED, headers={"Authorization": f"Basic {token}"})
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_REQ_API_007_refuses_a_closed_token() -> None:
    store = SessionStore()
    token = store.open()
    store.close(token)
    response = client_with(store).get(PROTECTED, headers=bearer(token))
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_REQ_API_007_accepts_an_open_token() -> None:
    store = SessionStore()
    token = store.open()
    response = client_with(store).get(PROTECTED, headers=bearer(token))
    assert response.status_code != HTTPStatus.UNAUTHORIZED


def test_REQ_API_007_leaves_the_health_check_open() -> None:
    assert client_with(SessionStore()).get("/health").status_code == HTTPStatus.OK


def test_REQ_API_007_leaves_the_sign_in_open() -> None:
    response = client_with(SessionStore()).post(PROTECTED)
    assert response.status_code != HTTPStatus.UNAUTHORIZED


def test_REQ_API_007_session_tokens_are_random() -> None:
    store = SessionStore()
    assert store.open() != store.open()
