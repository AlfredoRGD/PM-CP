"""Named scenarios: a data file per scenario applied as an overlay on the base seeds (REQ-SIM-015).

A scenario file is {"ado": <partial seed.json>, "jira": <partial jira.json>}; both keys are
optional. Overlay rule (supuesto documentado): objects merge key by key; lists whose entries all
carry an `id` or `key` merge by that identity (same one replaces, new ones are appended); any
other list is replaced whole.
"""

import copy
import json
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from tools.sim.jira.app import load_jira_seed
from tools.sim.seed import load_seed, use_seed

DIRECTORY = Path(__file__).parent
SCENARIOS = tuple(sorted(path.stem for path in DIRECTORY.glob("*.json")))
IDENTITIES = ("id", "key")


def _identity(entries: list[Any]) -> str | None:
    for name in IDENTITIES:
        if entries and all(isinstance(e, dict) and name in e for e in entries):
            return name
    return None


def _merge_lists(base: list[Any], overlay: list[Any]) -> list[Any]:
    name = _identity(base) if _identity(overlay) is None else _identity(overlay)
    if name is None or _identity(base) != name:
        return copy.deepcopy(overlay)
    merged = {entry[name]: entry for entry in base}
    for entry in overlay:
        merged[entry[name]] = merge(merged.get(entry[name], {}), entry)
    return copy.deepcopy(list(merged.values()))


def merge(base: Any, overlay: Any) -> Any:
    if isinstance(base, dict) and isinstance(overlay, dict):
        return {**base, **{k: merge(base.get(k), v) for k, v in overlay.items()}}
    if isinstance(base, list) and isinstance(overlay, list):
        return _merge_lists(base, overlay)
    return copy.deepcopy(overlay)


def load_scenario(name: str) -> dict[str, Any]:
    """The full ADO and Jira seeds with the scenario applied. Unknown name: KeyError."""
    if name not in SCENARIOS:
        raise KeyError(name)
    overlay = json.loads((DIRECTORY / f"{name}.json").read_text(encoding="utf-8"))
    return {
        "ado": merge(load_seed(), overlay.get("ado", {})),
        "jira": merge(load_jira_seed(), overlay.get("jira", {})),
    }


@contextmanager
def use_scenario(name: str) -> Iterator[None]:
    """ADO servers built inside the block serve the scenario; for Jira pass
    `load_scenario(name)["jira"]` to `create_jira_server`."""
    with use_seed(load_scenario(name)["ado"]):
        yield
