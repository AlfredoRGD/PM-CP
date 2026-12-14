"""REQ-WRI-001: the write rail models exactly five step kinds and refuses an invalid step at
construction."""

import dataclasses
from collections.abc import Callable

import pytest
from adopm_core.rail_steps import (
    AddRelation,
    CreateItem,
    CreateIteration,
    PatchField,
    SetCapacity,
    StepError,
    build_step,
)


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


def test_req_wri_001_create_item_valid() -> None:
    step = CreateItem(item_type="Task", title="Tarea (ejemplo)", parent_id=5)
    assert step.kind == "create_item"
    assert build_step("create_item", item_type="Task", title="Tarea (ejemplo)", parent_id=5) == step
    assert CreateItem(item_type="Task", title="T").parent_id is None


def test_req_wri_001_create_iteration_valid() -> None:
    step = CreateIteration(name="Sprint 2 (ejemplo)", start="2026-01-05", finish="2026-01-16")
    assert step.kind == "create_iteration"
    built = build_step(
        "create_iteration", name="Sprint 2 (ejemplo)", start="2026-01-05", finish="2026-01-16"
    )
    assert built == step


def test_req_wri_001_set_capacity_valid() -> None:
    step = SetCapacity(iteration="Sprint 2 (ejemplo)", member="Persona A", hours_per_day=6)
    assert step.kind == "set_capacity"
    assert (
        build_step(
            "set_capacity", iteration="Sprint 2 (ejemplo)", member="Persona A", hours_per_day=6
        )
        == step
    )


def test_req_wri_001_exactly_five_kinds() -> None:
    kinds = {
        PatchField.kind,
        AddRelation.kind,
        CreateItem.kind,
        CreateIteration.kind,
        SetCapacity.kind,
    }
    assert kinds == {
        "patch_field",
        "add_relation",
        "create_item",
        "create_iteration",
        "set_capacity",
    }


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
        lambda: CreateItem(item_type="", title="T"),
        lambda: CreateItem(item_type="Task", title=" "),
        lambda: CreateItem(item_type="Task", title="T", parent_id=0),
        lambda: CreateIteration(name="", start="2026-01-05", finish="2026-01-16"),
        lambda: CreateIteration(name="S", start="05/01/2026", finish="2026-01-16"),
        lambda: CreateIteration(name="S", start="2026-01-16", finish="2026-01-05"),
        lambda: SetCapacity(iteration="", member="Persona A", hours_per_day=6),
        lambda: SetCapacity(iteration="S", member="", hours_per_day=6),
        lambda: SetCapacity(iteration="S", member="Persona A", hours_per_day=-1),
        lambda: SetCapacity(iteration="S", member="Persona A", hours_per_day=25),
        lambda: build_step("delete_item", item_id=1),
    ],
)
def test_req_wri_001_invalid_step_is_refused(build: Callable[[], object]) -> None:
    with pytest.raises(StepError):
        build()
