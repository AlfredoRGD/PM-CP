#!/usr/bin/env bash
# REQ-PY-010: activate the repository's Git hooks. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")/.."
chmod +x scripts/githooks/*
git config core.hooksPath scripts/githooks
echo "hooks: scripts/githooks active"
