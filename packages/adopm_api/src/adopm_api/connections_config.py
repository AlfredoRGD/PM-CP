"""Saving what the user types in the connections screen (REQ-AUT-013). The Jira token goes to the
keychain only; the Entra identifiers are not secret and go to a file validated against its
schema. Neither function logs or returns what it saved."""

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from adopm_auth.keychain import Keyring, save_credential

JIRA_CREDENTIAL = "jira"
# Supuesto: the port gives no expiry; Atlassian API tokens last at most a year.
JIRA_TOKEN_LIFETIME = timedelta(days=365)
GUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE)


class InvalidEntraIdsError(ValueError):
    """The identifiers are not GUIDs; nothing was written."""


def _receipt(now: datetime) -> dict[str, str]:
    return {"savedAt": now.isoformat()}


def save_jira_token(keyring: Keyring, token: str, now: datetime) -> dict[str, str]:
    save_credential(keyring, JIRA_CREDENTIAL, token, now + JIRA_TOKEN_LIFETIME)
    return _receipt(now)


def save_entra_ids(
    path: Path, organization: str, tenant_id: str, client_id: str, now: datetime
) -> dict[str, str]:
    if not (GUID.match(tenant_id) and GUID.match(client_id)):
        raise InvalidEntraIdsError("tenant and client identifiers must be GUIDs")
    config: dict[str, Any] = {"organizations": {}}
    if path.exists():
        config = json.loads(path.read_text(encoding="utf-8"))
    config["organizations"][organization] = {"tenantId": tenant_id, "clientId": client_id}
    path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return _receipt(now)
