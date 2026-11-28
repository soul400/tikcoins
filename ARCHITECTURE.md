# GLOBAL FX INTELLIGENCE & CRASH MONITOR
## SYSTEM ARCHITECTURE SPECIFICATION (v1.0 RC)

---

### 1. Architectural Overview

The **Global FX Intelligence & Crash Monitor** is an enterprise-grade sovereign currency monitoring, anomaly detection, and predictive intelligence platform. It tracks 250 countries and territories across 178 currencies, continuously scanning for official currency devaluations, parallel street market divergence, and reserve stress.

The system adopts an approved **Hybrid Architecture**:
- **Backend Core**: High-throughput asynchronous Python service built on **FastAPI**, **SQLAlchemy (AsyncIO)**, and **APScheduler**.
- **Modern Terminal Frontend**: High-fidelity cyber-financial command center cockpit matching the curved intelligence deck reference image, available both as a standalone **Static Glassmorphic Cockpit** (`static/index.html`) served directly by FastAPI and as an independent **Next.js 14 / TypeScript** terminal (`frontend/`).
- **Intelligence & Anomaly Engines**: Pure-math financial calculation core enforcing strict normalization ($1 \text{ USD} = X$), source-frequency aware crash detection, and consensus verification.
- **Autonomous AI Agents Room**: Specialized AI officers (**Macro Analyst** & **GitHub OSINT Scout**) generating institutional contextual intelligence under strict governance boundaries.
- **Telegram Command Suite**: Full 16-command interactive bot supporting subscriber authorization, real-time alerts, and granular alert preferences.

---

### 2. High-Level Architecture Diagram

```
+-----------------------------------------------------------------------------------+
|                           EXTERNAL DATA PROVIDERS                                 |
|                                                                                   |
|  [Official Institutional Feeds]                   [Parallel Market Feeds]         |
|  - Frankfurter.dev (ECB 31 currencies)             - Bluelytics (ARS Dolar Blue)  |
|  - Open ExchangeRate-API (160+ currencies)        - DolarApi (ARS / VES)         |
|  - Central Bank Public Portals                     - elTOQUE (CUP informal)       |
|                                                    - Monierate (NGN street)       |
+-----------------------------------------------------------------------------------+
                                    |
                                    v (HTTP Async with Latency Tracking)
+-----------------------------------------------------------------------------------+
|                        COLLECTOR & INGESTION LAYER                                |
|                                                                                   |
|  - BaseCollector (Latency measurement, status tracking, DataQualityLog recording) |
|  - RateResult Entity (Source separation, supporting_sources_count enforcement)   |
|  - Independent APScheduler Jobs (No cascading failure; isolated per-provider)     |
+-----------------------------------------------------------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------------------+
|                        FINANCIAL & ANOMALY ENGINES                                |
|                                                                                   |
|  - CurrencyNormalizer (Enforces 1 USD = X local units, depreciation formulas)     |
|  - CrashDetector (Source-frequency aware, timeframe window bounds check)          |
|  - SpreadMonitor (Parallel vs Official gap %, velocity acceleration calculation)  |
|  - VerificationEngine (Redenomination check, stale filtering, consensus gate)     |
|  - RiskClassifier (Levels 0-5; CRITICAL strictly requires >= 2 matching sources)   |
+-----------------------------------------------------------------------------------+
                                    |
            +-----------------------+-----------------------+
            |                                               |
            v                                               v
+-----------------------+                       +-----------------------+
|  RELATIONAL DATABASE  |                       |  AUTONOMOUS AI AGENTS |
|                       |                       |                       |
| SQLite / PostgreSQL   |                       | - Macro Analyst Agent |
| 14 Dedicated Tables   |                       | - GitHub Scout Agent  |
| (Async SQLAlchemy)    |                       | (AI Governance Guard) |
+-----------------------+                       +-----------------------+
            |                                               |
            +-----------------------+-----------------------+
                                    |
                                    v
+-----------------------------------------------------------------------------------+
|                             REST API & EVENT DISPATCH                             |
|                                                                                   |
|  FastAPI Router:                                                                  |
|  - /api/status, /api/countries, /api/currencies, /api/tickers                     |
|  - /api/risk-map (Geo-coordinates, crisis pulse nodes for 3D Globe)               |
|  - /api/analytics/predictive (Downward trendlines, liquidity projections)         |
|  - /api/providers/health (Latency ms, error rates, data quality logs)             |
|                                                                                   |
|  Telegram Dispatcher & Bot:                                                       |
|  - 16 interactive commands, chat authorization, cooldown deduplication            |
+-----------------------------------------------------------------------------------+
                                    |
            +-----------------------+-----------------------+
            |                                               |
            v                                               v
+-----------------------------------+   +-----------------------------------+
|      STATIC EMBEDDED COCKPIT      |   |        NEXT.JS 14 TERMINAL        |
|                                   |   |                                   |
| - static/index.html               |   | - frontend/ (React 18, Next.js 14)|
| - HTML5 Canvas 3D Rotating Globe  |   | - Tailwind CSS & Lucide Icons     |
| - Top Glowing Hazard Banners      |   | - Full RTL/LTR Bi-directional     |
| - Dual Horizontal Ticker Bars     |   | - Compiled & Type-safe Production |
| - Continuous Streaming Ticker     |   | - Direct API Proxy Integration    |
+-----------------------------------+   +-----------------------------------+
```

---

### 3. Key Subsystem Specifications

#### 3.1 Financial Normalization Convention
- All exchange rates throughout the platform are normalized to:
  $$\text{Units of Local Currency per 1 USD} \quad (1 \text{ USD} = X)$$
- For indirect quotes (e.g. $1 \text{ EUR} = 1.08 \text{ USD}$), the normalizer computes:
  $$\text{Rate} = \frac{1}{\text{Quote}}$$
- Currency depreciation is calculated using the mathematically sound formula:
  $$\text{Depreciation \%} = \frac{\text{Current Rate} - \text{Previous Rate}}{\text{Current Rate}} \times 100$$
- Parallel market spread is computed as:
  $$\text{Spread \%} = \frac{\text{Parallel Rate} - \text{Official Rate}}{\text{Official Rate}} \times 100$$

#### 3.2 Consensus and Confidence Governance
- **Rule 1 (Single Source Restriction)**: A single data source (even institutional ECB) can never trigger `CRITICAL` risk or `VERIFIED` confidence level. It is capped at `HIGH`.
- **Rule 2 (Verified Confidence)**: `VERIFIED` status is strictly reserved for quotes verified by $\ge 2$ independent matching sources.
- **Rule 3 (Source-Frequency Awareness)**: Intraday crash detection (1h, 3h, 6h) only operates when historical quotes exist within the specific timeframe window $[t - 1.5H, t - 0.5H]$. Daily feeds (ECB) are prevented from creating false intraday alerts.
- **Rule 4 (AI Governance)**: All agent reports carry an immutable disclaimer badge:
  `Automated AI Analysis - Pending Human Review`.
