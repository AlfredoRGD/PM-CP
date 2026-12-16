"""Work item batch reader (SPEC-STORE-1, REQ-STO-006).

POST {org}/{project}/_apis/wit/workitemsbatch accepts at most 200 ids (the limit the
simulator enforces); longer reads are split in order and the pages concatenated."""

from typing import Any, Protocol

BATCH_SIZE = 200


class JsonPoster(Protocol):
    def post_json(self, path: str, body: dict[str, Any]) -> Any: ...


def read_work_items(source: JsonPoster, route: str, ids: list[int]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for start in range(0, len(ids), BATCH_SIZE):
        answer = source.post_json(route, {"ids": ids[start : start + BATCH_SIZE]})
        items.extend(answer["value"])
    return items
