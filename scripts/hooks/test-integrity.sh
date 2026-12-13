#!/usr/bin/env bash
# PostToolUse hook: after an edit to a test file, refuse reduced assertion counts or unreferenced skips.
set -euo pipefail
path=$(cat | python3 -c 'import sys,json; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))' 2>/dev/null || true)
[ -z "$path" ] && exit 0
case "$path" in *test*|*Test*|*spec.*) ;; *) exit 0;; esac
[ -f "$path" ] || { echo "Test file removed: $path — forbidden (HARNESS §0.3)" >&2; exit 2; }
before=$(git show HEAD:"${path#"$PWD/"}" 2>/dev/null | grep -Ec '(assert|expect\(|should\.|Assert\.)' || true)
after=$(grep -Ec '(assert|expect\(|should\.|Assert\.)' "$path" || true)
if [ "${before:-0}" -gt 0 ] && [ "$after" -lt "$before" ]; then
  echo "Assertion count dropped in $path ($before → $after). Forbidden unless a REQ was removed by an approved spec change (HARNESS §0.3)." >&2; exit 2
fi
if grep -En '(\.skip\(|\.only\(|xfail|@pytest\.mark\.skip|@Disabled|\[Fact\(Skip|t\.Skip\(|todo\()' "$path" | grep -Evq '(#|//).*(issue|ISSUE|#[0-9]+|[A-Z]+-[0-9]+)'; then
  echo "Skip/only/xfail marker without issue reference in $path (HARNESS §0.3)." >&2; exit 2
fi
exit 0
