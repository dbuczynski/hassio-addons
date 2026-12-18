# NumiSnajper

**Opis:** NumiSnajper on port 8084  
**Wersjonowanie:** `YYYY.MM.DD.id` (aktualnie `2026.12.18.2`)

## Aktualny stan (Hello World + i18n + konfiguracja Superadmina)

Kontener startowy (`Hello World`) na porcie `8084`, przygotowany do weryfikacji instalacji, sieci, wielojęzyczności (`pl`, `en`, `de`, `fr`, `es`, `it`) wraz z grafikami per język, polityki zero-cookie oraz komunikacji z `NumiSnajperDatabase` na porcie `8185`.

## Konfiguracja opcji w Home Assistant

| Opcja | Domyślna wartość | Opis |
|---|---|---|
| `database_host` | `""` | Nazwa hosta kontenera `NumiSnajperDatabase` (z zakładki *Informacje* dodatku bazy) lub `ha.local` / IP LAN. |
| `database_port` | `8185` | Port komunikacji z `NumiSnajperDatabase` (pula portów lokalnych LAN). |
| `superadmin_email` | `""` | Adres e-mail konta superadmina (wspólny mianownik dla logowania Google / FB / GitHub itd.). |
| `superadmin_allowed_ips` | `[]` | Lista dozwolonych adresów IP lub podsieci CIDR (np. `192.168.12.0/24`, publiczne IP), z których superadmin może się logować. |
| `default_language` | `"pl"` | Domyślny język aplikacji (fallback, gdy przeglądarka nie podaje obsługiwanego języka). |
| `trust_cloudflare_headers` | `true` | Odczyt realnego IP użytkownika z nagłówka `CF-Connecting-IP` (bezpieczne, ponieważ router wpuszcza port `8084` wyłącznie z adresów IP Cloudflare). |
| `log_level` | `"info"` | Poziom logowania (`debug`, `info`, `warning`, `error`). |

## Endpointy diagnostyczne

- `GET /` (oraz `/?lang=pl|en|de|fr|es|it`) – strona startowa `Hello World` z przełącznikiem języka i zlokalizowanymi grafikami (bez ciasteczek).
- `GET /health` – status usługi w formacie JSON (bez ujawniania e-maila i listy IP superadmina).
- `GET /health?db=1` – status usługi wraz z testem połączenia do `NumiSnajperDatabase` (`8185`).
- `GET /assets/img/<lang>/<plik>` – zlokalizowane zasoby graficzne z fallbackiem do języka domyślnego i `common`.

## Topologia Cloudflare

Publiczny adres `https://snajper.butch.ovh` kieruje ruch z serwerów Cloudflare na publiczny adres routera na port `8084` (firewall routera dopuszcza na porcie `8084` wyłącznie zakresy IP Cloudflare) z regułą `DSTNAT :8084 -> ha.local:8084`. Port `8185` (`NumiSnajperDatabase`) pozostaje wyłącznie w sieci LAN.
