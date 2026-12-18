from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import html
import json
import mimetypes
import os
import pathlib
import socket
from urllib.parse import parse_qs, urlparse

APP_NAME = "NumiSnajperDatabase"
APP_VERSION = "2026.12.18.2"
APP_DESCRIPTION = "NumiSnajper on port 8185"
APP_PORT = int(os.environ.get("APP_PORT", "8185"))
RUNTIME_ENV = os.environ.get("RUNTIME_ENV", "docker")
LOG_LEVEL = os.environ.get("LOG_LEVEL", "info")
DEFAULT_LANGUAGE = os.environ.get("DEFAULT_LANGUAGE", "pl").strip().lower() or "pl"
STARTED_AT = datetime.now(timezone.utc).isoformat()

BASE_DIR = pathlib.Path(__file__).resolve().parent
LOCALES_DIR = BASE_DIR / "locales"
STATIC_IMG_DIR = BASE_DIR / "static" / "img"


def load_locales():
    locales = {}
    if LOCALES_DIR.is_dir():
        for path in sorted(LOCALES_DIR.glob("*.json")):
            code = path.stem.lower()
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    locales[code] = data
            except Exception as exc:
                print(f"[{APP_NAME}] Warning: failed loading locale {path}: {exc}", flush=True)
    return locales


LOCALES = load_locales()
EFFECTIVE_DEFAULT_LANG = DEFAULT_LANGUAGE if DEFAULT_LANGUAGE in LOCALES else ("pl" if "pl" in LOCALES else next(iter(LOCALES), "pl"))


def parse_accept_language(header_value):
    if not header_value:
        return []
    candidates = []
    for raw_part in header_value.split(","):
        part = raw_part.strip()
        if not part:
            continue
        pieces = [p.strip() for p in part.split(";")]
        tag = pieces[0].lower()
        q = 1.0
        for p in pieces[1:]:
            if p.startswith("q="):
                try:
                    q = float(p[2:])
                except ValueError:
                    q = 0.0
        candidates.append((q, tag))
    candidates.sort(key=lambda item: item[0], reverse=True)
    return [tag for _, tag in candidates]


def resolve_language(query_params, headers):
    # 1. Jawny parametr URL ?lang=xx (zero ciasteczek)
    q_lang = (query_params.get("lang", [""])[0] or "").strip().lower()
    if q_lang in LOCALES:
        return q_lang

    # 2. Opcjonalny nagłówek X-App-Lang (dla wywołań API/SPA bez ciasteczek)
    x_lang = (headers.get("X-App-Lang") or "").strip().lower()
    if x_lang in LOCALES:
        return x_lang

    # 3. Nagłówek Accept-Language z przeglądarki
    for tag in parse_accept_language(headers.get("Accept-Language", "")):
        if tag in LOCALES:
            return tag
        primary = tag.split("-")[0]
        if primary in LOCALES:
            return primary

    # 4. Domyślny język skonfigurowany w systemie (aktualnie Polski)
    return EFFECTIVE_DEFAULT_LANG


def tr(lang, key, **kwargs):
    bundle = LOCALES.get(lang) or LOCALES.get(EFFECTIVE_DEFAULT_LANG) or {}
    fallback = LOCALES.get(EFFECTIVE_DEFAULT_LANG) or {}
    text = bundle.get(key, fallback.get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def resolve_localized_image(lang, filename):
    safe_name = os.path.basename(filename)
    if not safe_name or safe_name != filename or ".." in safe_name:
        return None
    for candidate_lang in (lang, EFFECTIVE_DEFAULT_LANG, "common"):
        candidate = (STATIC_IMG_DIR / candidate_lang / safe_name).resolve()
        if candidate.is_file() and str(candidate).startswith(str(STATIC_IMG_DIR.resolve())):
            return candidate
    return None


def build_health_payload(lang):
    return {
        "service": APP_NAME,
        "description": APP_DESCRIPTION,
        "version": APP_VERSION,
        "status": "ok",
        "mode": "hello-world",
        "role": "database-placeholder",
        "port": APP_PORT,
        "network_scope": "lan-only",
        "runtime": RUNTIME_ENV,
        "hostname": socket.gethostname(),
        "log_level": LOG_LEVEL,
        "default_language": EFFECTIVE_DEFAULT_LANG,
        "active_language": lang,
        "available_languages": sorted(LOCALES.keys()),
        "cookies_used": False,
        "public_access": False,
        "started_at": STARTED_AT,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def render_home_html(lang):
    hostname = socket.gethostname()
    lang_links = []
    for code in sorted(LOCALES.keys()):
        meta = LOCALES[code].get("_meta", {})
        name = meta.get("name", code.upper())
        active_cls = " active" if code == lang else ""
        lang_links.append(f'<a class="lang-btn{active_cls}" href="/?lang={html.escape(code)}">{html.escape(code.upper())} · {html.escape(name)}</a>')

    return f"""<!DOCTYPE html>
<html lang="{html.escape(lang)}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(tr(lang, 'app_title'))} v{html.escape(APP_VERSION)}</title>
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
      max-width: 720px;
      width: 100%;
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 16px;
      padding: 28px;
      box-shadow: 0 20px 45px rgba(0, 0, 0, 0.4);
    }}
    .topbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 16px;
    }}
    .logo {{ max-width: 100%; height: auto; display: block; }}
    .banner {{ width: 100%; height: auto; display: block; margin: 14px 0 18px; border-radius: 10px; }}
    .lang-bar {{
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
      margin-bottom: 16px;
      font-size: 0.84rem;
      color: #94a3b8;
    }}
    .lang-btn {{
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid #334155;
      background: #0f172a;
      color: #cbd5e1;
      text-decoration: none;
      font-size: 0.8rem;
      font-weight: 600;
    }}
    .lang-btn:hover {{ border-color: #a78bfa; color: #f8fafc; }}
    .lang-btn.active {{ background: #6d28d9; border-color: #a78bfa; color: #ffffff; }}
    h1 {{ margin: 0 0 6px; font-size: 1.55rem; color: #a78bfa; }}
    .sub {{ margin: 0 0 14px; color: #94a3b8; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 12px;
      margin: 16px 0;
    }}
    .box {{
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 12px 14px;
    }}
    .label {{ font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; }}
    .val {{ margin-top: 4px; font-size: 0.96rem; font-weight: 600; word-break: break-word; }}
    .badge {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 600;
    }}
    .ok {{ background: #14532d; color: #86efac; }}
    .sec {{ background: #3b0764; color: #d8b4fe; }}
    .note {{
      margin-top: 14px;
      padding: 12px 14px;
      border-radius: 10px;
      background: #172554;
      border: 1px solid #1d4ed8;
      font-size: 0.9rem;
      line-height: 1.5;
    }}
    .links {{ margin-top: 18px; display: flex; gap: 14px; flex-wrap: wrap; }}
    .links a {{ color: #a78bfa; text-decoration: none; font-weight: 500; }}
    .links a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <main class="card">
    <div class="topbar">
      <img class="logo" src="/assets/img/{html.escape(lang)}/logo.svg" alt="{html.escape(tr(lang, 'app_title'))}" />
    </div>
    <div class="lang-bar">
      <span>{html.escape(tr(lang, 'lang_switcher_label'))}</span>
      {''.join(lang_links)}
    </div>
    <h1>{html.escape(tr(lang, 'hello_heading'))}</h1>
    <p class="sub">{html.escape(tr(lang, 'subtitle', version=APP_VERSION))}</p>
    <img class="banner" src="/assets/img/{html.escape(lang)}/banner.svg" alt="{html.escape(tr(lang, 'svg_banner_title'))}" />
    <div class="grid">
      <div class="box">
        <div class="label">{html.escape(tr(lang, 'status_label'))}</div>
        <div class="val"><span class="badge ok">{html.escape(tr(lang, 'status_ok'))}</span></div>
      </div>
      <div class="box">
        <div class="label">{html.escape(tr(lang, 'network_label'))}</div>
        <div class="val"><span class="badge sec">{html.escape(tr(lang, 'network_lan'))}</span></div>
      </div>
      <div class="box">
        <div class="label">{html.escape(tr(lang, 'runtime_label'))}</div>
        <div class="val">{html.escape(RUNTIME_ENV)}</div>
      </div>
      <div class="box">
        <div class="label">{html.escape(tr(lang, 'port_label'))}</div>
        <div class="val">{APP_PORT}</div>
      </div>
      <div class="box">
        <div class="label">{html.escape(tr(lang, 'cookies_label'))}</div>
        <div class="val">{html.escape(tr(lang, 'cookies_none'))}</div>
      </div>
    </div>
    <div class="box">
      <div class="label">{html.escape(tr(lang, 'hostname_label'))}</div>
      <div class="val"><code>{html.escape(hostname)}</code></div>
    </div>
    <div class="note">
      <strong>{html.escape(tr(lang, 'note_title'))}</strong> {html.escape(tr(lang, 'note_body'))}
    </div>
    <div class="links">
      <a href="/health?lang={html.escape(lang)}">{html.escape(tr(lang, 'link_health'))}</a>
    </div>
  </main>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, content_type, body_bytes, cache_control="no-store"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body_bytes)))
        self.send_header("Cache-Control", cache_control)
        self.end_headers()
        self.wfile.write(body_bytes)

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        lang = resolve_language(query, self.headers)

        if parsed.path.startswith("/assets/img/"):
            rel = parsed.path[len("/assets/img/"):].strip("/")
            parts = rel.split("/")
            if len(parts) == 2:
                req_lang, filename = parts[0].lower(), parts[1]
                asset_path = resolve_localized_image(req_lang, filename)
                if asset_path is not None:
                    ctype = mimetypes.guess_type(str(asset_path))[0] or "application/octet-stream"
                    if asset_path.suffix.lower() == ".svg":
                        ctype = "image/svg+xml; charset=utf-8"
                    self._send(200, ctype, asset_path.read_bytes(), cache_control="public, max-age=300")
                    return
            self._send(404, "application/json; charset=utf-8", json.dumps({"error": "Asset not found"}).encode("utf-8"))
            return

        if parsed.path == "/health":
            payload = json.dumps(build_health_payload(lang), ensure_ascii=False, indent=2).encode("utf-8")
            self._send(200, "application/json; charset=utf-8", payload)
            return

        if parsed.path in ("/", "/index.html"):
            body = render_home_html(lang).encode("utf-8")
            self._send(200, "text/html; charset=utf-8", body)
            return

        not_found = json.dumps({"error": "Not Found", "path": parsed.path}, ensure_ascii=False).encode("utf-8")
        self._send(404, "application/json; charset=utf-8", not_found)

    def log_message(self, format_str, *args):
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {self.address_string()} - {format_str % args}", flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", APP_PORT), Handler)
    print(f"[{APP_NAME}] Listening on http://0.0.0.0:{APP_PORT} (v{APP_VERSION}, env={RUNTIME_ENV}, default_lang={EFFECTIVE_DEFAULT_LANG}, locales={sorted(LOCALES.keys())})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
