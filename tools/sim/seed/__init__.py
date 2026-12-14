"""Fictitious seed data for the simulators (SPEC-SIM-1, REQ-SIM-001)."""

import json
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

SEED_FILE = Path(__file__).with_name("seed.json")


_override: list[dict[str, Any]] = []


@contextmanager
def use_seed(seed: dict[str, Any]) -> Iterator[None]:
    """Servers built inside the block read `seed` instead of the file (REQ-SIM-015)."""
    _override.append(seed)
    try:
        yield
    finally:
        _override.pop()


def load_seed() -> dict[str, Any]:
    if _override:
        return _override[-1]
    data: dict[str, Any] = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    return data
