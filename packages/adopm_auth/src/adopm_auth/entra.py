"""One Entra client per configured directory, all sharing one token cache (REQ-AUT-003)."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from adopm_auth.msal_api import msal

AUTHORITY_BASE = "https://login.microsoftonline.com"

ClientFactory = Callable[..., Any]


@dataclass(frozen=True)
class Directory:
    tenant_id: str
    client_id: str


def build_clients(
    directories: Sequence[Directory],
    cache: Any,
    factory: ClientFactory = msal.PublicClientApplication,
) -> dict[str, Any]:
    return {
        directory.tenant_id: factory(
            directory.client_id,
            authority=f"{AUTHORITY_BASE}/{directory.tenant_id}",
            token_cache=cache,
        )
        for directory in directories
    }
