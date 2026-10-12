#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p logs staticfiles
python manage.py migrate --noinput
python manage.py collectstatic --noinput
if [ "${SEED_ON_START:-0}" = "1" ]; then
  python manage.py seed_demo || true
fi
exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers "${WEB_CONCURRENCY:-2}" --timeout 120
