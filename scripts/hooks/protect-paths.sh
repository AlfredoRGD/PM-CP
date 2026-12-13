#!/usr/bin/env bash
# PreToolUse hook: block edits to protected paths. Exit 2 = block with message.
set -euo pipefail
input=$(cat)
path=$(printf '%s' "$input" | python3 -c 'import sys,json; d=json.load(sys.stdin); print(d.get("tool_input",{}).get("file_path",""))' 2>/dev/null || true)
[ -z "$path" ] && exit 0
rel=${path#"$PWD/"}
protected='^(HARNESS\.md|docs/constitution\.md|docs/domain/context-map\.md|arch/|\.claude/|\.github/workflows/|\.pre-commit-config\.yaml|scripts/hooks/|scripts/gates\.sh)'
if [[ "$rel" =~ $protected ]]; then
  echo "BLOCKED by HARNESS §0.2: '$rel' is a protected path. Write a BLOCKED.md entry (condition: protected) instead." >&2
  exit 2
fi
# approvals are protected fields even where the file is writable
if [[ "$rel" =~ ^docs/specs/.*\.md$ ]]; then
  new=$(printf '%s' "$input" | python3 -c 'import sys,json; d=json.load(sys.stdin).get("tool_input",{}); print(d.get("new_string","")+d.get("content",""))' 2>/dev/null || true)
  if printf '%s' "$new" | grep -Eq '^(approved_by|approved_at|status: approved)'; then
    echo "BLOCKED by HARNESS §1: agents cannot set approval fields." >&2; exit 2
  fi
fi
exit 0
