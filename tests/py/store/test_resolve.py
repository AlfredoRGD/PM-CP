"""REQ-STO-004: a project resolves only by exact alias."""

import pytest
from adopm_store.resolve import AliasError, resolve_project

PROJECTS = [
    {"id": "cs-level-id", "aliases": ["cs-level", "CSL"]},
    {"id": "ops-id", "aliases": ["ops"]},
]


def test_REQ_STO_004_an_exact_alias_resolves() -> None:
    assert resolve_project("cs-level", PROJECTS)["id"] == "cs-level-id"


@pytest.mark.parametrize("name", ["cs level", "cs-levl", "CS-LEVEL", ""])
def test_REQ_STO_004_a_similar_name_fails_naming_the_exact_aliases(name: str) -> None:
    with pytest.raises(AliasError) as error:
        resolve_project(name, PROJECTS)
    for alias in ("cs-level", "CSL", "ops"):
        assert alias in str(error.value)
