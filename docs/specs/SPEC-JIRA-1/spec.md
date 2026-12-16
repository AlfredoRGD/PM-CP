---
id: SPEC-JIRA-1
title: Enlace con Jira en el núcleo y la API (E7)
status: draft
approved_by:
approved_at:
bounded_context: jira-link
risk: medium
controls: []
---

# Enlace con Jira en el núcleo y la API (E7)

## 1. Problem and outcome

Las cuatro pantallas de enlace (igualación, diccionario, homologación, coherencia) existen en la consola solo con datos de ejemplo (F1/F2). Falta el lado Python y la API: proponer parejas con puntuación de texto, guardar las confirmadas, traducir estados por diccionario, detectar estados y campos sin clasificar leídos de los sistemas, detectar diferencias de estado y de campos, y mantener la lista de acciones manuales en Jira. Al terminar, CS Level (única pareja Rambla ↔ ADO) funciona contra la API y el simulador; el contenido real del diccionario y de la homologación lo aporta Alfred (H-09), nunca un agente. Jira sigue siendo solo lectura (Art. VII) y toda escritura en Azure DevOps (hipervínculos, estados, campos) sale como `PlanRequest` (Art. VI).

Origen: backlog E7 (`docs/backlog/plan-original-215.md`, E7-01 a E7-28); termina en V-06 (`docs/status/mapa.json`: `matching`, `stateCoherence`, `stateDictionary`, `fieldMap`).

## 2. Actors

| Actor   | Role                                                                             |
| ------- | -------------------------------------------------------------------------------- |
| Alfred  | Aprueba esta spec; aporta H-09; valida en pantalla V-06                          |
| Consola | Cliente de la API local                                                          |
| Agente  | Implementa con simulador y semilla; sin credenciales ni tablero real (Art. VIII) |

## 3. Glossary delta

Términos existentes reutilizados: Pareja, Candidato, Diccionario de estados, Significado, Sin clasificar, Coherencia, Homologación de campos, Acción manual Jira. Propuestos:

| Term              | Definition                                                                                      | Context   |
| ----------------- | ----------------------------------------------------------------------------------------------- | --------- |
| Enlace            | Relación persistida entre incidencias Jira e ítems ADO: uno a uno, uno a varios, interno o roto | jira-link |
| Enlace interno    | Ítem ADO marcado por el usuario como sin contraparte en Jira                                    | jira-link |
| Enlace roto       | Enlace cuyo ítem ADO o incidencia Jira fue borrado, movido de proyecto o cambió de tipo         | jira-link |
| Lista corta       | Hasta tres candidatos de una propuesta de confianza media                                       | jira-link |
| Pendiente de Jira | Acción manual Jira persistida; se cierra sola cuando ambos lados cuadran                        | jira-link |

## 4. Requirements (EARS)

Continúan JIR-001/002 (SPEC-UI-1). IDs libres verificados: `grep REQ-JIR docs` solo da 001 y 002.

| ID          | Requirement                                                                                                                                                                                   |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-JIR-003 | The link model shall represent one-to-one, one-to-many, internal and broken links, and its persisted form shall validate against `schemas/mapping.schema.json`.                               |
| REQ-JIR-004 | The system shall score the similarity of two titles after normalisation (lowercase, no accents, no stop words) from trigrams and edit distance; the score shall be symmetric and within 0..1. |
| REQ-JIR-005 | Where a pair of items has compatible type, close dates or the same sprint, the system shall add that signal to the score, each signal independently.                                          |
| REQ-JIR-006 | When proposing, the system shall classify each Jira issue as high match, medium match with at most three candidates, or none; it shall never confirm a pair by itself.                        |
| REQ-JIR-007 | Where an adjudication port is configured, the system shall pass it the shortlist; with the null adapter the shortlist shall be returned unchanged and no request shall leave.                 |
| REQ-JIR-008 | When the user confirms pairs, the system shall persist the links and produce a `PlanRequest` of hyperlink relations on the ADO items; nothing is written to Jira or ADO outside the plan.     |
| REQ-JIR-009 | When a state is translated, the system shall use the dictionary of that pair kind; a state repeated on one side of the same dictionary shall be rejected.                                     |
| REQ-JIR-010 | When states read from a system have no meaning in the dictionary, the system shall report them as unclassified with the number of linked items using them.                                    |
| REQ-JIR-011 | When the user saves a dictionary, the API shall validate it against `schemas/dictionary.schema.json` and persist it with a history entry.                                                     |
| REQ-JIR-012 | The field homologation shall support four converters: same, table, format and no-equivalent; a value with no correspondence shall be reported, not guessed.                                   |
| REQ-JIR-013 | The system shall keep value tables for priority, types, people and sprints, and flag every Jira value without a row.                                                                          |
| REQ-JIR-014 | When fields read from a system have no homologation, the system shall report them as unmapped.                                                                                                |
| REQ-JIR-015 | When a confirmed pair's states differ by meaning, the system shall report which side is ahead and offer a plan (ADO behind) or a pending Jira action (Jira behind).                           |
| REQ-JIR-016 | When title, priority or sprint of a pair drift through the homologation, the system shall report the drift and resolve it the same way as REQ-JIR-015.                                        |
| REQ-JIR-017 | The system shall persist pending Jira actions and remove each automatically when the next read shows both sides coherent.                                                                     |
| REQ-JIR-018 | When links are checked, the system shall report items deleted, moved or changed of type as broken links.                                                                                      |
| REQ-JIR-019 | While composing a CS Level sprint, the system shall order candidates by the homologated Jira priority.                                                                                        |
| REQ-JIR-020 | The console, set to the API, shall run the four link screens (matching, dictionary, field map, coherence) through it; on failure it shall show the error with retry and no example data.      |
| REQ-JIR-021 | If any link operation would write to Jira, then the system shall refuse it before any request leaves.                                                                                         |

## 5. Acceptance criteria

### REQ-JIR-003

- Given links of each shape, When serialised, Then the file validates; a link naming a missing item is stored as broken.

### REQ-JIR-004

- Given twenty title pairs, Then scores match the table; by property, score(a,b)=score(b,a) and 0≤score≤1.

### REQ-JIR-005

- Given each signal alone, Then only that signal changes the score.

### REQ-JIR-006

- Given scenario «parejas dudosas» (`tools/sim/scenarios/parejas-dudosas.json`: R-20 against items 20, 21, 22), Then R-20 is medium with three candidates and the reference plan is stable.

### REQ-JIR-007

- Given the null adapter, Then output equals input and no request is made.

### REQ-JIR-008

- Given a confirmation, Then the link persists and the plan validates in the simulator (`validateOnly`).

### REQ-JIR-009

- Given the example dictionary and `docs/golden/state-comparison.json`, Then Python results equal the golden file; a repeated state is rejected.

### REQ-JIR-010

- Given the simulator's extra state, Then it appears as unclassified.

### REQ-JIR-011

- Given a save, Then the API answers 200 and one history entry exists; an invalid dictionary answers 422 and persists nothing.

### REQ-JIR-012

### REQ-JIR-013

### REQ-JIR-014

- Given one case per converter, Then each converts or reports; given the simulator's custom field, Then it appears unmapped.

### REQ-JIR-015

### REQ-JIR-016

- Given sembrados states and drifts, Then the reference plan is exact and Jira-behind cases yield instructions, never a Jira call.

### REQ-JIR-017

- Given a pending whose pair becomes coherent in the simulator, Then the next read drops it.

### REQ-JIR-018

- Given three seeded broken links, Then the report lists exactly those three.

### REQ-JIR-019

- Given the CS Level reference sprint, Then the order follows the homologated priority.

### REQ-JIR-020

- Given the API stopped, Then each screen shows the error and retry, with no example rows.

### REQ-JIR-021

- Given any link operation, Then `tests/py/test_jira_read_only.py` still passes and no write method exists.

## 6. Non-functional requirements

- Local only; simulator tokens only; no outbound network.
- Matching of 500 Jira issues against 500 items shall finish in ≤ 2 s on the test machine (measure first; adjust at approval).
- Coverage of the pure link logic ≥ 90 %.

## 7. Out of scope

Real dictionary and homologation content (H-09). Any real connection (H-05..H-07). Jira writes. Model-backed adjudication beyond the null adapter. Estimation (E8). Delivery (E9).

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. **Dónde vive la lógica**: propuesta `packages/adopm_core/src/adopm_core/jira_link/` (puro) y lectura en `adopm_jira`/`adopm_ado`; rutas en `adopm_api`. Alternativa: paquete nuevo (requiere ADR y `.importlinter`).
2. **Reglas del diccionario**: duplicar en Python las de `apps/web/src/jira-link/domain/` con los casos dorados de `docs/golden/` (ADR-0003), no reescribir. Propuesta por defecto: portar y comparar con el JSON dorado.
3. **Umbrales** (alto/medio) y pesos de señales: propuesta provisional fijada por prueba sobre «parejas dudosas»; Alfred los ajusta en V-06.
4. **Persistencia** de enlaces, diccionario, homologación y pendientes: depende de SPEC-STORE-1 (E4-02/03, no leída aún); propuesta: ficheros validados por los esquemas existentes con commit al guardar.
5. **Solape con `sdk-mcp-server`**: ver sección propia; hasta el análisis, las tareas marcadas quedan bloqueadas.
6. **Tamaño**: 24 tareas, 12 de ellas con fichero compartido.

## Tareas del backlog descartadas o fusionadas

- E7-09 (`PairCard`) y la parte de interfaz de E7-10/15/20/25: ya hechas en F1/F2 (`MatchingPage`, `DictionaryPage`, `FieldMapPage`, `CoherencePage`); quedan solo como «conectar a la API» (T-JIR-108/112/116/120).
- E7-11/12 (modelo y traducción): la lógica TS existe (`dictionary.ts`, JIR-001/002); aquí solo se porta a Python contra el JSON dorado.
- E7-23 usa la lista `manualJira` ya modelada en `schemas/pending.schema.json` (E0-22 hecho).
- E0-20..22 (esquemas) ya existen en `schemas/`.

## Solape con APS-Framework/sdk-mcp-server

No se ha podido leer ese repositorio todavía. Todo lo siguiente es **hipótesis**: un servidor MCP con ese nombre podría ya cubrir (a) lectura de Jira (búsqueda, incidencias, metadatos): afecta a la lectura que E4-09/13/15 aportan, no a E7 directamente; (b) lectura/escritura de elementos de trabajo de Azure DevOps (posible solape con hipervínculos de T-JIR-106, que aquí deben ir por plan); (c) búsqueda por texto o similitud (T-JIR-102..104). Marcadas `blocked_by: analisis-sdk-mcp` las tareas con solape plausible: T-JIR-102, 103, 106, 115, 121. Cualquier uso de un MCP externo debe respetar Art. VII/VIII y es una decisión de arquitectura (ADR).

## Ficheros compartidos

Probables conflictos con otras épicas: `pyproject.toml`, `uv.lock`, `.importlinter` (si el paquete cambia), `docs/api/openapi.json` (todas las rutas nuevas; SPEC-API-2 lo toca), `apps/web/src/jira-link/application/ports.ts` y `jiraLink.contract.ts`, `apps/web/src/app/` (composición, cliente generado `api-client/`), `packages/adopm_api/src/adopm_api/app.py` y `reserved_routes.py` (hay que retirar de reservadas lo implementado), `docs/status/mapa.json`, `docs/domain/ubiquitous-language.md`, `schemas/*.json`. Todos protegidos o compartidos: cada ampliación de `files:` requiere aprobación expresa de Alfred (precedente SPEC-API-2 §9.5).
