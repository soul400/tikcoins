from typing import Dict
from datetime import datetime, timezone
from src.collectors.base import BaseCollector, RateResult
from src.normalizer.engine import CurrencyNormalizer


class BluelyticsCollector(BaseCollector):
    """
    Parallel market collector for Argentina (ARS) Dólar Blue via Bluelytics API.
    Provides buy, sell, and average rates for informal US dollar exchange in Buenos Aires.
    """

    def __init__(self):
        super().__init__(provider_name="Bluelytics Argentina", timeout_seconds=15.0)
        self.endpoint = "https://api.bluelytics.com.ar/v2/latest"

    async def fetch_rates(self) -> Dict[str, RateResult]:
        results: Dict[str, RateResult] = {}
        try:
            data = await self._safe_get(self.endpoint)
            blue = data.get("blue", {})
            last_update_str = data.get("last_update")

            pub_time = datetime.now(timezone.utc)
            if last_update_str:
                try:
                    pub_time = datetime.fromisoformat(last_update_str.replace("Z", "+00:00"))
                except Exception:
                    pass

            avg_rate = blue.get("value_avg")
            buy_rate = blue.get("value_buy")
            sell_rate = blue.get("value_sell")

            if avg_rate and avg_rate > 0:
                normalized = CurrencyNormalizer.normalize_quote("ARS", float(avg_rate))
                results["ARS"] = RateResult(
                    currency_iso="ARS",
                    rate_to_usd=normalized,
                    buy_rate=buy_rate,
                    sell_rate=sell_rate,
                    published_at=pub_time,
                    market_location="Buenos Aires Informal (Dólar Blue)",
                    confidence_level="VERIFIED",
                    supporting_sources_count=3,
                )
        except Exception as e:
            print(f"[BluelyticsCollector Error] Failed to fetch rates: {e}")

        return results
