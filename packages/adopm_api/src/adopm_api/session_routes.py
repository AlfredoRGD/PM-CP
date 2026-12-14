"""Sign-in, current session and sign-out (REQ-API-008). The sign-in asks the simulator's token
issuer (our own convention, tools/sim/tokens/app.py: POST /token {"scope": "read"} answers
200 {"token", "scope"}) for a read token. The API keeps that token in memory
only, to read the source on the session's behalf: it is never returned or logged. The console
works with its own session token."""

from http import HTTPStatus
from typing import Any

import httpx
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from adopm_api.sessions import SessionStore, bearer_token

ISSUER_TIMEOUT_SECONDS = 5.0
READ_SCOPE = "read"
# Fictitious demo identity until the Entra sign-in exists (Constitution Art. VIII).
DEMO_SESSION = {
    "displayName": "Usuario de demostración",
    "initials": "UD",
    "organization": "Airplane Solutions",
    "secondFactorDone": True,
}


def _read_token_from_issuer(issuer_url: str) -> str | None:
    try:
        response = httpx.post(
            f"{issuer_url}/token", json={"scope": READ_SCOPE}, timeout=ISSUER_TIMEOUT_SECONDS
        )
    except httpx.HTTPError:
        return None
    if response.status_code != HTTPStatus.OK:
        return None
    token = response.json().get("token")
    return token if isinstance(token, str) and token else None


def session_router(store: SessionStore, issuer_url: str) -> APIRouter:
    router = APIRouter()

    @router.post("/session")
    def sign_in() -> Any:
        source_token = _read_token_from_issuer(issuer_url)
        if source_token is None:
            return JSONResponse({"error": "issuer_unavailable"}, HTTPStatus.BAD_GATEWAY)
        return {**DEMO_SESSION, "sessionToken": store.open(source_token)}

    @router.get("/session")
    def current() -> dict[str, object]:
        return DEMO_SESSION

    @router.delete("/session")
    def sign_out(request: Request) -> dict[str, object]:
        store.close(bearer_token(request.headers.get("authorization", "")) or "")
        return {}

    return router
