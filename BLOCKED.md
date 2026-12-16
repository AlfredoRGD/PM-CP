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

## BLOCKED — T-API-002 — 2026-12-14T09:56:29Z

Condition: conflict
Attempting: Load golden cases from docs/golden/*.json in domain tests, as plan.md says
Interpretations considered: 1) Keep JSON in docs/golden and run the golden tests from apps/web/src/test/golden/ (outside domain/), which needs src/test/ added to files: 2) Move the JSON into each context's domain/ folder (in scope, passes arch) and leave docs/golden as a pointer; deviates from plan and the Python core would read files under apps/web
Evidence: pnpm arch: error domain-is-pure: apps/web/src/sprint/domain/probe.test.ts → docs/golden/probe.json (arch/dependency-cruiser.cjs:12-17, protected)
Smallest human decision that unblocks: May T-API-002 also use apps/web/src/test/ for the golden tests? (proposed default: yes, JSON stays in docs/golden)
State left: branch=feat/F3-contrato-puertos last_commit=a36c1f4 worktree_clean=no

## BLOCKED — T-API-003 — 2026-12-14T09:56:58Z

Condition: ambiguity
Attempting: Write docs/api/openapi.json and the safety check that allows non-GET only under /plans, /session, /connections (plan.md)
Interpretations considered: 1) Add /dictionaries as a fourth prefix where non-GET is allowed: saving the state dictionary writes only the console's own settings, neither Jira nor Azure DevOps (spec REQ-API-003 allows it) 2) Keep the plan's three prefixes and route the dictionary save under /connections, which mislabels it 3) Make dictionary changes go through a plan, which the spec does not ask for
Evidence: JiraLinkPort.saveDictionary (apps/web/src/jira-link/application/ports.ts) is a write with no allowed prefix in plan.md; spec REQ-API-003 only forbids Jira writes and Azure DevOps writes outside plans
Smallest human decision that unblocks: May the safety check also allow writes under /dictionaries (console settings only)? (proposed default: yes)
State left: branch=feat/F3-contrato-puertos last_commit=c68f956 worktree_clean=no

## BLOCKED — T-API-004 — 2026-12-14T10:37:25Z

Condition: scope
Attempting: HTTP adapters selectable by VITE_API_URL, with every screen showing the error and Reintentar when the API does not answer (REQ-API-005)
Interpretations considered: 1) Widen files: to apps/web/src/access/ui/ so RequireSession and the login screen show the error with Reintentar when the session cannot be read 2) Keep the scope: with the API down the session read fails, RequireSession sends the user to the login screen and no error with Reintentar appears, so REQ-API-005's acceptance cannot pass
Evidence: apps/web/src/access/ui/RequireSession.tsx:11-12 treats a failed session read as signed out (Navigate to login); LoginPage.tsx has no error state for the session read
Smallest human decision that unblocks: May T-API-004 also change apps/web/src/access/ui/ (session read error shows Reintentar)? (proposed default: yes)
State left: branch=feat/F3-contrato-puertos last_commit=cde2d73 worktree_clean=no

## BLOCKED — T-API-105 — 2026-12-14T18:38:48Z

Condition: conflict
Attempting: List projects from the simulator
Interpretations considered: 1) Add GET /{org}/_apis/projects to the simulator (outside files:) 2) Derive console fields from seed or extend the seed
Evidence: tools/sim/ado/app.py has no project route; seed projects only have id and name (no organization description, current sprint, hours)
Smallest human decision that unblocks: Allow T-API-105 to extend tools/sim/ado and tools/sim/seed with the projects route and fictitious fields? (proposed default: yes)
State left: branch=claude/project-thread-xuv72y last_commit=317ce1c worktree_clean=no

## BLOCKED — T-AUT-109 — 2026-12-16T16:28:07Z
Condition: precondition
Attempting: Add the adopm script entry point to packages/adopm_auth/pyproject.toml (listed in task files)
Interpretations considered: 1) Commit it despite G5 gate_deps failing 2) Stop until a human adds type: architecture + adr: to the task or exempts [project.scripts] 
Evidence: scripts/gate_deps.sh T-AUT-109: 'dependency change without type: architecture + adr: (HARNESS G5)'; task block has type: feature, no adr:; entry point needs a pyproject.toml change; implementation preserved at /tmp/t109/0001-*.patch (11 tests green, ruff/mypy clean)
Smallest human decision that unblocks: Add 'adr: ADR-0009' and type: architecture to T-AUT-109 (or exempt [project.scripts] in gate_deps)? (proposed default: add them)
State left: branch=wt/w6b last_commit=c5eec9c worktree_clean=no
