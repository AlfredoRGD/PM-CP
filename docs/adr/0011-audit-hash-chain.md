# ADR-0011 — Audit log format and hash chain (E5)

- Status: accepted
- Date: 2026-12-14
- Deciders: Alfred (tarjeta de decisión cmsg_01HU1tDAaYatWy1GX5HZC9LbE8oVFpwhazoK4VSRwCQaKY, 2026-12-14; autoriza además los cambios en pyproject.toml, uv.lock y .importlinter de sus tareas)

## Context

Art. VI requires an append-only audit log. SPEC-WRITE-1 (REQ-WRI-013) needs each line to carry the hash of the previous one so alterations are detected at start-up. `schemas/audit.schema.json` does not yet require the hash fields.

## Decision

`audit.jsonl`, one JSON object per line, canonical JSON (sorted keys, no spaces). Each line holds `prev` (SHA-256 hex of the previous line, zeros for the first) and is itself hashed with the standard library `hashlib`. No new dependency. `audit.schema.json` gains `prev` as required (change to SPEC-PY-1 schemas).

## Alternatives considered

- Plain append-only file without chain: simpler, but an edit goes unnoticed.
- Signed entries: needs keys and a dependency; out of scope.

## Consequences

Verifier runs at start (T-WRI-016). Format is fixed once written; changes need a new ADR.
