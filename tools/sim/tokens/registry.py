"""Fake tokens and the check the Azure DevOps simulator applies (SPEC-SIM-1, REQ-SIM-014).

Tokens are random strings valid only inside the simulator (Constitution Art. VIII): they are
never real credentials. Azure DevOps sends a personal access token as HTTP Basic with an empty
user name and the token as password, `Authorization: Basic base64(":" + PAT)`
https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops
Supuestos documentados (the page does not state them): a missing, malformed or unknown token
answers 401, as the page says for an invalid PAT; a valid read token that attempts a change
answers 403, because the caller is identified but its scope (the real PATs have "Work Items:
Read" vs "Read & write") does not allow it; the scope is a property of the token, not of the
route. A change is any request other than GET, except the POST routes that only read (WIQL and
the work item batch)."""

import base64
import re
import secrets
import threading

from tools.sim.common import HTTP_UNAUTHORIZED, Guard, Request, Response

HTTP_FORBIDDEN = 403
READ = "read"
WRITE = "write"
SCOPES = (READ, WRITE)
TOKEN_BYTES = 24
BASIC_PREFIX = "basic "
# POST routes of the Azure DevOps simulator that do not change anything.
READ_ONLY_POSTS = re.compile(r".*/_apis/wit/(?i:wiql|workitemsbatch)")


class TokenRegistry:
    def __init__(self) -> None:
        self._scopes: dict[str, str] = {}
        self._lock = threading.Lock()

    def issue(self, scope: str) -> str:
        if scope not in SCOPES:
            raise ValueError(f"scope must be one of {SCOPES}")
        token = secrets.token_urlsafe(TOKEN_BYTES)
        with self._lock:
            self._scopes[token] = scope
        return token

    def scope_of(self, token: str) -> str | None:
        with self._lock:
            return self._scopes.get(token)


def bearer_password(authorization: str) -> str | None:
    """The PAT inside a Basic header, or None when the header is not a well-formed Basic one."""
    if not authorization.lower().startswith(BASIC_PREFIX):
        return None
    try:
        decoded = base64.b64decode(authorization[len(BASIC_PREFIX) :], validate=True).decode()
    except ValueError:
        return None
    user, separator, password = decoded.partition(":")
    return password if separator and not user else None


def is_change(request: Request) -> bool:
    if request.method == "GET":
        return False
    return not (request.method == "POST" and READ_ONLY_POSTS.fullmatch(request.path))


HEALTH_PATH = "/health"


def token_guard(registry: TokenRegistry) -> Guard:
    def guard(request: Request) -> Response | None:
        if request.path == HEALTH_PATH:
            return None  # liveness checks carry no token (REQ-SIM-016)
        token = bearer_password(request.headers.get("authorization", ""))
        scope = registry.scope_of(token) if token else None
        if scope is None:
            return Response(HTTP_UNAUTHORIZED, {"message": "missing or unknown token"})
        if is_change(request) and scope != WRITE:
            return Response(HTTP_FORBIDDEN, {"message": "a read token cannot change data"})
        return None

    return guard
