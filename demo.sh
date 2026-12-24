#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -f .env ]; then
  python3 -c 'import secrets; print("GRAFANA_PASSWORD="+secrets.token_hex(16))' > .env
fi
docker compose up --build -d --wait --wait-timeout 180
docker compose ps
echo "Grafana username is student. Read your private password with cat .env"
python3 scripts/traffic.py
python3 scripts/verify.py
