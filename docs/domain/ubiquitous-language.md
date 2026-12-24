# Ubiquitous language

Shared vocabulary for conversation (Spanish, as the user speaks), specs, tests and code (English identifiers). Domain identifiers in `**/domain/**` use the code column. Add a term in the same commit that introduces the concept.

| Término (UI)             | Definition                                                                                      | Context     | Code identifier                    | PII         |
| ------------------------ | ----------------------------------------------------------------------------------------------- | ----------- | ---------------------------------- | ----------- |
| Proyecto                 | An ADO project (CS Level, Operations, I2, Airlines) with its org, aliases and capabilities      | portfolio   | `Project`, `ProjectKey`            | no          |
| Conexión                 | A credentialed link to an ADO org or Jira site, with a status                                   | access      | `Connection`, `ConnectionStatus`   | no          |
| Sesión                   | The signed-in state of the single user                                                          | access      | `Session`                          | yes (name)  |
| Ítem                     | A work item (PBI, Bug, Task, Delivery) in Azure DevOps                                          | shared      | `WorkItem`, `itemId`               | no          |
| Incidencia Jira          | An issue in Rambla's Jira; read-only                                                            | jira-link   | `JiraIssue`, `jiraKey`             | no          |
| Pareja                   | A confirmed Jira issue ↔ ADO item correspondence                                                | jira-link   | `Pair`, `confirmedPairs`           | no          |
| Candidato                | A proposed, not yet confirmed, pairing                                                          | jira-link   | `MatchCandidate`                   | no          |
| Diccionario de estados   | Maps each state on each side to a shared meaning                                                | jira-link   | `StateDictionary`                  | no          |
| Significado              | The shared meaning a state maps to (ordered)                                                    | jira-link   | `StateMeaning`                     | no          |
| Sin clasificar           | A state with no meaning yet; blocks comparison                                                  | jira-link   | `unclassified`                     | no          |
| Coherencia               | Whether both sides of a pair mean the same; else who is ahead                                   | jira-link   | `coherenceReport`, `compareStates` | no          |
| Homologación de campos   | Decided mapping between Jira and ADO fields                                                     | jira-link   | `FieldMap`, `FieldSituation`       | no          |
| Capacidad                | Hours a person/team can work in a sprint, net of days off                                       | sprint      | `capacityOf`, `PersonCapacity`     | yes (names) |
| Margen                   | Free hours minus selected hours                                                                 | sprint      | `marginHours`                      | no          |
| Conformar sprint         | Greedy cut of candidates by priority against free hours                                         | sprint      | `compose`, `Composition`           | no          |
| Estimación               | Proposed hours from the median of similar closed tasks                                          | sprint      | `estimateFrom`, `MIN_REFERENCES`   | no          |
| Delivery                 | ADO work item type grouping what goes to production                                             | delivery    | `Delivery`                         | no          |
| Desplegado               | ADO workflow state "Deployed"                                                                   | delivery    | `Deployed`                         | no          |
| Borrador de correo       | Draft email for a delivery, per audience (cliente/equipo)                                       | delivery    | `draftEmail`, `Audience`           | no          |
| Plan                     | Proposed set of changes; sends nothing until applied                                            | change-plan | `ChangePlan`, `PlanRequest`        | no          |
| Revisar                  | User confirmation that the plan was read; required before canary                                | change-plan | `reviewed`                         | no          |
| Canario                  | First single-item apply, verified before the rest                                               | change-plan | `canStartCanary`                   | no          |
| Caducidad                | Plan expiry, 60 minutes                                                                         | change-plan | `PLAN_TTL_MINUTES`, `isExpired`    | no          |
| Registro                 | Append-only audit log of applies                                                                | change-plan | `AuditEntry`, `outcomeOf`          | no          |
| Deshacer                 | Generate an inverse plan from an audit entry                                                    | change-plan | `undo`                             | no          |
| Modo demo                | Running with in-memory adapters, never real boards                                              | app         | `AppMode`, `demo`                  | no          |
| Identificadores de Entra | Directory (tenant) and application (client) ids of the app registration per ADO org; not secret | access      | `EntraIds`                         | no          |
| Recibo de guardado       | What the console keeps after saving a secret: only when it was saved                            | access      | `SecretReceipt`                    | no          |
| Escenario de ejemplo     | Named set of example data chosen from the page address                                          | app         | `ScenarioName`                     | no          |
| Contrato                 | Checks every adapter of a port must pass, example or real; returns what is wrong                | shared      | `Contract`                         | no          |
| Etapa requerida          | Stage a plan must be in for the next step of the write rail (canary, rest)                      | change-plan | `RailStep`, `canRun`               | no          |
| Núcleo                   | Python half that holds the rules, the readers and the write rail                                | core        | `adopm_core` … `adopm_api`         | no          |
| Esquema                  | Definition of the valid shape of a configuration file                                           | core        | `schemas/<kind>.schema.json`       | no          |
| Simulador                | Local servers imitating Azure DevOps, Jira and a token issuer with fictitious data              | core        | `tools/sim`                        | no          |
| Semilla                  | Fictitious data set the simulator starts from                                                   | core        | `tools/sim/seed`                   | no          |
| Escenario                | Named seed overlay reproducing a demo case (sprint a medias, parejas dudosas, …)                | core        | `tools/sim/scenarios`              | no          |
| Fallo provocado          | Error (cut, 500, delay, 429) the simulator gives on demand by a test header                     | core        | `x-sim-fail`                       | no          |
| Grabación anonimizada    | Recorded response with names and identifiers replaced                                           | core        | `tools/record.py`                  | no          |
| Acción manual Jira       | A Jira change the user makes by hand; Jira is read-only                                         | jira-link   | `manualJira`                       | no          |
| Descubrimiento           | Reading a system that yields a configuration proposal, never a change                           | portfolio   | `DiscoveredProject`                | no          |
| Propuesta de proyecto    | Proposed `projects/<project>.yaml` content with its difference; only acceptance saves it        | portfolio   | `ProjectProposal`, `FieldChange`   | no          |

Forbidden synonyms:

| Do not use                   | Use                                         |
| ---------------------------- | ------------------------------------------- |
| ticket, tarea (for any item) | ítem / `WorkItem` (Task is a specific type) |
| match, link (for confirmed)  | pareja / `Pair`                             |
| sync (for writes)            | plan + apply                                |

## Panel de estado funcional (app)

| Term                     | Definition                                                                                 |
| ------------------------ | ------------------------------------------------------------------------------------------ |
| Estado funcional         | Completo, Parcial o Pendiente de una pantalla u operación, calculado según SPEC-STA-1 §4   |
| Registro de validaciones | `docs/status/validaciones.json`: cada V-xx pendiente o validada; solo lo edita una persona |
| Mapa de estado           | `docs/status/mapa.json`: por pantalla, sus operaciones, épica, V-xx, informes y REQ        |
