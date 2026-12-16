"""Discovery proposal for a project file (SPEC-STORE-1, REQ-STO-012).

Pure: compares what was read with the existing file (if any) and returns the proposed content
and its difference. It never writes; only the store saves, and only on acceptance (T-STO-416).
For an existing file only `states` is refreshed from what was read; every other key is the
user's and is kept. The tenant id is given by the caller (the organisation chosen in the
first onboarding step), never derived. Defaults of a new file (SPEC-STORE-1 §8): id is a
slug of the project name, aliases hold the name, no capability, writes off."""

import copy
import re
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

STATES = "states"
NOT_SLUG = re.compile(r"[^a-z0-9]+")


@dataclass(frozen=True)
class DiscoveredProject:
    tenant: str
    name: str
    states: tuple[str, ...]


@dataclass(frozen=True)
class FieldChange:
    key: str
    before: Any
    after: Any


@dataclass(frozen=True)
class ProjectProposal:
    project_id: str
    content: Mapping[str, Any]
    changes: tuple[FieldChange, ...]


def _slug(text: str) -> str:
    return NOT_SLUG.sub("-", text.lower()).strip("-")


def _new_content(read: DiscoveredProject) -> dict[str, Any]:
    return {
        "id": _slug(read.name),
        "tenant": read.tenant,
        "name": read.name,
        "aliases": [read.name],
        "adoProject": read.name,
        STATES: list(read.states),
        "capabilities": [],
        "write_enabled": False,
    }


def propose_project(read: DiscoveredProject, existing: Mapping[str, Any] | None) -> ProjectProposal:
    before: Mapping[str, Any] = existing or {}
    # Deep copy: the proposal shares no list with the caller's mapping.
    content = (
        {**copy.deepcopy(dict(existing)), STATES: list(read.states)}
        if existing is not None
        else _new_content(read)
    )
    changes = tuple(
        FieldChange(key, before.get(key), value)
        for key, value in content.items()
        if before.get(key) != value
    )
    return ProjectProposal(content["id"], MappingProxyType(content), changes)
