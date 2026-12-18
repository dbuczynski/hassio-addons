# Changelog - NumiSnajper

Wszystkie istotne zmiany w aplikacji **NumiSnajper** są dokumentowane w tym pliku.

**Konwencja wersjonowania:** `YYYY.MM.DD.id`
- `YYYY.MM.DD` – data przygotowania wydania (Release)
- `id` – kolejny numer wydania w danym dniu (startując od `1`, np. `2026.12.18.1`, `2026.12.18.2`)

---

## [2026.12.18.2] - 2026-12-18

### Dodano
- **Wielojęzyczność (i18n) – 6 języków + grafiki per język:**
  - Automatyczne wykrywanie języka przeglądarki (`Accept-Language`) z domyślnym językiem **polskim (`pl`)** oraz kompletem tłumaczeń w plikach `locales/{pl,en,de,fr,es,it}.json` (polski, angielski, niemiecki, francuski, hiszpański, włoski).
  - Dynamiczne ładowanie grafik zależnie od języka (`/assets/img/<lang>/logo.svg`, `/assets/img/<lang>/banner.svg`) z automatycznym fallbackiem do domyślnego języka i katalogu `common`.
  - Rozszerzalna struktura: dodanie kolejnego języka w przyszłości wymaga wyłącznie dodania nowego pliku `locales/<kod>.json` i folderu `static/img/<kod>/`.
- **Konfiguracja Superadmina w HA i Dockerze:**
  - Nowe opcje `superadmin_email` oraz `superadmin_allowed_ips` (obsługa pojedynczych adresów IP i masek CIDR) w `config.yaml`, `run.sh` oraz `docker-compose.yml`.
  - Opcja `default_language` (domyślnie `pl`, przygotowana do zarządzania przez superadmina) oraz `trust_cloudflare_headers` (odczyt realnego IP klienta z `CF-Connecting-IP`).
- **Architektura zero-cookie (`0 cookies`):** przełączanie języka i komunikacja bez żadnych nagłówków `Set-Cookie`.

### Zmieniono
- Domyślny port połączenia z `NumiSnajperDatabase` zmieniony z `8085` na **`8185`** (pula portów sieci lokalnej LAN).
- Zaktualizowano `README.md` i `DOCS.md` pod topologię sieciową Cloudflare → Router DNAT `:8084` → `ha.local:8084`, kontrolę dostępu (konto oczekujące na akceptację), logowanie wielodostawcowe po adresie e-mail oraz szyfrowanie poświadczeń kluczem w RAM.

---

## [2026.12.18.1] - 2026-12-18

### Dodano
- Pierwsze wydanie szkieletu kontenera **NumiSnajper** (`Hello World`) działającego na porcie `8084`.
- Pełna definicja dodatku Home Assistant (`config.yaml`, `Dockerfile`, `run.sh`, `DOCS.md`) dla architektur `amd64` oraz `aarch64`.
- Obsługa uruchomienia w dwóch środowiskach: **Home Assistant Add-on** (odczyt `/data/options.json`) oraz **czysty Docker / Debian** (zmienne środowiskowe i `docker-compose.yml`).
- Lekki serwer HTTP w Pythonie (`app.py`) z ekranem startowym `Hello World`, endpointem diagnostycznym `/health` oraz testem łączności z kontenerem `NumiSnajperDatabase` (`/health?db=1`).
- Instrukcja instalacji dla Home Assistant oraz czystego Dockera w pliku `README.md`.
