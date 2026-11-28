from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import time
import httpx


class RateResult:
    def __init__(
        self,
        currency_iso: str,
        rate_to_usd: float,
        buy_rate: Optional[float] = None,
        sell_rate: Optional[float] = None,
        published_at: Optional[datetime] = None,
        observed_at: Optional[datetime] = None,
        market_location: Optional[str] = None,
        confidence_level: str = "HIGH",
        supporting_sources_count: int = 1,
        raw_payload_json: Optional[str] = None,
    ):
        self.currency_iso = currency_iso.upper()
        self.rate_to_usd = rate_to_usd
        self.buy_rate = buy_rate
        self.sell_rate = sell_rate
        self.published_at = published_at or datetime.now(timezone.utc)
        self.observed_at = observed_at or datetime.now(timezone.utc)
        self.market_location = market_location
        # Strict rule: VERIFIED requires at least 2 independent matching sources
        if confidence_level == "VERIFIED" and supporting_sources_count < 2:
            self.confidence_level = "HIGH"
        else:
            self.confidence_level = confidence_level
        self.supporting_sources_count = supporting_sources_count
        self.raw_payload_json = raw_payload_json

    def to_dict(self) -> Dict[str, Any]:
        return {
            "currency_iso": self.currency_iso,
            "rate_to_usd": self.rate_to_usd,
            "buy_rate": self.buy_rate,
            "sell_rate": self.sell_rate,
            "published_at": self.published_at.isoformat(),
            "observed_at": self.observed_at.isoformat(),
            "market_location": self.market_location,
            "confidence_level": self.confidence_level,
            "supporting_sources_count": self.supporting_sources_count,
        }


class BaseCollector(ABC):
    def __init__(self, provider_name: str, timeout_seconds: float = 15.0):
        self.provider_name = provider_name
        self.timeout = timeout_seconds
        self.last_latency_ms: Optional[float] = None
        self.last_status_code: Optional[int] = None

    @abstractmethod
    async def fetch_rates(self) -> Dict[str, RateResult]:
        """
        Fetch exchange rates from the provider and return a map of {currency_iso: RateResult}.
        """
        pass

    async def _safe_get(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Any:
        start_t = time.perf_counter()
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            try:
                resp = await client.get(url, params=params, headers=headers)
                self.last_latency_ms = (time.perf_counter() - start_t) * 1000.0
                self.last_status_code = resp.status_code
                resp.raise_for_status()
                return resp.json()
            except Exception as e:
                self.last_latency_ms = (time.perf_counter() - start_t) * 1000.0
                if hasattr(e, "response") and e.response is not None:
                    self.last_status_code = e.response.status_code
                raise e
