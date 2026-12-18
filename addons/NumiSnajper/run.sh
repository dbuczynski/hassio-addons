#!/usr/bin/env bash
set -euo pipefail

export APP_PORT="${APP_PORT:-8084}"
export DATABASE_HOST="${DATABASE_HOST:-}"
export DATABASE_PORT="${DATABASE_PORT:-8085}"
export LOG_LEVEL="${LOG_LEVEL:-info}"
export RUNTIME_ENV="docker"

# Odczyt opcji z Home Assistant Supervisor (/data/options.json) jeśli kontener działa jako Add-on HA
if [ -f "/data/options.json" ]; then
    export RUNTIME_ENV="homeassistant"
    echo "[NumiSnajper] Wykryto środowisko Home Assistant (/data/options.json)."
    DATABASE_HOST=$(jq --raw-output '.database_host // ""' /data/options.json)
    DATABASE_PORT=$(jq --raw-output '.database_port // 8085' /data/options.json)
    LOG_LEVEL=$(jq --raw-output '.log_level // "info"' /data/options.json)
    export DATABASE_HOST DATABASE_PORT LOG_LEVEL
else
    echo "[NumiSnajper] Uruchamianie w trybie samodzielnego kontenera Docker."
fi

echo "[NumiSnajper] Start serwera HTTP na porcie ${APP_PORT} (log_level=${LOG_LEVEL}, db=${DATABASE_HOST:-nie skonfigurowano}:${DATABASE_PORT})..."
cd /app
exec python3 -u app.py
