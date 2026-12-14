"""Recorder anonymizer (REQ-SIM-017).

A recorded response is the only place real-looking names and identifiers could enter the
repository, so every one found is replaced by a placeholder before a recording is stored.
The same original always gets the same placeholder, which keeps references between fields
(for example a name repeated in free text) consistent. Stdlib only, no network.
"""

import json
import re
import string
from collections.abc import Iterator
from pathlib import Path
from typing import Any

NAME_KEYS = frozenset(
    {"displayName", "uniqueName", "mailAddress", "principalName", "accountName", "emailAddress"}
)
# `name` is a person/project name only under these parents; elsewhere it is a state or type.
NAMED_PARENTS = frozenset({"project", "team", "createdBy", "assignedTo", "author", "owner"})
ID_KEYS = frozenset({"id", "accountId", "descriptor", "originId"})
MIN_ID_LENGTH = 8  # shorter ids are work item numbers, which the simulator reuses as they are

GUID = re.compile(r"\b[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# The organisation is the first path segment on dev.azure.com and the subdomain elsewhere.
ORGANISATION = re.compile(
    r"dev\.azure\.com/([\w.-]+)|([\w-]+)\.(?:visualstudio\.com|atlassian\.net)"
)
ORGANISATION_KEYS = frozenset({"organization", "organisation"})


def _letters(index: int) -> str:
    """A, B, ... Z, AA, AB, ... for the 0-based index."""
    letters = ""
    index += 1
    while index:
        index, rest = divmod(index - 1, len(string.ascii_uppercase))
        letters = string.ascii_uppercase[rest] + letters
    return letters


def _strings(node: Any, key: str | None = None, parent: str | None = None) -> Iterator[Any]:
    """Every string leaf as (key, parent key, text)."""
    if isinstance(node, str):
        yield key, parent, node
    elif isinstance(node, dict):
        for child_key, child in node.items():
            yield from _strings(child, child_key, key)
    elif isinstance(node, list):
        for child in node:
            yield from _strings(child, key, parent)


def _is_name(key: str | None, parent: str | None) -> bool:
    return key in NAME_KEYS or (key == "name" and parent in NAMED_PARENTS)


class Placeholders:
    """Stable original -> placeholder map, one numbering per kind of value."""

    def __init__(self) -> None:
        self._by_original: dict[str, str] = {}
        self._count: dict[str, int] = {}

    def add(self, original: str, kind: str) -> None:
        if original in self._by_original:
            return
        number = self._count.get(kind, 0)
        self._count[kind] = number + 1
        self._by_original[original] = self._make(kind, number)

    @staticmethod
    def _make(kind: str, number: int) -> str:
        if kind == "name":
            return f"Persona {_letters(number)}"
        if kind == "email":
            return f"persona-{_letters(number).lower()}@example.invalid"
        if kind == "guid":
            return f"00000000-0000-4000-8000-{number + 1:012d}"
        if kind == "organisation":
            return f"org-ejemplo-{number + 1}"
        return f"id-ejemplo-{number + 1}"

    def replace(self, text: str) -> str:
        if not self._by_original:
            return text
        # Longest first so a value that contains another one is replaced whole.
        ordered = sorted(self._by_original, key=len, reverse=True)
        pattern = re.compile("|".join(re.escape(original) for original in ordered))
        return pattern.sub(lambda match: self._by_original[match.group(0)], text)


def _collect(response: Any) -> Placeholders:
    found = Placeholders()
    for key, parent, text in _strings(response):
        if _is_name(key, parent):
            found.add(text, "name")
        elif key in ID_KEYS and len(text) >= MIN_ID_LENGTH and not GUID.fullmatch(text):
            found.add(text, "id")
        elif key in ORGANISATION_KEYS:
            found.add(text, "organisation")
        _collect_patterns(text, found)
    return found


def _collect_patterns(text: str, found: Placeholders) -> None:
    for match in EMAIL.finditer(text):
        found.add(match.group(0), "email")
    for match in GUID.finditer(text):
        found.add(match.group(0), "guid")
    for match in ORGANISATION.finditer(text):
        found.add(match.group(1) or match.group(2), "organisation")


def _apply(node: Any, placeholders: Placeholders) -> Any:
    if isinstance(node, str):
        return placeholders.replace(node)
    if isinstance(node, dict):
        return {
            placeholders.replace(key): _apply(value, placeholders) for key, value in node.items()
        }
    if isinstance(node, list):
        return [_apply(child, placeholders) for child in node]
    return node


def anonymize(response: Any) -> Any:
    """A copy of the parsed JSON response with names and identifiers replaced."""
    return _apply(response, _collect(response))


def anonymize_file(source: Path, target: Path) -> None:
    response = json.loads(source.read_text(encoding="utf-8"))
    anonymized = json.dumps(anonymize(response), ensure_ascii=False, indent=2)
    target.write_text(anonymized + "\n", encoding="utf-8")
