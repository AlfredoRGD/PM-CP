"""Sign-in, current session and sign-out (REQ-API-008). The sign-in asks the simulator's token
issuer (our own convention, tools/sim/tokens/app.py: POST /token {"scope": "read"} answers
200 {"token", "scope"}) for a read token. That token only proves the issuer is reachable and
is dropped at once: it is never stored, returned or logged. The console works with its own
session token."""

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


def _issuer_accepts_read_token(issuer_url: str) -> bool:
    try:
        response = httpx.post(
            f"{issuer_url}/token", json={"scope": READ_SCOPE}, timeout=ISSUER_TIMEOUT_SECONDS
        )
    except httpx.HTTPError:
        return False
    return response.status_code == HTTPStatus.OK


def session_router(store: SessionStore, issuer_url: str) -> APIRouter:
    router = APIRouter()

    @router.post("/session")
    def sign_in() -> Any:
        if not _issuer_accepts_read_token(issuer_url):
            return JSONResponse({"error": "issuer_unavailable"}, HTTPStatus.BAD_GATEWAY)
        return {**DEMO_SESSION, "sessionToken": store.open()}

    @router.get("/session")
    def current() -> dict[str, object]:
        return DEMO_SESSION

    @router.delete("/session")
    def sign_out(request: Request) -> dict[str, object]:
        store.close(bearer_token(request.headers.get("authorization", "")) or "")
        return {}

    return router
