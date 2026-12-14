---
id: SPEC-STA-1
title: Panel de estado funcional (qué está completo y qué no)
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbDJeEkERqVsFs2JPF7KZHFE, option "Aprobar spec y package.json")
approved_at: 2026-12-14T20:46:01Z
bounded_context: app
risk: low
controls: []
---

# Panel de estado funcional

## 1. Problem and outcome

Alfred valida solo por pantalla y no lee código. Hoy no puede ver de un vistazo qué pantallas y qué operaciones de la API funcionan de verdad, cuáles solo con datos de ejemplo y cuáles no existen (de las 28 operaciones del contrato, solo 4 están implementadas; las otras 24 responden «no implementado»). Al terminar, `pnpm status` genera una página HTML en español, una fila por pantalla (13) y por operación (28), con estado **Completo / Parcial / Pendiente**, la validación V-xx que la cierra y el informe de aceptación que la respalda. El estado se **calcula** desde el repo; nada se escribe a mano salvo el registro de validaciones, que solo Alfred cambia.

Origen: petición de Alfred en el hilo del proyecto, 2026-12-14 («sí» a la propuesta del panel).

## 2. Actors

| Actor  | Role                                                                     |
| ------ | ------------------------------------------------------------------------ |
| Alfred | Abre la página, lee el estado, marca en el registro cada V-xx que valida |
| Agente | Mantiene el generador y el mapa pantalla→operaciones; nunca marca una V  |

## 3. Glossary delta

| Term                     | Definition                                                                                                             | Context |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------- | ------- |
| Estado funcional         | Completo, Parcial o Pendiente, calculado según §4                                                                      | app     |
| Registro de validaciones | Fichero `docs/status/validaciones.yaml` con cada V-xx: pendiente o validada, quién y cuándo. Solo lo edita una persona | app     |
| Mapa de estado           | Fichero `docs/status/mapa.yaml`: para cada pantalla, sus operaciones, su épica, su V-xx y su informe                   | app     |

## 4. Requirements (EARS)

Reglas de estado (definición única):

- **Operación**: _Pendiente_ si la API responde «no implementado»; _Parcial_ si está implementada pero su V-xx no está validada en el registro; _Completo_ si está implementada y su V-xx está validada.
- **Pantalla**: _Pendiente_ si no tiene prueba de demo ni captura; _Parcial_ si funciona en modo demo y alguna de sus operaciones no es Completo; _Completo_ si todas sus operaciones son Completo y su V-xx está validada.

| ID          | Requirement                                                                                                                                                                                        |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-STA-001 | When `pnpm status` runs, the system shall write one HTML page in Spanish with one row per screen route and one row per operation of `docs/api/openapi.json`, each with its state, V-xx and report. |
| REQ-STA-002 | The system shall derive each operation's implemented/not-implemented condition from the API's reserved-operations list and the contract, never from a hand-written status.                         |
| REQ-STA-003 | The system shall compute each state with the rules above; a V-xx is validated only if the validations register says so.                                                                            |
| REQ-STA-004 | If a screen route, an operation or a V-xx has no entry in the status map (or the map names one that does not exist), then the generator shall fail naming it.                                      |
| REQ-STA-005 | The system shall show per screen whether it has demo tests (a test whose name carries one of its REQ IDs) and a demo capture in `docs/evidence`, and link the acceptance report named in the map.  |
| REQ-STA-006 | `pnpm check` shall fail when the committed page differs from what the generator produces, so the page cannot go stale.                                                                             |
| REQ-STA-007 | The page shall be self-contained (no network, no script needed to read it), show a summary count per state, and state at its top what each state means.                                            |
| REQ-STA-008 | The generator shall never read or write the validations register's decisions: it only reads it; agents shall not set a V-xx as validated.                                                          |

## 5. Acceptance criteria

### REQ-STA-001

- Given the repo, When `pnpm status` runs, Then `docs/status/estado.html` has 13 screen rows and 28 operation rows (the counts come from the sources, not constants).

### REQ-STA-002

- Given the 4 operations not in the reserved list, Then they are implemented; Given a new operation added to the reserved list, Then it appears Pendiente without editing any status file.

### REQ-STA-003

- Given an implemented operation with V-xx pending, Then Parcial; Given the register marks it validated, Then Completo; Given a reserved operation, Then Pendiente whatever the register says.

### REQ-STA-004

- Given a route missing from the map, Then the generator exits non-zero naming the route; same for an operation, and for a V-xx absent from the register.

### REQ-STA-005

- Given a screen whose REQ IDs appear in test names and whose capture exists, Then the row says so with the report link; Given neither, Then it says «sin pruebas de demo».

### REQ-STA-006

- Given a source change (e.g. an operation moves out of the reserved list) without regenerating, Then `pnpm check` fails naming the page.

### REQ-STA-007

- Given the page opened from disk offline, Then every row and the legend are readable.

### REQ-STA-008

- Given the generator run, Then `docs/status/validaciones.yaml` is byte-identical afterwards.

## 6. Non-functional requirements

- Generación en menos de 5 s; sin dependencias nuevas (Node ≥ 22 y lo ya instalado).
- Texto en español claro, sin jerga de código; los identificadores técnicos van en segunda línea o en tooltip.

## 7. Out of scope

- Una pantalla dentro de la consola (puede venir después sobre el mismo generador).
- Medir la calidad de las pruebas; el panel solo dice si existen.
- Marcar V-xx automáticamente; validar con datos reales (H-xx).

## 8. Clarifications

| Date       | Question                                           | Answer                                                                                                                                                                                                                                                               | By                                        |
| ---------- | -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| 2026-12-14 | ¿Se puede tocar `package.json`?                    | Sí: scripts `status`, `status:check` y encadenarlos en `check`; además `test:status` para las pruebas del generador (§9.3).                                                                                                                                          | Alfred (tarjeta) / Claude (`test:status`) |
| 2026-12-14 | ¿Formato del mapa y del registro?                  | JSON (`mapa.json`, `validaciones.json`) en lugar de YAML: no hay lector YAML en Node sin dependencia nueva (§6). Donde esta spec dice `.yaml`, léase `.json`.                                                                                                        | Claude                                    |
| 2026-12-14 | ¿Se comprueba que exista la captura (REQ-STA-005)? | No: las capturas no se versionan (`docs/evidence/README.md`) y comprobarlas haría la página distinta por máquina (REQ-STA-006). La página cita el tablero (de `apps/web/e2e/screens.ts`) y `pnpm evidence`; «Pendiente» de una pantalla depende solo de las pruebas. | Claude                                    |
| 2026-12-14 | ¿Cuándo «tiene pruebas de demo»?                   | Cuando **todos** los REQ del mapa de la pantalla aparecen en nombres de prueba (más estricto que «alguno»; hoy no cambia ningún estado).                                                                                                                             | Claude                                    |

## 9. Open questions

1. **Cifras**: el contrato tiene **28** operaciones (4 implementadas, 24 «no implementado»), no 24/22 como se dijo; el panel usa las reales.
2. **Formato**: propuesta HTML estático (`docs/status/estado.html`, se abre con `pnpm status` + abrir el fichero); una página dentro de la consola queda fuera de alcance.
3. **Ficheros protegidos**: `package.json` (scripts `status`, `status:check`, y encadenar la comprobación en `check`). Necesita tu permiso expreso. No toca CI.
4. **Mapa pantalla→operaciones**: no se puede deducir del código sin análisis frágil; se escribe una vez a mano en `mapa.yaml` y el generador falla si falta algo (REQ-STA-004).
5. **Registro de validaciones**: se crea con las nueve V-xx en «pendiente». Solo tú las pasas a «validada» (REQ-STA-008).
6. **Tamaño**: 4 tareas (ver `tasks.md`).
