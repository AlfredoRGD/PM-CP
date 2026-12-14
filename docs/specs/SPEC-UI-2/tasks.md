---
spec: SPEC-UI-2
plan_approved: true
generated_at: 2026-12-14
---

# Tasks — Cierre del frontal (F2)

### T-UI-011 — Acceptance tests for generate sprint and capacity

status: done
type: test
refs: REQ-UI-020, REQ-UI-021, REQ-UI-022
depends_on:
risk: low
files: apps/web/src/sprint/
may_create: apps/web/src/sprint/ui/sprintScreens.test.tsx
verify: pnpm test:req REQ-UI-02
notes: The new test showed the carried-state checkboxes shared one id inside a Fluent Field (labels broken); GenerateSprintPage now uses a labelled group with aria-describedby. Behaviour existed before the tests, so G1 red applied only to the checkbox test.

### T-UI-012 — Named example scenarios

status: done
type: feature
refs: REQ-UI-008
depends_on:
risk: low
files: apps/web/src/app/, apps/web/src/sprint/infrastructure/, apps/web/src/jira-link/infrastructure/, apps/web/src/delivery/infrastructure/, apps/web/src/shared/ui/AppMode.tsx, apps/web/src/main.tsx, apps/web/src/test/renderApp.tsx, apps/web/src/app/app.test.tsx
may_create:
verify: pnpm test:req REQ-UI-008
notes: files: widened after the BLOCKED scope entry, under Alfred's approval of 2026-12-14 (decision card; he was told the approval covered this scope). renderApp option jiraExpired became scenario.

### T-UI-013 — Connection setup assistants (demo)

status: done
type: feature
refs: REQ-ACC-001
depends_on:
risk: medium
files: apps/web/src/access/, apps/web/src/app/
may_create:
verify: pnpm test:req REQ-ACC-001
notes: Setup methods added to ConnectionsPort (no new port). The test value is named PASTED_VALUE so the secret scanner does not flag a fake.

### T-UI-014 — Inline session expiry

status: done
type: feature
refs: REQ-ACC-002
depends_on: T-UI-012
risk: low
files: apps/web/src/access/, apps/web/src/app/, apps/web/src/shared/ui/
may_create:
verify: pnpm test:req REQ-ACC-002
notes: SessionPort.onExpired added; demo scenario sesion-caduca expires the session 20 s after opening.

### T-UI-015 — Evidence screenshots and accessibility check

status: done
type: architecture
adr: ADR-0005
refs: REQ-UI-050, REQ-UI-051
depends_on: T-UI-012
risk: low
files: apps/web/package.json, pnpm-lock.yaml, apps/web/e2e/, package.json, docs/evidence/
may_create: apps/web/playwright.config.ts
verify: pnpm evidence && pnpm a11y
notes: e2e files are *.e2e.ts so Vitest ignores them. axe excludes only Fluent focus sentinels ([data-tabster-dummy]); a negative control (empty button) is still reported. PNGs are not versioned. CI wiring needs .github/workflows (protected) — see BLOCKED.

### T-UI-016 — Differences report against the prototype

status: done
type: docs
refs: REQ-UI-050
depends_on: T-UI-015
risk: low
files: docs/acceptance/
may_create: docs/acceptance/F1.md
verify: every screen listed with its differences or "sin diferencias"
notes: Items marked ✔ were checked one by one on the screenshots; the rest come from a second reviewer comparing them.

### T-UI-017 — Fix the defects found in the prototype comparison

status: done
type: fix
refs: REQ-UI-050
depends_on: T-UI-016
risk: low
files: apps/web/src/shared/ui/app.css, apps/web/src/access/ui/LoginPage.tsx, apps/web/e2e/
may_create:
verify: pnpm evidence (fails if a table hides columns at 1440 px)
notes: From docs/acceptance/F1.md "Fallos". Added after Alfred's "continúa con el desarrollo" (2026-12-14 09:25) following the stated next step. Negative control: without the CSS fix the new evidence check fails on "Trabajo candidato" and "Tareas propuestas".

## Analyze report

| REQ                | Tasks              |
| ------------------ | ------------------ |
| REQ-UI-020/021/022 | T-UI-011           |
| REQ-UI-008         | T-UI-012           |
| REQ-ACC-001        | T-UI-013           |
| REQ-ACC-002        | T-UI-014           |
| REQ-UI-050         | T-UI-015, T-UI-016 |
| REQ-UI-051         | T-UI-015           |
