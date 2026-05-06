#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"
BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${BACKEND_PORT:-8000}"

if [[ ! -x "$PYTHON_BIN" ]]; then
  echo "Python environment not found at $PYTHON_BIN" >&2
  echo "Create the project virtual environment first." >&2
  exit 1
fi

cd "$ROOT_DIR/backend"

export SECRET_KEY="${SECRET_KEY:-dev-secret-key-that-is-long-enough-for-local}"
export DEBUG="${DEBUG:-True}"

echo "Applying backend migrations..."
"$PYTHON_BIN" manage.py migrate

echo "Starting backend at http://$BACKEND_HOST:$BACKEND_PORT"
exec "$PYTHON_BIN" manage.py runserver "$BACKEND_HOST:$BACKEND_PORT"