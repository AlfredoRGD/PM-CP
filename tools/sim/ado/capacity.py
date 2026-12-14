"""Capacity per person and team days off of a team iteration (SPEC-SIM-1, REQ-SIM-008).

Read all: GET {org}/{project}/{team}/_apis/work/teamsettings/iterations/{id}/capacities ->
{teamMembers, totalCapacityPerDay, totalDaysOff}
https://learn.microsoft.com/en-us/rest/api/azure/devops/work/capacities/get-capacities-with-identity-ref-and-totals?view=azure-devops-rest-7.1
Update one person: PATCH .../iterations/{id}/capacities/{teamMemberId}, body {activities[{name,
capacityPerDay}], daysOff[{start, end}]}, answers 200 with the member capacity
https://learn.microsoft.com/en-us/rest/api/azure/devops/work/capacities/update?view=azure-devops-rest-7.1
Team days off: GET/PATCH .../iterations/{id}/teamdaysoff, body {daysOff[{start, end}]}
https://learn.microsoft.com/en-us/rest/api/azure/devops/work/teamdaysoff/update?view=azure-devops-rest-7.1
Supuestos documentados: every team member is listed, with no activities until set; the GET of
team days off has no fetched page, it answers the PATCH shape; `totalDaysOff` counts the days
(both ends included) of the members' ranges only; an iteration the team has not added, or a
person outside the team, answers 404; an absent `activities`/`daysOff` key keeps the stored
value (the pages do not say)."""

import json
import re
from datetime import datetime
from typing import Any

from tools.sim.ado.sprintdata import (
    PROJECT_BASE,
    TEAM,
    Capacity,
    Range,
    Sprints,
    TeamData,
)
from tools.sim.common import HTTP_NOT_FOUND, HTTP_OK, Request, Response, SimServer

NOT_IN_TEAM = "iteration not found for the team"


def _days(day_range: Range) -> int:
    start = datetime.fromisoformat(day_range["start"])
    end = datetime.fromisoformat(day_range["end"])
    return (end - start).days + 1


def _member(team: TeamData, iteration: str, key: str, name: str) -> dict[str, Any]:
    entry = team.capacity.get((iteration, key), Capacity())
    return {
        "teamMember": {"id": key, "displayName": name},
        "activities": entry.activities,
        "daysOff": entry.days_off,
    }


def _totals(members: list[dict[str, Any]]) -> dict[str, Any]:
    per_day = sum(a["capacityPerDay"] for m in members for a in m["activities"])
    days_off = sum(_days(r) for m in members for r in m["daysOff"])
    return {"teamMembers": members, "totalCapacityPerDay": per_day, "totalDaysOff": days_off}


class _Capacity:
    def __init__(self, sprints: Sprints) -> None:
        self.sprints = sprints

    def scoped(self, match: re.Match[str]) -> tuple[TeamData, str] | None:
        found = self.sprints.team(match)
        if found is None or match["iteration"] not in found[1].iterations:
            return None
        return found[1], match["iteration"]

    def read(self, _request: Request, match: re.Match[str]) -> Response:
        scope = self.scoped(match)
        if scope is None:
            return Response(HTTP_NOT_FOUND, {"message": NOT_IN_TEAM})
        team, iteration = scope
        members = [_member(team, iteration, key, name) for key, name in team.members.items()]
        return Response(HTTP_OK, _totals(members))

    def update(self, request: Request, match: re.Match[str]) -> Response:
        scope = self.scoped(match)
        if scope is None or match["member"] not in scope[0].members:
            return Response(HTTP_NOT_FOUND, {"message": "iteration or team member not found"})
        team, iteration = scope
        key = match["member"]
        entry = team.capacity.setdefault((iteration, key), Capacity())
        body = json.loads(request.body or b"{}")
        entry.activities = body.get("activities", entry.activities)
        entry.days_off = body.get("daysOff", entry.days_off)
        return Response(HTTP_OK, _member(team, iteration, key, team.members[key]))

    def read_days_off(self, _request: Request, match: re.Match[str]) -> Response:
        scope = self.scoped(match)
        if scope is None:
            return Response(HTTP_NOT_FOUND, {"message": NOT_IN_TEAM})
        team, iteration = scope
        return Response(HTTP_OK, {"daysOff": team.days_off.get(iteration, [])})

    def write_days_off(self, request: Request, match: re.Match[str]) -> Response:
        scope = self.scoped(match)
        if scope is None:
            return Response(HTTP_NOT_FOUND, {"message": NOT_IN_TEAM})
        team, iteration = scope
        body = json.loads(request.body or b"{}")
        team.days_off[iteration] = body.get("daysOff", team.days_off.get(iteration, []))
        return Response(HTTP_OK, {"daysOff": team.days_off[iteration]})


def register(server: SimServer, sprints: Sprints) -> None:
    handlers = _Capacity(sprints)
    base = PROJECT_BASE + TEAM + r"/_apis/work/teamsettings/iterations/(?P<iteration>[^/]+)"
    server.route("GET", base + "/capacities", handlers.read)
    server.route("PATCH", base + r"/capacities/(?P<member>[^/]+)", handlers.update)
    server.route("GET", base + "/teamdaysoff", handlers.read_days_off)
    server.route("PATCH", base + "/teamdaysoff", handlers.write_days_off)
