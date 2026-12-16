"""Credentials in the operating-system keychain, each stored with its expiry date (REQ-AUT-006).
The expiry travels inside the secret, never in a file. `keyring` satisfies `Keyring` as is."""

import json
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Protocol

SERVICE = "consola-pm"


class Keyring(Protocol):
    def get_password(self, service_name: str, username: str) -> str | None: ...
    def set_password(self, service_name: str, username: str, password: str) -> None: ...


class MemoryKeyring:
    """Test double: nothing leaves the process."""

    def __init__(self) -> None:
        self._secrets: dict[tuple[str, str], str] = {}

    def get_password(self, service_name: str, username: str) -> str | None:
        return self._secrets.get((service_name, username))

    def set_password(self, service_name: str, username: str, password: str) -> None:
        self._secrets[(service_name, username)] = password


class CredentialStatus(Enum):
    PRESENT = "present"
    ABSENT = "absent"
    EXPIRED = "expired"


@dataclass(frozen=True)
class StoredCredential:
    status: CredentialStatus
    token: str | None = None
    expires_at: datetime | None = None


def save_credential(keyring: Keyring, name: str, token: str, expires_at: datetime) -> None:
    secret = json.dumps({"token": token, "expires_at": expires_at.isoformat()})
    keyring.set_password(SERVICE, name, secret)


def read_credential(keyring: Keyring, name: str, now: datetime) -> StoredCredential:
    secret = keyring.get_password(SERVICE, name)
    if secret is None:
        return StoredCredential(CredentialStatus.ABSENT)
    stored = json.loads(secret)
    expires_at = datetime.fromisoformat(stored["expires_at"])
    if expires_at <= now:
        return StoredCredential(CredentialStatus.EXPIRED, expires_at=expires_at)
    return StoredCredential(CredentialStatus.PRESENT, stored["token"], expires_at)
