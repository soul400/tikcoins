from typing import Dict, Any
from datetime import datetime, timezone
from src.agents.base_agent import BaseAgent


class MacroAnalystAgent(BaseAgent):
    """
    AI Agent acting as a Senior Macroeconomic & FX Crisis Analyst.
    Generates contextual deep-dive briefings when a currency experiences significant stress.
    """

    def __init__(self):
        super().__init__(
            agent_name="Senior FX Macro Analyst Agent",
            role_title="Head of Global Currency & Crisis Intelligence",
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        currency_iso = context.get("currency_iso", "UNKNOWN")
        country_name = context.get("country_name", currency_iso)
        depreciation = context.get("depreciation_percentage", 0.0)
        timeframe_hours = context.get("timeframe_hours", 24)
        current_rate = context.get("current_rate", 0.0)
        previous_rate = context.get("previous_rate", 0.0)
        official_rate = context.get("official_rate", current_rate)
        parallel_rate = context.get("parallel_rate", current_rate)
        spread = context.get("spread_percentage", 0.0)
        risk_level = context.get("risk_level", 3)

        # 1. Attempt LLM generation if configured
        prompt = (
            f"Analyze the currency crisis/depreciation for {country_name} ({currency_iso}).\n"
            f"Depreciation: {depreciation:.2f}% over {timeframe_hours} hours.\n"
            f"Current Rate: 1 USD = {current_rate} (Previous: {previous_rate}).\n"
            f"Official Rate: {official_rate}, Parallel Rate: {parallel_rate}, Spread: {spread:.2f}%.\n"
            f"Risk Level: Level {risk_level}.\n"
            f"Provide a structured intelligence report in Arabic containing: 1) Executive Summary, 2) Root Macroeconomic Drivers (inflation, reserves, debt, external shocks), 3) Forward Outlook & Spillover Risks."
        )

        llm_response = await self._call_llm_if_available(
            prompt=prompt,
            system_instruction="You are an elite sovereign debt and foreign exchange intelligence officer. Deliver neutral, rigorous, institutional financial analysis.",
        )

        # 2. Fallback to analytical template if LLM is unavailable
        if not llm_response:
            llm_response = self._generate_heuristic_report(
                currency_iso=currency_iso,
                country_name=country_name,
                depreciation=depreciation,
                timeframe_hours=timeframe_hours,
                current_rate=current_rate,
                previous_rate=previous_rate,
                official_rate=official_rate,
                parallel_rate=parallel_rate,
                spread=spread,
                risk_level=risk_level,
            )

        title = f"تقرير استخباراتي مالي: أزمة تراجع {country_name} ({currency_iso})"
        summary = f"تراجع بقيمة {depreciation:.2f}% خلال {timeframe_hours} ساعة مع فجوة سعرية بلغت {spread:.2f}%."

        return {
            "agent_name": self.agent_name,
            "report_type": "MACRO_ANALYSIS",
            "currency_iso": currency_iso,
            "title": title,
            "summary": summary,
            "full_content_markdown": llm_response,
            "confidence_level": "HIGH",
        }

    def _generate_heuristic_report(
        self,
        currency_iso: str,
        country_name: str,
        depreciation: float,
        timeframe_hours: int,
        current_rate: float,
        previous_rate: float,
        official_rate: float,
        parallel_rate: float,
        spread: float,
        risk_level: int,
    ) -> str:
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        return f"""# 📑 مذكرة استخبارات نقدية: تقييم تدهور {country_name} ({currency_iso})
> 🛡️ **تنبيه حوكمة الذكاء الاصطناعي (AI Governance):** تحليل آلي استخباراتي — قيد التدقيق والمراجعة البشرية المستمرة.

**تاريخ التحليل:** `{now_str}`  
**المحلل المسؤول:** {self.agent_name} ({self.role_title})  
**مستوى الخطر المحدد:** `المستوى {risk_level}`

---

### 1. ملخص الموقف التنفيذي (Executive Summary)
سجلت العملة الوطنية تراجعاً بقيمة **{depreciation:.2f}%** خلال فترة **{timeframe_hours} ساعة**. 
- السعر السابق: `1 USD = {previous_rate:,.2f} {currency_iso}`
- السعر الحالي: `1 USD = {current_rate:,.2f} {currency_iso}`
- الفجوة بين السعر الموازي والرسمي: **{spread:.2f}%**

### 2. الدوافع والمؤشرات الهيكلية المحتملة
1. **الضغط على السيولة الدولارية:** انخفاض المعروض من النقد الأجنبي المتاح لدى القطاع المصرفي الرسمي، مما يضطر المستوردين والتجار للجوء إلى قنوات الصرف البديلة.
2. **اتساع الفجوة النقدية (Spread Expansion):** استقرار السعر الرسمي مع قفزات السوق الموازي يشير إلى قيود إدارية على سحب العملة وإشارات قوية على احتمالية تعويم قادم أو تعديل لسعر الصرف الرسمي من البنك المركزي.
3. **التضخم وتآكل القوة الشرائية:** تسارع تدهور العملة يولد دورة تضخمية مستوردة تنعكس على أسعار السلع والخدمات الأساسية.

### 3. سيناريوهات المسار القادم والمخاطر المباشرة
- **السيناريو الأول (استمرار الاتساع):** في حال عدم تدخل السلطات النقدية بضخ سيولة أو رفع الفائدة، قد تتسارع وتيرة هبوط العملة بنسبة إضافية تتجاوز 5% خلال الأيام القادمة.
- **السيناريو الثاني (الإصلاح والتقارب):** لجوء البنك المركزي لتحريك السعر الرسمي لتقليص الفجوة الموازية وإعادة التوازن للسوق.

*ملاحظة إجرائية: هذا التقرير تحليلي استخباراتي لرصد المخاطر ولا يمثل أي توصية تداول أو استثمار.*
"""
