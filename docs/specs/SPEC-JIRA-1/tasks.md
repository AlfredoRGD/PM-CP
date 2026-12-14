---
spec: SPEC-JIRA-1
plan_approved: false
generated_at: 2026-12-14
---

# Tasks — Enlace con Jira (E7)

Borrador: spec sin aprobar (G0 falla). Tareas con `blocked_by: analisis-sdk-mcp` esperan el análisis del repositorio `APS-Framework/sdk-mcp-server`. Dependencias E4/E5 por ID del backlog (SPEC-STORE-1, SPEC-WRITE-1 en redacción). Cada tarea ≤ 300 líneas y ≤ 12 ficheros.

### T-JIR-101 — Modelo de enlace (E7-01)

status: todo
type: feature
refs: REQ-JIR-003
depends_on: 
risk: low
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, schemas/examples/
may_create:
verify: pnpm test:py -k REQ_JIR_003

### T-JIR-102 — Normalización y puntuación de títulos (E7-02, E7-03)

status: todo
type: feature
refs: REQ-JIR-004
depends_on: T-JIR-101
risk: low
blocked_by: analisis-sdk-mcp
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/
may_create:
verify: pnpm test:py -k REQ_JIR_004
notes: Pruebas por propiedades (hypothesis, ya previsto en E0-07).

### T-JIR-103 — Señales adicionales (E7-04)

status: todo
type: feature
refs: REQ-JIR-005
depends_on: T-JIR-102
risk: low
blocked_by: analisis-sdk-mcp
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/
may_create:
verify: pnpm test:py -k REQ_JIR_005

### T-JIR-104 — Umbrales y lista corta (E7-05)

status: todo
type: feature
refs: REQ-JIR-006
depends_on: T-JIR-103
risk: medium
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, tools/sim/scenarios/
may_create:
verify: pnpm test:py -k REQ_JIR_006
notes: Umbrales provisionales (§9.3).

### T-JIR-105 — Adjudicación opcional con adaptador nulo (E7-06)

status: todo
type: feature
refs: REQ-JIR-007
depends_on: T-JIR-104
risk: low
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/
may_create:
verify: pnpm test:py -k REQ_JIR_007

### T-JIR-106 — Confirmar parejas y plan de hipervínculos (E7-07)

status: todo
type: feature
refs: REQ-JIR-008, REQ-JIR-021
depends_on: T-JIR-101, T-JIR-105, E5-03 (SPEC-WRITE-1), E4-03 (SPEC-STORE-1)
risk: medium
blocked_by: analisis-sdk-mcp
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, tests/py/test_jira_read_only.py
may_create:
verify: pnpm test:py -k REQ_JIR_008
notes: Escritura solo por PlanRequest.

### T-JIR-107 — Rutas de enlaces: propuestas, confirmar, marcar interno (E7-08)

status: todo
type: feature
refs: REQ-JIR-008
depends_on: T-JIR-106
risk: medium
files: packages/adopm_api/src/adopm_api/, docs/api/openapi.json, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_JIR_008

### T-JIR-108 — Conectar la pantalla de igualación (E7-09, E7-10)

status: todo
type: feature
refs: REQ-JIR-020
depends_on: T-JIR-107, SPEC-API-2
risk: medium
files: apps/web/src/jira-link/, apps/web/src/app/api-client/, package.json
may_create:
verify: pnpm test:req REQ-JIR-020
notes: Protegido: package.json solo si cambia el script del cliente.

### T-JIR-109 — Diccionario: modelo y traducción en Python (E7-11, E7-12)

status: todo
type: feature
refs: REQ-JIR-009
depends_on: 
risk: low
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, docs/golden/
may_create:
verify: pnpm test:py -k REQ_JIR_009
notes: Compara con docs/golden/state-comparison.json.

### T-JIR-110 — Estados sin clasificar frente a lo leído (E7-13)

status: todo
type: feature
refs: REQ-JIR-010
depends_on: T-JIR-109, E4-15 (SPEC-STORE-1/lectores)
risk: medium
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, packages/adopm_jira/
may_create:
verify: pnpm test:py -k REQ_JIR_010

### T-JIR-111 — Rutas del diccionario (E7-14)

status: todo
type: feature
refs: REQ-JIR-011
depends_on: T-JIR-110, E4-03
risk: medium
files: packages/adopm_api/src/adopm_api/, docs/api/openapi.json, tests/py/api/
may_create:
verify: pnpm test:py -k REQ_JIR_011
notes: Guardar hace commit (SPEC-STORE-1).

### T-JIR-112 — Conectar la pantalla del diccionario (E7-15)

status: todo
type: feature
refs: REQ-JIR-020
depends_on: T-JIR-111
risk: low
files: apps/web/src/jira-link/, apps/web/src/app/api-client/
may_create:
verify: pnpm test:req REQ-JIR-020

### T-JIR-113 — Homologación: conversores (E7-16)

status: todo
type: feature
refs: REQ-JIR-012
depends_on: 
risk: low
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/
may_create:
verify: pnpm test:py -k REQ_JIR_012

### T-JIR-114 — Homologación: tablas de valores (E7-17)

status: todo
type: feature
refs: REQ-JIR-013
depends_on: T-JIR-113
risk: low
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/
may_create:
verify: pnpm test:py -k REQ_JIR_013

### T-JIR-115 — Campos sin homologar (E7-18)

status: todo
type: feature
refs: REQ-JIR-014
depends_on: T-JIR-113, E4-15
risk: medium
blocked_by: analisis-sdk-mcp
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, packages/adopm_jira/
may_create:
verify: pnpm test:py -k REQ_JIR_014

### T-JIR-116 — Rutas y pantalla de homologación (E7-19, E7-20)

status: todo
type: feature
refs: REQ-JIR-014, REQ-JIR-020
depends_on: T-JIR-114, T-JIR-115
risk: medium
files: packages/adopm_api/src/adopm_api/, docs/api/openapi.json, tests/py/api/, apps/web/src/jira-link/, apps/web/src/app/api-client/
may_create:
verify: pnpm test:py -k REQ_JIR_014 && pnpm test:req REQ-JIR-020
notes: Si supera 300 líneas, partir en ruta y pantalla.

### T-JIR-117 — Coherencia de estados (E7-21)

status: todo
type: feature
refs: REQ-JIR-015
depends_on: T-JIR-109, T-JIR-106
risk: medium
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/
may_create:
verify: pnpm test:py -k REQ_JIR_015

### T-JIR-118 — Coherencia de campos (E7-22)

status: todo
type: feature
refs: REQ-JIR-016
depends_on: T-JIR-114, T-JIR-106
risk: medium
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/
may_create:
verify: pnpm test:py -k REQ_JIR_016

### T-JIR-119 — Pendientes de Jira con cierre automático (E7-23)

status: todo
type: feature
refs: REQ-JIR-017
depends_on: T-JIR-117, E4-03
risk: medium
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, schemas/pending.schema.json
may_create:
verify: pnpm test:py -k REQ_JIR_017
notes: Esquema existente; no cambiarlo salvo aprobación.

### T-JIR-120 — Rutas y pantalla de coherencia (E7-24, E7-25)

status: todo
type: feature
refs: REQ-JIR-015, REQ-JIR-016, REQ-JIR-020
depends_on: T-JIR-118, T-JIR-119
risk: medium
files: packages/adopm_api/src/adopm_api/, docs/api/openapi.json, tests/py/api/, apps/web/src/jira-link/, apps/web/src/app/api-client/
may_create:
verify: pnpm test:py -k REQ_JIR_015 && pnpm test:req REQ-JIR-020
notes: Dividir si >300 líneas.

### T-JIR-121 — Salud de enlaces (E7-26)

status: todo
type: feature
refs: REQ-JIR-018
depends_on: T-JIR-101
risk: low
blocked_by: analisis-sdk-mcp
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, packages/adopm_ado/
may_create:
verify: pnpm test:py -k REQ_JIR_018
notes: Tres enlaces rotos sembrados en el simulador.

### T-JIR-122 — Prioridad de Jira al conformar (E7-27)

status: todo
type: feature
refs: REQ-JIR-019
depends_on: T-JIR-114, E6-19 (SPEC sprint, aún sin redactar)
risk: medium
files: packages/adopm_core/src/adopm_core/jira_link/, tests/py/jira_link/, packages/adopm_core/src/adopm_core/
may_create:
verify: pnpm test:py -k REQ_JIR_019
notes: Toca el código de E6: coordinar.

### T-JIR-123 — Contenido real del diccionario y la homologación (H-09)

status: todo
type: human
refs: REQ-JIR-009, REQ-JIR-013
depends_on: T-JIR-112, T-JIR-116
risk: high
files: (ninguno: acción humana)
may_create:
verify: n/a
notes: HALT credentials/humano: lo aporta Alfred en la UI. Excluida de ejecuciones desatendidas (HARNESS §10). Ningún agente usa tablero real.

### T-JIR-124 — Informe de la épica y aviso V-06 (E7-28)

status: todo
type: feature
refs: REQ-JIR-020
depends_on: T-JIR-108, T-JIR-112, T-JIR-116, T-JIR-120, T-JIR-121, T-JIR-122
risk: low
files: docs/acceptance/E7.md, docs/status/mapa.json
may_create:
verify: pnpm test:req REQ-JIR-020
notes: V-06 queda pendiente de Alfred; mapa.json es compartido.
