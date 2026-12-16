"""REQ-STO-011: Azure DevOps responses become domain models; no raw response crosses the port."""

from collections.abc import Iterator
from typing import Any

import httpx
import pytest
from adopm_ado.convert import iteration_from_ado, project_from_ado, work_item_from_ado
from adopm_ado.items import read_work_items
from adopm_ado.transport import AdoTransport
from adopm_core.models import Iteration, WorkItem

from tools.sim.ado.app import create_ado_server
from tools.sim.common import Request

UNPAIRED = 4
PROJECT = "Proyecto 1 (ejemplo)"


@pytest.fixture
def transport() -> Iterator[AdoTransport]:
    sim = create_ado_server()

    def handle(request: httpx.Request) -> httpx.Response:
        path = request.url.raw_path.decode()
        answer = sim.dispatch(Request(request.method, path, {}, request.content))
        return httpx.Response(answer.status, json=answer.body)

    yield AdoTransport("https://ado.ejemplo.test", transport=httpx.MockTransport(handle))


def test_REQ_STO_011_seed_items_become_work_items(transport: AdoTransport) -> None:
    raw = read_work_items(transport, "/org-a-ejemplo/proj-1/_apis/wit/workitemsbatch", [1, 2])
    items = [work_item_from_ado(entry) for entry in raw]
    assert items[0] == WorkItem(
        1,
        1,
        "Product Backlog Item",
        "New",
        "R-12 (ejemplo)",
        f"{PROJECT}\\Sprint 1 (ejemplo)",
        "Persona A",
    )
    assert [i.rev for i in items] == [1, 3]


def test_REQ_STO_011_an_unknown_field_is_ignored_not_returned() -> None:
    raw: dict[str, Any] = {
        "id": 9,
        "rev": 1,
        "fields": {
            "System.WorkItemType": "Bug",
            "System.State": "New",
            "System.Title": "T",
            "System.IterationPath": "P\\S",
            "Custom.Secret": "x",
        },
        "url": "http://x",
    }
    item = work_item_from_ado(raw)
    assert item.assigned_to is None
    assert "Custom.Secret" not in repr(item)


def test_REQ_STO_011_a_real_identity_object_gives_its_display_name() -> None:
    raw: dict[str, Any] = {
        "id": 9,
        "rev": 1,
        "fields": {
            "System.WorkItemType": "Bug",
            "System.State": "New",
            "System.Title": "T",
            "System.IterationPath": "P\\S",
            "System.AssignedTo": {"displayName": "Persona A", "uniqueName": "a@ejemplo.test"},
        },
    }
    assert work_item_from_ado(raw).assigned_to == "Persona A"


def test_REQ_STO_011_a_missing_required_field_is_an_explicit_error() -> None:
    with pytest.raises(ValueError, match="System.WorkItemType"):
        work_item_from_ado({"id": 9, "rev": 1, "fields": {}})


def test_REQ_STO_011_team_iterations_become_iterations(transport: AdoTransport) -> None:
    answer = transport.get_json("/org-a-ejemplo/proj-1/_apis/work/teamsettings/iterations")
    iterations = [iteration_from_ado(entry) for entry in answer["values"]]
    assert [(i.name, i.start_date) for i in iterations] == [("Sprint 1 (ejemplo)", None)]
    assert isinstance(iterations[0], Iteration)


def test_REQ_STO_011_a_project_response_becomes_a_project(transport: AdoTransport) -> None:
    answer = transport.get_json("/org-a-ejemplo/_apis/projects")
    projects = [project_from_ado(entry) for entry in answer["value"]]
    assert projects[0].id == "cs-level"
    assert projects[0].jira is not None and projects[0].jira.unpaired_items == UNPAIRED
    assert projects[1].jira is None
