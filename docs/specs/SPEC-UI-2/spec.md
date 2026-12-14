---
id: SPEC-UI-2
title: Cierre del frontal en modo demostración (F2)
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbUdbEzaNH9zioajuMG1TFLv, option "Aprobar ambas y seguir")
approved_at: 2026-12-14T08:42:37Z
bounded_context: sprint, access, app
risk: low
controls: []
---

# Cierre del frontal en modo demostración (F2)

## 1. Problem and outcome

F1 dejó las 13 pantallas funcionando, pero dos pantallas (Generar sprint, Capacidad) no tienen pruebas de aceptación, no hay evidencia visual contra el prototipo ni control de accesibilidad, y faltan tres comportamientos que Alfred necesitará antes de conectar nada real: los asistentes para dar de alta las conexiones, la sesión caducada sin perder la pantalla y los escenarios de ejemplo con nombre. Al terminar, Alfred puede validar todo el frontal (V-01) con evidencia, sin leer código.

Origen: Alfred, 2026-12-14: "comienza con la implementación del frontal". Orden de F2 en `docs/backlog/BACKLOG.md`.

## 2. Actors

| Actor            | Role                                                              |
| ---------------- | ----------------------------------------------------------------- |
| Alfred           | Valida en pantalla; da de alta conexiones (en real, más adelante) |
| Datos de ejemplo | Sustituyen a Azure DevOps y Jira                                  |

## 3. Glossary delta

| Term                 | Definition                                                                     | Context |
| -------------------- | ------------------------------------------------------------------------------ | ------- |
| Escenario de ejemplo | Conjunto de datos de ejemplo con nombre, elegido por la dirección de la página | app     |
| Evidencia            | Captura de cada pantalla guardada junto a su tablero del prototipo             | app     |

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                              |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| REQ-UI-020  | The generate-sprint screen shall preview, per item type, how many items move and how many stay, and update the preview when the carried states or the exceptions change. |
| REQ-UI-021  | If no state is selected to carry, then the generate-sprint screen shall not allow computing a plan; otherwise computing shall open a rollover or clone plan for review.  |
| REQ-UI-022  | The capacity screen shall show, per person and for the team, capacity, assigned estimate and balance, and warn when sprint items have no estimate.                       |
| REQ-ACC-001 | When the user registers a Jira token or the Entra identifiers, the console shall never display the token again nor keep it in the browser.                               |
| REQ-ACC-002 | If the session expires while the user is on a screen, then the console shall ask to sign in again in place and return to the same screen afterwards.                     |
| REQ-UI-008  | The console shall load a named example scenario from the page address: sprint a medias, parejas dudosas, delivery incompleta, capacidad excedida.                        |
| REQ-UI-050  | The project shall produce one screenshot per screen next to its prototype board, without credentials.                                                                    |
| REQ-UI-051  | Every screen shall have no serious or critical automatic accessibility violations.                                                                                       |

## 5. Acceptance criteria

### REQ-UI-020

- Given the example data and all open states carried, Then PBI moves 6 and stays 9, Bug 2 and 1, Tarea 11 and 20, total 19 and 30 (the CS Level example sprint).
- When the user adds one exception, Then the moved total drops to 18.

### REQ-UI-021

- Given no state is ticked, Then "Calcular plan" is disabled.
- Given CS Level, When "Calcular plan" is pressed, Then a sprint-rollover plan opens for review and a note says the Jira sprint is not touched.

### REQ-UI-022

- Given the current example sprint (10 working days), Then the team row shows capacity 202 h, assigned 177 h and "Sobran 25 h".
- Then Persona B shows "Faltan 7 h" and Persona D "Justo".
- Given 4 unestimated items, Then a warning links to "Estimar ahora".

### REQ-ACC-001

- Given the Jira token form, When a token is saved, Then the field is cleared, the screen shows only "guardado" with its date, and no browser storage contains it.

### REQ-ACC-002

- Given an open screen, When the session expires, Then a sign-in prompt appears over it, and after signing in the same screen and its inputs remain.

### REQ-UI-008

- Given `?escenario=capacidad-excedida`, Then the capacity screen shows the team with a negative balance.
- Given an unknown scenario name, Then the default example data loads and the demo notice names the scenario as unknown.

### REQ-UI-050

- When the evidence command runs, Then one image per screen exists in `docs/evidence/` with the name of its prototype board.

### REQ-UI-051

- When the accessibility check runs on every screen, Then it reports no serious or critical violations.

## 6. Non-functional requirements

- Evidence and accessibility checks run locally and in CI without network access to Azure DevOps or Jira.

## 7. Out of scope

Real sign-in, keychain integration and real token validation (E3, human actions H-05/H-06). The assistants only exercise the screen against the example adapter.

## 8. Clarifications

| Date       | Question                                            | Answer                                                              | By     |
| ---------- | --------------------------------------------------- | ------------------------------------------------------------------- | ------ |
| 2026-12-14 | ¿Qué sigue?                                         | Implementación del frontal                                          | Alfred |
| 2026-12-14 | ¿Apruebas SPEC-UI-1 y SPEC-UI-2 para seguir con F2? | Aprobar ambas y seguir (incluye capturas y accesibilidad, ADR-0005) | Alfred |

## 9. Open questions
