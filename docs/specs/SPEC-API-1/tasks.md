---
spec: SPEC-API-1
plan_approved: true
generated_at: 2026-12-14
---

# Tasks — Contrato de puertos (F3)

### T-API-001 — Contract suites for every port

status: done
type: test
refs: REQ-API-001
depends_on:
risk: low
files: apps/web/src/access/, apps/web/src/portfolio/, apps/web/src/jira-link/, apps/web/src/sprint/, apps/web/src/delivery/, apps/web/src/change-plan/, apps/web/src/shared/application/, apps/web/src/test/
may_create:
verify: pnpm test:req REQ-API-001
notes:

### T-API-002 — Golden cases for the rules

status: done
type: test
refs: REQ-API-004
depends_on:
risk: low
files: docs/golden/, apps/web/src/sprint/domain/, apps/web/src/jira-link/domain/, apps/web/src/delivery/domain/, apps/web/src/test/
may_create:
verify: pnpm test:req REQ-API-004
notes: files: widened to apps/web/src/test/ by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb98iKC4Kg8BbVbhb6zxFjZh, "Sí, en src/test"); resolves the BLOCKED entry of 2026-12-14T09:56:29Z.

### T-API-003 — Contract document with drift and safety checks

status: done
type: feature
refs: REQ-API-002, REQ-API-003
depends_on: T-API-001
risk: medium
files: docs/api/, apps/web/src/app/
may_create:
verify: pnpm test:req REQ-API-00
notes: Alfred allowed writes under /dictionaries (console settings only) in the safety check (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbPmRyQjg8yt3RjhVWTQa8T9, "Sí, solo el diccionario"); resolves the BLOCKED entry of T-API-003.

### T-API-004 — HTTP adapters selectable by configuration

status: done
type: feature
refs: REQ-API-005
depends_on: T-API-003
risk: medium
files: apps/web/src/access/infrastructure/, apps/web/src/portfolio/infrastructure/, apps/web/src/jira-link/infrastructure/, apps/web/src/sprint/infrastructure/, apps/web/src/delivery/infrastructure/, apps/web/src/change-plan/infrastructure/, apps/web/src/app/, apps/web/src/main.tsx, apps/web/src/shared/infrastructure/, apps/web/src/access/ui/
may_create:
verify: pnpm test:req REQ-API-005
notes: files: widened to apps/web/src/access/ui/ by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbWb3NP9eALWJg5EpYY7XpZt, "Sí, ampliar a access/ui"); resolves the BLOCKED entry of T-API-004.

## Analyze report

| REQ                      | Tasks     |
| ------------------------ | --------- |
| REQ-API-001              | T-API-001 |
| REQ-API-002, REQ-API-003 | T-API-003 |
| REQ-API-004              | T-API-002 |
| REQ-API-005              | T-API-004 |
