from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.models import OfficialExchangeRate, ParallelExchangeRate, CrashAlert, FxAnomaly
from src.normalizer.engine import CurrencyNormalizer
from src.engine.risk_classifier import RiskClassifier, RiskLevel
from src.engine.verification import VerificationEngine
from src.config import settings


class CrashCandidate:
    def __init__(
        self,
        currency_iso: str,
        market_type: str,  # OFFICIAL or PARALLEL
        timeframe_hours: int,
        threshold_percentage: float,
        previous_rate: float,
        current_rate: float,
        depreciation_percentage: float,
        risk_level: RiskLevel,
        confidence_level: str,
        dedup_key: str = "",
        is_redenomination: bool = False,
        redenomination_reason: str = "",
    ):
        self.currency_iso = currency_iso
        self.market_type = market_type
        self.timeframe_hours = timeframe_hours
        self.threshold_percentage = threshold_percentage
        self.previous_rate = previous_rate
        self.current_rate = current_rate
        self.depreciation_percentage = depreciation_percentage
        self.risk_level = risk_level
        self.confidence_level = confidence_level
        self.dedup_key = dedup_key
        self.is_redenomination = is_redenomination
        self.redenomination_reason = redenomination_reason


class CrashDetector:
    """
    Multi-tier anomaly detection engine for Official and Parallel currency markets.
    Implements source-frequency awareness, window bounds verification, and alert deduplication.
    """

    TIMEFRAMES = [
        (1, settings.CRASH_1H_THRESHOLD),
        (3, settings.CRASH_3H_THRESHOLD),
        (6, settings.CRASH_6H_THRESHOLD),
        (24, settings.CRASH_24H_THRESHOLD),
        (24 * 7, settings.CRASH_7D_THRESHOLD),
        (24 * 30, settings.CRASH_30D_THRESHOLD),
    ]

    @classmethod
    def generate_dedup_key(
        cls,
        currency_iso: str,
        alert_type: str,
        risk_level: int,
        timeframe_hours: int,
        ts: datetime,
    ) -> str:
        date_str = ts.strftime("%Y-%m-%d")
        return f"{currency_iso}:{alert_type}:{risk_level}:{timeframe_hours}h:{date_str}"

    @classmethod
    async def is_alert_on_cooldown(
        cls,
        session: AsyncSession,
        dedup_key: str,
    ) -> bool:
        stmt = (
            select(CrashAlert)
            .where(
                and_(
                    CrashAlert.dedup_key == dedup_key,
                    CrashAlert.cooldown_until > datetime.now(timezone.utc),
                )
            )
            .limit(1)
        )
        res = await session.execute(stmt)
        return res.scalar_one_or_none() is not None

    @classmethod
    async def analyze_official_rates(
        cls,
        session: AsyncSession,
        currency_iso: str,
    ) -> List[CrashCandidate]:
        candidates: List[CrashCandidate] = []

        latest_stmt = (
            select(OfficialExchangeRate)
            .where(OfficialExchangeRate.currency_iso == currency_iso)
            .order_by(OfficialExchangeRate.recorded_at.desc())
            .limit(1)
        )
        res = await session.execute(latest_stmt)
        latest_rate_obj = res.scalar_one_or_none()

        if not latest_rate_obj:
            return candidates

        current_rate = latest_rate_obj.rate_to_usd
        now = datetime.now(timezone.utc)

        for hours, threshold in cls.TIMEFRAMES:
            target_time = now - timedelta(hours=hours)
            # Source frequency awareness: window boundary
            # Historical rate must be reasonably close to target_time
            max_age_delta = timedelta(hours=max(hours * 0.5, 1.0))
            earliest_allowed = target_time - max_age_delta
            latest_allowed = target_time + max_age_delta

            hist_stmt = (
                select(OfficialExchangeRate)
                .where(
                    and_(
                        OfficialExchangeRate.currency_iso == currency_iso,
                        OfficialExchangeRate.recorded_at <= latest_allowed,
                        OfficialExchangeRate.recorded_at >= earliest_allowed,
                    )
                )
                .order_by(OfficialExchangeRate.recorded_at.desc())
                .limit(1)
            )
            hist_res = await session.execute(hist_stmt)
            hist_rate_obj = hist_res.scalar_one_or_none()

            # If no rate within target window, skip this timeframe (insufficient frequency)
            if not hist_rate_obj or hist_rate_obj.rate_to_usd <= 0:
                continue

            prev_rate = hist_rate_obj.rate_to_usd
            deprec = CurrencyNormalizer.calculate_depreciation(prev_rate, current_rate)

            if deprec >= threshold:
                is_redeno, redeno_reason = VerificationEngine.detect_redenomination(prev_rate, current_rate)
                fresh = VerificationEngine.check_quote_freshness(latest_rate_obj.published_at)
                # Official feeds without second verification source get HIGH, not VERIFIED
                conf = VerificationEngine.evaluate_confidence(1, True, fresh)

                risk = RiskClassifier.classify(
                    depreciation_24h=deprec if hours == 24 else 0.0,
                    depreciation_7d=deprec if hours == 168 else 0.0,
                    depreciation_1h=deprec if hours == 1 else 0.0,
                    supporting_sources=1,
                )

                dedup_key = cls.generate_dedup_key(
                    currency_iso, "OFFICIAL_CRASH", int(risk), hours, now
                )

                candidates.append(
                    CrashCandidate(
                        currency_iso=currency_iso,
                        market_type="OFFICIAL",
                        timeframe_hours=hours,
                        threshold_percentage=threshold,
                        previous_rate=prev_rate,
                        current_rate=current_rate,
                        depreciation_percentage=deprec,
                        risk_level=risk,
                        confidence_level=conf,
                        dedup_key=dedup_key,
                        is_redenomination=is_redeno,
                        redenomination_reason=redeno_reason,
                    )
                )

        return candidates

    @classmethod
    async def analyze_parallel_rates(
        cls,
        session: AsyncSession,
        currency_iso: str,
    ) -> List[CrashCandidate]:
        candidates: List[CrashCandidate] = []

        latest_stmt = (
            select(ParallelExchangeRate)
            .where(ParallelExchangeRate.currency_iso == currency_iso)
            .order_by(ParallelExchangeRate.recorded_at.desc())
            .limit(1)
        )
        res = await session.execute(latest_stmt)
        latest_rate_obj = res.scalar_one_or_none()

        if not latest_rate_obj:
            return candidates

        current_rate = latest_rate_obj.rate_to_usd
        now = datetime.now(timezone.utc)

        for hours, threshold in cls.TIMEFRAMES:
            target_time = now - timedelta(hours=hours)
            max_age_delta = timedelta(hours=max(hours * 0.5, 1.0))
            earliest_allowed = target_time - max_age_delta
            latest_allowed = target_time + max_age_delta

            hist_stmt = (
                select(ParallelExchangeRate)
                .where(
                    and_(
                        ParallelExchangeRate.currency_iso == currency_iso,
                        ParallelExchangeRate.recorded_at <= latest_allowed,
                        ParallelExchangeRate.recorded_at >= earliest_allowed,
                    )
                )
                .order_by(ParallelExchangeRate.recorded_at.desc())
                .limit(1)
            )
            hist_res = await session.execute(hist_stmt)
            hist_rate_obj = hist_res.scalar_one_or_none()

            if not hist_rate_obj or hist_rate_obj.rate_to_usd <= 0:
                continue

            prev_rate = hist_rate_obj.rate_to_usd
            deprec = CurrencyNormalizer.calculate_depreciation(prev_rate, current_rate)

            if deprec >= threshold:
                is_redeno, redeno_reason = VerificationEngine.detect_redenomination(prev_rate, current_rate)
                fresh = VerificationEngine.check_quote_freshness(latest_rate_obj.published_at)
                conf = VerificationEngine.evaluate_confidence(
                    latest_rate_obj.supporting_sources_count, False, fresh
                )

                risk = RiskClassifier.classify(
                    depreciation_24h=deprec if hours == 24 else 0.0,
                    depreciation_7d=deprec if hours == 168 else 0.0,
                    depreciation_1h=deprec if hours == 1 else 0.0,
                    supporting_sources=latest_rate_obj.supporting_sources_count,
                )

                dedup_key = cls.generate_dedup_key(
                    currency_iso, "PARALLEL_CRASH", int(risk), hours, now
                )

                candidates.append(
                    CrashCandidate(
                        currency_iso=currency_iso,
                        market_type="PARALLEL",
                        timeframe_hours=hours,
                        threshold_percentage=threshold,
                        previous_rate=prev_rate,
                        current_rate=current_rate,
                        depreciation_percentage=deprec,
                        risk_level=risk,
                        confidence_level=conf,
                        dedup_key=dedup_key,
                        is_redenomination=is_redeno,
                        redenomination_reason=redeno_reason,
                    )
                )

        return candidates
