#!/usr/bin/env bash
# G5: lockfile/manifest changes only for type: architecture tasks with an ADR.
set -euo pipefail
task=$1; base=${BASE_REF:-origin/main}
git rev-parse -q --verify "$base^{commit}" >/dev/null || base=4b825dc642cb6eb9a060e54bf8d69288fbee4904
changed=$( { git diff --name-only "$base"; git ls-files --others --exclude-standard; } )
if printf '%s\n' "$changed" | grep -Eq '(package\.json|pnpm-lock\.yaml|package-lock\.json|pyproject\.toml|poetry\.lock|requirements.*\.txt|go\.mod|go\.sum|build\.gradle.*|pom\.xml|.*\.csproj|Directory\.Packages\.props)$'; then
  tasks_file=$(grep -rl "^### $task " docs/specs/*/tasks.md | head -1)
  block=$(awk -v t="### $task " 'index($0,t)==1{f=1;next} /^### /{f=0} f' "$tasks_file")
  echo "$block" | grep -q '^type: architecture' && echo "$block" | grep -Eq '^adr: *ADR-[0-9]+' || { echo "dependency change without type: architecture + adr: (HARNESS G5)"; exit 1; }
fi
