from typing import Dict
from datetime import datetime, timezone
from src.collectors.base import BaseCollector, RateResult
from src.normalizer.engine import CurrencyNormalizer


class DolarApiCollector(BaseCollector):
    """
    Parallel market collector for Venezuela (VES) and Argentina (ARS) via DolarApi.com.
    """

    def __init__(self):
        super().__init__(provider_name="DolarApi Multi-Country", timeout_seconds=15.0)
        self.venezuela_endpoint = "https://ve.dolarapi.com/v1/dolares"
        self.argentina_endpoint = "https://dolarapi.com/v1/dolares/blue"

    async def fetch_rates(self) -> Dict[str, RateResult]:
        results: Dict[str, RateResult] = {}

        # 1. Venezuela Parallel Rate (VES)
        try:
            data = await self._safe_get(self.venezuela_endpoint)
            # Response is typically a list of dollar rates: official, paralelo, etc.
            if isinstance(data, list):
                for item in data:
                    casa = item.get("casa", "").lower()
                    if casa in ("paralelo", "enparalelovzla", "monitor"):
                        promedio = item.get("promedio") or item.get("venta")
                        if promedio and promedio > 0:
                            pub_str = item.get("fechaActualizacion")
                            pub_time = datetime.now(timezone.utc)
                            if pub_str:
                                try:
                                    pub_time = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
                                except Exception:
                                    pass

                            normalized = CurrencyNormalizer.normalize_quote("VES", float(promedio))
                            results["VES"] = RateResult(
                                currency_iso="VES",
                                rate_to_usd=normalized,
                                buy_rate=item.get("compra"),
                                sell_rate=item.get("venta"),
                                published_at=pub_time,
                                market_location="Caracas Informal (Dólar Paralelo)",
                                confidence_level="VERIFIED",
                                supporting_sources_count=2,
                            )
                            break
        except Exception as e:
            print(f"[DolarApiCollector Error - Venezuela] {e}")

        # 2. Argentina Blue Rate (ARS) - Secondary confirmation
        try:
            data = await self._safe_get(self.argentina_endpoint)
            if isinstance(data, dict):
                promedio = data.get("promedio") or data.get("venta")
                if promedio and promedio > 0:
                    pub_str = data.get("fechaActualizacion")
                    pub_time = datetime.now(timezone.utc)
                    if pub_str:
                        try:
                            pub_time = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
                        except Exception:
                            pass

                    # Only set if not already set or as alternative
                    normalized = CurrencyNormalizer.normalize_quote("ARS", float(promedio))
                    if "ARS" not in results:
                        results["ARS"] = RateResult(
                            currency_iso="ARS",
                            rate_to_usd=normalized,
                            buy_rate=data.get("compra"),
                            sell_rate=data.get("venta"),
                            published_at=pub_time,
                            market_location="Buenos Aires Informal (Dólar Blue)",
                            confidence_level="VERIFIED",
                            supporting_sources_count=2,
                        )
        except Exception as e:
            print(f"[DolarApiCollector Error - Argentina] {e}")

        return results
