"""REQ-API-009 (simulator side): the Azure DevOps simulator lists each organisation's projects."""

import http.client
import json
from collections.abc import Iterator
from http import HTTPStatus
from typing import Any

import pytest

from tools.sim.ado.app import create_ado_server

PROJECTS_PER_ORGANISATION = 2


def get(base_url: str, path: str) -> tuple[int, Any]:
    connection = http.client.HTTPConnection(base_url.removeprefix("http://"))
    connection.request("GET", path)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


@pytest.fixture
def base_url() -> Iterator[str]:
    server = create_ado_server()
    yield f"http://127.0.0.1:{server.start()}"
    server.stop()


def test_REQ_API_009_an_organisation_lists_its_projects_in_the_official_shape(
    base_url: str,
) -> None:
    status, body = get(base_url, "/org-a-ejemplo/_apis/projects")
    assert status == HTTPStatus.OK
    assert body["count"] == len(body["value"]) == PROJECTS_PER_ORGANISATION
    assert {"id", "name", "description", "state"} <= set(body["value"][0])
    assert body["value"][0]["x-console"]["id"] == "cs-level"


def test_REQ_API_009_an_unknown_organisation_is_not_found(base_url: str) -> None:
    status, _ = get(base_url, "/org-x/_apis/projects")
    assert status == HTTPStatus.NOT_FOUND
