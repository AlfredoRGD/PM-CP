# CURRENT_STATE — Consola PM

_Updated: 2026-12-14 · by: Claude (session https://claude.ai/code/session_01XkwTBvVxRd8tad7rsrpKWC)_

## Facts

- F1 done (PR #1). F2 done on branch feat/F2-cierre-frontal: SPEC-UI-2 T-UI-011..016; SPEC-UI-1/2 and ADR-0005 approved by Alfred 2026-12-14.
- 67 unit/UI tests; `pnpm evidence` 14/14, `pnpm a11y` 13/13.
- Open: BLOCKED T-UI-015 (CI job needs .github/workflows, protected). ADR-0002/0003/0004 still proposed.
- Differences vs prototype: docs/acceptance/F1.md. Next: fix the two truncated tables, then F3.

## Owner view (Alfred)

- To see it: `pnpm install && pnpm dev` → http://127.0.0.1:5173/?sesion=1 (add `&escenario=token-caducado` to see an expired Jira token).
- Decisions waiting on you: ADR-0002..0004; the CI job for evidence/a11y; Conformar accumulated-hours definition (docs/acceptance/F1.md).

## Do not

- Use real credentials or real boards. Write to Jira. Write to ADO outside plan → apply.
