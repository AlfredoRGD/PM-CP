"""REQ-SIM-013: any write reaching the Jira simulator is rejected, counted and changes nothing."""

import http.client
import json
from http import HTTPStatus
from typing import Any

import pytest

from tests.py.sim.test_jira import base_url, get

__all__ = ["base_url"]

WRITE_COUNT_ROUTE = "/__sim/write-count"


def send(base_url: str, method: str, path: str) -> int:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request(method, path, body=json.dumps({"fields": {"summary": "hack"}}))
    return connection.getresponse().status


def snapshot(base_url: str) -> list[Any]:
    paths = ["/rest/api/3/search/jql?maxResults=100", "/rest/api/3/issue/R-12"]
    return [get(base_url, path) for path in paths]


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE"])
def test_REQ_SIM_013_a_write_is_rejected_counted_and_leaves_data_identical(
    base_url: str, method: str
) -> None:
    before = snapshot(base_url)
    assert get(base_url, WRITE_COUNT_ROUTE)[1] == {"writes": 0}
    assert send(base_url, method, "/rest/api/3/issue/R-12") == HTTPStatus.FORBIDDEN
    assert get(base_url, WRITE_COUNT_ROUTE)[1] == {"writes": 1}
    assert snapshot(base_url) == before


def test_REQ_SIM_013_writes_to_any_path_are_counted_one_each(base_url: str) -> None:
    for path in ["/rest/api/3/issue", "/rest/api/3/search/jql", "/nowhere?x=1"]:
        assert send(base_url, "POST", path) == HTTPStatus.FORBIDDEN
    assert get(base_url, WRITE_COUNT_ROUTE)[1] == {"writes": 3}


def test_REQ_SIM_013_reads_do_not_raise_the_counter(base_url: str) -> None:
    snapshot(base_url)
    assert get(base_url, WRITE_COUNT_ROUTE)[1] == {"writes": 0}
