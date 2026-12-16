"""REQ-AUT-011: `adopm auth status|login|logout` report and change the authentication state, and
no output ever contains a token. Doubles and fictitious values only (Art. VIII)."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from adopm_auth.cli import AuthServices, main
from adopm_auth.keychain import MemoryKeyring, save_credential
from adopm_auth.token_cache import MemoryPersistence, build_token_cache
from adopm_core.credentials import AccessToken, CredentialUnavailableError

MARKER = "valor-de-ejemplo"
JIRA_MARKER = "jira-valor-de-ejemplo"
NOW = datetime(2026, 1, 1, tzinfo=UTC)
EVENT = {
    "client_id": "cliente-ejemplo",
    "scope": ["scope-ejemplo"],
    "token_endpoint": "https://login.example/tenant-a/oauth2/v2.0/token",
    "response": {"access_token": MARKER, "token_type": "Bearer", "expires_in": 3600},
    "data": {},
}


class FakeProvider:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail

    def acquire(self, scope: str) -> AccessToken:
        if self.fail:
            raise CredentialUnavailableError("sign-in failed")
        return AccessToken(MARKER, NOW + timedelta(hours=1))


def services(tmp_path: Path, *, signed_in: bool, fail: bool = False) -> AuthServices:
    persistence = MemoryPersistence(str(tmp_path / "cache"))
    cache = build_token_cache(persistence)
    if signed_in:
        cache.add(EVENT)
    keyring = MemoryKeyring()
    save_credential(keyring, "jira", JIRA_MARKER, NOW + timedelta(days=30))
    return AuthServices(
        provider=FakeProvider(fail),
        scope="scope-ejemplo",
        cache=cache,
        persistence=persistence,
        keyring=keyring,
        now=lambda: NOW,
    )


def run(argv: list[str], svc: AuthServices, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = main(argv, svc)
    captured = capsys.readouterr()
    return code, captured.out + captured.err


def test_REQ_AUT_011_status_reports_a_signed_in_state_with_exit_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, output = run(["auth", "status"], services(tmp_path, signed_in=True), capsys)
    assert code == 0
    assert "sesión iniciada" in output
    assert "jira: present" in output


def test_REQ_AUT_011_status_reports_a_signed_out_state_with_exit_one(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, output = run(["auth", "status"], services(tmp_path, signed_in=False), capsys)
    assert code == 1
    assert "sin sesión" in output


def test_REQ_AUT_011_login_signs_in_and_reports_success(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, output = run(["auth", "login"], services(tmp_path, signed_in=False), capsys)
    assert code == 0
    assert "sesión iniciada" in output


def test_REQ_AUT_011_login_failure_exits_one_and_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, output = run(["auth", "login"], services(tmp_path, signed_in=False, fail=True), capsys)
    assert code == 1
    assert "no se pudo iniciar sesión" in output


def test_REQ_AUT_011_logout_deletes_the_tokens_and_status_then_says_signed_out(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    svc = services(tmp_path, signed_in=True)
    code, output = run(["auth", "logout"], svc, capsys)
    assert code == 0
    assert "sesión cerrada" in output
    assert run(["auth", "status"], svc, capsys)[0] == 1


@pytest.mark.parametrize("command", ["status", "login", "logout"])
@pytest.mark.parametrize("signed_in", [True, False])
def test_REQ_AUT_011_no_command_prints_a_token(
    command: str, signed_in: bool, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, output = run(["auth", command], services(tmp_path, signed_in=signed_in), capsys)
    assert MARKER not in output
    assert JIRA_MARKER not in output
