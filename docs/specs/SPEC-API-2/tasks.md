---
spec: SPEC-API-2
plan_approved: true
generated_at: 2026-12-14
---

# Tasks — API local (E2)

Spec aprobada el 2026-12-14. Los ficheros protegidos fuera de `files:` requieren la aprobación expresa de Alfred (spec §9.5). Tareas con ADR: `type: architecture`.

### T-API-101 — ADR del marco web y esqueleto de la API

status: done
type: architecture
refs: REQ-API-006
depends_on:
risk: medium
files: docs/adr/0008-api-web-framework.md, packages/adopm_api/, pyproject.toml, uv.lock, .importlinter, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_API_006
notes: ADR propuesto; Alfred lo acepta antes de ejecutar (spec §9.1).

### T-API-102 — Sesión de la API: token y rechazo sin sesión

status: done
type: feature
refs: REQ-API-007
depends_on: T-API-101
risk: medium
files: packages/adopm_api/, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_API_007

### T-API-103 — Inicio y cierre de sesión contra el emisor del simulador

status: done
type: feature
refs: REQ-API-008
depends_on: T-API-102
risk: medium
files: packages/adopm_api/, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_API_008

### T-API-104 — Puerto y modelo de proyectos en el núcleo

status: done
type: feature
refs: REQ-API-009
depends_on: T-API-101
risk: low
files: packages/adopm_core/, tests/py/core/
may_create:
verify: pnpm test:py -k REQ_API_009

### T-API-105 — Lector mínimo de Azure DevOps: listar proyectos

status: done
type: feature
refs: REQ-API-009
depends_on: T-API-104
risk: medium
files: packages/adopm_ado/, tests/py/ado/, tools/sim/ado/, tools/sim/seed/, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_API_009
notes: tools/sim/ado/, tools/sim/seed/ and tests/py/sim/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb9oEy14M7urQsydVFHXvBrB, "Sí, ampliar files").

### T-API-106 — Ruta de proyectos

status: done
type: feature
refs: REQ-API-009
depends_on: T-API-103, T-API-105
risk: low
files: packages/adopm_api/, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_API_009

### T-API-107 — Operaciones reservadas «no implementado»

status: done
type: feature
refs: REQ-API-010
depends_on: T-API-106
risk: low
files: packages/adopm_api/, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_API_010

### T-API-108 — Esquemas de respuesta en el contrato y validación

status: done
type: feature
refs: REQ-API-011
depends_on: T-API-106
risk: medium
files: docs/api/openapi.json, tests/py/api/, apps/web/src/app/
may_create:
verify: pnpm test:py -k REQ_API_011

### T-API-109 — Cliente generado y comprobación de deriva

status: done
type: feature
refs: REQ-API-012
depends_on: T-API-108
risk: medium
files: apps/web/src/app/api-client/, package.json, scripts/
may_create:
verify: pnpm test:req REQ-API-012

### T-API-110 — Adaptador HTTP del frontal: errores y reintento

status: done
type: feature
refs: REQ-API-013
depends_on: T-API-109, T-API-107
risk: medium
files: apps/web/src/app/, apps/web/src/access/infrastructure/, apps/web/src/portfolio/infrastructure/
may_create:
verify: pnpm test:req REQ-API-013
notes: files: widened by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb4EDkyJuxVNbVYaF4EbEfMa, "Sí, ampliar") to apps/web/src/shared/infrastructure/http.ts, apps/web/src/shared/ui/AppMode.tsx, apps/web/src/main.tsx, apps/web/vite.config.ts, apps/web/e2e/, apps/web/playwright*.ts, scripts/, package.json for T-API-110 to 112.

### T-API-111 — Modo demo-API: un comando y aviso visible

status: done
type: feature
refs: REQ-API-014
depends_on: T-API-110
risk: medium
files: package.json, scripts/, tests/
may_create:
verify: pnpm test:req REQ-API-014
notes: packages/adopm_api/, packages/adopm_ado/, tests/py/api/ and apps/web/src/app/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb8Fyze3aWNUvSNfWzMxXQjm, "Confirmar"): per-session read token kept in memory.

### T-API-112 — Evidencia y accesibilidad contra la API

status: done
type: feature
refs: REQ-API-015
depends_on: T-API-111
risk: low
files: apps/web/e2e/, docs/evidence/, scripts/
may_create:
verify: pnpm test:req REQ-API-015
notes: el verify real es `pnpm smoke:api` (Playwright, `*.api.e2e.ts`); `pnpm test:req` solo ejecuta Vitest. Las imágenes de docs/evidence/api/ no se versionan (docs/evidence/.gitignore).

### T-API-113 — Informe de la épica

status: done
type: docs
refs: REQ-API-015
depends_on: T-API-112
risk: low
files: docs/acceptance/E2.md, CURRENT_STATE.md
may_create:
verify: scripts/gate_spec_lint.sh
