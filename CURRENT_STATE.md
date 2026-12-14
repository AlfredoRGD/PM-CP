# CURRENT_STATE — Consola PM

_Updated: 2026-12-14 · by: Claude (session https://claude.ai/code/session_01XkwTBvVxRd8tad7rsrpKWC)_

## Facts

- Status panel (SPEC-STA-1, approved 2026-12-14): `pnpm status` writes docs/status/estado.html (13 screens, 28 operations: 4 implemented, 24 not); `pnpm status:check` is in `pnpm check`. Only Alfred sets a V-xx to `validada` in docs/status/validaciones.json. Report: docs/acceptance/STA.md.

- E2 API (SPEC-API-2, approved 2026-12-14; ADR-0008 accepted) done on branch claude/project-thread-xuv72y, PR #8 (stacked on PR #6): `pnpm demo:api` runs simulator + local API (127.0.0.1:8100) + console (/api proxy); only sign-in and the project list work, the other 22 operations answer 501 `not_implemented`; generated client types + drift check; `pnpm smoke:api` (Playwright, not in CI). Report: docs/acceptance/E2.md. Next: E3 (real access) onward.
- E1 simulator (SPEC-SIM-1, approved 2026-12-14) done on branch claude/project-thread-kqneba, PR #6 (stacked on PR #5): `pnpm sim` starts ADO, Jira (read-only) and token servers on 8101-8103; 149 Python tests. ADO/Jira shapes marked "supuesto documentado" await real recordings (H-xx). Next: E2 API.
- F1 and F2 merged into main (PR #1, #2). F3 (SPEC-API-1, approved 2026-12-14) done on branch feat/F3-contrato-puertos, PR #4: T-API-001 port contracts, T-API-002 golden cases (docs/golden), T-API-003 docs/api/openapi.json with drift and safety checks, T-API-004 HTTP adapters selected by VITE_API_URL.
- F3 is NOT in main yet: PR #4 (draft) holds it, and PR #5 (E0) is built on top of it, so merging PR #5 brings F3 too and PR #4 becomes redundant. E0 Python core (SPEC-PY-1 + ADR-0006, approved 2026-12-14) done on branch feat/E0-nucleo-python, PR #5: uv workspace with six adopm_* packages; ruff, mypy --strict, pytest, coverage ≥90 % on adopm_core, chained into `pnpm check`; import-linter layer contracts; Jira package exposes no writes; 8 config schemas under schemas/ with valid/invalid examples; CI runs `pnpm check:py`.
- 139 unit/UI tests and 41 Python tests; `pnpm evidence` 14/14, `pnpm a11y` 13/13 (CI job evidence-a11y).
- Open: BLOCKED entries T-UI-012, T-UI-015, T-API-002, T-API-003, T-API-004 are resolved by Alfred's cards and wait for him to delete them. ADR-0002/0003/0004 still proposed.
- Gate script defects (human to fix): gate_trace.sh looks in root `src/`; gate_scope.sh counts co-located tests in the budget.
- E0 left for the next spec: inventory of earlier adopm code (E0-01, needs H-03), pre-commit/pre-push hooks (E0-09/10), `adopm init` (E0-25).
- Next: E3 onward; every new API operation must pass the port contracts, docs/golden and docs/api/openapi.json. The Estado column in BACKLOG.md is out of date (F1–F3 done).

## Owner view (Alfred)

- Estado de cada pantalla y operación: `pnpm status` y abrir docs/status/estado.html.

- To see it: `pnpm install && pnpm dev` → http://127.0.0.1:5173/?sesion=1 (add `&escenario=token-caducado` to see an expired Jira token).
- Decisions waiting on you: review/merge PR #8 (E2, stacked on #6, #5) and PR #5 (E0); ADR-0002..0004; Conformar accumulated-hours definition (docs/acceptance/F1.md); delete resolved BLOCKED entries.

## Do not

- Use real credentials or real boards. Write to Jira. Write to ADO outside plan → apply.
