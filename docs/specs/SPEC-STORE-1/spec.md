---
id: SPEC-STORE-1
title: Almacén de configuración, clientes de lectura y alta de proyecto (E4)
status: approved
approved_by: Alfred (tarjeta de decisión, hilo del proyecto, cmsg_01HU1tDAaYatWy1GX5HZC9Lb77WFxosh5kBrMRzw5hBZ4e, opción "Aprobar oleada 1: E3, E4, E5")
approved_at: 2026-12-14T21:23:13Z
bounded_context: app
risk: medium
controls: []
---

# Almacén de configuración, clientes de lectura y alta de proyecto (E4)

## 1. Problem and outcome

Hoy la API solo lista proyectos con un lector mínimo (`adopm_ado/projects.py`, `urllib`) y `adopm_store` está vacío: no hay lectura validada de la configuración, ni historial, ni lectores de ítems de Azure DevOps ni de Jira, ni forma de dar de alta un quinto proyecto. Al terminar, la configuración de `projects/`, `tenants/` etc. se lee y se guarda de forma validada, atómica y con historial; existen lectores de solo lectura contra el simulador (Azure DevOps con lotes, límite de peticiones y consultas tipadas; Jira con lista blanca de métodos); el descubrimiento propone un `projects/<proyecto>.yaml` como diferencia sin sobrescribir; y la consola ofrece un asistente de alta de proyecto de tres pasos y un inicio con resumen leído. Todo contra el simulador; el descubrimiento real queda como acción de Alfred (H-07).

Origen: backlog E4 (`docs/backlog/plan-original-215.md` E4-01 a E4-20); Alfred encarga el borrador, 2026-12-14. Termina en V-03.

## 2. Actors

| Actor     | Role                                                                                   |
| --------- | -------------------------------------------------------------------------------------- |
| Alfred    | Aprueba esta spec; valida el alta en la UI (V-03); lanza el descubrimiento real (H-07) |
| Consola   | Muestra el asistente de alta y el resumen por proyecto                                 |
| Simulador | Fuente de datos ficticios de Azure DevOps y Jira                                       |
| Agente    | Implementa las tareas; no usa credenciales ni tableros reales (Art. VIII)              |

## 3. Glossary delta

| Term           | Definition                                                                                              | Context   |
| -------------- | ------------------------------------------------------------------------------------------------------- | --------- |
| Almacén        | Carpeta de trabajo con la configuración en YAML, validada por esquema y versionada con git              | store     |
| Descubrimiento | Lectura de un sistema (Azure DevOps o Jira) que produce una propuesta de configuración, nunca un cambio | portfolio |
| Alta           | Proceso de tres pasos (organización, descubrimiento, aceptación) que incorpora un proyecto              | portfolio |

(`Proyecto` ya existe en el glosario, `docs/domain/ubiquitous-language.md` línea 7; se reutiliza.)

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                                                                       |
| ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-STO-001 | When the store loads a configuration file, it shall validate it against its schema in `schemas/`; if invalid, it shall fail naming the file path and the reason.                                                  |
| REQ-STO-002 | When the store saves a file, it shall write a temporary file and rename it; if the process is cut mid-write, no partial file shall remain at the target path.                                                     |
| REQ-STO-003 | When the store saves configuration, it shall create one git commit carrying the date and the reason; two saves shall produce two commits.                                                                         |
| REQ-STO-004 | When a project is requested by name, the store shall match only an exact alias; if the name is merely similar, it shall fail without choosing one.                                                                |
| REQ-STO-005 | The Azure DevOps transport shall set a timeout and a request identifier on every request and shall redact tokens from every log line.                                                                             |
| REQ-STO-006 | When reading work items, the Azure DevOps reader shall read them in batches and shall complete a read of 450 items.                                                                                               |
| REQ-STO-007 | While the simulator's rate limiting is enabled, the Azure DevOps reader shall wait the `Retry-After` time on a 429 answer, read the limit headers, and complete.                                                  |
| REQ-STO-008 | The query builder shall produce the query text for a given iteration, states, types and assignee, and shall reject any filter outside that subset.                                                                |
| REQ-STO-009 | The Jira transport shall allow only reading methods on an allow-list of routes; if a call would write, it shall fail before leaving the client (Art. VII).                                                        |
| REQ-STO-010 | The Jira reader shall walk search results page by page with `nextPageToken` and shall read issues, statuses, priorities, types, fields and sprints.                                                               |
| REQ-STO-011 | When a response from Azure DevOps or Jira is read, the reader shall return domain models; no raw response shall cross the port.                                                                                   |
| REQ-STO-012 | When discovery runs on an Azure DevOps project, it shall propose `projects/<project>.yaml` as a difference that validates; it shall never overwrite an existing file.                                             |
| REQ-STO-013 | When discovery runs on Jira, it shall report statuses, priorities, types and fields read; the report of the simulator shall match its seed.                                                                       |
| REQ-STO-014 | The API shall expose the onboarding routes (organisation, discovery, acceptance); acceptance shall save the proposal through the store; a state not read shall never be guessed (JIR-002).                        |
| REQ-STO-015 | The console shall offer a three-step project onboarding with the difference in view; accepting a fifth project shall make it appear in the project list.                                                          |
| REQ-STO-016 | When the console asks for a project summary, the API shall return it with the current sprint, and the home screen shall use it; if the API fails, the screen shall show the error with retry and no example data. |
| REQ-STO-017 | The epic report shall list differences with the prototype and warn that V-03 awaits Alfred; real discovery shall be left to Alfred (H-07) and never run by an agent.                                              |

## 5. Acceptance criteria

### REQ-STO-001

- Given a file that breaks its schema, Then the error contains its path and the reason; Given a valid example from `schemas/examples/*.valid.yaml`, Then it loads.

### REQ-STO-002

- Given a cut provoked between the temporary write and the rename, Then the target holds the previous content or does not exist, and no temporary file is read as configuration.

### REQ-STO-003

- Given two consecutive saves, Then `git log` of the store shows two commits whose messages carry date and reason.

### REQ-STO-004

- Given the alias `cs-level`, Then it resolves; Given `cs level` or `cs-levl`, Then the answer is an error naming the exact aliases.

### REQ-STO-005

- Given the captured test logs of a request with a token, Then the token never appears; Given a slow simulator, Then the call ends by timeout; Given a request, Then it carries an identifier.

### REQ-STO-006

- Given the simulator with a generated set of 450 items (see §9.4), Then all 450 are returned in batches of at most 200 (the simulator's limit, `tools/sim/ado/items.py`).

### REQ-STO-007

- Given rate limiting enabled in the simulator, Then the reader waits and completes; Given limiting disabled, Then no wait occurs.

### REQ-STO-008

- Given four reference filters, Then each text equals its expected text; Given a filter outside the subset allowed by SIM-003, Then it is rejected before sending.

### REQ-STO-009

- Given an attempt with POST, PUT, PATCH or DELETE or a route outside the list, Then it fails locally and no request is sent (the simulator's write counter stays at zero, véase SPEC-SIM-1).

### REQ-STO-010

- Given the simulator with search results over three pages, Then all are read; each metadata read has its test.

### REQ-STO-011

- Given responses taken from the seed, Then the reader returns domain models; Given an unknown field in the response, Then it is ignored or reported, not returned raw.

### REQ-STO-012

- Given a simulator project, Then the proposal validates against `schemas/project.schema.json`; Given an existing `projects/<project>.yaml`, Then the proposal is a difference and the file is unchanged.

### REQ-STO-013

- Given the Jira simulator, Then the report lists its seed's statuses, priorities, types and fields.

### REQ-STO-014

- Given the API tests, Then each onboarding route answers; Given acceptance, Then the file exists, validates and a commit exists; Given a state not classified, Then acceptance is refused.

### REQ-STO-015

- Given the console against the API and simulator, Then the three steps show the difference and accepting adds a fifth project to the home list.

### REQ-STO-016

- Given a project, Then its summary names the current sprint; Given the API stopped, Then the home shows the error with retry.

### REQ-STO-017

- Given the report, Then the validator passes and the V-03 notice is present; `just smoke-discover` (or its equivalent in this repo, §9.6) targets the simulator by default.

## 6. Non-functional requirements

- Local only; no real organisation, credentials or network (Art. VIII). Tokens come from the simulator's issuer.
- No code path writes to Jira (Art. VII). Azure DevOps is only read in E4; the only writes are to the local store (configuration files), never to ADO (Art. VI untouched).
- Layer rules (`.importlinter`): `adopm_store` imports only `adopm_core`; `adopm_ado` and `adopm_jira` import only `adopm_core`; `adopm_api` composes; nobody imports `tools/`.
- Each function within the repo's complexity limits; tasks ≤ 300 changed lines.

## 7. Out of scope

Real credentials, sign-in and the credential provider (E3). Write rail, plans and audit (E5). Sprint, capacity and delivery logic (E6+). Jira matching, dictionary and field-map content (E7; E4 only reports what Jira has). Real discovery (H-07).

## 8. Clarifications

| Date       | Question                                                                         | Answer                                                                                                                                                                                                                                                           | By                          |
| ---------- | -------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------- |
| 2026-12-16 | ¿Qué valores pone el descubrimiento en `projects/<proyecto>.yaml`? (REQ-STO-012) | Fichero nuevo: `id` = nombre en minúsculas con guiones, `aliases` = [nombre], sin `capabilities`, `write_enabled: false`; el `tenant` lo da el paso 1 del alta, nunca se deriva. Fichero existente: solo se refrescan los `states` leídos; el resto se conserva. | Alfred (tarjeta, «procede») |

## 9. Open questions

1. **Dependencias nuevas** (`pyyaml` y `jsonschema` hoy solo en `dev`; `httpx` ya aceptado por ADR-0008 solo para `adopm_api`): `adopm_store` y los lectores necesitan YAML, esquemas y HTTP en tiempo de ejecución. Propuesta: un ADR nuevo (T-STO-401, `type: architecture`) que los declare para `adopm_store`/`adopm_ado`/`adopm_jira`; alternativa para HTTP: mantener `urllib` como hoy. Por defecto: `httpx` en `adopm_ado` y `adopm_jira`.
2. **Dependencia de modelos E2-01/E2-02**: el plan original da por hechos puertos y modelos de ítem e iteración; en el repo solo existe `Project`/`ProjectReader` (`adopm_core/projects.py`). Propuesta: T-STO-412 crea los modelos mínimos de ítem e iteración en `adopm_core`, sin puertos de escritura.
3. **Git en el almacén**: se usa el binario `git` del sistema por `subprocess` (sin dependencia). Si no está, error explícito. Propuesta por defecto: sí.
4. **450 ítems**: la semilla actual no los tiene (`tools/sim/seed/seed.json`). Propuesta: un generador en la prueba (fixture), sin ampliar la semilla; si se ampliase la semilla, es tarea de otra spec (SPEC-SIM-1).
5. **Credenciales del transporte**: sin proveedor de credenciales (E3-01), el transporte recibe el token por parámetro (patrón de `AdoProjectReader`). Propuesta: así hasta E3.
6. **`just smoke-discover`**: no se verificó que el repo use `just`; hoy hay `pnpm` y `scripts/`. Propuesta: `scripts/smoke_discover.sh` + alias `pnpm smoke:discover`.
7. **Rutas nuevas** (`/onboarding/*`, `/projects/{id}/summary`) no están en `docs/api/openapi.json` (verificado: no constan). Propuesta: ampliar el contrato en T-STO-416/418 y regenerar el cliente (API-011/012).
8. **Tamaño**: 20 tareas, una por fila del backlog.

## 10. Backlog tasks dropped, merged or reduced

- E4-05 (transporte): `httpx` ya fue aceptado en ADR-0008 y el lector mínimo existe con `urllib`; se mantiene como tarea (timeouts, identificador, redacción) y reemplaza ese lector en T-STO-412.
- E4-19 (inicio con datos leídos): F2/E2 ya llevan el inicio a `portfolio.listProjects` por la API (SPEC-API-2, API-009/013); queda reducida a consumir el resumen (T-STO-419).
- E4-01 depende de E0-25 (`adopm init`), que SPEC-PY-1 dejó fuera (§7); se asume el directorio de configuración dado por parámetro y se anota en §9.
- Resto de E4: sin cambios; ninguna fila queda suprimida.

## 11. Solape con APS-Framework/sdk-mcp-server

No podemos leer ese repositorio todavía. Todo lo que sigue es **hipótesis**: un servidor MCP con ese nombre podría ya cubrir (a) transporte y paginación de Azure DevOps (E4-05 a E4-08, E4-12), (b) lectura y búsqueda de Jira (E4-09 a E4-11, E4-13), (c) descubrimiento de metadatos (E4-14, E4-15). Es improbable que cubra el almacén YAML con esquema y git (E4-01 a E4-04), la lista blanca de solo lectura propia del proyecto ni el asistente de la consola (E4-16 a E4-20). Las tareas con solape plausible llevan `blocked_by: analisis-sdk-mcp` (tarea de análisis fuera de esta spec, a cargo de Alfred o de otro agente con acceso).

## 12. Ficheros compartidos

Probables conflictos con otras épicas: `pyproject.toml`, `uv.lock` (T-STO-401, 405, 409), `.importlinter` (protegido; posibles contratos para `adopm_store`/`adopm_jira`), `docs/api/openapi.json` y `apps/web/src/app/api-client/` generado (T-STO-416, 418), `packages/adopm_api/src/adopm_api/app.py` y `reserved_routes.py` (registro de rutas), composición del frontal en `apps/web/src/app/` y `docs/status/mapa.json` (pantalla `onboarding`), `package.json` (scripts), `docs/domain/ubiquitous-language.md` (solo anexos).
