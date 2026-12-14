---
spec: SPEC-SIM-1
plan_approved: true
generated_at: 2026-12-14
---

# Tasks — Simulador (E1)

Spec aprobada el 2026-12-14. Los ficheros protegidos (`pyproject.toml`, `.importlinter`, `package.json`) fuera de la lista de `files:` de tareas aprobadas requieren la aprobación expresa de Alfred (spec §9.2).

### T-SIM-001 — Base común: servidor, middleware, semilla y salud

status: done
type: feature
refs: REQ-SIM-001
depends_on:
risk: low
files: tools/sim/common.py, tools/sim/ado/app.py, tools/sim/seed/, pyproject.toml, .importlinter, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_001

### T-SIM-002 — Metadatos de Azure DevOps

status: done
type: feature
refs: REQ-SIM-002
depends_on: T-SIM-001
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_002
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:").

### T-SIM-003 — Consultas (subconjunto WIQL)

status: done
type: feature
refs: REQ-SIM-003
depends_on: T-SIM-001
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_003
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:").

### T-SIM-004 — Lectura por lotes e historial

status: done
type: feature
refs: REQ-SIM-004
depends_on: T-SIM-001
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_004
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:").

### T-SIM-005 — Actualización con JSON Patch y revisión

status: done
type: feature
refs: REQ-SIM-005
depends_on: T-SIM-004
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_005
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:").

### T-SIM-006 — Validación sin guardar y reglas de transición

status: done
type: feature
refs: REQ-SIM-006
depends_on: T-SIM-005
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_006
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:"). tools/sim/common.py added to files: for the `query` field only, by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbAmKtVccUc1SRe2ZbxvPSq3, "Sí, solo en T-SIM-006").

### T-SIM-007 — Creación y relaciones

status: done
type: feature
refs: REQ-SIM-007
depends_on: T-SIM-005
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_007
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:").

### T-SIM-008 — Iteraciones y capacidad

status: done
type: feature
refs: REQ-SIM-008
depends_on: T-SIM-001
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_008
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:").

### T-SIM-009 — Pull requests

status: done
type: feature
refs: REQ-SIM-009
depends_on: T-SIM-001
risk: low
files: tools/sim/ado/, tests/py/sim/, tools/sim/seed/
may_create:
verify: pnpm test:py -k REQ_SIM_009
notes: tools/sim/seed/ added to files: by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9Lb281YfBswNgMrURCd8dih2c, "Sí, añadir seed a files:").

### T-SIM-010 — Límite de peticiones y fallos provocados

status: done
type: feature
refs: REQ-SIM-010, REQ-SIM-011
depends_on: T-SIM-001
risk: low
files: tools/sim/common.py, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_010

### T-SIM-011 — Servidor Jira: base, búsqueda e incidencias

status: done
type: feature
refs: REQ-SIM-012
depends_on: T-SIM-001
risk: low
files: tools/sim/jira/, tools/sim/seed/, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_012

### T-SIM-012 — Metadatos de Jira

status: done
type: feature
refs: REQ-SIM-012
depends_on: T-SIM-011
risk: low
files: tools/sim/jira/, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_012

### T-SIM-013 — Rechazo y recuento de escrituras en Jira

status: done
type: feature
refs: REQ-SIM-013
depends_on: T-SIM-011
risk: low
files: tools/sim/jira/, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_013

### T-SIM-014 — Emisor de tokens de lectura y escritura

status: done
type: feature
refs: REQ-SIM-014
depends_on: T-SIM-005
risk: low
files: tools/sim/tokens/, tools/sim/common.py, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_014
notes: tools/sim/ado/app.py added to files: (token wiring), by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbWtS5ZNWL48cgco4wSiaCKA, "Sí, aceptar y registrar").

### T-SIM-015 — Escenarios con nombre

status: done
type: feature
refs: REQ-SIM-015
depends_on: T-SIM-003, T-SIM-011
risk: low
files: tools/sim/scenarios/, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_015
notes: tools/sim/seed/**init**.py and tools/sim/jira/app.py added to files: (optional seed override), by Alfred (decision card cmsg_01HU1tDAaYatWy1GX5HZC9LbWtS5ZNWL48cgco4wSiaCKA, "Sí, aceptar y registrar").

### T-SIM-016 — Arranque conjunto (pnpm sim)

status: done
type: feature
refs: REQ-SIM-016
depends_on: T-SIM-011, T-SIM-014
risk: low
files: tools/sim/**main**.py, package.json, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_016

### T-SIM-017 — Grabación anonimizada

status: done
type: feature
refs: REQ-SIM-017
depends_on: T-SIM-001
risk: low
files: tools/record.py, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_017

### T-SIM-018 — Comprobación de fidelidad (con muestras)

status: done
type: feature
refs: REQ-SIM-018
depends_on: T-SIM-017
risk: low
files: tools/contract_check.py, tests/py/sim/
may_create:
verify: pnpm test:py -k REQ_SIM_018
