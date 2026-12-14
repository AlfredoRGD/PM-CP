"""Credential port (REQ-AUT-001). The core only knows this contract; `adopm_auth` implements it."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class AccessToken:
    value: str
    expires_at: datetime


class CredentialUnavailableError(Exception):
    """No usable credential; never to be confused with an empty token."""


class CredentialProvider(Protocol):
    def acquire(self, scope: str) -> AccessToken: ...
