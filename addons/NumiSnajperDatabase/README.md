# NumiSnajperDatabase

**Opis:** NumiSnajper on port 8085  
**Aktualna wersja:** `2026.12.18.1`  
**Format wersjonowania:** `YYYY.MM.DD.id` (data przygotowania Release + kolejny numer w danym dniu)

Kontener bazodanowy dla aplikacji **NumiSnajper** – w obecnej wersji startowej udostępnia stronę testową `Hello World` oraz endpoint diagnostyczny `/health` na porcie `8085`. Docelowo będzie przechowywał dane użytkowników aplikacji **NumiSnajper** (z pełną izolacją per użytkownik) oraz udostępniał wyłącznie lokalnie wizualny edytor bazy danych w stylu phpMyAdmin.

> **Ważne (bezpieczeństwo):** Baza danych **nie może być dostępna z zewnątrz**. Nie wystawiaj portu `8085` (ani docelowego portu silnika DB, np. `5432`) przez Cloudflare Tunnel ani przekierowanie portów na routerze.

---

## 1. Instalacja w Home Assistant (tymczasowe środowisko testowe)

### Krok 1: Dodanie / odświeżenie repozytorium dodatków
1. Otwórz Home Assistant i przejdź do **Ustawienia → Dodatki → Sklep z dodatkami** (*Settings → Add-ons → Add-on Store*).
2. Jeśli repozytorium jeszcze nie zostało dodane: menu (trzy kropki w prawym górnym rogu) → **Repozytoria** → dodaj:
   ```text
   https://github.com/dbuczynski/hassio-addons
   ```
3. Jeśli repozytorium już istnieje, kliknij trzy kropki → **Sprawdź aktualizacje** (*Check for updates*) i odśwież stronę.

### Krok 2: Instalacja dodatku `NumiSnajperDatabase`
1. Znajdź dodatek **NumiSnajperDatabase** (`NumiSnajper on port 8085`) w sekcji **dbuczynski HA Addons / Custom Components**.
2. Kliknij **Zainstaluj** (*Install*).
3. W zakładce **Sieć** (*Network*) sprawdź port `8085` (po zakończeniu testów w LAN możesz wyczyścić mapowanie portu hosta w HA, jeśli dostęp lokalny z przeglądarki nie jest wymagany – kontenery HA nadal widzą się po wewnętrznym DNS).
4. Kliknij **Uruchom** (*Start*).
5. Skopiuj wartość **Nazwa hosta** (*Hostname*) z zakładki **Informacje** – możesz ją wpisać w polu `database_host` w konfiguracji dodatku **NumiSnajper**, aby przetestować komunikację między kontenerami.

### Krok 3: Weryfikacja działania (wyłącznie z sieci lokalnej)
- Otwórz w przeglądarce w sieci lokalnej: `http://<IP_HOME_ASSISTANT>:8085/`
- Endpoint zdrowia: `http://<IP_HOME_ASSISTANT>:8085/health`

---

## 2. Instalacja na czystym Dockerze (docelowy serwer Debian)

Na docelowym serwerze z lekkim Debianem kontener uruchamiany jest w prywatnej sieci Docker (`numisnajper_net`), bez publikowania portów na publicznym interfejsie (`0.0.0.0`).

### Opcja A: Uruchomienie przez `docker compose` (zalecane)

Dostarczony plik `addons/NumiSnajperDatabase/docker-compose.yml` binduje port wyłącznie do pętli zwrotnej hosta (`127.0.0.1:8085:8085`):

```bash
cd addons/NumiSnajperDatabase
docker compose up -d --build
```

Aby otworzyć panel na porcie `8085` ze swojego komputera bez wystawiania go w internecie, użyj tunelu SSH:
```bash
ssh -L 8085:127.0.0.1:8085 user@<IP_SERWERA_DEBIAN>
```
Następnie otwórz lokalnie `http://127.0.0.1:8085/`.

### Opcja B: Samodzielne uruchomienie (`docker build` + `docker run`)

```bash
cd addons/NumiSnajperDatabase
docker network create numisnajper_net || true
docker build -t numisnajper-database:2026.12.18.1 .
docker run -d \
  --name numisnajper-db \
  --restart unless-stopped \
  --network numisnajper_net \
  -p 127.0.0.1:8085:8085 \
  -e LOG_LEVEL=info \
  numisnajper-database:2026.12.18.1
```

### Weryfikacja na czystym Dockerze
```bash
docker ps
docker logs -f numisnajper-db
curl -s http://127.0.0.1:8085/health
```

---

## 3. Docelowy silnik bazy i wizualny edytor (plan)

- **Rekomendowany silnik bazy danych:** **PostgreSQL 16** (stabilny, świetny do wieloużytkownikowych aplikacji z izolacją danych, transakcjami dla harmonogramu snajpera i obsługą kolumn `JSONB`).
- **Rekomendowany wizualny edytor na porcie `8085`:** **Adminer** (ultralekki, pojedynczy plik PHP w stylu phpMyAdmin, obsługuje PostgreSQL/MariaDB/SQLite, idealny na lekki Debian i HA) lub **pgAdmin 4** (bogatszy, cięższy RAM-owo).
- **Trwałość danych:** docelowo wolumen `/data/postgres` (w HA w katalogu `/data` objętym automatycznym backupem Home Assistant; na Debianie nazwany wolumen Docker lub bind mount `/srv/numisnajper/db`).
