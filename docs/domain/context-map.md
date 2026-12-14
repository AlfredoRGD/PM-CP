# Context map

Read-only for agents; changing a boundary is an ADR. Module path: `apps/web/src/<context>` (frontend), later `adopm/<context>` (Python core).

| Context     | Type       | Owns                            | Published contract                     |
| ----------- | ---------- | ------------------------------- | -------------------------------------- |
| access      | generic    | Session, Connection             | `access/published/ConnectionsSummary`  |
| portfolio   | supporting | Project                         | —                                      |
| jira-link   | core       | Pair, StateDictionary, FieldMap | —                                      |
| sprint      | core       | Capacity, Composition, Estimate | —                                      |
| delivery    | core       | Delivery check, email draft     | —                                      |
| change-plan | core       | ChangePlan, AuditEntry          | `change-plan/published/useRequestPlan` |
| shared      | kernel     | tone, hours, UI shell           | (imported freely, context-free)        |

## Relationships

| Upstream           | Downstream                  | Pattern                                              | Contract                                                             |
| ------------------ | --------------------------- | ---------------------------------------------------- | -------------------------------------------------------------------- |
| change-plan        | jira-link, sprint, delivery | Open Host Service                                    | `useRequestPlan(PlanRequest)` — every mutating screen ends in a plan |
| access             | portfolio                   | Published language                                   | `ConnectionsSummary`                                                 |
| Jira (client tool) | jira-link                   | Anti-corruption layer, Conformist on Jira, read-only | `JiraLinkPort`                                                       |
| Azure DevOps       | all                         | ACL via ports; backend later                         | `application/ports.ts` per context                                   |

## Rules

- No direct import across contexts (`no-cross-context-import`); only `<ctx>/published/`.
- Infrastructure (demo adapters, later HTTP adapters) is wired only in `app/` (composition root).
