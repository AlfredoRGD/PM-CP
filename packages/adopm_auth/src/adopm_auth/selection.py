"""Choose the credential provider from the configured mode (REQ-AUT-001)."""

from collections.abc import Mapping

from adopm_core.credentials import CredentialProvider, CredentialUnavailableError

DEMO_MODE = "demo"
REAL_MODE = "real"


def select_provider(
    mode: str, *, demo: CredentialProvider, real: CredentialProvider | None = None
) -> CredentialProvider:
    if mode == DEMO_MODE:
        return demo
    if mode == REAL_MODE:
        if real is None:
            raise CredentialUnavailableError("real sign-in is not configured")
        return real
    raise ValueError(f"unknown credential mode: {mode}")


def select_for_organisation(
    modes: Mapping[str, str], organisation: str, providers: Mapping[str, CredentialProvider]
) -> CredentialProvider:
    mode = modes[organisation]
    if mode not in providers:
        raise ValueError(f"unknown credential mode: {mode}")
    return providers[mode]
