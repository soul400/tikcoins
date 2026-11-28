# GLOBAL FX INTELLIGENCE & CRASH MONITOR
## PROVIDER CATALOG & DATA SOURCE SPECIFICATION (v1.0 RC)

---

### 1. Active Providers Matrix

All active data providers in the Global FX Intelligence platform are audited for legal terms, license compliance, update frequencies, and reliability tiers:

| Provider Name | Type | Coverage | Reliability Tier | Endpoint / Interface | Terms & License | Update Frequency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Frankfurter (ECB)** | OFFICIAL | 31 Major Global Currencies | INSTITUTIONAL | `https://api.frankfurter.dev/v1/latest` | Open Data / ECB Reference Data | Daily (~16:00 CET) |
| **ExchangeRate-API** | OFFICIAL | 160+ Sovereign Currencies | COMMERCIAL | `https://open.er-api.com/v6/latest/USD` | Public Free Tier (Open ER API) | Hourly / Daily |
| **Bluelytics** | PARALLEL | Argentina (ARS Dólar Blue) | COMMERCIAL | `https://api.bluelytics.com.ar/v2/latest` | Public Community API | Intraday (Every 10 min) |
| **DolarApi** | PARALLEL | Argentina (ARS) / Venezuela (VES) | COMMERCIAL | `https://dolarapi.com/v1/dolares/blue` | Public API (MIT) | Real-Time / Intraday |
| **elTOQUE** | PARALLEL | Cuba (CUP TRMI Informal) | COMMERCIAL | `https://api.eltoque.com` | Independent Media / Open Feed | Daily Median |
| **Monierate** | PARALLEL | Nigeria (NGN Parallel / P2P) | COMMERCIAL | `https://api.monierate.com` | Public API | Intraday (5-15 min) |
| **ECAP / Cash Market** | PARALLEL | Lebanon (LBP Street Cash) | COMMERCIAL | `https://lirarate.org/wp-json/lira/v1/rates` | Public Web Feed | Real-time Intraday |

---

### 2. Provider Ingestion Policies & Guardrails

1. **Failure Isolation**: Each provider runs on its own dedicated background task. If an external provider returns an HTTP error, 429 rate limit, or network timeout, the failure is logged to `DataQualityLog` and only affects that provider's health score. All other collectors proceed without interruption.
2. **Strict Currency Tagging**: Quotes are tagged strictly as `OFFICIAL` or `PARALLEL`. Under no circumstance are parallel rates written into official tables or vice-versa.
3. **No Zero Substitution**: If an external provider does not provide data for a currency, the record remains `None` (NULL). Zero substitution is strictly forbidden as it distorts financial calculations.
4. **Stale Feed Protection**: Quotes older than 48 hours are flagged as `STALE_DATA` and excluded from crash triggering.
