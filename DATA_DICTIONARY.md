# GLOBAL FX INTELLIGENCE & CRASH MONITOR
## DATA DICTIONARY & SCHEMA SPECIFICATION (v1.0 RC)

---

### 1. Database Schema Inventory

The database contains 14 structured tables managed via SQLAlchemy declarative models:

| Table Name | Primary Key | Purpose | Rows (Initial Seed) |
| :--- | :--- | :--- | :--- |
| `countries` | `iso_alpha2` (PK) | Global sovereign country & territory registry | 250 |
| `currencies` | `iso_code` (PK) | Active ISO 4217 currencies and monetary regimes | 178 |
| `currency_usage` | `id` (PK, Auto) | Junction table for currency unions (EUR, CFA, USD) | 35 |
| `exchange_rate_providers` | `id` (PK, Auto) | Data providers, reliability tiers, and health metrics | 13 |
| `official_exchange_rates` | `id` (PK, Auto) | Time-series of official/central bank rates | Dynamic (276+) |
| `parallel_exchange_rates` | `id` (PK, Auto) | Time-series of parallel street market rates | Dynamic (16+) |
| `exchange_rate_snapshots` | `id` (PK, Auto) | Hourly & daily aggregate snapshots | Dynamic |
| `fx_spreads` | `id` (PK, Auto) | Official vs Parallel spread calculations | Dynamic (14+) |
| `fx_anomalies` | `id` (PK, Auto) | Detected statistical anomalies and spikes | Dynamic |
| `crash_alerts` | `id` (PK, Auto) | Multi-tier crash events with cooldown dedup keys | Dynamic |
| `telegram_subscribers` | `chat_id` (PK) | Authorized bot users and alert preferences | Dynamic |
| `alert_settings` | `id` (PK, Auto) | Per-user granular notification thresholds | Dynamic |
| `data_quality_logs` | `id` (PK, Auto) | Ingestion failures, HTTP errors, stale feeds | Dynamic |
| `agent_reports` | `id` (PK, Auto) | AI Macro Analyst and GitHub Scout reports | Dynamic |

---

### 2. Table Schemas & Field Definitions

#### 2.1 `countries`
- `iso_alpha2` (VARCHAR(2), PK): ISO 3166-1 alpha-2 code.
- `iso_alpha3` (VARCHAR(3), UNIQUE, NOT NULL): ISO 3166-1 alpha-3 code.
- `iso_numeric` (VARCHAR(3), NULLABLE): ISO 3166-1 numeric code.
- `country_name_ar` (VARCHAR(100), NOT NULL): Official Arabic country name.
- `country_name_en` (VARCHAR(100), NOT NULL): Official English country name.
- `region` (VARCHAR(50), NULLABLE): Continent / macro-region.
- `subregion` (VARCHAR(100), NULLABLE): Geographical sub-region.
- `territory_type` (VARCHAR(50), DEFAULT 'Sovereign State'): Sovereign State, Territory, Union.
- `status` (VARCHAR(30), DEFAULT 'Active'): Active, Monitored, Inactive.
- `has_active_parallel_market` (BOOLEAN, DEFAULT FALSE): Verified parallel market existence flag.
- `created_at` (TIMESTAMP WITH TIME ZONE): Record creation timestamp.

#### 2.2 `currencies`
- `iso_code` (VARCHAR(3), PK): ISO 4217 3-letter currency code.
- `currency_name_ar` (VARCHAR(100), NOT NULL): Arabic currency name.
- `currency_name_en` (VARCHAR(100), NOT NULL): English currency name.
- `country_iso_alpha3` (VARCHAR(3), FK to countries.iso_alpha3): Primary issuing jurisdiction.
- `fx_regime` (VARCHAR(50), NOT NULL): Free Float, Managed Float, Pegged, Dual Rate.
- `minor_unit` (INTEGER, DEFAULT 2): Decimal subdivisions (0, 2, 3).
- `symbol` (VARCHAR(10), NULLABLE): Currency symbol or glyph.
- `is_active` (BOOLEAN, DEFAULT TRUE): Active monetary status.
- `is_historical` (BOOLEAN, DEFAULT FALSE): Flag for legacy currencies.

#### 2.3 `currency_usage`
- `id` (INTEGER, PK, AUTOINCREMENT): Unique identifier.
- `currency_iso` (VARCHAR(3), FK): Currency code.
- `country_iso_alpha3` (VARCHAR(3), FK): Country code where used.
- `usage_type` (VARCHAR(30)): LEGAL_TENDER, PRIMARY, SECONDARY, PARALLEL_DOMINANT.
- `is_official` (BOOLEAN, DEFAULT TRUE): Official legal tender flag.

#### 2.4 `exchange_rate_providers`
- `id` (INTEGER, PK, AUTOINCREMENT): Unique provider ID.
- `provider_name` (VARCHAR(100), UNIQUE, NOT NULL): Official provider title.
- `provider_type` (VARCHAR(20), NOT NULL): OFFICIAL, PARALLEL, HYBRID.
- `api_endpoint` (VARCHAR(255), NULLABLE): Upstream API URL.
- `reliability_tier` (VARCHAR(20), NOT NULL): INSTITUTIONAL, COMMERCIAL, COMMUNITY.
- `is_active` (BOOLEAN, DEFAULT TRUE): Active collection status.
- `last_check_at` (TIMESTAMP WITH TIME ZONE): Last fetch attempt.
- `error_count` (INTEGER, DEFAULT 0): Total failed fetch attempts.
- `success_count` (INTEGER, DEFAULT 0): Total successful fetch attempts.
- `last_status_code` (INTEGER, NULLABLE): HTTP response code.
- `latency_ms` (FLOAT, NULLABLE): Network response latency in milliseconds.

#### 2.5 `official_exchange_rates`
- `id` (INTEGER, PK, AUTOINCREMENT): Unique record ID.
- `currency_iso` (VARCHAR(3), FK): Currency code.
- `rate_to_usd` (FLOAT, NOT NULL): Normalized rate ($1 \text{ USD} = X$).
- `buy_rate` (FLOAT, NULLABLE): Central bank buy rate.
- `sell_rate` (FLOAT, NULLABLE): Central bank sell rate.
- `provider_id` (INTEGER, FK): Source provider ID.
- `published_at` (TIMESTAMP WITH TIME ZONE, NOT NULL): Source publication timestamp.
- `observed_at` (TIMESTAMP WITH TIME ZONE): Collector retrieval timestamp.
- `recorded_at` (TIMESTAMP WITH TIME ZONE, INDEX): Database insertion timestamp.
- `confidence_level` (VARCHAR(20), DEFAULT 'VERIFIED'): VERIFIED, HIGH, MEDIUM, LOW.
- `raw_payload_json` (TEXT, NULLABLE): Original upstream payload for auditability.

#### 2.6 `parallel_exchange_rates`
- `id` (INTEGER, PK, AUTOINCREMENT): Unique record ID.
- `currency_iso` (VARCHAR(3), FK): Currency code.
- `rate_to_usd` (FLOAT, NOT NULL): Normalized rate ($1 \text{ USD} = X$).
- `buy_rate` (FLOAT, NULLABLE): Street buy rate.
- `sell_rate` (FLOAT, NULLABLE): Street sell rate.
- `market_location` (VARCHAR(100), NULLABLE): Market name (e.g. "Buenos Aires Dólar Blue").
- `provider_id` (INTEGER, FK): Source provider ID.
- `published_at` (TIMESTAMP WITH TIME ZONE, NOT NULL): Source publication timestamp.
- `observed_at` (TIMESTAMP WITH TIME ZONE): Collector retrieval timestamp.
- `recorded_at` (TIMESTAMP WITH TIME ZONE, INDEX): Database insertion timestamp.
- `supporting_sources_count` (INTEGER, DEFAULT 1): Independent sources agreeing on rate.
- `confidence_level` (VARCHAR(20), DEFAULT 'HIGH'): Confidence tier.
- `raw_payload_json` (TEXT, NULLABLE): Raw payload JSON.

#### 2.7 `crash_alerts`
- `id` (INTEGER, PK, AUTOINCREMENT): Unique alert ID.
- `currency_iso` (VARCHAR(3), FK): Currency code.
- `alert_type` (VARCHAR(50), NOT NULL): OFFICIAL_CRASH, PARALLEL_CRASH, SPREAD_EXPANSION.
- `risk_level` (INTEGER, NOT NULL): 0 (NORMAL) to 5 (CRITICAL).
- `depreciation_percentage` (FLOAT, NULLABLE): Computed depreciation.
- `timeframe_hours` (INTEGER, NOT NULL): Lookback window (1, 3, 6, 24, 168, 720).
- `previous_rate` (FLOAT, NULLABLE): Prior reference rate.
- `current_rate` (FLOAT, NULLABLE): Rate triggering alert.
- `spread_percentage` (FLOAT, NULLABLE): Gap percentage.
- `confidence_level` (VARCHAR(20), NOT NULL): Verification confidence.
- `dedup_key` (VARCHAR(100), INDEX): Deduplication key preventing repeat spam.
- `telegram_message_id` (VARCHAR(50), NULLABLE): Sent message ID.
- `is_sent` (BOOLEAN, DEFAULT FALSE): Broadcast status flag.
- `cooldown_until` (TIMESTAMP WITH TIME ZONE): Cooldown expiration timestamp.
- `created_at` (TIMESTAMP WITH TIME ZONE): Record creation timestamp.
