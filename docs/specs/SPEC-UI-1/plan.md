---
spec: SPEC-UI-1
status: draft
approved_by:
adrs: [ADR-0002, ADR-0003, ADR-0004]
---

# Plan — Consola en modo demostración

## 0. Constitution check

| Article                  | Compliant | Note                                                                                 |
| ------------------------ | --------- | ------------------------------------------------------------------------------------ |
| I Spec precedes code     | Partly    | Code preceded the formal spec by Alfred's instruction; spec pending approval at V-01 |
| III Dependency rule      | ✓         | `pnpm arch`, negative controls run for every rule                                    |
| IV Ubiquitous language   | ✓         | glossary seeded                                                                      |
| VI Write safety          | ✓         | every operation ends in `useRequestPlan`; canary gated by review                     |
| VII Jira read-only       | ✓         | `JiraLinkPort` has no write method                                                   |
| VIII No real credentials | ✓         | demo adapters only; secret scan in CI                                                |

## 1. Stack

React 19, Vite 8, TypeScript 6.0 (ADR-0004), Fluent UI v9 `teamsLightTheme` (Alfred's "Microsoft Teams" design system), react-router 8, TanStack Query 5, Vitest 5 + Testing Library, dependency-cruiser.

## 2. Structure

Per bounded context: `domain/` (pure rules) · `application/ports.ts` (contract) · `ui/` · `infrastructure/demo*.ts` · `published/`. Composition root `app/` picks demo services; later an HTTP implementation of the same `Services` interface (ADR-0002).

## 3. Demo scenarios (URL)

- `?sesion=1` start signed in.
- `?escenario=token-caducado` Jira token expired.
- Tests override any port through `renderApp(route, overrides)`.

## 4. Verification

`pnpm check` (format, lint, types, arch, tests, no-suppress) + `pnpm coverage` (domain/application ≥ 90 %) + `pnpm secrets`.
