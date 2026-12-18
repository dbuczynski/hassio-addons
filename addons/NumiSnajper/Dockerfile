ARG BUILD_FROM=python:3.11-alpine
FROM $BUILD_FROM

RUN apk add --no-cache bash jq curl tzdata

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN if [ -s /app/requirements.txt ]; then pip install --no-cache-dir -r /app/requirements.txt; fi

COPY locales /app/locales
COPY static /app/static
COPY app.py /app/app.py
COPY run.sh /run.sh
RUN sed -i 's/\r$//' /run.sh && chmod +x /run.sh

ENV APP_PORT=8084 \
    DATABASE_PORT=8185 \
    DEFAULT_LANGUAGE=pl \
    TRUST_CLOUDFLARE_HEADERS=true \
    LOG_LEVEL=info \
    TZ=Europe/Warsaw

EXPOSE 8084

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD curl -fsS http://127.0.0.1:${APP_PORT}/health || exit 1

CMD [ "/run.sh" ]
