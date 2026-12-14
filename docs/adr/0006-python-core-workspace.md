# ADR-0006 — Python core workspace and tooling

- Status: accepted
- Date: 2026-12-14
- Deciders: Alfred (decision cards, 2026-12-14; pyyaml and type stubs added by card cmsg_01HU1tDAaYatWy1GX5HZC9Lb78bgShgGHz3Af3mhB8GVE7)

## Context

The agreed architecture puts the rules, the Azure DevOps and Jira readers and the write rail in a deterministic Python core (`adopm`), behind the local API the console now talks to (SPEC-API-1, ADR-0002). E0 of the original plan asks for "eight Python packages" but does not name them, and for a `justfile` entry point. None of this exists yet; adding it brings new tools and new lint/format configuration, which HARNESS §0 protects.

## Decision

- Workspace: `uv` workspace at the repo root (`pyproject.toml`, `uv.lock`), Python 3.13, packages under `packages/`.
- Six packages, one per responsibility, instead of an unnamed eight:
  `adopm_core` (rules and ports, pure), `adopm_store` (local configuration and its schemas), `adopm_ado` (Azure DevOps reader), `adopm_jira` (Jira reader, read-only), `adopm_rail` (plan → canary → apply → verify → audit, the only Azure DevOps writer), `adopm_api` (local API, E2).
- Layer rules (import-linter): `adopm_core` imports no other package; readers, store and rail import only `adopm_core`; only `adopm_api` imports `adopm_rail`; nothing imports `adopm_api`; `adopm_jira` has no write method (checked by test).
- Tooling (dev only): `ruff` (lint + format), `mypy --strict`, `pytest` + `hypothesis` + coverage (core ≥ 90 %), `import-linter`, `jsonschema` + `pyyaml` (YAML examples and configuration) for `schemas/*.schema.json`, and the type stubs `types-pyyaml` and `types-jsonschema` for `mypy --strict`.
- Entry point: the existing `pnpm` scripts call `uv run …` (`pnpm check` runs both halves). No `just`: one entry point, no new tool.
- CI: the existing `gates` job also runs the Python checks.

## Consequences

New dev tools and a lockfile; protected configs (`ruff`/`mypy`/import-linter settings, CI workflow) are created once with this approval. The Python core is checked against `docs/golden` and the port contract from its first rule (E2+).
