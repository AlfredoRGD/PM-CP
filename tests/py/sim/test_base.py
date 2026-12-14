"""REQ-SIM-001: the simulator starts from the seed, answers its health route and listens only
on the local machine."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus

import pytest

from tools.sim.ado.app import create_ado_server
from tools.sim.seed import load_seed

TWO_ORGANISATIONS = 2
FOUR_PROJECTS = 4


def get(base_url: str, path: str) -> tuple[int, bytes]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request("GET", path)
    response = connection.getresponse()
    return response.status, response.read()


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    port = server.start()
    assert server.address == "127.0.0.1"
    yield f"http://127.0.0.1:{port}"
    server.stop()


def test_REQ_SIM_001_the_seed_has_two_organisations_and_four_projects() -> None:
    organisations = load_seed()["organisations"]
    assert len(organisations) == TWO_ORGANISATIONS
    assert sum(len(org["projects"]) for org in organisations) == FOUR_PROJECTS


def test_REQ_SIM_001_the_health_route_answers_200(base_url: str) -> None:
    status, body = get(base_url, "/health")
    assert status == HTTPStatus.OK
    assert json.loads(body) == {"status": "ok"}


def test_REQ_SIM_001_an_unknown_route_is_404(base_url: str) -> None:
    assert get(base_url, "/nope")[0] == HTTPStatus.NOT_FOUND
