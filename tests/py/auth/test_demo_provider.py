"""REQ-AUT-001: the demo and the real provider are interchangeable behind the port; the
configuration picks one and the API works with either, with doubles only."""

from datetime import UTC, datetime, timedelta
from http import HTTPStatus

import pytest
from adopm_api.session_routes import session_router
from adopm_api.sessions import SessionStore
from adopm_auth.demo import DemoCredentialProvider
from adopm_auth.selection import select_provider
from adopm_core.credentials import AccessToken, CredentialProvider, CredentialUnavailableError
from fastapi import FastAPI
from fastapi.testclient import TestClient

READ = "read"


class RealDouble:
    def acquire(self, scope: str) -> AccessToken:
        return AccessToken(value=f"real:{scope}", expires_at=datetime.now(UTC) + timedelta(hours=1))


def demo_double() -> DemoCredentialProvider:
    return DemoCredentialProvider(lambda scope: f"demo:{scope}")


def test_REQ_AUT_001_the_demo_provider_returns_the_issued_token_with_an_expiry() -> None:
    token = demo_double().acquire(READ)
    assert token.value == "demo:read"
    assert token.expires_at > datetime.now(UTC)


def test_REQ_AUT_001_an_unavailable_issuer_is_an_error_not_an_empty_token() -> None:
    with pytest.raises(CredentialUnavailableError):
        DemoCredentialProvider(lambda _scope: None).acquire(READ)


def test_REQ_AUT_001_the_mode_selects_the_provider() -> None:
    demo, real = demo_double(), RealDouble()
    assert select_provider("demo", demo=demo, real=real) is demo
    assert select_provider("real", demo=demo, real=real) is real


def test_REQ_AUT_001_real_without_configuration_and_unknown_modes_are_refused() -> None:
    with pytest.raises(CredentialUnavailableError):
        select_provider("real", demo=demo_double())
    with pytest.raises(ValueError, match="unknown"):
        select_provider("other", demo=demo_double())


@pytest.mark.parametrize("mode", ["demo", "real"])
def test_REQ_AUT_001_the_api_signs_in_with_either_provider(mode: str) -> None:
    provider: CredentialProvider = select_provider(mode, demo=demo_double(), real=RealDouble())
    app = FastAPI()
    app.include_router(session_router(SessionStore(), "http://127.0.0.1:1", provider))
    client = TestClient(app, base_url="http://127.0.0.1")
    response = client.post("/session")
    assert response.status_code == HTTPStatus.OK
    token = response.json()["sessionToken"]
    assert (
        client.get("/session", headers={"Authorization": f"Bearer {token}"}).status_code
        == HTTPStatus.OK
    )
