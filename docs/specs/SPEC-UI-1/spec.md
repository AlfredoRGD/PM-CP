---
id: SPEC-UI-1
title: Consola en modo demostración a partir del prototipo
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbUdbEzaNH9zioajuMG1TFLv, option "Aprobar ambas y seguir")
approved_at: 2026-12-14T08:42:37Z
bounded_context: access, portfolio, jira-link, sprint, delivery, change-plan
risk: low
controls: []
---

# Consola en modo demostración a partir del prototipo

## 1. Problem and outcome

Alfred opera a mano cuatro proyectos en dos organizaciones de Azure DevOps y el Jira de Rambla. Antes de conectar nada real, quiere ver y validar la consola completa (las 13 pantallas del prototipo "Consola PM multi-proyecto") con datos de ejemplo. Al terminar, puede abrir la consola sin credenciales, recorrer cada pantalla y comprobar que las reglas (diccionario, capacidad, conformado, delivery, plan → aplicar) se comportan como espera. Los puertos de cada contexto quedan fijados como contrato del backend.

Origen: instrucción de Alfred en el hilo (2026-12-13), "empecemos desde la parte del frontal, utilizando el prototipo". La implementación se adelantó a la aprobación formal; esta spec la documenta para que Alfred la apruebe o corrija en V-01.

## 2. Actors

| Actor                      | Role                                                    |
| -------------------------- | ------------------------------------------------------- |
| Alfred (PM, único usuario) | Recorre, valida y decide                                |
| Datos de ejemplo           | Sustituyen a Azure DevOps y Jira; nunca tableros reales |

## 3. Glossary delta

Ver `docs/domain/ubiquitous-language.md` (alta inicial completa).

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                                     |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-UI-001  | The console shall show a grouped menu with every screen and mark the active one.                                                                                                |
| REQ-UI-002  | While running on example data, the console shall show a visible demo notice on every screen.                                                                                    |
| REQ-UI-003  | If there is no session, then the console shall redirect any screen to sign-in; when the user signs in, it shall open the home screen.                                           |
| REQ-UI-005  | The home screen shall list the four projects with their load against capacity, and only CS Level shall show Jira.                                                               |
| REQ-UI-006  | The connections screen shall show each connection's status and reason; when the user tests a connection, it shall update its status.                                            |
| REQ-UI-007  | If a read fails, then the screen shall show an error with a retry action instead of a blank screen.                                                                             |
| REQ-UI-010  | The matching screen shall only link pairs the user has confirmed, and the plan action shall count only confirmed pairs.                                                         |
| REQ-UI-011  | The coherence screen shall split pairs into differences, unclassified and coherent; when Azure DevOps is ahead it shall give a manual Jira instruction and never write to Jira. |
| REQ-UI-012  | When the user classifies an unclassified state, the dictionary shall remove it from the unclassified list and allow saving.                                                     |
| REQ-UI-013  | The field map screen shall show which mappings are still undecided.                                                                                                             |
| REQ-JIR-001 | The system shall compare states only through their meaning in the dictionary, and report which side is ahead and the target state.                                              |
| REQ-JIR-002 | If a state has no meaning, then the system shall not compare it nor guess one.                                                                                                  |
| REQ-SPR-001 | The system shall compute capacity per person and team net of personal and team days off.                                                                                        |
| REQ-SPR-002 | The system shall propose the sprint by priority against free hours, never auto-select internal work, and recalculate the margin when the user toggles an item.                  |
| REQ-UI-023  | The new tasks screen shall propose hours from the median of similar closed tasks, flag estimates without enough references, and total the hours.                                |
| REQ-UI-030  | The delivery screen shall flag items still in progress or without relation, and show an empty state for projects without open deliveries.                                       |
| REQ-DEL-001 | The delivery email for the client shall use Jira keys and omit internal work; the team email shall use Azure DevOps numbers.                                                    |
| REQ-UI-040  | The system shall not offer the canary until the plan has been reviewed, and shall refuse an expired or empty plan.                                                              |
| REQ-UI-041  | Every operation that changes Azure DevOps shall end in a plan opened for review; applying shall start with the canary.                                                          |
| REQ-UI-042  | The audit log shall show full applies as verified n of n and partial applies with the rejected count and reason.                                                                |

## 5. Acceptance criteria

### REQ-UI-001

- Given a session, When any screen opens, Then the menu shows the groups Inicio, Rambla y Jira, Sprint, Entrega, Sistema with every screen and the current one marked.

### REQ-UI-002

- Given demo mode, When any screen opens, Then the demo notice is visible.

### REQ-UI-003

- Given no session, When a screen is opened, Then the sign-in screen appears.
- Given the sign-in screen, When the user signs in, Then the home screen opens.

### REQ-UI-005

- Given the example data, Then four projects are listed and only CS Level shows Jira; a project whose estimate exceeds capacity is flagged.

### REQ-UI-006

- Given an expired Jira token, Then it shows as expired with its reason in a danger tone.
- Given an unverified connection, When the user tests it, Then its status updates.

### REQ-UI-007

- Given a failing read, Then an error banner with "Reintentar" is shown.

### REQ-UI-010

- Given candidates, When none is confirmed, Then nothing is linked and the plan action counts zero.

### REQ-UI-011

- Given pairs, Then they are split into differences, unclassified and coherent.
- Given Azure DevOps ahead, Then a manual Jira instruction is shown; given Jira ahead, Then none.

### REQ-UI-012

- Given an unclassified state, When the user assigns a meaning, Then it leaves the list and saving is enabled.

### REQ-UI-013

- Given mappings, Then undecided ones are counted and flagged.

### REQ-JIR-001

- Given "Done" in Azure DevOps means the same as "In Review" in Jira, Then they compare as coherent.
- Given two Azure DevOps states mapping to one Jira state, Then both compare to it.

### REQ-JIR-002

- Given an unknown state, Then the comparison is "sin clasificar", never a guess.

### REQ-SPR-001

- Given the prototype example, Then the team has 25 h spare.

### REQ-SPR-002

- Given the prototype candidates, Then 136 h are selected and the margin is 4 h.
- When the user unticks item 5132, Then the margin is 28 h (J-236 enters).
- Then internal work is "Decide tú"; forcing items in can make the margin negative.

### REQ-UI-023

- Given two or more similar closed tasks, Then the proposal is their median; with fewer, Then it is flagged as unsupported.

### REQ-UI-030

- Given delivery R-12 (ejemplo), Then 5174 shows "Sigue en curso" and 5166 "Falta la relación".
- Given I2, Then "I2 no tiene deliveries abiertas." is shown.

### REQ-DEL-001

- Given the client audience, Then the body contains "J-214 · Vista de detalle de PNR para el agente" and not 5166.
- Given the team audience, Then the body contains "5132 · Vista de detalle".

### REQ-UI-040

- Given an unreviewed plan, Then the canary is not offered; given an expired or empty plan, Then it cannot start.

### REQ-UI-041

- Given any operation screen, When "Calcular plan" is pressed, Then the plan opens for review and apply starts with the canary.

### REQ-UI-042

- Given a partial apply, Then it shows the rejected count and the reason "El ítem había cambiado desde el plan".

## 6. Non-functional requirements

- No credentials and no network calls to Azure DevOps or Jira in demo mode.
- Every screen reachable in one click from the menu.

## 7. Out of scope

Real sign-in, real reads and writes, simulator, API, Python core, packaging (later epics).

## 8. Clarifications

| Date       | Question                                            | Answer                                                              | By     |
| ---------- | --------------------------------------------------- | ------------------------------------------------------------------- | ------ |
| 2026-12-13 | ¿Por dónde empezar?                                 | Por el frontal, a partir del prototipo; después el backend          | Alfred |
| 2026-12-14 | ¿Apruebas SPEC-UI-1 y SPEC-UI-2 para seguir con F2? | Aprobar ambas y seguir (incluye capturas y accesibilidad, ADR-0005) | Alfred |

## 9. Open questions

- [PROPOSED] Three UI requirements (020–022) with acceptance tests for the generate-sprint and capacity screens (screens exist; only domain rules are tested).
