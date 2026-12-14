#!/usr/bin/env bash
# Runs the HARNESS gate sequence. Usage: scripts/gates.sh [--preflight|--on-stop] <TASK-ID>
# Fill CMD_* from the stack profile; keep them identical to AGENTS.md §3 and HARNESS.md §2.
set -euo pipefail
CMD_TEST="pnpm test"; CMD_TEST_REQ="pnpm test:req"; CMD_ARCH="pnpm arch"
CMD_LINT="pnpm lint"; CMD_TYPES="pnpm types"; CMD_SECRETS="pnpm secrets"; CMD_AUDIT="pnpm audit"
mode=run; [[ "${1:-}" == --* ]] && { mode=${1#--}; shift; }
task=${1:-${TASK_ID:-}}
gate() { local name=$1; shift; echo "▶ $name"; if "$@"; then echo "✓ $name"; else echo "✗ $name"; exit 1; fi; }
if [ "$mode" = on-stop ]; then
  [ -z "$(git status --porcelain)" ] && exit 0
  echo "Worktree dirty at session stop — gates must pass and work must be committed or reverted (HARNESS §0.6)." >&2
fi
[ -n "$task" ] || { echo "TASK-ID required" >&2; exit 1; }
gate "G0 preflight" scripts/gate_preflight.sh "$task"
[ "$mode" = preflight ] && exit 0
gate "G2 green"     bash -c "$CMD_TEST"
gate "G3 arch"      bash -c "$CMD_ARCH"
gate "G4 static"    bash -c "$CMD_LINT && $CMD_TYPES && scripts/gate_no_suppress.sh"
gate "G5 security"  bash -c "$CMD_SECRETS && $CMD_AUDIT && scripts/gate_deps.sh $task"
gate "G6 scope"     scripts/gate_scope.sh "$task"
gate "G7 trace"     scripts/gate_trace.sh "$task"
echo "All gates green for $task. Commit with Task:/Refs:/Agent:/Run: footers, then append RUN_LOG.md."
