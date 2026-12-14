"""REQ-API-009: the Azure DevOps reader lists the simulator's projects and fails explicitly."""

from collections.abc import Iterator

import pytest
from adopm_ado.projects import AdoProjectReader
from adopm_core.projects import ProjectsUnavailableError

from tools.sim.ado.app import create_ado_server

ORGANISATIONS = ("org-a-ejemplo", "org-b-ejemplo")
PROJECT_COUNT = 4
UNUSED_PORT = 9


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def test_REQ_API_009_lists_the_four_seeded_projects(base_url: str) -> None:
    projects = AdoProjectReader(base_url, ORGANISATIONS).list_projects()
    assert [p.id for p in projects] == ["cs-level", "operations", "i2", "airlines"]
    assert len(projects) == PROJECT_COUNT
    assert projects[0].jira is not None and projects[0].jira.name == "Rambla"
    assert projects[1].jira is None


def test_REQ_API_009_a_stopped_simulator_is_an_explicit_error() -> None:
    reader = AdoProjectReader(f"http://127.0.0.1:{UNUSED_PORT}", ORGANISATIONS)
    with pytest.raises(ProjectsUnavailableError):
        reader.list_projects()
