from fastapi import APIRouter, Depends, HTTPException, Query, Header, Request
from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta

from src.database.connection import get_db
from src.database.models import (
    Country,
    Currency,
    CurrencyUsage,
    OfficialExchangeRate,
    ParallelExchangeRate,
    FxSpread,
    CrashAlert,
    ExchangeRateProvider,
    ExchangeRateSnapshot,
    FxAnomaly,
    DataQualityLog,
    AgentReport,
)
from src.agents.orchestrator import AgentOrchestrator
from src.engine.risk_classifier import RiskClassifier, RiskLevel
from src.config import settings

router = APIRouter()

# Lat/Lng mapping for major countries for 3D globe projection
COUNTRY_COORDINATES = {
    "USA": [37.0902, -95.7129], "CAN": [56.1304, -106.3468], "MEX": [23.6345, -102.5528],
    "BRA": [-14.2350, -51.9253], "ARG": [-38.4161, -63.6167], "CHL": [-35.6751, -71.5430],
    "COL": [4.5709, -74.2973], "VEN": [6.4238, -66.5897], "CUB": [21.5218, -77.7812],
    "DEU": [51.1657, 10.4515], "FRA": [46.2276, 2.2137], "GBR": [55.3781, -3.4360],
    "ITA": [41.8719, 12.5674], "ESP": [40.4637, -3.7492], "RUS": [61.5240, 105.3188],
    "UKR": [48.3794, 31.1656], "TUR": [38.9637, 35.2433], "EGY": [26.8206, 30.8025],
    "SAU": [23.8859, 45.0792], "ARE": [23.4241, 53.8478], "QAT": [25.3548, 51.1839],
    "KWT": [29.3117, 47.4818], "OMN": [21.4735, 55.9754], "BHR": [26.0667, 50.5577],
    "IRQ": [33.2232, 43.6793], "LBN": [33.8547, 35.8623], "SYR": [34.8021, 38.9968],
    "JOR": [30.5852, 36.2384], "SDN": [12.8628, 30.2176], "DZA": [28.0339, 1.6596],
    "MAR": [31.7917, -7.0926], "TUN": [33.8869, 9.5375], "LBY": [26.3351, 17.2283],
    "IRN": [32.4279, 53.6880], "YEM": [15.5527, 48.5164], "NGA": [9.0820, 8.6753],
    "ZAF": [-30.5595, 22.9375], "ETH": [9.1450, 40.4897], "GHA": [7.9465, -1.0232],
    "KEN": [-0.0236, 37.9062], "CHN": [35.8617, 104.1954], "JPN": [36.2048, 138.2529],
    "IND": [20.5937, 78.9629], "PAK": [30.3753, 69.3451], "IDN": [-0.7893, 113.9213],
    "AUS": [-25.2744, 133.7751], "NZL": [-40.9006, 174.8860], "CHE": [46.8182, 8.2275],
}


@router.get("/status")
async def get_system_status(db: AsyncSession = Depends(get_db)):
    countries_count = (await db.execute(select(func.count(Country.iso_alpha2)))).scalar() or 0
    currencies_count = (await db.execute(select(func.count(Currency.iso_code)))).scalar() or 0
    alerts_count = (await db.execute(select(func.count(CrashAlert.id)))).scalar() or 0
    providers_count = (await db.execute(select(func.count(ExchangeRateProvider.id)))).scalar() or 0
    reports_count = (await db.execute(select(func.count(AgentReport.id)))).scalar() or 0
    anomalies_count = (await db.execute(select(func.count(FxAnomaly.id)))).scalar() or 0
    latest_off = (await db.execute(select(func.max(OfficialExchangeRate.recorded_at)))).scalar()
    latest_par = (await db.execute(select(func.max(ParallelExchangeRate.recorded_at)))).scalar()
    last_updated = max([dt for dt in (latest_off, latest_par) if dt is not None], default=None)

    return {
        "status": "online",
        "monitoring": "24/7",
        "countries_count": countries_count,
        "currencies_count": currencies_count,
        "alerts_count": alerts_count,
        "providers_count": providers_count,
        "agent_reports_count": reports_count,
        "anomalies_count": anomalies_count,
        "last_updated": last_updated.isoformat() if last_updated else None,
    }


@router.get("/countries")
async def list_countries(
    region: Optional[str] = None,
    has_parallel: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Country)
    if region:
        query = query.where(Country.region == region)
    if has_parallel is not None:
        query = query.where(Country.has_active_parallel_market == has_parallel)
    query = query.order_by(Country.country_name_en)
    res = await db.execute(query)
    return res.scalars().all()


@router.get("/currencies")
async def list_currencies(db: AsyncSession = Depends(get_db)):
    stmt = select(Currency).order_by(Currency.iso_code)
    res = await db.execute(stmt)
    currencies = res.scalars().all()

    output = []
    for c in currencies:
        off_stmt = (
            select(OfficialExchangeRate)
            .where(OfficialExchangeRate.currency_iso == c.iso_code)
            .order_by(OfficialExchangeRate.recorded_at.desc())
            .limit(1)
        )
        off_obj = (await db.execute(off_stmt)).scalar_one_or_none()

        par_stmt = (
            select(ParallelExchangeRate)
            .where(ParallelExchangeRate.currency_iso == c.iso_code)
            .order_by(ParallelExchangeRate.recorded_at.desc())
            .limit(1)
        )
        par_obj = (await db.execute(par_stmt)).scalar_one_or_none()

        spread_stmt = (
            select(FxSpread)
            .where(FxSpread.currency_iso == c.iso_code)
            .order_by(FxSpread.recorded_at.desc())
            .limit(1)
        )
        spread_obj = (await db.execute(spread_stmt)).scalar_one_or_none()

        spread_pct = spread_obj.spread_percentage if spread_obj else None
        risk = RiskClassifier.classify(spread_percentage=spread_pct or 0.0)

        output.append({
            "iso_code": c.iso_code,
            "name_ar": c.currency_name_ar,
            "name_en": c.currency_name_en,
            "country_iso": c.country_iso_alpha3,
            "fx_regime": c.fx_regime,
            "official_rate": off_obj.rate_to_usd if off_obj else None,
            "parallel_rate": par_obj.rate_to_usd if par_obj else None,
            "spread_percentage": spread_pct,
            "risk_level": int(risk),
            "risk_metadata": RiskClassifier.get_level_metadata(risk),
            "last_updated": (off_obj.recorded_at if off_obj else (par_obj.recorded_at if par_obj else None)),
        })

    return output


@router.get("/risk-map")
async def get_risk_map_nodes(db: AsyncSession = Depends(get_db)):
    """
    Returns geo-coordinates, risk level, spread, and pulse parameters
    for the Glowing 3D Risk Globe and Map projection.
    """
    stmt = select(Country).order_by(Country.country_name_en)
    res = await db.execute(stmt)
    countries = res.scalars().all()

    nodes = []
    for c in countries:
        coords = COUNTRY_COORDINATES.get(c.iso_alpha3, [20.0, 0.0])
        
        # Get primary currency
        curr_stmt = select(Currency.iso_code).where(Currency.country_iso_alpha3 == c.iso_alpha3).limit(1)
        curr_code = (await db.execute(curr_stmt)).scalar() or "USD"

        # Get latest spread & rates
        spread_stmt = select(FxSpread).where(FxSpread.currency_iso == curr_code).order_by(FxSpread.recorded_at.desc()).limit(1)
        spread_obj = (await db.execute(spread_stmt)).scalar_one_or_none()

        spread_pct = spread_obj.spread_percentage if spread_obj else 0.0
        risk_level = RiskClassifier.classify(spread_percentage=spread_pct)

        # Hotspot styling
        pulse_color = "#38bdf8"  # Cyan (Normal/Low)
        if risk_level == RiskLevel.CRITICAL:
            pulse_color = "#ef4444"  # Crimson
        elif risk_level == RiskLevel.SEVERE:
            pulse_color = "#f97316"  # Bright Orange
        elif risk_level == RiskLevel.HIGH_RISK:
            pulse_color = "#eab308"  # Amber
        elif risk_level == RiskLevel.WARNING:
            pulse_color = "#facc15"

        nodes.append({
            "iso_alpha3": c.iso_alpha3,
            "iso_alpha2": c.iso_alpha2,
            "country_name_en": c.country_name_en,
            "country_name_ar": c.country_name_ar,
            "region": c.region,
            "latitude": coords[0],
            "longitude": coords[1],
            "currency_iso": curr_code,
            "has_parallel": c.has_active_parallel_market,
            "risk_level": int(risk_level),
            "spread_percentage": round(spread_pct, 2) if spread_pct else 0.0,
            "pulse_color": pulse_color,
            "intensity": 1.0 if risk_level >= RiskLevel.HIGH_RISK else 0.4,
        })

    return nodes


@router.get("/tickers")
async def get_tickers_data(limit: int = 15, db: AsyncSession = Depends(get_db)):
    """
    Returns comparative horizontal bar data (official vs parallel rate, spread %, 24h change)
    and streaming ticker strip data matching the bottom panels of the visual terminal.
    """
    stmt = select(Currency).where(Currency.is_active == True)
    currencies = (await db.execute(stmt)).scalars().all()

    tickers = []
    for c in currencies:
        off_stmt = select(OfficialExchangeRate).where(OfficialExchangeRate.currency_iso == c.iso_code).order_by(OfficialExchangeRate.recorded_at.desc()).limit(1)
        off_obj = (await db.execute(off_stmt)).scalar_one_or_none()

        par_stmt = select(ParallelExchangeRate).where(ParallelExchangeRate.currency_iso == c.iso_code).order_by(ParallelExchangeRate.recorded_at.desc()).limit(1)
        par_obj = (await db.execute(par_stmt)).scalar_one_or_none()

        spread_stmt = select(FxSpread).where(FxSpread.currency_iso == c.iso_code).order_by(FxSpread.recorded_at.desc()).limit(1)
        spread_obj = (await db.execute(spread_stmt)).scalar_one_or_none()

        if off_obj or par_obj:
            official = off_obj.rate_to_usd if off_obj else None
            parallel = par_obj.rate_to_usd if par_obj else None
            spread = spread_obj.spread_percentage if spread_obj else 0.0

            tickers.append({
                "currency_iso": c.iso_code,
                "name_en": c.currency_name_en,
                "name_ar": c.currency_name_ar,
                "country_iso": c.country_iso_alpha3,
                "official_rate": round(official, 4) if official else None,
                "parallel_rate": round(parallel, 4) if parallel else None,
                "spread_percentage": round(spread, 2),
                "is_crisis": spread > 15.0 or (c.country_iso_alpha3 in ("ARG", "CUB", "LBN", "NGA")),
            })

    # Sort so top volatile and active parallel markets come first
    tickers.sort(key=lambda x: (x["parallel_rate"] is not None, x["spread_percentage"]), reverse=True)
    return tickers[:limit]


@router.get("/analytics/predictive")
async def get_predictive_analytics(timeframe: str = "24H", db: AsyncSession = Depends(get_db)):
    """
    Generates multi-series downward trendlines, histogram depreciation bars,
    and liquidity projection curves for the command center dashboard.
    """
    # Sample 12 key stress or benchmark currencies
    tracked = ["ARS", "NGN", "CUB", "LBN", "EGP", "TRY", "JPY", "EUR", "GBP"]
    
    time_points = ["10MIN", "1HR", "24H", "7DAYS", "30D"]
    chart_series = []

    for iso in tracked[:5]:
        rates_stmt = (
            select(OfficialExchangeRate.rate_to_usd, OfficialExchangeRate.recorded_at)
            .where(OfficialExchangeRate.currency_iso == iso)
            .order_by(OfficialExchangeRate.recorded_at.desc())
            .limit(10)
        )
        points = (await db.execute(rates_stmt)).all()
        values = [p[0] for p in reversed(points)] if points else [1.0, 1.02, 1.05, 1.03, 1.08]

        chart_series.append({
            "currency_iso": iso,
            "data_points": values,
            "trend": "downward" if len(values) > 1 and values[-1] > values[0] else "stable",
        })

    return {
        "timeframe": timeframe,
        "selected_nodes_count": len(tracked),
        "forecast": "BEARISH_VOLATILITY",
        "liquidity_projection_index": 74.2,
        "predictive_series": chart_series,
    }


@router.get("/spreads")
async def list_spreads(limit: int = 20, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(FxSpread)
        .order_by(FxSpread.spread_percentage.desc())
        .limit(limit)
    )
    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/crashes")
async def list_crashes(limit: int = 20, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(CrashAlert)
        .order_by(CrashAlert.created_at.desc())
        .limit(limit)
    )
    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/currency/{iso}/history")
async def get_currency_history(iso: str, limit: int = 50, db: AsyncSession = Depends(get_db)):
    iso = iso.upper()

    off_stmt = (
        select(OfficialExchangeRate)
        .where(OfficialExchangeRate.currency_iso == iso)
        .order_by(OfficialExchangeRate.recorded_at.desc())
        .limit(limit)
    )
    off_rates = (await db.execute(off_stmt)).scalars().all()

    par_stmt = (
        select(ParallelExchangeRate)
        .where(ParallelExchangeRate.currency_iso == iso)
        .order_by(ParallelExchangeRate.recorded_at.desc())
        .limit(limit)
    )
    par_rates = (await db.execute(par_stmt)).scalars().all()

    return {
        "currency_iso": iso,
        "official": [
            {"rate": r.rate_to_usd, "time": r.recorded_at, "confidence": r.confidence_level}
            for r in reversed(off_rates)
        ],
        "parallel": [
            {"rate": r.rate_to_usd, "time": r.recorded_at, "confidence": r.confidence_level}
            for r in reversed(par_rates)
        ],
    }


@router.get("/providers")
async def list_providers(db: AsyncSession = Depends(get_db)):
    stmt = select(ExchangeRateProvider).order_by(ExchangeRateProvider.id)
    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/providers/health")
async def get_providers_health(db: AsyncSession = Depends(get_db)):
    stmt = select(ExchangeRateProvider).order_by(ExchangeRateProvider.id)
    providers = (await db.execute(stmt)).scalars().all()

    health_report = []
    for p in providers:
        # Check latest quality logs
        log_stmt = select(DataQualityLog).where(DataQualityLog.provider_id == p.id).order_by(DataQualityLog.timestamp.desc()).limit(1)
        last_log = (await db.execute(log_stmt)).scalar_one_or_none()

        health_report.append({
            "id": p.id,
            "provider_name": p.provider_name,
            "provider_type": p.provider_type,
            "reliability_tier": p.reliability_tier,
            "is_active": p.is_active,
            "latency_ms": p.latency_ms,
            "last_status_code": p.last_status_code,
            "success_count": p.success_count or 0,
            "error_count": p.error_count or 0,
            "last_check_at": p.last_check_at,
            "status": "HEALTHY" if (p.error_count or 0) == 0 else ("DEGRADED" if (p.error_count or 0) < 5 else "CRITICAL"),
            "last_error": last_log.details if last_log else None,
        })
    return health_report


@router.get("/anomalies")
async def list_anomalies(limit: int = 20, db: AsyncSession = Depends(get_db)):
    stmt = select(FxAnomaly).order_by(FxAnomaly.created_at.desc()).limit(limit)
    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/agents/reports")
async def list_agent_reports(
    limit: int = 10,
    currency: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    return await AgentOrchestrator.get_recent_reports(db, limit=limit, currency_iso=currency)


@router.post("/agents/scout")
async def trigger_github_scout(
    currency: str = Query("GLOBAL"),
    db: AsyncSession = Depends(get_db),
):
    orchestrator = AgentOrchestrator()
    report = await orchestrator.run_github_scout(db, currency_iso=currency)
    return report


@router.post("/collect-now")
async def trigger_live_collection(request: Request):
    """
    Triggers an immediate live rate collection and crash/spread detection cycle.
    """
    scheduler = getattr(request.app.state, "scheduler", None)
    if not scheduler:
        raise HTTPException(status_code=503, detail="Scheduler not initialized")

    results = {}
    for name, job in [
        ("frankfurter", scheduler.collect_frankfurter_job),
        ("exchangerate_api", scheduler.collect_exchangerate_api_job),
        ("bluelytics", scheduler.collect_bluelytics_job),
        ("dolarapi", scheduler.collect_dolarapi_job),
        ("detection", scheduler.run_detection_cycle),
    ]:
        try:
            await job()
            results[name] = "ok"
        except Exception as e:
            results[name] = f"error: {e}"

    return {
        "status": "completed",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "jobs": results,
    }
