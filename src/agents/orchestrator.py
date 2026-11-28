from typing import Dict, Any, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.models import AgentReport
from src.agents.macro_analyst import MacroAnalystAgent
from src.agents.github_scout import GithubScoutAgent


class AgentOrchestrator:
    """
    Coordinates AI agents, delegates analytical and scouting tasks,
    and stores generated intelligence reports in the database.
    """

    def __init__(self):
        self.macro_analyst = MacroAnalystAgent()
        self.github_scout = GithubScoutAgent()

    async def handle_crash_intelligence(
        self,
        session: AsyncSession,
        alert_context: Dict[str, Any],
    ) -> AgentReport:
        """
        Dispatches MacroAnalystAgent to investigate a crash alert and saves the report.
        """
        report_data = await self.macro_analyst.execute(alert_context)

        report = AgentReport(
            agent_name=report_data["agent_name"],
            currency_iso=report_data["currency_iso"],
            report_type=report_data["report_type"],
            title=report_data["title"],
            summary=report_data["summary"],
            full_content_markdown=report_data["full_content_markdown"],
            confidence_level=report_data.get("confidence_level", "HIGH"),
        )
        session.add(report)
        await session.commit()
        await session.refresh(report)
        return report

    async def run_github_scout(
        self,
        session: AsyncSession,
        currency_iso: str = "GLOBAL",
    ) -> AgentReport:
        """
        Dispatches GithubScoutAgent to discover scrapers and data repos for target currency.
        """
        report_data = await self.github_scout.execute({"currency_iso": currency_iso})

        report = AgentReport(
            agent_name=report_data["agent_name"],
            currency_iso=report_data["currency_iso"],
            report_type=report_data["report_type"],
            title=report_data["title"],
            summary=report_data["summary"],
            full_content_markdown=report_data["full_content_markdown"],
            confidence_level=report_data.get("confidence_level", "VERIFIED"),
        )
        session.add(report)
        await session.commit()
        await session.refresh(report)
        return report

    @classmethod
    async def get_recent_reports(
        cls,
        session: AsyncSession,
        limit: int = 10,
        currency_iso: Optional[str] = None,
    ) -> List[AgentReport]:
        stmt = select(AgentReport).order_by(AgentReport.created_at.desc())
        if currency_iso:
            stmt = stmt.where(AgentReport.currency_iso == currency_iso.upper())
        stmt = stmt.limit(limit)

        res = await session.execute(stmt)
        return list(res.scalars().all())
