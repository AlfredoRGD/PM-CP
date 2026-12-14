# ADR-0007 — Runtime dependencies of `adopm_store` and the `adopm` command

- Status: accepted
- Date: 2026-12-14
- Deciders: Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb8qj2ra5V2oqiwZjeLWYJKp, 2026-12-14)

## Context

ADR-0006 admitted `jsonschema` and `pyyaml` as development tools. SPEC-PY-2 needs them at run time: `adopm_store` validates configuration files (pre-commit hook, REQ-PY-008) and `adopm init` checks what it creates (REQ-PY-011). `adopm init` also needs a console command, and the hooks need an install script in `package.json`. The dependency gate (G5) requires `type: architecture` plus an ADR for any manifest change.

## Decision

- `adopm_store` declares `jsonschema` and `pyyaml` as runtime dependencies (already locked; no new package).
- `packages/adopm_store/pyproject.toml` declares the console command `adopm` (`adopm_store.cli`, standard library `argparse`).
- `package.json` gains one script, `hooks:install`.
- Hooks are native Git hooks under `scripts/githooks/`; no `pre-commit` tool.

## Consequences

T-PY-006..008 become `type: architecture`, `adr: ADR-0007`. No new third-party package enters the lockfile. `adopm_store` still imports only `adopm_core` (layer rules unchanged).
