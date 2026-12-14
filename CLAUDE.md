# CLAUDE.md — Consola PM

@AGENTS.md
@HARNESS.md
@docs/constitution.md
@CURRENT_STATE.md

## Claude Code specifics

- Permissions and hooks: `.claude/settings.json` (read-only for you). A task that needs a denied action is a HALT.
- Path-scoped rules: `.claude/rules/domain.md`, `.claude/rules/tests.md`, `.claude/rules/specs.md`.
- Before committing a task, run the `reviewer` subagent (`.claude/agents/reviewer.md`) on the diff + spec.
- Prefer `scripts/gates.sh <TASK-ID>`; the Stop hook runs it on a dirty tree.
- Never ask the user for a token in chat. Credentials are entered by Alfred in the UI/keychain (H-xx actions).

## Session start

1. Read `CURRENT_STATE.md` and the task block.
2. `scripts/gates.sh --preflight <TASK-ID>`.
3. Assumptions → red test → green → gates → commit → RUN_LOG → CURRENT_STATE.
