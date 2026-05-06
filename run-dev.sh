#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_SCRIPT="$ROOT_DIR/run-backend.sh"
FRONTEND_SCRIPT="$ROOT_DIR/run-frontend.sh"

cleanup() {
  trap - EXIT INT TERM
  kill "$backend_pid" "$frontend_pid" 2>/dev/null || true
}

"$BACKEND_SCRIPT" &
backend_pid=$!

"$FRONTEND_SCRIPT" &
frontend_pid=$!

trap cleanup EXIT INT TERM

set +e
wait -n "$backend_pid" "$frontend_pid"
exit_code=$?
set -e

cleanup
wait "$backend_pid" "$frontend_pid" 2>/dev/null || true
exit "$exit_code"