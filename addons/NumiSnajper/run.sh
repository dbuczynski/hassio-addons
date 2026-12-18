#!/usr/bin/env bash
set -euo pipefail

export APP_PORT="${APP_PORT:-8084}"
export DATABASE_HOST="${DATABASE_HOST:-}"
export DATABASE_PORT="${DATABASE_PORT:-8185}"
export SUPERADMIN_EMAIL="${SUPERADMIN_EMAIL:-}"
export SUPERADMIN_ALLOWED_IPS="${SUPERADMIN_ALLOWED_IPS:-}"
export DEFAULT_LANGUAGE="${DEFAULT_LANGUAGE:-pl}"
export TRUST_CLOUDFLARE_HEADERS="${TRUST_CLOUDFLARE_HEADERS:-true}"
export LOG_LEVEL="${LOG_LEVEL:-info}"
export RUNTIME_ENV="docker"

# Odczyt opcji z Home Assistant Supervisor (/data/options.json) jeśli kontener działa jako Add-on HA
if [ -f "/data/options.json" ]; then
    export RUNTIME_ENV="homeassistant"
    echo "[NumiSnajper] Wykryto środowisko Home Assistant (/data/options.json)."
    DATABASE_HOST=$(jq --raw-output '.database_host // ""' /data/options.json)
    DATABASE_PORT=$(jq --raw-output '.database_port // 8185' /data/options.json)
    SUPERADMIN_EMAIL=$(jq --raw-output '.superadmin_email // ""' /data/options.json)
    SUPERADMIN_ALLOWED_IPS=$(jq --raw-output '(.superadmin_allowed_ips // []) | map(select(. != null and . != "")) | join(",")' /data/options.json)
    DEFAULT_LANGUAGE=$(jq --raw-output '.default_language // "pl"' /data/options.json)
    TRUST_CLOUDFLARE_HEADERS=$(jq --raw-output 'if .trust_cloudflare_headers == false then "false" else "true" end' /data/options.json)
    LOG_LEVEL=$(jq --raw-output '.log_level // "info"' /data/options.json)
    export DATABASE_HOST DATABASE_PORT SUPERADMIN_EMAIL SUPERADMIN_ALLOWED_IPS DEFAULT_LANGUAGE TRUST_CLOUDFLARE_HEADERS LOG_LEVEL
else
    echo "[NumiSnajper] Uruchamianie w trybie samodzielnego kontenera Docker."
fi

echo "[NumiSnajper] Start serwera HTTP na porcie ${APP_PORT} (lang=${DEFAULT_LANGUAGE}, log_level=${LOG_LEVEL}, db=${DATABASE_HOST:-nie skonfigurowano}:${DATABASE_PORT})..."
cd /app
exec python3 -u app.py
