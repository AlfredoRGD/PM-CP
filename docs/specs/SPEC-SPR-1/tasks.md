---
spec: SPEC-SPR-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Sprint (E6)

Borrador: ninguna tarea es ejecutable hasta que la spec tenga `status: approved`. Dependencias E4-xx/E5-xx son IDs del backlog (`plan-original-215.md`) cuyas specs (SPEC-STORE-1, SPEC-WRITE-1) se redactan en paralelo; hay que reasignarlas a sus T-ids al aprobarse. Cada tarea ≤ 300 líneas de diff. Rutas bajo `packages/adopm_core/src/adopm_core/` abreviadas como `core/`; `packages/adopm_api/src/adopm_api/` como `api/`. Tests tests-first: cada tarea incluye su prueba roja.
`blocked_by: analisis-sdk-mcp` marca solape plausible con APS-Framework/sdk-mcp-server (hipótesis, repo no legible).

## Capacidad

### T-SPR-101 — Capacidad: cálculo puro (E6-10)

status: todo
type: feature
refs: REQ-SPR-003
depends_on: E2-02
risk: low
files: packages/adopm_core/src/adopm_core/capacity.py, tests/py/sprint/test_capacity.py
may_create: tests/py/sprint/**init**.py
verify: pnpm test:py -k REQ_SPR_003

### T-SPR-102 — Capacidad: lectura desde Azure DevOps (E6-11)

status: todo
type: feature
refs: REQ-SPR-004
depends_on: T-SPR-101, E4-05
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_ado/src/adopm_ado/capacity.py, packages/adopm_core/src/adopm_core/ports.py, tests/py/sprint/test_capacity_read.py
may_create:
verify: pnpm test:py -k REQ_SPR_004

### T-SPR-103 — Trabajo asignado y sin estimar (E6-12 + E6-13)

status: todo
type: feature
refs: REQ-SPR-005
depends_on: E4-12
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_core/src/adopm_core/workload.py, tests/py/sprint/test_workload.py
may_create:
verify: pnpm test:py -k REQ_SPR_005

### T-SPR-104 — Capacidad cruzada con la tabla de personas (E6-14)

status: todo
type: feature
refs: REQ-SPR-006
depends_on: T-SPR-102, T-SPR-103, E4-01
risk: medium
files: packages/adopm_core/src/adopm_core/capacity.py, tests/py/sprint/test_capacity_cross.py
may_create:
verify: pnpm test:py -k REQ_SPR_006
notes: se bloquea si la tabla de personas no existe (pregunta 2).

### T-SPR-105 — Rutas de capacidad (E6-15)

status: todo
type: feature
refs: REQ-SPR-007
depends_on: T-SPR-104
risk: medium
files: packages/adopm_api/src/adopm_api/sprint_routes.py, docs/api/openapi.json, apps/web/src/app/api-client/, tests/py/api/test_sprint_capacity_routes.py
may_create:
verify: pnpm test:py -k REQ_SPR_007 && pnpm check

### T-SPR-106 — Conectar pantallas de capacidad (E6-16 + E6-17)

status: todo
type: feature
refs: REQ-SPR-008
depends_on: T-SPR-105
risk: low
files: apps/web/src/sprint/infrastructure/httpSprint.ts, apps/web/src/sprint/ui/CapacityPage.tsx, apps/web/src/sprint/ui/sprintScreens.test.tsx
may_create: apps/web/src/sprint/infrastructure/httpSprint.contract.test.ts
verify: pnpm test:req REQ-SPR-008

### T-SPR-107 — Días libres: plan `set_capacity` (E6-18, núcleo)

status: todo
type: feature
refs: REQ-SPR-009
depends_on: T-SPR-102, E5-06, E5-09
risk: medium
files: packages/adopm_core/src/adopm_core/capacity_plan.py, tests/py/sprint/test_capacity_plan.py
may_create:
verify: pnpm test:py -k REQ_SPR_009
notes: aplicar y deshacer en el simulador usa el carril de E5; no escribe directo.

### T-SPR-108 — Días libres: formulario (E6-18, pantalla)

status: todo
type: feature
refs: REQ-SPR-009
depends_on: T-SPR-107, T-SPR-106
risk: low
files: apps/web/src/sprint/ui/CapacityPage.tsx, apps/web/src/sprint/ui/DaysOffForm.tsx, apps/web/src/sprint/ui/sprintScreens.test.tsx
may_create:
verify: pnpm test:req REQ-SPR-009

## Arrastre y clonado

### T-SPR-110 — Arrastre: selección por estados (E6-01)

status: todo
type: feature
refs: REQ-SPR-010
depends_on: E4-08, E4-12
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_core/src/adopm_core/rollover.py, tests/py/sprint/test_rollover_select.py
may_create:
verify: pnpm test:py -k REQ_SPR_010

### T-SPR-111 — Arrastre: hijas y excepciones (E6-02)

status: todo
type: feature
refs: REQ-SPR-011
depends_on: T-SPR-110
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_core/src/adopm_core/rollover.py, tests/py/sprint/test_rollover_children.py
may_create:
verify: pnpm test:py -k REQ_SPR_011

### T-SPR-112 — Arrastre: plan de cambio de iteración (E6-03)

status: todo
type: feature
refs: REQ-SPR-012
depends_on: T-SPR-111, E5-09
risk: medium
files: packages/adopm_core/src/adopm_core/rollover_plan.py, tests/py/sprint/test_rollover_plan.py, tests/py/sprint/reference/rollover.plan.json
may_create:
verify: pnpm test:py -k REQ_SPR_012

### T-SPR-113 — Clonado: plan de creación (E6-04)

status: todo
type: feature
refs: REQ-SPR-013
depends_on: T-SPR-110, E5-03, E5-04
risk: medium
files: packages/adopm_core/src/adopm_core/clone_plan.py, tests/py/sprint/test_clone_plan.py, tests/py/sprint/reference/clone.plan.json
may_create:
verify: pnpm test:py -k REQ_SPR_013

### T-SPR-114 — Crear iteración dentro del plan (E6-05)

status: todo
type: feature
refs: REQ-SPR-014
depends_on: T-SPR-112, T-SPR-113, E5-05
risk: medium
files: packages/adopm_core/src/adopm_core/rollover_plan.py, packages/adopm_core/src/adopm_core/clone_plan.py, tests/py/sprint/test_iteration_step.py
may_create:
verify: pnpm test:py -k REQ_SPR_014
notes: la prueba aplicada en el simulador necesita el carril de E5-15/16.

### T-SPR-115 — Ruta de vista previa de sprint (E6-06)

status: todo
type: feature
refs: REQ-SPR-015
depends_on: T-SPR-112, T-SPR-113
risk: medium
files: packages/adopm_api/src/adopm_api/sprint_routes.py, docs/api/openapi.json, apps/web/src/app/api-client/, tests/py/api/test_rollover_preview_route.py
may_create:
verify: pnpm test:py -k REQ_SPR_015 && pnpm check

### T-SPR-116 — Conectar Generar sprint (E6-07/08/09)

status: todo
type: feature
refs: REQ-SPR-016
depends_on: T-SPR-115, E5-28
risk: low
files: apps/web/src/sprint/infrastructure/httpSprint.ts, apps/web/src/sprint/ui/GenerateSprintPage.tsx, apps/web/src/sprint/ui/sprintScreens.test.tsx
may_create:
verify: pnpm test:req REQ-SPR-016

## Conformar

### T-SPR-120 — Conformar: orden y acumulado (E6-19)

status: todo
type: feature
refs: REQ-SPR-017
depends_on: E4-12, T-SPR-101
risk: low
files: packages/adopm_core/src/adopm_core/compose.py, tests/py/sprint/test_compose_order.py
may_create:
verify: pnpm test:py -k REQ_SPR_017
notes: criterio de horas acumuladas pendiente (pregunta 3).

### T-SPR-121 — Conformar: corte y encaje por persona (E6-20)

status: todo
type: feature
refs: REQ-SPR-018
depends_on: T-SPR-120, T-SPR-104
risk: low
files: packages/adopm_core/src/adopm_core/compose.py, tests/py/sprint/test_compose_fit.py
may_create:
verify: pnpm test:py -k REQ_SPR_018

### T-SPR-122 — Conformar: plan (E6-21)

status: todo
type: feature
refs: REQ-SPR-019
depends_on: T-SPR-121, E5-09
risk: medium
files: packages/adopm_core/src/adopm_core/compose_plan.py, tests/py/sprint/test_compose_plan.py, tests/py/sprint/reference/compose.plan.json
may_create:
verify: pnpm test:py -k REQ_SPR_019

### T-SPR-123 — Ruta de conformar (E6-22)

status: todo
type: feature
refs: REQ-SPR-020
depends_on: T-SPR-122
risk: medium
files: packages/adopm_api/src/adopm_api/sprint_routes.py, docs/api/openapi.json, apps/web/src/app/api-client/, tests/py/api/test_compose_routes.py
may_create:
verify: pnpm test:py -k REQ_SPR_020 && pnpm check

### T-SPR-124 — Conectar pantalla de conformar (E6-23)

status: todo
type: feature
refs: REQ-SPR-021
depends_on: T-SPR-123
risk: low
files: apps/web/src/sprint/infrastructure/httpSprint.ts, apps/web/src/sprint/ui/ComposeSprintPage.tsx, apps/web/src/sprint/ui/ComposeSprintPage.test.tsx
may_create:
verify: pnpm test:req REQ-SPR-021

## Cierre

### T-SPR-125 — Informe de la épica (E6-24)

status: todo
type: docs
refs: REQ-SPR-022
depends_on: T-SPR-116, T-SPR-108, T-SPR-124
risk: low
files: docs/acceptance/E6.md
may_create:
verify: pnpm status:check
notes: avisa de V-05 a Alfred (validador: `pnpm status:check`).
