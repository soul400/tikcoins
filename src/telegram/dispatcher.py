from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.models import TelegramSubscriber, CrashAlert
from src.config import settings


class TelegramDispatcher:
    """
    Manages Telegram alert dispatching, cooldowns, deduplication, and subscriber filtering.
    """

    def __init__(self):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.default_chat_id = settings.TELEGRAM_DEFAULT_CHAT_ID
        self.cooldown_minutes = settings.TELEGRAM_ALERT_COOLDOWN_MINUTES

    async def send_message(self, chat_id: int | str, text: str) -> bool:
        if not self.bot_token:
            # If token not configured, log locally
            print(f"[Telegram Local Notification to {chat_id}]\n{text}\n{'-'*40}")
            return True

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(url, json=payload)
                return resp.status_code == 200
        except Exception as e:
            print(f"[TelegramDispatcher Send Error] {e}")
            return False

    async def broadcast_alert(
        self,
        session: AsyncSession,
        alert_data: Dict[str, Any],
        formatted_message: str,
    ) -> int:
        """
        Broadcasts alert to all eligible subscribers, respecting cooldowns and risk thresholds.
        """
        currency_iso = alert_data.get("currency_iso")
        alert_type = alert_data.get("alert_type")
        risk_level = alert_data.get("risk_level", 2)

        # 1. Check Cooldown
        now = datetime.now(timezone.utc)
        cooldown_stmt = (
            select(CrashAlert)
            .where(
                CrashAlert.currency_iso == currency_iso,
                CrashAlert.alert_type == alert_type,
                CrashAlert.cooldown_until > now,
            )
            .order_by(CrashAlert.created_at.desc())
            .limit(1)
        )
        res = await session.execute(cooldown_stmt)
        active_cooldown = res.scalar_one_or_none()

        if active_cooldown:
            # Check if this is an escalation to a higher risk level
            if risk_level <= active_cooldown.risk_level:
                # Suppress duplicate alert under cooldown
                return 0

        # 2. Record new Alert in Database
        cooldown_until = now + timedelta(minutes=self.cooldown_minutes)
        new_alert = CrashAlert(
            currency_iso=currency_iso,
            alert_type=alert_type,
            risk_level=risk_level,
            depreciation_percentage=alert_data.get("depreciation"),
            timeframe_hours=alert_data.get("timeframe_hours", 24),
            previous_rate=alert_data.get("previous_rate"),
            current_rate=alert_data.get("current_rate"),
            spread_percentage=alert_data.get("spread"),
            confidence_level=alert_data.get("confidence_level", "HIGH"),
            is_sent=True,
            cooldown_until=cooldown_until,
        )
        session.add(new_alert)
        await session.commit()

        # 3. Get Eligible Subscribers
        sub_stmt = (
            select(TelegramSubscriber)
            .where(
                TelegramSubscriber.is_paused == False,
                TelegramSubscriber.min_alert_level <= risk_level,
            )
        )
        sub_res = await session.execute(sub_stmt)
        subscribers = list(sub_res.scalars().all())

        sent_count = 0
        target_chat_ids = {sub.chat_id for sub in subscribers}

        # Include default configured chat_id if present
        if self.default_chat_id:
            try:
                target_chat_ids.add(int(self.default_chat_id))
            except ValueError:
                pass

        if not target_chat_ids:
            # Print to stdout if no subscribers yet
            await self.send_message("STDOUT", formatted_message)
            return 1

        for chat_id in target_chat_ids:
            success = await self.send_message(chat_id, formatted_message)
            if success:
                sent_count += 1

        return sent_count
