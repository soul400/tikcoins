# GLOBAL FX INTELLIGENCE & CRASH MONITOR
## OPERATIONAL RUNBOOK (v1.0 RC)

---

### 1. Environment & Prerequisites

- **Python**: Version 3.11+
- **Node.js**: Version 18+ (tested on Node v26.13.0, npm 11.6.0)
- **Database**: SQLite (default `data/global_fx.db`) or PostgreSQL
- **OS**: Windows / Linux / macOS

---

### 2. Quickstart & Service Execution

#### 2.1 Backend Core (FastAPI & Scheduler)
To launch the backend API server, background scheduler, and embedded command center cockpit:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run database migrations & seed reference data
python -m src.database.migrate
python src/database/seed_data.py

# 3. Launch the platform runner
python src/runner.py
```

The service will start on `http://127.0.0.1:8000`:
- **Embedded Cockpit (Matching Reference Image)**: `http://127.0.0.1:8000/`
- **Interactive OpenAPI Documentation**: `http://127.0.0.1:8000/docs`
- **System Health Status Endpoint**: `http://127.0.0.1:8000/api/status`

#### 2.2 Next.js Modern Frontend
To run the independent Next.js frontend in development or production mode:

```bash
# Navigate to frontend
cd frontend

# Development server (port 3000)
npm run dev

# Production build and start
npm run build
npm start
```
The Next.js frontend will be accessible at `http://localhost:3000` with API calls automatically proxied to the FastAPI backend at `http://127.0.0.1:8000`.

---

### 3. Automated Test Execution

Run the complete verification test suite:

```bash
pytest -v
```

All 18 automated tests verify:
- Financial normalization and quote inversion
- Depreciation and appreciation mathematical accuracy
- Spread and spread velocity acceleration formulas
- Risk classification levels (0 to 5)
- Redenomination / zero-drop detection ($100\times$, $1000\times$, $1000000\times$)
- Stale quote filtering (> 48 hours)
- Single-source confidence downgrade (Rule: single source cannot be `VERIFIED`)
- REST API contracts (`/api/status`, `/api/risk-map`, `/api/tickers`, `/api/providers/health`)
- AI Macro Analyst and GitHub Scout execution

---

### 4. Operational Maintenance & Health Monitoring

- **Check Provider Latency & Health**:
  Query `GET /api/providers/health` to inspect latency in milliseconds, error counts, and last check timestamps.
- **Inspect Ingestion Anomalies**:
  Query `GET /api/anomalies` to review any detected market spikes or feed disruptions.
- **Database Backups**:
  Database backup files are located in `data/`. Pre-sprint verified backup is preserved at `data/global_fx_backup_pre_p1.db`.
