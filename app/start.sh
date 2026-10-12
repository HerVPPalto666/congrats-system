#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p logs staticfiles
python manage.py migrate --noinput
python manage.py collectstatic --noinput

RAW_PORT="${PORT:-8080}"
PORT_NUM="$(printf '%s' "$RAW_PORT" | grep -oE '[0-9]+' | head -n 1 || true)"
PORT_NUM="${PORT_NUM:-8080}"

exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT_NUM}" --workers "${WEB_CONCURRENCY:-2}" --timeout 120
