---
spec: SPEC-STORE-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Almacén, lectura y alta de proyecto (E4)

Borrador. Ninguna tarea es ejecutable hasta que la spec tenga `status: approved`. Cada tarea ≤ 300 líneas cambiadas. Las tareas marcadas `blocked_by: analisis-sdk-mcp` esperan al análisis de solape con APS-Framework/sdk-mcp-server (spec §11, hipótesis). Ficheros protegidos (`pyproject.toml`, `uv.lock`, `.importlinter`) solo con aprobación expresa de Alfred.

### T-STO-401 — ADR de dependencias de tiempo de ejecución y carga validada (E4-01)

status: done
type: architecture
adr: ADR-0010
refs: REQ-STO-001
depends_on:
risk: medium
files: docs/adr/0010-store-http-transport.md, packages/adopm_store/pyproject.toml, packages/adopm_store/src/adopm_store/load.py, pyproject.toml, uv.lock, tests/py/store/test_load.py
may_create: tests/py/store/**init**.py
verify: pnpm test:py -k REQ_STO_001
notes: ADR propuesto; Alfred lo acepta antes (HARNESS §3, arquitectura). Directorio de configuración por parámetro (spec §10).

### T-STO-402 — Escritura atómica (E4-02)

status: done
type: feature
refs: REQ-STO-002
depends_on: T-STO-401
risk: medium
files: packages/adopm_store/src/adopm_store/write.py, tests/py/store/test_atomic_write.py
may_create:
verify: pnpm test:py -k REQ_STO_002

### T-STO-403 — Historial con git (E4-03)

status: done
type: feature
refs: REQ-STO-003
depends_on: T-STO-402
risk: medium
files: packages/adopm_store/src/adopm_store/history.py, tests/py/store/test_history.py
may_create:
verify: pnpm test:py -k REQ_STO_003
notes: repositorio temporal en las pruebas; sin tocar el repositorio del proyecto.

### T-STO-404 — Resolución de proyecto por alias exacto (E4-04)

status: done
type: feature
refs: REQ-STO-004
depends_on: T-STO-401
risk: low
files: packages/adopm_store/src/adopm_store/resolve.py, tests/py/store/test_resolve.py
may_create:
verify: pnpm test:py -k REQ_STO_004

### T-STO-405 — Transporte de Azure DevOps (E4-05)

status: done
type: architecture
adr: ADR-0010
refs: REQ-STO-005
depends_on: T-STO-401
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_ado/pyproject.toml, packages/adopm_ado/src/adopm_ado/transport.py, pyproject.toml, uv.lock, tests/py/ado/test_transport.py
may_create:
verify: pnpm test:py -k REQ_STO_005
notes: usa httpx solo si el ADR de T-STO-401 lo acepta; si no, urllib.

### T-STO-406 — Paginación y lotes (E4-06)

status: todo
type: feature
refs: REQ-STO-006
depends_on: T-STO-405
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_ado/src/adopm_ado/items.py, tests/py/ado/test_items.py
may_create: tests/py/ado/fixtures_450.py
verify: pnpm test:py -k REQ_STO_006

### T-STO-407 — Límite de peticiones (E4-07)

status: todo
type: feature
refs: REQ-STO-007
depends_on: T-STO-405
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_ado/src/adopm_ado/transport.py, tests/py/ado/test_rate_limit.py
may_create:
verify: pnpm test:py -k REQ_STO_007
notes: espera simulada por reloj inyectable para no alargar las pruebas.

### T-STO-408 — Generador de consultas (E4-08)

status: todo
type: feature
refs: REQ-STO-008
depends_on: T-STO-405
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_ado/src/adopm_ado/query.py, tests/py/ado/test_query.py
may_create:
verify: pnpm test:py -k REQ_STO_008

### T-STO-409 — Transporte de Jira con lista blanca (E4-09)

status: done
type: architecture
adr: ADR-0010
refs: REQ-STO-009
depends_on: T-STO-401
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_jira/pyproject.toml, packages/adopm_jira/src/adopm_jira/transport.py, pyproject.toml, uv.lock, tests/py/jira/test_transport.py, tests/py/test_jira_read_only.py
may_create: tests/py/jira/**init**.py
verify: pnpm test:py -k REQ_STO_009
notes: ampliar la prueba existente de solo lectura de Jira, sin debilitarla (Art. VII).

### T-STO-410 — Búsqueda e incidencias de Jira (E4-10)

status: todo
type: feature
refs: REQ-STO-010
depends_on: T-STO-409
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_jira/src/adopm_jira/search.py, tests/py/jira/test_search.py
may_create:
verify: pnpm test:py -k REQ_STO_010

### T-STO-411 — Metadatos de Jira (E4-11)

status: todo
type: feature
refs: REQ-STO-010
depends_on: T-STO-409
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_jira/src/adopm_jira/metadata.py, tests/py/jira/test_metadata.py
may_create:
verify: pnpm test:py -k REQ_STO_010

### T-STO-412 — Conversión desde Azure DevOps y modelos mínimos (E4-12)

status: todo
type: feature
refs: REQ-STO-011
depends_on: T-STO-406
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_core/src/adopm_core/models.py, packages/adopm_ado/src/adopm_ado/convert.py, packages/adopm_ado/src/adopm_ado/projects.py, tests/py/core/test_models.py, tests/py/ado/test_convert.py
may_create:
verify: pnpm test:py -k REQ_STO_011
notes: añade ítem e iteración (spec §9.2); sustituye el lector mínimo conservando REQ-API-009.

### T-STO-413 — Conversión desde Jira (E4-13)

status: todo
type: feature
refs: REQ-STO-011
depends_on: T-STO-411, T-STO-412
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_jira/src/adopm_jira/convert.py, tests/py/jira/test_convert.py
may_create:
verify: pnpm test:py -k REQ_STO_011

### T-STO-414 — Descubrimiento de Azure DevOps (E4-14)

status: todo
type: feature
refs: REQ-STO-012
depends_on: T-STO-412, T-STO-403, T-STO-404
blocked_by: analisis-sdk-mcp
risk: medium
files: packages/adopm_core/src/adopm_core/discovery.py, packages/adopm_ado/src/adopm_ado/discover.py, tests/py/core/test_discovery.py, tests/py/ado/test_discover.py
may_create:
verify: pnpm test:py -k REQ_STO_012
notes: la propuesta es un valor; solo el almacén escribe, y solo al aceptar (T-STO-416).

### T-STO-415 — Descubrimiento de Jira (E4-15)

status: todo
type: feature
refs: REQ-STO-013
depends_on: T-STO-413
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_jira/src/adopm_jira/discover.py, tests/py/jira/test_discover.py
may_create:
verify: pnpm test:py -k REQ_STO_013

### T-STO-416 — Rutas de alta (E4-16)

status: todo
type: feature
refs: REQ-STO-014
depends_on: T-STO-414, T-STO-415
risk: medium
files: packages/adopm_api/src/adopm_api/onboarding_routes.py, packages/adopm_api/src/adopm_api/app.py, docs/api/openapi.json, apps/web/src/app/api-client/, tests/py/api/test_onboarding_routes.py
may_create:
verify: pnpm test:py -k REQ_STO_014
notes: fichero compartido con otras épicas (app.py, openapi.json); coordinar. Regenerar el cliente (REQ-API-012).

### T-STO-417 — Pantalla de alta de proyecto (E4-17)

status: todo
type: feature
refs: REQ-STO-015
depends_on: T-STO-416
risk: medium
files: apps/web/src/portfolio/application/ports.ts, apps/web/src/portfolio/ui/OnboardingPage.tsx, apps/web/src/portfolio/infrastructure/, apps/web/src/app/, docs/status/mapa.json, apps/web/src/portfolio/ui/OnboardingPage.test.tsx
may_create:
verify: pnpm test:req REQ-STO-015
notes: texto de pantalla en español; recorrido de extremo a extremo con el simulador (la estructura de pruebas del frontal sigue F2/E2). Ficheros compartidos.

### T-STO-418 — Resumen por proyecto (E4-18)

status: todo
type: feature
refs: REQ-STO-016
depends_on: T-STO-412
risk: low
files: packages/adopm_api/src/adopm_api/projects_routes.py, docs/api/openapi.json, apps/web/src/app/api-client/, tests/py/api/test_summary_route.py
may_create:
verify: pnpm test:py -k REQ_STO_016

### T-STO-419 — Inicio con datos leídos (E4-19, reducida)

status: todo
type: feature
refs: REQ-STO-016
depends_on: T-STO-418
risk: low
files: apps/web/src/portfolio/infrastructure/, apps/web/src/portfolio/ui/, apps/web/src/portfolio/ui/HomePage.test.tsx
may_create:
verify: pnpm test:req REQ-STO-016

### T-STO-420 — Informe de la épica y humo del descubrimiento (E4-20)

status: todo
type: feature
refs: REQ-STO-017
depends_on: T-STO-417, T-STO-419
risk: low
files: docs/acceptance/E4.md, scripts/smoke_discover.sh, package.json, docs/status/validaciones.json
may_create:
verify: pnpm check
notes: avisa de V-03; el descubrimiento real es H-07 (Alfred), nunca de un agente. `package.json` es protegido: requiere aprobación expresa.
