#!/usr/bin/env bash
# G0: clean worktree, task exists & todo, deps done, spec approved, no clarification markers.
set -euo pipefail
task=$1
[ -z "$(git status --porcelain -- . ':!CURRENT_WORK.md' ':!CONTEXT_INDEX.md' ':!.context' ':!RUN_LOG.md')" ] || { echo "worktree not clean"; exit 1; }   # generated context files excluded
tasks_file=$(grep -rl "^### $task " docs/specs/*/tasks.md | head -1) || { echo "task $task not found"; exit 1; }
block=$(awk -v t="### $task " 'index($0,t)==1{f=1;next} /^### /{f=0} f' "$tasks_file")
echo "$block" | grep -Eq '^status: (todo|in_progress)' || { echo "task status is not todo"; exit 1; }
for d in $(echo "$block" | sed -n 's/^depends_on: *//p' | tr ',' ' '); do
  awk -v t="### $d " 'index($0,t)==1{f=1;next} /^### /{f=0} f' "$tasks_file" | grep -q '^status: done' || { echo "dependency $d not done"; exit 1; }
done
spec="$(dirname "$tasks_file")/spec.md"
grep -q '^status: approved' "$spec" || { echo "spec not approved"; exit 1; }
grep -Eq '^approved_by: *\S' "$spec" || { echo "spec has no approver"; exit 1; }
! grep -q 'NEEDS CLARIFICATION' "$spec" || { echo "spec has open clarifications"; exit 1; }
risk=$(echo "$block" | sed -n 's/^risk: *//p'); level=$(sed -n 's/^autonomy_level: *//p' docs/constitution.md | cut -c1-2)
[ "$risk" = high ] && [ "$level" = L3 ] && { echo "risk: high task cannot run unattended"; exit 1; }
exit 0
