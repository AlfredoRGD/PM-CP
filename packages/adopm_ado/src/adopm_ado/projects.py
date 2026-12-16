"""Azure DevOps project reader: list projects (SPEC-API-2 REQ-API-009, SPEC-STORE-1 REQ-STO-011).

Reads GET {org}/_apis/projects (API 7.1) through the shared transport (timeout, request id,
token redaction) and converts each entry to a domain `Project` in `convert`."""

from collections.abc import Sequence

import httpx
from adopm_core.projects import Project, ProjectsUnavailableError

from adopm_ado.convert import project_from_ado
from adopm_ado.transport import AdoTransport, AdoTransportError


class AdoProjectReader:
    def __init__(
        self,
        base_url: str,
        organisations: Sequence[str],
        token: str | None = None,
        *,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._organisations = tuple(organisations)
        self._transport = AdoTransport(base_url, token, transport=transport)

    def _fetch(self, organisation: str) -> list[dict[str, object]]:
        try:
            body = self._transport.get_json(f"/{organisation}/_apis/projects")
        except AdoTransportError as error:
            raise ProjectsUnavailableError(f"projects of {organisation}: {error}") from error
        value: list[dict[str, object]] = body["value"]
        return value

    def list_projects(self) -> tuple[Project, ...]:
        return tuple(
            project_from_ado(raw) for org in self._organisations for raw in self._fetch(org)
        )
