"""REQ-STO-013: Jira discovery reports the statuses, priorities, types and fields it read."""

import dataclasses

import httpx
import pytest
from adopm_jira.convert import JiraField, JiraStatus
from adopm_jira.discover import discover_jira
from adopm_jira.transport import JiraTransport

from tools.sim.common import Request
from tools.sim.jira.app import create_jira_server, load_jira_seed

ATTRIBUTE = "statuses"


class Wire:
    def __init__(self) -> None:
        self.sim = create_jira_server()
        self.methods: list[str] = []
        self.transport = JiraTransport(
            "https://jira.ejemplo.test", transport=httpx.MockTransport(self.handle)
        )

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.methods.append(request.method)
        path = request.url.raw_path.decode()
        answer = self.sim.dispatch(Request(request.method, path, {}, request.content))
        return httpx.Response(answer.status, json=answer.body)


def test_REQ_STO_013_the_report_matches_the_simulator_seed() -> None:
    seed = load_jira_seed()
    report = discover_jira(Wire().transport)
    assert report.statuses == tuple(
        JiraStatus(s["name"], s["statusCategory"]["key"]) for s in seed["statuses"]
    )
    assert report.priorities == tuple(p["name"] for p in seed["priorities"])
    assert report.issue_types == tuple(t["name"] for t in seed["issueTypes"])
    assert report.fields == tuple(
        JiraField(f["id"], f["name"], f["custom"]) for f in seed["fields"]
    )


def test_REQ_STO_013_discovery_only_reads() -> None:
    wire = Wire()
    discover_jira(wire.transport)
    assert set(wire.methods) == {"GET"}


def test_REQ_STO_013_the_report_is_an_immutable_value() -> None:
    report = discover_jira(Wire().transport)
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(report, ATTRIBUTE, ())
