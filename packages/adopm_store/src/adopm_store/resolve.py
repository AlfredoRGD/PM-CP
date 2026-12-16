"""Project resolution by exact alias (REQ-STO-004)."""

from collections.abc import Mapping, Sequence
from typing import Any


class AliasError(Exception):
    """The requested name is not an exact alias of any project."""


def resolve_project(name: str, projects: Sequence[Mapping[str, Any]]) -> Mapping[str, Any]:
    # Exact, case-sensitive match only: a similar name must never pick a project.
    for project in projects:
        if name in project["aliases"]:
            return project
    known = ", ".join(alias for project in projects for alias in project["aliases"])
    raise AliasError(f"'{name}' is not an exact alias; known aliases: {known}")
