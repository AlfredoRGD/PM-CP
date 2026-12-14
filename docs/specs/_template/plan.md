---
spec: SPEC-{{CTX}}-{{n}}
status: draft # draft | approved
approved_by:
adrs: []
---

# Plan — {{feature_title}}

## 0. Constitution check

| Article                              | Compliant | Justification if not |
| ------------------------------------ | --------- | -------------------- |
| I Spec precedes code                 | ☐         |                      |
| III Dependency rule                  | ☐         |                      |
| IV Ubiquitous language               | ☐         |                      |
| VII Architecture decisions have ADRs | ☐         |                      |

## 1. Bounded context and integration

Context: … · Upstream/downstream contexts and integration style (ACL / published language / events).

## 2. Domain model

| Aggregate (root) | Invariants | References by ID | Events raised |
| ---------------- | ---------- | ---------------- | ------------- |

| Value object | Validation rule |
| ------------ | --------------- |

Domain services: …

## 3. Application

| Use case | Input DTO | Output DTO | Ports used | REQs |
| -------- | --------- | ---------- | ---------- | ---- |

Ports (interfaces owned by application): …

## 4. Adapters and infrastructure

| Port | Implementation | Technology | ADR |
| ---- | -------------- | ---------- | --- |

## 5. Data model and contracts

Schemas, OpenAPI/AsyncAPI links. Migration strategy and rollback.

## 6. Test strategy

| REQ | Level (unit / contract / integration / e2e) | Test location |
| --- | ------------------------------------------- | ------------- |

## 7. Risks and rollback

## 8. Decisions

Every non-default choice → `docs/adr/NNNN-*.md` (`status: proposed` until a human accepts).
