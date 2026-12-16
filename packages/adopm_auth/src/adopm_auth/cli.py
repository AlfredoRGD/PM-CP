"""`adopm auth status|login|logout` (REQ-AUT-011). Reports and changes the sign-in state; nothing
printed here ever contains a token."""

import argparse
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import keyring as os_keyring
from adopm_core.credentials import CredentialProvider, CredentialUnavailableError
from cryptography.fernet import Fernet

from adopm_auth.demo import DemoCredentialProvider, http_token_fetcher
from adopm_auth.keychain import SERVICE, Keyring, read_credential
from adopm_auth.msal_api import msal
from adopm_auth.signout import sign_out
from adopm_auth.token_cache import EncryptedFilePersistence, MemoryPersistence, build_token_cache

JIRA_CREDENTIAL = "jira"
CACHE_KEY_NAME = "cache-key"
CACHE_FILE = Path.home() / ".consola-pm" / "token-cache.bin"
# Token issuer started by `pnpm sim`; real Entra sign-in needs configuration (H-05).
DEMO_ISSUER_URL = "http://127.0.0.1:8103"
DEMO_SCOPE = "ado"
SIGNED_OUT_EXIT = 1


@dataclass(frozen=True)
class AuthServices:
    provider: CredentialProvider
    scope: str
    cache: Any
    persistence: MemoryPersistence | EncryptedFilePersistence
    keyring: Keyring
    now: Callable[[], datetime]


def _signed_in(services: AuthServices) -> bool:
    return any(True for _ in services.cache.search(msal.TokenCache.CredentialType.ACCESS_TOKEN))


def _status(services: AuthServices) -> int:
    jira = read_credential(services.keyring, JIRA_CREDENTIAL, services.now())
    signed_in = _signed_in(services)
    print("sesión iniciada" if signed_in else "sin sesión")
    print(f"jira: {jira.status.value}")
    return 0 if signed_in else SIGNED_OUT_EXIT


def _login(services: AuthServices) -> int:
    try:
        services.provider.acquire(services.scope)
    except CredentialUnavailableError:
        print("no se pudo iniciar sesión")
        return 1
    print("sesión iniciada")
    return 0


def _logout(services: AuthServices) -> int:
    sign_out(services.cache, services.persistence)
    print("sesión cerrada")
    return 0


COMMANDS: dict[str, Callable[[AuthServices], int]] = {
    "status": _status,
    "login": _login,
    "logout": _logout,
}


def main(argv: Sequence[str], services: AuthServices) -> int:
    parser = argparse.ArgumentParser(prog="adopm")
    group = parser.add_subparsers(dest="group", required=True).add_parser("auth")
    group.add_subparsers(dest="command", required=True).choices.update(
        {name: argparse.ArgumentParser(prog=name, add_help=False) for name in COMMANDS}
    )
    args = parser.parse_args(argv)
    return COMMANDS[args.command](services)


def _cache_key(keyring: Keyring) -> bytes:
    stored = keyring.get_password(SERVICE, CACHE_KEY_NAME)
    if stored is not None:
        return stored.encode()
    key = Fernet.generate_key()
    keyring.set_password(SERVICE, CACHE_KEY_NAME, key.decode())
    return key


def run() -> None:
    """Entry point of the `adopm` script: keychain and encrypted cache on this machine."""
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    persistence = EncryptedFilePersistence(CACHE_FILE, _cache_key(os_keyring))
    services = AuthServices(
        provider=DemoCredentialProvider(http_token_fetcher(DEMO_ISSUER_URL)),
        scope=DEMO_SCOPE,
        cache=build_token_cache(persistence),
        persistence=persistence,
        keyring=os_keyring,
        now=lambda: datetime.now(UTC),
    )
    sys.exit(main(sys.argv[1:], services))
