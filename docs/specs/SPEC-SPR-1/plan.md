---
spec: SPEC-SPR-1
status: draft
adrs: []
---

# Plan — Sprint contra la API (E6)

## 0. Constitution check

| Article              | Compliant | Justification                                                                                  |
| -------------------- | --------- | ---------------------------------------------------------------------------------------------- |
| I Spec precedes code | pendiente | Spec en borrador; sin `approved_by` no se ejecuta (G0)                                         |
| III Dependency rule  | sí        | Reglas puras en `adopm_core`; lectura en `adopm_ado`; rutas en `adopm_api`; sin import cruzado |
| VI Write safety      | sí        | Solo se construyen `PlanRequest`; aplicar es de E5                                             |
| VII Jira read-only   | sí        | Ningún camino toca Jira                                                                        |
| VIII Credenciales    | sí        | Solo simulador y escenarios                                                                    |

## 1. Bounded context and integration

Contexto `sprint`. Aguas arriba: lectores de Azure DevOps (E4) y tabla de personas (store). Aguas abajo: `change-plan` mediante los pasos `set_capacity`, `create_item`, `add_relation`, `create_iteration` y el constructor de planes (E5-02..09). Integración por puerto; el frontal ya define `SprintPort` (`apps/web/src/sprint/application/ports.ts`) y su contrato (`sprint.contract.ts`).

## 2. Domain model (núcleo Python)

Funciones puras en `packages/adopm_core/src/adopm_core/`: `capacity.py` (capacidad, balance, cruzada), `rollover.py` (selección, hijas, excepciones), `compose.py` (orden, acumulado, corte, encaje). Casos dorados reutilizados: `docs/golden/capacity.json` y `compose.json`. Objetos de parámetros cuando hay más de 3 entradas. Los planes se construyen con el constructor de E5-09.

## 3. Application / API

| Operación                                         | Ruta del contrato                                      | REQs              |
| ------------------------------------------------- | ------------------------------------------------------ | ----------------- |
| sprint.sprints                                    | `GET /sprint/{project}/sprints`                        | 004               |
| sprint.capacity                                   | `GET /sprint/{project}/sprints/{sprintId}/capacity`    | 004-007           |
| capacidad por persona                             | nueva, bajo `/sprint/capacity/people` (ver pregunta 1) | 006-007           |
| sprint.rolloverPreview                            | `GET /sprint/{project}/rollover-preview`               | 010-015           |
| sprint.composeInput                               | `GET /sprint/{project}/compose-input`                  | 017-020           |
| plan de arrastre, clonado, conformar, días libres | crean `PlanRequest` por las rutas de planes de E5-23   | 009, 012-014, 019 |

## 4. Adapters

Lectura en `adopm_ado` (capacidad e ítems por iteración); adaptador HTTP del frontal `apps/web/src/sprint/infrastructure/httpSprint.ts` ya existe y se ajusta al esquema. Sin dependencias nuevas, sin ADR.

## 5. Contracts

`docs/api/openapi.json`: añadir esquemas de respuesta de las cuatro operaciones y la de persona; regenerar cliente (`pnpm api:client`).

## 6. Test strategy

Pruebas de propiedades y casos dorados (cálculo), contra el simulador con escenarios `sprint-a-medias` y `capacidad-excedida` (`tools/sim/scenarios/`), contrato `SPRINT_CONTRACT` para el adaptador HTTP, UI con `renderApp`. Tests Python en `tests/py/sprint/`; nombres con el REQ.

## 7. Risks

Faltan modelos de ítem e iteración en el núcleo (solo existe `projects.py`): dependen de E4-12. Si el simulador no expone orden de backlog, HALT. Solape con el servidor MCP (sección 10 de la spec). Conflictos en `openapi.json` con E4/E5/E7.

## 8. Decisions

Ninguna nueva. Reutilizar el SDK MCP requeriría ADR (proposed) y HALT `architecture`.
