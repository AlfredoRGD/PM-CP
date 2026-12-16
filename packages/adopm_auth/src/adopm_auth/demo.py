"""Demo credential provider: reads tokens from the simulator's issuer (SPEC-SIM-1, ADR-0009).
The issuer answers `POST /token {"scope"}` with 200
`{"token", "scope"}` (tools/sim/tokens/app.py)."""

import json
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from http import HTTPStatus

from adopm_core.credentials import AccessToken, CredentialUnavailableError

ISSUER_TIMEOUT_SECONDS = 5.0
# The issuer sends no expiry; demo tokens are treated as short-lived.
DEMO_TOKEN_LIFETIME = timedelta(hours=1)

TokenFetcher = Callable[[str], str | None]


def http_token_fetcher(issuer_url: str) -> TokenFetcher:
    def fetch(scope: str) -> str | None:
        request = urllib.request.Request(
            f"{issuer_url}/token",
            data=json.dumps({"scope": scope}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=ISSUER_TIMEOUT_SECONDS) as response:
                if response.status != HTTPStatus.OK:
                    return None
                token = json.load(response).get("token")
        except (urllib.error.URLError, TimeoutError, ValueError):
            return None
        return token if isinstance(token, str) and token else None

    return fetch


class DemoCredentialProvider:
    def __init__(self, fetch_token: TokenFetcher) -> None:
        self._fetch_token = fetch_token

    def acquire(self, scope: str) -> AccessToken:
        token = self._fetch_token(scope)
        if token is None:
            raise CredentialUnavailableError("demo issuer unavailable")
        return AccessToken(value=token, expires_at=datetime.now(UTC) + DEMO_TOKEN_LIFETIME)
