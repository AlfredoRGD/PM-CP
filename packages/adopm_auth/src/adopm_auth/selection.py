"""Choose the credential provider from the configured mode (REQ-AUT-001)."""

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
