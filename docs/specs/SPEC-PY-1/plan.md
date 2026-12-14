---
spec: SPEC-PY-1
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbR7zV45H7gfd8kn1x5VcBR7, option "Aprobar y seguir")
adrs: [ADR-0006]
---

# Plan — Cimientos del núcleo Python (E0)

- Workspace: root `pyproject.toml` declares a `uv` workspace over `packages/*`; Python 3.13; `uv.lock` committed. Each package: `packages/<name>/pyproject.toml` + `src/<name>/__init__.py` + `tests/`.
- Packages (ADR-0006): `adopm_core`, `adopm_store`, `adopm_ado`, `adopm_jira`, `adopm_rail`, `adopm_api`.
- Check: `pnpm check` gains `pnpm check:py` = `uv run ruff format --check && uv run ruff check && uv run mypy --strict packages && uv run lint-imports && uv run pytest`. Seeded-error proofs are tests that run each tool on a temporary file (negative controls).
- Layers: `.importlinter` contracts as in ADR-0006; a seeded forbidden import in a temporary package proves it fails.
- Coverage: `pytest-cov` per package; `--cov-fail-under` applied to `adopm_core`.
- Schemas: `schemas/<kind>.schema.json` (JSON Schema 2020-12) + `schemas/examples/<kind>.valid.yaml|invalid.yaml`; a test validates all with `jsonschema` and checks the error path.
- Jira read-only: a test lists public callables of `adopm_jira` and fails on names starting with create/update/delete/patch/post/put/transition/write.
- CI: `.github/workflows/gates.yml` installs `uv` and runs `pnpm check` (both halves).
