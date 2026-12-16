"""Azure DevOps HTTP transport (SPEC-STORE-1, REQ-STO-005, REQ-STO-007, ADR-0010).

Every request gets a timeout and an `X-Request-Id` (supuesto: any unique id is accepted by
Azure DevOps); the token never reaches a log line or an error message. On a 429 the transport
waits the `Retry-After` seconds (injectable `sleep`, so tests do not wait) up to MAX_WAITS
times, and keeps the `X-RateLimit-*` headers of the last answer."""

import base64
import logging
import time
import uuid
from collections.abc import Callable
from typing import Any

import httpx

DEFAULT_TIMEOUT_SECONDS = 10.0
REDACTED = "***"
MAX_WAITS = 5
DEFAULT_RETRY_AFTER_SECONDS = 1.0
logger = logging.getLogger(__name__)


class AdoTransportError(Exception):
    """The request failed (network, timeout or error status); the message holds no secret."""


class AdoTransport:
    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._sleep = sleep
        self.rate_limit: int | None = None
        self.rate_limit_remaining: int | None = None
        self._secrets: tuple[str, ...] = ()
        headers: dict[str, str] = {}
        if token is not None:
            # Azure DevOps takes a token as HTTP Basic with an empty user name.
            basic = base64.b64encode(f":{token}".encode()).decode()
            headers["Authorization"] = f"Basic {basic}"
            self._secrets = (token, basic)
        self._client = httpx.Client(
            base_url=base_url, headers=headers, timeout=timeout, transport=transport
        )

    def _redact(self, text: str) -> str:
        for secret in self._secrets:
            text = text.replace(secret, REDACTED)
        return text

    def _read_limits(self, response: httpx.Response) -> None:
        limit = response.headers.get("X-RateLimit-Limit")
        remaining = response.headers.get("X-RateLimit-Remaining")
        if limit is not None and remaining is not None:
            self.rate_limit, self.rate_limit_remaining = int(limit), int(remaining)

    def _send(self, method: str, path: str, **options: Any) -> Any:
        request_id = uuid.uuid4().hex
        logger.debug("%s %s id=%s", method, self._redact(path), request_id)
        for _ in range(MAX_WAITS + 1):
            try:
                response = self._client.request(
                    method, path, headers={"X-Request-Id": request_id}, **options
                )
            except httpx.HTTPError as error:
                raise AdoTransportError(self._redact(f"{method} {path}: {error}")) from None
            self._read_limits(response)
            if response.status_code != httpx.codes.TOO_MANY_REQUESTS:
                break
            wait = response.headers.get("Retry-After", DEFAULT_RETRY_AFTER_SECONDS)
            self._sleep(float(wait))
        if response.is_error:
            status = response.status_code
            raise AdoTransportError(f"{method} {self._redact(path)}: status {status}")
        return response.json()

    def get_json(self, path: str, params: dict[str, str] | None = None) -> Any:
        return self._send("GET", path, params=params)

    def post_json(self, path: str, body: dict[str, Any]) -> Any:
        return self._send("POST", path, json=body)
