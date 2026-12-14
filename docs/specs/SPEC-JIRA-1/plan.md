---
spec: SPEC-JIRA-1
status: draft
adrs: []
---

# Plan — Enlace con Jira (E7)

- Pureza (ADR-0006): modelo, normalización, puntuación, diccionario, homologación y coherencia en `adopm_core/jira_link/` sin E/S; lectores en `adopm_jira` (solo lectura, lista blanca de métodos: REQ-JIR-021) y `adopm_ado`; rutas en `adopm_api/jira_link_routes.py`. Pruebas en `tests/py/jira_link/`.
- Reutiliza: esquemas `mapping`, `dictionary`, `fieldmap`, `pending`; casos dorados `docs/golden/state-comparison.json`; escenario `parejas-dudosas`; el simulador (SPEC-SIM-1).
- Operaciones del contrato: hoy `jira-link.matching|linkedPairs|fieldMap|dictionary|saveDictionary`. Nuevas: confirmar/marcar interno, pendientes, salud de enlaces, coherencia de campos, estados/campos sin clasificar. Cada una se añade a `docs/api/openapi.json`, al puerto `JiraLinkPort` y al contrato compartido de adaptadores; se retira de `reserved_routes.py`.
- Escrituras ADO: solo `PlanRequest` (SPEC-WRITE-1: E5-03 `add_relation`, E5-09 constructor). Persistencia de configuración y commit al guardar: SPEC-STORE-1 (E4-03).
- Adjudicación: puerto con adaptador nulo; ninguna dependencia nueva.
- Frontal: ajustar `httpJiraLink.ts` y las páginas existentes; sin datos de ejemplo cuando se usa la API.
- Orden: modelo y puntuación (101–105) → confirmación y rutas (106–108) → diccionario (109–112) → homologación (113–116) → coherencia (117–120) → salud, conformar, informe (121–124).
