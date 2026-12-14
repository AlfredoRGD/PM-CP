---
spec: SPEC-HARD-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Endurecimiento y empaquetado (E10)

Borrador. Las dependencias entre épicas usan IDs del backlog. Ninguna tarea es ejecutable hasta aprobar spec y hasta que sus dependencias estén `done`. Todas tocan como mucho 300 líneas.

### T-HAR-101 — Auditoría de estados de las 13 rutas

status: todo
type: feature
refs: REQ-HAR-001
depends_on: E9-07
risk: low
files: apps/web/src/app/states.test.tsx, apps/web/src/app/routes.tsx, apps/web/src/shared/ui/
may_create: apps/web/src/app/states.test.tsx
verify: pnpm test:req REQ-HAR-001
notes: diff <=300; estados a fijar en Open question 1.

### T-HAR-102 — Bloqueo por inactividad

status: todo
type: feature
refs: REQ-HAR-002
depends_on: E3-17
risk: medium
files: packages/adopm_api/, apps/web/src/access/, apps/web/src/app/, tests/py/api/, apps/web/e2e/
may_create: apps/web/e2e/idle-lock.e2e.ts
verify: pnpm test:py -k REQ_HAR_002 && pnpm test:req REQ-HAR-002
notes: diff <=300; reutiliza la sesión caducada de E3-17.

### T-HAR-103 — Logs con rotación y redacción

status: todo
type: feature
refs: REQ-HAR-003, REQ-HAR-004
depends_on: E4-05
blocked_by: analisis-sdk-mcp
risk: low
files: packages/adopm_api/, tests/py/api/
may_create: tests/py/api/test_logs.py
verify: pnpm test:py -k "REQ_HAR_003 or REQ_HAR_004"
notes: diff <=300.

### T-HAR-104 — Copia y restauración de la carpeta de trabajo

status: todo
type: feature
refs: REQ-HAR-005, REQ-HAR-006
depends_on: E4-03
risk: medium
files: packages/adopm_store/, tests/py/store/, docs/api/openapi.json
may_create: tests/py/store/test_backup.py
verify: pnpm test:py -k "REQ_HAR_005 or REQ_HAR_006"
notes: diff <=300; operación destructiva solo sobre directorio vacío (spec).

### T-HAR-105 — Un solo proceso: la API sirve la interfaz compilada

status: todo
type: feature
refs: REQ-HAR-007
depends_on: T-HAR-101
risk: medium
files: packages/adopm_api/, package.json, scripts/, tests/py/api/
may_create: tests/py/api/test_static.py
verify: pnpm test:py -k REQ_HAR_007
notes: E2-03 y E2-07 ya hechos (SPEC-API-2, F1).

### T-HAR-106 — Lanzador `consola-pm`

status: todo
type: feature
refs: REQ-HAR-008
depends_on: T-HAR-105
blocked_by: analisis-sdk-mcp
risk: medium
files: pyproject.toml, uv.lock, packages/adopm_api/, scripts/, tests/py/api/
may_create: packages/adopm_api/src/adopm_api/launcher.py
verify: pnpm test:py -k REQ_HAR_008
notes: protegidos (`pyproject.toml`, `uv.lock`): aprobación expresa de Alfred. Sin dependencias nuevas (stdlib).

### T-HAR-107 — ADR y binario del núcleo (PyInstaller)

status: todo
type: architecture
refs: REQ-HAR-009
depends_on: T-HAR-106
blocked_by: analisis-sdk-mcp
risk: high
files: docs/adr/, pyproject.toml, uv.lock, scripts/
may_create: docs/adr/0010-packaging-binary-and-desktop.md, scripts/build_core.sh
verify: bash scripts/build_core.sh --check
notes: HALT `architecture` hasta que Alfred acepte el ADR (nueva dependencia). `risk: high` ⇒ fuera de ejecución desatendida. El número de ADR es provisional.

### T-HAR-108 — Envoltorio de escritorio (Tauri)

status: todo
type: architecture
refs: REQ-HAR-010
depends_on: T-HAR-107
risk: high
files: apps/desktop/, scripts/, docs/adr/
may_create: apps/desktop/
verify: bash scripts/desktop_smoke.sh
notes: HALT `architecture` (Rust/Tauri, ADR de T-HAR-107). Probar el cierre sin procesos requiere entorno gráfico: posible acción de Alfred (V-09).

### T-HAR-109 — Guion de firma y notarización (en seco)

status: todo
type: feature
refs: REQ-HAR-011
depends_on: T-HAR-108
risk: high
files: scripts/sign_macos.sh, tests/
may_create: scripts/sign_macos.sh
verify: bash scripts/sign_macos.sh --dry-run
notes: la firma real requiere H-11 (credenciales de Alfred); ningún agente la ejecuta (Art. VIII, HARNESS §9).

### T-HAR-110 — Informe final y resumen de las nueve validaciones

status: todo
type: docs
refs: REQ-HAR-012
depends_on: T-HAR-101, T-HAR-102, T-HAR-103, T-HAR-104, T-HAR-105, T-HAR-106, T-HAR-107, T-HAR-108, T-HAR-109
risk: low
files: docs/acceptance/E10.md, CURRENT_STATE.md
may_create: docs/acceptance/E10.md
verify: scripts/gate_spec_lint.sh
notes: avisar de que V-09 espera a Alfred; si 107-109 están `blocked`, el informe lo declara.
