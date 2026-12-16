"""`access.list` and `access.check` (REQ-AUT-012), in the shape of the connections port."""

from http import HTTPStatus
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from adopm_api.connections import ConnectionsRegistry
from adopm_api.sessions import SessionStore, bearer_token


def connections_router(store: SessionStore, registry: ConnectionsRegistry) -> APIRouter:
    router = APIRouter()

    @router.get("/connections")
    def list_connections() -> Any:
        return registry.list()

    @router.post("/connections/{connection_id}/check")
    def check_connection(connection_id: str, request: Request) -> Any:
        session = bearer_token(request.headers.get("authorization", "")) or ""
        checked = registry.check(connection_id, store.source_token(session))
        if checked is None:
            return JSONResponse({"error": "connection_not_found"}, HTTPStatus.NOT_FOUND)
        return checked

    return router
