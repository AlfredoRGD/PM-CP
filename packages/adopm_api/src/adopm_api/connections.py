"""The console's connections (REQ-AUT-012): one per Azure DevOps organisation plus Jira. `list`
answers what is known without touching the network; `check` probes one source and remembers the
answer. Neither the probe's credential nor its value reaches an answer or a log."""

import base64
import threading
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from adopm_auth.check import ConnectionStatus, check_connection

NO_CREDENTIAL_REASON = "no hay credencial para comprobar esta conexión"


@dataclass(frozen=True)
class ConnectionSpec:
    id: str
    system: str
    scope: str
    projects: Sequence[str]
    access_method: str
    access_detail: str
    permission: str
    permission_detail: str
    probe_url: str
    renewable: bool = False


Authorization = Callable[[ConnectionSpec, str | None], str | None]


def basic_authorization(_spec: ConnectionSpec, token: str | None) -> str | None:
    """Azure DevOps takes a token as HTTP Basic with an empty user name."""
    if token is None:
        return None
    return "Basic " + base64.b64encode(f":{token}".encode()).decode()


def _status_name(status: ConnectionStatus) -> str:
    return "connected" if status is ConnectionStatus.OK else status.value


class ConnectionsRegistry:
    def __init__(self, catalogue: Sequence[ConnectionSpec], authorization: Authorization) -> None:
        self._catalogue = {spec.id: spec for spec in catalogue}
        self._authorization = authorization
        self._known: dict[str, tuple[str, str | None]] = {}
        self._lock = threading.Lock()

    def _view(self, spec: ConnectionSpec) -> dict[str, Any]:
        with self._lock:
            status, reason = self._known.get(spec.id, ("unverified", None))
        view: dict[str, Any] = {
            "id": spec.id,
            "system": spec.system,
            "scope": spec.scope,
            "projects": list(spec.projects),
            "accessMethod": spec.access_method,
            "accessDetail": spec.access_detail,
            "permission": spec.permission,
            "permissionDetail": spec.permission_detail,
            "status": status,
            "renewable": spec.renewable,
        }
        return view if reason is None else {**view, "reason": reason}

    def list(self) -> list[dict[str, Any]]:
        return [self._view(spec) for spec in self._catalogue.values()]

    def check(self, connection_id: str, source_token: str | None) -> dict[str, Any] | None:
        spec = self._catalogue.get(connection_id)
        if spec is None:
            return None
        authorization = self._authorization(spec, source_token)
        outcome: tuple[str, str | None]
        if authorization is None:
            outcome = ("unverified", NO_CREDENTIAL_REASON)
        else:
            result = check_connection(spec.probe_url, authorization)
            outcome = (_status_name(result.status), result.reason)
        with self._lock:
            self._known[spec.id] = outcome
        return self._view(spec)
