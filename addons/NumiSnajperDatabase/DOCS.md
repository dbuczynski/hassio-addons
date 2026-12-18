# NumiSnajperDatabase

**Opis:** NumiSnajper on port 8085  
**Wersjonowanie:** `YYYY.MM.DD.id`

## Aktualny stan (Hello World)

Obecna wersja to lekki kontener startowy (`Hello World`) na porcie `8085`, przygotowany jako miejsce pod docelowy silnik bazy danych (rekomendacja: **PostgreSQL 16**) oraz wizualny edytor bazy w stylu phpMyAdmin (rekomendacja: **Adminer** lub **pgAdmin** dostępny na porcie `8085`).

## Bezpieczeństwo sieciowe

- Kontener **nie może** być wystawiony na świat (brak wpisu w Cloudflare Tunnel, brak przekierowania portu na routerze).
- W Home Assistant kontener komunikuje się z `NumiSnajper` po wewnętrznej sieci Supervisor (użyj nazwy hosta z zakładki **Informacje** dodatku `NumiSnajperDatabase`).
- Na czystym Dockerze (Debian) port `8085` jest bindowany wyłącznie na `127.0.0.1` (dostęp do wizualnego edytora np. przez tunel SSH lub VPN/Tailscale).

## Konfiguracja opcji w Home Assistant

| Opcja | Domyślna wartość | Opis |
|---|---|---|
| `log_level` | `"info"` | Poziom logowania (`debug`, `info`, `warning`, `error`). |

## Endpointy diagnostyczne

- `GET /` – strona startowa `Hello World` wraz z nazwą hosta kontenera.
- `GET /health` – status usługi w formacie JSON (wykorzystywany również przez `NumiSnajper` do testu łączności).
