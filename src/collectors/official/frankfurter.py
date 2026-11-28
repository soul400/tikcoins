from typing import Dict
from datetime import datetime, timezone
from src.collectors.base import BaseCollector, RateResult
from src.normalizer.engine import CurrencyNormalizer


class FrankfurterCollector(BaseCollector):
    """
    Collector for European Central Bank (ECB) exchange rates via Frankfurter.dev.
    Provides ~31 major global currencies relative to USD without requiring any API key.
    """

    def __init__(self):
        super().__init__(provider_name="Frankfurter (ECB)", timeout_seconds=15.0)
        self.endpoint = "https://api.frankfurter.dev/v1/latest"

    async def fetch_rates(self) -> Dict[str, RateResult]:
        results: Dict[str, RateResult] = {}
        try:
            # Base USD directly gives 1 USD = X other currencies
            data = await self._safe_get(self.endpoint, params={"base": "USD"})
            rates = data.get("rates", {})
            date_str = data.get("date")

            pub_time = datetime.now(timezone.utc)
            if date_str:
                try:
                    pub_time = datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)
                except Exception:
                    pass

            for curr, rate in rates.items():
                if rate and rate > 0:
                    normalized = CurrencyNormalizer.normalize_quote(curr, float(rate))
                    results[curr.upper()] = RateResult(
                        currency_iso=curr.upper(),
                        rate_to_usd=normalized,
                        published_at=pub_time,
                        confidence_level="VERIFIED",
                        supporting_sources_count=1,
                    )
        except Exception as e:
            # Log error gracefully
            print(f"[FrankfurterCollector Error] Failed to fetch rates: {e}")

        return results
