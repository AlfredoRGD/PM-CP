"""Project model and read port (REQ-API-009). Shape follows the console's portfolio port
(apps/web/src/portfolio/application/ports.ts), with snake_case names."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class JiraCounterpart:
    name: str
    unpaired_items: int


@dataclass(frozen=True)
class Project:
    id: str
    name: str
    description: str
    organization: str
    current_sprint: str
    capacity_hours: int
    estimated_hours: int
    # Only some projects have a Jira counterpart.
    jira: JiraCounterpart | None


class ProjectsUnavailableError(Exception):
    """The projects source did not answer; never to be confused with an empty list."""


class ProjectReader(Protocol):
    def list_projects(self) -> tuple[Project, ...]:
        """Raises ProjectsUnavailableError when the source cannot be reached."""
        ...
