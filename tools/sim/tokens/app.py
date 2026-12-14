"""Token issuer server: health route and POST /token with {"scope": "read" | "write"}
(SPEC-SIM-1, REQ-SIM-014). Answers 200 {"token", "scope"}; any other scope answers 400.
Our own convention: Azure DevOps has no such endpoint, it is the simulator's stand-in for the
user creating a PAT in the UI."""

import json
import re

from tools.sim.common import HTTP_OK, Request, Response, SimServer, health
from tools.sim.tokens.registry import SCOPES, TokenRegistry

HTTP_BAD_REQUEST = 400


def create_token_server(registry: TokenRegistry) -> SimServer:
    server = SimServer()

    def issue(request: Request, _match: re.Match[str]) -> Response:
        try:
            scope = json.loads(request.body or b"{}").get("scope")
        except (json.JSONDecodeError, AttributeError):
            scope = None
        if scope not in SCOPES:
            return Response(HTTP_BAD_REQUEST, {"message": f"scope must be one of {SCOPES}"})
        return Response(HTTP_OK, {"token": registry.issue(scope), "scope": scope})

    server.route("GET", r"/health", health)
    server.route("POST", r"/token", issue)
    return server
