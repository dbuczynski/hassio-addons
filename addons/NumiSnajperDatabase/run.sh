#!/usr/bin/env bash
set -euo pipefail

export APP_PORT="${APP_PORT:-8085}"
export LOG_LEVEL="${LOG_LEVEL:-info}"
export RUNTIME_ENV="docker"

# Odczyt opcji z Home Assistant Supervisor (/data/options.json) jeśli kontener działa jako Add-on HA
if [ -f "/data/options.json" ]; then
    export RUNTIME_ENV="homeassistant"
    echo "[NumiSnajperDatabase] Wykryto środowisko Home Assistant (/data/options.json)."
    LOG_LEVEL=$(jq --raw-output '.log_level // "info"' /data/options.json)
    export LOG_LEVEL
else
    echo "[NumiSnajperDatabase] Uruchamianie w trybie samodzielnego kontenera Docker."
fi

echo "[NumiSnajperDatabase] Start serwera HTTP (Hello World) na porcie ${APP_PORT} (log_level=${LOG_LEVEL})..."
cd /app
exec python3 -u app.py
