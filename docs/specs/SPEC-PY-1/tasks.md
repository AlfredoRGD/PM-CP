---
spec: SPEC-PY-1
plan_approved: true
generated_at: 2026-12-14
---

# Tasks — Cimientos del núcleo Python (E0)

### T-PY-001 — Workspace and six empty packages

status: done
type: architecture
adr: ADR-0006
refs: REQ-PY-001
depends_on:
risk: low
files: pyproject.toml, uv.lock, packages/, .gitignore
may_create:
verify: pnpm test:py -k REQ_PY_001
notes: ADR-0006

### T-PY-002 — Single check with format, lint, strict types and tests

status: done
type: architecture
adr: ADR-0006
refs: REQ-PY-002, REQ-PY-004
depends_on: T-PY-001
risk: low
files: uv.lock, pyproject.toml, package.json, packages/, tests/py/
may_create:
verify: pnpm check:py
notes: creates protected lint/type configuration once, under ADR-0006. uv.lock added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbK7FD9H3r2ga7cYfkMWxsAs, "Sí, en las tres tareas").

### T-PY-003 — Layer contracts and Jira read-only check

status: done
type: architecture
adr: ADR-0006
refs: REQ-PY-003, REQ-PY-006
depends_on: T-PY-002
risk: low
files: uv.lock, pyproject.toml, .importlinter, packages/, tests/py/
may_create:
verify: pnpm check:py
notes: protected config (arch rules) created once, under ADR-0006. uv.lock added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbK7FD9H3r2ga7cYfkMWxsAs, "Sí, en las tres tareas"). pyproject.toml added to files: to declare its tools only, by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb3GYEhsD5jnzKxKCJmDMAx7, "Sí, solo para declararlas").

### T-PY-004a — Configuration schemas: organisations, projects, dictionary, field map

status: done
type: architecture
adr: ADR-0006
refs: REQ-PY-005
depends_on: T-PY-002
risk: low
files: uv.lock, pyproject.toml, schemas/, tests/py/
may_create:
verify: pnpm check:py
notes: uv.lock added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbK7FD9H3r2ga7cYfkMWxsAs, "Sí, en las tres tareas"). pyproject.toml added to files: to declare its tools only, by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb3GYEhsD5jnzKxKCJmDMAx7, "Sí, solo para declararlas"). Split by Alfred to stay within the 300-line budget (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbHYCuNUKH5tQzF7gUdpWVvx, "Dividir en dos").

### T-PY-004b — Configuration schemas: links, pending Jira actions, plan, audit

status: done
type: architecture
adr: ADR-0006
refs: REQ-PY-005
depends_on: T-PY-004a
risk: low
files: uv.lock, pyproject.toml, schemas/, tests/py/
may_create:
verify: pnpm check:py
notes: uv.lock added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbK7FD9H3r2ga7cYfkMWxsAs, "Sí, en las tres tareas"). pyproject.toml added to files: to declare its tools only, by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb3GYEhsD5jnzKxKCJmDMAx7, "Sí, solo para declararlas"). Split by Alfred to stay within the 300-line budget (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbHYCuNUKH5tQzF7gUdpWVvx, "Dividir en dos").

### T-PY-005 — CI runs the Python checks

status: todo
type: architecture
adr: ADR-0006
refs: REQ-PY-002
depends_on: T-PY-003, T-PY-004b
risk: medium
files: .github/workflows/gates.yml, eslint.config.js
may_create:
verify: CI gates job green with the Python step
notes: protected path; needs Alfred's approval like the evidence job. eslint.config.js added to files: to ignore `.venv/**` only, by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb2gsii6xSfR63Mi8yDCxYVZ, "Sí, una línea en eslint").

## Analyze report

| REQ                    | Tasks                |
| ---------------------- | -------------------- |
| REQ-PY-001             | T-PY-001             |
| REQ-PY-002, REQ-PY-004 | T-PY-002, T-PY-005   |
| REQ-PY-003, REQ-PY-006 | T-PY-003             |
| REQ-PY-005             | T-PY-004a, T-PY-004b |
