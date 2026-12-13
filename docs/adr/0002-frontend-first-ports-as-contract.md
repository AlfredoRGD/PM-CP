# ADR-0002 — Frontend first, with TypeScript ports as the backend contract

- Status: proposed
- Date: 2026-12-13
- Deciders: Alfred (pending)

## Context

The original plan (215 tasks) built core → simulator → API → UI. Alfred asked to start from the frontend using the prototype and go down to the backend afterwards. The UI needs data before any backend exists, and agents must never touch real boards.

## Decision

Each bounded context declares its data needs as a port in `application/ports.ts`. Phase 1 implements them with in-memory demo adapters (`infrastructure/demo*.ts`) wired in `app/demoServices.ts`. The FastAPI backend and Python core come later and must satisfy those same ports through an HTTP adapter. A shared contract test suite per port will run against both demo and HTTP adapters (backlog F3).

## Consequences

- Alfred can validate every screen (V-01) before any credential or backend exists.
- Ports risk encoding UI-convenient shapes; the backend may need a thin mapping layer. Mitigated by contract tests and by reviewing ports against the ADO/Jira APIs in F3.
- The original E2 UI tasks (E2-07..E2-14) and screen tasks in E3, E6–E9 are largely covered; their API halves remain.
