"""Fictitious seed data for the simulators (SPEC-SIM-1, REQ-SIM-001)."""

import json
from pathlib import Path
from typing import Any

SEED_FILE = Path(__file__).with_name("seed.json")


def load_seed() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    return data
