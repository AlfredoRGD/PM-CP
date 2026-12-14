"""Minimal local HTTP server shared by the simulators (SPEC-SIM-1, REQ-SIM-001).

Standard library only. It binds to the loopback address so nothing outside this machine can
reach it; the simulators are test tools and hold only fictitious data."""

import json
import re
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qsl

LOOPBACK = "127.0.0.1"
HTTP_METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")
HTTP_OK = 200
HTTP_UNAUTHORIZED = 401
HTTP_NOT_FOUND = 404
HTTP_TOO_MANY_REQUESTS = 429
HTTP_SERVER_ERROR = 500
# Test header that provokes one failure: "cut", "500" or "delay" (REQ-SIM-011). It is our own
# convention; Azure DevOps has no such header.
FAIL_HEADER = "x-sim-fail"
DEFAULT_DELAY_SECONDS = 2.0
RATE_WINDOW_SECONDS = 60


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    headers: dict[str, str]
    body: bytes
    # Parsed query parameters (validateOnly, api-version); `path` never carries them.
    query: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Response:
    status: int
    body: Any
    headers: dict[str, str] = field(default_factory=dict)


Handler = Callable[[Request, re.Match[str]], Response]
# Opt-in check before routing (REQ-SIM-014): a Response refuses the request, None lets it by.
Guard = Callable[[Request], Response | None]


class SimServer:
    """Routes are (method, regex on path, handler); the first match wins.

    Rate limiting (REQ-SIM-010) follows Azure DevOps "Rate and usage limits"
    (https://learn.microsoft.com/en-us/azure/devops/integrate/concepts/rate-limits): headers
    X-RateLimit-Limit/-Remaining/-Reset on every answer, and a blocked request gets 429 with
    Retry-After. Supuesto documentado: the real service counts TSTUs and delays before
    blocking; the simulator counts plain requests per window and blocks directly.
    Provoked failures (REQ-SIM-011) are chosen by the FAIL_HEADER request header."""

    def __init__(self) -> None:
        self._routes: list[tuple[str, re.Pattern[str], Handler]] = []
        self._server: ThreadingHTTPServer | None = None
        self._rate_limit = 0
        self._retry_after = 0
        self._served = 0
        self._window_end = 0.0
        self._lock = threading.Lock()
        self.delay_seconds = DEFAULT_DELAY_SECONDS
        self._guard: Guard | None = None

    def set_guard(self, guard: Guard) -> None:
        """Run `guard` on every request before routing; without it nothing is checked."""
        self._guard = guard

    def enable_rate_limit(self, limit: int, retry_after: int = 1) -> None:
        """Allow `limit` requests per window; the next ones are 429 with Retry-After."""
        self._rate_limit = limit
        self._retry_after = retry_after

    def _limited(self, request: Request) -> Response:
        """Dispatch with limit headers, or 429 once the window quota is spent."""
        with self._lock:
            now = time.time()
            if now >= self._window_end:
                self._served = 0
                self._window_end = now + RATE_WINDOW_SECONDS
            over = self._served >= self._rate_limit
            self._served += 0 if over else 1
            remaining = max(self._rate_limit - self._served, 0)
            reset = int(self._window_end)
        headers = {
            "X-RateLimit-Limit": str(self._rate_limit),
            "X-RateLimit-Remaining": str(remaining),
            "X-RateLimit-Reset": str(reset),
        }
        if over:
            headers["Retry-After"] = str(self._retry_after)
            return Response(HTTP_TOO_MANY_REQUESTS, {"message": "rate limit exceeded"}, headers)
        response = self.dispatch(request)
        return Response(response.status, response.body, {**response.headers, **headers})

    def _answer(self, request: Request) -> Response | None:
        """Hook applied before routing; None means cut the connection without answering."""
        failure = request.headers.get(FAIL_HEADER)
        if failure == "cut":
            return None
        if failure == "500":
            return Response(HTTP_SERVER_ERROR, {"message": "provoked failure"})
        if failure == "delay":
            time.sleep(self.delay_seconds)
            return self.dispatch(request)
        return self._limited(request) if self._rate_limit else self.dispatch(request)

    def route(self, method: str, pattern: str, handler: Handler) -> None:
        self._routes.append((method, re.compile(pattern), handler))

    def dispatch(self, request: Request) -> Response:
        refusal = self._guard(request) if self._guard else None
        if refusal:
            return refusal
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
                    dict(parse_qsl(self.path.partition("?")[2])),
                )
                response = sim._answer(request)
                if response is None:
                    self.close_connection = True
                    return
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
