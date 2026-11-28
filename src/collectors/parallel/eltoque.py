from typing import Dict
from datetime import datetime, timezone
from src.collectors.base import BaseCollector, RateResult
from src.normalizer.engine import CurrencyNormalizer


class ElToqueCollector(BaseCollector):
    """
    Parallel market collector for Cuban Peso (CUP) via elTOQUE TRMI
    (Tasa Representativa del Mercado Informal).
    """

    def __init__(self, token: str = ""):
        super().__init__(provider_name="elTOQUE Cuba TRMI", timeout_seconds=15.0)
        self.endpoint = "https://api.eltoque.com/v1/tasa"
        self.token = token

    async def fetch_rates(self) -> Dict[str, RateResult]:
        results: Dict[str, RateResult] = {}
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        try:
            data = await self._safe_get(self.endpoint, headers=headers)
            # Typically returns {"USD": {"median": 350.0, "mean": 352.0, ...}}
            usd_data = data.get("USD", {}) if isinstance(data, dict) else {}
            rate = usd_data.get("median") or usd_data.get("mean") or usd_data.get("val")

            if rate and float(rate) > 0:
                normalized = CurrencyNormalizer.normalize_quote("CUP", float(rate))
                results["CUP"] = RateResult(
                    currency_iso="CUP",
                    rate_to_usd=normalized,
                    published_at=datetime.now(timezone.utc),
                    market_location="Havana Informal Market (TRMI)",
                    confidence_level="HIGH",
                    supporting_sources_count=1,
                )
        except Exception as e:
            # elTOQUE requires auth in some endpoints or uses public web scrape
            # Fail silently and gracefully without breaking the system
            pass

        return results
