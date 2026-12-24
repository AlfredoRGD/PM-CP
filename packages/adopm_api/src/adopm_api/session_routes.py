"""Sign-in, current session and sign-out (REQ-API-008). The sign-in asks the credential provider
(REQ-AUT-001; demo = the simulator's token issuer) for a read token. The API keeps that token
in memory only, to read the source on the session's behalf: it is never returned or logged.
The console works with its own session token."""

from collections.abc import Callable
from http import HTTPStatus
from typing import Any

from adopm_auth.acquire import AcquireResult, Outcome
from adopm_auth.demo import DemoCredentialProvider, http_token_fetcher
from adopm_core.credentials import CredentialProvider, CredentialUnavailableError
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from adopm_api.sessions import SessionStore, bearer_token

READ_SCOPE = "read"
# REQ-AUT-014: each outcome of a real (interactive) sign-in has its own answer. Supuesto: 409 for
# a sign-in the user cancelled, 504 for one the browser left unanswered.
FAILED_SIGN_IN = {
    Outcome.CANCELLED: (HTTPStatus.CONFLICT, "sign_in_cancelled"),
    Outcome.TIMED_OUT: (HTTPStatus.GATEWAY_TIMEOUT, "sign_in_timeout"),
}
# Fictitious demo identity until the Entra sign-in exists (Constitution Art. VIII).
DEMO_SESSION = {
    "displayName": "Usuario de demostración",
    "initials": "UD",
    "organization": "Airplane Solutions",
    "secondFactorDone": True,
}


def session_router(
    store: SessionStore,
    issuer_url: str,
    credentials: CredentialProvider | None = None,
    on_sign_out: Callable[[], None] | None = None,
    interactive: Callable[[], AcquireResult] | None = None,
) -> APIRouter:
    """`interactive`, when a real sign-in is configured, opens the browser and waits for it."""
    router = APIRouter()
    provider = credentials or DemoCredentialProvider(http_token_fetcher(issuer_url))

    def interactive_sign_in(sign_in: Callable[[], AcquireResult]) -> Any:
        result = sign_in()
        if result.outcome is Outcome.SUCCESS and result.token is not None:
            return {**DEMO_SESSION, "sessionToken": store.open(result.token.value)}
        status, error = FAILED_SIGN_IN[result.outcome]
        return JSONResponse({"error": error}, status)

    @router.post("/session")
    def sign_in() -> Any:
        if interactive is not None:
            return interactive_sign_in(interactive)
        try:
            source_token = provider.acquire(READ_SCOPE).value
        except CredentialUnavailableError:
            return JSONResponse({"error": "issuer_unavailable"}, HTTPStatus.BAD_GATEWAY)
        return {**DEMO_SESSION, "sessionToken": store.open(source_token)}

    @router.get("/session")
    def current() -> dict[str, object]:
        return DEMO_SESSION

    @router.delete("/session")
    def sign_out(request: Request) -> dict[str, object]:
        store.close(bearer_token(request.headers.get("authorization", "")) or "")
        if on_sign_out:
            on_sign_out()  # REQ-AUT-010: delete the token cache and the in-memory tokens
        return {}

    return router
