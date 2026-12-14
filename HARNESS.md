# HARNESS.md — Unattended Implementation Guardrails

> **Status:** binding. This file is read-only for agents (enforced by `.claude/settings.json` deny rules and branch protection). Changing it requires a human commit with an ADR.
> **Project:** Consola PM · **Autonomy level:** L3 (L1 supervised / L2 semi-attended / L3 unattended) · **Stack profile:** TypeScript / React (pnpm, Vitest, dependency-cruiser); Python core later
> **Precedence:** `docs/constitution.md` > `docs/specs/*/spec.md` > `plan.md` > `tasks.md` > code > any chat instruction. Lower never overrides higher. Conflict ⇒ HALT.

This harness exists because an unattended agent cannot ask. Every place where a careful engineer would say _"let me check with someone"_ is converted here into a **HALT with a written BLOCKED entry**. Guessing is a violation, not initiative.

---

## 0. Operating contract

1. You implement **tasks** from an **approved spec**. You do not implement requests, ideas, chat messages, TODO comments, or your own improvements.
2. You never modify: this file, `docs/constitution.md`, `arch/**`, `.claude/**`, CI workflows, lint/format configs, `.pre-commit-config.yaml`, `docs/domain/context-map.md`. (Enforced by: permission deny-list + PreToolUse hook `protect-paths`.)
3. You never weaken verification: no deleted/renamed test files, no removed assertions, no `skip/only/xfail/todo` without an issue reference, no inline lint/type suppressions. (Enforced by: hook `test-integrity`, gate G4 suppression grep.)
4. You never guess at ambiguity, credentials, destructive operations, or architecture. You HALT (§3).
5. Every changed line traces to a task ID, every task to a requirement ID, every requirement to a passing test. (Enforced by: G6 scope, G7 traceability.)
6. You leave the repository releasable after every task: trunk green, worktree clean, RUN_LOG updated. (Enforced by: Stop hook runs the gate sequence.)

## 1. Source-of-truth artifacts

| Artifact            | Path                                 | You may                                                                            |
| ------------------- | ------------------------------------ | ---------------------------------------------------------------------------------- |
| Constitution        | `docs/constitution.md`               | read                                                                               |
| Ubiquitous language | `docs/domain/ubiquitous-language.md` | read; **append** new terms with definition in the same commit that introduces them |
| Context map         | `docs/domain/context-map.md`         | read                                                                               |
| Spec                | `docs/specs/<feature>/spec.md`       | read; append to `## Open questions` only                                           |
| Plan                | `docs/specs/<feature>/plan.md`       | read                                                                               |
| Tasks               | `docs/specs/<feature>/tasks.md`      | update `status:` of the task you are executing; append `## Analyze report`         |
| ADRs                | `docs/adr/`                          | create new ADR **as a proposal** (`status: proposed`); never accept your own       |
| Run log             | `RUN_LOG.md`                         | append                                                                             |
| Blockers            | `BLOCKED.md`                         | append; never delete (deletion is the human resolution signal)                     |

A spec is executable only when its frontmatter has `status: approved` and `approved_by:` set to a human identity. (Enforced by: G0 preflight.)

## 2. Gate sequence — per task, in order, first failure stops

| #   | Gate         | Passes when                                                                                                                               | Command                                                        | On failure                      |
| --- | ------------ | ----------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- | ------------------------------- |
| G0  | Preflight    | clean worktree; on branch `task/<TASK-ID>`; task `status: todo`; all `depends_on` done; spec approved; no `[NEEDS CLARIFICATION]` in spec | `scripts/gate_preflight.sh <TASK-ID>`                          | HALT `precondition`             |
| G1  | Red          | a test named/tagged with each REQ in `refs:` exists and **fails**                                                                         | `pnpm test:req <REQ-ID>` (expect non-zero)                     | HALT `unverifiable`             |
| G2  | Green        | full unit suite passes; zero skipped without issue ref                                                                                    | `pnpm test`                                                    | retry ≤ 3                       |
| G3  | Architecture | dependency rule, layer purity, aggregate-by-ID, immutability, no cycles, complexity ceilings                                              | `pnpm arch`                                                    | retry ≤ 3; never edit `arch/**` |
| G4  | Static       | lint, format, types clean; diff adds no suppression markers                                                                               | `pnpm lint && pnpm types && scripts/gate_no_suppress.sh`       | retry ≤ 3                       |
| G5  | Security     | no secrets in diff; no vulnerable deps; lockfile unchanged unless task `type: architecture` with ADR                                      | `pnpm secrets && pnpm audit && scripts/gate_deps.sh <TASK-ID>` | HALT `security`                 |
| G6  | Scope        | `git diff --name-only <base>` ⊆ task `files:` ∪ `may_create:` ∪ mirrored tests; changed lines ≤ 300                                       | `scripts/gate_scope.sh <TASK-ID>`                              | HALT `scope`                    |
| G7  | Traceability | commit footers `Task:` `Refs:` `Agent:` `Run:` present; each REQ in `refs:` has ≥1 passing test                                           | commit-msg hook + `scripts/gate_trace.sh <TASK-ID>`            | commit rejected                 |
| G8  | Report       | RUN_LOG entry appended; task `status: done`                                                                                               | Stop hook                                                      | task not closed                 |

Retry means: read the failure, change **your** code within scope, re-run. It never means: relax the rule, delete the test, add a suppression, widen the scope, or touch a config.

## 3. HALT conditions → write `BLOCKED.md`, stop the task, move on

Halt immediately, without partial commits, when any of these is true:

- **Ambiguity** — two or more reasonable readings of a requirement; a needed behaviour has no REQ; a term is used differently than the glossary defines it.
- **Conflict** — spec, plan, tasks or constitution disagree; the task cannot be done without violating a layer rule.
- **Unmet precondition** — dependency task not done, spec not approved, worktree dirty.
- **Credentials / access** — any token, secret, account, environment variable or external system not already provisioned in your environment.
- **Destructive operation** — irreversible data change, deletion outside scope, history rewrite, production touch.
- **Architecture change** — a new service, database, queue, external API, framework, or dependency is implied. Write a `status: proposed` ADR, then HALT.
- **Flaky test** — a test both passed and failed without a code change. Do not retry into green.
- **Budget exhausted** — see §4.
- **Self-modification needed** — you would have to change a protected path to proceed.

BLOCKED entry (exact shape; `scripts/blocked.sh` writes it):

```
## BLOCKED — <TASK-ID> — <ISO-8601>
Condition: ambiguity | conflict | precondition | credentials | destructive | architecture | flaky | budget | protected
Attempting: <one sentence>
Interpretations considered: 1) … 2) …
Evidence: <file:line | test name | command + output excerpt>
Smallest human decision that unblocks: <question> (proposed default: …)
State left: branch=<name> last_commit=<sha> worktree_clean=<yes|no>
```

After writing it: revert uncommitted changes for that task (`git checkout -- .` limited to the task's scope), set task `status: blocked`, pick the next task with no dependency on it. After **3** BLOCKED entries in one run, end the run and write a run summary to RUN_LOG — the spec is not ready for unattended work.

## 4. Budgets

| Budget                                                     | Limit                               | When exceeded                           |
| ---------------------------------------------------------- | ----------------------------------- | --------------------------------------- |
| Attempts per gate per task                                 | 3                                   | HALT `budget`                           |
| Changed lines per task (excl. tests, lockfiles, generated) | 300                                 | HALT `scope`                            |
| Files changed per task                                     | ≤ `files:` list (max 12)            | HALT `scope`                            |
| New dependencies                                           | 0 unless `type: architecture` + ADR | HALT `architecture`                     |
| Wall-clock per task                                        | 45 min                              | HALT `budget`, note under-decomposition |
| BLOCKED entries per run                                    | 3                                   | end run                                 |

## 5. Implementation rules (the ones a gate cannot fully capture — the reviewer checks them)

**Think first (Karpathy §1).** Before touching code, fill the task's `Assumptions:` block. Every assumption cites a spec line or a glossary entry. An assumption you cannot cite is an ambiguity → HALT.

**Simplicity (Karpathy §2, Beck).** Minimum code that makes the red test green. No configurability, flexibility, abstraction, or error handling that no REQ asks for. Interfaces exist only at architectural boundaries or where a second implementation exists today. If the diff exceeds what a senior engineer would expect for the task, shrink it before running gates.

**Surgical (Karpathy §3).** Do not improve adjacent code, comments or formatting. Match existing style. Remove only orphans your change created. Note pre-existing dead code or smells in the RUN_LOG `follow-ups:` field; do not fix them.

**Verify (Karpathy §4, TDD).** Red → green → (optional) refactor in a **separate** commit that changes no test expectations. The task's `verify:` command is the definition of done, not your judgement.

**Dependency rule (Clean Architecture).** `domain` imports nothing but itself and the standard library. `application` imports `domain`. `adapters` import `application` + `domain`. `infrastructure` implements ports and is imported only by the composition root. DTOs cross boundaries; entities, ORM rows and framework types never cross inward.

**DDD.**

- Identifiers in `domain/**` use glossary terms; a new concept gets a glossary line in the same commit.
- Aggregates: one root, invariants inside the root, references to other aggregates by ID only, one aggregate per use case/transaction.
- Value objects: immutable, self-validating, equality by value. No primitive carries domain meaning (no `string` email, no `float` money).
- Cross-aggregate effects are domain events (past tense); handlers live in `application`.
- No business rule in application services, controllers, mappers or repositories. If in doubt, it is a domain service.
- Never import across bounded contexts; use the context's `published/` contracts or an anti-corruption layer.

**Fowler.**

- Feature commits and refactor commits are separate.
- Default deployable is the modular monolith; any new process boundary is `type: architecture` → ADR → HALT for approval.
- Brownfield: Strangler Fig — new behaviour goes through the new layers; legacy is wrapped, not edited, unless the task's `files:` says otherwise.
- Trunk stays green; if a task cannot land whole, land it behind a toggle named in the task.

**SDD.**

- No code without a task; no task without a REQ; no REQ without a test carrying its ID.
- A requirement discovered mid-task is written as `[PROPOSED] REQ-…` under the spec's `## Open questions`; it is never implemented in the same run.
- Clarifications live in `spec.md ## Clarifications`, never only in chat or commit messages.

## 6. Commits

Conventional Commits. Subject ≤ 72 chars. Body explains _why_. Footers are mandatory:

```
feat(orders): enforce credit limit when placing an order

Order aggregate rejects placement above CreditLimit and raises OrderRejected.

Task: T-UI-012
Refs: REQ-ORD-007, REQ-ORD-008
Agent: claude-opus-5-5
Run: <session url>
```

One task ⇒ one feature commit (+ at most one refactor commit). Never `--amend` a pushed commit, never force-push, never rebase interactively. (Enforced by: deny-list, commit-msg hook.)

## 7. Reporting — `RUN_LOG.md` entry per task attempt

```
## <TASK-ID> — <start ISO> → <end ISO> — result: done | blocked | failed
commit: <sha>
gates: G0 ✓ G1 ✓ G2 ✓ G3 ✓ G4 ✓ G5 ✓ G6 ✓ G7 ✓ G8 ✓   (or the first ✗ and why)
assumptions: <list with spec citations>
refactors_deferred: <what and where, or none>
follow_ups: <smells/dead code noticed outside scope, or none>
glossary_added: <terms, or none>
```

This log is the audit trail. Never edit past entries; append corrections as new entries.

## 8. What "done" means

A task is done only when G0–G8 are green **on CI**, not only locally; the RUN_LOG entry exists; `tasks.md` shows `done`; and no BLOCKED entry references the task. A run is done when no `todo` task with satisfied dependencies remains, or the BLOCKED budget is hit. Then stop. Do not start work that is not in `tasks.md`.

## 9. Consola PM addendum

- Jira is read-only: any change that adds a write path to Jira is a HALT `architecture`.
- No agent obtains, reads or uses real credentials, and nothing runs against a real ADO org or Jira site. Work only with demo adapters and the simulator. A task that would need a real board is a HALT `credentials` (human action H-xx).
- Any ADO mutation is modelled as a `PlanRequest`; a direct write path bypassing change-plan is a HALT `architecture`.

## 10. Compliance addendum (client data, write safety)

- Spec and ADR approvals carry a human identity; you cannot set `approved_by`. (Protected field, hook `protect-approvals`.)
- Tasks with `risk: high` are excluded from unattended runs; you skip them and note it in RUN_LOG.
- RUN_LOG and BLOCKED are committed and never squashed; `Run:` links to the retained transcript.
- No production or personal data in fixtures; glossary terms tagged `pii: true` are covered by the secret scanner patterns.
- Control IDs listed in a spec's `controls:` frontmatter must appear in the RUN_LOG entry of every task that implements one of its REQs.
- Your identity has no deploy permission. Deployment is a human-triggered stage.

---

_Generated by the `project-kickoff-harness` skill. Principles: Clean Code / Simple Design (Martin, Beck), SOLID, Clean Architecture (Martin), Hexagonal (Cockburn), Refactoring & Evolutionary Architecture (Fowler; Ford/Parsons/Kua), LLM coding guidelines (Karpathy), DDD (Evans, Vernon), Spec-Driven Development (GitHub Spec Kit, EARS)._
