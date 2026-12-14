#!/usr/bin/env bash
# Demo-API mode (SPEC-API-2, REQ-API-014): simulator, local API and console in one command.
# Only local addresses; fictitious data; no credentials. Ctrl+C stops all three.
set -euo pipefail
cd "$(dirname "$0")/.."
pids=()
cleanup() { for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done; }
trap cleanup EXIT INT TERM
uv run python -m tools.sim & pids+=($!)
uv run uvicorn --factory adopm_api.app:create_app --host 127.0.0.1 --port 8100 & pids+=($!)
VITE_API_URL=/api VITE_SIMULATOR=1 pnpm --filter @consola-pm/web dev --strictPort &
pids+=($!)
wait -n
