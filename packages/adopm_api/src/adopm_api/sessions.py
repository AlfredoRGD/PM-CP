"""Session tokens of the local API (REQ-API-007). They live only in memory: a restart signs
everybody out, which is the intended behaviour for a single local user."""

import secrets
import threading

# 32 random bytes: far beyond guessing; the token only travels on the local machine.
SESSION_TOKEN_BYTES = 32
BEARER_PREFIX = "bearer "


class SessionStore:
    def __init__(self) -> None:
        # Session token -> the read token the simulator's issuer gave at sign-in (kept in memory
        # only, never returned or logged); the readers use it to reach the source.
        self._tokens: dict[str, str | None] = {}
        self._lock = threading.Lock()

    def open(self, source_token: str | None = None) -> str:
        token = secrets.token_urlsafe(SESSION_TOKEN_BYTES)
        with self._lock:
            self._tokens[token] = source_token
        return token

    def close(self, token: str) -> None:
        with self._lock:
            self._tokens.pop(token, None)

    def source_token(self, token: str) -> str | None:
        with self._lock:
            return self._tokens.get(token)

    def is_open(self, token: str) -> bool:
        with self._lock:
            return token in self._tokens


def bearer_token(authorization: str) -> str | None:
    """The token of an `Authorization: Bearer <token>` header, or None when it is not one."""
    if not authorization.lower().startswith(BEARER_PREFIX):
        return None
    return authorization[len(BEARER_PREFIX) :].strip() or None
