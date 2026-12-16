"""REQ-STO-006: the Azure DevOps reader reads work items in batches of at most 200."""

from typing import Any

from adopm_ado.items import read_work_items

ITEM_COUNT = 450
ROUTE = "/org-a-ejemplo/proyecto-a/_apis/wit/workitemsbatch"


class FakeSource:
    """Answers like the simulator's batch route: one representation per requested id."""

    def __init__(self) -> None:
        self.bodies: list[dict[str, Any]] = []

    def post_json(self, path: str, body: dict[str, Any]) -> Any:
        assert path == ROUTE
        self.bodies.append(body)
        value = [{"id": i, "rev": 1, "fields": {}} for i in body["ids"]]
        return {"count": len(value), "value": value}


def test_REQ_STO_006_450_items_are_read_in_batches_of_at_most_200() -> None:
    source = FakeSource()
    items = read_work_items(source, ROUTE, list(range(1, ITEM_COUNT + 1)))
    assert [i["id"] for i in items] == list(range(1, ITEM_COUNT + 1))
    assert [len(b["ids"]) for b in source.bodies] == [200, 200, 50]


def test_REQ_STO_006_no_ids_means_no_request() -> None:
    source = FakeSource()
    assert read_work_items(source, ROUTE, []) == []
    assert source.bodies == []
