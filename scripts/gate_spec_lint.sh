#!/usr/bin/env bash
# Spec lint: every REQ has an acceptance criterion and a task; no tech words in specs; no orphan tasks.
set -euo pipefail
fail=0
for spec in docs/specs/*/spec.md; do
  [ -f "$spec" ] || continue; dir=$(dirname "$spec"); tasks="$dir/tasks.md"
  for r in $(grep -oE 'REQ-[A-Z]+-[0-9]+' "$spec" | sort -u); do
    grep -q "^### $r" "$spec" || { echo "$spec: $r has no acceptance-criteria section"; fail=1; }
    [ -f "$tasks" ] && { grep -q "$r" "$tasks" || { echo "$tasks: $r not covered by any task"; fail=1; }; }
  done
  grep -Einq '\b(postgres|mysql|mongodb|redis|kafka|rabbitmq|express|fastapi|django|spring|react|angular|prisma|sqlalchemy|hibernate|entity framework)\b' "$spec" && { echo "$spec: technology named in spec (belongs in plan.md)"; fail=1; }
  [ -f "$tasks" ] && while IFS= read -r t; do echo "$t" | grep -q 'REQ-' || { echo "$tasks: task without refs"; fail=1; }; done < <(awk '/^### T-/{f=1} f&&/^refs:/{print;f=0}' "$tasks")
done
exit $fail
