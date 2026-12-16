"""The MSAL classes we use. The libraries ship no type information and the mypy configuration is
protected (HARNESS §0.2), so they are loaded dynamically and typed as `Any` at this one seam."""

import importlib
from typing import Any

msal: Any = importlib.import_module("msal")
persisted_token_cache: Any = importlib.import_module("msal_extensions").PersistedTokenCache
PersistenceNotFound: Any = importlib.import_module(
    "msal_extensions.persistence"
).PersistenceNotFound
