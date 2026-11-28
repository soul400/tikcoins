from typing import Optional, Tuple
from datetime import datetime, timezone


class CurrencyNormalizer:
    """
    Standardizes all currency quotations to units of Local Currency per 1 US Dollar (USD).
    Formula: 1 USD = X Local Currency Units.
    """

    # Currencies typically quoted indirectly in forex markets (USD per 1 Foreign Unit)
    INDIRECT_QUOTED_CURRENCIES = {"EUR", "GBP", "AUD", "NZD", "IEP", "BIF"}

    @classmethod
    def normalize_quote(
        cls,
        currency_iso: str,
        raw_rate: float,
        is_indirect: bool = False,
        precision: int = 6,
    ) -> float:
        """
        Convert any quote into standard: 1 USD = X Local Currency.
        If is_indirect is True (e.g., 1 EUR = 1.08 USD), inverts to 1/1.08 = 0.925926 EUR per USD.
        """
        if raw_rate <= 0:
            raise ValueError(f"Invalid exchange rate {raw_rate} for {currency_iso}: Rate must be positive.")

        if is_indirect or (currency_iso.upper() in cls.INDIRECT_QUOTED_CURRENCIES and raw_rate < 5.0):
            # For major indirect quotes when rate represents USD per 1 unit
            # Example: 1 EUR = 1.08 USD -> 1 USD = 1 / 1.08 = 0.925926 EUR
            rate_to_usd = 1.0 / raw_rate
        else:
            rate_to_usd = raw_rate

        return round(float(rate_to_usd), precision)

    @classmethod
    def calculate_depreciation(
        cls,
        previous_rate: float,
        current_rate: float,
    ) -> float:
        """
        Calculates local currency depreciation percentage against USD.
        Since quotation is: 1 USD = X Local Currency,
        an increase in X means more local currency is needed to buy 1 USD (depreciation).
        
        Formula: ((Current Rate - Previous Rate) / Previous Rate) * 100
        A positive value indicates currency depreciation (weakening).
        A negative value indicates currency appreciation (strengthening).
        """
        if previous_rate <= 0:
            raise ValueError("Previous exchange rate must be strictly positive.")

        depreciation = ((current_rate - previous_rate) / previous_rate) * 100.0
        return round(depreciation, 4)

    @classmethod
    def calculate_appreciation(
        cls,
        previous_rate: float,
        current_rate: float,
    ) -> float:
        """
        Calculates local currency appreciation percentage (when local currency strengthens).
        Formula: ((Previous Rate - Current Rate) / Previous Rate) * 100
        """
        return -cls.calculate_depreciation(previous_rate, current_rate)

    @classmethod
    def calculate_spread(
        cls,
        official_rate: float,
        parallel_rate: float,
    ) -> float:
        """
        Calculates the spread percentage of the parallel market over the official rate.
        Formula: ((Parallel Rate - Official Rate) / Official Rate) * 100
        """
        if official_rate <= 0:
            raise ValueError("Official rate must be strictly positive.")

        spread = ((parallel_rate - official_rate) / official_rate) * 100.0
        return round(spread, 4)

    @classmethod
    def calculate_spread_expansion(
        cls,
        previous_spread: float,
        current_spread: float,
    ) -> float:
        """
        Calculates the change in spread in percentage points.
        Example: previous spread = 10%, current spread = 20% -> expansion = +10 percentage points.
        """
        return round(current_spread - previous_spread, 4)
