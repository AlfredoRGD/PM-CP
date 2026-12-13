#!/usr/bin/env bash
# G6: changed files ⊆ task files: ∪ may_create: ∪ mirrored tests; diff size ≤ budget.
set -euo pipefail
task=$1; budget=${DIFF_BUDGET:-300}; base=${BASE_REF:-origin/main}
tasks_file=$(grep -rl "^### $task " docs/specs/*/tasks.md | head -1)
block=$(awk -v t="### $task " 'index($0,t)==1{f=1;next} /^### /{f=0} f' "$tasks_file")
allowed=$( { echo "$block" | sed -n 's/^files: *//p'; echo "$block" | sed -n 's/^may_create: *//p'; } | tr ',' '\n' | sed 's/^ *//;s/ *$//' | grep -v '^$')
fail=0
while IFS= read -r f; do
  ok=0
  while IFS= read -r g; do [[ -z "$g" ]] && continue; [[ "$f" == $g* || "$f" == $g ]] && ok=1; done <<<"$allowed"
  [[ "$f" =~ ^(tests?/|.*(_test|\.test|\.spec|Tests)\.) ]] && ok=1
  [[ "$f" =~ ^\.context/ ]] && ok=1
  [[ "$f" =~ ^(RUN_LOG\.md|BLOCKED\.md|CURRENT_STATE\.md|CURRENT_WORK\.md|CONTEXT_INDEX\.md|docs/domain/ubiquitous-language\.md|docs/specs/.*/tasks\.md)$ ]] && ok=1
  [ $ok -eq 1 ] || { echo "out of scope: $f"; fail=1; }
done < <( { git diff --name-only "$base"...HEAD; git diff --name-only; git diff --name-only --cached; git ls-files --others --exclude-standard; } | sort -u)
tracked=$( { git diff "$base" -- . ':!*.lock' ':!package-lock.json' ':!pnpm-lock.yaml' ':!poetry.lock' ':!tests' ':!test' | grep -E '^[+-][^+-]' || true; } | wc -l)
untracked=$( { git ls-files --others --exclude-standard | grep -Ev '^(tests?/|.*\.lock$|package-lock\.json|pnpm-lock\.yaml|poetry\.lock)' || true; } | while IFS= read -r f; do cat "$f" 2>/dev/null; done | wc -l)
lines=$((tracked + untracked))
[ "$lines" -le "$budget" ] || { echo "diff $lines lines > budget $budget"; fail=1; }
exit $fail
