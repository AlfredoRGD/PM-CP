# ADR-0009 — Dependencies and package for real sign-in (E3)

- Status: accepted
- Date: 2026-12-14
- Deciders: Alfred (tarjeta de decisión cmsg_01HU1tDAaYatWy1GX5HZC9LbE8oVFpwhazoK4VSRwCQaKY, 2026-12-14; autoriza además los cambios en pyproject.toml, uv.lock y .importlinter de sus tareas)

## Context

SPEC-AUTH-1 needs Microsoft Entra sign-in with a persistent encrypted token cache, and a keychain for the Jira token. New dependencies need an ADR and a lockfile change (HARNESS §4). Agents never use real credentials (Art. VIII): tests use doubles and the simulator's token issuer.

## Decision

Add `msal`, `msal-extensions` and `keyring` as runtime dependencies of a new package `adopm_auth`, which implements the credential port of `adopm_core`. `cryptography` only if `msal-extensions` does not bring it. `adopm_core` stays pure; only `adopm_api` imports `adopm_auth`.

## Alternatives considered

- Put the code inside `adopm_api`: fewer files, but mixes credentials with HTTP and weakens the layer contract.
- Hand-written OAuth: more code, more risk, no benefit.

## Consequences

`pyproject.toml`, `uv.lock` and `.importlinter` change once (T-AUT-101; protected files, need Alfred's approval). Real sign-in remains a human action (H-05/H-06).
