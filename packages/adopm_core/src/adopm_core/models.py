"""Minimal item and iteration models (SPEC-STORE-1 §9.2, REQ-STO-011). Read-only values: no
write port exists here; readers return these and never a raw response."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkItem:
    id: int
    rev: int
    type: str
    state: str
    title: str
    iteration_path: str
    # Unassigned items are normal.
    assigned_to: str | None


@dataclass(frozen=True)
class Iteration:
    id: str
    name: str
    start_date: str | None
    finish_date: str | None
