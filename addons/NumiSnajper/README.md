# NumiSnajper

**Opis:** NumiSnajper on port 8084  
**Aktualna wersja:** `2026.12.18.1`  
**Format wersjonowania:** `YYYY.MM.DD.id` (data przygotowania Release + kolejny numer w danym dniu)

Kontener aplikacji webowej **NumiSnajper** – w obecnej wersji startowej udostępnia stronę testową `Hello World` oraz endpoint diagnostyczny `/health` na porcie `8084`. Docelowo będzie uruchamiał wieloużytkownikowy silnik oparty na rozwiązaniu dla **NumiMarket**, z logowaniem Google OAuth 2.0 / OIDC (bez przechowywania haseł po stronie aplikacji), osobnym zestawem danych na użytkownika zapisywanym w kontenerze `NumiSnajperDatabase` oraz silnikiem komunikacji zewnętrznej.

---

## 1. Instalacja w Home Assistant (tymczasowe środowisko testowe)

### Krok 1: Dodanie repozytorium dodatków
1. Otwórz Home Assistant i przejdź do **Ustawienia → Dodatki → Sklep z dodatkami** (*Settings → Add-ons → Add-on Store*).
2. Kliknij ikonę menu (trzy kropki w prawym górnym rogu) → **Repozytoria** (*Repositories*).
3. Jeśli repozytorium jeszcze nie jest dodane, wklej adres:
   ```text
   https://github.com/dbuczynski/hassio-addons
   ```
   i kliknij **Dodaj** (*Add*).
4. Jeśli repozytorium jest już dodane, kliknij trzy kropki → **Sprawdź aktualizacje** (*Check for updates*) i odśwież stronę (F5).

### Krok 2: Instalacja dodatku `NumiSnajper`
1. Na liście w sklepie znajdź sekcję **dbuczynski HA Addons / Custom Components**.
2. Wybierz dodatek **NumiSnajper** (`NumiSnajper on port 8084`) i kliknij **Zainstaluj** (*Install*).
3. Po zakończeniu budowania obrazu przejdź do zakładki **Konfiguracja** (*Configuration*):
   - `database_host` *(opcjonalnie)*: wpisz wewnętrzny **Hostname** widoczny na zakładce *Informacje* dodatku **NumiSnajperDatabase** (format `<hash>-numisnajper-database`) lub lokalne IP hosta HA, aby przetestować komunikację między kontenerami.
   - `database_port`: `8085`
   - `log_level`: `info`
4. W zakładce **Sieć** (*Network*) upewnij się, że port hosta jest ustawiony na `8084`.
5. Wróć do zakładki **Informacje** i kliknij **Uruchom** (*Start*).

### Krok 3: Weryfikacja działania
- Otwórz w przeglądarce: `http://<IP_HOME_ASSISTANT>:8084/`
- Sprawdź endpoint zdrowia: `http://<IP_HOME_ASSISTANT>:8084/health`
- Sprawdź test łączności z kontenerem bazy: `http://<IP_HOME_ASSISTANT>:8084/health?db=1`

---

## 2. Instalacja na czystym Dockerze (docelowy serwer Debian)

Kontener jest w pełni niezależny od Home Assistant. Gdy plik `/data/options.json` nie istnieje, skrypt `run.sh` automatycznie przełącza się na konfigurację ze zmiennych środowiskowych.

### Opcja A: Uruchomienie przez `docker compose` (zalecane – cały stos z prywatną siecią bazy)

Utwórz na serwerze Debian katalog projektu (np. `/opt/numisnajper`) i po sklonowaniu repozytorium uruchom oba kontenery w jednej prywatnej sieci Docker, gdzie **baza danych nie jest wystawiona na zewnątrz**:

```yaml
# /opt/numisnajper/docker-compose.yml
services:
  numisnajper-db:
    build: ./addons/NumiSnajperDatabase
    container_name: numisnajper-db
    restart: unless-stopped
    # Baza i jej panel NIE są wystawiane na 0.0.0.0 – dostęp wyłącznie z localhost (np. przez tunel SSH) lub sieci wewnętrznej Dockera
    ports:
      - "127.0.0.1:8085:8085"
    environment:
      APP_PORT: "8085"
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
    # Jeśli korzystasz z Cloudflare Tunnel (cloudflared) na tym samym hoście, możesz zawęzić do 127.0.0.1:8084:8084
    ports:
      - "8084:8084"
    environment:
      APP_PORT: "8084"
      DATABASE_HOST: "numisnajper-db"
      DATABASE_PORT: "8085"
      LOG_LEVEL: "info"
      TZ: "Europe/Warsaw"
    networks:
      - numisnajper_net

networks:
  numisnajper_net:
    driver: bridge
```

Uruchomienie stosu:
```bash
git clone https://github.com/dbuczynski/hassio-addons.git /opt/numisnajper
cd /opt/numisnajper
docker compose up -d --build
```

### Opcja B: Samodzielne uruchomienie pojedynczego kontenera (`docker build` + `docker run`)

```bash
cd addons/NumiSnajper
docker network create numisnajper_net || true
docker build -t numisnajper:2026.12.18.1 .
docker run -d \
  --name numisnajper \
  --restart unless-stopped \
  --network numisnajper_net \
  -p 8084:8084 \
  -e DATABASE_HOST=numisnajper-db \
  -e DATABASE_PORT=8085 \
  -e LOG_LEVEL=info \
  numisnajper:2026.12.18.1
```

Lub używając dostarczonego pliku `addons/NumiSnajper/docker-compose.yml`:
```bash
cd addons/NumiSnajper
docker compose up -d --build
```

### Weryfikacja na czystym Dockerze
```bash
docker ps
docker logs -f numisnajper
curl -s http://127.0.0.1:8084/health?db=1
```

---

## 3. Publikacja pod `snajper.butch.ovh` (Cloudflare Tunnel)

- W panelu Cloudflare Zero Trust (lub konfiguracji `cloudflared`) dodaj **Public Hostname**:
  - **Hostname:** `snajper.butch.ovh`
  - **Service:** `http://<IP_LOKALNE_LUB_KONTENERA>:8084`
- **Ważne:** Port `8085` (`NumiSnajperDatabase`) **nie może** mieć własnego wpisu w Cloudflare Tunnel ani przekierowania portów na routerze.

---

## 4. Kierunek rozwoju (Roadmap)

- Logowanie wyłącznie przez zewnętrznego dostawcę tożsamości (**Google OAuth 2.0 / OIDC**) z możliwością łatwego dopięcia kolejnych dostawców (GitHub, Microsoft, Apple).
- Pełna izolacja danych per użytkownik (multi-tenant w relacyjnej bazie `NumiSnajperDatabase`).
- Migracja silnika z `MODULES/Numimarket/snajper` (kolejka zleceń, pre-warm sesji, komunikacja zewnętrzna napędzana zestawami użytkowników).
- Zabezpieczenie komunikacji z bazą wyłącznie w prywatnej sieci kontenerów.
