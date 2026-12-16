"""Local API of the console (SPEC-API-2). Local machine only."""

from collections.abc import Awaitable, Callable
from http import HTTPStatus
from pathlib import Path

import keyring
import uvicorn
from adopm_ado.projects import AdoProjectReader
from adopm_core.projects import ProjectReader
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from adopm_api.connections import ConnectionSpec, ConnectionsRegistry, basic_authorization
from adopm_api.connections_config import ConnectionsConfig
from adopm_api.connections_routes import connections_router
from adopm_api.projects_routes import projects_router
from adopm_api.reserved_routes import reserved_router
from adopm_api.session_routes import session_router
from adopm_api.sessions import SessionStore, bearer_token

LOCAL_ADDRESS = "127.0.0.1"
DEFAULT_PORT = 8100
# Token issuer started by `pnpm sim` (SPEC-SIM-1).
DEFAULT_ISSUER_URL = "http://127.0.0.1:8103"
# Azure DevOps simulator and its seeded organisations (SPEC-SIM-1).
DEFAULT_ADO_URL = "http://127.0.0.1:8101"
SEED_ORGANISATIONS = ("org-a-ejemplo", "org-b-ejemplo")
# Console settings folder, shared with `adopm auth` (adopm_auth.cli).
CONSOLE_DIR = Path.home() / ".consola-pm"
# Host names a browser on this machine may use for the address above.
_LOCAL_HOSTS = frozenset({LOCAL_ADDRESS, "localhost"})


def _host_name(host_header: str) -> str:
    return host_header.rsplit(":", 1)[0] if ":" in host_header else host_header


def _needs_session(request: Request) -> bool:
    open_routes = {("GET", "/health"), ("POST", "/session")}
    return (request.method, request.url.path) not in open_routes


def _ado_reader(token: str | None) -> ProjectReader:
    return AdoProjectReader(DEFAULT_ADO_URL, SEED_ORGANISATIONS, token)


def _default_connections() -> ConnectionsRegistry:
    catalogue = [
        ConnectionSpec(
            id=f"ado-{organisation}",
            system="Azure DevOps",
            scope=f"Organización {organisation}",
            projects=(),
            access_method="Token de Microsoft Entra",
            access_detail="Sale de tu sesión",
            permission="Lectura",
            permission_detail="Escritura solo al aplicar un plan",
            probe_url=f"{DEFAULT_ADO_URL}/{organisation}/_apis/projects",
        )
        for organisation in SEED_ORGANISATIONS
    ]
    return ConnectionsRegistry(catalogue, basic_authorization)


def _default_connections_config() -> ConnectionsConfig:
    """The OS keychain and the console folder; tests inject doubles instead."""
    return ConnectionsConfig(keyring, CONSOLE_DIR / "connections.json")


def create_app(
    sessions: SessionStore | None = None,
    issuer_url: str = DEFAULT_ISSUER_URL,
    projects: ProjectReader | None = None,
    connections: ConnectionsRegistry | None = None,
    connections_config: ConnectionsConfig | None = None,
) -> FastAPI:
    app = FastAPI(title="Consola PM · API local")
    store = sessions if sessions is not None else SessionStore()
    app.include_router(session_router(store, issuer_url))
    app.include_router(projects_router(store, lambda token: projects or _ado_reader(token)))
    app.include_router(
        connections_router(
            store,
            connections or _default_connections(),
            connections_config or _default_connections_config(),
        )
    )
    app.include_router(reserved_router())

    @app.middleware("http")
    async def require_session(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        token = bearer_token(request.headers.get("authorization", ""))
        if _needs_session(request) and not (token and store.is_open(token)):
            return JSONResponse({"error": "unauthenticated"}, status_code=HTTPStatus.UNAUTHORIZED)
        return await call_next(request)

    @app.middleware("http")
    async def refuse_foreign_host(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if _host_name(request.headers.get("host", "")) not in _LOCAL_HOSTS:
            return JSONResponse({"error": "host_not_allowed"}, status_code=HTTPStatus.FORBIDDEN)
        return await call_next(request)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


def server_config(app: FastAPI, port: int = DEFAULT_PORT) -> uvicorn.Config:
    return uvicorn.Config(app, host=LOCAL_ADDRESS, port=port)
