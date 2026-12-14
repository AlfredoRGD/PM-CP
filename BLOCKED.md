# BLOCKED

Append-only. Deleting an entry is the human resolution signal (HARNESS §3).

## BLOCKED — T-UI-012 — 2026-12-14T08:38:15Z

Condition: scope
Attempting: Implement named example scenarios (REQ-UI-008)
Interpretations considered: 1) add apps/web/src/main.tsx and apps/web/src/test/renderApp.tsx to files: 2) pass the scenario without touching main.tsx (not possible: main.tsx is the only place that builds AppMode)
Evidence: reviewer + BASE_REF=HEAD scripts/gate_scope.sh T-UI-012: out of scope apps/web/src/main.tsx, apps/web/src/test/renderApp.tsx; work parked in git stash and /mnt/project-files/consola-pm/T-UI-012-escenarios.patch
Smallest human decision that unblocks: Approve adding main.tsx and test/renderApp.tsx to T-UI-012 files: (proposed default: yes, together with SPEC-UI-2 approval)
State left: branch=feat/F2-cierre-frontal last_commit=42792e0 worktree_clean=no
