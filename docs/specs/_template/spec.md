---
id: SPEC-{{CTX}}-{{n}}
title: { { feature_title } }
status: draft # draft | clarifying | approved | superseded
approved_by: # human identity — agents cannot set this
approved_at:
bounded_context: { { context } }
risk: low # low | medium | high (high never runs unattended)
controls: [] # optional compliance control IDs, e.g. [PCI-DSS-6.4.1]
---

# {{feature_title}}

## 1. Problem and outcome

Why this exists, for whom, and what changes when it is done. No technology.

## 2. Actors

| Actor | Role in this feature |
| ----- | -------------------- |

## 3. Glossary delta

New or changed terms proposed for `docs/domain/ubiquitous-language.md`:

| Term | Definition | Context |
| ---- | ---------- | ------- |

## 4. Requirements (EARS)

Forms: ubiquitous "The <system> shall …" · event "When <trigger>, the <system> shall …" · state "While <state>, the <system> shall …" · unwanted "If <condition>, then the <system> shall …" · optional "Where <feature>, the <system> shall …".

| ID              | Requirement                | Rationale |
| --------------- | -------------------------- | --------- |
| REQ-{{CTX}}-001 | When …, the system shall … |           |

## 5. Acceptance criteria

One or more per requirement. These become tests whose names carry the REQ ID.

### REQ-{{CTX}}-001

- Given … When … Then …

## 6. Non-functional requirements

Measurable only (latency p95 ≤ …, availability …, data retention …).

## 7. Out of scope

## 8. Clarifications

| Date | Question | Answer | By  |
| ---- | -------- | ------ | --- |

## 9. Open questions

Use `[NEEDS CLARIFICATION]` markers here; a spec with any remaining marker cannot be approved. Agents append `[PROPOSED] REQ-…` items here, never to §4.
