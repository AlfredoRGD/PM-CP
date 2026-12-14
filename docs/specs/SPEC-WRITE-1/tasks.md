---
spec: SPEC-WRITE-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Carril de escritura (E5)

Rules: ≤ 45 min each · tests-first · `files:` is the scope gate · diff ≤ 300 lines por tarea · `verify:` es la definición de hecho. `risk: high` ⇒ excluida de ejecuciones desatendidas (HARNESS §10): se ejecuta atendida o se salta y se anota en RUN_LOG. `blocked_by: analisis-sdk-mcp` ⇒ no empezar hasta decidir si el SDK/MCP de APS-Framework cubre la tarea (spec §10, hipótesis). Dependencias `E3-xx`/`E4-xx` son de otras épicas, aún sin spec; hasta entonces la tarea queda HALT `precondition`. Ninguna tarea usa credenciales ni tablero reales (Art. VIII); H-08 es de Alfred.

### T-WRI-001 — ADR del registro encadenado (formato y huella)

status: todo
type: architecture
refs: REQ-WRI-013
depends_on:
risk: medium
files: docs/adr/ (nuevo ADR propuesto)
may_create: docs/adr/NNNN-audit-hash-chain.md
verify: scripts/gate_spec_lint.sh
notes: ADR `status: proposed`; Alfred lo acepta. HALT hasta entonces para T-WRI-015.

### T-WRI-002 — Pasos `patch_field` y `add_relation`

status: todo
type: feature
refs: REQ-WRI-001
depends_on:
risk: low
files: packages/adopm_core/, tests/py/core/
may_create: packages/adopm_core/src/adopm_core/rail_steps.py, tests/py/core/test_rail_steps.py
verify: pnpm test:py -k REQ_WRI_001
notes: blocked_by: analisis-sdk-mcp (solape parcial). Tipos mínimos, §9.2.

### T-WRI-003 — Pasos `create_item`, `create_iteration` y `set_capacity`

status: todo
type: feature
refs: REQ-WRI-001
depends_on: T-WRI-002
risk: low
files: packages/adopm_core/, tests/py/core/
may_create:
verify: pnpm test:py -k REQ_WRI_001
notes: blocked_by: analisis-sdk-mcp (solape parcial).

### T-WRI-004 — Inverso de cada paso

status: todo
type: feature
refs: REQ-WRI-002
depends_on: T-WRI-003
risk: medium
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/inverse.py, tests/py/rail/test_inverse.py
verify: pnpm test:py -k REQ_WRI_002
notes: Prueba de propiedades sobre estado en memoria; la comprobación contra el simulador llega en T-WRI-017.

### T-WRI-005 — Verificación de cada paso

status: todo
type: feature
refs: REQ-WRI-003
depends_on: T-WRI-003
risk: medium
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/verify.py, tests/py/rail/test_verify.py
verify: pnpm test:py -k REQ_WRI_003

### T-WRI-006 — Constructor de planes

status: todo
type: feature
refs: REQ-WRI-004
depends_on: T-WRI-003, E4-06
risk: medium
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/builder.py, tests/py/rail/test_builder.py
verify: pnpm test:py -k REQ_WRI_004
notes: blocked_by: analisis-sdk-mcp (lectura de revisión). Necesita lector por lotes de E4 (HALT precondition si falta). Plan de referencia estable guardado en tests.

### T-WRI-007 — Huella y caducidad

status: todo
type: feature
refs: REQ-WRI-005
depends_on: T-WRI-006
risk: medium
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/fingerprint.py, tests/py/rail/test_fingerprint.py
verify: pnpm test:py -k REQ_WRI_005
notes: Reflejo del `PLAN_TTL_MINUTES = 60` y de `isExpired` del frontal; casos dorados compartidos si SPEC-STA/F3-3 los ofrece.

### T-WRI-008 — Comprobaciones locales

status: todo
type: feature
refs: REQ-WRI-006
depends_on: T-WRI-006
risk: medium
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/checks.py, tests/py/rail/test_checks.py
verify: pnpm test:py -k REQ_WRI_006
notes: Alias exacto de proyecto (E4-04) solo si el constructor lo exige; si falta, HALT precondition.

### T-WRI-009 — Cliente de escritura aislado

status: todo
type: architecture
refs: REQ-WRI-008
depends_on: E4-05
risk: high
files: packages/adopm_ado/, .importlinter, tests/py/ado/, tests/py/test_layers.py
may_create: packages/adopm_ado/src/adopm_ado/write_client.py, tests/py/ado/test_write_client.py
verify: pnpm test:py -k REQ_WRI_008
notes: blocked_by: analisis-sdk-mcp (solape alto: si el SDK sirve, esta tarea se reduce a un envoltorio y exige ADR de dependencia). `.importlinter` es protegido: aprobación expresa de Alfred. Un import sembrado fuera del carril debe romper `lint-imports`. Excluida de ejecución desatendida.

### T-WRI-010 — Validación en servidor (`validateOnly`)

status: todo
type: feature
refs: REQ-WRI-007
depends_on: T-WRI-006, T-WRI-009
risk: medium
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/validate.py, tests/py/rail/test_validate.py
verify: pnpm test:py -k REQ_WRI_007
notes: blocked_by: analisis-sdk-mcp (solape alto). Contra la validación del simulador (SPEC-SIM-1).

### T-WRI-011 — Aplicar: comprobaciones de entrada

status: todo
type: feature
refs: REQ-WRI-009
depends_on: T-WRI-007, T-WRI-008, T-WRI-009, E3-05
risk: high
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/apply_entry.py, tests/py/rail/test_apply_entry.py
verify: pnpm test:py -k REQ_WRI_009
notes: Excluida de ejecución desatendida. Necesita `get_write_token(plan_id)` de E3-05 (§9.5); mientras tanto, doble que pide `scope: "write"` al emisor del simulador.

### T-WRI-012 — Aplicar: canario

status: todo
type: feature
refs: REQ-WRI-010
depends_on: T-WRI-011, T-WRI-005
risk: high
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/canary.py, tests/py/rail/test_canary.py
verify: pnpm test:py -k REQ_WRI_010
notes: Excluida de ejecución desatendida.

### T-WRI-013 — Aplicar: resto en serie sin reintentos

status: todo
type: feature
refs: REQ-WRI-011
depends_on: T-WRI-012
risk: high
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/rest.py, tests/py/rail/test_rest.py
verify: pnpm test:py -k REQ_WRI_011
notes: Excluida de ejecución desatendida.

### T-WRI-014 — Aplicar: resultado parcial

status: todo
type: feature
refs: REQ-WRI-012
depends_on: T-WRI-013
risk: high
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/outcome.py, tests/py/rail/test_outcome.py
verify: pnpm test:py -k REQ_WRI_012
notes: Excluida de ejecución desatendida.

### T-WRI-015 — Registro encadenado

status: todo
type: feature
refs: REQ-WRI-013
depends_on: T-WRI-001, T-WRI-012
risk: high
files: packages/adopm_rail/, schemas/audit.schema.json, tests/py/rail/, tests/py/test_schemas.py
may_create: packages/adopm_rail/src/adopm_rail/audit_log.py, tests/py/rail/test_audit_log.py
verify: pnpm test:py -k REQ_WRI_013
notes: Excluida de ejecución desatendida. Requiere ADR aceptado. `schemas/audit.schema.json` es de SPEC-PY-1: coordinar.

### T-WRI-016 — Verificador de cadena al arrancar

status: todo
type: feature
refs: REQ-WRI-014
depends_on: T-WRI-015
risk: medium
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/audit_verify.py, tests/py/rail/test_audit_verify.py
verify: pnpm test:py -k REQ_WRI_014

### T-WRI-017 — Plan inverso desde el registro

status: todo
type: feature
refs: REQ-WRI-015, REQ-WRI-002
depends_on: T-WRI-015, T-WRI-004
risk: high
files: packages/adopm_rail/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/undo.py, tests/py/rail/test_undo.py
verify: pnpm test:py -k REQ_WRI_015
notes: Excluida de ejecución desatendida. Deshacer pasa por el mismo carril (canario incluido).

### T-WRI-018 — Fallos provocados

status: todo
type: test
refs: REQ-WRI-016
depends_on: T-WRI-014, T-WRI-016
risk: medium
files: tests/py/rail/, tools/sim/ado/, tests/py/sim/
may_create: tests/py/rail/test_induced_failures.py
verify: pnpm test:py -k REQ_WRI_016
notes: `tools/sim/` solo si falta un fallo; si hace falta, ampliar `files:` con aprobación de Alfred (precedente T-API-105). Mide también el límite de 60 s de §6.

### T-WRI-019 — Trinquete de escritura

status: todo
type: feature
refs: REQ-WRI-017
depends_on: T-WRI-008
risk: medium
files: packages/adopm_rail/, packages/adopm_store/, tests/py/rail/
may_create: packages/adopm_rail/src/adopm_rail/ratchet.py, tests/py/rail/test_ratchet.py
verify: pnpm test:py -k REQ_WRI_017
notes: HALT `ambiguity` hasta resolver §9.1 (REQ marcado [NEEDS CLARIFICATION]).

### T-WRI-020 — Rutas de planes

status: todo
type: feature
refs: REQ-WRI-018
depends_on: T-WRI-010
risk: medium
files: packages/adopm_api/, docs/api/openapi.json, tests/py/api/
may_create: packages/adopm_api/src/adopm_api/plans_routes.py, tests/py/api/test_plans_routes.py
verify: pnpm test:py -k REQ_WRI_018
notes: `docs/api/openapi.json` y `app.py` compartidos con otras épicas; `pnpm api:client` regenera el cliente.

### T-WRI-021 — Ruta de aplicación y eventos de progreso

status: todo
type: feature
refs: REQ-WRI-019
depends_on: T-WRI-014, T-WRI-020
risk: high
files: packages/adopm_api/, docs/api/openapi.json, tests/py/api/
may_create: packages/adopm_api/src/adopm_api/apply_routes.py, tests/py/api/test_apply_routes.py
verify: pnpm test:py -k REQ_WRI_019
notes: Excluida de ejecución desatendida. Mecanismo de eventos: §9.4.

### T-WRI-022 — Rutas de registro y de deshacer

status: todo
type: feature
refs: REQ-WRI-020
depends_on: T-WRI-017, T-WRI-020
risk: medium
files: packages/adopm_api/, docs/api/openapi.json, tests/py/api/
may_create: packages/adopm_api/src/adopm_api/audit_routes.py, tests/py/api/test_audit_routes.py
verify: pnpm test:py -k REQ_WRI_020

### T-WRI-023 — Conectar pantalla de planes, diferencia y progreso a la API

status: todo
type: feature
refs: REQ-WRI-021
depends_on: T-WRI-021, T-WRI-022
risk: medium
files: apps/web/src/change-plan/, apps/web/src/app/api-client/, apps/web/src/app/
may_create: apps/web/src/change-plan/infrastructure/http.ts, apps/web/src/change-plan/infrastructure/http.test.ts
verify: pnpm test:req REQ-WRI-021
notes: Fusiona E5-26, E5-27 y E5-28; la UI ya existe (F1). `apps/web/src/app/` es la composición, compartida.

### T-WRI-024 — Operación de demostración

status: todo
type: feature
refs: REQ-WRI-022
depends_on: T-WRI-020
risk: low
files: packages/adopm_api/, tests/py/api/
may_create: packages/adopm_api/src/adopm_api/demo_operation.py, tests/py/api/test_demo_operation.py
verify: pnpm test:py -k REQ_WRI_022

### T-WRI-025 — Recorrido completo en demostración

status: todo
type: test
refs: REQ-WRI-023
depends_on: T-WRI-023, T-WRI-024
risk: medium
files: apps/web/e2e/, scripts/
may_create: apps/web/e2e/write-rail.spec.ts
verify: pnpm test:req REQ-WRI-023
notes: Dos pruebas: recorrido completo y ítem cambiado a mitad. Playwright ya se usa para evidencia (ADR-0005); si el directorio no existe, ajustar `files:` antes de empezar.

### T-WRI-026 — Informe de la épica y `smoke-write`

status: todo
type: docs
refs: REQ-WRI-023
depends_on: T-WRI-018, T-WRI-025
risk: low
files: docs/acceptance/E5.md, package.json, scripts/
may_create: scripts/smoke_write.sh
verify: scripts/gate_spec_lint.sh
notes: `package.json` es compartido y protegido. El informe avisa de que V-04 (validación) y H-08 (primera escritura real) esperan a Alfred; el agente no los ejecuta.

## Traceability

| REQ         | Tasks                  |
| ----------- | ---------------------- |
| REQ-WRI-001 | T-WRI-002, T-WRI-003   |
| REQ-WRI-002 | T-WRI-004, T-WRI-017   |
| REQ-WRI-003 | T-WRI-005              |
| REQ-WRI-004 | T-WRI-006              |
| REQ-WRI-005 | T-WRI-007              |
| REQ-WRI-006 | T-WRI-008              |
| REQ-WRI-007 | T-WRI-010              |
| REQ-WRI-008 | T-WRI-009              |
| REQ-WRI-009 | T-WRI-011              |
| REQ-WRI-010 | T-WRI-012              |
| REQ-WRI-011 | T-WRI-013              |
| REQ-WRI-012 | T-WRI-014              |
| REQ-WRI-013 | T-WRI-001, T-WRI-015   |
| REQ-WRI-014 | T-WRI-016              |
| REQ-WRI-015 | T-WRI-017              |
| REQ-WRI-016 | T-WRI-018              |
| REQ-WRI-017 | T-WRI-019              |
| REQ-WRI-018 | T-WRI-020              |
| REQ-WRI-019 | T-WRI-021              |
| REQ-WRI-020 | T-WRI-022              |
| REQ-WRI-021 | T-WRI-023              |
| REQ-WRI-022 | T-WRI-024              |
| REQ-WRI-023 | T-WRI-025, T-WRI-026   |
