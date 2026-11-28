from typing import Dict
from datetime import datetime, timezone
from src.collectors.base import BaseCollector, RateResult
from src.normalizer.engine import CurrencyNormalizer


class ExchangeRateApiCollector(BaseCollector):
    """
    Collector for 160+ world currencies via Open ExchangeRate-API (USD Base).
    Provides real-time official rates across MENA, Americas, Africa, Europe, and Asia.
    """

    def __init__(self, api_key: str = ""):
        super().__init__(provider_name="ExchangeRate-API", timeout_seconds=15.0)
        if api_key:
            self.endpoint = f"https://v6.exchangerate-api.com/v6/{api_key}/latest/USD"
        else:
            self.endpoint = "https://open.er-api.com/v6/latest/USD"

    async def fetch_rates(self) -> Dict[str, RateResult]:
        results: Dict[str, RateResult] = {}
        try:
            data = await self._safe_get(self.endpoint)
            if data.get("result") == "success" or "rates" in data:
                rates = data.get("rates", {})
                time_unix = data.get("time_last_update_unix")
                pub_time = (
                    datetime.fromtimestamp(time_unix, tz=timezone.utc)
                    if time_unix
                    else datetime.now(timezone.utc)
                )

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
            print(f"[ExchangeRateApiCollector Error] Failed to fetch rates: {e}")

        return results
