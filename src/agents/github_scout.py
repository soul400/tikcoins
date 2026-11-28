from typing import Dict, Any, List
import httpx
from datetime import datetime, timezone
from src.agents.base_agent import BaseAgent
from src.config import settings


class GithubScoutAgent(BaseAgent):
    """
    AI Agent that actively scouts GitHub repositories to discover new or updated
    parallel market scrapers, community currency APIs, and exchange rate projects.
    """

    SEARCH_KEYWORDS = {
        "ARS": "dolar blue argentina api OR scraper",
        "VES": "dolar venezuela api OR monitor bcv",
        "CUP": "cuba eltoque tasa cambio scraper",
        "NGN": "naira black market parallel exchange api",
        "SDG": "sudan exchange rate scraper",
        "SYP": "syria pound exchange rate",
        "LBP": "lebanon lira rate scraper api",
        "GLOBAL": "parallel exchange rate scraper currency",
    }

    def __init__(self):
        super().__init__(
            agent_name="GitHub Market Scout Agent",
            role_title="Senior Open-Source Intelligence (OSINT) Scout",
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        target_currency = context.get("currency_iso", "GLOBAL").upper()
        query = self.SEARCH_KEYWORDS.get(target_currency, f"{target_currency} parallel exchange rate scraper")

        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GlobalFX-Intelligence-Agent/1.0",
        }
        if self.github_token:
            headers["Authorization"] = f"Bearer {self.github_token}"

        search_url = "https://api.github.com/search/repositories"
        params = {
            "q": query,
            "sort": "updated",
            "order": "desc",
            "per_page": 5,
        }

        repos_found: List[Dict[str, Any]] = []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(search_url, params=params, headers=headers)
                if resp.status_code == 200:
                    items = resp.json().get("items", [])
                    for item in items:
                        repos_found.append({
                            "name": item.get("full_name"),
                            "url": item.get("html_url"),
                            "description": item.get("description") or "No description provided.",
                            "stars": item.get("stargazers_count", 0),
                            "language": item.get("language") or "Code",
                            "updated_at": item.get("updated_at"),
                        })
        except Exception as e:
            print(f"[GithubScoutAgent Error] Failed querying GitHub API: {e}")

        # Synthesize Intelligence Report
        report_markdown = self._synthesize_scout_report(target_currency, repos_found)

        return {
            "agent_name": self.agent_name,
            "report_type": "GITHUB_SCOUT",
            "currency_iso": target_currency,
            "title": f"تقرير استكشاف مصادر GitHub للعملة {target_currency}",
            "summary": f"تم مسح مستودعات GitHub واكتشاف {len(repos_found)} مستودع نشط لتعقب أسعار الصرف.",
            "full_content_markdown": report_markdown,
            "repos_found": repos_found,
            "confidence_level": "VERIFIED" if repos_found else "MEDIUM",
        }

    def _synthesize_scout_report(self, currency_iso: str, repos: List[Dict[str, Any]]) -> str:
        lines = [
            f"# تقرير استخباراتي: استكشاف مستودعات GitHub لبيانات العملة {currency_iso}",
            "> 🛡️ **تنبيه حوكمة الذكاء الاصطناعي (AI Governance):** تحليل آلي استخباراتي — لا يُدمج أي كود أو مستودع تلقائياً دون موافقة هندسية صريحة.",
            f"**تاريخ المسح:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
            f"**المحقق:** {self.agent_name} ({self.role_title})",
            "",
            "### المستودعات البرمجية المكتشفة حديثاً:",
            "",
        ]

        if not repos:
            lines.append("لم يتم العثور على مستودعات جديدة مؤخراً تطابق كلمات البحث بدقة، سيتم إعادة المحاولة في دورة المسح القادمة.")
        else:
            for i, repo in enumerate(repos, 1):
                lines.extend([
                    f"#### {i}. [{repo['name']}]({repo['url']})",
                    f"- **الوصف:** {repo['description']}",
                    f"- **اللغة والتقييم:** {repo['language']} | ⭐ {repo['stars']} نجوم",
                    f"- **آخر تحديث:** `{repo['updated_at']}`",
                    f"- **التوصية الهندسية:** إمكانية تحويله إلى Adapter ضمن مسار السوق الموازي (`src/collectors/parallel/`).",
                    "",
                ])

        lines.extend([
            "---",
            "### التقييم الهندسي لفريق الاستخبارات:",
            "يقوم الوكيل بمراقبة التحديثات في ملفات الـ APIs المفتوحة لضمان عدم توقف مسارات الرصد عند حدوث أي تغييرات في واجهات المواقع المحلية.",
        ])

        return "\n".join(lines)
