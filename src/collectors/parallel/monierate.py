from typing import Dict
from datetime import datetime, timezone
from src.collectors.base import BaseCollector, RateResult
from src.normalizer.engine import CurrencyNormalizer


class MonierateCollector(BaseCollector):
    """
    Parallel market collector for Nigerian Naira (NGN) via Monierate / P2P indices.
    Tracks street / parallel rates across Lagos and Abuja.
    """

    def __init__(self, api_key: str = ""):
        super().__init__(provider_name="Monierate Nigeria", timeout_seconds=15.0)
        self.endpoint = "https://api.monierate.com/v1/rates"
        self.api_key = api_key

    async def fetch_rates(self) -> Dict[str, RateResult]:
        results: Dict[str, RateResult] = {}
        headers = {}
        if self.api_key:
            headers["x-api-key"] = self.api_key

        try:
            data = await self._safe_get(self.endpoint, headers=headers)
            # Inspect structure for USD parallel rate
            rates = data.get("data", {}) if isinstance(data, dict) else {}
            parallel_rate = None
            if "parallel" in rates and isinstance(rates["parallel"], dict):
                parallel_rate = rates["parallel"].get("usd")
            elif "usd" in rates:
                parallel_rate = rates["usd"].get("parallel") or rates["usd"].get("rate")

            if parallel_rate and float(parallel_rate) > 0:
                normalized = CurrencyNormalizer.normalize_quote("NGN", float(parallel_rate))
                results["NGN"] = RateResult(
                    currency_iso="NGN",
                    rate_to_usd=normalized,
                    published_at=datetime.now(timezone.utc),
                    market_location="Lagos / Abuja Parallel Market",
                    confidence_level="HIGH",
                    supporting_sources_count=1,
                )
        except Exception:
            pass

        return results
