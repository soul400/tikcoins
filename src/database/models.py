from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    BigInteger,
    Index,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def utc_now():
    return datetime.now(timezone.utc)


class Country(Base):
    __tablename__ = "countries"

    iso_alpha2 = Column(String(2), primary_key=True)
    iso_alpha3 = Column(String(3), unique=True, nullable=False, index=True)
    iso_numeric = Column(String(3), nullable=True)
    country_name_ar = Column(String(100), nullable=False)
    country_name_en = Column(String(100), nullable=False)
    region = Column(String(50), nullable=True)
    subregion = Column(String(100), nullable=True)
    territory_type = Column(String(50), default="Sovereign State")  # Sovereign State, Territory, Union
    status = Column(String(30), default="Active")  # Active, Monitored, Inactive
    has_active_parallel_market = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    currencies = relationship("Currency", back_populates="country")
    currency_usages = relationship("CurrencyUsage", back_populates="country")


class Currency(Base):
    __tablename__ = "currencies"

    iso_code = Column(String(3), primary_key=True)
    currency_name_ar = Column(String(100), nullable=False)
    currency_name_en = Column(String(100), nullable=False)
    country_iso_alpha3 = Column(String(3), ForeignKey("countries.iso_alpha3"), nullable=False)
    fx_regime = Column(String(50), nullable=False)  # Free Float, Managed Float, Pegged, Dual Rate, Transition
    minor_unit = Column(Integer, default=2)
    symbol = Column(String(10), nullable=True)
    is_active = Column(Boolean, default=True)
    is_historical = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    country = relationship("Country", back_populates="currencies")
    usages = relationship("CurrencyUsage", back_populates="currency")
    official_rates = relationship("OfficialExchangeRate", back_populates="currency")
    parallel_rates = relationship("ParallelExchangeRate", back_populates="currency")
    spreads = relationship("FxSpread", back_populates="currency")
    alerts = relationship("CrashAlert", back_populates="currency")
    snapshots = relationship("ExchangeRateSnapshot", back_populates="currency")
    anomalies = relationship("FxAnomaly", back_populates="currency")


class CurrencyUsage(Base):
    __tablename__ = "currency_usage"

    id = Column(Integer, primary_key=True, autoincrement=True)
    currency_iso = Column(String(3), ForeignKey("currencies.iso_code"), nullable=False, index=True)
    country_iso_alpha3 = Column(String(3), ForeignKey("countries.iso_alpha3"), nullable=False, index=True)
    usage_type = Column(String(30), default="PRIMARY")  # PRIMARY, SECONDARY, LEGAL_TENDER, PARALLEL_DOMINANT
    is_official = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    currency = relationship("Currency", back_populates="usages")
    country = relationship("Country", back_populates="currency_usages")

    __table_args__ = (
        Index("idx_curr_usage_unique", "currency_iso", "country_iso_alpha3", unique=True),
    )


class ExchangeRateProvider(Base):
    __tablename__ = "exchange_rate_providers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider_name = Column(String(100), unique=True, nullable=False)
    provider_type = Column(String(20), nullable=False)  # OFFICIAL, PARALLEL, HYBRID
    api_endpoint = Column(String(255), nullable=True)
    reliability_tier = Column(String(20), nullable=False)  # INSTITUTIONAL, COMMERCIAL, COMMUNITY
    is_active = Column(Boolean, default=True)
    last_check_at = Column(DateTime(timezone=True), nullable=True)
    error_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    last_status_code = Column(Integer, nullable=True)
    latency_ms = Column(Float, nullable=True)

    official_rates = relationship("OfficialExchangeRate", back_populates="provider")
    parallel_rates = relationship("ParallelExchangeRate", back_populates="provider")
    quality_logs = relationship("DataQualityLog", back_populates="provider")


class OfficialExchangeRate(Base):
    __tablename__ = "official_exchange_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    currency_iso = Column(String(3), ForeignKey("currencies.iso_code"), nullable=False, index=True)
    rate_to_usd = Column(Float, nullable=False)
    buy_rate = Column(Float, nullable=True)
    sell_rate = Column(Float, nullable=True)
    provider_id = Column(Integer, ForeignKey("exchange_rate_providers.id"), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=False)
    observed_at = Column(DateTime(timezone=True), default=utc_now)
    recorded_at = Column(DateTime(timezone=True), default=utc_now, index=True)
    confidence_level = Column(String(20), default="VERIFIED")  # VERIFIED, HIGH, MEDIUM, LOW
    raw_payload_json = Column(Text, nullable=True)

    currency = relationship("Currency", back_populates="official_rates")
    provider = relationship("ExchangeRateProvider", back_populates="official_rates")

    __table_args__ = (
        Index("idx_official_curr_time", "currency_iso", "recorded_at"),
    )


class ParallelExchangeRate(Base):
    __tablename__ = "parallel_exchange_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    currency_iso = Column(String(3), ForeignKey("currencies.iso_code"), nullable=False, index=True)
    rate_to_usd = Column(Float, nullable=False)
    buy_rate = Column(Float, nullable=True)
    sell_rate = Column(Float, nullable=True)
    market_location = Column(String(100), nullable=True)
    provider_id = Column(Integer, ForeignKey("exchange_rate_providers.id"), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=False)
    observed_at = Column(DateTime(timezone=True), default=utc_now)
    recorded_at = Column(DateTime(timezone=True), default=utc_now, index=True)
    supporting_sources_count = Column(Integer, default=1)
    confidence_level = Column(String(20), nullable=False, default="HIGH")
    raw_payload_json = Column(Text, nullable=True)

    currency = relationship("Currency", back_populates="parallel_rates")
    provider = relationship("ExchangeRateProvider", back_populates="parallel_rates")

    __table_args__ = (
        Index("idx_parallel_curr_time", "currency_iso", "recorded_at"),
    )


class ExchangeRateSnapshot(Base):
    __tablename__ = "exchange_rate_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    currency_iso = Column(String(3), ForeignKey("currencies.iso_code"), nullable=False, index=True)
    snapshot_type = Column(String(20), default="HOURLY")  # HOURLY, DAILY
    official_rate = Column(Float, nullable=True)
    parallel_rate = Column(Float, nullable=True)
    spread_percentage = Column(Float, nullable=True)
    snapshot_time = Column(DateTime(timezone=True), nullable=False)
    recorded_at = Column(DateTime(timezone=True), default=utc_now, index=True)

    currency = relationship("Currency", back_populates="snapshots")

    __table_args__ = (
        Index("idx_snapshot_curr_time", "currency_iso", "snapshot_time"),
    )


class FxSpread(Base):
    __tablename__ = "fx_spreads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    currency_iso = Column(String(3), ForeignKey("currencies.iso_code"), nullable=False, index=True)
    official_rate = Column(Float, nullable=False)
    parallel_rate = Column(Float, nullable=False)
    spread_percentage = Column(Float, nullable=False)
    spread_expansion_24h = Column(Float, nullable=True)
    recorded_at = Column(DateTime(timezone=True), default=utc_now, index=True)

    currency = relationship("Currency", back_populates="spreads")

    __table_args__ = (
        Index("idx_spreads_curr_time", "currency_iso", "recorded_at"),
    )


class FxAnomaly(Base):
    __tablename__ = "fx_anomalies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    currency_iso = Column(String(3), ForeignKey("currencies.iso_code"), nullable=False, index=True)
    anomaly_type = Column(String(50), nullable=False)  # SPIKE, STALE_RATE, INVERTED_SPREAD, EXTREME_VOLATILITY, REDENOMINATION
    severity = Column(String(20), default="MEDIUM")  # LOW, MEDIUM, HIGH, CRITICAL
    detected_rate = Column(Float, nullable=False)
    expected_range_min = Column(Float, nullable=True)
    expected_range_max = Column(Float, nullable=True)
    description = Column(Text, nullable=False)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, index=True)

    currency = relationship("Currency", back_populates="anomalies")


class CrashAlert(Base):
    __tablename__ = "crash_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    currency_iso = Column(String(3), ForeignKey("currencies.iso_code"), nullable=False, index=True)
    alert_type = Column(String(50), nullable=False)  # OFFICIAL_CRASH, PARALLEL_CRASH, SPREAD_EXPANSION, ACCELERATION, RECOVERY
    risk_level = Column(Integer, nullable=False)  # 0 to 5
    depreciation_percentage = Column(Float, nullable=True)
    timeframe_hours = Column(Integer, nullable=False)
    previous_rate = Column(Float, nullable=True)
    current_rate = Column(Float, nullable=True)
    spread_percentage = Column(Float, nullable=True)
    confidence_level = Column(String(20), nullable=False)
    dedup_key = Column(String(100), nullable=True, index=True)
    telegram_message_id = Column(String(50), nullable=True)
    is_sent = Column(Boolean, default=False)
    cooldown_until = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    currency = relationship("Currency", back_populates="alerts")


class TelegramSubscriber(Base):
    __tablename__ = "telegram_subscribers"

    chat_id = Column(BigInteger, primary_key=True)
    username = Column(String(100), nullable=True)
    min_alert_level = Column(Integer, default=2)
    is_paused = Column(Boolean, default=False)
    is_authorized = Column(Boolean, default=True)
    subscribed_at = Column(DateTime(timezone=True), default=utc_now)

    settings = relationship("AlertSettings", back_populates="subscriber", uselist=False)


class AlertSettings(Base):
    __tablename__ = "alert_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chat_id = Column(BigInteger, ForeignKey("telegram_subscribers.chat_id"), unique=True, nullable=False)
    tracked_currencies_json = Column(Text, default="[]")  # e.g. ["EGP", "LBP", "ARS"]
    threshold_official_crash = Column(Float, default=5.0)
    threshold_parallel_crash = Column(Float, default=5.0)
    threshold_spread_expansion = Column(Float, default=10.0)
    mute_notifications = Column(Boolean, default=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now)

    subscriber = relationship("TelegramSubscriber", back_populates="settings")


class DataQualityLog(Base):
    __tablename__ = "data_quality_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider_id = Column(Integer, ForeignKey("exchange_rate_providers.id"), nullable=True)
    currency_iso = Column(String(3), nullable=True, index=True)
    issue_type = Column(String(50), nullable=False)  # HTTP_ERROR, TIMEOUT, SCHEMA_DRIFT, STALE_DATA, INVALID_VALUE, OUTLIER
    severity = Column(String(20), default="WARNING")  # INFO, WARNING, ERROR, CRITICAL
    details = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=utc_now, index=True)

    provider = relationship("ExchangeRateProvider", back_populates="quality_logs")


class AgentReport(Base):
    __tablename__ = "agent_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_name = Column(String(100), nullable=False)
    currency_iso = Column(String(3), nullable=True, index=True)
    report_type = Column(String(50), nullable=False)  # MACRO_ANALYSIS, GITHUB_SCOUT, INTEGRITY_AUDIT
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    full_content_markdown = Column(Text, nullable=False)
    sources_json = Column(Text, nullable=True)
    confidence_level = Column(String(20), default="HIGH")
    created_at = Column(DateTime(timezone=True), default=utc_now, index=True)
