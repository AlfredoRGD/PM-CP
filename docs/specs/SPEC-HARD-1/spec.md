---
id: SPEC-HARD-1
title: Endurecimiento y empaquetado (E10)
status: draft
approved_by:
approved_at:
bounded_context: app
risk: medium
controls: []
---

# Endurecimiento y empaquetado (E10)

> Última en el grafo: depende de E3 (acceso), E4 (núcleo/lectura ADO) y E9 (delivery), cuyas specs se redactan en paralelo. No se puede aprobar ni ejecutar antes de que esas épicas estén hechas. Los IDs de tarea de otras épicas son los del backlog (`docs/backlog/plan-original-215.md`).

## 1. Problem and outcome

La consola ya funciona contra la API local y el simulador (SPEC-API-2), pero aún se arranca con terminal, deja sesiones abiertas indefinidamente, puede dejar una pantalla en blanco ante un fallo y no tiene copia de la carpeta de trabajo. Al terminar: ninguna de las 13 rutas queda en blanco ante un fallo provocado; la sesión se bloquea por inactividad; los logs rotan y no contienen tokens ni datos de la semilla; la carpeta de trabajo se copia y restaura de forma comprobable; un solo proceso sirve API e interfaz y se abre con la orden `consola-pm`. El binario, el envoltorio de escritorio y la firma son opcionales y quedan tras ADR y acciones humanas (H-11). Termina en V-09 (`docs/status/validaciones.json`: «Cierre: errores, sesión y arranque sin terminal»).

Origen: `plan-original-215.md` E10-01 a E10-10.

## 2. Actors

| Actor   | Role                                                                                           |
| ------- | ---------------------------------------------------------------------------------------------- |
| Alfred  | Aprueba spec y ADR; valida V-09; aporta cuenta de firma (H-11) si quiere distribuir el binario |
| Consola | Interfaz; muestra bloqueo y estados de error                                                   |
| API     | Sirve la interfaz compilada, aplica el bloqueo, escribe logs                                   |
| Agente  | Implementa; solo con simulador y datos ficticios (Art. VIII)                                   |

## 3. Glossary delta

| Term                    | Definition                                                                                                | Context |
| ----------------------- | --------------------------------------------------------------------------------------------------------- | ------- |
| Bloqueo por inactividad | Estado de la sesión tras un tiempo sin uso: la interfaz se oculta y exige iniciar sesión de nuevo         | access  |
| Copia de trabajo        | Archivo reproducible de la carpeta de trabajo (configuración e historial), restaurable en otro directorio | core    |
| Lanzador                | Orden `consola-pm` que arranca el proceso único y abre el navegador                                       | app     |

## 4. Requirements (EARS)

IDs verificados sin uso: `grep -rho "REQ-HAR-[0-9]*" docs` no devuelve resultados.

| ID          | Requirement                                                                                                                                                                                                      |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-HAR-001 | When any of the 13 routes (`apps/web/src/shared/ui/routes.ts`) is rendered and its data read fails, loads, is empty or the session has expired, the screen shall show the matching state and never a blank page. |
| REQ-HAR-002 | While the session has had no activity for the configured period, the API shall reject its token and the console shall show the lock and ask to sign in again, keeping the current route.                         |
| REQ-HAR-003 | The API shall write logs with rotation by size and count, and shall redact tokens before writing.                                                                                                                |
| REQ-HAR-004 | If a log or response contains a token issued by the simulator or seed data (names, emails), then the leak check shall fail.                                                                                      |
| REQ-HAR-005 | When the user orders a copy, the system shall produce an archive of the working folder; when restore is ordered into another directory, the result shall validate against `schemas/`.                            |
| REQ-HAR-006 | If the restore target is not empty, then the system shall refuse and change nothing.                                                                                                                             |
| REQ-HAR-007 | One command shall start a single process that serves the API and the compiled console on `127.0.0.1` only.                                                                                                       |
| REQ-HAR-008 | When `consola-pm` is run, it shall start the single process and open the browser at its local address; when the process ends, no child process shall remain.                                                     |
| REQ-HAR-009 | Where the core is packaged as a binary, it shall start and answer on its health route.                                                                                                                           |
| REQ-HAR-010 | Where the desktop wrapper is used, closing its window shall leave no process running.                                                                                                                            |
| REQ-HAR-011 | The signing script shall pass a dry run with no credentials; if it runs without the signing identity (H-11), then it shall stop with a clear message and sign nothing.                                           |
| REQ-HAR-012 | The final report shall list the nine validations with their state and the differences with the prototype, and warn that V-09 awaits Alfred.                                                                      |

## 5. Acceptance criteria

### REQ-HAR-001

- Given each route and each provoked state (error de lectura, carga, vacío, sesión caducada, sin conexión; ver Open questions 1), Then the screen shows its message/action and has an accessible landmark.

### REQ-HAR-002

- Given an idle limit of 2 s in test, When it elapses, Then the API answers 401 and the console shows the lock on the same route; after signing in it returns to that route.

### REQ-HAR-003

- Given a run with sign-in and failures, Then the log file rotates at the limit and a search for the issued tokens and seed names/emails returns nothing.

### REQ-HAR-004

- Given a run with sign-in and failures, Then the log file rotates at the limit and a search for the issued tokens and seed names/emails returns nothing.

### REQ-HAR-005

- Given a working folder, When copy then restore into an empty directory, Then schema validation passes and contents are equal; Given a non-empty target, Then refusal and no change.

### REQ-HAR-006

- Given a working folder, When copy then restore into an empty directory, Then schema validation passes and contents are equal; Given a non-empty target, Then refusal and no change.

### REQ-HAR-007

- Given the single command, Then `/` returns the compiled console and `/health` the API's answer; Given the launcher, Then the browser opener is invoked with the local address (stubbed) and stopping leaves no process.

### REQ-HAR-008

- Given the single command, Then `/` returns the compiled console and `/health` the API's answer; Given the launcher, Then the browser opener is invoked with the local address (stubbed) and stopping leaves no process.

### REQ-HAR-009

- Given the binary, Then the health route answers; Given the wrapper closed, Then no process of the core remains.

### REQ-HAR-010

- Given the binary, Then the health route answers; Given the wrapper closed, Then no process of the core remains.

### REQ-HAR-011

- Given a dry run, Then exit 0 and the list of steps; without H-11, Then non-zero and no artefact signed.

### REQ-HAR-012

- Given the report, Then it lists V-01..V-09 read from `docs/status/validaciones.json`.

## 6. Non-functional requirements

- Idle limit configurable; default proposed in Open questions 2.
- Log rotation: bounded size (default in Open questions 3); no log line contains `Authorization` values.
- Single process binds `127.0.0.1` only (como en SPEC-API-2).

## 7. Out of scope

Instalador, actualizaciones automáticas, Windows/Linux firmados, multiusuario, almacenamiento de secretos (E3), CI/workflows (protegido).

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. **«Seis estados» por pantalla**: el plan original los cita pero no los enumera y no lo he verificado en el repo (la spec de la interfaz F1 cubre solo error con reintento). Propuesta: carga, vacío, error con reintento, sesión caducada, sin conexión, correcto.
2. **Tiempo de inactividad**: propuesta 15 min, configurable.
3. **Rotación de logs**: propuesta 1 MB × 5 ficheros, solo biblioteca estándar (`logging.handlers`).
4. **Binario y Tauri (E10-07/08)**: PyInstaller y Tauri son dependencias y toolchains nuevas (Rust) → ADR `type: architecture` y HALT hasta aceptarlos. Propuesta: planificarlos como opcionales y ejecutar solo E10-01 a E10-06 sin intervención; E10-07/08 tras ADR.
5. **Firma y notarización (E10-09)**: requiere cuenta de desarrollador y credenciales (H-11): solo guion y prueba en seco; la firma real no la ejecuta ningún agente (Art. VIII).
6. **Copia de la carpeta de trabajo**: depende de si E4-03 (historial con git) basta como copia o se exige archivo aparte. Propuesta: archivo `tar.gz` de configuración + `git bundle` del historial.
7. **Bloqueo**: la UI de sesión caducada de F2 (E3-17, mitad UI) se reutiliza; la distinción bloqueo/caducidad depende de la spec de E3. Propuesta: mismo componente, otro mensaje.
8. **Dónde sirve la API la interfaz**: propuesta `StaticFiles` del marco ya elegido (ADR-0008) sobre `apps/web/dist`; ruta `/api` se mantiene (como `VITE_API_URL=/api` en `scripts/demo_api.sh`).
9. **Tamaño**: 10 tareas.

## 10. Tareas del backlog descartadas o fusionadas

- E10-05 depende de E2-07 (base de interfaz, hecha en F1) y E2-03 (API local, hecha en SPEC-API-2): ambas ya cumplidas; solo queda servir lo compilado.
- E10-06 reutiliza el patrón de `scripts/demo_api.sh` (arranque + limpieza de procesos); no se reescribe, se generaliza.
- E10-01: el estado de error con reintento ya existe (spec F1); queda la auditoría de las 13 rutas, no su implementación.
- E10-03: la redacción de tokens en el transporte ADO (E4-05) y en la API (SPEC-API-2) existe o llega con E4; aquí solo rotación y prueba de fugas.

## 11. Solape con APS-Framework/sdk-mcp-server

No hemos podido leer ese repositorio; todo lo siguiente es hipótesis, no hecho. Un servidor MCP de ese nombre podría solapar con: redacción de logs y rotación (E10-03), lanzador/arranque de proceso (E10-06) y empaquetado del núcleo (E10-07). Es improbable que cubra bloqueo por inactividad de la consola, auditoría de pantallas, ni envoltorio de escritorio. Tareas marcadas `blocked_by: analisis-sdk-mcp`: T-HAR-103, T-HAR-106, T-HAR-107.

## 12. Ficheros compartidos

Probables conflictos con otras épicas: `pyproject.toml`, `uv.lock` (T-HAR-106/107 si añaden dependencias o `[project.scripts]`), `.importlinter` (protegido; solo si un paquete nuevo), `docs/api/openapi.json` (rutas de copia/restauración, T-HAR-104), `package.json` (scripts), `apps/web/src/app/` (composición: bloqueo, rutas), `apps/web/src/access/` (E3), `packages/adopm_api/` (middleware de sesión, E3/E2), `scripts/`, `CURRENT_STATE.md`. Los protegidos requieren aprobación expresa de Alfred por tarea (HARNESS §0; precedente SPEC-API-2 §9.5).
