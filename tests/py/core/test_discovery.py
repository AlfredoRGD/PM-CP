"""REQ-STO-012: discovery proposes `projects/<project>.yaml` as a difference that validates and
never overwrites an existing file (the proposal is a value; only the store writes)."""

import dataclasses
import json
from pathlib import Path

import pytest
import yaml
from adopm_core.discovery import DiscoveredProject, FieldChange, propose_project
from jsonschema import Draft202012Validator

SCHEMA = Path(__file__).resolve().parents[3] / "schemas" / "project.schema.json"
EXAMPLE = Path(__file__).resolve().parents[3] / "schemas" / "examples" / "project.valid.yaml"
STATES = ("New", "Approved", "Done")
ATTRIBUTE = "project_id"
READ = DiscoveredProject(tenant="org-a-ejemplo", name="Proyecto 1 (ejemplo)", states=STATES)


def assert_valid(content: object) -> None:
    Draft202012Validator(json.loads(SCHEMA.read_text())).validate(content)


def test_REQ_STO_012_a_new_project_proposal_validates() -> None:
    proposal = propose_project(READ, existing=None)
    assert_valid(dict(proposal.content))
    assert proposal.project_id == "proyecto-1-ejemplo"
    assert proposal.content["states"] == list(STATES)
    assert proposal.content["write_enabled"] is False


def test_REQ_STO_012_a_new_project_lists_every_key_as_a_change() -> None:
    proposal = propose_project(READ, existing=None)
    assert {c.key for c in proposal.changes} == set(proposal.content)
    assert all(c.before is None for c in proposal.changes)


def test_REQ_STO_012_an_existing_file_keeps_its_values_and_only_states_change() -> None:
    existing = yaml.safe_load(EXAMPLE.read_text())
    proposal = propose_project(READ, existing=existing)
    assert_valid(dict(proposal.content))
    assert proposal.project_id == existing["id"]
    assert proposal.changes == (FieldChange("states", existing["states"], list(STATES)),)
    assert {k: v for k, v in proposal.content.items() if k != "states"} == {
        k: v for k, v in existing.items() if k != "states"
    }


def test_REQ_STO_012_same_states_give_no_change() -> None:
    existing = yaml.safe_load(EXAMPLE.read_text())
    read = dataclasses.replace(READ, states=tuple(existing["states"]))
    assert propose_project(read, existing=existing).changes == ()


def test_REQ_STO_012_the_existing_mapping_is_not_modified() -> None:
    existing = yaml.safe_load(EXAMPLE.read_text())
    before = json.dumps(existing, sort_keys=True)
    propose_project(READ, existing=existing)
    assert json.dumps(existing, sort_keys=True) == before


def test_REQ_STO_012_the_proposal_shares_no_list_with_the_existing_file() -> None:
    existing = yaml.safe_load(EXAMPLE.read_text())
    proposal = propose_project(READ, existing=existing)
    proposal.content["aliases"].append("otro")
    assert "otro" not in existing["aliases"]


def test_REQ_STO_012_the_proposal_is_an_immutable_value() -> None:
    proposal = propose_project(READ, existing=None)
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(proposal, ATTRIBUTE, "otro")
