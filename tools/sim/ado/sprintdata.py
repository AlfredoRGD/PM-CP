"""In-memory iterations, team iterations and capacity, seeded from tools/sim/seed (REQ-SIM-008).

Kept apart from AdoState on purpose: it only reads the seed. Iteration nodes are identified by
the seed id or, for new ones, a generated UUID (the docs call the node GUID `identifier`).
Team members get a deterministic UUID derived from their name (supuesto documentado: the seed
holds display names only, and the real API addresses members by identity GUID)."""

import re
import uuid
from dataclasses import dataclass, field
from typing import Any

from tools.sim.ado.state import AdoState
from tools.sim.seed import load_seed

ROOT = "Iteration"
PROJECT_BASE = r"/(?P<org>[^/]+)/(?P<project>[^/]+)"
TEAM = r"(?:/(?P<team>[^/]+))?"  # optional in every team-scoped Azure DevOps URL
Range = dict[str, str]


@dataclass
class IterationNode:
    identifier: str
    name: str
    path: str  # classification path, e.g. "\\Proyecto\\Iteration\\Sprint 1"
    attributes: dict[str, Any] = field(
        default_factory=lambda: {"startDate": None, "finishDate": None}
    )

    @property
    def team_path(self) -> str:
        """Path as team iterations show it: no leading slash and no `Iteration` root."""
        return self.path.removeprefix("\\").replace(f"\\{ROOT}", "", 1)


@dataclass
class Capacity:
    activities: list[dict[str, Any]] = field(default_factory=list)
    days_off: list[Range] = field(default_factory=list)


@dataclass
class TeamData:
    id: str
    name: str
    members: dict[str, str]  # member id -> display name
    iterations: list[str] = field(default_factory=list)
    days_off: dict[str, list[Range]] = field(default_factory=dict)
    capacity: dict[tuple[str, str], Capacity] = field(default_factory=dict)


@dataclass
class ProjectData:
    name: str
    nodes: dict[str, IterationNode] = field(default_factory=dict)
    teams: list[TeamData] = field(default_factory=list)

    def team(self, key: str | None) -> TeamData | None:
        """The team by id or name; without a key, the project's first (default) team."""
        if key is None:
            return self.teams[0] if self.teams else None
        return next((t for t in self.teams if key in (t.id, t.name)), None)


def member_id(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, name))


def _team(raw: dict[str, Any], project: dict[str, Any]) -> TeamData:
    team = TeamData(raw["id"], raw["name"], {member_id(n): n for n in raw["members"]})
    team.iterations = list(project.get("teamIterations", {}).get(raw["id"], []))
    for entry in project.get("capacities", []):
        if entry["team"] == raw["id"]:
            key = (entry["iteration"], member_id(entry["member"]))
            team.capacity[key] = Capacity(list(entry["activities"]))
    return team


def _project(raw: dict[str, Any]) -> ProjectData:
    data = ProjectData(raw["name"])
    for it in raw["iterations"]:
        path = f"\\{raw['name']}\\{ROOT}\\{it['name']}"
        data.nodes[it["id"]] = IterationNode(it["id"], it["name"], path)
    data.teams = [_team(team, raw) for team in raw["teams"]]
    return data


def load_sprint_data() -> dict[str, ProjectData]:
    """Project data keyed by project id."""
    return {
        project["id"]: _project(project)
        for org in load_seed()["organisations"]
        for project in org["projects"]
    }


class Sprints:
    """Sprint data plus the lookups every handler needs (organisation and project by id or name)."""

    def __init__(self, state: AdoState) -> None:
        self._state = state
        self.projects = load_sprint_data()

    def project(self, match: re.Match[str]) -> ProjectData | None:
        found = self._state.project(match["org"], match["project"])
        return self.projects.get(found.id) if found else None

    def team(self, match: re.Match[str]) -> tuple[ProjectData, TeamData] | None:
        data = self.project(match)
        team = data.team(match.groupdict().get("team")) if data else None
        return (data, team) if data and team else None
