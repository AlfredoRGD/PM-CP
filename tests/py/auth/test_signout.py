"""REQ-AUT-010: signing out deletes the cache file and the in-memory tokens; no recoverable token
remains. Doubles and fictitious values only (Art. VIII)."""

from pathlib import Path
from typing import Any

import pytest
from adopm_auth.msal_api import PersistenceNotFound, msal
from adopm_auth.signout import sign_out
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


def test_REQ_AUT_010_sign_out_deletes_the_cache_file(tmp_path: Path) -> None:
    path = tmp_path / "cache.bin"
    persistence = EncryptedFilePersistence(path, Fernet.generate_key())
    cache = build_token_cache(persistence)
    cache.add(EVENT)
    assert path.exists()
    sign_out(cache, persistence)
    assert not path.exists()


def test_REQ_AUT_010_sign_out_empties_the_in_memory_tokens(tmp_path: Path) -> None:
    persistence = MemoryPersistence(str(tmp_path / "cache"))
    cache = build_token_cache(persistence)
    cache.add(EVENT)
    assert stored_tokens(cache) == [MARKER]
    sign_out(cache, persistence)
    assert stored_tokens(cache) == []


def test_REQ_AUT_010_no_token_can_be_recovered_from_the_persistence_afterwards(
    tmp_path: Path,
) -> None:
    persistence = MemoryPersistence(str(tmp_path / "cache"))
    cache = build_token_cache(persistence)
    cache.add(EVENT)
    sign_out(cache, persistence)
    with pytest.raises(PersistenceNotFound):
        persistence.load()
    assert stored_tokens(build_token_cache(persistence)) == []


def test_REQ_AUT_010_signing_out_twice_is_harmless(tmp_path: Path) -> None:
    persistence = EncryptedFilePersistence(tmp_path / "cache.bin", Fernet.generate_key())
    cache = build_token_cache(persistence)
    sign_out(cache, persistence)
    sign_out(cache, persistence)
