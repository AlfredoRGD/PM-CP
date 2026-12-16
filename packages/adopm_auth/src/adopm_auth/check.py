"""Connection check and the precondition that stops an operation whose connection is unusable
(REQ-AUT-008, REQ-AUT-009). The check sends one GET and never puts the credential in a reason."""

import functools
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from http import HTTPStatus
from typing import Any

CHECK_TIMEOUT_SECONDS = 5.0
MILLISECONDS = 1000


class ConnectionStatus(Enum):
    OK = "ok"
    EXPIRED = "expired"
    DENIED = "denied"
    OFFLINE = "offline"
    UNVERIFIED = "unverified"


@dataclass(frozen=True)
class ConnectionCheck:
    status: ConnectionStatus
    latency_ms: float
    reason: str | None = None


class ConnectionNotUsableError(Exception):
    def __init__(self, check: ConnectionCheck) -> None:
        super().__init__(f"connection not usable: {check.status.value}")
        self.check = check


def _classify(code: int) -> tuple[ConnectionStatus, str | None]:
    if code == HTTPStatus.UNAUTHORIZED:
        return ConnectionStatus.EXPIRED, "the credential was refused: expired or unknown"
    if code == HTTPStatus.FORBIDDEN:
        return ConnectionStatus.DENIED, "the credential has no permission for this source"
    return ConnectionStatus.UNVERIFIED, f"the source answered {code}, which proves nothing"


def _answer(url: str, authorization: str) -> tuple[ConnectionStatus, str | None]:
    request = urllib.request.Request(url, headers={"Authorization": authorization}, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=CHECK_TIMEOUT_SECONDS):
            return ConnectionStatus.OK, None
    except urllib.error.HTTPError as error:
        return _classify(error.code)
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return ConnectionStatus.OFFLINE, "the source cannot be reached"


def check_connection(
    url: str, authorization: str, clock: Callable[[], float] = time.monotonic
) -> ConnectionCheck:
    started = clock()
    status, reason = _answer(url, authorization)
    return ConnectionCheck(status, (clock() - started) * MILLISECONDS, reason)


def requires_connection(
    check: Callable[[], ConnectionCheck],
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorate(operation: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(operation)
        def guarded(*args: Any, **kwargs: Any) -> Any:
            result = check()
            if result.status is not ConnectionStatus.OK:
                raise ConnectionNotUsableError(result)
            return operation(*args, **kwargs)

        return guarded

    return decorate
