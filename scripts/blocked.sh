#!/usr/bin/env bash
# Append a BLOCKED entry. Usage: scripts/blocked.sh TASK CONDITION "attempting" "interp1|interp2" "evidence" "question (default)"
set -euo pipefail
t=$1; c=$2; a=$3; i=$4; e=$5; q=$6
{ echo; echo "## BLOCKED — $t — $(date -u +%FT%TZ)"; echo "Condition: $c"; echo "Attempting: $a";
  echo "Interpretations considered: $(echo "$i" | awk -F'|' '{for(n=1;n<=NF;n++) printf "%d) %s ", n, $n}')";
  echo "Evidence: $e"; echo "Smallest human decision that unblocks: $q";
  echo "State left: branch=$(git rev-parse --abbrev-ref HEAD) last_commit=$(git rev-parse --short HEAD) worktree_clean=$([ -z "$(git status --porcelain)" ] && echo yes || echo no)"; } >> BLOCKED.md
sed -i.bak "/^### $t /,/^### /{s/^status: .*/status: blocked/}" docs/specs/*/tasks.md && rm -f docs/specs/*/tasks.md.bak
echo "BLOCKED entry written for $t ($c)."
