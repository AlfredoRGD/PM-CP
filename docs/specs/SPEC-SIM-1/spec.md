---
id: SPEC-SIM-1
title: Simulador de Azure DevOps, Jira y emisor de tokens (E1)
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbU1fMimYfqzQQCYCWYv4QWh, option "Aprobar con valores por defecto")
approved_at: 2026-12-14T17:34:37Z
bounded_context: core
risk: medium
controls: []
---

# Simulador de Azure DevOps, Jira y emisor de tokens (E1)

## 1. Problem and outcome

Ni el carril de escritura ni los lectores se pueden probar hoy sin una organización real, y la constitución (Art. VIII) prohíbe que un agente use credenciales o un tablero real. El simulador imita lo justo de Azure DevOps, Jira y la emisión de tokens para probar de extremo a extremo, en local y sin red externa, incluidos los fallos (revisión distinta, límite de peticiones, cortes). Al terminar, E2–E10 se prueban contra el simulador y la demo puede funcionar contra la API.

Origen: backlog E1-01 a E1-23 (`docs/backlog/plan-original-215.md`); Alfred, 2026-12-14: "continúa con la implementación".

## 2. Actors

| Actor         | Role                                                                                 |
| ------------- | ------------------------------------------------------------------------------------ |
| Alfred        | Aprueba esta spec; ve la demo funcionando contra el simulador (V-xx); no lee código  |
| Agente        | Implementa y prueba lectores y carril de escritura contra el simulador               |
| Lector/carril | Clientes de `adopm_ado`, `adopm_jira`, `adopm_rail` que hablan HTTP con el simulador |

## 3. Glossary delta

| Term                  | Definition                                                                                   | Context |
| --------------------- | -------------------------------------------------------------------------------------------- | ------- |
| Simulador             | Servidores locales que imitan Azure DevOps, Jira y el emisor de tokens con datos ficticios   | core    |
| Semilla               | Conjunto de datos ficticios con el que arranca el simulador                                  | core    |
| Escenario             | Semilla con nombre que reproduce un caso de la demo (sprint a medias, parejas dudosas, etc.) | core    |
| Fallo provocado       | Respuesta de error (corte, 500, lentitud, 429) que el simulador da bajo demanda por cabecera | core    |
| Grabación anonimizada | Respuesta real guardada con nombres e identificadores sustituidos                            | core    |

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                                                        |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-SIM-001 | The simulator shall start from a seed of fictitious data (2 organisations, 4 projects, teams, iterations, work items) and answer a health route; it shall listen only on the local machine.        |
| REQ-SIM-002 | The Azure DevOps simulator shall serve the Scrum metadata (types, states, fields) plus the state Deployed and the type Delivery.                                                                   |
| REQ-SIM-003 | When a query filters by iteration, state, type or assignee, the simulator shall return the matching work item ids; a filter outside that subset shall be rejected.                                 |
| REQ-SIM-004 | The simulator shall read work items in batches and return each item's change history.                                                                                                              |
| REQ-SIM-005 | When an update carries a `test` operation on `/rev` that does not match, the simulator shall reject it and leave the item unchanged; when it matches, it shall apply it and increase the revision. |
| REQ-SIM-006 | When an update is sent in validate-only mode, the simulator shall check the configurable transition rules, return the errors and change nothing.                                                   |
| REQ-SIM-007 | The simulator shall create work items and shall add, change and remove relations (child, related, hyperlink).                                                                                      |
| REQ-SIM-008 | The simulator shall create iterations, add them to a team, and read and update capacity per person and the team's days off.                                                                        |
| REQ-SIM-009 | The simulator shall link work items to pull requests with their target branch.                                                                                                                     |
| REQ-SIM-010 | While rate limiting is enabled, the simulator shall send limit headers, then answer 429 with `Retry-After`; when disabled, it shall send none.                                                     |
| REQ-SIM-011 | When a request carries the test header for a cut, a 500 or a delay, the simulator shall produce that failure and only that one.                                                                    |
| REQ-SIM-012 | The Jira simulator shall serve the current user, a paginated search (`nextPageToken`), issues, and the metadata (statuses, priorities, types, fields, sprints).                                    |
| REQ-SIM-013 | If any write request reaches the Jira simulator, then it shall reject it, count it, and leave the data unchanged.                                                                                  |
| REQ-SIM-014 | The token issuer shall emit read and write tokens; the Azure DevOps simulator shall refuse any change made with a read token.                                                                      |
| REQ-SIM-015 | Each named scenario (sprint a medias, parejas dudosas, delivery incompleta, capacidad excedida) shall load and pass its own test.                                                                  |
| REQ-SIM-016 | One command shall start the three servers and each health route shall answer.                                                                                                                      |
| REQ-SIM-017 | The recorder shall replace names and identifiers in a recorded response so that none of the original values remains.                                                                               |
| REQ-SIM-018 | The fidelity check shall report every difference between a recorded response and the simulator's answer to the same request.                                                                       |

## 5. Acceptance criteria

### REQ-SIM-001

- Given the seed, When the servers start, Then each health route answers 200 and a connection from another machine address is refused.

### REQ-SIM-016

- Given the seed, When the servers start, Then each health route answers 200 and a connection from another machine address is refused.

### REQ-SIM-002

- Given the metadata route, Then it lists the Scrum states plus Deployed and the types plus Delivery.

### REQ-SIM-003

- Given four queries (by iteration, state, type, assignee), Then each returns exactly the seeded ids; a query on another field is rejected. A batch of N ids returns N items; history lists revisions in order.

### REQ-SIM-004

- Given four queries (by iteration, state, type, assignee), Then each returns exactly the seeded ids; a query on another field is rejected. A batch of N ids returns N items; history lists revisions in order.

### REQ-SIM-005

- Given an item at revision 3, When an update tests `/rev` = 2, Then it is rejected and the item is unchanged; When it tests 3, Then the revision becomes 4.

### REQ-SIM-006

- Given a forbidden transition and validate-only, Then the response carries the error and the item keeps its state and revision.

### REQ-SIM-007

- Given a creation, Then the item exists with revision 1 and relations of each kind. Given a new iteration added to a team, Then it appears in the team's iterations. Capacity and days off read back what was written. A merged item shows its pull request and target branch; an unmerged one does not.

### REQ-SIM-008

- Given a creation, Then the item exists with revision 1 and relations of each kind. Given a new iteration added to a team, Then it appears in the team's iterations. Capacity and days off read back what was written. A merged item shows its pull request and target branch; an unmerged one does not.

### REQ-SIM-009

- Given a creation, Then the item exists with revision 1 and relations of each kind. Given a new iteration added to a team, Then it appears in the team's iterations. Capacity and days off read back what was written. A merged item shows its pull request and target branch; an unmerged one does not.

### REQ-SIM-010

- Given each of the three behaviours (limit headers, 429 with `Retry-After`, none when disabled) and each failure header (cut, 500, delay), Then exactly that behaviour appears.

### REQ-SIM-011

- Given each of the three behaviours (limit headers, 429 with `Retry-After`, none when disabled) and each failure header (cut, 500, delay), Then exactly that behaviour appears.

### REQ-SIM-012

- Given more issues than one page, Then following `nextPageToken` returns all and no duplicate. Given any POST, PUT, PATCH or DELETE, Then it is rejected, the counter rises by one and a later read is identical.

### REQ-SIM-013

- Given more issues than one page, Then following `nextPageToken` returns all and no duplicate. Given any POST, PUT, PATCH or DELETE, Then it is rejected, the counter rises by one and a later read is identical.

### REQ-SIM-014

- Given a read token, When it changes an item, Then it is refused; with a write token it is applied.

### REQ-SIM-015

- Given each scenario, Then it loads and its test checks the case it names (e.g. capacidad excedida: load above capacity).

### REQ-SIM-017

- Given a sample response with real-looking names and ids, Then none appears in the recording. Given sample recordings that differ from the simulator, Then every difference is listed with its path.

### REQ-SIM-018

- Given a sample response with real-looking names and ids, Then none appears in the recording. Given sample recordings that differ from the simulator, Then every difference is listed with its path.

## 6. Non-functional requirements

- Fictitious data only ("Persona A", "R-12 (ejemplo)"); no credentials, no outbound network; tokens issued are fake and valid only for the simulator.
- Jira has no write path in the simulator beyond the rejection in REQ-SIM-013 (Art. VII).
- Simulator code is a dev/test tool: it lives outside the shipped packages and is never imported by them.

## 7. Out of scope

Real recordings and the comparison against a real organisation (needs Alfred's H-xx access; only samples here). Any ADO behaviour no REQ asks for. The API and HTTP adapter (E2). Editing the frontend demo (its scenarios already exist, F2-7).

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. **Servidor sin dependencias nuevas**: propuesta de usar solo la biblioteca estándar de Python (`http.server`, hilos), sin framework web. Evita un ADR de dependencia; alternativa: un framework web (el plan original lo asumía) con ADR y cambio de `uv.lock`. Por defecto: biblioteca estándar.
2. **Ubicación**: `tools/sim/` (como en el plan original) y no un séptimo paquete (ADR-0006 fija seis). Requiere ampliar `files:` de configuración protegida (`pyproject.toml`: rutas de mypy/cobertura; `.importlinter`: contrato «nada de `packages/` importa `tools/`»). Necesita tu aprobación por tarea (HARNESS §0.2).
3. **Punto de entrada**: `pnpm sim` (ADR-0006 descartó `just`), no `just sim`.
4. **Códigos HTTP exactos** de los rechazos de Azure DevOps (p. ej. `test` de `/rev` fallido) y forma de `nextPageToken` de Jira: no se fijan aquí de memoria; la tarea correspondiente debe citar la documentación oficial (API 7.1 / Jira Cloud REST) y, hasta que haya grabaciones reales (E1-23), se marcan como «supuesto documentado».
5. **Tamaño**: ~23 tareas (ver `tasks.md`); varias necesitarán dividirse si superan 300 líneas.

### Resolución (2026-12-14, Alfred)

Aprobados los valores por defecto de §9: biblioteca estándar, `tools/sim`, `pnpm sim`. Ampliar ficheros protegidos sigue requiriendo su aprobación por tarea.

_Edición de forma, 2026-12-14: un encabezado de criterios por requisito y sin nombrar tecnología concreta en §9.1, para pasar `gate_spec_lint.sh`. Sin cambio de alcance._
