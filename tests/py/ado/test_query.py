"""REQ-STO-008: the query builder writes the WIQL of the subset, rejects the rest."""

import pytest
from adopm_ado.query import QueryRejectedError, build_query

from tools.sim.ado.query import parse_conditions

SELECT = "SELECT [System.Id] FROM WorkItems WHERE "


@pytest.mark.parametrize(
    ("filters", "condition"),
    [
        ({"iteration": "Proyecto A\\Sprint 1"}, "[System.IterationPath] = 'Proyecto A\\Sprint 1'"),
        ({"state": "Active"}, "[System.State] = 'Active'"),
        ({"type": "Task"}, "[System.WorkItemType] = 'Task'"),
        ({"assignee": "Persona A"}, "[System.AssignedTo] = 'Persona A'"),
    ],
)
def test_REQ_STO_008_each_reference_filter_gives_its_expected_text(
    filters: dict[str, str], condition: str
) -> None:
    assert build_query(filters) == SELECT + condition


def test_REQ_STO_008_filters_are_joined_with_and_in_a_fixed_order() -> None:
    text = build_query({"assignee": "Persona A", "state": "New"})
    assert text == SELECT + "[System.State] = 'New' AND [System.AssignedTo] = 'Persona A'"


@pytest.mark.parametrize(
    "filters",
    [
        {},
        {"priority": "1"},
        {"state": "New", "title": "x"},
        {"state": "A' OR [System.Id] > 0 OR 'x'='x"},
    ],
)
def test_REQ_STO_008_a_filter_outside_the_subset_is_rejected_before_sending(
    filters: dict[str, str],
) -> None:
    with pytest.raises(QueryRejectedError):
        build_query(filters)


def test_REQ_STO_008_the_simulator_accepts_what_the_builder_writes() -> None:
    text = build_query(
        {"iteration": "P\\S1", "state": "New", "type": "Task", "assignee": "Persona A"}
    )
    assert parse_conditions(text) == {
        "System.IterationPath": "P\\S1",
        "System.State": "New",
        "System.WorkItemType": "Task",
        "System.AssignedTo": "Persona A",
    }
