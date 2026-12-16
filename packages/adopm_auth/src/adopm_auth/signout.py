"""Sign-out leaves no recoverable token: the in-memory tokens and the persisted cache are both
deleted (REQ-AUT-010)."""

from typing import Any

from adopm_auth.token_cache import EncryptedFilePersistence, MemoryPersistence


def sign_out(cache: Any, persistence: MemoryPersistence | EncryptedFilePersistence) -> None:
    cache.deserialize(None)  # an empty state replaces every in-memory token
    persistence.erase()
