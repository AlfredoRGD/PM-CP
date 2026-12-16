"""REQ-AUT-013: a saved Jira token goes to the keychain and appears in no file or log; saved Entra
identifiers go to the configuration file, which validates against its schema. Doubles and
fictitious values only (Art. VIII)."""

import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import pytest
from adopm_api.connections_config import InvalidEntraIdsError, save_entra_ids, save_jira_token
from adopm_auth.keychain import CredentialStatus, MemoryKeyring, read_credential
from jsonschema import Draft202012Validator

SCHEMA = json.loads(Path("schemas/connections-config.schema.json").read_text(encoding="utf-8"))
NOW = datetime(2026, 1, 1, tzinfo=UTC)
SECRET_VALUE = "valor-de-ejemplo-0001"
TENANT = "11111111-2222-3333-4444-555555555555"
CLIENT = "66666666-7777-8888-9999-000000000000"


def test_REQ_AUT_013_the_token_goes_to_the_keychain_and_to_no_file_or_log(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    keyring = MemoryKeyring()
    receipt = save_jira_token(keyring, SECRET_VALUE, NOW)
    assert read_credential(keyring, "jira", NOW).token == SECRET_VALUE
    assert set(receipt) == {"savedAt"}
    assert SECRET_VALUE not in json.dumps(receipt)
    assert SECRET_VALUE not in caplog.text
    assert list(tmp_path.iterdir()) == []


def test_REQ_AUT_013_a_saved_token_expires_after_its_lifetime() -> None:
    keyring = MemoryKeyring()
    save_jira_token(keyring, SECRET_VALUE, NOW)
    later = datetime(2028, 1, 1, tzinfo=UTC)
    assert read_credential(keyring, "jira", later).status is CredentialStatus.EXPIRED


def test_REQ_AUT_013_saved_identifiers_validate_against_the_schema(tmp_path: Path) -> None:
    path = tmp_path / "connections.json"
    receipt = save_entra_ids(path, "org-a-ejemplo", TENANT, CLIENT, NOW)
    save_entra_ids(path, "org-b-ejemplo", TENANT, CLIENT, NOW)
    saved = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator(SCHEMA).validate(saved)
    assert set(saved["organizations"]) == {"org-a-ejemplo", "org-b-ejemplo"}
    assert saved["organizations"]["org-a-ejemplo"] == {"tenantId": TENANT, "clientId": CLIENT}
    assert set(receipt) == {"savedAt"}


def test_REQ_AUT_013_identifiers_that_are_not_guids_are_refused_and_nothing_is_written(
    tmp_path: Path,
) -> None:
    path = tmp_path / "connections.json"
    with pytest.raises(InvalidEntraIdsError):
        save_entra_ids(path, "org-a-ejemplo", "no-es-un-guid", CLIENT, NOW)
    assert not path.exists()
