# Sistem de Recomandare pentru Articole: Monolit vs Event-Driven Microservices

**Raport: Arhitectura Sistemelor Software**

## Introducere

Acest proiect implementează un **sistem de recomandare pentru articole de știri** în două arhitecturi diferite:

1. **Monolit (Monolithic)**: Un singur serviciu cu o singură bază de date
2. **EDA (Event-Driven Architecture)**: Microservicii separate comunicând prin Redis Streams

Scopul este să compare performanța, scalabilitatea și complexity al celor două abordări sub presiune (1000+ utilizatori simultani).

---

## Quick Start - `run-all.ps1`

### Ce face scriptul?

```powershell
.\run-all.ps1
```

Scriptul automatizează întregul proces de setup:

1. Start Docker containers
    - Monolith DB (PostgreSQL:5432)
    - Articles DB — EDA (PostgreSQL:5433)
    - Recommendations DB — EDA (PostgreSQL:5434)
    - Redis (6379) — Event stream

2. Sync Python dependencies
    - Run uv sync (or equivalent dependency sync command)

3. Spawn services in separate windows
    1. Monolith Service (port 8000)
    2. Article Service — EDA (port 8001)
    3. Recommendation Service — EDA (port 8002)
    4. Recommendation Worker (async processor)
    5. Locust Load Test UI (port 8089)

### Pași pentru a rula

1. **Asigură-te că Docker este pornit**

   ```powershell
   docker ps
   ```

2. **Rulează scriptul din rădăcina proiectului**

   ```powershell
   cd d:\Programming\ASS\news_recommender_project
   .\run-all.ps1
   ```

3. **Așteptă ca serviciile să se inițializeze** (~30 secunde)
   - Vei vedea 5 ferestre PowerShell deschizând automat
   - Fiecare va afișa logs în timp real

4. **Deschide Locust Web UI**

   ```
   http://localhost:8089
   ```

### Configurare Load Test (Locust)

În interfața Locust:

1. **Setează parametrii:**
   - **Number of users**: 100-1000
   - **Spawn rate**: 10-50 (utilizatori/secundă)
   - **Run time**: 5m (5 minute)

2. **Click START** - Testul compară:
   - `MonolithUser` class (postează și citeşte din port 8000)
   - `EDAUser` class (postează pe 8001, citeşte de pe 8002)

3. **Observă statisticile live:**
   - RPS (Requests Per Second)
   - Response times (min, median, 95th, 99th percentile)
   - Failure rate (%)
