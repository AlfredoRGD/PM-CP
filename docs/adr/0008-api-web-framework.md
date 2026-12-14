# ADR-0008 — Web framework for the local API (E2)

- Status: accepted
- Date: 2026-12-14
- Deciders: Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbWd6SNayqo1dFFnsdycnMs5, 2026-12-14; also authorises T-API-101 to change pyproject.toml, uv.lock and .importlinter)

## Context

SPEC-API-2 needs a local API that refuses foreign hosts and missing tokens, validates its answers against `docs/api/openapi.json` and lets the console's client types be generated from that document (REQ-API-006, 007, 011, 012). `AGENTS.md` foresees FastAPI for the backend. `adopm_api` has no runtime dependency today, and a new dependency needs an ADR and a lockfile change (HARNESS §4).

## Decision

Use FastAPI served by uvicorn, plus httpx for the API's calls to the simulator and for tests. Runtime dependencies belong to `adopm_api` only; `adopm_core` stays pure. Bind to `127.0.0.1`; Host and token checks are middleware.

## Alternatives considered

- Standard library only, as in the simulator: no new dependency, but routing, validation and the OpenAPI document would be written by hand and kept in step by hand.

## Consequences

- `pyproject.toml` and `uv.lock` change once, in T-API-101 (protected files; Alfred's approval needed).
- The OpenAPI document can be generated and compared with the committed contract (REQ-API-011/012).
- Larger dependency surface to audit (`pnpm audit` covers JavaScript only; Python audit is a follow-up).
