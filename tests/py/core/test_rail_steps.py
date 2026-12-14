"""REQ-WRI-001: the write rail models exactly five step kinds and refuses an invalid step at
construction."""

import dataclasses
from collections.abc import Callable

import pytest
from adopm_core.rail_steps import AddRelation, PatchField, StepError, build_step


def test_req_wri_001_patch_field_valid() -> None:
    step = PatchField(item_id=7, field="System.Title", before="A", after="B", revision=3)
    assert step.kind == "patch_field"
    assert (
        build_step(
            "patch_field", item_id=7, field="System.Title", before="A", after="B", revision=3
        )
        == step
    )


def test_req_wri_001_add_relation_valid() -> None:
    step = AddRelation(source_id=1, target_id=2, relation="Related")
    assert step.kind == "add_relation"
    assert build_step("add_relation", source_id=1, target_id=2, relation="Related") == step


def test_req_wri_001_steps_are_immutable() -> None:
    step = AddRelation(source_id=1, target_id=2, relation="Related")
    with pytest.raises(dataclasses.FrozenInstanceError):
        step.__setattr__("target_id", 3)


@pytest.mark.parametrize(
    "build",
    [
        lambda: PatchField(item_id=7, field="", before="A", after="B", revision=0),
        lambda: PatchField(item_id=-1, field="f", before="A", after="B", revision=0),
        lambda: PatchField(item_id=7, field="f", before="A", after="B", revision=-1),
        lambda: AddRelation(source_id=0, target_id=2, relation="Related"),
        lambda: AddRelation(source_id=1, target_id=1, relation="Related"),
        lambda: AddRelation(source_id=1, target_id=2, relation=""),
        lambda: build_step("delete_item", item_id=1),
    ],
)
def test_req_wri_001_invalid_step_is_refused(build: Callable[[], object]) -> None:
    with pytest.raises(StepError):
        build()
