# ADR-0010 — HTTP transport for reading Azure DevOps and Jira (E4)

- Status: accepted
- Date: 2026-12-14
- Deciders: Alfred (tarjeta de decisión cmsg_01HU1tDAaYatWy1GX5HZC9LbE8oVFpwhazoK4VSRwCQaKY, 2026-12-14; autoriza además los cambios en pyproject.toml, uv.lock y .importlinter de sus tareas)

## Context

SPEC-STORE-1 reads Azure DevOps and Jira. `httpx` is already accepted for `adopm_api` (ADR-0008); `jsonschema` and `pyyaml` for `adopm_store` (ADR-0007). No other package is needed.

## Decision

Use `httpx` for the Azure DevOps and Jira transports, declared in the package that holds them, with timeouts, request id and token redaction. The Jira transport allows only GET and a route whitelist (Art. VII). No new third-party package enters the lockfile.

## Alternatives considered

- Standard library `urllib`: no dependency change, but no connection reuse and more hand-written retry code.

## Consequences

One manifest change (T-STO-401/405). If a read-only library from `sdk-mcp-server` can be reused, this ADR is superseded after its analysis.
