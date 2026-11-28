import pytest
from src.engine.risk_classifier import RiskClassifier, RiskLevel
from src.engine.verification import VerificationEngine
from datetime import datetime, timezone, timedelta


def test_risk_classification_levels():
    # Level 0: Normal
    assert RiskClassifier.classify(depreciation_24h=0.5, spread_percentage=2.0) == RiskLevel.NORMAL

    # Level 1: Watch
    assert RiskClassifier.classify(depreciation_24h=1.8, spread_percentage=5.5) == RiskLevel.WATCH

    # Level 2: Warning
    assert RiskClassifier.classify(depreciation_24h=3.5, spread_percentage=12.0) == RiskLevel.WARNING

    # Level 3: High Risk
    assert RiskClassifier.classify(depreciation_24h=6.0, spread_percentage=22.0) == RiskLevel.HIGH_RISK

    # Level 4: Severe
    assert RiskClassifier.classify(depreciation_24h=11.0, spread_percentage=55.0) == RiskLevel.SEVERE

    # Level 5: Critical
    assert RiskClassifier.classify(depreciation_24h=16.0, supporting_sources=2) == RiskLevel.CRITICAL


def test_redenomination_detection():
    # If rate changes from 30,000 to 30.0 (factor of 1000)
    is_redeno, reason = VerificationEngine.detect_redenomination(30000.0, 30.0)
    assert is_redeno is True
    assert "factor ~1,000" in reason

    # Normal depreciation of 10%
    is_redeno, _ = VerificationEngine.detect_redenomination(40.0, 44.0)
    assert is_redeno is False


def test_quote_freshness():
    fresh_time = datetime.now(timezone.utc) - timedelta(hours=2)
    stale_time = datetime.now(timezone.utc) - timedelta(hours=50)

    assert VerificationEngine.check_quote_freshness(fresh_time) is True
    assert VerificationEngine.check_quote_freshness(stale_time) is False
