"""REQ-SIM-015: each named scenario loads and its test checks the case it names."""

import http.client
import json
from collections.abc import Iterator
from difflib import SequenceMatcher
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server
from tools.sim.jira.app import create_jira_server
from tools.sim.scenarios import SCENARIOS, load_scenario, use_scenario

PROJECT = "/org-a/proj-1"
CAPACITIES = PROJECT + "/team-1/_apis/work/teamsettings/iterations/it-1/capacities"
SPRINT = "Proyecto 1 (ejemplo)\\Sprint 1 (ejemplo)"
WORKING_DAYS = 10  # docs/golden/capacity.json
HOURS_PER_ITEM = 8  # the simulator keeps no estimates; one committed item stands for a day
SIMILAR = 0.8
MIN_DISTINCT_STATES = 4
MIN_NEAR_MATCHES = 2


def call(base_url: str, method: str, path: str, body: Any = None) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    payload = json.dumps(body).encode() if body is not None else None
    connection.request(method, path, payload)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


def items_where(base_url: str, where: str) -> list[dict[str, Any]]:
    _, found = call(
        base_url,
        "POST",
        PROJECT + "/_apis/wit/wiql",
        {"query": f"SELECT [System.Id] FROM WorkItems WHERE {where}"},
    )
    ids = [item["id"] for item in found["workItems"]]
    _, batch = call(base_url, "POST", PROJECT + "/_apis/wit/workitemsbatch", {"ids": ids})
    return [item["fields"] for item in batch["value"]]


def in_sprint(base_url: str) -> list[dict[str, Any]]:
    return items_where(base_url, f"[System.IterationPath] = '{SPRINT}'")


@pytest.fixture
def ado(request: pytest.FixtureRequest) -> Iterator[str]:
    with use_scenario(request.param):
        server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


@pytest.fixture
def jira(request: pytest.FixtureRequest) -> Iterator[str]:
    server = create_jira_server(load_scenario(request.param)["jira"])
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def test_REQ_SIM_015_the_four_named_scenarios_exist() -> None:
    assert set(SCENARIOS) == {
        "sprint-a-medias",
        "parejas-dudosas",
        "delivery-incompleta",
        "capacidad-excedida",
    }


def test_REQ_SIM_015_an_unknown_scenario_is_refused() -> None:
    with pytest.raises(KeyError):
        load_scenario("no-existe")


@pytest.mark.parametrize("ado", ["sprint-a-medias"], indirect=True)
def test_REQ_SIM_015_sprint_a_medias_has_items_in_mixed_states(ado: str) -> None:
    states = {fields["System.State"] for fields in in_sprint(ado)}
    assert {"New", "Approved", "Committed", "Done"} <= states
    assert len(states) >= MIN_DISTINCT_STATES


@pytest.mark.parametrize("ado", ["delivery-incompleta"], indirect=True)
def test_REQ_SIM_015_delivery_incompleta_merges_items_that_are_not_deployed(ado: str) -> None:
    merged = {}
    for item in (30, 31, 32):
        _, body = call(ado, "GET", f"{PROJECT}/_apis/wit/workItems/{item}/pullrequests")
        if body["count"]:
            _, batch = call(ado, "POST", PROJECT + "/_apis/wit/workitemsbatch", {"ids": [item]})
            merged[item] = batch["value"][0]["fields"]["System.State"]
    assert set(merged) == {30, 31, 32}
    assert "Deployed" in merged.values()
    assert [s for s in merged.values() if s != "Deployed"]


@pytest.mark.parametrize("ado", ["capacidad-excedida"], indirect=True)
def test_REQ_SIM_015_capacidad_excedida_loads_more_than_the_capacity(ado: str) -> None:
    status, body = call(ado, "GET", CAPACITIES)
    assert status == HTTPStatus.OK
    for member in body["teamMembers"]:
        name = member["teamMember"]["displayName"]
        capacity = WORKING_DAYS * sum(a["capacityPerDay"] for a in member["activities"])
        load = HOURS_PER_ITEM * len(items_where(ado, f"[System.AssignedTo] = '{name}'"))
        assert load > capacity, name


def titles(ado_url: str) -> list[str]:
    return [fields["System.Title"] for fields in in_sprint(ado_url)]


@pytest.mark.parametrize("ado", ["parejas-dudosas"], indirect=True)
@pytest.mark.parametrize("jira", ["parejas-dudosas"], indirect=True)
def test_REQ_SIM_015_parejas_dudosas_has_several_near_matches_and_no_exact_one(
    ado: str, jira: str
) -> None:
    _, found = call(jira, "GET", "/rest/api/3/issue/R-20")
    summary = found["fields"]["summary"]
    near = [t for t in titles(ado) if SequenceMatcher(None, summary, t).ratio() >= SIMILAR]
    assert len(near) >= MIN_NEAR_MATCHES
    assert summary not in near
