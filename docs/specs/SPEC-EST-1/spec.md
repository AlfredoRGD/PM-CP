---
id: SPEC-EST-1
title: Nuevos ítems y estimación (E8)
status: draft
approved_by:
approved_at:
bounded_context: sprint
risk: medium
controls: []
---

# Nuevos ítems y estimación (E8)

## 1. Problem and outcome

La consola ya muestra la pantalla «Nuevos ítems» con datos de ejemplo del navegador y la regla de estimación en TypeScript (F1), pero no hay nada que proponga tareas hijas con horas apoyadas en tareas cerradas reales, ni que convierta una incidencia de Jira en un ítem nuevo enlazado. Al terminar: dado un ítem padre, el núcleo busca tareas cerradas parecidas del mismo proyecto en una ventana de sprints, estima cada tarea con la mediana (y marca «sin apoyo» si hay menos de dos referencias), propone tareas tipo por clase de ítem sin ningún modelo, y expresa la creación como un plan (`create_item` + `add_relation`, con el asignado del padre) que Alfred revisa y aplica por el flujo de cambios. El modelo de lenguaje queda detrás de un puerto con adaptador nulo: ninguna petición sale. Una incidencia de Jira (solo lectura) se convierte, por la homologación, en un ítem nuevo que nace enlazado.

Origen: backlog E8 (`docs/backlog/plan-original-215.md` E8-01 a E8-09; `docs/backlog/BACKLOG.md` «E8: las pantallas existen; cada tarea de pantalla pasa a conectar con la API y pasar el contrato»). Termina en V-07 (`docs/status/validaciones.json`). Depende de E7 (SPEC-JIRA-1, en borrador en paralelo).

## 2. Actors

| Actor     | Role                                                                                                       |
| --------- | ---------------------------------------------------------------------------------------------------------- |
| Alfred    | Aprueba esta spec; revisa el plan de creación y lo aplica; valida la pantalla (V-07); no lee código        |
| Consola   | Cliente de la API local; muestra padre, tareas propuestas, horas editables y total frente al padre         |
| Simulador | Fuente de tareas cerradas y de incidencias de Jira (ficticias); nunca una organización real                |
| Agente    | Implementa las tareas; no usa credenciales reales, tablero real ni claves de modelo (Art. VIII)            |

## 3. Glossary delta

Existentes y reutilizados: Estimación, `MIN_REFERENCES`, Plan, `PlanRequest` (`docs/domain/ubiquitous-language.md`). Propuestos:

| Term               | Definition                                                                                         | Context |
| ------------------ | -------------------------------------------------------------------------------------------------- | ------- |
| Tarea parecida     | Tarea cerrada del mismo proyecto, dentro de la ventana de sprints, de título similar al propuesto  | sprint  |
| Ventana de sprints | Número de sprints cerrados hacia atrás en que se buscan tareas parecidas                           | sprint  |
| Sin apoyo          | Marca de una estimación con menos de `MIN_REFERENCES` tareas parecidas                             | sprint  |
| Tarea tipo         | Tarea propuesta por plantilla según la clase del padre (p. ej. PBI, bug), sin modelo               | sprint  |
| Puerto del modelo  | Contrato por el que se pediría ayuda a un modelo de lenguaje; el adaptador nulo no envía nada      | sprint  |

## 4. Requirements (EARS)

IDs verificados sin choque con las specs existentes (prefijos usados: ACC, API, DEL, JIR, PY, SIM, SPR, STA, UI). REQ-UI-023 (SPEC-UI-1) sigue vigente para la pantalla en modo demo.

| ID          | Requirement                                                                                                                                                                                                        |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| REQ-EST-001 | When tasks are proposed for a parent item, the system shall search for similar closed tasks of the same project within the sprint window and return only those.                                                      |
| REQ-EST-002 | The estimator shall propose the median hours of the similar tasks, and when fewer than two references exist it shall mark the estimate «sin apoyo»; its results shall equal `docs/golden/estimate.json`.            |
| REQ-EST-003 | When the model port is the null adapter, the system shall propose the task list from the template of the parent's class, with no model call.                                                                         |
| REQ-EST-004 | While the null adapter is in use, no outbound request shall be made, and the system shall record an annotation of what would have been sent.                                                                         |
| REQ-EST-005 | When a Jira issue is chosen as the source, the system shall convert its fields through the field map and, if a field has no equivalent, shall list it instead of guessing; the new item shall be linked at creation. |
| REQ-EST-006 | When the user confirms a proposal, the system shall produce a change plan with one `create_item` step per task and one `add_relation` step to the parent, each task assigned to the parent's assignee.              |
| REQ-EST-007 | When the console requests proposals for a parent, the API shall answer with the tasks, their hours, references and «sin apoyo» marks, as described in the contract document; it shall change nothing.               |
| REQ-EST-008 | If an operation of this feature would write to Jira or write to Azure DevOps outside a plan, then the system shall not provide it.                                                                                  |
| REQ-EST-009 | Where the console uses the local API, the new items screen shall show the parent, the proposed tasks, editable hours and the tasks' total against the parent's estimate; on error it shall show retry and no example data. |
| REQ-EST-010 | The epic report shall list the differences with the prototype, the golden cases used and the pending validation V-07.                                                                                                |

## 5. Acceptance criteria

### REQ-EST-001

- Given the simulator seed with closed tasks in three sprints of the project and one closed task of another project, Then a window of two sprints returns exactly the seeded references of the project in those two sprints; Given an open task with a similar title, Then it is not returned.

### REQ-EST-002

- Given `[5,6,8]` Then 6 supported; `[8,12]` Then 10 supported; `[7]` Then 7 not supported; `[]` Then no hours and not supported (the five golden cases, loaded from `docs/golden/estimate.json`).

### REQ-EST-003

- Given a PBI and a bug seeded in the simulator, Then each yields its expected template list (fixed in `docs/golden/` by the task that creates it); Given a class without a template, Then the list is empty and the response says so.

### REQ-EST-004

- Given the null adapter and a network guard that fails on any socket opening, Then proposing tasks passes; Then the annotation lists the fields that would have been sent and contains no token.

### REQ-EST-005

- Given a seeded Jira issue, Then the converted item shows each homologated field; Given a field with no equivalent, Then it appears in a list of unconverted fields; Given the plan applied on the simulator, Then the created item carries the link to the Jira key.

### REQ-EST-006

- Given a parent and three confirmed tasks, Then the plan has three `create_item` and three `add_relation` steps in a stable order matching the reference plan, each with the parent's assignee; Given a plan above the plan limits (Art. VI), Then it is refused by change-plan, not by this feature.

### REQ-EST-007

- Given the API against the simulator, Then the response validates against its schema in `docs/api/openapi.json`; Given the request without session, Then 401; Then the simulator's items are unchanged afterwards.

### REQ-EST-008

- Given the Jira client, Then it exposes no write method; Given the feature's code, Then the only producer of ADO mutations is a `PlanRequest` (architecture test).

### REQ-EST-009

- Given the console set to the API and a seeded parent, Then it lists the proposed tasks, lets the hours be edited and shows the total against the parent; Given the API stopped, Then error with retry and no example task.

### REQ-EST-010

- Given the report validator, Then `docs/acceptance/E8.md` passes and warns that V-07 awaits Alfred.

## 6. Non-functional requirements

- Local only; no real organisation, credentials or model key. The model never receives data in this spec (null adapter).
- Jira read-only (Art. VII). Creation in ADO only through a reviewed plan (Art. VI): this feature proposes and plans, it does not apply.
- Estimator deterministic: same references, same result (Python and TypeScript agree through the golden file, ADR-0003).

## 7. Out of scope

Real model adapter (needs ADR, key entered by Alfred in the keychain: H-xx, Art. VIII). Applying the plan (E5). Estimating existing items. Learning from corrections. Reading real boards.

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. **Ventana de sprints**: no hay valor fijado en el repo. Propuesta: 6 sprints cerrados, configurable por parámetro de la petición.
2. **Plantillas de tareas tipo**: contenido (títulos, horas) lo decide Alfred (relacionado con H-09). Propuesta: ficheros ficticios en `docs/golden/task-templates.json` y Alfred los sustituye; nada real en el repositorio.
3. **Ruta**: el plan original dice `/tasks/propose`; el contrato ya tiene `sprint.proposeTasks` en `GET /sprint/parents/{parentId}/task-proposals`. Propuesta: mantener el contrato existente (también `sprint.parents`).
4. **Parecido**: criterio de similitud de títulos. Propuesta: reutilizar la puntuación de E7-03 (trigramas); si E7 no está lista, tarea bloqueada por precondición.
5. **Modelo e importes**: `ParentItem.estimateHours` y `TaskProposal.similarClosedHours` (`apps/web/src/sprint/application/ports.ts`) ya fijan la forma; ¿el contrato añade «sin apoyo» explícito? Propuesta: sí, campo `supported` (el frontal hoy lo recalcula con `estimateFrom`).
6. **Modelos de ítem/iteración**: `adopm_core` solo contiene `projects.py`; E2-02 (ítem, iteración) no existe todavía. Propuesta: tratarlo como precondición (E2-02/E4) y no crear modelos duplicados aquí.
7. **Tamaño**: 9 tareas (ver `tasks.md`).

## 10. Solape con APS-Framework/sdk-mcp-server

No podemos leer ese repositorio todavía; todo lo siguiente es hipótesis a confirmar con `analisis-sdk-mcp` antes de ejecutar las tareas marcadas.

| Parte de este alcance                               | Posible solape con un servidor MCP de ese nombre                      | Tareas              |
| --------------------------------------------------- | --------------------------------------------------------------------- | ------------------- |
| Consultar tareas cerradas por proyecto e iteración  | Herramientas de lectura de Azure DevOps/WIQL (hipótesis)              | T-EST-101           |
| Puerto del modelo y anotación de lo enviado         | Capa de invocación de modelos o de herramientas MCP (hipótesis)       | T-EST-104           |
| Creación de ítems y relaciones                      | Herramientas de escritura en Azure DevOps (hipótesis; aquí solo plan) | T-EST-106           |
| Mediana, plantillas, pantalla, informe              | Sin solape plausible                                                  | resto               |

## 11. Ficheros compartidos

Probables colisiones con otras épicas (E3–E10, SPEC-JIRA-1 y demás): `pyproject.toml`, `uv.lock` (no se prevén dependencias nuevas), `.importlinter` (si `adopm_core` gana módulos de sprint), `docs/api/openapi.json` (operaciones `sprint.parents` y `sprint.proposeTasks`), `apps/web/src/app/api-client/types.generated.ts`, `apps/web/src/app/` (composición de servicios), `docs/golden/` (ficheros nuevos, sin tocar los existentes), `docs/status/mapa.json`, `packages/adopm_core/src/adopm_core/__init__.py` y `packages/adopm_api/src/adopm_api/reserved_routes.py` (la operación deja de estar reservada). Todo cambio en rutas protegidas necesita aprobación expresa por tarea (HARNESS §0; precedente SPEC-API-2 §9.5).

## 12. Tareas del backlog absorbidas o descartadas

- E8-02 (regla): la mediana y la marca «sin apoyo» ya existen en TypeScript (`apps/web/src/sprint/domain/estimate.ts`, F1; casos en `docs/golden/estimate.json`). Queda solo el núcleo Python contra el mismo fichero.
- E8-08 (pantalla): `NewTasksPage.tsx` existe desde F1 (REQ-UI-023); queda conectarla a la API (T-EST-108), no reescribirla.
- E8-01: «Devuelve las referencias sembradas»: el simulador ya sirve consulta WIQL por iteración, estado, tipo y asignado (REQ-SIM-003); no se amplía.
- E8-07: se fusiona con la operación `sprint.proposeTasks` del contrato de SPEC-API-1; no se crea `/tasks/propose`.
- E2-01/E2-02: parcialmente cubiertos por SPEC-API-2 (puerto y modelo de proyectos solamente).
