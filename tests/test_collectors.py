import pytest
from datetime import datetime, timezone
from src.collectors.base import RateResult, BaseCollector
from src.collectors.official.frankfurter import FrankfurterCollector
from src.collectors.official.exchangerate_api import ExchangeRateApiCollector
from src.collectors.parallel.bluelytics import BluelyticsCollector


def test_rate_result_creation():
    now = datetime.now(timezone.utc)
    res = RateResult(
        currency_iso="ARS",
        rate_to_usd=1200.0,
        buy_rate=1180.0,
        sell_rate=1220.0,
        published_at=now,
        observed_at=now,
        market_location="Buenos Aires Informal",
        confidence_level="VERIFIED",
        supporting_sources_count=3,
    )
    assert res.currency_iso == "ARS"
    assert res.rate_to_usd == 1200.0
    assert res.confidence_level == "VERIFIED"
    assert res.supporting_sources_count == 3


def test_rate_result_single_source_cannot_be_verified():
    # If supporting sources count is < 2, confidence level MUST downgrade to HIGH
    now = datetime.now(timezone.utc)
    res = RateResult(
        currency_iso="EGP",
        rate_to_usd=50.0,
        published_at=now,
        confidence_level="VERIFIED",
        supporting_sources_count=1,
    )
    assert res.confidence_level == "HIGH"


def test_collector_initialization():
    fc = FrankfurterCollector()
    assert fc.provider_name == "Frankfurter (ECB)"
    assert fc.timeout == 15.0

    ex = ExchangeRateApiCollector()
    assert ex.provider_name == "ExchangeRate-API"

    bl = BluelyticsCollector()
    assert bl.provider_name == "Bluelytics Argentina"
