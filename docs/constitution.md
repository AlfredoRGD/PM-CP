---
project: Consola PM
autonomy_level: L3 # unattended implementation; Alfred validates at interface level (V-xx) and grants access (H-xx)
architecture_style: modular-monolith
ddd_depth: tactical-only
compliance: [client-data, write-safety]
version: 1.0.0
ratified_by: Alfred (via thread instruction 2026-12-13; revocable)
ratified_at: 2026-12-13
---

# Constitution — Consola PM

Principles an agent may never trade away. Each is either enforced by a named gate or marked `guidance`. Amendments require a human commit, an ADR and a version bump.

## Article I — Specification precedes code

No code without an approved spec, a task and a requirement ID. Precedence: constitution > spec > plan > tasks > code > chat.
_Enforced by:_ G0 preflight, G7 traceability.

## Article II — Tests are the executable specification

Every requirement has a test carrying its ID. Verification is never weakened to reach green.
_Enforced by:_ G2 green, hook `test-integrity`, G4 suppression grep.

## Article III — The dependency rule is law

Inside each bounded context: `infrastructure → ui → application → domain`. The domain is pure (no React, Fluent, router, query client, no I/O). Contexts integrate only through `published/`.
_Enforced by:_ G3 `pnpm arch` (`arch/dependency-cruiser.cjs`).

## Article IV — The domain speaks the ubiquitous language

Domain identifiers come from `docs/domain/ubiquitous-language.md`.
_Enforced by:_ reviewer checklist (`guidance` until a glossary gate exists).

## Article V — Simplicity and surgical change

Minimum code for the requirement; every changed line traces to the task.
_Enforced by:_ G6 scope + diff budget 300. Partly `guidance`.

## Article VI — Write safety: plan, then apply

Nothing changes in Azure DevOps except through a reviewed **plan** applied by the user: rev test per item, canary first, read-back verification, append-only audit log, 60-minute plan expiry, refusal above 100 items without explicit force.
_Enforced by:_ change-plan domain tests (REQ-UI-040/041/042); later the Python core invariants and contract tests.

## Article VII — Jira is read-only, forever

No code path writes to Jira. Differences that need a Jira change produce a manual instruction for the user.
_Enforced by:_ `JiraLinkPort` exposes no write method; REQ-UI-011 test; later credential scope (read-only token).

## Article VIII — Agents never hold real credentials

Tokens are entered by the user in the UI or OS keychain. No agent reads, writes, logs or commits a secret, and no agent runs against a real board. Development and CI use demo adapters and the simulator only.
_Enforced by:_ deny-list on `.env*`/secrets, hook `secret-scan-write`, `pnpm secrets` in CI, demo mode banner (REQ-UI-002).

## Article IX — When in doubt, halt

Ambiguity, conflict, credentials, destructive operations and budget exhaustion produce a BLOCKED entry, not a decision.
_Enforced by:_ HARNESS.md §3.

## Article X — Everything is traceable

REQ → task → test → commit is reconstructible from the repository. RUN_LOG and BLOCKED are append-only.
_Enforced by:_ G7, commit-msg hook, protected paths.

## Explicit non-goals

- Multi-user, roles, sharing: Alfred is the only user.
- Writing to Jira, or any write without a reviewed plan.
- Local cache / sync of boards; scheduled runs; plugin framework.
- Mutation testing and E2E browser suite during the frontend-in-demo phase (revisit when the API exists).
