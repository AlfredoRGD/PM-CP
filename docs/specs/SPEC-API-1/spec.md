---
id: SPEC-API-1
title: Contrato entre la consola y su API local (F3)
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbP4o3Rvz22q6scgDVQaYqbo, option "Aprobar y ampliar alcance")
approved_at: 2026-12-14T09:51:54Z
bounded_context: access, portfolio, jira-link, sprint, delivery, change-plan, app
risk: medium
controls: []
---

# Contrato entre la consola y su API local (F3)

## 1. Problem and outcome

La consola funciona con datos de ejemplo detrás de un puerto por contexto (ADR-0002). Antes de construir el backend, ese contrato tiene que quedar fijado y comprobado por máquinas: qué operaciones existen, qué devuelven y qué no puede existir nunca (escribir en Jira, cambiar Azure DevOps sin plan). Al terminar, el backend tiene una especificación ejecutable que cumplir y la consola puede cambiar de datos de ejemplo a la API sin tocar ninguna pantalla.

Origen: backlog F3 (`docs/backlog/BACKLOG.md`); Alfred, 2026-12-14: "continúa con el desarrollo".

## 2. Actors

| Actor            | Role                                                                              |
| ---------------- | --------------------------------------------------------------------------------- |
| Alfred           | Aprueba el contrato; no lo lee como código, ve el resultado en las comprobaciones |
| Backend (futuro) | Debe cumplir el contrato                                                          |

## 3. Glossary delta

| Term        | Definition                                                                                 | Context |
| ----------- | ------------------------------------------------------------------------------------------ | ------- |
| Contrato    | Conjunto de operaciones de la API local y sus respuestas, derivado de los puertos          | app     |
| Caso dorado | Ejemplo fijo de entrada y resultado esperado de una regla, compartido por consola y núcleo | shared  |

## 4. Requirements (EARS)

| ID          | Requirement                                                                                                                                                                                              |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-API-001 | Each port shall have a contract suite that any adapter must pass; the example adapter shall pass it, and an adapter that breaks the contract shall fail it.                                              |
| REQ-API-002 | The contract document shall describe every port operation; if a port operation has no counterpart in the document, or the document has one no port uses, the check shall fail.                           |
| REQ-API-003 | The contract shall contain no operation that writes to Jira, and no operation that changes Azure DevOps outside the plan operations.                                                                     |
| REQ-API-004 | The rules for capacity, sprint composition, estimates, state comparison and delivery checks shall be verified against shared golden cases.                                                               |
| REQ-API-005 | Where the console is set to use the local API, every screen shall read and write through it; if the API does not answer, the screen shall show the error with retry and never fall back to example data. |

## 5. Acceptance criteria

### REQ-API-001

- Given the example adapters, When the contract suites run, Then all pass.
- Given an adapter whose list of projects returns an item without a name, Then its suite fails.

### REQ-API-002

- Given a port method with no operation in the contract document, Then the drift check fails naming it.

### REQ-API-003

- Given an operation under a Jira path with a method other than GET, Then the safety check fails.
- Given a non-GET Azure DevOps operation outside the plan operations, Then the safety check fails.

### REQ-API-004

- Given the golden cases, Then capacity, composition, estimates, comparison and delivery checks produce exactly the expected results (including 25 h spare, 136 h selected and 4 h margin).

### REQ-API-005

- Given the console set to the local API and the API down, When any screen opens, Then it shows the error with "Reintentar" and the demo notice is not shown.

## 6. Non-functional requirements

- No new runtime dependency. No network access to Azure DevOps or Jira from tests.

## 7. Out of scope

The backend itself (E0 Python, E1 simulator, E2 API). Authentication of the local API (E2-03).

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

- Ninguna. Aprobada por Alfred el 2026-12-14 (ver `approved_by`).
- Resuelta (Alfred, 2026-12-14, tarjeta de decisión): las pruebas de casos dorados van en `apps/web/src/test/golden/`; los casos siguen en `docs/golden/`.
- Resuelta (Alfred, 2026-12-14, tarjeta de decisión): el control de seguridad admite escrituras en `/dictionaries` (configuración de la consola), además de `/plans`, `/session` y `/connections`.
