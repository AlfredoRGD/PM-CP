"""REQ-API-009 (API side): the project list is read from the simulator in the portfolio shape;
an unavailable source is an explicit error, never an empty list."""

from collections.abc import Iterator
from http import HTTPStatus

import pytest
from adopm_ado.projects import AdoProjectReader
from adopm_api.app import create_app
from adopm_api.sessions import SessionStore
from adopm_core.projects import ProjectsUnavailableError
from fastapi.testclient import TestClient

from tools.sim.ado.app import create_ado_server
from tools.sim.tokens.registry import TokenRegistry

ORGANISATIONS = ("org-a-ejemplo", "org-b-ejemplo")
PROJECT_COUNT = 4
UNUSED_PORT_URL = "http://127.0.0.1:9"
PORT_FIELDS = {
    "id",
    "name",
    "description",
    "organization",
    "currentSprint",
    "capacityHours",
    "estimatedHours",
    "jira",
}


@pytest.fixture
def simulator_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def signed_in(source_url: str) -> TestClient:
    store = SessionStore()
    reader = AdoProjectReader(source_url, ORGANISATIONS)
    client = TestClient(create_app(sessions=store, projects=reader), base_url="http://127.0.0.1")
    client.headers["Authorization"] = f"Bearer {store.open()}"
    return client


def test_REQ_API_009_lists_the_four_seeded_projects_in_the_portfolio_shape(
    simulator_url: str,
) -> None:
    response = signed_in(simulator_url).get("/portfolio/projects")
    assert response.status_code == HTTPStatus.OK
    body = response.json()
    assert len(body) == PROJECT_COUNT
    assert all(set(project) == PORT_FIELDS for project in body)
    assert body[0]["jira"] == {"name": "Rambla", "unpairedItems": 4}
    assert body[1]["jira"] is None


def test_REQ_API_009_a_stopped_simulator_is_an_explicit_error() -> None:
    response = signed_in(UNUSED_PORT_URL).get("/portfolio/projects")
    assert response.status_code == HTTPStatus.BAD_GATEWAY
    assert response.json() == {"error": "projects_unavailable"}


def test_REQ_API_009_a_guarded_source_needs_the_read_token_the_session_got_at_sign_in() -> None:
    registry = TokenRegistry()
    ado = create_ado_server(registry)
    url = f"http://127.0.0.1:{ado.start()}"
    try:
        with_token = AdoProjectReader(url, ORGANISATIONS, registry.issue("read"))
        assert len(with_token.list_projects()) == PROJECT_COUNT
        with pytest.raises(ProjectsUnavailableError):
            AdoProjectReader(url, ORGANISATIONS).list_projects()
    finally:
        ado.stop()
