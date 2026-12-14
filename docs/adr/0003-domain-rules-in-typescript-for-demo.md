# ADR-0003 — Domain rules in TypeScript serve the demo; the Python core is authoritative later

- Status: proposed
- Date: 2026-12-13
- Deciders: Alfred (pending)

## Context

Capacity, composition, estimates, state comparison and delivery checks were implemented as pure TS functions so the demo behaves realistically. The agreed architecture places these rules in the Python `adopm` core.

## Decision

Keep the TS rules as the executable reference during phase 1. When the core implements a rule, the same example cases (golden fixtures in JSON) run against both; once the API serves the result, the UI stops computing it and the TS rule is removed or reduced to presentation.

## Consequences

Temporary duplication, bounded by golden fixtures. No rule may exist only in the UI once the backend ships it.
