# NumiSnajperDatabase

**Opis:** NumiSnajper on port 8185  
**Wersjonowanie:** `YYYY.MM.DD.id` (aktualnie `2026.12.18.2`)

## Aktualny stan (Hello World + i18n, port 8185 LAN)

Kontener startowy (`Hello World`) na porcie `8185` (pula portów sieci lokalnej LAN), przygotowany pod docelowy silnik bazy danych (**PostgreSQL 16**) oraz wizualny edytor webowy w stylu phpMyAdmin (**Adminer**) dostępny bezpośrednio w sieci lokalnej pod adresem `http://ha.local:8185` bez tunelowania.

## Bezpieczeństwo sieciowe

- Port `8185` należy do lokalnej puli portów – interfejs webowy jest bezpośrednio dostępny w sieci LAN (`http://ha.local:8185`).
- Ruch przychodzący z internetu (WAN) na port `8185` pozostaje zablokowany na routerze (brak reguły `DSTNAT` i brak wpisu w Cloudflare).

## Konfiguracja opcji w Home Assistant

| Opcja | Domyślna wartość | Opis |
|---|---|---|
| `default_language` | `"pl"` | Domyślny język interfejsu (fallback dla `Accept-Language`). |
| `log_level` | `"info"` | Poziom logowania (`debug`, `info`, `warning`, `error`). |

## Endpointy diagnostyczne

- `GET /` (oraz `/?lang=pl|en|de|fr|es|it`) – strona startowa `Hello World` wraz z nazwą hosta kontenera (bez ciasteczek).
- `GET /health` – status usługi w formacie JSON.
- `GET /assets/img/<lang>/<plik>` – zlokalizowane grafiki SVG.
