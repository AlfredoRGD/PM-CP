---
id: SPEC-AUTH-1
title: Autenticación y conexiones (E3)
status: approved
approved_by: Alfred (tarjeta de decisión, hilo del proyecto, cmsg_01HU1tDAaYatWy1GX5HZC9Lb77WFxosh5kBrMRzw5hBZ4e, opción "Aprobar oleada 1: E3, E4, E5")
approved_at: 2026-12-14T21:23:13Z
bounded_context: access
risk: medium
controls: []
---

# Autenticación y conexiones (E3)

## 1. Problem and outcome

La consola solo conoce una sesión de demostración (SPEC-API-2) y las operaciones `access.list`, `access.check`, `access.saveJiraToken` y `access.saveEntraIds` responden «no implementado». Al terminar, el núcleo Python tiene un proveedor de credenciales conmutable (demostración o real) tras un mismo puerto, caché de tokens cifrada, credencial de Jira en el llavero del sistema, PAT de reserva, comprobación de conexiones con motivo de fallo, token de escritura ligado a un plan y cierre de sesión que no deja token recuperable. La API y la consola exponen conexiones y pruebas de conexión contra el simulador. El inicio de sesión real (H-05/H-06) lo hace Alfred; los agentes solo usan dobles y el simulador (Art. VIII).

Origen: backlog E3 (`docs/backlog/plan-original-215.md` E3-01 a E3-18).

## 2. Actors

| Actor     | Role                                                                                      |
| --------- | ----------------------------------------------------------------------------------------- |
| Alfred    | Aprueba esta spec y los ADR; hace el inicio de sesión real (H-05/H-06) y valida V-02      |
| Consola   | Cliente de la API local (pantalla `/conexiones`)                                          |
| Simulador | Emisor de tokens y servidores ficticios para probar; nunca una organización real          |
| Agente    | Implementa con dobles de MSAL y de llavero; no lee ni usa credenciales reales (Art. VIII) |

## 3. Glossary delta

Se reutiliza «Conexión» (`docs/domain/ubiquitous-language.md`). Términos nuevos propuestos:

| Term                      | Definition                                                                                      | Context |
| ------------------------- | ----------------------------------------------------------------------------------------------- | ------- |
| Proveedor de credenciales | Implementación del puerto de credenciales: `demo` (simulador), `real` (Entra) o `pat`           | access  |
| Token de escritura        | Token de corta vida pedido para aplicar un plan concreto; no existe sin `plan_id` en aplicación | access  |
| Comprobación de conexión  | Prueba activa de una conexión que devuelve estado, latencia y motivo                            | access  |

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                                                                                |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-AUT-001 | The core shall obtain credentials through one port; when the configuration selects `demo` or `real`, the API shall work with either provider without code changes.                                                         |
| REQ-AUT-002 | The token cache shall be encrypted at rest through a replaceable persistence; no token shall be written in clear text to any file.                                                                                         |
| REQ-AUT-003 | When two Entra directories are configured, the core shall create one client per directory sharing one cache.                                                                                                               |
| REQ-AUT-004 | When a token is needed, the core shall try silent acquisition first and then interactive sign-in, with a timeout and cancellation; the three outcomes (success, cancelled, timed out) shall be distinguishable.            |
| REQ-AUT-005 | When a write token is requested for a plan being applied, the core shall issue it bound to that plan id; if no plan is being applied, then it shall raise an error.                                                        |
| REQ-AUT-006 | The core shall read the Jira credential from the operating-system keychain with its expiry date; if it is missing or expired, then the connection shall report it as such.                                                 |
| REQ-AUT-007 | Where an organisation is configured in `pat` mode, the core shall use a personal access token for it; changing the mode in the configuration shall change the provider.                                                    |
| REQ-AUT-008 | When a connection is checked, the core shall return status, latency and reason, distinguishing at least `expired`, `denied`, `offline` and `unverified`.                                                                   |
| REQ-AUT-009 | If a connection needed by an operation is not usable, then the operation shall not start.                                                                                                                                  |
| REQ-AUT-010 | When the user signs out, the core shall delete the cache and the in-memory tokens; no recoverable token shall remain.                                                                                                      |
| REQ-AUT-011 | The `adopm auth status`, `login` and `logout` commands shall report and change the authentication state without printing any token.                                                                                        |
| REQ-AUT-012 | When the console lists or checks connections, the API shall answer `access.list` and `access.check` in the shape of the connections port; no token appears in any response or log.                                         |
| REQ-AUT-013 | When the user saves the Jira token or the Entra identifiers, the API shall send the token to the keychain and the identifiers to the configuration, validated against its schema; the token shall never touch disk or log. |
| REQ-AUT-014 | Where the console uses the API and a real sign-in is configured, sign-in shall open the browser and wait; success, cancellation and timeout shall each show their own message.                                             |
| REQ-AUT-015 | When the session expires on a screen served by the API, the console shall ask to sign in again in place and return to the same screen (extends ACC-002 to a real expiry).                                                  |
| REQ-AUT-016 | The epic report shall list the differences with the prototype, and `just smoke-auth` shall run the guided real sign-in checklist for Alfred (V-02, H-05, H-06) without any agent holding a credential.                     |

## 5. Acceptance criteria

### REQ-AUT-001

- Given `demo` or `real` (with doubles), When the API starts, Then the same session and connection tests pass with both.

### REQ-AUT-002

- Given an in-memory persistence, Then tokens round-trip; Given the file persistence, Then the stored bytes contain no token text.

### REQ-AUT-003

- Given two directories, Then two clients are built and both use the same cache.

### REQ-AUT-004

- Given a MSAL double, Then silent success, interactive success, cancellation and timeout each yield their own outcome.

### REQ-AUT-005

- Given no plan in apply state, When a write token is requested, Then an error is raised; Given a plan id, Then the token is bound to it and rejected for another plan.

### REQ-AUT-006

- Given an in-memory keychain, Then present, absent and expired credentials give three distinct results.

### REQ-AUT-007

- Given the mode changed to `pat` in the configuration, Then the provider for that organisation changes.

### REQ-AUT-008

- Given the simulator, Then four forced failures give `expired`, `denied`, `offline` and `unverified`, each with a reason and latency.

### REQ-AUT-009

- Given a down connection, Then a test operation decorated with the check does not start.

### REQ-AUT-010

- Given a signed-in state, When signing out, Then cache file and memory hold no token.

### REQ-AUT-011

- Given each command, Then output and exit code match the state and contain no token.

### REQ-AUT-012

- Given the API against the simulator, Then both operations validate against the contract schema and the logs contain no token.

### REQ-AUT-013

- Given a saved token, Then it appears in no file or log; Given saved identifiers, Then the file validates against its schema.

### REQ-AUT-014

- Given doubles, Then success, cancellation and timeout show different messages.

### REQ-AUT-015

- Given a provoked expiry, Then the dialog appears over the same route and, after signing in, the route and its state are kept.

### REQ-AUT-016

- Given the report validator, Then it passes; the smoke script prints the H-05/H-06 steps and runs no real call by itself.

## 6. Non-functional requirements

- Tests use the simulator and doubles only; no network outside the machine, no real tenant.
- Comprobación de conexión p95 ≤ 2 s contra el simulador.
- No token, PAT or secret in logs, responses, fixtures or the repository (`pnpm secrets`).
- Jira has no write path (Art. VII); every ADO write still goes through a `PlanRequest` (Art. VI); the write token adds no new write route.

## 7. Out of scope

Lectores de Azure DevOps y Jira más allá de la comprobación (E4). Aplicar planes (E5); aquí solo el token de escritura. Bloqueo por inactividad (E10-02). Multiusuario y roles. Cualquier uso de credenciales reales por un agente.

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. **Dependencias nuevas** (`msal`, `msal-extensions`, `keyring`, y posible `cryptography`): requieren ADR y tarea `type: architecture` (HARNESS §4). Propuesta: ADR-0009 propuesto en T-AUT-101; Alfred lo acepta antes de T-AUT-102 en adelante.
2. **Ubicación del puerto de credenciales**: `adopm_core` hoy solo tiene `projects.py` (no existe `ports.py`). Propuesta: `adopm_core/credentials.py` (puerto) e implementaciones en un paquete nuevo `adopm_auth`; un paquete nuevo toca `pyproject.toml`, `.importlinter` y `uv.lock` (protegidos). Alternativa: dentro de `adopm_api`, sin paquete nuevo. Propuesta por defecto: paquete `adopm_auth`.
3. **Cuatro motivos de fallo**: se toman los estados que ya modela la consola (`expired`, `denied`, `offline`, `unverified`; `apps/web/src/access/domain/connection.ts`). Propuesta: mantenerlos.
4. **Dónde vive la configuración** (identificadores de Entra, modo por organización): no hay fichero definido en el repo. Propuesta: fichero de configuración local fuera del repositorio con esquema en `schemas/`; formato por decidir en T-AUT-110.
5. **Inicio de sesión interactivo**: flujo de navegador local con puerto de retorno frente a código de dispositivo. Propuesta: navegador (H-05).
6. **Fuga de token del simulador**: la aclaración de SPEC-API-2 (§9) mantiene el token de lectura en memoria por sesión; E3 debe reutilizarlo vía el proveedor `demo`, no duplicarlo.
7. **Orden con otras épicas**: E5-14 (token de escritura) y E10-02 dependen de E3-05 y E3-17.
8. **Códigos del inicio de sesión real (REQ-AUT-014)**: T-AUT-114 responde 409 `sign_in_cancelled` si cancelas en el navegador y 504 `sign_in_timeout` si no responde a tiempo; aún no constan en `docs/api/openapi.json` porque el inicio real no está conectado (H-05). Propuesta: documentarlos al conectar el inicio real y confirmar los códigos.

## 10. Backlog ya cubierto o fusionado

- **E3-13** (pantalla `/conexiones`): existe desde F1 (`apps/web/src/access/ui/ConnectionsPage.tsx`, UI-006); solo se conecta a la API (T-AUT-112).
- **E3-14 y E3-15** (asistentes de Entra y de Jira): existen en demo (`ConnectionSetup.tsx`, ACC-001); solo se conectan a la API (T-AUT-113).
- **E3-17** (sesión caducada en línea): el diálogo existe (`SessionExpiredDialog.tsx`, ACC-002); queda la caducidad real (T-AUT-114).
- **E3-12** (rutas): las operaciones ya existen reservadas como «no implementado» (`packages/adopm_api/.../reserved_routes.py`); pasan a implementadas.
- **E3-02+E3-03** se fusionan (T-AUT-103); **E3-06+E3-07** se fusionan (T-AUT-106); **E3-09** se fusiona con **E3-08** (T-AUT-108); **E3-18** se fusiona con el cierre (T-AUT-115).

## 11. Solape con APS-Framework/sdk-mcp-server

No hemos podido leer ese repositorio todavía. Todo lo que sigue es **hipótesis**: un servidor MCP con ese nombre podría ya cubrir (a) caché de tokens y cliente de Entra por directorio (REQ-AUT-002/003/004), (b) lectura de credenciales de llavero (REQ-AUT-006), (c) comprobación de conexiones (REQ-AUT-008). Las tareas con solape plausible llevan `blocked_by: analisis-sdk-mcp` y no deben ejecutarse hasta el análisis. Las de la consola, la API, los comandos y la restricción por plan (REQ-AUT-005) se consideran propias.

## 12. Ficheros compartidos

Probables conflictos con otras épicas: `pyproject.toml`, `uv.lock`, `.importlinter` (protegidos), `docs/api/openapi.json` y `apps/web/src/app/api-client/` (cliente generado), `packages/adopm_api/src/adopm_api/app.py` y `reserved_routes.py`, composición `apps/web/src/app/` (servicios y proveedores), `apps/web/src/access/infrastructure/httpAccess.ts`, `docs/domain/ubiquitous-language.md` (solo añadir líneas), `docs/status/mapa.json`.
