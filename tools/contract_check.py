"""Fidelity check (REQ-SIM-018): every difference between a recorded response and the
simulator's answer to the same request, each with its JSON path. Works on parsed JSON or JSON
files only; it does not import the simulator and does no network access.
"""

import json
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PLAIN_KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


@dataclass(frozen=True)
class Difference:
    path: str
    kind: str  # "value", "type", "missing" (only recorded) or "extra" (only simulated)
    recorded: Any
    simulated: Any


def _child_path(path: str, key: str) -> str:
    return f"{path}.{key}" if PLAIN_KEY.fullmatch(key) else f"{path}[{json.dumps(key)}]"


def _kind(node: Any) -> str:
    # bool is an int subclass in Python but a different JSON type.
    return type(node).__name__


def _members(node: Any) -> dict[Any, Any]:
    return dict(enumerate(node)) if isinstance(node, list) else node


def _differences(recorded: Any, simulated: Any, path: str) -> Iterator[Difference]:
    if _kind(recorded) != _kind(simulated):
        yield Difference(path, "type", recorded, simulated)
    elif isinstance(recorded, dict | list):
        yield from _compare_members(_members(recorded), _members(simulated), path)
    elif recorded != simulated:
        yield Difference(path, "value", recorded, simulated)


def _compare_members(
    recorded: dict[Any, Any], simulated: dict[Any, Any], path: str
) -> Iterator[Difference]:
    for key in sorted(recorded.keys() | simulated.keys(), key=str):
        child = f"{path}[{key}]" if isinstance(key, int) else _child_path(path, key)
        if key not in simulated:
            yield Difference(child, "missing", recorded[key], None)
        elif key not in recorded:
            yield Difference(child, "extra", None, simulated[key])
        else:
            yield from _differences(recorded[key], simulated[key], child)


def compare(recorded: Any, simulated: Any) -> list[Difference]:
    """All differences, ordered by path."""
    return list(_differences(recorded, simulated, "$"))


def _load(source: Path | dict[str, Any]) -> Any:
    if isinstance(source, Path):
        return json.loads(source.read_text(encoding="utf-8"))
    return source


def compare_files(recording: Path, simulated: Path | dict[str, Any]) -> list[Difference]:
    """Compare a recording file with the simulator's answer (a JSON file or a dict)."""
    return compare(_load(recording), _load(simulated))


def main(argv: list[str]) -> int:
    recording, simulated = (Path(argument) for argument in argv)
    differences = compare_files(recording, simulated)
    for difference in differences:
        print(f"{difference.kind:8} {difference.path}")
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
