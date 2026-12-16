"""REQ-STO-011: the minimal item and iteration models are immutable values."""

import dataclasses

import pytest
from adopm_core.models import Iteration, WorkItem

FIELD = "state"


def test_REQ_STO_011_work_item_is_an_immutable_value() -> None:
    item = WorkItem(1, 2, "Bug", "New", "R-1 (ejemplo)", "Proyecto\\Sprint 1", "Persona A")
    assert item == WorkItem(1, 2, "Bug", "New", "R-1 (ejemplo)", "Proyecto\\Sprint 1", "Persona A")
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(item, FIELD, "Done")


def test_REQ_STO_011_iteration_may_have_no_dates() -> None:
    assert Iteration("it-1", "Sprint 1 (ejemplo)", None, None).start_date is None
