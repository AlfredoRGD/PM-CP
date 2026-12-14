#!/usr/bin/env bash
# G7: every REQ in the task's refs: has at least one test carrying its ID.
set -euo pipefail
task=$1
tasks_file=$(grep -rl "^### $task " docs/specs/*/tasks.md | head -1)
refs=$(awk -v t="### $task " 'index($0,t)==1{f=1;next} /^### /{f=0} f' "$tasks_file" | sed -n 's/^refs: *//p' | tr ',' '\n' | sed 's/ //g')
fail=0
for r in $refs; do grep -rq "$r" tests test src 2>/dev/null --include='*test*' --include='*spec*' --include='*Tests*' || { echo "no test references $r"; fail=1; }; done
exit $fail
