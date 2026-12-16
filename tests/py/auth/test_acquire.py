"""REQ-AUT-004: silent first, then interactive; success, cancellation and timeout are distinct
outcomes. A MSAL double only (Art. VIII): no network, no real sign-in."""

from typing import Any

import pytest
from adopm_auth.acquire import Outcome, acquire_token
from adopm_core.credentials import CredentialUnavailableError

TIMEOUT = 30
SCOPES = ["scope-ejemplo"]
GRANTED = {"access_token": "valor-de-ejemplo", "expires_in": 3600}


class MsalDouble:
    def __init__(self, silent: dict[str, Any] | None, interactive: dict[str, Any]) -> None:
        self.silent = silent
        self.interactive = interactive
        self.calls: list[str] = []
        self.interactive_timeout: int | None = None

    def get_accounts(self) -> list[dict[str, str]]:
        return [{"username": "persona-a@example.test"}]

    def acquire_token_silent(self, scopes: list[str], account: Any) -> dict[str, Any] | None:
        self.calls.append("silent")
        return self.silent

    def acquire_token_interactive(self, scopes: list[str], timeout: int) -> dict[str, Any]:
        self.calls.append("interactive")
        self.interactive_timeout = timeout
        return self.interactive


def test_REQ_AUT_004_silent_success_does_not_open_the_interactive_flow() -> None:
    client = MsalDouble(silent=GRANTED, interactive={})
    result = acquire_token(client, SCOPES, TIMEOUT)
    assert result.outcome is Outcome.SUCCESS
    assert result.token is not None and result.token.value == "valor-de-ejemplo"
    assert client.calls == ["silent"]


def test_REQ_AUT_004_a_failed_silent_attempt_falls_back_to_interactive_with_the_timeout() -> None:
    client = MsalDouble(silent=None, interactive=GRANTED)
    result = acquire_token(client, SCOPES, TIMEOUT)
    assert result.outcome is Outcome.SUCCESS
    assert client.calls == ["silent", "interactive"]
    assert client.interactive_timeout == TIMEOUT


def test_REQ_AUT_004_cancellation_is_its_own_outcome() -> None:
    client = MsalDouble(silent=None, interactive={"error": "user_cancelled"})
    result = acquire_token(client, SCOPES, TIMEOUT)
    assert result.outcome is Outcome.CANCELLED
    assert result.token is None


def test_REQ_AUT_004_timeout_is_its_own_outcome() -> None:
    client = MsalDouble(silent=None, interactive={"error": "interaction_timeout"})
    result = acquire_token(client, SCOPES, TIMEOUT)
    assert result.outcome is Outcome.TIMED_OUT
    assert result.token is None


def test_REQ_AUT_004_an_unrecognised_failure_is_raised_not_guessed() -> None:
    client = MsalDouble(silent=None, interactive={"error": "otro_error"})
    with pytest.raises(CredentialUnavailableError):
        acquire_token(client, SCOPES, TIMEOUT)
