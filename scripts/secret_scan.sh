#!/usr/bin/env bash
# G5: scan tracked + untracked (non-ignored) files for secret-like material. Same patterns as hooks/secret-scan-write.sh.
set -euo pipefail
pat='(AKIA[0-9A-Z]{16}|-----BEGIN (RSA|EC|OPENSSH) PRIVATE KEY-----|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9]{32,}|xox[baprs]-[A-Za-z0-9-]{10,}|ATATT[A-Za-z0-9_=-]{20,}|(password|passwd|secret|api[_-]?key|token|pat)\s*[:=]\s*["'"'"'][^"'"'"'<{]{8,})'
files=$( { git ls-files; git ls-files --others --exclude-standard; } | grep -Ev '(^scripts/secret_scan\.sh$|^scripts/hooks/secret-scan-write\.sh$|^docs/prototype/|pnpm-lock\.yaml$|\.(png|jpg|svg|woff2?)$)' | sort -u)
hits=$(echo "$files" | xargs -r grep -EIn -i "$pat" 2>/dev/null || true)
[ -z "$hits" ] || { echo "secret-like content found:"; echo "$hits" | cut -c1-160; exit 1; }
echo "secrets: clean"
