"""Silent acquisition first, then interactive sign-in with a timeout (REQ-AUT-004).
Success, cancellation and timeout are distinct outcomes; any other failure is not guessed."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import Enum
from typing import Any

from adopm_core.credentials import AccessToken, CredentialUnavailableError

CANCELLED_ERROR = "user_cancelled"
TIMEOUT_ERROR = "interaction_timeout"


class Outcome(Enum):
    SUCCESS = "success"
    CANCELLED = "cancelled"
    TIMED_OUT = "timed_out"


@dataclass(frozen=True)
class AcquireResult:
    outcome: Outcome
    token: AccessToken | None = None


def _token_from(response: dict[str, Any]) -> AccessToken:
    lifetime = timedelta(seconds=int(response["expires_in"]))
    return AccessToken(response["access_token"], datetime.now(UTC) + lifetime)


def _silent(client: Any, scopes: list[str]) -> dict[str, Any] | None:
    accounts = client.get_accounts()
    if not accounts:
        return None
    response: dict[str, Any] | None = client.acquire_token_silent(scopes, account=accounts[0])
    return response


def acquire_token(client: Any, scopes: list[str], timeout_seconds: int) -> AcquireResult:
    response = _silent(client, scopes)
    if not response or "access_token" not in response:
        response = client.acquire_token_interactive(scopes, timeout=timeout_seconds)
    if "access_token" in response:
        return AcquireResult(Outcome.SUCCESS, _token_from(response))
    error = response.get("error")
    if error == CANCELLED_ERROR:
        return AcquireResult(Outcome.CANCELLED)
    if error == TIMEOUT_ERROR:
        return AcquireResult(Outcome.TIMED_OUT)
    raise CredentialUnavailableError(f"sign-in failed: {error}")
