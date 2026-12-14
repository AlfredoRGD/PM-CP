"""Minimal local HTTP server shared by the simulators (SPEC-SIM-1, REQ-SIM-001).

Standard library only. It binds to the loopback address so nothing outside this machine can
reach it; the simulators are test tools and hold only fictitious data."""

import json
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

LOOPBACK = "127.0.0.1"
HTTP_METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")
HTTP_OK = 200
HTTP_NOT_FOUND = 404


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    headers: dict[str, str]
    body: bytes


@dataclass(frozen=True)
class Response:
    status: int
    body: Any
    headers: dict[str, str] = field(default_factory=dict)


Handler = Callable[[Request, re.Match[str]], Response]


class SimServer:
    """Routes are (method, regex on path, handler); the first match wins."""

    def __init__(self) -> None:
        self._routes: list[tuple[str, re.Pattern[str], Handler]] = []
        self._server: ThreadingHTTPServer | None = None

    def route(self, method: str, pattern: str, handler: Handler) -> None:
        self._routes.append((method, re.compile(pattern), handler))

    def dispatch(self, request: Request) -> Response:
        for method, pattern, handler in self._routes:
            match = pattern.fullmatch(request.path)
            if method == request.method and match:
                return handler(request, match)
        return Response(HTTP_NOT_FOUND, {"message": "not found"})

    def start(self, port: int = 0) -> int:
        """Start in a background thread on the loopback address; port 0 picks a free one."""
        sim = self

        class _Handler(BaseHTTPRequestHandler):
            def _serve(self) -> None:
                length = int(self.headers.get("Content-Length") or 0)
                request = Request(
                    self.command,
                    self.path.split("?")[0],
                    {key.lower(): value for key, value in self.headers.items()},
                    self.rfile.read(length),
                )
                response = sim.dispatch(request)
                payload = json.dumps(response.body).encode()
                self.send_response(response.status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                for name, value in response.headers.items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *_args: Any) -> None:
                """Keep test output quiet."""

        for verb in HTTP_METHODS:
            setattr(_Handler, f"do_{verb}", _Handler._serve)

        self._server = ThreadingHTTPServer((LOOPBACK, port), _Handler)
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return int(self._server.server_address[1])

    def stop(self) -> None:
        if self._server:
            self._server.shutdown()
            self._server.server_close()
            self._server = None

    @property
    def address(self) -> str:
        assert self._server, "server not started"
        return str(self._server.server_address[0])


def health(_request: Request, _match: re.Match[str]) -> Response:
    return Response(HTTP_OK, {"status": "ok"})
