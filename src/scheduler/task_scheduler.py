import asyncio
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select, and_
from src.database.connection import AsyncSessionLocal
from src.database.models import (
    Currency,
    OfficialExchangeRate,
    ParallelExchangeRate,
    ExchangeRateProvider,
    ExchangeRateSnapshot,
    DataQualityLog,
    CrashAlert,
)
from src.collectors.official.frankfurter import FrankfurterCollector
from src.collectors.official.exchangerate_api import ExchangeRateApiCollector
from src.collectors.parallel.bluelytics import BluelyticsCollector
from src.collectors.parallel.dolarapi import DolarApiCollector
from src.collectors.parallel.eltoque import ElToqueCollector
from src.collectors.parallel.monierate import MonierateCollector
from src.engine.crash_detector import CrashDetector
from src.engine.spread_monitor import SpreadMonitor
from src.engine.risk_classifier import RiskLevel
from src.telegram.dispatcher import TelegramDispatcher
from src.telegram.formatter import TelegramFormatter
from src.agents.orchestrator import AgentOrchestrator
from src.config import settings


class SystemScheduler:
    """
    Decoupled Production Scheduler for Global FX Intelligence:
    - Runs independent per-provider fetch tasks.
    - Isolates provider failures without cascading.
    - Records latency, status codes, and data quality logs.
    - Runs automated hourly aggregate snapshots and crash cycles.
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.dispatcher = TelegramDispatcher()
        self.orchestrator = AgentOrchestrator()

        # Official Collectors
        self.frankfurter = FrankfurterCollector()
        self.exchangerate_api = ExchangeRateApiCollector(settings.EXCHANGERATE_API_KEY)

        # Parallel Collectors
        self.bluelytics = BluelyticsCollector()
        self.dolarapi = DolarApiCollector()
        self.eltoque = ElToqueCollector()
        self.monierate = MonierateCollector()

    async def _update_provider_metrics(
        self,
        provider_name: str,
        is_success: bool,
        status_code: Optional[int],
        latency_ms: Optional[float],
        error_msg: Optional[str] = None,
    ):
        async with AsyncSessionLocal() as session:
            stmt = select(ExchangeRateProvider).where(
                ExchangeRateProvider.provider_name.ilike(f"%{provider_name[:10]}%")
            ).limit(1)
            prov = (await session.execute(stmt)).scalar_one_or_none()
            if prov:
                prov.last_check_at = datetime.now(timezone.utc)
                prov.latency_ms = latency_ms
                prov.last_status_code = status_code
                if is_success:
                    prov.success_count = (prov.success_count or 0) + 1
                else:
                    prov.error_count = (prov.error_count or 0) + 1
                    # Record data quality issue
                    log = DataQualityLog(
                        provider_id=prov.id,
                        issue_type="HTTP_ERROR" if status_code else "TIMEOUT_OR_NETWORK",
                        severity="ERROR",
                        details=error_msg or f"Failed with status {status_code}",
                        timestamp=datetime.now(timezone.utc),
                    )
                    session.add(log)
            await session.commit()

    async def collect_frankfurter_job(self):
        now_str = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"[{now_str}] [Frankfurter Job] Starting official rate collection...")
        try:
            rates = await self.frankfurter.fetch_rates()
            await self._update_provider_metrics(
                "Frankfurter", True, self.frankfurter.last_status_code, self.frankfurter.last_latency_ms
            )
            await self._store_official_rates(rates, "Frankfurter (ECB)")
        except Exception as e:
            print(f"[Frankfurter Job Error] {e}")
            await self._update_provider_metrics(
                "Frankfurter", False, self.frankfurter.last_status_code, self.frankfurter.last_latency_ms, str(e)
            )

    async def collect_exchangerate_api_job(self):
        now_str = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"[{now_str}] [ExchangeRate-API Job] Starting official rate collection...")
        try:
            rates = await self.exchangerate_api.fetch_rates()
            await self._update_provider_metrics(
                "ExchangeRate-API", True, self.exchangerate_api.last_status_code, self.exchangerate_api.last_latency_ms
            )
            await self._store_official_rates(rates, "ExchangeRate-API")
        except Exception as e:
            print(f"[ExchangeRate-API Job Error] {e}")
            await self._update_provider_metrics(
                "ExchangeRate-API", False, self.exchangerate_api.last_status_code, self.exchangerate_api.last_latency_ms, str(e)
            )

    async def _store_official_rates(self, rates_map: Dict[str, Any], provider_name: str):
        if not rates_map:
            return
        async with AsyncSessionLocal() as session:
            currs = (await session.execute(select(Currency.iso_code))).scalars().all()
            curr_set = set(currs)

            prov_stmt = select(ExchangeRateProvider.id).where(
                ExchangeRateProvider.provider_name.ilike(f"%{provider_name[:10]}%")
            ).limit(1)
            prov_id = (await session.execute(prov_stmt)).scalar()

            count = 0
            obs_time = datetime.now(timezone.utc)
            for iso, res in rates_map.items():
                if iso in curr_set:
                    rec = OfficialExchangeRate(
                        currency_iso=iso,
                        rate_to_usd=res.rate_to_usd,
                        buy_rate=res.buy_rate,
                        sell_rate=res.sell_rate,
                        provider_id=prov_id,
                        published_at=res.published_at,
                        observed_at=obs_time,
                        confidence_level=res.confidence_level,
                    )
                    session.add(rec)
                    count += 1
            await session.commit()
            print(f"[{provider_name}] Saved {count} official exchange rates.")

    async def collect_bluelytics_job(self):
        try:
            rates = await self.bluelytics.fetch_rates()
            await self._update_provider_metrics(
                "Bluelytics", True, self.bluelytics.last_status_code, self.bluelytics.last_latency_ms
            )
            await self._store_parallel_rates(rates, "Bluelytics")
        except Exception as e:
            await self._update_provider_metrics(
                "Bluelytics", False, self.bluelytics.last_status_code, self.bluelytics.last_latency_ms, str(e)
            )

    async def collect_dolarapi_job(self):
        try:
            rates = await self.dolarapi.fetch_rates()
            await self._update_provider_metrics(
                "DolarApi", True, self.dolarapi.last_status_code, self.dolarapi.last_latency_ms
            )
            await self._store_parallel_rates(rates, "DolarApi")
        except Exception as e:
            await self._update_provider_metrics(
                "DolarApi", False, self.dolarapi.last_status_code, self.dolarapi.last_latency_ms, str(e)
            )

    async def collect_eltoque_job(self):
        try:
            rates = await self.eltoque.fetch_rates()
            await self._update_provider_metrics(
                "elTOQUE", True, self.eltoque.last_status_code, self.eltoque.last_latency_ms
            )
            await self._store_parallel_rates(rates, "elTOQUE")
        except Exception as e:
            await self._update_provider_metrics(
                "elTOQUE", False, self.eltoque.last_status_code, self.eltoque.last_latency_ms, str(e)
            )

    async def collect_monierate_job(self):
        try:
            rates = await self.monierate.fetch_rates()
            await self._update_provider_metrics(
                "Monierate", True, self.monierate.last_status_code, self.monierate.last_latency_ms
            )
            await self._store_parallel_rates(rates, "Monierate")
        except Exception as e:
            await self._update_provider_metrics(
                "Monierate", False, self.monierate.last_status_code, self.monierate.last_latency_ms, str(e)
            )

    async def _store_parallel_rates(self, rates_map: Dict[str, Any], provider_name: str):
        if not rates_map:
            return
        async with AsyncSessionLocal() as session:
            currs = (await session.execute(select(Currency.iso_code))).scalars().all()
            curr_set = set(currs)

            prov_stmt = select(ExchangeRateProvider.id).where(
                ExchangeRateProvider.provider_name.ilike(f"%{provider_name[:8]}%")
            ).limit(1)
            prov_id = (await session.execute(prov_stmt)).scalar()

            count = 0
            obs_time = datetime.now(timezone.utc)
            for iso, res in rates_map.items():
                if iso in curr_set:
                    rec = ParallelExchangeRate(
                        currency_iso=iso,
                        rate_to_usd=res.rate_to_usd,
                        buy_rate=res.buy_rate,
                        sell_rate=res.sell_rate,
                        market_location=res.market_location,
                        provider_id=prov_id,
                        published_at=res.published_at,
                        observed_at=obs_time,
                        supporting_sources_count=res.supporting_sources_count,
                        confidence_level=res.confidence_level,
                    )
                    session.add(rec)
                    count += 1
            await session.commit()
            print(f"[{provider_name}] Saved {count} parallel exchange rates.")

    async def run_detection_cycle(self):
        print(f"[{datetime.now(timezone.utc).strftime('%H:%M:%S')}] Running Crash & Spread Detection Engine...")
        async with AsyncSessionLocal() as session:
            currs = (await session.execute(select(Currency.iso_code))).scalars().all()

            for iso in currs:
                # 1. Check Official Crashes
                off_crashes = await CrashDetector.analyze_official_rates(session, iso)
                for c in off_crashes:
                    if not c.is_redenomination and c.risk_level >= RiskLevel.WARNING:
                        # Check cooldown
                        on_cooldown = await CrashDetector.is_alert_on_cooldown(session, c.dedup_key)
                        if on_cooldown:
                            continue

                        cooldown_exp = datetime.now(timezone.utc) + timedelta(hours=4)
                        db_alert = CrashAlert(
                            currency_iso=c.currency_iso,
                            alert_type="OFFICIAL_CRASH",
                            risk_level=int(c.risk_level),
                            depreciation_percentage=c.depreciation_percentage,
                            timeframe_hours=c.timeframe_hours,
                            previous_rate=c.previous_rate,
                            current_rate=c.current_rate,
                            confidence_level=c.confidence_level,
                            dedup_key=c.dedup_key,
                            is_sent=False,
                            cooldown_until=cooldown_exp,
                        )
                        session.add(db_alert)
                        await session.commit()

                        alert_dict = {
                            "currency_iso": c.currency_iso,
                            "alert_type": "OFFICIAL_CRASH",
                            "risk_level": int(c.risk_level),
                            "depreciation": c.depreciation_percentage,
                            "timeframe_hours": c.timeframe_hours,
                            "previous_rate": c.previous_rate,
                            "current_rate": c.current_rate,
                            "confidence_level": c.confidence_level,
                            "source": "Official / Central Bank Feed",
                        }
                        formatted = TelegramFormatter.format_official_crash(alert_dict)
                        await self.dispatcher.broadcast_alert(session, alert_dict, formatted)

                        if c.risk_level >= RiskLevel.HIGH_RISK:
                            await self.orchestrator.handle_crash_intelligence(session, alert_dict)

                # 2. Check Parallel Crashes
                par_crashes = await CrashDetector.analyze_parallel_rates(session, iso)
                for c in par_crashes:
                    if not c.is_redenomination and c.risk_level >= RiskLevel.WARNING:
                        on_cooldown = await CrashDetector.is_alert_on_cooldown(session, c.dedup_key)
                        if on_cooldown:
                            continue

                        cooldown_exp = datetime.now(timezone.utc) + timedelta(hours=4)
                        db_alert = CrashAlert(
                            currency_iso=c.currency_iso,
                            alert_type="PARALLEL_CRASH",
                            risk_level=int(c.risk_level),
                            depreciation_percentage=c.depreciation_percentage,
                            timeframe_hours=c.timeframe_hours,
                            previous_rate=c.previous_rate,
                            current_rate=c.current_rate,
                            confidence_level=c.confidence_level,
                            dedup_key=c.dedup_key,
                            is_sent=False,
                            cooldown_until=cooldown_exp,
                        )
                        session.add(db_alert)
                        await session.commit()

                        alert_dict = {
                            "currency_iso": c.currency_iso,
                            "alert_type": "PARALLEL_CRASH",
                            "risk_level": int(c.risk_level),
                            "depreciation": c.depreciation_percentage,
                            "timeframe_hours": c.timeframe_hours,
                            "previous_rate": c.previous_rate,
                            "current_rate": c.current_rate,
                            "confidence_level": c.confidence_level,
                        }
                        formatted = TelegramFormatter.format_parallel_crash(alert_dict)
                        await self.dispatcher.broadcast_alert(session, alert_dict, formatted)

                        if c.risk_level >= RiskLevel.HIGH_RISK:
                            await self.orchestrator.handle_crash_intelligence(session, alert_dict)

                # 3. Compute and Check Spreads
                spread_cand = await SpreadMonitor.compute_and_record_spread(session, iso)
                if spread_cand and spread_cand.risk_level >= RiskLevel.WARNING:
                    alert_dict = {
                        "currency_iso": spread_cand.currency_iso,
                        "alert_type": "SPREAD_EXPANSION",
                        "risk_level": int(spread_cand.risk_level),
                        "official_rate": spread_cand.official_rate,
                        "parallel_rate": spread_cand.parallel_rate,
                        "current_spread": spread_cand.current_spread,
                        "previous_spread": spread_cand.previous_spread_24h or 0.0,
                        "expansion": spread_cand.spread_expansion_24h or 0.0,
                    }
                    formatted = TelegramFormatter.format_spread_expansion(alert_dict)
                    await self.dispatcher.broadcast_alert(session, alert_dict, formatted)

    async def run_snapshot_cycle(self):
        """
        Generates hourly aggregate snapshots for all currencies.
        """
        async with AsyncSessionLocal() as session:
            now = datetime.now(timezone.utc)
            currs = (await session.execute(select(Currency.iso_code))).scalars().all()
            for iso in currs:
                off_stmt = (
                    select(OfficialExchangeRate.rate_to_usd)
                    .where(OfficialExchangeRate.currency_iso == iso)
                    .order_by(OfficialExchangeRate.recorded_at.desc())
                    .limit(1)
                )
                off_rate = (await session.execute(off_stmt)).scalar()

                par_stmt = (
                    select(ParallelExchangeRate.rate_to_usd)
                    .where(ParallelExchangeRate.currency_iso == iso)
                    .order_by(ParallelExchangeRate.recorded_at.desc())
                    .limit(1)
                )
                par_rate = (await session.execute(par_stmt)).scalar()

                spread = None
                if off_rate and par_rate and off_rate > 0:
                    spread = ((par_rate - off_rate) / off_rate) * 100.0

                if off_rate or par_rate:
                    snap = ExchangeRateSnapshot(
                        currency_iso=iso,
                        snapshot_type="HOURLY",
                        official_rate=off_rate,
                        parallel_rate=par_rate,
                        spread_percentage=spread,
                        snapshot_time=now,
                        recorded_at=now,
                    )
                    session.add(snap)
            await session.commit()
            print("[Snapshot Job] Recorded hourly exchange rate snapshots.")

    async def run_github_scout_cycle(self):
        print(f"[{datetime.now(timezone.utc).strftime('%H:%M:%S')}] AI Agent scouting GitHub for currency data repos...")
        async with AsyncSessionLocal() as session:
            report = await self.orchestrator.run_github_scout(session, currency_iso="GLOBAL")
            print(f"[GitHub Scout Agent] Generated Report #{report.id}: {report.title}")

    def start(self):
        # 1. Independent Official jobs
        self.scheduler.add_job(
            self.collect_frankfurter_job,
            "interval",
            minutes=settings.OFFICIAL_COLLECT_INTERVAL_MINUTES,
            id="frankfurter_job",
            replace_existing=True,
        )
        self.scheduler.add_job(
            self.collect_exchangerate_api_job,
            "interval",
            minutes=settings.OFFICIAL_COLLECT_INTERVAL_MINUTES,
            id="exchangerate_api_job",
            replace_existing=True,
        )

        # 2. Independent Parallel jobs
        self.scheduler.add_job(
            self.collect_bluelytics_job,
            "interval",
            minutes=settings.PARALLEL_COLLECT_INTERVAL_MINUTES,
            id="bluelytics_job",
            replace_existing=True,
        )
        self.scheduler.add_job(
            self.collect_dolarapi_job,
            "interval",
            minutes=settings.PARALLEL_COLLECT_INTERVAL_MINUTES,
            id="dolarapi_job",
            replace_existing=True,
        )
        self.scheduler.add_job(
            self.collect_eltoque_job,
            "interval",
            minutes=settings.PARALLEL_COLLECT_INTERVAL_MINUTES,
            id="eltoque_job",
            replace_existing=True,
        )
        self.scheduler.add_job(
            self.collect_monierate_job,
            "interval",
            minutes=settings.PARALLEL_COLLECT_INTERVAL_MINUTES,
            id="monierate_job",
            replace_existing=True,
        )

        # 3. Crash & Spread Detection
        self.scheduler.add_job(
            self.run_detection_cycle,
            "interval",
            minutes=settings.CRASH_DETECTION_INTERVAL_MINUTES,
            id="detection_cycle",
            replace_existing=True,
        )

        # 4. Hourly Snapshot Cycle
        self.scheduler.add_job(
            self.run_snapshot_cycle,
            "interval",
            hours=1,
            id="snapshot_cycle",
            replace_existing=True,
        )

        # 5. GitHub Scout Agent
        self.scheduler.add_job(
            self.run_github_scout_cycle,
            "interval",
            hours=settings.GITHUB_SCOUT_INTERVAL_HOURS,
            id="github_scout_cycle",
            replace_existing=True,
        )

        self.scheduler.start()
        print("Independent Multi-Provider System Scheduler started successfully.")
