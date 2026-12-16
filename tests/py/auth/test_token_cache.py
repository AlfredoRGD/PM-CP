"""REQ-AUT-002 / REQ-AUT-003: encrypted token cache over a replaceable persistence, and one Entra
client per directory sharing that cache. Doubles and fictitious values only (Art. VIII)."""

from pathlib import Path
from typing import Any

from adopm_auth.entra import Directory, build_clients
from adopm_auth.msal_api import msal
from adopm_auth.token_cache import EncryptedFilePersistence, MemoryPersistence, build_token_cache
from cryptography.fernet import Fernet

MARKER = "valor-de-ejemplo"
EVENT: dict[str, Any] = {
    "client_id": "cliente-ejemplo",
    "scope": ["scope-ejemplo"],
    "token_endpoint": "https://login.example/tenant-a/oauth2/v2.0/token",
    "response": {"access_token": MARKER, "token_type": "Bearer", "expires_in": 3600},
    "data": {},
}


def stored_tokens(cache: Any) -> list[str]:
    return [item["secret"] for item in cache.search(msal.TokenCache.CredentialType.ACCESS_TOKEN)]


def test_REQ_AUT_002_tokens_round_trip_through_an_in_memory_persistence(tmp_path: Path) -> None:
    persistence = MemoryPersistence(str(tmp_path / "cache"))
    build_token_cache(persistence).add(EVENT)
    assert stored_tokens(build_token_cache(persistence)) == [MARKER]


def test_REQ_AUT_002_the_file_persistence_stores_no_token_text(tmp_path: Path) -> None:
    path = tmp_path / "cache.bin"
    key = Fernet.generate_key()
    build_token_cache(EncryptedFilePersistence(path, key)).add(EVENT)
    assert path.exists()
    assert MARKER.encode() not in path.read_bytes()
    assert stored_tokens(build_token_cache(EncryptedFilePersistence(path, key))) == [MARKER]


class ClientDouble:
    def __init__(self, client_id: str, authority: str, token_cache: Any) -> None:
        self.client_id = client_id
        self.authority = authority
        self.token_cache = token_cache


def test_REQ_AUT_003_two_directories_give_two_clients_sharing_one_cache(tmp_path: Path) -> None:
    cache = build_token_cache(MemoryPersistence(str(tmp_path / "cache")))
    clients = build_clients(
        [Directory("tenant-a", "app-a"), Directory("tenant-b", "app-b")], cache, ClientDouble
    )
    assert set(clients) == {"tenant-a", "tenant-b"}
    assert clients["tenant-a"].authority.endswith("/tenant-a")
    assert clients["tenant-a"].token_cache is clients["tenant-b"].token_cache is cache
