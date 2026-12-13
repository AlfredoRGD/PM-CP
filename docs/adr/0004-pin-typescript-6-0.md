# ADR-0004 — Pin TypeScript 6.0

- Status: proposed
- Date: 2026-12-13
- Deciders: Alfred (pending)

## Context

TypeScript 7 is the latest release, but `typescript-eslint` 8.75 supports `<6.1`. Strict lint rules are part of the harness.

## Decision

Pin `typescript@6.0.3`. Revisit when `typescript-eslint` supports 7.x.

## Consequences

One major version behind; no loss of type strictness.
