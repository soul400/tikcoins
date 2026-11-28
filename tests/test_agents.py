import pytest
from src.agents.macro_analyst import MacroAnalystAgent
from src.agents.github_scout import GithubScoutAgent


@pytest.mark.asyncio
async def test_macro_analyst_agent_execution():
    agent = MacroAnalystAgent()
    context = {
        "currency_iso": "ARS",
        "country_name": "الأرجنتين",
        "depreciation_percentage": 12.5,
        "timeframe_hours": 24,
        "current_rate": 1350.0,
        "previous_rate": 1200.0,
        "official_rate": 1050.0,
        "parallel_rate": 1350.0,
        "spread_percentage": 28.57,
        "risk_level": 4,
    }

    report = await agent.execute(context)
    assert report["currency_iso"] == "ARS"
    assert report["report_type"] == "MACRO_ANALYSIS"
    assert "الأرجنتين" in report["title"]
    assert "12.50%" in report["summary"]
    assert len(report["full_content_markdown"]) > 100


@pytest.mark.asyncio
async def test_github_scout_agent_execution():
    scout = GithubScoutAgent()
    report = await scout.execute({"currency_iso": "ARS"})

    assert report["report_type"] == "GITHUB_SCOUT"
    assert "ARS" in report["title"]
    assert "full_content_markdown" in report
