---
id: SPEC-API-2
title: API local y conexión de la consola con el simulador (E2)
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbGzQWVQR7AZJRRBkdWmL5ga, option "Aprobar con valores por defecto")
approved_at: 2026-12-14T18:30:01Z
bounded_context: app
risk: medium
controls: []
---

# API local y conexión de la consola con el simulador (E2)

## 1. Problem and outcome

El contrato de la API local existe (SPEC-API-1) y el simulador también (SPEC-SIM-1), pero no hay nada entre ellos: la consola solo funciona con datos de ejemplo del navegador. Al terminar, existe una API que solo atiende a la propia máquina, exige sesión, inicia y cierra sesión contra el emisor de tokens del simulador y lista los cuatro proyectos leídos del simulador; la consola entra y muestra esos proyectos a través de ella, con un solo comando y un aviso visible de demostración. El resto de operaciones del contrato quedan reservadas y responden «no implementado» (nunca datos inventados) hasta sus épicas (E3–E10).

Origen: backlog E2 (`docs/backlog/BACKLOG.md` fila 6; `docs/backlog/plan-original-215.md` E2-01 a E2-06 y E2-13 a E2-18; E2-07 a E2-12 ya cubiertos por F1/F2); Alfred, 2026-12-14: «sí».

## 2. Actors

| Actor     | Role                                                                          |
| --------- | ----------------------------------------------------------------------------- |
| Alfred    | Aprueba esta spec; valida la demo contra la API (V-xx); no lee código         |
| Consola   | Cliente de la API local                                                       |
| Simulador | Fuente de datos y emisor de tokens ficticios; nunca una organización real     |
| Agente    | Implementa las tareas; no usa credenciales reales ni tablero real (Art. VIII) |

## 3. Glossary delta

| Term            | Definition                                                                              | Context |
| --------------- | --------------------------------------------------------------------------------------- | ------- |
| Token de sesión | Valor que la consola presenta a la API local en cada petición; vive solo en memoria     | app     |
| No implementado | Respuesta explícita de una operación del contrato cuya épica aún no existe; sin datos   | app     |
| Modo demo-API   | Consola + API local + simulador arrancados juntos, con el aviso visible de demostración | app     |

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                                                                                           |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-API-006 | The local API shall listen only on the local machine address; when a request names any other host, it shall refuse it.                                                                                                                |
| REQ-API-007 | When a request other than the health check and the sign-in carries no valid session token, the API shall refuse it as unauthenticated.                                                                                                |
| REQ-API-008 | When the console signs in, the API shall obtain a token from the simulator's issuer and return a session token; when it signs out, that session token shall stop working. No issued token appears in any response or log.             |
| REQ-API-009 | When the console lists projects, the API shall return the four seeded projects read from the simulator, in the shape of the portfolio port.                                                                                           |
| REQ-API-010 | When a contract operation has no implementation yet, the API shall answer «no implementado» with the operation name and no data.                                                                                                      |
| REQ-API-011 | The contract document shall describe the response of every implemented operation, and the API's real answers shall be checked against it.                                                                                             |
| REQ-API-012 | The console's client types shall be generated from the contract document; if a route changes without regenerating, the check shall fail.                                                                                              |
| REQ-API-013 | Where the console is set to use the local API, sign-in, sign-out and the project list shall go through it; when the API does not answer or answers «no implementado», the screen shall show the error with retry and no example data. |
| REQ-API-014 | One command shall start the simulator, the API and the console; the console shall show the demonstration notice and the four projects.                                                                                                |
| REQ-API-015 | The evidence and accessibility checks shall cover the sign-in and home routes against the API with no serious violation, and the epic report shall list the differences with the prototype.                                           |

## 5. Acceptance criteria

### REQ-API-006

- Given the API started, Then a connection from another machine address is refused; Given a request whose host is not the local one, Then the answer is 403.

### REQ-API-007

- Given no token, a wrong token or an expired one, Then the answer is 401; the health check and sign-in answer without token.

### REQ-API-008

- Given a sign-in against the simulator, Then the response carries a session token and the current session is readable; Given a sign-out, Then the same token gets 401. Given the captured responses and logs, Then no simulator token appears.

### REQ-API-009

- Given the default seed, Then the list has four projects with the portfolio port's fields; Given the simulator stopped, Then the answer is an explicit error, not an empty list.

### REQ-API-010

- Given each contract operation not implemented in E2, Then the answer names the operation and carries no data.

### REQ-API-011

- Given the implemented operations, Then each real answer validates against its schema in the contract document; Given an answer that breaks its schema, Then the check fails.

### REQ-API-012

- Given a route changed in the contract document without regenerating the client, Then `pnpm check` fails naming it.

### REQ-API-013

- Given the console set to the API, Then it signs in and lists the four projects; Given the API stopped, Then the screen shows the error with a retry and no example project.

### REQ-API-014

- Given the one command, Then the home page loads with the demonstration notice and four rows (smoke test).

### REQ-API-015

- Given the evidence and accessibility scripts, Then each covered route yields an image and no serious violation; the report lists the differences and warns that V-01 awaits Alfred.

## 6. Non-functional requirements

- Local only (`127.0.0.1`); no real organisation, no real credentials, no outbound network. Tokens come from the simulator and are fake.
- The API never writes to Jira (Art. VII) and, in E2, never writes to Azure DevOps (no plan operation is implemented).
- The simulator is a dev/test tool: the API reaches it only over HTTP at a configured address, never by importing it.

## 7. Out of scope

Real credentials and real sign-in (E3). The reader beyond «list projects» (E4). Every other contract operation (E3–E10). Persistence of the session across restarts. A single process serving the compiled console (E10-05). Packaging.

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. **Marco web de la API**: `AGENTS.md` prevé un marco web de Python (ver plan); supone una dependencia nueva (ADR-0008 propuesto + cambio de `uv.lock`, tarea `type: architecture`). Alternativa: biblioteca estándar como en el simulador (sin dependencia; más código a mano, sin esquema OpenAPI generado). Propuesta por defecto: el marco previsto en `AGENTS.md`, porque REQ-API-011/012 piden esquemas y deriva comprobable.
2. **Alcance de «la demo funciona contra la API»**: el backlog lo promete, pero solo hay API para sesión y proyectos; las otras 22 operaciones dan «no implementado» (REQ-API-010) y sus pantallas mostrarán error con reintento (REQ-API-013). Propuesta por defecto: así, sin modo mixto API+demo, porque la constitución prohíbe mezclar datos inventados con reales en silencio. Alternativa: modo mixto explícito (pantallas sin API siguen en ejemplo con aviso por pantalla), coste mayor.
3. **Lector mínimo**: listar proyectos exige un lector de Azure DevOps (`adopm_ado`), hoy vacío. Propuesta: solo esa operación (E4 hace el resto) tras un puerto en `adopm_core`.
4. **Cliente generado**: propuesta `apps/web/src/app/api-client/` (tipos generados desde `docs/api/openapi.json`) en lugar de `libs/api-client` del plan original, que no existe en esta estructura.
5. **Ficheros protegidos**: `pyproject.toml`, `uv.lock`, `.importlinter` (autorizar a `adopm_api` a importar el lector y el emisor por HTTP, no `tools/`), `package.json`, y CI para el modo demo-API/evidencia. Cada ampliación necesita la aprobación expresa de Alfred (HARNESS §0; precedente SPEC-SIM-1 §9.2).
6. **Token de sesión**: propuesta de valor aleatorio en memoria enviado por cabecera `Authorization`, regenerado en cada arranque. La forma exacta de la cabecera del emisor del simulador se toma de `tools/sim/tokens` (no se asume aquí).
7. **Tamaño**: ~14 tareas (ver `tasks.md`).

### Resolución (2026-12-14, Alfred)

Aprobados los valores por defecto de §9. ADR-0008 se redacta como propuesta en T-API-101 y Alfred lo acepta aparte; los ficheros protegidos siguen requiriendo su aprobación expresa por tarea.

### Aclaración (2026-12-14, durante T-API-111)

Para listar proyectos, el simulador protegido de Azure DevOps exige un token de lectura. La API conserva en memoria, por sesión, el token de lectura que le da el emisor al iniciar sesión (nunca lo devuelve ni lo registra: REQ-API-008) y el lector lo envía como acceso básico. Esto sustituye la suposición de T-API-103 («se descarta en el acto»). Los cambios de `packages/adopm_api`, `packages/adopm_ado` y `tests/py/api` que lo implementan quedaron fuera de `files:` de T-API-111 y esperan la confirmación de Alfred.
