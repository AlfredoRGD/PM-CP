---
id: SPEC-SPR-1
title: Sprint — generar, capacidad y conformar contra la API (E6)
status: draft
approved_by:
approved_at:
bounded_context: sprint
risk: medium
controls: []
---

# Sprint — generar, capacidad y conformar contra la API (E6)

## 1. Problem and outcome

Las pantallas de Generar sprint, Capacidad y Conformar existen en modo demo (F1/F2) y las reglas puras están en TypeScript (`apps/web/src/sprint/domain/`), pero nada de ello lee Azure DevOps ni genera planes reales: el puerto `SprintPort` solo lo satisface el adaptador en memoria. Al terminar, para los cuatro proyectos y contra el simulador, la API calcula capacidad (por proyecto y por persona entre proyectos), propone el arrastre o clonado de un sprint y la composición del sprint, y toda modificación sale como `PlanRequest` revisable (Art. VI); las pantallas existentes pasan el mismo contrato con el adaptador HTTP. Jira no interviene (solo la prioridad homologada llega en E7-27).

Origen: backlog E6-01 a E6-24 (`docs/backlog/plan-original-215.md`, sección E6). Ya cubierto por F1/F2/E2 y por tanto **descartado o fusionado**:

- E6-07, E6-08, E6-09 (formulario, vista previa y recorrido de Generar sprint): pantallas hechas en F1/F2 (UI-020/021, `GenerateSprintPage.tsx`) → se fusionan en T-SPR-116 «conectar y pasar el contrato».
- E6-16, E6-17, E6-23 (pantallas de capacidad y conformar): hechas (UI-022, SPR-001/002, `CapacityPage.tsx`, `ComposeSprintPage.tsx`) → fusionadas en T-SPR-106 y T-SPR-124.
- E6-12 y E6-13 se fusionan (T-SPR-103); E6-19 y E6-20 se parten distinto (T-SPR-120/121).
- Las rutas ya están reservadas como «no implementado» en E2 (API-010): `sprint.sprints`, `sprint.rolloverPreview`, `sprint.capacity`, `sprint.composeInput` (`docs/api/openapi.json`); se implementan, no se crean.

## 2. Actors

| Actor     | Role                                                                                |
| --------- | ----------------------------------------------------------------------------------- |
| Alfred    | Aprueba esta spec; valida la demo (V-05); revisa y aplica los planes; no lee código |
| Consola   | Cliente de la API local; pantallas existentes                                       |
| Simulador | Fuente de datos ficticios y escenarios «sprint a medias» y «capacidad excedida»     |
| Agente    | Implementa; no usa credenciales ni tablero real (Art. VIII)                         |

## 3. Glossary delta

Se reutilizan Capacidad, Margen, Conformar sprint (glosario). Propuestos:

| Term                | Definition                                                                                 | Context |
| ------------------- | ------------------------------------------------------------------------------------------ | ------- |
| Arrastre            | Mover a la iteración siguiente los ítems abiertos de una iteración, con sus hijas abiertas | sprint  |
| Clonado             | Crear en la iteración nueva copias de ítems de otra, con asignado y relaciones             | sprint  |
| Excepción           | Identificador de ítem excluido del arrastre por decisión del usuario                       | sprint  |
| Trabajo sin estimar | Ítem de la iteración sin horas restantes                                                   | sprint  |
| Capacidad cruzada   | Capacidad de una persona sumada entre proyectos, contada una sola vez                      | sprint  |

## 4. Requirements (EARS)

SPR-001/002 ya existen (SPEC-UI-1) y no se redefinen; aquí se continúa desde 003.

| ID          | Requirement                                                                                                                                                                                                     |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-SPR-003 | The core shall compute a person's capacity as working days minus personal and team days off, times hours per day, never below zero; its results shall equal the golden cases in `docs/golden/capacity.json`.    |
| REQ-SPR-004 | When capacity is requested, the system shall read each person's capacity and days off for the iteration from Azure DevOps.                                                                                      |
| REQ-SPR-005 | The system shall sum remaining work per person and iteration, and count exactly the iteration's items with no hours.                                                                                            |
| REQ-SPR-006 | Where a person belongs to more than one project, the cross-project view shall add their capacity once, resolving identity through the people table.                                                             |
| REQ-SPR-007 | The API shall serve capacity per project (`sprint.capacity`) and per person across projects, with schemas in the contract document.                                                                             |
| REQ-SPR-008 | While connected to the API, the capacity screens shall show the API's figures with the unestimated warning, and on error shall show retry with no example data.                                                 |
| REQ-SPR-009 | When the user edits days off, the system shall produce a `set_capacity` plan and shall not write until the plan is applied.                                                                                     |
| REQ-SPR-010 | When a rollover is requested, the system shall select the iteration's items whose state is in the given list of states.                                                                                         |
| REQ-SPR-011 | The rollover shall include the open children of selected parents and exclude every identifier listed as an exception.                                                                                           |
| REQ-SPR-012 | When a rollover is computed, the system shall produce a plan of iteration-change steps, each with the item's revision and previous value, identical for identical input.                                        |
| REQ-SPR-013 | When a clone is requested, the system shall produce `create_item` steps carrying the assignee and `add_relation` steps for the original relations.                                                              |
| REQ-SPR-014 | If the target iteration does not exist, then the plan shall begin with a `create_iteration` step before any move or clone step.                                                                                 |
| REQ-SPR-015 | The preview served by the API shall equal, per item type, the moves and stays of the plan computed from the same input.                                                                                         |
| REQ-SPR-016 | While connected to the API, the generate-sprint screen shall use the API preview and open the computed plan in the plans screen; Jira shall not be touched.                                                     |
| REQ-SPR-017 | The system shall order composition candidates by backlog order and give each a cumulative total of hours.                                                                                                       |
| REQ-SPR-018 | The system shall place the cut line where cumulative hours exceed free team capacity, and flag per person whose assigned hours exceed their own capacity, so that a sprint can fit in total and not per person. |
| REQ-SPR-019 | When the user confirms a composition, the system shall produce iteration-change steps only for the selected items, never including internal items unless the user selected them.                                |
| REQ-SPR-020 | The API shall serve the composition input and a recomputed preview when items are toggled (`sprint.composeInput`, compose preview), equal to the plan's content.                                                |
| REQ-SPR-021 | While connected to the API, the compose screen shall recalculate the margin on toggling and pass the sprint contract, with retry on error and no example data.                                                  |
| REQ-SPR-022 | The epic report shall list the differences with the prototype and the checks run, and the V-05 validation shall be requested only once the report validates.                                                    |

## 5. Acceptance criteria

### REQ-SPR-003

- Given golden cases, When computed, Then results equal; Given days off above working days, Then capacity is 0 (property test: never negative, monotone in days off).

### REQ-SPR-004

- Given the simulator seed, Then capacity and days off equal the seed's (`tools/sim` capacity routes).

### REQ-SPR-005

- Given scenario «capacidad excedida», Then assigned sums per person equal the seed's and the unestimated count is exact.

### REQ-SPR-006

- Given a person in two projects, Then the cross view shows one row with the sum; Given an unmapped person, Then a visible "sin identificar" row, never a silent merge.

### REQ-SPR-007

- Given the API and simulator, Then both routes answer and validate against their schemas.

### REQ-SPR-008

- Given the API stopped, Then the screen shows error and retry and no example figures.

### REQ-SPR-009

- Given edited days off, Then the plan has `set_capacity` steps; applied and undone in the simulator, capacity returns to the initial values.

### REQ-SPR-010

### REQ-SPR-011

- Given scenario «sprint a medias» and states [Active, To Do], Then exactly those items are selected. Given an exception id and a parent with open and closed children, Then open children are included and the exception is not.

### REQ-SPR-012

### REQ-SPR-013

### REQ-SPR-014

- Reference plans are stable (same input, same plan); a clone step carries the assignee; a missing target iteration yields a `create_iteration` first step, and applying in the simulator leaves the iteration with the items.

### REQ-SPR-015

### REQ-SPR-016

- Preview equals the plan's moves/stays per type; the screen opens the plan; no Jira call occurs.

### REQ-SPR-017

### REQ-SPR-018

### REQ-SPR-019

- Given priorities, Then order and cumulative are as the golden `docs/golden/compose.json`; a sprint that fits in total and not for one person flags that person; internal items are never auto-selected.

### REQ-SPR-020

### REQ-SPR-021

### REQ-SPR-022

- Toggling an item changes the margin by its hours; the sprint contract (`SPRINT_CONTRACT`) passes for the HTTP adapter; the validator passes on `docs/acceptance/E6.md`.

## 6. Non-functional requirements

- Rollover preview and capacity for 450 items answer in ≤ 2 s p95 against the simulator.
- Reference plans are byte-stable (sorted steps, no timestamps inside the fingerprinted body).
- Plans respect the 100-item refusal (Art. VI); beyond it the system shall say so, not split silently.

## 7. Out of scope

Jira priority in composition (E7-27, backlog); new-task proposal and estimates (E8: `sprint.parents`, `sprint.proposeTasks`); delivery (E9); applying plans (E5: this spec only builds them); write against a real board (H-xx, Art. VIII).

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. Ruta de vista previa: el plan original dice `/sprints/preview` y `/compose/preview`; el contrato actual tiene `GET /sprint/{project}/rollover-preview` y `/compose-input`. Propuesto: conservar las rutas del contrato y añadir solo `/sprint/{project}/compose-preview`.
2. Tabla de personas (REQ-SPR-006): su esquema y almacén pertenecen a E4/E0 (SPEC-STORE-1); si no existe, T-SPR-104 se bloquea. Propuesto: depender de E4-01..03 y no crear esquema aquí.
3. Definición de horas acumuladas de Conformar (pendiente en `CURRENT_STATE.md`, `docs/acceptance/F1.md`): propuesto, horas restantes del ítem (no completadas) salvo decisión de Alfred.
4. Clonado: ¿qué relaciones se copian (padre/hija/relacionada)? Propuesto: padre e hijas, no «relacionada con» salvo delivery.
5. Mapeo del nombre de proyecto de la consola (`cs-level`, …) a los proyectos del simulador: propuesto, resolver por alias exacto (E4-04).
6. Orden de backlog (REQ-SPR-017): ¿campo `StackRank` del simulador? Si el simulador no lo expone, ampliarlo es trabajo de SPEC-SIM (HALT scope).

## 10. Solape con APS-Framework/sdk-mcp-server

No podemos leer ese repositorio todavía; todo lo siguiente es **hipótesis**. Un servidor MCP con ese nombre podría ya ofrecer: lectura de capacidad y días libres de Azure DevOps (T-SPR-102), consultas WQL de iteración (T-SPR-110), lectura de ítems y relaciones (T-SPR-103, 110-111), creación de iteraciones o cambios de iteración (T-SPR-112-114, pero nuestra regla exige pasar por `PlanRequest`, así que como mucho se reutilizaría el transporte). Probable solape: 102, 103, 110, 111. Improbable: cálculo puro, plan, conformar, pantallas. Las tareas con solape plausible llevan `blocked_by: analisis-sdk-mcp`. Cualquier reutilización exigiría ADR (dependencia nueva) y no puede saltarse el carril de escritura ni dar escritura a Jira.

## 11. Ficheros compartidos

Tocados probablemente por otras épicas (gestionar conflictos con orden de fusión): `pyproject.toml`, `uv.lock`, `.importlinter` (protegido; capas de nuevos módulos), `docs/api/openapi.json` (E4, E5, E7), `apps/web/src/app/api-client/` (generado), composición `apps/web/src/app/` y `packages/adopm_api/src/adopm_api/` (registro de rutas), `docs/status/mapa.json` (solo lectura), `docs/domain/ubiquitous-language.md` (apéndice), `packages/adopm_core/src/adopm_core/__init__.py` y el módulo de pasos de plan de SPEC-WRITE-1.
