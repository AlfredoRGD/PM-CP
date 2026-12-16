"""Azure DevOps discovery of one project (SPEC-STORE-1, REQ-STO-012). Read-only: two GETs.

Reads the project's name from the project list and its states from the work item types
(official shape: a type's states are the keys of `transitions`; "" is the initial
pseudo-state), then hands both to the pure proposal in adopm_core. Nothing is written here."""

from collections.abc import Mapping
from typing import Any

from adopm_core.discovery import DiscoveredProject, ProjectProposal, propose_project

from adopm_ado.transport import AdoTransport

INITIAL_STATE = ""


def _project_name(transport: AdoTransport, organisation: str, project: str) -> str:
    body = transport.get_json(f"/{organisation}/_apis/projects")
    for entry in body["value"]:
        if project in (entry["id"], entry["name"]):
            name: str = entry["name"]
            return name
    raise LookupError(f"project {project} not found in {organisation}")


def _states(transport: AdoTransport, organisation: str, project: str) -> tuple[str, ...]:
    body = transport.get_json(f"/{organisation}/{project}/_apis/wit/workitemtypes")
    seen = [s for t in body["value"] for s in t["transitions"] if s != INITIAL_STATE]
    return tuple(dict.fromkeys(seen))


def discover_ado_project(
    transport: AdoTransport,
    organisation: str,
    project: str,
    *,
    tenant: str,
    existing: Mapping[str, Any] | None,
) -> ProjectProposal:
    name = _project_name(transport, organisation, project)
    read = DiscoveredProject(tenant, name, _states(transport, organisation, project))
    return propose_project(read, existing)
