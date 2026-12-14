---
id: SPEC-PY-1
title: Cimientos del núcleo Python (E0, parte Python)
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbR7zV45H7gfd8kn1x5VcBR7, option "Aprobar y seguir")
approved_at: 2026-12-14T12:53:59Z
bounded_context: core
risk: medium
controls: []
---

# Cimientos del núcleo Python (E0, parte Python)

## 1. Problem and outcome

La consola ya habla con su API local mediante un contrato (SPEC-API-1), pero el núcleo que debe cumplirlo no existe. Antes de escribir reglas o clientes, el núcleo necesita el mismo suelo que el frontal: un espacio de trabajo reproducible, comprobaciones automáticas que fallen ante un error sembrado, reglas de dependencia entre paquetes y esquemas para todo fichero de configuración. Al terminar, cualquier tarea de E1–E10 en Python empieza en verde y no puede saltarse las reglas.

Origen: backlog E0 (`docs/backlog/plan-original-215.md`, E0-02, E0-04 a E0-08, E0-18 a E0-23); Alfred, 2026-12-14: "continúa".

## 2. Actors

| Actor  | Role                                                                        |
| ------ | --------------------------------------------------------------------------- |
| Alfred | Aprueba esta spec y ADR-0006; no lee código, ve las comprobaciones en verde |
| Agente | Implementa las tareas de E1–E10 sobre estos cimientos                       |

## 3. Glossary delta

| Term    | Definition                                                                       | Context |
| ------- | -------------------------------------------------------------------------------- | ------- |
| Núcleo  | Parte del sistema que contiene las reglas, los lectores y el carril de escritura | core    |
| Esquema | Definición de la forma válida de un fichero de configuración                     | core    |

## 4. Requirements (EARS)

| ID         | Requirement                                                                                                                                                                                              |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-PY-001 | The workspace shall install from its lockfile with one command and every core package shall import without error.                                                                                        |
| REQ-PY-002 | The single check command shall run format, lint, strict types and tests of the core, and shall fail when an error of each kind is seeded.                                                                |
| REQ-PY-003 | If a package imports another package that the dependency rules forbid, then the check shall fail naming both.                                                                                            |
| REQ-PY-004 | The tests shall report coverage per package and shall fail when the rules package is below 90 %.                                                                                                         |
| REQ-PY-005 | Each configuration kind (organisations, projects, dictionary, field map, links and pending, plan and audit) shall have a schema with one valid and one invalid example, and the check shall verify both. |
| REQ-PY-006 | The Jira reader package shall expose no operation that writes, and the check shall fail if one appears.                                                                                                  |

## 5. Acceptance criteria

### REQ-PY-001

- Given a clean clone, When the install command runs, Then it finishes without error and importing each of the six packages works.

### REQ-PY-002

- Given a seeded format error, lint error, type error or failing test, Then the check fails; without it, the check passes.

### REQ-PY-003

- Given the rules package importing the API package, Then the check fails and names both.

### REQ-PY-004

- Given the test run, Then coverage appears per package; Given the rules package below 90 %, Then the run fails.

### REQ-PY-005

- Given each schema, Then its valid example passes and its invalid example fails with the path of the wrong field.

### REQ-PY-006

- Given a method named like a write added to the Jira reader, Then the check fails naming it.

## 6. Non-functional requirements

- Development tools only; no runtime service. No network access to Azure DevOps or Jira. No credentials.

## 7. Out of scope

Inventory of earlier `adopm` code (E0-01, needs Alfred's H-03). Pre-commit and pre-push hooks (E0-09/E0-10) and `adopm init` (E0-25): next spec. Any rule, reader or API code (E1+).

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

- Ninguna. Spec y ADR-0006 aprobados por Alfred el 2026-12-14 (ver `approved_by`), incluido el paso de CI.
