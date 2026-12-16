"""Azure DevOps HTTP transport (SPEC-STORE-1, REQ-STO-005, ADR-0010).

Every request gets a timeout and an `X-Request-Id` (supuesto: any unique id is accepted by
Azure DevOps); the token never reaches a log line or an error message."""

import base64
import logging
import uuid
from typing import Any

import httpx

DEFAULT_TIMEOUT_SECONDS = 10.0
REDACTED = "***"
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
    ) -> None:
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

    def get_json(self, path: str, params: dict[str, str] | None = None) -> Any:
        request_id = uuid.uuid4().hex
        logger.debug("GET %s id=%s", self._redact(path), request_id)
        try:
            response = self._client.get(path, params=params, headers={"X-Request-Id": request_id})
        except httpx.HTTPError as error:
            raise AdoTransportError(self._redact(f"GET {path}: {error}")) from None
        if response.is_error:
            raise AdoTransportError(f"GET {self._redact(path)}: status {response.status_code}")
        return response.json()
