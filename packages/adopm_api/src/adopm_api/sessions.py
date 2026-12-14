"""Session tokens of the local API (REQ-API-007). They live only in memory: a restart signs
everybody out, which is the intended behaviour for a single local user."""

import secrets
import threading

# 32 random bytes: far beyond guessing; the token only travels on the local machine.
SESSION_TOKEN_BYTES = 32
BEARER_PREFIX = "bearer "


class SessionStore:
    def __init__(self) -> None:
        self._tokens: set[str] = set()
        self._lock = threading.Lock()

    def open(self) -> str:
        token = secrets.token_urlsafe(SESSION_TOKEN_BYTES)
        with self._lock:
            self._tokens.add(token)
        return token

    def close(self, token: str) -> None:
        with self._lock:
            self._tokens.discard(token)

    def is_open(self, token: str) -> bool:
        with self._lock:
            return token in self._tokens


def bearer_token(authorization: str) -> str | None:
    """The token of an `Authorization: Bearer <token>` header, or None when it is not one."""
    if not authorization.lower().startswith(BEARER_PREFIX):
        return None
    return authorization[len(BEARER_PREFIX) :].strip() or None
