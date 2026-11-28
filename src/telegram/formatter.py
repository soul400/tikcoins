from typing import Dict, Any, Optional
from datetime import datetime, timezone
from src.engine.risk_classifier import RiskClassifier, RiskLevel


class TelegramFormatter:
    """
    Formats institutional, high-impact alerts and replies for Telegram.
    """

    @classmethod
    def format_official_crash(cls, data: Dict[str, Any]) -> str:
        deprec = data.get("depreciation", 0.0)
        risk = RiskClassifier.get_level_metadata(data.get("risk_level", RiskLevel.HIGH_RISK))

        return f"""🚨 *GLOBAL FX CRASH ALERT*
{risk['badge']} *المستوى: {risk['label_ar']} ({risk['label_en']})*

*الدولة:* {data.get('country_name', 'N/A')}
*العملة:* `{data.get('currency_iso', 'XXX')}`

📊 *السعر الرسمي (OFFICIAL RATE)*
• السعر السابق: `{data.get('previous_rate', 0.0):,.4f}`
• السعر الحالي: `{data.get('current_rate', 0.0):,.4f}`
• نسبة التراجع: *{deprec:.2f}%*
• الإطار الزمني: *{data.get('timeframe_hours', 24)} ساعة*

🏛 *المصدر:* {data.get('source', 'Central Bank / Official Feed')}
🛡 *درجة التحقق:* `{data.get('confidence_level', 'VERIFIED')}`
⏰ *وقت الرصد:* `{datetime.now(timezone.utc).strftime('%H:%M:%S UTC')}`
"""

    @classmethod
    def format_parallel_crash(cls, data: Dict[str, Any]) -> str:
        deprec = data.get("depreciation", 0.0)
        spread = data.get("spread", 0.0)
        risk = RiskClassifier.get_level_metadata(data.get("risk_level", RiskLevel.HIGH_RISK))

        return f"""🔴 *PARALLEL MARKET CRASH ALERT*
{risk['badge']} *المستوى: {risk['label_ar']} ({risk['label_en']})*

*الدولة:* {data.get('country_name', 'N/A')}
*العملة:* `{data.get('currency_iso', 'XXX')}`

📉 *السوق الموازي (PARALLEL RATE)*
• السعر السابق: `{data.get('previous_rate', 0.0):,.2f}`
• السعر الحالي: `{data.get('current_rate', 0.0):,.2f}`
• نسبة التراجع: *{deprec:.2f}%*

⚖ *مقارنة الأسعار والفجوة:*
• السعر الرسمي: `{data.get('official_rate', 0.0):,.2f}`
• السعر الموازي: `{data.get('current_rate', 0.0):,.2f}`
• الفجوة النقدية (Spread): *{spread:.2f}%*

👥 *المصادر:* {data.get('supporting_sources_count', 1)} مصادر مستقلة
🛡 *مستوى الثقة:* `{data.get('confidence_level', 'HIGH')}`
⏰ *وقت الرصد:* `{datetime.now(timezone.utc).strftime('%H:%M:%S UTC')}`
"""

    @classmethod
    def format_spread_expansion(cls, data: Dict[str, Any]) -> str:
        current_spread = data.get("current_spread", 0.0)
        prev_spread = data.get("previous_spread", 0.0)
        expansion = data.get("expansion", current_spread - prev_spread)
        risk = RiskClassifier.get_level_metadata(data.get("risk_level", RiskLevel.WARNING))

        return f"""⚠️ *FX SPREAD EXPANSION ALERT*
{risk['badge']} *اتساع الفجوة النقدية: {risk['label_ar']}*

*الدولة:* {data.get('country_name', 'N/A')}
*العملة:* `{data.get('currency_iso', 'XXX')}`

⚖ *تفاصيل الفجوة بين الرسمي والموازي:*
• السعر الرسمي: `{data.get('official_rate', 0.0):,.2f}`
• السعر الموازي: `{data.get('parallel_rate', 0.0):,.2f}`
• الفجوة الحالية: *{current_spread:.2f}%*
• الفجوة السابقة (24h): *{prev_spread:.2f}%*
• اتساع الفجوة: *+{expansion:.2f} نقطة مئوية*

🚨 *الحالة:* رصد ضغط نقدي وتسارع في تدهور قيمة العملة بالسوق الموازي.
⏰ *وقت الرصد:* `{datetime.now(timezone.utc).strftime('%H:%M:%S UTC')}`
"""

    @classmethod
    def format_currency_recovery(cls, data: Dict[str, Any]) -> str:
        apprec = data.get("appreciation", 0.0)

        return f"""🟢 *CURRENCY RECOVERY ALERT*
✅ *تعافي وارتفاع في قيمة العملة*

*الدولة:* {data.get('country_name', 'N/A')}
*العملة:* `{data.get('currency_iso', 'XXX')}`

📈 *تفاصيل التحسن:*
• السعر السابق: `{data.get('previous_rate', 0.0):,.2f}`
• السعر الحالي: `{data.get('current_rate', 0.0):,.2f}`
• نسبة التحسن: *+{apprec:.2f}%*
• الإطار الزمني: *{data.get('timeframe_hours', 24)} ساعة*

🛡 *حالة التحقق:* `{data.get('confidence_level', 'CONFIRMED')}`
⏰ *وقت الرصد:* `{datetime.now(timezone.utc).strftime('%H:%M:%S UTC')}`
"""
