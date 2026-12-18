# Changelog - NumiSnajperDatabase

Wszystkie istotne zmiany w kontenerze **NumiSnajperDatabase** są dokumentowane w tym pliku.

**Konwencja wersjonowania:** `YYYY.MM.DD.id`
- `YYYY.MM.DD` – data przygotowania wydania (Release)
- `id` – kolejny numer wydania w danym dniu (startując od `1`, np. `2026.12.18.1`, `2026.12.18.2`)

---

## [2026.12.18.2] - 2026-12-18

### Zmieniono
- **Zmiana portu z `8085` na `8185` (pula portów sieci lokalnej LAN):**
  - Interfejs webowy bazy danych jest wyeksponowany bezpośrednio w sieci lokalnej (np. `http://ha.local:8185`) bez konieczności tunelowania SSH.
  - Zaktualizowano opis dodatku na `NumiSnajper on port 8185` oraz mapowanie portów w `config.yaml`, `Dockerfile`, `run.sh`, `docker-compose.yml` (`8185:8185`).

### Dodano
- **Wielojęzyczność (i18n) – 6 języków + grafiki per język (`pl`, `en`, `de`, `fr`, `es`, `it`):**
  - Automatyczne wykrywanie języka przeglądarki (`Accept-Language`) z domyślnym językiem polskim (`pl`) i opcjonalnym parametrem `?lang=<code>` (bez użycia ciasteczek).
  - Zlokalizowane grafiki SVG (`/assets/img/<lang>/logo.svg`, `/assets/img/<lang>/banner.svg`) z fallbackiem do `pl` / `common`.

---

## [2026.12.18.1] - 2026-12-18

### Dodano
- Pierwsze wydanie szkieletu kontenera **NumiSnajperDatabase** (`Hello World`) działającego na porcie `8085`.
- Pełna definicja dodatku Home Assistant (`config.yaml`, `Dockerfile`, `run.sh`, `DOCS.md`) dla architektur `amd64` oraz `aarch64`.
- Obsługa uruchomienia w dwóch środowiskach: **Home Assistant Add-on** (odczyt `/data/options.json`) oraz **czysty Docker / Debian**.
- Lekki serwer HTTP w Pythonie (`app.py`) z ekranem startowym `Hello World`, prezentacją wewnętrznego `hostname` kontenera oraz endpointem diagnostycznym `/health`.
- Instrukcja instalacji dla Home Assistant oraz czystego Dockera w pliku `README.md`.
