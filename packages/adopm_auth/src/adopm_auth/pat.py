"""Personal access token fallback for an organisation configured in `pat` mode (REQ-AUT-007)."""

from collections.abc import Callable
from datetime import datetime

from adopm_core.credentials import AccessToken, CredentialUnavailableError

from adopm_auth.keychain import Keyring, read_credential


class PatCredentialProvider:
    def __init__(self, keyring: Keyring, organisation: str, clock: Callable[[], datetime]) -> None:
        self._keyring = keyring
        self._name = f"pat:{organisation}"
        self._clock = clock

    def acquire(self, scope: str) -> AccessToken:
        stored = read_credential(self._keyring, self._name, self._clock())
        if stored.token is None or stored.expires_at is None:
            raise CredentialUnavailableError(f"personal access token {stored.status.value}")
        return AccessToken(stored.token, stored.expires_at)
