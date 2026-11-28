from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, Tuple


class VerificationEngine:
    """
    Multi-step verification engine to prevent false crash alerts:
    1. Stale quote filtering (reject quotes older than 48 hours).
    2. Currency redenomination / currency reform detection.
    3. Multi-source consensus confidence scoring.
    """

    MAX_STALE_HOURS = 48

    @classmethod
    def check_quote_freshness(cls, published_at: datetime) -> bool:
        """
        Returns False if the quote is older than 48 hours.
        """
        if not published_at:
            return False

        if published_at.tzinfo is None:
            published_at = published_at.replace(tzinfo=timezone.utc)

        age = datetime.now(timezone.utc) - published_at
        return age <= timedelta(hours=cls.MAX_STALE_HOURS)

    @classmethod
    def detect_redenomination(cls, previous_rate: float, current_rate: float) -> Tuple[bool, str]:
        """
        Detects if a drastic change (e.g., rate dropping from 30,000 to 30 or vice versa)
        is likely a currency redenomination or new ISO code introduction rather than a market crash.
        """
        if previous_rate <= 0 or current_rate <= 0:
            return False, "Invalid rates"

        ratio = current_rate / previous_rate
        inverse_ratio = previous_rate / current_rate

        # Redenominations usually drop 3, 4, or 6 zeros (factors of 1000, 10000, 1000000)
        factors = [100.0, 1000.0, 10000.0, 100000.0, 1000000.0]
        for f in factors:
            # Check relative error within 5%
            expected_ratio = 1.0 / f
            if abs(ratio - expected_ratio) / expected_ratio < 0.05:
                return True, f"Possible currency redenomination detected (factor ~{f:,.0f}). Manual verification required."
            if abs(inverse_ratio - expected_ratio) / expected_ratio < 0.05:
                return True, f"Possible currency redenomination detected (factor ~{f:,.0f}). Manual verification required."

        return False, "Market movement appears genuine"

    @classmethod
    def evaluate_confidence(
        cls,
        supporting_sources_count: int,
        is_official_backed: bool,
        is_fresh: bool,
        is_consensus_matching: bool = True,
    ) -> str:
        """
        Returns confidence tier: VERIFIED, HIGH, MEDIUM, LOW
        """
        if not is_fresh:
            return "LOW"

        if supporting_sources_count >= 2 and is_consensus_matching:
            return "VERIFIED"

        if is_official_backed or supporting_sources_count >= 1:
            return "HIGH"

        return "MEDIUM"
