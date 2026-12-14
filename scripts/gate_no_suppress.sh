#!/usr/bin/env bash
# G4: the diff must not add suppression markers.
# Note: output is captured before grepping; piping into `grep -q` under pipefail makes the gate pass silently (SIGPIPE).
set -euo pipefail
base=${BASE_REF:-origin/main}
# No remote yet (first push) → compare against the empty tree so the whole tree is checked.
git rev-parse -q --verify "$base^{commit}" >/dev/null || base=4b825dc642cb6eb9a060e54bf8d69288fbee4904
self=':!scripts/gate_no_suppress.sh'
added=$( { git diff "$base" -- . "$self"; git ls-files --others --exclude-standard -- . "$self" | xargs -r sed 's/^/+/'; } | grep -E '^\+' || true)
markers='(eslint-disable|@ts-ignore|@ts-expect-error|@ts-nocheck|# noqa|# type: ignore|# pragma: no cover|# nosec|@SuppressWarnings|@Suppress\(|NOSONAR|#pragma warning disable|\[SuppressMessage|//nolint)'
if hits=$(printf '%s\n' "$added" | grep -E "$markers"); then
  echo "suppression marker added in diff (HARNESS §0.3):"; printf '%s\n' "$hits" | head -5; exit 1
fi
