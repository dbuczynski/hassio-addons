# NumiSnajper

**Opis:** NumiSnajper on port 8084  
**Aktualna wersja:** `2026.12.18.2`  
**Format wersjonowania:** `YYYY.MM.DD.id` (data przygotowania Release + kolejny numer w danym dniu)

Kontener aplikacji webowej **NumiSnajper** – w obecnej wersji startowej udostępnia wielojęzyczną stronę testową `Hello World` (`pl`, `en`, `de`, `fr`, `es`, `it`), zlokalizowane grafiki SVG, konfigurację superadmina (`email` + dozwolone IP), politykę **zero ciasteczek (`0 cookies`)** oraz endpoint diagnostyczny `/health` na porcie `8084`.

---

## 1. Instalacja w Home Assistant (tymczasowe środowisko testowe)

### Krok 1: Dodanie / odświeżenie repozytorium dodatków
1. Otwórz Home Assistant i przejdź do **Ustawienia → Dodatki → Sklep z dodatkami** (*Settings → Add-ons → Add-on Store*).
2. Jeśli repozytorium nie jest jeszcze dodane: menu `⋮` → **Repozytoria** → wklej:
   ```text
   https://github.com/dbuczynski/hassio-addons
   ```
3. Jeśli repozytorium już istnieje, kliknij `⋮` → **Sprawdź aktualizacje** (*Check for updates*) i odśwież stronę (F5).

### Krok 2: Instalacja i konfiguracja dodatku `NumiSnajper`
1. Wybierz **NumiSnajper** (`NumiSnajper on port 8084`) z sekcji **dbuczynski HA Addons / Custom Components** i kliknij **Zainstaluj** (*Install*) / **Aktualizuj** (*Update*).
2. Przejdź do zakładki **Konfiguracja** (*Configuration*):
   - `database_host`: wpisz wewnętrzny **Hostname** z zakładki *Informacje* dodatku **NumiSnajperDatabase** (format `<hash>-numisnajper-database`) lub `ha.local` / IP hosta HA.
   - `database_port`: `8185`
   - `superadmin_email`: adres e-mail konta superadmina (np. `twoj.email@gmail.com`).
   - `superadmin_allowed_ips`: lista dozwolonych adresów IP lub podsieci CIDR, z których superadmin może się logować (np. `192.168.12.0/24` oraz Twój zewnętrzny adres IP).
   - `default_language`: `pl` (domyślny język aplikacji – fallback dla `Accept-Language`).
   - `trust_cloudflare_headers`: `true` (odczyt realnego IP klienta z `CF-Connecting-IP`).
   - `log_level`: `info`
3. W zakładce **Sieć** (*Network*) upewnij się, że port hosta to `8084`.
4. Kliknij **Uruchom** (*Start*).

### Krok 3: Weryfikacja działania
- Lokalnie w LAN: `http://ha.local:8084/`
- Publicznie przez Cloudflare: `https://snajper.butch.ovh/`
- Zmiana języka (bez ciasteczek): `/?lang=pl`, `/?lang=en`, `/?lang=de`, `/?lang=fr`, `/?lang=es`, `/?lang=it`
- Test zdrowia i połączenia z bazą (`8185`): `/health` oraz `/health?db=1`

---

## 2. Instalacja na czystym Dockerze (docelowy serwer Debian)

Gdy plik `/data/options.json` nie istnieje, skrypt `run.sh` automatycznie pobiera konfigurację ze zmiennych środowiskowych.

### Opcja A: Pełny stos `docker compose` (oba kontenery w jednej sieci)

```yaml
# /opt/numisnajper/docker-compose.yml
services:
  numisnajper-db:
    build: ./addons/NumiSnajperDatabase
    container_name: numisnajper-db
    restart: unless-stopped
    # Pula portów lokalnych LAN – dostępny w sieci lokalnej bez tunelowania (zablokowany od strony WAN na routerze)
    ports:
      - "8185:8185"
    environment:
      APP_PORT: "8185"
      DEFAULT_LANGUAGE: "pl"
      LOG_LEVEL: "info"
      TZ: "Europe/Warsaw"
    networks:
      - numisnajper_net

  numisnajper:
    build: ./addons/NumiSnajper
    container_name: numisnajper
    restart: unless-stopped
    depends_on:
      - numisnajper-db
    ports:
      - "8084:8084"
    environment:
      APP_PORT: "8084"
      DATABASE_HOST: "numisnajper-db"
      DATABASE_PORT: "8185"
      SUPERADMIN_EMAIL: "twoj.email@gmail.com"
      SUPERADMIN_ALLOWED_IPS: "192.168.12.0/24"
      DEFAULT_LANGUAGE: "pl"
      TRUST_CLOUDFLARE_HEADERS: "true"
      LOG_LEVEL: "info"
      TZ: "Europe/Warsaw"
    networks:
      - numisnajper_net

networks:
  numisnajper_net:
    driver: bridge
```

Uruchomienie:
```bash
git clone https://github.com/dbuczynski/hassio-addons.git /opt/numisnajper
cd /opt/numisnajper
docker compose up -d --build
```

### Opcja B: Pojedynczy kontener (`docker build` + `docker run`)

```bash
cd addons/NumiSnajper
docker network create numisnajper_net || true
docker build -t numisnajper:2026.12.18.2 .
docker run -d \
  --name numisnajper \
  --restart unless-stopped \
  --network numisnajper_net \
  -p 8084:8084 \
  -e DATABASE_HOST=numisnajper-db \
  -e DATABASE_PORT=8185 \
  -e SUPERADMIN_EMAIL="twoj.email@gmail.com" \
  -e SUPERADMIN_ALLOWED_IPS="192.168.12.0/24" \
  -e DEFAULT_LANGUAGE=pl \
  -e TRUST_CLOUDFLARE_HEADERS=true \
  numisnajper:2026.12.18.2
```

---

## 3. Sieć, Cloudflare i bezpieczeństwo

- **Cloudflare → Router → `ha.local:8084`:**
  - Domena `snajper.butch.ovh` kieruje ruch przez Cloudflare (TLS szyfrowany po stronie Cloudflare do przeglądarki użytkownika) na publiczny adres IP routera na porcie `8084`.
  - Firewall routera przepuszcza ruch przychodzący na porcie `8084` **wyłącznie z oficjalnych zakresów IP Cloudflare**, a reguła `DSTNAT` kieruje go na `ha.local:8084` (docelowo IP serwera Debian).
  - Dzięki temu `CF-Connecting-IP` jest wiarygodnym źródłem realnego IP klienta (wykorzystywanym m.in. do weryfikacji `superadmin_allowed_ips`).
- **Brak ciasteczek (`0 cookies`):** aplikacja nie wysyła nagłówków `Set-Cookie`. Docelowa autoryzacja OAuth/OIDC używa server-side `state` (PKCE) oraz tokenów `Authorization: Bearer` trzymanych po stronie klienta w `sessionStorage`.
- **Skarbiec poświadczeń (RAM):** docelowo poświadczenia użytkowników do serwisów zewnętrznych są szyfrowane w bazie (`AES-256-GCM`) kluczem głównym definiowanym przez superadmina i przechowywanym wyłącznie w pamięci RAM (po restarcie kontenera skarbiec startuje zablokowany do czasu odblokowania przez superadmina).

---

## 4. Wielojęzyczność (i18n) i dodawanie nowych języków

- Język dobierany jest automatycznie w kolejności:
  1. Jawny parametr `?lang=<kod>` lub nagłówek `X-App-Lang` (bez ciasteczek),
  2. Język przeglądarki z nagłówka `Accept-Language`,
  3. Domyślny język systemu (`default_language`, aktualnie `pl` – docelowo zmieniany w panelu superadmina).
- Obecnie wbudowane języki: **`pl`, `en`, `de`, `fr`, `es`, `it`**.
- **Jak dodać nowy język w przyszłości (bez zmian w kodzie aplikacji):**
  1. Utwórz plik `locales/<kod>.json` (np. `locales/cs.json`) na wzór `locales/en.json`.
  2. Dodaj zlokalizowane grafiki w `static/img/<kod>/` (brakujące pliki automatycznie korzystają z fallbacku języka domyślnego i `static/img/common/`).
  3. Aplikacja automatycznie wykryje nowy język przy starcie.
