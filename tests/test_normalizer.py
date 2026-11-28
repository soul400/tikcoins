import pytest
from src.normalizer.engine import CurrencyNormalizer


def test_normalize_direct_quote():
    rate = CurrencyNormalizer.normalize_quote("EGP", 50.25)
    assert rate == 50.25


def test_normalize_indirect_quote_inversion():
    # 1 EUR = 1.08 USD -> 1 USD = 1/1.08 = 0.925926 EUR
    rate = CurrencyNormalizer.normalize_quote("EUR", 1.08, is_indirect=True)
    assert pytest.approx(rate, 0.0001) == 0.925926


def test_calculate_depreciation():
    # 1 USD was 40.0, now 44.0 -> currency weakened by 10%
    deprec = CurrencyNormalizer.calculate_depreciation(40.0, 44.0)
    assert deprec == 10.0


def test_calculate_appreciation():
    # 1 USD was 50.0, now 46.0 -> currency strengthened by 8%
    apprec = CurrencyNormalizer.calculate_appreciation(50.0, 46.0)
    assert apprec == 8.0


def test_calculate_spread():
    # Official = 40.0, Parallel = 48.0 -> Spread = 20%
    spread = CurrencyNormalizer.calculate_spread(40.0, 48.0)
    assert spread == 20.0


def test_calculate_spread_expansion():
    expansion = CurrencyNormalizer.calculate_spread_expansion(10.0, 20.0)
    assert expansion == 10.0
