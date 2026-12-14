"""REQ-SIM-016: one command starts the three servers and each health route answers."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus

import pytest

from tools.sim.__main__ import start_all
from tools.sim.common import SimServer
from tools.sim.scenarios import SCENARIOS


def health(port: int) -> tuple[int, dict[str, str]]:
    connection = http.client.HTTPConnection("127.0.0.1", port)
    connection.request("GET", "/health")
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def servers() -> Iterator[dict[str, tuple[SimServer, int]]]:
    started = start_all(ports=(0, 0, 0))
    yield started
    for server, _ in started.values():
        server.stop()


def test_REQ_SIM_016_the_three_health_routes_answer(
    servers: dict[str, tuple[SimServer, int]],
) -> None:
    assert set(servers) == {"ado", "jira", "tokens"}
    for _, port in servers.values():
        assert health(port) == (HTTPStatus.OK, {"status": "ok"})


def test_REQ_SIM_016_a_scenario_can_be_chosen_at_start() -> None:
    started = start_all(scenario=sorted(SCENARIOS)[0], ports=(0, 0, 0))
    try:
        assert all(health(port)[0] == HTTPStatus.OK for _, port in started.values())
    finally:
        for server, _ in started.values():
            server.stop()


def test_REQ_SIM_016_every_server_listens_only_on_the_local_machine(
    servers: dict[str, tuple[SimServer, int]],
) -> None:
    assert {server.address for server, _ in servers.values()} == {"127.0.0.1"}
