from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.models import OfficialExchangeRate, ParallelExchangeRate, FxSpread
from src.normalizer.engine import CurrencyNormalizer
from src.engine.risk_classifier import RiskClassifier, RiskLevel
from src.config import settings


class SpreadCandidate:
    def __init__(
        self,
        currency_iso: str,
        official_rate: float,
        parallel_rate: float,
        current_spread: float,
        previous_spread_24h: Optional[float],
        spread_expansion_24h: Optional[float],
        risk_level: RiskLevel,
        threshold_triggered: float,
        is_velocity_alert: bool = False,
    ):
        self.currency_iso = currency_iso
        self.official_rate = official_rate
        self.parallel_rate = parallel_rate
        self.current_spread = current_spread
        self.previous_spread_24h = previous_spread_24h
        self.spread_expansion_24h = spread_expansion_24h
        self.risk_level = risk_level
        self.threshold_triggered = threshold_triggered
        self.is_velocity_alert = is_velocity_alert


class SpreadMonitor:
    """
    Monitors parallel market spread and rate of expansion against the official rate.
    """

    SPREAD_THRESHOLDS = settings.spread_thresholds_list
    VELOCITY_24H_THRESHOLD = settings.SPREAD_ACCELERATION_24H_THRESHOLD

    @classmethod
    async def compute_and_record_spread(
        cls,
        session: AsyncSession,
        currency_iso: str,
    ) -> Optional[SpreadCandidate]:
        # 1. Fetch latest official rate
        off_stmt = (
            select(OfficialExchangeRate)
            .where(OfficialExchangeRate.currency_iso == currency_iso)
            .order_by(OfficialExchangeRate.recorded_at.desc())
            .limit(1)
        )
        off_res = await session.execute(off_stmt)
        off_obj = off_res.scalar_one_or_none()

        # 2. Fetch latest parallel rate
        par_stmt = (
            select(ParallelExchangeRate)
            .where(ParallelExchangeRate.currency_iso == currency_iso)
            .order_by(ParallelExchangeRate.recorded_at.desc())
            .limit(1)
        )
        par_res = await session.execute(par_stmt)
        par_obj = par_res.scalar_one_or_none()

        if not off_obj or not par_obj:
            return None

        official_rate = off_obj.rate_to_usd
        parallel_rate = par_obj.rate_to_usd

        if official_rate <= 0 or parallel_rate <= 0:
            return None

        current_spread = CurrencyNormalizer.calculate_spread(official_rate, parallel_rate)

        # 3. Fetch spread from 24h ago
        now = datetime.now(timezone.utc)
        target_24h = now - timedelta(hours=24)

        hist_stmt = (
            select(FxSpread)
            .where(
                and_(
                    FxSpread.currency_iso == currency_iso,
                    FxSpread.recorded_at <= target_24h,
                )
            )
            .order_by(FxSpread.recorded_at.desc())
            .limit(1)
        )
        hist_res = await session.execute(hist_stmt)
        hist_obj = hist_res.scalar_one_or_none()

        prev_spread_24h = hist_obj.spread_percentage if hist_obj else None
        spread_expansion_24h = None

        if prev_spread_24h is not None:
            spread_expansion_24h = CurrencyNormalizer.calculate_spread_expansion(
                prev_spread_24h, current_spread
            )

        # Record new spread in DB
        new_spread_record = FxSpread(
            currency_iso=currency_iso,
            official_rate=official_rate,
            parallel_rate=parallel_rate,
            spread_percentage=current_spread,
            spread_expansion_24h=spread_expansion_24h,
            recorded_at=now,
        )
        session.add(new_spread_record)
        await session.commit()

        # Determine if threshold triggered
        triggered_threshold = 0.0
        for th in sorted(cls.SPREAD_THRESHOLDS, reverse=True):
            if current_spread >= th:
                triggered_threshold = th
                break

        is_velocity = False
        if spread_expansion_24h and spread_expansion_24h >= cls.VELOCITY_24H_THRESHOLD:
            is_velocity = True

        if triggered_threshold > 0 or is_velocity:
            risk = RiskClassifier.classify(
                spread_percentage=current_spread,
                spread_expansion_24h=spread_expansion_24h or 0.0,
            )
            return SpreadCandidate(
                currency_iso=currency_iso,
                official_rate=official_rate,
                parallel_rate=parallel_rate,
                current_spread=current_spread,
                previous_spread_24h=prev_spread_24h,
                spread_expansion_24h=spread_expansion_24h,
                risk_level=risk,
                threshold_triggered=triggered_threshold,
                is_velocity_alert=is_velocity,
            )

        return None
