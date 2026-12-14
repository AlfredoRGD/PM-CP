"""REQ-SIM-008: capacity per person and the team's days off read back what was written."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

ITERATION = "/org-a/proj-1/_apis/work/teamsettings/iterations/it-1"
CAPACITIES = ITERATION + "/capacities"
DAYS_OFF = ITERATION + "/teamdaysoff"
RANGE = {"start": "2026-01-08T00:00:00Z", "end": "2026-01-09T00:00:00Z"}
RANGE_DAYS = 2
PER_DAY = 4
SEED_CAPACITY = 6


def call(base_url: str, method: str, path: str, body: Any = None) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    payload = json.dumps(body).encode() if body is not None else None
    connection.request(method, path, payload)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def member_id(base_url: str, name: str) -> str:
    _, body = call(base_url, "GET", CAPACITIES)
    return str(
        next(m for m in body["teamMembers"] if m["teamMember"]["displayName"] == name)[
            "teamMember"
        ]["id"]
    )


def test_REQ_SIM_008_capacity_lists_every_team_member(base_url: str) -> None:
    status, body = call(base_url, "GET", CAPACITIES)
    assert status == HTTPStatus.OK
    people = {m["teamMember"]["displayName"]: m for m in body["teamMembers"]}
    assert set(people) == {"Persona A", "Persona B"}
    assert people["Persona A"]["activities"] == [
        {"name": "Development", "capacityPerDay": SEED_CAPACITY}
    ]
    assert people["Persona B"]["activities"] == []
    assert body["totalCapacityPerDay"] == SEED_CAPACITY
    assert body["totalDaysOff"] == 0


def test_REQ_SIM_008_updated_capacity_reads_back(base_url: str) -> None:
    person = member_id(base_url, "Persona B")
    update = {"activities": [{"name": "Testing", "capacityPerDay": PER_DAY}], "daysOff": [RANGE]}
    status, written = call(base_url, "PATCH", f"{CAPACITIES}/{person}", update)
    assert status == HTTPStatus.OK
    assert written["teamMember"]["displayName"] == "Persona B"
    assert written["activities"] == update["activities"]
    _, body = call(base_url, "GET", CAPACITIES)
    persona_b = next(m for m in body["teamMembers"] if m["teamMember"]["id"] == person)
    assert persona_b["activities"] == update["activities"]
    assert persona_b["daysOff"] == [RANGE]
    assert body["totalCapacityPerDay"] == SEED_CAPACITY + PER_DAY
    assert body["totalDaysOff"] == RANGE_DAYS


def test_REQ_SIM_008_capacity_of_an_unknown_person_is_not_found(base_url: str) -> None:
    status, _ = call(base_url, "PATCH", f"{CAPACITIES}/nobody", {"activities": []})
    assert status == HTTPStatus.NOT_FOUND


def test_REQ_SIM_008_team_days_off_read_back_what_was_written(base_url: str) -> None:
    status, empty = call(base_url, "GET", DAYS_OFF)
    assert status == HTTPStatus.OK
    assert empty["daysOff"] == []
    status, written = call(base_url, "PATCH", DAYS_OFF, {"daysOff": [RANGE]})
    assert status == HTTPStatus.OK
    assert written["daysOff"] == [RANGE]
    assert call(base_url, "GET", DAYS_OFF)[1]["daysOff"] == [RANGE]


def test_REQ_SIM_008_an_iteration_outside_the_team_has_no_capacity(base_url: str) -> None:
    path = "/org-a/proj-1/_apis/work/teamsettings/iterations/it-9/capacities"
    assert call(base_url, "GET", path)[0] == HTTPStatus.NOT_FOUND
    assert call(base_url, "PATCH", path.replace("capacities", "teamdaysoff"), {})[0] == (
        HTTPStatus.NOT_FOUND
    )
