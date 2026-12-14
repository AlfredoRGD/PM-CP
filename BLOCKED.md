# BLOCKED

Append-only. Deleting an entry is the human resolution signal (HARNESS §3).

## BLOCKED — T-UI-012 — 2026-12-14T08:38:15Z

Condition: scope
Attempting: Implement named example scenarios (REQ-UI-008)
Interpretations considered: 1) add apps/web/src/main.tsx and apps/web/src/test/renderApp.tsx to files: 2) pass the scenario without touching main.tsx (not possible: main.tsx is the only place that builds AppMode)
Evidence: reviewer + BASE_REF=HEAD scripts/gate_scope.sh T-UI-012: out of scope apps/web/src/main.tsx, apps/web/src/test/renderApp.tsx; work parked in git stash and /mnt/project-files/consola-pm/T-UI-012-escenarios.patch
Smallest human decision that unblocks: Approve adding main.tsx and test/renderApp.tsx to T-UI-012 files: (proposed default: yes, together with SPEC-UI-2 approval)
State left: branch=feat/F2-cierre-frontal last_commit=42792e0 worktree_clean=no

## BLOCKED — T-UI-015 — 2026-12-14T08:55:15Z

Condition: protected
Attempting: Run evidence and accessibility checks in CI (SPEC-UI-2 §6)
Interpretations considered: 1) add a job to .github/workflows/gates.yml 2) leave them local-only
Evidence: HARNESS §0.2: .github/workflows is protected. Proposed job: steps checkout, pnpm/action-setup, setup-node 22, pnpm install --frozen-lockfile, pnpm --filter @consola-pm/web exec playwright install --with-deps chromium, pnpm a11y, pnpm evidence, actions/upload-artifact docs/evidence/*.png
Smallest human decision that unblocks: Add that job to the workflow yourself or allow me to edit gates.yml once (proposed default: allow)
State left: branch=feat/F2-cierre-frontal last_commit=c3c4dcd worktree_clean=no
