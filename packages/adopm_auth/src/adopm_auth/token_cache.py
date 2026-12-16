"""Encrypted token cache over a replaceable persistence (REQ-AUT-002, ADR-0009).
No persistence here writes a token in clear text: memory for tests, an encrypted file for use."""

import time
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet

from adopm_auth.msal_api import PersistenceNotFound, persisted_token_cache


class MemoryPersistence:
    """Duck-typed MSAL persistence (save, load, time_last_modified, get_location)."""

    is_encrypted = False

    def __init__(self, location: str) -> None:
        self._location = location
        self._content: str | None = None
        self._saved_at = 0.0

    def save(self, content: str) -> None:
        self._content = content
        self._saved_at = time.time()

    def load(self) -> str:
        if self._content is None:
            raise PersistenceNotFound(self._location)
        return self._content

    def time_last_modified(self) -> float:
        return self._saved_at

    def get_location(self) -> str:
        return self._location

    def erase(self) -> None:
        self._content = None


class EncryptedFilePersistence:
    is_encrypted = True

    def __init__(self, path: Path, key: bytes) -> None:
        self._path = path
        self._cipher = Fernet(key)

    def save(self, content: str) -> None:
        self._path.write_bytes(self._cipher.encrypt(content.encode()))

    def load(self) -> str:
        if not self._path.exists():
            raise PersistenceNotFound(str(self._path))
        return self._cipher.decrypt(self._path.read_bytes()).decode()

    def time_last_modified(self) -> float:
        return self._path.stat().st_mtime if self._path.exists() else 0.0

    def get_location(self) -> str:
        return str(self._path)

    def erase(self) -> None:
        self._path.unlink(missing_ok=True)


def build_token_cache(persistence: MemoryPersistence | EncryptedFilePersistence) -> Any:
    return persisted_token_cache(persistence)
