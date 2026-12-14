"""In-memory Azure DevOps state built from the seed (SPEC-SIM-1).

Each work item keeps one field map per revision; the last one is the current item. Later tasks
(updates, creation, relations) extend this module. Field values for people are plain display
names, not identity objects (supuesto documentado: no REQ needs the identity shape).
"""

from dataclasses import dataclass, field
from typing import Any

from tools.sim.seed import load_seed

Fields = dict[str, Any]
SEED_FIELDS = {
    "type": "System.WorkItemType",
    "state": "System.State",
    "title": "System.Title",
    "assignedTo": "System.AssignedTo",
}


@dataclass
class WorkItem:
    id: int
    revisions: list[Fields]
    # Current relations only; they are not versioned per revision (supuesto documentado).
    relations: list[dict[str, Any]] = field(default_factory=list)

    @property
    def rev(self) -> int:
        return len(self.revisions)

    @property
    def fields(self) -> Fields:
        return self.revisions[-1]


@dataclass
class ProjectState:
    id: str
    name: str
    items: dict[int, WorkItem] = field(default_factory=dict)


def _seed_fields(raw: dict[str, Any], project: dict[str, Any]) -> Fields:
    iterations = {it["id"]: it["name"] for it in project["iterations"]}
    fields: Fields = {SEED_FIELDS[key]: raw[key] for key in SEED_FIELDS if key in raw}
    fields["System.Id"] = raw["id"]
    fields["System.TeamProject"] = project["name"]
    fields["System.IterationPath"] = f"{project['name']}\\{iterations[raw['iteration']]}"
    return fields


def _seed_item(raw: dict[str, Any], project: dict[str, Any]) -> WorkItem:
    """`history` lists the earlier revisions as overrides of the current fields, so the seed
    states the revision number (rev = len(history) + 1) without repeating every field."""
    current = _seed_fields(raw, project)
    earlier = [
        {**current, **{SEED_FIELDS[k]: v for k, v in override.items()}}
        for override in raw.get("history", [])
    ]
    return WorkItem(raw["id"], [*earlier, current])


class AdoState:
    def __init__(self) -> None:
        self._projects: dict[tuple[str, str], ProjectState] = {}
        for org in load_seed()["organisations"]:
            for project in org["projects"]:
                state = ProjectState(project["id"], project["name"])
                state.items = {raw["id"]: _seed_item(raw, project) for raw in project["workItems"]}
                self._projects[(org["id"], project["id"])] = state
                self._projects[(org["name"], project["name"])] = state
                self._projects[(org["id"], project["name"])] = state
                self._projects[(org["name"], project["id"])] = state

    def project(self, org: str, project: str) -> ProjectState | None:
        """Organisation and project may be given by id or by name."""
        return self._projects.get((org, project))

    def next_id(self) -> int:
        """Ids are unique across projects, like the organisation-wide ids of the real service."""
        used = [i for p in self._projects.values() for i in p.items]
        return max(used, default=0) + 1
