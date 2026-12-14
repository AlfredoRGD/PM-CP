---
id: SPEC-DEL-1
title: Delivery y correo contra el núcleo y el simulador (E9)
status: draft
approved_by:
approved_at:
bounded_context: delivery
risk: medium
controls: []
---

# Delivery y correo contra el núcleo y el simulador (E9)

## 1. Problem and outcome

La pantalla de delivery ya existe con datos de ejemplo del navegador (F1-12: marcas «Sigue en curso»/«Falta la relación», borrador cliente/equipo en es/en, copiar y abrir en el correo). Falta lo real: auditar qué ítems fusionados en la rama de SBX no figuran como desplegados, reconstruir el contenido de una delivery, proponer el plan que la pasa a Deployed y generar el correo desde el núcleo. Al terminar, Alfred ve en la consola, contra el simulador, la delivery «delivery incompleta» con sus faltantes, revisa el plan a Deployed (sin aplicarlo salvo por el flujo de planes) y obtiene los cuatro borradores. Los correos son siempre borradores: nada se envía.

Origen: backlog E9 (`docs/backlog/plan-original-215.md` E9-01 a E9-08; E9-09 queda bloqueada por H-10). Termina en V-08.

## 2. Actors

| Actor     | Role                                                                                    |
| --------- | --------------------------------------------------------------------------------------- |
| Alfred    | Revisa el contenido, el plan y el borrador; copia o abre el correo; valida V-08         |
| Consola   | Muestra la pantalla `delivery` (mapa.json) a través de la API local                     |
| Simulador | Fuente de ítems, relaciones y pull requests ficticios (escenario «delivery incompleta») |
| Agente    | Implementa; sin credenciales ni tablero reales (Art. VIII)                              |

## 3. Glossary delta

| Term                    | Definition                                                                                                    | Context  |
| ----------------------- | ------------------------------------------------------------------------------------------------------------- | -------- |
| Auditoría de despliegue | Comparación de los ítems fusionados en la rama de SBX con los que figuran como Desplegado                     | delivery |
| Faltante                | Ítem fusionado que debería estar en la delivery (hija o relacionada) y no lo está, o que no figura Desplegado | delivery |
| Plan a Deployed         | `PlanRequest` que cambia a Desplegado los ítems de la delivery y añade las relaciones que faltan              | delivery |

## 4. Requirements (EARS)

REQ-DEL-001 vive en SPEC-UI-1 (correo cliente por clave Jira, sin trabajo interno; correo equipo por número ADO). Aquí se continúa la numeración.

| ID          | Requirement                                                                                                                                                                                                                              |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-DEL-002 | When the audit runs for a project, the core shall list the work items merged into the SBX branch (via pull-request links) that are not in state Deployed.                                                                                |
| REQ-DEL-003 | When the content of a delivery is requested, the core shall return its child and related items and the missing items, each marked ready, in progress or missing relation.                                                                |
| REQ-DEL-004 | When the user requests the plan to Deployed, the core shall produce a `PlanRequest` with one state-change step per eligible item and one add-relation step per missing relation, and shall not touch ADO itself.                         |
| REQ-DEL-005 | If an item is in progress, or the simulator's transition validation rejects the change, then the plan shall list it as excluded or invalid with the reason, and shall not include a step for it.                                         |
| REQ-DEL-006 | The core shall offer four email templates (client and team, Spanish and English), keeping the wording the console already uses.                                                                                                          |
| REQ-DEL-007 | When a draft is generated, the core shall group items by type, exclude internal work from the client audience and items still in progress from the list of what ships, and produce text equal to the console's draft for the same input. |
| REQ-DEL-008 | The API shall expose list deliveries, delivery items (with checks) and generate draft; the operation `delivery.items` keeps its identifier in the contract; no operation sends an email.                                                 |
| REQ-DEL-009 | Where the console uses the local API, the delivery screen shall read from it and show table, draft, copy and open-in-mail, with error and retry (no example data) when the API fails.                                                    |
| REQ-DEL-010 | The epic report shall show the «delivery incompleta» scenario end to end with no serious accessibility violation and list the differences with the prototype.                                                                            |

## 5. Acceptance criteria

### REQ-DEL-002

- Given the scenario «delivery incompleta», Then the report lists exactly the merged items not Deployed; an item merged into another branch is not listed.

### REQ-DEL-003

- Given the scenario, Then each item carries its link (child, related, missing) and check; the result equals the reference plan.

### REQ-DEL-004

- Given the scenario, Then the plan has the expected `change_state` and `add_relation` steps in stable order and no write reaches the simulator before apply.

### REQ-DEL-005

- Given an item in progress, Then it appears as excluded; Given a transition the simulator forbids (validate-only), Then it appears as invalid with the simulator's message.

### REQ-DEL-006

- Given each of the four combinations, Then a snapshot test matches.

### REQ-DEL-007

- Given the scenario, Then the client text has Jira keys and no internal item, the team text has ADO numbers, and both equal the golden text (F3-3) used by the TypeScript tests.

### REQ-DEL-008

- Given an authenticated request, Then the three routes answer per the contract and validate against it; there is no send route in the contract.

### REQ-DEL-009

- Given the API stopped, Then the screen shows the error with retry and no example rows.

### REQ-DEL-010

- Given `pnpm evidence`/`pnpm a11y` on `/delivery`, Then `docs/acceptance/E9.md` lists the capture and the differences.

## 6. Non-functional requirements

- Audit and content of one delivery of up to 200 items answer in ≤ 2 s against the simulator (to verify in T-DEL-005).
- No token or credential in any response, log or draft.

## 7. Out of scope

- Sending email (drafts only); writing to Jira (Art. VII).
- Applying the plan outside the change-plan flow (E5; Art. VI).
- E9-09 Planificación de I2: blocked on H-10 (the PMO example does not exist in the repo).
- Real organisations or boards.

### Backlog tasks dropped or merged

- Done before by F1/F2/E2: the screen, marks, copy/open-in-mail and demo adapters (F1-12, `apps/web/src/delivery/`); the four-combination drafting in TypeScript (`domain/email.ts`); the scenario «delivery incompleta» in demo (F2-7) and in the simulator (REQ-SIM-015).
- E9-04 and E9-05 merge into T-DEL-004: the wording already exists in TypeScript; the work is its Python port against shared golden cases.
- E9-07 shrinks to wiring the existing page to the API (T-DEL-006).
- E9-09: not planned here (HALT, H-10).

## Solape con APS-Framework/sdk-mcp-server

No se ha podido leer ese repositorio todavía. Todo lo que sigue es hipótesis. Un servidor MCP con ese nombre podría cubrir: lectura de work items y relaciones de ADO (base de T-DEL-001/002), consulta de pull requests (E1-12, T-DEL-001) y quizá creación de borradores de correo (T-DEL-004). Es improbable que cubra el plan a Deployed con `PlanRequest` ni las plantillas/instantáneas propias. Las tareas con solape plausible llevan `blocked_by: analisis-sdk-mcp`.

## Ficheros compartidos

Probables conflictos con otras épicas (SPEC-STORE-1, SPEC-WRITE-1 y otras): `pyproject.toml`, `uv.lock`, `.importlinter`, `docs/api/openapi.json`, `packages/adopm_core/src/` (módulos nuevos, `__init__`), `packages/adopm_api/src/` (registro de rutas), `apps/web/src/app/` (composición, cliente generado), `docs/status/mapa.json` (solo lectura aquí), `docs/domain/ubiquitous-language.md` (solo añadir). Recomendación: tomar los cambios de contrato y de rutas en commits pequeños y tras rebase de la tarea E4/E5 de la que dependen.

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. [NEEDS CLARIFICATION] ¿Cómo se identifica la «rama de SBX» y «fusionado»? Propuesta: nombre de rama configurable por proyecto en `projects/<proyecto>.yaml` (E4) y fusionado = enlace a pull request completado con esa rama destino (REQ-SIM-009).
2. [NEEDS CLARIFICATION] ¿Plantillas por defecto en el paquete o copiadas a la carpeta de trabajo (`adopm init`, E0-25)? Propuesta: por defecto en el paquete, sustituibles por la copia de la carpeta si existe.
3. [NEEDS CLARIFICATION] ¿Los ítems «en curso» se excluyen del plan o bloquean todo el plan? Propuesta: se excluyen con motivo (REQ-DEL-005).
4. Firma del correo: propuesta, valor configurable en la carpeta de trabajo; vacío por defecto.
5. `delivery.items` devuelve ya las marcas; ¿añadir `delivery.draftEmail` y `delivery.planToDeployed` al contrato? Propuesta: sí, como operaciones nuevas (cambia `openapi.json`).
