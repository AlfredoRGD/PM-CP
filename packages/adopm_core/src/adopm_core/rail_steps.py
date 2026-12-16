"""Step models of the write rail (REQ-WRI-001). A step is one atomic change of a plan; an
invalid step cannot be constructed. Minimal types: SPEC-WRITE-1 §9.2 (E4 may replace them)."""

from dataclasses import dataclass
from datetime import date
from typing import Any, ClassVar


class StepError(ValueError):
    """A step is invalid for its kind."""


def _require_id(name: str, value: int) -> None:
    if value < 1:
        raise StepError(f"{name} must be a positive id")


def _require_text(name: str, value: str) -> None:
    if not value.strip():
        raise StepError(f"{name} must not be empty")


@dataclass(frozen=True)
class PatchField:
    kind: ClassVar[str] = "patch_field"
    item_id: int
    field: str
    before: str
    after: str
    # Revision the item had when the plan was built (the `test /rev` of REQ-WRI-004).
    revision: int

    def __post_init__(self) -> None:
        _require_id("item_id", self.item_id)
        _require_text("field", self.field)
        if self.revision < 0:
            raise StepError("revision must not be negative")


@dataclass(frozen=True)
class AddRelation:
    kind: ClassVar[str] = "add_relation"
    source_id: int
    target_id: int
    relation: str

    def __post_init__(self) -> None:
        _require_id("source_id", self.source_id)
        _require_id("target_id", self.target_id)
        _require_text("relation", self.relation)
        if self.source_id == self.target_id:
            raise StepError("an item cannot be related to itself")


@dataclass(frozen=True)
class CreateItem:
    kind: ClassVar[str] = "create_item"
    item_type: str
    title: str
    # Parent is referenced by id only (aggregate-by-ID).
    parent_id: int | None = None

    def __post_init__(self) -> None:
        _require_text("item_type", self.item_type)
        _require_text("title", self.title)
        if self.parent_id is not None:
            _require_id("parent_id", self.parent_id)


@dataclass(frozen=True)
class CreateIteration:
    kind: ClassVar[str] = "create_iteration"
    name: str
    start: str  # ISO date, YYYY-MM-DD
    finish: str

    def __post_init__(self) -> None:
        _require_text("name", self.name)
        try:
            first, last = date.fromisoformat(self.start), date.fromisoformat(self.finish)
        except ValueError as error:
            raise StepError("start and finish must be ISO dates") from error
        if last < first:
            raise StepError("finish must not be before start")


# An ADO capacity entry cannot exceed a day.
MAX_HOURS_PER_DAY = 24


@dataclass(frozen=True)
class SetCapacity:
    kind: ClassVar[str] = "set_capacity"
    iteration: str
    member: str
    hours_per_day: int

    def __post_init__(self) -> None:
        _require_text("iteration", self.iteration)
        _require_text("member", self.member)
        if not 0 <= self.hours_per_day <= MAX_HOURS_PER_DAY:
            raise StepError("hours_per_day must be between 0 and 24")


Step = PatchField | AddRelation | CreateItem | CreateIteration | SetCapacity

_KINDS: dict[str, type[Step]] = {
    cls.kind: cls for cls in (PatchField, AddRelation, CreateItem, CreateIteration, SetCapacity)
}


def build_step(kind: str, **data: Any) -> Step:
    """Build a step from its kind name; an unknown kind is refused."""
    if kind not in _KINDS:
        raise StepError(f"unknown step kind: {kind}")
    return _KINDS[kind](**data)
