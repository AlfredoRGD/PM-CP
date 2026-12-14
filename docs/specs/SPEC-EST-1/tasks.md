---
spec: SPEC-EST-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Nuevos ítems y estimación (E8)

Borrador: no ejecutable hasta que Alfred apruebe la spec (G0). Reglas: ≤ 45 min cada una, diff ≤ 300 líneas, `files:` es la puerta de alcance. `depends_on` mezcla tareas de esta spec y IDs del backlog (E-xx); las de E7 pertenecen a SPEC-JIRA-1 (borrador). `blocked_by: analisis-sdk-mcp` = posible solape con APS-Framework/sdk-mcp-server (hipótesis, spec §10). Ninguna tarea necesita credenciales, tablero real ni clave de modelo.

### T-EST-101 — Búsqueda de tareas parecidas (E8-01)

status: todo
type: feature
refs: REQ-EST-001
depends_on: E7-03, E4-08
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_core/src/adopm_core/sprint/similar.py, packages/adopm_ado/src/adopm_ado/closed_tasks.py, tests/py/core/test_similar.py, tests/py/ado/test_closed_tasks.py, tools/sim/seed/seed.json, tests/py/sim/
may_create: packages/adopm_core/src/adopm_core/sprint/**init**.py
verify: pnpm test:py -k REQ_EST_001
diff: ≤ 300 líneas
notes: ampliar la semilla del simulador (tareas cerradas en tres sprints, una de otro proyecto) puede necesitar aprobación de Alfred como en SPEC-API-2 T-API-105.

### T-EST-102 — Estimador en el núcleo contra los casos dorados (E8-02)

status: todo
type: feature
refs: REQ-EST-002
depends_on: T-EST-101
risk: low
files: packages/adopm_core/src/adopm_core/sprint/estimate.py, tests/py/core/test_estimate.py
may_create:
verify: pnpm test:py -k REQ_EST_002
diff: ≤ 120 líneas
notes: lee `docs/golden/estimate.json` sin modificarlo; el equivalente TypeScript ya existe.

### T-EST-103 — Propuesta por plantilla (E8-03)

status: todo
type: feature
refs: REQ-EST-003
depends_on: E2-02
risk: low
files: packages/adopm_core/src/adopm_core/sprint/templates.py, tests/py/core/test_templates.py, docs/golden/task-templates.json
may_create:
verify: pnpm test:py -k REQ_EST_003
diff: ≤ 200 líneas
notes: contenido ficticio (spec §9.2); Alfred lo sustituye después.

### T-EST-104 — Puerto del modelo y adaptador nulo (E8-04)

status: todo
type: feature
refs: REQ-EST-004
depends_on: E2-01
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_core/src/adopm_core/sprint/model_port.py, tests/py/core/test_model_port.py
may_create:
verify: pnpm test:py -k REQ_EST_004
diff: ≤ 150 líneas
notes: un adaptador real es HALT `architecture` (ADR) y H-xx de credenciales; fuera de alcance.

### T-EST-105 — Ítem nuevo desde una incidencia de Jira (E8-05)

status: todo
type: feature
refs: REQ-EST-005, REQ-EST-008
depends_on: E7-16, E7-07, T-EST-106
risk: medium
files: packages/adopm_core/src/adopm_core/sprint/from_jira.py, tests/py/core/test_from_jira.py, tests/py/api/test_from_jira.py
may_create:
verify: pnpm test:py -k REQ_EST_005
diff: ≤ 250 líneas
notes: lee Jira (solo lectura) y produce pasos de plan; el enlace al nacer se comprueba aplicando el plan en el simulador (la aplicación es de E5).

### T-EST-106 — Plan de creación (E8-06)

status: todo
type: feature
refs: REQ-EST-006, REQ-EST-008
depends_on: T-EST-102, T-EST-103, E5-04, E5-03
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_core/src/adopm_core/sprint/creation_plan.py, tests/py/core/test_creation_plan.py, tests/py/core/reference_plans/
may_create:
verify: pnpm test:py -k REQ_EST_006
diff: ≤ 250 líneas
notes: el plan de referencia es la prueba de estabilidad; sin camino de escritura directa (HARNESS §9).

### T-EST-107 — Operaciones `sprint.parents` y `sprint.proposeTasks` (E8-07)

status: todo
type: feature
refs: REQ-EST-007
depends_on: T-EST-106, T-EST-104
risk: medium
files: packages/adopm_api/src/adopm_api/sprint_routes.py, packages/adopm_api/src/adopm_api/reserved_routes.py, packages/adopm_api/src/adopm_api/app.py, docs/api/openapi.json, tests/py/api/test_proposals.py
may_create:
verify: pnpm test:py -k REQ_EST_007
diff: ≤ 250 líneas
notes: `openapi.json`, `app.py` y `reserved_routes.py` son ficheros compartidos (spec §11); coordinar el orden de fusión.

### T-EST-108 — Pantalla de nuevos ítems conectada a la API (E8-08)

status: todo
type: feature
refs: REQ-EST-009
depends_on: T-EST-107
risk: medium
files: apps/web/src/app/api-client/types.generated.ts, apps/web/src/sprint/infrastructure/httpSprint.ts, apps/web/src/sprint/ui/NewTasksPage.tsx, apps/web/src/sprint/ui/sprintScreens.test.tsx, apps/web/e2e/
may_create:
verify: pnpm test:req REQ-EST-009
diff: ≤ 250 líneas
notes: no se reescribe la pantalla (REQ-UI-023 sigue pasando); `types.generated.ts` se regenera, no se edita a mano.

### T-EST-109 — Informe de la épica (E8-09)

status: todo
type: docs
refs: REQ-EST-010
depends_on: T-EST-105, T-EST-108
risk: low
files: docs/acceptance/E8.md, docs/status/mapa.json, scripts/
may_create:
verify: pnpm test:req REQ-EST-010
diff: ≤ 150 líneas
notes: termina avisando de V-07 (Alfred valida; el agente no la marca).

## Matriz REQ ↔ tarea

| REQ         | Tarea                | Prueba                                    |
| ----------- | -------------------- | ----------------------------------------- |
| REQ-EST-001 | T-EST-101            | `tests/py/core/test_similar.py`           |
| REQ-EST-002 | T-EST-102            | `tests/py/core/test_estimate.py`          |
| REQ-EST-003 | T-EST-103            | `tests/py/core/test_templates.py`         |
| REQ-EST-004 | T-EST-104            | `tests/py/core/test_model_port.py`        |
| REQ-EST-005 | T-EST-105            | `tests/py/core/test_from_jira.py`         |
| REQ-EST-006 | T-EST-106            | `tests/py/core/test_creation_plan.py`     |
| REQ-EST-007 | T-EST-107            | `tests/py/api/test_proposals.py`          |
| REQ-EST-008 | T-EST-105, T-EST-106 | pruebas de arquitectura y de cliente Jira |
| REQ-EST-009 | T-EST-108            | `apps/web/src/sprint/**/*.test.ts*`       |
| REQ-EST-010 | T-EST-109            | validador de informes                     |
