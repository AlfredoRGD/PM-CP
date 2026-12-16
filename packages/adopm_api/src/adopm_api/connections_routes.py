"""`access.list` and `access.check` (REQ-AUT-012), `access.saveJiraToken` and
`access.saveEntraIds` (REQ-AUT-013), in the shape of the connections port. The save routes
answer only when it was saved, never what."""

from http import HTTPStatus
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from adopm_api.connections import ConnectionsRegistry
from adopm_api.connections_config import (
    ConnectionsConfig,
    InvalidEntraIdsError,
    save_entra_ids,
    save_jira_token,
)
from adopm_api.sessions import SessionStore, bearer_token

INVALID_BODY = {"error": "invalid_body"}


class JiraTokenBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    token: str = Field(min_length=1)


class EntraIdsBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tenant_id: str = Field(alias="tenantId")
    client_id: str = Field(alias="clientId")


async def _parse[Body: BaseModel](request: Request, model: type[Body]) -> Body | None:
    """FastAPI's own 422 echoes the request body, which may hold the token: parse here and
    answer a fixed error instead."""
    try:
        return model.model_validate_json(await request.body())
    except ValidationError:
        return None


def connections_router(
    store: SessionStore, registry: ConnectionsRegistry, config: ConnectionsConfig
) -> APIRouter:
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

    @router.put("/connections/jira/token")
    async def save_token(request: Request) -> Any:
        body = await _parse(request, JiraTokenBody)
        if body is None:
            return JSONResponse(INVALID_BODY, HTTPStatus.UNPROCESSABLE_ENTITY)
        return save_jira_token(config.keyring, body.token, config.clock())

    @router.put("/connections/{organization}/entra")
    async def save_ids(organization: str, request: Request) -> Any:
        body = await _parse(request, EntraIdsBody)
        if body is None:
            return JSONResponse(INVALID_BODY, HTTPStatus.UNPROCESSABLE_ENTITY)
        try:
            return save_entra_ids(
                config.entra_path, organization, body.tenant_id, body.client_id, config.clock()
            )
        except InvalidEntraIdsError:
            return JSONResponse({"error": "invalid_entra_ids"}, HTTPStatus.BAD_REQUEST)

    return router
