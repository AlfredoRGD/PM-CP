---
id: SPEC-PY-2
title: Cierre de E0 — ganchos de commit y envío, y adopm init
status: draft
approved_by:
approved_at:
bounded_context: core
risk: low
controls: []
---

# Cierre de E0 — ganchos de commit y envío, y `adopm init`

## 1. Problem and outcome

Los cimientos del núcleo existen (SPEC-PY-1), pero nada impide hoy hacer un commit con un YAML de configuración inválido ni enviar código con pruebas en rojo, y no hay forma de crear la carpeta de trabajo que el núcleo leerá. Al terminar, un commit con un fichero de configuración inválido o con un secreto se rechaza, un envío con la comprobación completa en rojo se rechaza, y `adopm init` crea una carpeta de trabajo vacía y válida contra los esquemas. Con ello E0 queda cerrada.

Origen: backlog E0-09, E0-10, E0-24 y E0-25 (`docs/backlog/plan-original-215.md`); SPEC-PY-1 §7 los dejó para "la siguiente spec"; encargo de Alfred, 2026-12-14: "continúa con la implementación".

## 2. Actors

| Actor  | Role                                                                                           |
| ------ | ---------------------------------------------------------------------------------------------- |
| Alfred | Aprueba esta spec; ve el rechazo de un commit o envío defectuoso; ejecuta `adopm init` una vez |
| Agente | Trabaja siempre con los ganchos instalados y no puede saltárselos                              |

## 3. Glossary delta

| Term               | Definition                                                                                                                                                       | Context |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| Carpeta de trabajo | Carpeta local con la configuración de la consola (organizaciones, proyectos, diccionario, homologación, enlaces, pendientes) y sus carpetas de planes y registro | core    |
| Gancho             | Comprobación que Git ejecuta antes de aceptar un commit o un envío                                                                                               | core    |

## 4. Requirements (EARS)

| ID         | Requirement                                                                                                                                                                      |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| REQ-PY-007 | When a commit is made, the pre-commit hook shall run the fast checks (format, lint, secret scan, suppression scan) on the staged files and shall reject the commit if any fails. |
| REQ-PY-008 | When a commit stages a configuration file that does not validate against its schema, the pre-commit hook shall reject the commit and report the path of the wrong field.         |
| REQ-PY-009 | When a push is made, the pre-push hook shall run the full check (`pnpm check`) and shall reject the push if it fails.                                                            |
| REQ-PY-010 | One install command shall activate both hooks and the commit-message hook, and shall be safe to run again.                                                                       |
| REQ-PY-011 | When `adopm init <folder>` runs on a missing or empty folder, it shall create the working folder, and every file it creates shall validate against its schema.                   |
| REQ-PY-012 | If the target folder already contains files, then `adopm init` shall change nothing and shall say why.                                                                           |

## 5. Acceptance criteria

### REQ-PY-007

- Given a staged file with a format error, a lint error, a secret-like string or a suppression marker, When I commit, Then the commit is rejected naming the check; Given none of them, Then it passes.

### REQ-PY-008

- Given a staged configuration file that breaks its schema, When I commit, Then the commit is rejected with the path of the wrong field; Given a valid one, Then it passes.

### REQ-PY-009

- Given a failing test, When I push, Then the push is rejected; Given a green check, Then it goes through.

### REQ-PY-010

- Given a clean clone, When I run the install command, Then the three hooks are active; When I run it twice, Then nothing changes the second time.

### REQ-PY-011

- Given an empty temporary folder, When I run `adopm init` on it, Then it contains the folder structure and each configuration file validates against its schema; Given a missing folder, Then it is created.

### REQ-PY-012

- Given a folder with any file in it, When I run `adopm init`, Then no file is created or changed and the message says the folder is not empty.

## 6. Non-functional requirements

- Sin servicios ni red; no toca Azure DevOps ni Jira; no pide ni guarda credenciales (la carpeta creada no contiene secretos, solo referencias vacías).
- Los ganchos no se pueden saltar por descuido: `--no-verify` queda denegado a los agentes por `.claude/settings.json`; CI repite la comprobación completa.
- El gancho de commit tarda poco: solo mira los ficheros preparados.

## 7. Out of scope

Inventario del código previo de `adopm` (E0-01, necesita H-03). Cualquier regla, lector o API (E1+). Contenido real del diccionario y la homologación (H-09). `adopm init` no escribe credenciales ni conecta con ninguna organización.

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

1. **Herramienta de ganchos.** El backlog nombra `.pre-commit-config.yaml` (herramienta `pre-commit`). Propuesta: ganchos nativos de Git en `scripts/githooks/` activados con `core.hooksPath`, sin dependencia nueva (HARNESS §4 exige ADR para cada una y ya hay `scripts/commit-msg` y `scripts/secret_scan.sh` reutilizables). Alternativa: añadir `pre-commit` con su ADR. _Necesita decisión de Alfred._
2. **Dónde vive `adopm init`.** Propuesta: módulo `adopm_store.cli` con el comando `adopm` declarado en `packages/adopm_store/pyproject.toml` (el almacén ya es dueño de los esquemas y solo importa `adopm_core`, ADR-0006). Alternativa: `adopm_api`, descartada porque es de E2.
3. **Alcance de ficheros.** Las tareas necesitan `pyproject.toml` y posiblemente `uv.lock` (comando `adopm`) y `package.json` (scripts `hooks:install`). Como en SPEC-PY-1, su inclusión en `files:` requiere aprobación de Alfred.
4. **Contenido de la plantilla.** Propuesta: carpetas `tenants/`, `projects/`, `plans/`, `audit/` y ficheros vacíos válidos de diccionario, homologación, enlaces y pendientes, sin ejemplos reales. Si un esquema no admite el fichero vacío, es [NEEDS CLARIFICATION] de la tarea T-PY-008 (parar y preguntar, no adivinar).
