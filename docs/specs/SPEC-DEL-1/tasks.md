---
spec: SPEC-DEL-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Delivery y correo (E9)

Borrador: no ejecutable hasta que la spec tenga `status: approved`. Las dependencias E4/E5 se nombran por ID del backlog (SPEC-STORE-1, SPEC-WRITE-1 se redactan en paralelo). Cada tarea ≤ 300 líneas de diff.

### T-DEL-001 — Auditoría de despliegue (E9-01)

status: todo
type: feature
refs: REQ-DEL-002
depends_on: E4-12, E1-12
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_core/src/adopm_core/delivery_audit.py, packages/adopm_ado/src/, tests/py/core/test_delivery_audit.py
may_create: tests/py/core/fixtures/delivery_incompleta.json
verify: pnpm test:py -k REQ_DEL_002

### T-DEL-002 — Contenido de la delivery (E9-02)

status: todo
type: feature
refs: REQ-DEL-003
depends_on: T-DEL-001
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_core/src/adopm_core/delivery_content.py, tests/py/core/test_delivery_content.py
may_create: tests/py/core/fixtures/delivery_content_reference.json
verify: pnpm test:py -k REQ_DEL_003

### T-DEL-003 — Plan a Deployed (E9-03)

status: todo
type: feature
refs: REQ-DEL-004, REQ-DEL-005
depends_on: T-DEL-002, E5-04, E5-12
risk: medium
files: packages/adopm_core/src/adopm_core/delivery_plan.py, tests/py/core/test_delivery_plan.py
may_create: tests/py/core/fixtures/delivery_plan_reference.json
verify: pnpm test:py -k "REQ_DEL_004 or REQ_DEL_005"
notes: no escribe en ADO; solo construye el PlanRequest. Aplicarlo en el simulador es responsabilidad de E5.

### T-DEL-004 — Plantillas y generador del correo (E9-04 + E9-05)

status: todo
type: feature
refs: REQ-DEL-006, REQ-DEL-007
depends_on: T-DEL-002, E0-25
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_core/src/adopm_core/delivery_email.py, apps/web/src/delivery/domain/email.test.ts, tests/py/core/test_delivery_email.py
may_create: docs/golden/delivery-email.json
verify: pnpm test:py -k "REQ_DEL_006 or REQ_DEL_007" && pnpm test:req REQ-DEL-001
notes: el JSON dorado (F3-3) lo leen Vitest y pytest; no cambia ninguna expectativa existente de REQ-DEL-001.

### T-DEL-005 — Rutas de delivery (E9-06)

status: todo
type: feature
refs: REQ-DEL-008
depends_on: T-DEL-003, T-DEL-004, E2-02
risk: medium
files: packages/adopm_api/src/, docs/api/openapi.json, tests/py/api/test_delivery_routes.py
may_create:
verify: pnpm test:py -k REQ_DEL_008
notes: openapi.json y el registro de rutas son compartidos (ver spec).

### T-DEL-006 — Pantalla de delivery contra la API (E9-07)

status: todo
type: feature
refs: REQ-DEL-009
depends_on: T-DEL-005
risk: low
files: apps/web/src/delivery/infrastructure/httpDelivery.ts, apps/web/src/delivery/ui/DeliveryPage.test.tsx, apps/web/src/app/api-client/
may_create: tests/e2e/delivery.spec.ts
verify: pnpm test:req REQ-DEL-009

### T-DEL-007 — Informe de la épica (E9-08)

status: todo
type: feature
refs: REQ-DEL-010
depends_on: T-DEL-006
risk: low
files: docs/acceptance/E9.md
may_create:
verify: pnpm evidence && pnpm a11y
notes: avisa de V-08 a Alfred; no valida por él.

### T-DEL-008 — Planificación de I2 (E9-09)

status: blocked
type: spec
refs: REQ-DEL-010 (provisional: el REQ propio se redactará tras H-10)
depends_on: H-10
risk: high
files:
may_create:
verify:
notes: HALT `credentials`/precondición: requiere el ejemplo de la PMO (H-10), que no está en el repo. Fuera de ejecución desatendida (risk high).
