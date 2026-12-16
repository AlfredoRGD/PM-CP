"""REQ-STO-012: Azure DevOps discovery reads the project and its states and proposes a project
file as a difference; it only reads and never touches an existing file."""

from pathlib import Path

import httpx
import pytest
import yaml
from adopm_ado.discover import discover_ado_project
from adopm_ado.transport import AdoTransport, AdoTransportError

from tools.sim.ado.app import create_ado_server
from tools.sim.ado.metadata import SCRUM_STATES
from tools.sim.common import Request

ORG = "org-a-ejemplo"
TENANT = "tenant-a"
EXAMPLE = Path(__file__).resolve().parents[3] / "schemas" / "examples" / "project.valid.yaml"


class Wire:
    def __init__(self) -> None:
        self.sim = create_ado_server()
        self.methods: list[str] = []
        self.transport = AdoTransport(
            "https://ado.ejemplo.test", transport=httpx.MockTransport(self.handle)
        )

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.methods.append(request.method)
        path = request.url.raw_path.decode()
        answer = self.sim.dispatch(Request(request.method, path, {}, request.content))
        return httpx.Response(answer.status, json=answer.body)


def test_REQ_STO_012_states_are_the_ones_read_in_first_seen_order() -> None:
    proposal = discover_ado_project(Wire().transport, ORG, "proj-1", tenant=TENANT, existing=None)
    states = proposal.content["states"]
    assert len(states) == len(set(states))
    assert set(states) == {s for names in SCRUM_STATES.values() for s in names} | {"Deployed"}
    assert states[:2] == ["New", "In Progress"]


def test_REQ_STO_012_the_proposal_names_the_project_read() -> None:
    proposal = discover_ado_project(Wire().transport, ORG, "proj-1", tenant=TENANT, existing=None)
    assert proposal.content["name"] == "Proyecto 1 (ejemplo)"
    assert proposal.content["adoProject"] == "Proyecto 1 (ejemplo)"
    assert proposal.content["tenant"] == TENANT


def test_REQ_STO_012_discovery_only_reads_and_leaves_the_file_unchanged(tmp_path: Path) -> None:
    target = tmp_path / "proyecto-a.yaml"
    target.write_text(EXAMPLE.read_text())
    wire = Wire()
    proposal = discover_ado_project(
        wire.transport, ORG, "proj-1", tenant=TENANT, existing=yaml.safe_load(target.read_text())
    )
    assert set(wire.methods) == {"GET"}
    assert target.read_text() == EXAMPLE.read_text()
    assert [c.key for c in proposal.changes] == ["states"]


def test_REQ_STO_012_an_unknown_project_is_an_explicit_error() -> None:
    with pytest.raises(LookupError, match="no-existe"):
        discover_ado_project(Wire().transport, ORG, "no-existe", tenant=TENANT, existing=None)


def test_REQ_STO_012_an_unknown_organisation_fails_through_the_transport() -> None:
    with pytest.raises(AdoTransportError):
        discover_ado_project(Wire().transport, "org-x", "proj-1", tenant=TENANT, existing=None)
