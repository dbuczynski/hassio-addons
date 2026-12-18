from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import html
import json
import os
import socket
import urllib.error
import urllib.request

APP_NAME = "NumiSnajper"
APP_VERSION = "2026.12.18.1"
APP_DESCRIPTION = "NumiSnajper on port 8084"
APP_PORT = int(os.environ.get("APP_PORT", "8084"))
RUNTIME_ENV = os.environ.get("RUNTIME_ENV", "docker")
LOG_LEVEL = os.environ.get("LOG_LEVEL", "info")
DATABASE_HOST = os.environ.get("DATABASE_HOST", "").strip()
DATABASE_PORT = int(os.environ.get("DATABASE_PORT", "8085"))
STARTED_AT = datetime.now(timezone.utc).isoformat()


def check_database_status():
    if not DATABASE_HOST:
        return {
            "configured": False,
            "reachable": False,
            "target": None,
            "detail": "Nie ustawiono DATABASE_HOST (opcjonalne w wersji Hello World).",
        }

    url = f"http://{DATABASE_HOST}:{DATABASE_PORT}/health"
    try:
        req = urllib.request.Request(url, method="GET")
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=3) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(body)
            except Exception:
                parsed = body
            return {
                "configured": True,
                "reachable": resp.status == 200,
                "target": url,
                "http_status": resp.status,
                "response": parsed,
            }
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {
            "configured": True,
            "reachable": False,
            "target": url,
            "detail": str(exc),
        }


def build_health_payload(include_db=False):
    payload = {
        "service": APP_NAME,
        "description": APP_DESCRIPTION,
        "version": APP_VERSION,
        "status": "ok",
        "mode": "hello-world",
        "port": APP_PORT,
        "runtime": RUNTIME_ENV,
        "hostname": socket.gethostname(),
        "log_level": LOG_LEVEL,
        "started_at": STARTED_AT,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if include_db:
        payload["database_check"] = check_database_status()
    return payload


def render_home_html():
    db = check_database_status()
    if not db["configured"]:
        db_badge = '<span class="badge warn">Nie skonfigurowano</span>'
        db_info = html.escape(db["detail"])
    elif db["reachable"]:
        db_badge = '<span class="badge ok">Połączono</span>'
        db_info = html.escape(f"OK ({db['target']})")
    else:
        db_badge = '<span class="badge err">Brak połączenia</span>'
        db_info = html.escape(f"{db['target']} -> {db.get('detail', 'błąd')}")

    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(APP_NAME)} v{html.escape(APP_VERSION)}</title>
  <style>
    :root {{ color-scheme: dark; }}
    body {{
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: #0f172a;
      color: #e2e8f0;
      display: flex;
      min-height: 100vh;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }}
    .card {{
      max-width: 680px;
      width: 100%;
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 16px;
      padding: 28px;
      box-shadow: 0 20px 45px rgba(0, 0, 0, 0.4);
    }}
    h1 {{ margin: 0 0 6px; font-size: 1.8rem; color: #38bdf8; }}
    .sub {{ margin: 0 0 20px; color: #94a3b8; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 12px;
      margin: 18px 0;
    }}
    .box {{
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 12px 14px;
    }}
    .label {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; }}
    .val {{ margin-top: 4px; font-size: 0.98rem; font-weight: 600; word-break: break-word; }}
    .badge {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 600;
    }}
    .ok {{ background: #14532d; color: #86efac; }}
    .warn {{ background: #451a03; color: #fcd34d; }}
    .err {{ background: #450a0a; color: #fca5a5; }}
    .links {{ margin-top: 18px; display: flex; gap: 12px; flex-wrap: wrap; }}
    a {{ color: #38bdf8; text-decoration: none; font-weight: 500; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <main class="card">
    <h1>Hello World — {html.escape(APP_NAME)}</h1>
    <p class="sub">{html.escape(APP_DESCRIPTION)} • Wersja <code>{html.escape(APP_VERSION)}</code></p>
    <div class="grid">
      <div class="box">
        <div class="label">Status kontenera</div>
        <div class="val"><span class="badge ok">Działa (Hello World)</span></div>
      </div>
      <div class="box">
        <div class="label">Środowisko uruchomieniowe</div>
        <div class="val">{html.escape(RUNTIME_ENV)}</div>
      </div>
      <div class="box">
        <div class="label">Port nasłuchu</div>
        <div class="val">{APP_PORT}</div>
      </div>
      <div class="box">
        <div class="label">Hostname kontenera</div>
        <div class="val">{html.escape(socket.gethostname())}</div>
      </div>
    </div>
    <div class="box">
      <div class="label">Połączenie z NumiSnajperDatabase (8085)</div>
      <div class="val">{db_badge} <span style="font-weight:400; color:#cbd5e1; margin-left:6px;">{db_info}</span></div>
    </div>
    <div class="links">
      <a href="/health">/health (JSON)</a>
      <a href="/health?db=1">/health?db=1 (JSON + test bazy)</a>
    </div>
  </main>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, content_type, body_bytes):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body_bytes)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body_bytes)

    def do_GET(self):
        if self.path.startswith("/health"):
            include_db = "db=1" in self.path
            payload = json.dumps(build_health_payload(include_db=include_db), ensure_ascii=False, indent=2).encode("utf-8")
            self._send(200, "application/json; charset=utf-8", payload)
            return

        if self.path in ("/", "/index.html"):
            body = render_home_html().encode("utf-8")
            self._send(200, "text/html; charset=utf-8", body)
            return

        not_found = json.dumps({"error": "Not Found", "path": self.path}, ensure_ascii=False).encode("utf-8")
        self._send(404, "application/json; charset=utf-8", not_found)

    def log_message(self, format_str, *args):
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {self.address_string()} - {format_str % args}", flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", APP_PORT), Handler)
    print(f"[{APP_NAME}] Listening on http://0.0.0.0:{APP_PORT} (v{APP_VERSION}, env={RUNTIME_ENV})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
