"""REQ-API-006: the local API answers only to the local machine."""

from http import HTTPStatus

from adopm_api.app import LOCAL_ADDRESS, create_app, server_config
from fastapi.testclient import TestClient

FOREIGN_HOST = "evil.example"


def test_REQ_API_006_binds_only_to_the_local_address() -> None:
    assert server_config(create_app()).host == LOCAL_ADDRESS == "127.0.0.1"


def test_REQ_API_006_answers_a_request_for_the_local_host() -> None:
    client = TestClient(create_app(), base_url="http://127.0.0.1")
    assert client.get("/health").status_code == HTTPStatus.OK


def test_REQ_API_006_refuses_a_request_naming_another_host() -> None:
    client = TestClient(create_app(), base_url=f"http://{FOREIGN_HOST}")
    assert client.get("/health").status_code == HTTPStatus.FORBIDDEN
