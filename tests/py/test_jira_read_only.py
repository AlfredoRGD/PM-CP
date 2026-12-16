"""REQ-PY-006: the Jira reader exposes no operation that writes (Constitution Art. VII)."""

import importlib
import inspect
import pkgutil
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import adopm_jira
import pytest
from adopm_jira.transport import ALLOWED_METHODS

WRITE_VERBS = (
    "create",
    "update",
    "delete",
    "patch",
    "post",
    "put",
    "transition",
    "write",
    "add",
    "assign",
    "set",
    "remove",
    "edit",
    "upload",
    "link",
)


def modules_of(package: ModuleType) -> list[ModuleType]:
    prefix = f"{package.__name__}."
    nested = pkgutil.walk_packages(package.__path__, prefix=prefix)
    return [package, *(importlib.import_module(info.name) for info in nested)]


def callables_of(module: ModuleType) -> Iterator[str]:
    for name, member in inspect.getmembers(module, callable):
        yield name
        if inspect.isclass(member):
            yield from (n for n, _ in inspect.getmembers(member, callable))


def write_operations(package: ModuleType) -> list[str]:
    """Callables in the package and all its nested modules whose name starts with a write verb."""
    return sorted(
        {
            f"{module.__name__}.{name}"
            for module in modules_of(package)
            for name in callables_of(module)
            if name.lower().startswith(WRITE_VERBS)
        }
    )


@pytest.fixture
def seeded(tmp_path: Path) -> Iterator[Path]:
    root = tmp_path / "seeded_jira"
    (root / "sub").mkdir(parents=True)
    for init in (root / "__init__.py", root / "sub" / "__init__.py"):
        init.write_text("")
    sys.path.insert(0, str(tmp_path))
    yield root
    sys.path.remove(str(tmp_path))
    for name in [m for m in sys.modules if m.startswith("seeded_jira")]:
        del sys.modules[name]


def test_REQ_PY_006_the_jira_reader_has_no_write_operation() -> None:
    assert write_operations(adopm_jira) == []


def test_REQ_STO_009_the_jira_transport_allows_no_method_but_get() -> None:
    assert frozenset({"GET"}) == ALLOWED_METHODS


def test_REQ_PY_006_a_write_like_method_fails_naming_it(seeded: Path) -> None:
    (seeded / "client.py").write_text(
        "POST_TIMEOUT = 5\n\n\nclass JiraClient:\n    def transition_issue(self) -> None: ...\n\n\n"
        "def get_issue() -> None: ...\n"
    )
    package = importlib.import_module("seeded_jira")
    assert write_operations(package) == ["seeded_jira.client.transition_issue"]


def test_REQ_PY_006_a_write_in_a_nested_module_fails_naming_it(seeded: Path) -> None:
    (seeded / "sub" / "deep.py").write_text("def add_comment() -> None: ...\n")
    package = importlib.import_module("seeded_jira")
    assert write_operations(package) == ["seeded_jira.sub.deep.add_comment"]
