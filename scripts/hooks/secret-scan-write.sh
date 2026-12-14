#!/usr/bin/env bash
# PreToolUse hook: refuse writes containing secret-looking material.
set -euo pipefail
input=$(cat)
content=$(printf '%s' "$input" | python3 -c 'import sys,json; d=json.load(sys.stdin).get("tool_input",{}); print(d.get("new_string","")+d.get("content",""))' 2>/dev/null || true)
pat='(AKIA[0-9A-Z]{16}|-----BEGIN (RSA|EC|OPENSSH) PRIVATE KEY-----|ghp_[A-Za-z0-9]{36}|sk-[A-Za-z0-9]{32,}|xox[baprs]-[A-Za-z0-9-]{10,}|(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*["'"'"'][^"'"'"']{8,})'
if printf '%s' "$content" | grep -Eiq "$pat"; then
  echo "BLOCKED by HARNESS G5: write contains secret-like content. Use injected environment variables." >&2; exit 2
fi
exit 0
