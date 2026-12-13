---
spec: SPEC-{{CTX}}-{{n}}
plan_approved: false
generated_at:
---

# Tasks — {{feature_title}}

Rules: ≤ 45 min each · tests-first ordering · one bounded context per task · `files:` is the scope gate · `verify:` is the definition of done · `[P]` marks tasks that may run in parallel.

### T-001 — Write failing acceptance tests for REQ-{{CTX}}-001 [P]

status: todo
type: test
refs: REQ-{{CTX}}-001
depends_on:
risk: low
files: tests/unit/{{context}}/
may_create: tests/unit/{{context}}/{{feature}}_REQ-{{CTX}}-001.test.*
verify: {{cmd_test_req}} REQ-{{CTX}}-001 # must FAIL at this point
notes:

### T-002 — Implement {{aggregate}} invariant for REQ-{{CTX}}-001

status: todo
type: feature
refs: REQ-{{CTX}}-001
depends_on: T-001
risk: low
files: src/{{context}}/domain/
may_create:
verify: {{cmd_test_req}} REQ-{{CTX}}-001
notes:

## Analyze report

| REQ                                                                    | Tasks | Tests |
| ---------------------------------------------------------------------- | ----- | ----- |
| Orphans (REQ without task / task without REQ / ADR without task): none |
