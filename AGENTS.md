# AGENTS.md — Consola PM

Instructions for any coding agent. Humans: read `README.md`. Agents: this file, then `HARNESS.md` (binding), then `docs/constitution.md`, then `CURRENT_STATE.md`.

An explicit user instruction in chat overrides guidance here **but never** `HARNESS.md` or `docs/constitution.md`.

## 1. Project overview

- **Purpose:** single local console for Alfred (PM) to operate four Azure DevOps projects (CS Level/Rambla and Operations in org `airpricing`; I2 and Airlines in org Iberia Express) and Rambla's Jira (read-only): Jira↔ADO matching, state coherence via a dictionary, field homologation, capacity, sprint composition, task generation with estimates, delivery checks and email drafts. Every write to ADO goes through plan → review → canary → apply → verify → audit.
- **Bounded contexts:** access, portfolio, jira-link, sprint, delivery, change-plan (+ shared kernel) — `docs/domain/context-map.md`.
- **Autonomy level:** L3 unattended. Alfred validates only through the UI (V-xx) and provides access (H-xx). See `docs/backlog/BACKLOG.md`.
- **Status:** greenfield. Phase 1 = frontend in demo mode (in-memory adapters). Backend (FastAPI + Python `adopm` core) satisfies the frontend ports later (ADR-0002).

## 2. Repository map

```
apps/web/            React 19 + Vite + TS + Fluent UI v9 (teamsLightTheme)
  src/<context>/
    domain/          pure rules + tests (no framework)
    application/     ports.ts (the contract the backend must satisfy) + use cases
    ui/              React pages/components (adapters)
    infrastructure/  demo adapters (in-memory); later HTTP adapters
    published/       the only importable surface for other contexts
  src/shared/        context-free kernel (domain helpers, UI shell)
  src/app/           composition root: services, providers, routes
arch/                dependency-cruiser rules (protected)
docs/                constitution, domain, adr, specs, backlog, prototype (13 boards)
scripts/             gates and hooks
```

## 3. Commands (single source of truth — same strings in HARNESS.md, hooks and CI)

```
install:   pnpm install --frozen-lockfile
dev/demo:  pnpm dev                 # http://127.0.0.1:5173 — demo mode, no credentials
lint:      pnpm lint
format:    pnpm format
types:     pnpm types
test:      pnpm test
test:req:  pnpm test:req <REQ-ID>
arch:      pnpm arch
audit:     pnpm audit
coverage:  pnpm coverage
secrets:   pnpm secrets
check:     pnpm check               # format:check, lint, types, arch, test, no-suppress
gates:     scripts/gates.sh <TASK-ID>
```

## 4. How work flows (SDD)

`docs/constitution.md → docs/specs/<feature>/spec.md → plan.md (+ADRs) → tasks.md → implement (gated) → review`. Specs use EARS + `REQ-<CTX>-<n>`; tests carry the REQ ID in `describe`/`it`. Backlog and order: `docs/backlog/BACKLOG.md`.

## 5. Architecture rules

- Dependency rule per context: `infrastructure → ui → application → domain`; `domain` imports nothing outside itself and `shared/domain`. `application` cannot import React, Fluent, router or TanStack. Infrastructure is imported only by `app/`.
- Ports live in `application/ports.ts`, named by capability. They are **the API contract**: the backend adapter must pass the same contract tests as the demo adapter.
- Cross-context: only `<ctx>/published/`.
- Server state through TanStack Query hooks in `ui/`; no fetch in components.
- New dependency = ADR + `type: architecture` task.

## 6. Domain rules

- Identifiers per `docs/domain/ubiquitous-language.md`. UI copy in Spanish; code in English.
- Never guess a state mapping: an unclassified state blocks comparison (REQ-JIR-002).
- Jira has no write path. ADO mutations are expressed only as a `PlanRequest`.
- Pure functions with object parameters when > 3 inputs.

## 7. Code style

Four rules of simple design. ESLint enforces: complexity ≤ 10, depth ≤ 2, params ≤ 3, ≤ 40 lines per function in domain/application. No magic literals; comments say why. Prettier formats.

## 8. Working discipline (Karpathy)

Think before coding (cite spec/glossary in `Assumptions:`); simplicity first; surgical changes; goal-driven: red → green → gates.

## 9. Testing

Vitest + Testing Library (jsdom). Domain/application unit tests; UI integration tests through `renderApp(route, overrides)` with demo services. Coverage floor domain+application 90 %. No `skip/only` without an issue ref. Query by role/label before test id.

## 10. Security

No `.env`, no tokens, no real org URLs with credentials. Demo data is fictitious ("Persona A", "R-12 (ejemplo)"). `pnpm secrets` runs in CI.

## 11. Git & PRs

Branch `task/<TASK-ID>-<slug>`. Conventional Commits with footers `Task:`, `Refs:`, `Agent:`, `Run:`. No force-push, amend of pushed commits or history rewrite. PR body: spec link, REQ↔test matrix, gates output.

## 12. Reporting

Append to `RUN_LOG.md` per task and `BLOCKED.md` on HALT. Update `CURRENT_STATE.md` at the end of each session.

## 13. Not enforced (deliberately)

Mutation testing, E2E browser tests, visual regression — revisit at phase 3 (API).
