---
spec: SPEC-AUTH-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Autenticación y conexiones (E3)

Borrador: no ejecutable hasta `status: approved` con `approved_by`. Los ficheros protegidos (`pyproject.toml`, `uv.lock`, `.importlinter`) requieren aprobación expresa de Alfred. Cada tarea ≤ 300 líneas de diff. `blocked_by: analisis-sdk-mcp` = solape hipotético (spec §11). H-xx = acción humana con credenciales reales; el agente no la ejecuta.

### T-AUT-101 — ADR de dependencias y esqueleto del paquete de autenticación

status: done
type: architecture
adr: ADR-0009
refs: REQ-AUT-001
depends_on: SPEC-API-2
risk: medium
files: docs/adr/0009-auth-dependencies.md, packages/adopm_auth/, packages/adopm_core/src/adopm_core/credentials.py, pyproject.toml, uv.lock, .importlinter, tests/py/auth/
may_create: packages/adopm_auth/pyproject.toml
verify: pnpm test:py -k REQ_AUT_001
notes: ADR propuesto; Alfred lo acepta antes de continuar. blocked_by: analisis-sdk-mcp

### T-AUT-102 — Proveedor demo y selección por configuración

status: done
type: feature
refs: REQ-AUT-001
depends_on: T-AUT-101
risk: medium
files: packages/adopm_auth/, packages/adopm_api/src/adopm_api/session_routes.py, tests/py/auth/, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_AUT_001

### T-AUT-103 — Caché de tokens cifrada y cliente de Entra por directorio

status: done
type: feature
refs: REQ-AUT-002, REQ-AUT-003
depends_on: T-AUT-101
risk: medium
files: packages/adopm_auth/, tests/py/auth/
may_create:
verify: pnpm test:py -k "REQ_AUT_002 or REQ_AUT_003"
notes: fusiona E3-02 y E3-03. blocked_by: analisis-sdk-mcp

### T-AUT-104 — Flujo silencioso, luego interactivo, con tiempo y cancelación

status: done
type: feature
refs: REQ-AUT-004
depends_on: T-AUT-103
risk: medium
files: packages/adopm_auth/, tests/py/auth/
may_create:
verify: pnpm test:py -k REQ_AUT_004
notes: doble de MSAL. blocked_by: analisis-sdk-mcp

### T-AUT-105 — Token de escritura ligado a un plan

status: todo
type: feature
refs: REQ-AUT-005
depends_on: T-AUT-104
risk: high
files: packages/adopm_auth/, tests/py/auth/
may_create:
verify: pnpm test:py -k REQ_AUT_005
notes: risk high (Art. VI): excluida de ejecución desatendida (HARNESS §10); la ejecuta Alfred o se rebaja con su aprobación.

### T-AUT-106 — Credencial de Jira en llavero y PAT de reserva

status: done
type: feature
refs: REQ-AUT-006, REQ-AUT-007
depends_on: T-AUT-102
risk: medium
files: packages/adopm_auth/, tests/py/auth/
may_create:
verify: pnpm test:py -k "REQ_AUT_006 or REQ_AUT_007"
notes: fusiona E3-06 y E3-07; llavero en memoria en pruebas. blocked_by: analisis-sdk-mcp

### T-AUT-107 — Cierre de sesión sin token recuperable

status: done
type: feature
refs: REQ-AUT-010
depends_on: T-AUT-104
risk: medium
files: packages/adopm_auth/, packages/adopm_api/src/adopm_api/session_routes.py, tests/py/auth/, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_AUT_010

### T-AUT-108 — Comprobación de conexiones y exigencia previa

status: done
type: feature
refs: REQ-AUT-008, REQ-AUT-009
depends_on: T-AUT-104, T-AUT-106
risk: medium
files: packages/adopm_auth/, tests/py/auth/
may_create: tests/py/auth/test_check.py
verify: pnpm test:py -k "REQ_AUT_008 or REQ_AUT_009"
notes: fusiona E3-08 y E3-09; fallos forzados del simulador. blocked_by: analisis-sdk-mcp

### T-AUT-109 — Órdenes `adopm auth status|login|logout`

status: done
type: architecture
adr: ADR-0009
refs: REQ-AUT-011
depends_on: T-AUT-107, T-AUT-108
risk: low
files: packages/adopm_auth/, pyproject.toml, tests/py/auth/
may_create: packages/adopm_auth/src/adopm_auth/cli.py
verify: pnpm test:py -k REQ_AUT_011
notes: toca pyproject.toml (script de entrada); protegido, requiere aprobación.

### T-AUT-110 — Rutas `access.list`, `access.check` y configuración

status: done
type: feature
refs: REQ-AUT-012, REQ-AUT-013
depends_on: T-AUT-108
risk: medium
files: packages/adopm_api/, docs/api/openapi.json, schemas/, apps/web/src/app/api-client/, tests/py/api/
may_create: schemas/connections-config.schema.json
verify: pnpm test:py -k "REQ_AUT_012 or REQ_AUT_013" && pnpm check
notes: ficheros compartidos con otras épicas; guardar token por llavero sin pasar por disco ni log.

### T-AUT-111 — Rutas `access.saveJiraToken` y `access.saveEntraIds`

status: done
type: feature
refs: REQ-AUT-013
depends_on: T-AUT-110
risk: medium
files: packages/adopm_api/, docs/api/openapi.json, apps/web/src/app/api-client/, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_AUT_013 && pnpm check

### T-AUT-112 — Pantalla de conexiones contra la API

status: todo
type: feature
refs: REQ-AUT-012
depends_on: T-AUT-110
risk: low
files: apps/web/src/access/infrastructure/httpAccess.ts, apps/web/src/access/ui/ConnectionsPage.tsx, apps/web/src/access/ui/, apps/web/src/app/
may_create: apps/web/src/access/ui/ConnectionsPage.api.test.tsx
verify: pnpm test:req REQ-AUT-012
notes: sustituye E3-13 (la pantalla ya existe).

### T-AUT-113 — Asistentes de Entra y Jira contra la API

status: todo
type: feature
refs: REQ-AUT-013
depends_on: T-AUT-111, T-AUT-112
risk: medium
files: apps/web/src/access/infrastructure/httpAccess.ts, apps/web/src/access/ui/ConnectionSetup.tsx, apps/web/src/app/
may_create:
verify: pnpm test:req REQ-AUT-013
notes: sustituye E3-14 y E3-15; REQ-ACC-001 sigue vigente.

### T-AUT-114 — Inicio de sesión real en la interfaz y caducidad en línea

status: todo
type: feature
refs: REQ-AUT-014, REQ-AUT-015
depends_on: T-AUT-104, T-AUT-112
risk: medium
files: apps/web/src/access/ui/LoginPage.tsx, apps/web/src/access/ui/SessionExpiredDialog.tsx, apps/web/src/access/infrastructure/httpAccess.ts, packages/adopm_api/src/adopm_api/session_routes.py, tests/py/api/
may_create:
verify: pnpm test:req REQ-AUT-014 && pnpm test:req REQ-AUT-015
notes: dobles de éxito, cancelación y tiempo agotado; el inicio real es H-05/H-06 (HALT credentials si se intenta con agente).

### T-AUT-115 — Informe de la épica y guion de humo

status: todo
type: docs
refs: REQ-AUT-016
depends_on: T-AUT-109, T-AUT-113, T-AUT-114
risk: low
files: docs/acceptance/E3.md, docs/status/mapa.json, package.json, scripts/
may_create: scripts/smoke-auth.sh
verify: pnpm test:req REQ-AUT-016
notes: fusiona E3-18; humo guiado para V-02, H-05 y H-06; mapa.json y package.json compartidos. El agente no ejecuta pasos con credenciales reales.
