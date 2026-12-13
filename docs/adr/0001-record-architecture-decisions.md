# ADR-0001 — Record architecture decisions

- Status: accepted
- Date: 2026-12-13
- Deciders: Alfred (pending confirmation)

## Context

Agents and humans both change this codebase. Decisions made in chat evaporate; decisions made in code are hard to find. We need a durable, reviewable record of architecturally significant choices (services, stores, frameworks, dependencies, cross-context contracts).

## Decision

Use Architecture Decision Records (Nygard format) in `docs/adr/NNNN-title.md`. Agents may create ADRs with `Status: proposed`; only a human moves them to `accepted`/`rejected`/`superseded`. Any task of `type: architecture` references its ADR; HARNESS gate G5 rejects new dependencies without one.

## Consequences

Small overhead per decision; complete, greppable history; the unattended agent has a legitimate channel to propose changes instead of making them.
