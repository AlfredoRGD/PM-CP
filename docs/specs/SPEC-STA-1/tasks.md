---
spec: SPEC-STA-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Panel de estado funcional

Pendientes de aprobación de la spec. `package.json` es protegido: solo con permiso expreso de Alfred (spec §9.3).

### T-STA-001 — Mapa, registro y cálculo del estado

status: todo
type: feature
refs: REQ-STA-002, REQ-STA-003, REQ-STA-004, REQ-STA-008
depends_on:
risk: low
files: scripts/status/build.mjs, scripts/status/build.test.mjs, docs/status/mapa.yaml, docs/status/validaciones.yaml
may_create:
verify: node --test scripts/status/

### T-STA-002 — Página HTML en español

status: todo
type: feature
refs: REQ-STA-001, REQ-STA-005, REQ-STA-007
depends_on: T-STA-001
risk: low
files: scripts/status/render.mjs, scripts/status/render.test.mjs, docs/status/estado.html
may_create:
verify: node --test scripts/status/

### T-STA-003 — Comandos y comprobación de deriva

status: todo
type: feature
refs: REQ-STA-006
depends_on: T-STA-002
risk: low
files: package.json, scripts/status/cli.mjs
may_create:
verify: pnpm status:check

### T-STA-004 — Informe y estado actual

status: todo
type: feature
refs: REQ-STA-001
depends_on: T-STA-003
risk: low
files: docs/acceptance/STA.md, CURRENT_STATE.md, RUN_LOG.md
may_create:
verify: pnpm check
