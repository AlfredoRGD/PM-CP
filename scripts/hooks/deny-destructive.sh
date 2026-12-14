#!/usr/bin/env bash
# PreToolUse hook for Bash: second line of defence behind permissions.deny.
set -euo pipefail
cmd=$(cat | python3 -c 'import sys,json; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null || true)
if printf '%s' "$cmd" | grep -Eiq '(git push .*(-f|--force)|git reset --hard|git rebase -i|git commit --amend|git branch -D|rm -rf|DROP (TABLE|DATABASE)|TRUNCATE|chmod 777|--no-verify)'; then
  echo "BLOCKED by HARNESS §0/§3: destructive or verification-bypassing command. HALT with condition: destructive." >&2; exit 2
fi
exit 0
