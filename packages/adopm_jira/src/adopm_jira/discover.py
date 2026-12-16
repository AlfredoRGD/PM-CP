"""Jira discovery: what the site has (SPEC-STORE-1, REQ-STO-013). Read-only: four listings.

The report holds what was read, nothing guessed: classifying a status is E7 (JIR-002)."""

from dataclasses import dataclass

from adopm_jira.convert import (
    JiraField,
    JiraStatus,
    field_from_jira,
    name_from_jira,
    status_from_jira,
)
from adopm_jira.metadata import read_fields, read_issue_types, read_priorities, read_statuses
from adopm_jira.transport import JiraTransport


@dataclass(frozen=True)
class JiraDiscovery:
    statuses: tuple[JiraStatus, ...]
    priorities: tuple[str, ...]
    issue_types: tuple[str, ...]
    fields: tuple[JiraField, ...]


def discover_jira(transport: JiraTransport) -> JiraDiscovery:
    return JiraDiscovery(
        statuses=tuple(status_from_jira(raw) for raw in read_statuses(transport)),
        priorities=tuple(name_from_jira(raw) for raw in read_priorities(transport)),
        issue_types=tuple(name_from_jira(raw) for raw in read_issue_types(transport)),
        fields=tuple(field_from_jira(raw) for raw in read_fields(transport)),
    )
