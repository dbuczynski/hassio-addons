# NumiSnajperDatabase

**Opis:** NumiSnajper on port 8185  
**Aktualna wersja:** `2026.12.18.2`  
**Format wersjonowania:** `YYYY.MM.DD.id` (data przygotowania Release + kolejny numer w danym dniu)

Kontener bazodanowy dla aplikacji **NumiSnajper** działający na porcie **`8185`** (pula portów dostępnych wyłącznie w sieci lokalnej LAN). Interfejs webowy bazy jest bezpośrednio dostępny w sieci lokalnej bez tunelowania (np. `http://ha.local:8185`), a ruch z internetu (WAN) pozostaje zablokowany na routerze.

---

## 1. Instalacja w Home Assistant (tymczasowe środowisko testowe)

### Krok 1: Dodanie / odświeżenie repozytorium dodatków
1. Otwórz Home Assistant i przejdź do **Ustawienia → Dodatki → Sklep z dodatkami** (*Settings → Add-ons → Add-on Store*).
2. Jeśli repozytorium jeszcze nie zostało dodane: menu `⋮` → **Repozytoria** → dodaj:
   ```text
   https://github.com/dbuczynski/hassio-addons
   ```
3. Jeśli repozytorium już istnieje, kliknij `⋮` → **Sprawdź aktualizacje** (*Check for updates*) i odśwież stronę (F5).

### Krok 2: Instalacja dodatku `NumiSnajperDatabase`
1. Wybierz **NumiSnajperDatabase** (`NumiSnajper on port 8185`) z sekcji **dbuczynski HA Addons / Custom Components**.
2. Kliknij **Zainstaluj** (*Install*) / **Aktualizuj** (*Update*).
3. W zakładce **Sieć** (*Network*) upewnij się, że port hosta to **`8185`**.
4. Kliknij **Uruchom** (*Start*).
5. Skopiuj **Hostname** z zakładki **Informacje** i wpisz go jako `database_host` (z `database_port: 8185`) w dodatku **NumiSnajper**.

### Krok 3: Weryfikacja w sieci lokalnej (bez tunelowania)
- Interfejs webowy: `http://ha.local:8185/` (lub `http://<IP_HOME_ASSISTANT>:8185/`)
- Zmiana języka (bez ciasteczek): `http://ha.local:8185/?lang=pl|en|de|fr|es|it`
- Endpoint zdrowia: `http://ha.local:8185/health`

---

## 2. Instalacja na czystym Dockerze (docelowy serwer Debian)

Kontener wystawia interfejs webowy na porcie **`8185`** w sieci lokalnej LAN (pula portów lokalnych, brak przekierowania na routerze dla ruchu z internetu).

### Opcja A: Uruchomienie przez `docker compose`

```bash
cd addons/NumiSnajperDatabase
docker compose up -d --build
```

### Opcja B: Samodzielne uruchomienie (`docker build` + `docker run`)

```bash
cd addons/NumiSnajperDatabase
docker network create numisnajper_net || true
docker build -t numisnajper-database:2026.12.18.2 .
docker run -d \
  --name numisnajper-db \
  --restart unless-stopped \
  --network numisnajper_net \
  -p 8185:8185 \
  -e DEFAULT_LANGUAGE=pl \
  -e LOG_LEVEL=info \
  numisnajper-database:2026.12.18.2
```

### Weryfikacja na czystym Dockerze
```bash
docker ps
docker logs -f numisnajper-db
curl -s http://127.0.0.1:8185/health
```

---

## 3. Docelowy silnik bazy i wizualny edytor

- **Silnik bazy danych:** **PostgreSQL 16** (port wewnętrzny `5432` wyłącznie w prywatnej sieci kontenerów, bez wystawiania na zewnątrz).
- **Wizualny edytor webowy na porcie `8185` (LAN):** **Adminer** (lekki interfejs w stylu phpMyAdmin dostępny bezpośrednio pod `http://ha.local:8185` w sieci lokalnej, bez konieczności tunelowania).
- **Trwałość danych:** wolumen `/data/postgres` (w HA automatycznie objęty kopiami zapasowymi; na Debianie trwały wolumen Dockera).
