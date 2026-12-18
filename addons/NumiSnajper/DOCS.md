# NumiSnajper

**Opis:** NumiSnajper on port 8084  
**Wersjonowanie:** `YYYY.MM.DD.id`

## Aktualny stan (Hello World)

Obecna wersja to lekki kontener startowy (`Hello World`) przygotowany do weryfikacji instalacji, sieci i komunikacji pomiędzy aplikacją (`NumiSnajper`, port `8084`) a kontenerem bazodanowym (`NumiSnajperDatabase`, port `8085`).

## Konfiguracja opcji w Home Assistant

| Opcja | Domyślna wartość | Opis |
|---|---|---|
| `database_host` | `""` | Adres hosta kontenera `NumiSnajperDatabase` (np. wewnętrzny **Hostname** z zakładki *Informacje* dodatku `NumiSnajperDatabase` w HA lub IP hosta). |
| `database_port` | `8085` | Port komunikacji z `NumiSnajperDatabase`. |
| `log_level` | `"info"` | Poziom logowania (`debug`, `info`, `warning`, `error`). |

## Endpointy diagnostyczne

- `GET /` – strona startowa `Hello World` ze statusem kontenera i wynikiem testu połączenia z bazą.
- `GET /health` – status usługi w formacie JSON (używany również przez Docker `HEALTHCHECK`).
- `GET /health?db=1` – status usługi wraz z testem połączenia do `NumiSnajperDatabase`.

## Wystawienie przez Cloudflare Tunnel

Docelowy adres publiczny aplikacji: `https://snajper.butch.ovh`.  
W konfiguracji Cloudflare Tunnel należy skierować ruch **wyłącznie** na port `8084` (`NumiSnajper`). Kontener `NumiSnajperDatabase` (port `8085`) nie powinien być nigdzie wystawiany publicznie.
