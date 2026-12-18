# Changelog - NumiSnajperDatabase

Wszystkie istotne zmiany w kontenerze **NumiSnajperDatabase** są dokumentowane w tym pliku.

**Konwencja wersjonowania:** `YYYY.MM.DD.id`
- `YYYY.MM.DD` – data przygotowania wydania (Release)
- `id` – kolejny numer wydania w danym dniu (startując od `1`, np. `2026.12.18.1`, `2026.12.18.2`)

---

## [2026.12.18.1] - 2026-12-18

### Dodano
- Pierwsze wydanie szkieletu kontenera **NumiSnajperDatabase** (`Hello World`) działającego na porcie `8085`.
- Pełna definicja dodatku Home Assistant (`config.yaml`, `Dockerfile`, `run.sh`, `DOCS.md`) dla architektur `amd64` oraz `aarch64`.
- Obsługa uruchomienia w dwóch środowiskach: **Home Assistant Add-on** (odczyt `/data/options.json`) oraz **czysty Docker / Debian** (`docker-compose.yml` z domyślnym bindowaniem wyłącznie do `127.0.0.1:8085`).
- Lekki serwer HTTP w Pythonie (`app.py`) z ekranem startowym `Hello World`, prezentacją wewnętrznego `hostname` kontenera oraz endpointem diagnostycznym `/health`.
- Instrukcja instalacji dla Home Assistant oraz czystego Dockera w pliku `README.md`.
