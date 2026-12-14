---
id: SPEC-WRITE-1
title: Carril de escritura — plan, canario, aplicación, verificación y registro (E5)
status: approved
approved_by: Alfred (tarjeta de decisión, hilo del proyecto, cmsg_01HU1tDAaYatWy1GX5HZC9Lb77WFxosh5kBrMRzw5hBZ4e, opción "Aprobar oleada 1: E3, E4, E5")
approved_at: 2026-12-14T21:23:13Z
bounded_context: change-plan
risk: high
controls: []
---

# Carril de escritura — plan, canario, aplicación, verificación y registro (E5)

## 1. Problem and outcome

La consola ya muestra y simula el flujo plan → revisión → canario → resto → verificado (F1, SPEC-UI-1, bloque de plan y registro, solo en navegador) y el simulador ya acepta cambios con `test` sobre `/rev`, `validateOnly` y token de escritura (SPEC-SIM-1: actualización con `test`, validación, creación, capacidad y tokens). Falta el carril real del núcleo: construir planes de cinco tipos de paso, protegerlos (huella, caducidad, límites), aplicarlos con canario y en serie sin reintentos, verificar por relectura, registrar cada paso en un registro encadenado y poder deshacer. Al terminar, todo se prueba contra el simulador con sus fallos provocados y la pantalla `/planes` funciona contra la API. Art. VI es el criterio rector. La primera escritura real es acción de Alfred (H-08), nunca del agente (Art. VIII).

Origen: backlog E5 (`docs/backlog/plan-original-215.md`, E5-01 a E5-31); Alfred, 2026-12-14. SPEC-PY-1 ya trae `schemas/plan.schema.json` y `schemas/audit.schema.json`; el encadenado por huella se aplazó a esta épica.

### Qué ya está hecho y se descarta o fusiona

| Backlog                 | Estado                                                                                                                                                                          |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| E5-01 (especificar)     | Es este documento: descartada como tarea.                                                                                                                                       |
| E5-02 a E5-06           | Fusionadas en T-WRI-002 y T-WRI-003 (dos tareas, cinco pasos).                                                                                                                  |
| E5-26, E5-27, E5-28     | La pantalla, el diagrama de etapas y el registro existen en demo (`apps/web/src/change-plan/`, `PlansPage.tsx`, `PIPELINE`); queda conectarlos a la API: una tarea (T-WRI-023). |
| E2-02 (modelos básicos) | Solo existe `Project` (`adopm_core/projects.py`); modelos de ítem e iteración no existen. Se crean solo los tipos mínimos de los pasos (ver §9.2).                              |
| E5-30/31                | Se conservan como T-WRI-025/026.                                                                                                                                                |

## 2. Actors

| Actor     | Role                                                                                                            |
| --------- | --------------------------------------------------------------------------------------------------------------- |
| Alfred    | Revisa el plan, ordena aplicar; valida V-04; hace la primera escritura real (H-08); aprueba esta spec y los ADR |
| Consola   | Pide planes, muestra diferencias y progreso, ordena canario y resto                                             |
| Simulador | Único destino de escritura en desarrollo y CI; token de escritura ficticio                                      |
| Agente    | Implementa lo no `high`; no usa credenciales ni tablero reales; no aplica nada a una organización real          |

## 3. Glossary delta

| Term                 | Definition                                                                                                  | Context     |
| -------------------- | ----------------------------------------------------------------------------------------------------------- | ----------- |
| Paso                 | Cambio atómico de un plan: `patch_field`, `add_relation`, `create_item`, `create_iteration`, `set_capacity` | change-plan |
| Paso inverso         | Paso que deshace otro; se deriva del valor anterior guardado en el plan                                     | change-plan |
| Huella               | Resumen criptográfico del contenido de un plan; si cambia, el plan se rechaza                               | change-plan |
| Registro encadenado  | Registro cuyas líneas incluyen la huella de la línea anterior; alterar una línea rompe la cadena            | change-plan |
| Cliente de escritura | Única clase que envía cambios a Azure DevOps; importable solo desde el carril                               | change-plan |
| Trinquete            | Contador de aplicaciones supervisadas por proyecto que condiciona la escritura                              | change-plan |

Existentes que se reutilizan sin cambio: Plan, Revisar, Canario, Caducidad, Registro, Deshacer.

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                                                                                             |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-WRI-001 | The write rail shall model exactly five step kinds (`patch_field`, `add_relation`, `create_item`, `create_iteration`, `set_capacity`); a step that is invalid for its kind shall be refused at construction.                            |
| REQ-WRI-002 | For each step kind, the rail shall derive an inverse step; applying a step and then its inverse shall return the simulator to its initial state.                                                                                        |
| REQ-WRI-003 | For each step kind, the rail shall verify the result by reading back; when the read value differs from the expected one, verification shall fail.                                                                                       |
| REQ-WRI-004 | When a plan is built, the rail shall read each item's revision, add a `test` on `/rev` and keep the previous value; the same inputs shall produce the same plan.                                                                        |
| REQ-WRI-005 | The rail shall compute a fingerprint of the plan content and expire the plan 60 minutes after creation; if the content, the fingerprint or the clock does not match, then the rail shall refuse the plan.                               |
| REQ-WRI-006 | Before sending anything, the rail shall check that the operation is allowed, that `write_enabled` is true for the project and that the plan has at most 100 changes unless forced; each failed check shall refuse the plan.             |
| REQ-WRI-007 | When a plan is built, the rail shall submit it in validate-only mode and include the server's errors in the plan; a plan with a server error shall not be applicable.                                                                   |
| REQ-WRI-008 | The write client shall be importable only from the rail; an import from any other module shall fail the layer check.                                                                                                                    |
| REQ-WRI-009 | When apply is requested, the rail shall check the fingerprint, the expiry, that the plan was reviewed and that a write token bound to that plan is available; if a check fails, then it shall refuse, send nothing and log the refusal. |
| REQ-WRI-010 | When the canary runs, the rail shall apply only the first step, read it back and compare; if it does not match, then the rail shall stop and apply nothing else.                                                                        |
| REQ-WRI-011 | After a verified canary, the rail shall apply the remaining steps one by one; if a step fails, then the rail shall stop without retrying it or applying later steps.                                                                    |
| REQ-WRI-012 | When an apply ends, the rail shall return the applied steps, the rejected steps and the reason; if an item's revision changed, then that step shall be rejected and the result shall be partial and exact.                              |
| REQ-WRI-013 | For each applied step, the rail shall append one line to the audit log containing the hash of the previous line; no operation shall modify or delete an existing line.                                                                  |
| REQ-WRI-014 | At startup the rail shall verify the audit chain; if a line was altered, then it shall report the line and refuse to write until resolved.                                                                                              |
| REQ-WRI-015 | When an undo is requested for an applied plan, the rail shall generate an inverse plan from the audit log that goes through the same rail; applying it shall restore the simulator.                                                     |
| REQ-WRI-016 | The rail shall be covered by five induced failures against the simulator: different revision, failed canary, expired plan, altered fingerprint and network cut; each shall leave the state predicted by REQ-WRI-009 to 012.             |
| REQ-WRI-017 | While a project has fewer than three supervised applies recorded, the rail shall treat it as new for write purposes (see §9.1). [NEEDS CLARIFICATION]                                                                                   |
| REQ-WRI-018 | When the console creates, reads or discards a plan, the API shall serve it in the shape of the change-plan port, validated against the contract document.                                                                               |
| REQ-WRI-019 | When the console applies a plan, the API shall emit progress events in order: canary, rest, verified (or the stop reason).                                                                                                              |
| REQ-WRI-020 | When the console reads the audit log or asks for an undo plan, the API shall answer from the log; Jira shall have no write route (Art. VII).                                                                                            |
| REQ-WRI-021 | Where the console is set to the API, the plans screen shall show the plan differences and the five-stage progress from API data; when the API fails, it shall show the error with retry and no example data.                            |
| REQ-WRI-022 | Where the console runs in demo mode, one demonstration operation shall change one field of one simulator item and yield a valid one-step plan; outside demo mode it shall not exist.                                                    |
| REQ-WRI-023 | The complete demo path (plan, canary, verified, undo, and the item changed mid-way) shall run end to end, and the epic report shall list the checks and warn that V-04 and H-08 await Alfred.                                           |

## 5. Acceptance criteria

### REQ-WRI-001

- Given each kind with valid data, Then it is built; Given an empty field name, a negative id or an unknown kind, Then construction fails.

### REQ-WRI-002

- Given any generated step (property test) and a simulator seeded, When it is applied and then its inverse, Then the item, relations, iteration or capacity read back equal the initial ones.

### REQ-WRI-003

- Given a step applied correctly, Then verification passes; Given the simulator returning a different value, Then it fails naming the step.

### REQ-WRI-004

- Given a seeded item at revision N, Then each change carries `test /rev = N` and the previous value; Given the same inputs twice, Then both plans are equal (reference plan stored in the tests).

### REQ-WRI-005

- Given a plan whose content was altered after fingerprinting, Then it is refused; Given a clock past 60 minutes, Then it is refused; Given a plan at 59 minutes, Then it is accepted.

### REQ-WRI-006

- Three tests, one per check: operation not allowed, `write_enabled` false, 101 changes without force (100 accepted, 101 with force accepted).

### REQ-WRI-007

- Given a transition forbidden by the simulator rules, Then the plan carries the error and cannot be applied; the item is unchanged.

### REQ-WRI-008

- Given a seeded import of the write client outside the rail, Then `lint-imports` fails naming it.

### REQ-WRI-009

- Given no write token, Then the simulator receives no change and a refusal line is logged; same for expired, altered and unreviewed plans.

### REQ-WRI-010

- Given a canary whose read-back differs, Then no further step is sent and the stage stays `computed`; Given a match, Then the stage becomes `canary-verified`.

### REQ-WRI-011

- Given a failure at step k, Then steps after k are untouched and step k is sent exactly once.

### REQ-WRI-012

- Given an item whose revision changed after planning, Then that step is rejected, the others are decided per REQ-WRI-011, and the result lists applied, rejected and reason exactly.

### REQ-WRI-013

- Given N applied steps, Then the log has N new lines, each carrying the hash of the previous; Given an attempt to rewrite a line, Then the API of the log offers none.

### REQ-WRI-014

- Given a log with one line edited, Then startup reports that line and writes are refused; Given an intact log, Then startup is silent.

### REQ-WRI-015

- Given an applied plan, Then the undo plan applied through the rail returns the simulator to the pre-plan state.

### REQ-WRI-016

- Five tests, one per failure; each asserts the final simulator state and the log content.

### REQ-WRI-017

- Pending the answer to §9.1.

### REQ-WRI-018

- Given the seeded demo, When a plan is created and read, Then both validate against `docs/api/openapi.json` and `schemas/plan.schema.json`.

### REQ-WRI-019

- Given an apply, Then events arrive in the order canary, rest, verified; Given a stop, Then the last event carries the reason.

### REQ-WRI-020

- Given applied plans, Then the audit route returns the entries in order; Given the contract, Then no `PUT/POST/PATCH/DELETE` exists under any Jira path (existing check keeps passing).

### REQ-WRI-021

- Given the API, Then the screen shows before/after and revision per change and the five stages advancing; Given the API stopped, Then error with retry and no example plan.

### REQ-WRI-022

- Given demo mode, Then the operation yields one change; Given non-demo configuration, Then the route answers «no implementado».

### REQ-WRI-023

- Given the scenario, Then two end-to-end tests pass (full path; item changed mid-way gives partial); `docs/acceptance/E5.md` lists differences and the V-04/H-08 notice.

## 6. Non-functional requirements

- Local only (`127.0.0.1`); every write goes to the simulator; no outbound network; tokens are fake and never logged (SPEC-API-2, sin tokens en respuestas ni logs).
- Rail apply of 100 changes against the simulator in at most 60 s (assumption: to be measured in T-WRI-018).
- Audit log is append-only text (one JSON object per line); no line is ever rewritten.
- No retries on writes (REQ-WRI-011); reads may follow the existing rate-limit rule (`Retry-After`) once E4 exists.

## 7. Out of scope

Real credentials and real boards (E3, H-05/H-06/H-08). Readers beyond what plan building needs (E4). The content of operations such as rollover, compose or delivery (E6–E9: they only produce `PlanRequest`s). Writing to Jira (Art. VII: manual instructions only). Concurrency between several applies. Deploy.

## 8. Clarifications

| Date       | Question                                                                  | Answer                                                                                                         | By               |
| ---------- | ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ---------------- |
| 2026-12-14 | Trinquete (E5-22): ¿qué significa «no admite escritura hasta la tercera»? | Lectura (a): las dos primeras aplicaciones, paso a paso y supervisadas; desde la tercera rige canario + resto. | Alfred (tarjeta) |

## 9. Open questions

1. **Resuelta por Alfred (tarjeta cmsg_01HU1tDAaYatWy1GX5HZC9LbE8oVFpwhazoK4VSRwCQaKY, lectura (a))** Trinquete (E5-22)**: «un proyecto nuevo no admite escritura hasta la tercera» es contradictorio si toda aplicación es escritura. Lecturas: (a) las dos primeras aplicaciones exigen confirmación paso a paso (supervisadas) y desde la tercera rige canario + resto; (b) la escritura queda desactivada hasta tres ensayos en simulador. Propuesta por defecto: (a), contador por proyecto en el almacén, ligado a `write_enabled`. Bloquea T-WRI-019 y REQ-WRI-017.
2. **Modelos de ítem/iteración**: E2-02 no los creó. Propuesta: tipos mínimos de cada paso dentro de `adopm_core/rail_steps.py`; E4 podrá sustituirlos por los modelos completos sin cambiar el contrato.
3. **Dónde vive el registro**: `audit.jsonl` en el directorio de datos del almacén (`adopm_store` está vacío). Propuesta: ruta configurable y directorio temporal en pruebas; formato y SHA-256 (biblioteca estándar) fijados en un ADR (T-WRI-001). Hay que ampliar `schemas/audit.schema.json` (hoy sin campos de huella entre los obligatorios) en SPEC-PY-1.
4. **Progreso por eventos (E5-24)**: propuesta de Server-Sent Events sobre el marco ya elegido (ADR-0008) sin dependencia nueva; alternativa: sondeo de `GET /plans/{id}`. El contrato actual solo tiene `change-plan.runCanary` y `applyRest` sin canal de eventos.
5. **Token de escritura (E3-05)**: no existe aún `get_write_token(plan_id)`. Propuesta: T-WRI-011 depende de la spec de E3; mientras tanto, prueba con un doble que pide `scope: "write"` al emisor del simulador (SPEC-SIM-1, emisor de tokens).
6. **Tareas `risk: high`**: HARNESS §10 las excluye de ejecuciones desatendidas (T-WRI-011 a 015, 017, 021). Propuesta: ejecutarlas en sesión atendida con Alfred presente, o bajar el riesgo solo con su decisión escrita.
7. **Ficheros protegidos**: `.importlinter` (REQ-WRI-008), `pyproject.toml`, `uv.lock`, CI y `package.json` (`smoke-write`) requieren aprobación expresa por tarea (precedente SPEC-API-2 §9.5).
8. **Deshacer en el puerto**: el contrato no tiene operación `undo`; propuesta: `change-plan.request` con `operation: "undo"` y `params.auditId` (la unión de operaciones ya incluye `undo`).

## 10. Solape con APS-Framework/sdk-mcp-server

No hemos podido leer ese repositorio todavía; todo lo siguiente es **hipótesis**. Un servidor MCP con ese nombre podría ya ofrecer, sobre Azure DevOps: lectura de ítems y revisiones, `patch` de campos con JSON Patch, relaciones, creación de ítems, iteraciones y capacidad, y quizá `validateOnly`. Es improbable que cubra: huella y caducidad, canario, resultado parcial, registro encadenado, trinquete ni el contrato con la consola. Las tareas con solape plausible llevan `blocked_by: analisis-sdk-mcp` (una tarea de análisis, a cargo de Alfred o de una sesión con acceso, que debe decidir si el cliente de escritura envuelve ese SDK o el transporte propio de E4-05). Si se adopta el SDK, es dependencia nueva: ADR y `type: architecture` (HARNESS §3).

| Tarea                                               | Solape plausible                   |
| --------------------------------------------------- | ---------------------------------- |
| T-WRI-002, 003 (modelos de paso)                    | parcial (forma de las operaciones) |
| T-WRI-006 (constructor)                             | parcial (lectura de revisión)      |
| T-WRI-009 (cliente de escritura)                    | alto                               |
| T-WRI-010 (validateOnly)                            | alto                               |
| Resto (huella, canario, serie, registro, rutas, UI) | bajo, propio del dominio           |

## 11. Ficheros compartidos

Probables conflictos con otras épicas (E3, E4, E6–E9, E10): `pyproject.toml`, `uv.lock`, `.importlinter`, `docs/api/openapi.json` (esquemas de `/plans*`), `apps/web/src/app/api-client/` (generado), composición en `apps/web/src/app/` y `packages/adopm_api/src/adopm_api/app.py` (registro de rutas), `schemas/audit.schema.json` y `schemas/plan.schema.json` (SPEC-PY-1), `docs/domain/ubiquitous-language.md` (solo anexar), `tools/sim/ado/` (si falta algún fallo provocado), `package.json` (`smoke-write`), `RUN_LOG.md` y `CURRENT_STATE.md`. Los ficheros protegidos exigen aprobación por tarea.
