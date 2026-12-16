"""REQ-AUT-006 / REQ-AUT-007: Jira credential in the keychain with its expiry, and the personal
access token fallback chosen per organisation. In-memory keychain only (Art. VIII)."""

from datetime import UTC, datetime, timedelta

import pytest
from adopm_auth.keychain import CredentialStatus, MemoryKeyring, read_credential, save_credential
from adopm_auth.pat import PatCredentialProvider
from adopm_auth.selection import select_for_organisation
from adopm_core.credentials import AccessToken, CredentialUnavailableError

NOW = datetime(2026, 12, 16, 12, 0, tzinfo=UTC)
MARKER = "valor-de-ejemplo"
JIRA = "jira"


def test_REQ_AUT_006_a_present_credential_returns_its_token() -> None:
    keyring = MemoryKeyring()
    save_credential(keyring, JIRA, MARKER, NOW + timedelta(days=1))
    result = read_credential(keyring, JIRA, NOW)
    assert result.status is CredentialStatus.PRESENT
    assert result.token == MARKER


def test_REQ_AUT_006_a_missing_credential_is_reported_absent() -> None:
    result = read_credential(MemoryKeyring(), JIRA, NOW)
    assert result.status is CredentialStatus.ABSENT
    assert result.token is None


def test_REQ_AUT_006_an_expired_credential_is_reported_expired_without_its_token() -> None:
    keyring = MemoryKeyring()
    save_credential(keyring, JIRA, MARKER, NOW - timedelta(seconds=1))
    result = read_credential(keyring, JIRA, NOW)
    assert result.status is CredentialStatus.EXPIRED
    assert result.token is None


class NamedProvider:
    def __init__(self, name: str) -> None:
        self.name = name

    def acquire(self, scope: str) -> AccessToken:
        raise NotImplementedError


def test_REQ_AUT_007_changing_the_organisation_mode_changes_the_provider() -> None:
    providers = {"real": NamedProvider("real"), "pat": NamedProvider("pat")}
    config = {"airpricing": "real"}
    assert select_for_organisation(config, "airpricing", providers) is providers["real"]
    config["airpricing"] = "pat"
    assert select_for_organisation(config, "airpricing", providers) is providers["pat"]


def test_REQ_AUT_007_the_pat_provider_returns_the_stored_token() -> None:
    keyring = MemoryKeyring()
    expires_at = NOW + timedelta(days=30)
    save_credential(keyring, "pat:airpricing", MARKER, expires_at)
    provider = PatCredentialProvider(keyring, "airpricing", lambda: NOW)
    assert provider.acquire("scope-ejemplo") == AccessToken(MARKER, expires_at)


def test_REQ_AUT_007_a_missing_or_expired_pat_is_unavailable() -> None:
    keyring = MemoryKeyring()
    provider = PatCredentialProvider(keyring, "airpricing", lambda: NOW)
    with pytest.raises(CredentialUnavailableError):
        provider.acquire("scope-ejemplo")
    save_credential(keyring, "pat:airpricing", MARKER, NOW - timedelta(days=1))
    with pytest.raises(CredentialUnavailableError):
        provider.acquire("scope-ejemplo")
