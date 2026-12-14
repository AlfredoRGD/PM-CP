"""Local API of the console (SPEC-API-2). Local machine only."""

from collections.abc import Awaitable, Callable

import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

LOCAL_ADDRESS = "127.0.0.1"
DEFAULT_PORT = 8100
# Host names a browser on this machine may use for the address above.
_LOCAL_HOSTS = frozenset({LOCAL_ADDRESS, "localhost"})


def _host_name(host_header: str) -> str:
    return host_header.rsplit(":", 1)[0] if ":" in host_header else host_header


def create_app() -> FastAPI:
    app = FastAPI(title="Consola PM · API local")

    @app.middleware("http")
    async def refuse_foreign_host(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if _host_name(request.headers.get("host", "")) not in _LOCAL_HOSTS:
            return JSONResponse({"error": "host_not_allowed"}, status_code=403)
        return await call_next(request)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


def server_config(app: FastAPI, port: int = DEFAULT_PORT) -> uvicorn.Config:
    return uvicorn.Config(app, host=LOCAL_ADDRESS, port=port)
