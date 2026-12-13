---
spec: SPEC-UI-1
plan_approved: false
generated_at: 2026-12-13
---

# Tasks — Consola en modo demostración

Retroactive record: these tasks were implemented on 2026-12-13 before formal approval (see spec §1). Status `done` = tests green locally; CI confirmation pending first push.

### T-UI-001 — Shell, menu, demo notice and session

status: done
type: feature
refs: REQ-UI-001, REQ-UI-002, REQ-UI-003
depends_on:
risk: low
files: apps/web/src/shared/, apps/web/src/app/, apps/web/src/access/
may_create:
verify: pnpm test:req REQ-UI-001
notes:

### T-UI-002 — Home with projects and load

status: done
type: feature
refs: REQ-UI-005
depends_on: T-UI-001
risk: low
files: apps/web/src/portfolio/
may_create:
verify: pnpm test:req REQ-UI-005
notes:

### T-UI-003 — Connections status and test

status: done
type: feature
refs: REQ-UI-006
depends_on: T-UI-001
risk: low
files: apps/web/src/access/
may_create:
verify: pnpm test:req REQ-UI-006
notes:

### T-UI-004 — Error state with retry

status: done
type: feature
refs: REQ-UI-007
depends_on: T-UI-001
risk: low
files: apps/web/src/shared/ui/
may_create:
verify: pnpm test:req REQ-UI-007
notes:

### T-UI-005 — State dictionary rules

status: done
type: feature
refs: REQ-JIR-001, REQ-JIR-002
depends_on: T-UI-001
risk: low
files: apps/web/src/jira-link/domain/
may_create:
verify: pnpm test:req REQ-JIR-001
notes:

### T-UI-006 — Matching, coherence, dictionary and field map screens

status: done
type: feature
refs: REQ-UI-010, REQ-UI-011, REQ-UI-012, REQ-UI-013
depends_on: T-UI-001
risk: low
files: apps/web/src/jira-link/
may_create:
verify: pnpm test:req REQ-UI-010
notes:

### T-UI-007 — Capacity rules

status: done
type: feature
refs: REQ-SPR-001
depends_on: T-UI-001
risk: low
files: apps/web/src/sprint/domain/
may_create:
verify: pnpm test:req REQ-SPR-001
notes:

### T-UI-008 — Sprint composition and new tasks

status: done
type: feature
refs: REQ-SPR-002, REQ-UI-023
depends_on: T-UI-001
risk: low
files: apps/web/src/sprint/
may_create:
verify: pnpm test:req REQ-SPR-002
notes:

### T-UI-009 — Delivery checks and email draft

status: done
type: feature
refs: REQ-UI-030, REQ-DEL-001
depends_on: T-UI-001
risk: low
files: apps/web/src/delivery/
may_create:
verify: pnpm test:req REQ-UI-030
notes:

### T-UI-010 — Plan review, canary gate and audit

status: done
type: feature
refs: REQ-UI-040, REQ-UI-041, REQ-UI-042
depends_on: T-UI-001
risk: low
files: apps/web/src/change-plan/
may_create:
verify: pnpm test:req REQ-UI-040
notes:

## Analyze report

| REQ           | Tasks    | Tests                                         |
| ------------- | -------- | --------------------------------------------- |
| REQ-UI-001    | T-UI-001 | `apps/web/src/shared/**/*.test.ts*`           |
| REQ-UI-002    | T-UI-001 | `apps/web/src/shared/**/*.test.ts*`           |
| REQ-UI-003    | T-UI-001 | `apps/web/src/shared/**/*.test.ts*`           |
| REQ-UI-005    | T-UI-002 | `apps/web/src/portfolio/**/*.test.ts*`        |
| REQ-UI-006    | T-UI-003 | `apps/web/src/access/**/*.test.ts*`           |
| REQ-UI-007    | T-UI-004 | `apps/web/src/shared/ui/**/*.test.ts*`        |
| REQ-JIR-001   | T-UI-005 | `apps/web/src/jira-link/domain/**/*.test.ts*` |
| REQ-JIR-002   | T-UI-005 | `apps/web/src/jira-link/domain/**/*.test.ts*` |
| REQ-UI-010    | T-UI-006 | `apps/web/src/jira-link/**/*.test.ts*`        |
| REQ-UI-011    | T-UI-006 | `apps/web/src/jira-link/**/*.test.ts*`        |
| REQ-UI-012    | T-UI-006 | `apps/web/src/jira-link/**/*.test.ts*`        |
| REQ-UI-013    | T-UI-006 | `apps/web/src/jira-link/**/*.test.ts*`        |
| REQ-SPR-001   | T-UI-007 | `apps/web/src/sprint/domain/**/*.test.ts*`    |
| REQ-SPR-002   | T-UI-008 | `apps/web/src/sprint/**/*.test.ts*`           |
| REQ-UI-023    | T-UI-008 | `apps/web/src/sprint/**/*.test.ts*`           |
| REQ-UI-030    | T-UI-009 | `apps/web/src/delivery/**/*.test.ts*`         |
| REQ-DEL-001   | T-UI-009 | `apps/web/src/delivery/**/*.test.ts*`         |
| REQ-UI-040    | T-UI-010 | `apps/web/src/change-plan/**/*.test.ts*`      |
| REQ-UI-041    | T-UI-010 | `apps/web/src/change-plan/**/*.test.ts*`      |
| REQ-UI-042    | T-UI-010 | `apps/web/src/change-plan/**/*.test.ts*`      |
| Orphans: none |
