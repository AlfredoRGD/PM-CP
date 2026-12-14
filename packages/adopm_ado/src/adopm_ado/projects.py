"""Minimal Azure DevOps reader: list projects (SPEC-API-2, REQ-API-009).

Reads GET {org}/_apis/projects (API 7.1). Supuesto documentado: the sprint, hours and Jira
counterpart come from the simulator-only property `x-console`; the real aggregation is E4/E6."""

import base64
import json
import urllib.error
import urllib.request
from collections.abc import Sequence
from typing import Any

from adopm_core.projects import JiraCounterpart, Project, ProjectsUnavailableError

TIMEOUT_SECONDS = 5


def _project(raw: dict[str, Any]) -> Project:
    summary = raw["x-console"]
    jira = summary["jira"]
    return Project(
        id=summary["id"],
        name=summary["name"],
        description=summary["description"],
        organization=summary["organization"],
        current_sprint=summary["currentSprint"],
        capacity_hours=summary["capacityHours"],
        estimated_hours=summary["estimatedHours"],
        jira=JiraCounterpart(jira["name"], jira["unpairedItems"]) if jira else None,
    )


class AdoProjectReader:
    def __init__(
        self, base_url: str, organisations: Sequence[str], token: str | None = None
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._organisations = tuple(organisations)
        self._token = token

    def _request(self, url: str) -> urllib.request.Request:
        request = urllib.request.Request(url)
        if self._token is not None:
            # Azure DevOps takes a token as HTTP Basic with an empty user name.
            credentials = base64.b64encode(f":{self._token}".encode()).decode()
            request.add_header("Authorization", f"Basic {credentials}")
        return request

    def _fetch(self, organisation: str) -> list[dict[str, Any]]:
        url = f"{self._base_url}/{organisation}/_apis/projects"
        try:
            with urllib.request.urlopen(self._request(url), timeout=TIMEOUT_SECONDS) as response:
                body: dict[str, Any] = json.load(response)
        except (urllib.error.URLError, OSError, ValueError) as error:
            raise ProjectsUnavailableError(f"projects of {organisation}: {error}") from error
        value: list[dict[str, Any]] = body["value"]
        return value

    def list_projects(self) -> tuple[Project, ...]:
        return tuple(_project(raw) for org in self._organisations for raw in self._fetch(org))
