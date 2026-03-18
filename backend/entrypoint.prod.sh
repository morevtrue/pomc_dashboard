#!/bin/sh
set -eu

echo "backend: ожидание БД..."

# Простой retry, чтобы Postgres успел подняться
python - <<'PY'
import os
import socket
import time
from urllib.parse import urlparse

db_url = os.environ.get("DATABASE_URL", "")
parsed = urlparse(db_url) if db_url else None
host = (parsed.hostname if parsed else None) or "db"
port = int(parsed.port if parsed and parsed.port else 5432)

deadline = time.time() + 30
last_err = None

while time.time() < deadline:
    try:
        with socket.create_connection((host, port), timeout=2):
            print("backend: БД доступна")
            raise SystemExit(0)
    except Exception as e:
        last_err = e
        time.sleep(1)

print(f"backend: БД не стала доступна вовремя: {last_err}")
raise SystemExit(1)
PY

echo "backend: миграции..."
python manage.py migrate --noinput

echo "backend: collectstatic..."
python manage.py collectstatic --noinput --clear

echo "backend: старт gunicorn..."
exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
