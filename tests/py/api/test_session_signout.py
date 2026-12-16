"""REQ-AUT-010: the API sign-out also asks the auth core to delete the cache and the in-memory
tokens, and forgets the source token it held for the session."""

from datetime import UTC, datetime, timedelta
from http import HTTPStatus

from adopm_api.session_routes import session_router
from adopm_api.sessions import SessionStore
from adopm_core.credentials import AccessToken
from fastapi import FastAPI
from fastapi.testclient import TestClient

MARKER = "valor-de-ejemplo"
ISSUER_UNUSED = "http://127.0.0.1:1"


class ProviderDouble:
    def acquire(self, scope: str) -> AccessToken:
        return AccessToken(MARKER, datetime.now(UTC) + timedelta(hours=1))


def test_REQ_AUT_010_sign_out_deletes_the_cache_and_forgets_the_source_token() -> None:
    store = SessionStore()
    calls: list[str] = []
    app = FastAPI()
    app.include_router(
        session_router(
            store, ISSUER_UNUSED, ProviderDouble(), on_sign_out=lambda: calls.append("signed-out")
        )
    )
    client = TestClient(app)
    token = client.post("/session").json()["sessionToken"]
    assert store.source_token(token) == MARKER
    headers = {"Authorization": f"Bearer {token}"}
    assert client.delete("/session", headers=headers).status_code == HTTPStatus.OK
    assert calls == ["signed-out"]
    assert store.source_token(token) is None
