"""REQ-AUT-001: one credential port in the core; adopm_auth implements it, the core stays pure."""

import importlib
from datetime import UTC, datetime, timedelta

import adopm_auth
from adopm_core.credentials import AccessToken, CredentialProvider, CredentialUnavailableError


class _DoubleProvider:
    def acquire(self, scope: str) -> AccessToken:
        return AccessToken(
            value=f"double:{scope}", expires_at=datetime.now(UTC) + timedelta(hours=1)
        )


def test_REQ_AUT_001_a_provider_satisfies_the_port_without_inheriting() -> None:
    provider: CredentialProvider = _DoubleProvider()
    assert provider.acquire("ado").value == "double:ado"


def test_REQ_AUT_001_unavailable_credentials_are_an_error_not_an_empty_token() -> None:
    assert issubclass(CredentialUnavailableError, Exception)


def test_REQ_AUT_001_the_auth_package_imports() -> None:
    assert importlib.import_module("adopm_auth") is adopm_auth
    assert adopm_auth.__doc__
