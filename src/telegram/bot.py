from typing import Optional, List
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)
from sqlalchemy import select, func, and_, desc
from src.database.connection import AsyncSessionLocal
from src.database.models import (
    TelegramSubscriber,
    Country,
    Currency,
    OfficialExchangeRate,
    ParallelExchangeRate,
    FxSpread,
    CrashAlert,
    ExchangeRateProvider,
    DataQualityLog,
    AgentReport,
    AlertSettings,
)
from src.config import settings
from src.agents.orchestrator import AgentOrchestrator


def is_user_allowed(chat_id: int, username: Optional[str] = None) -> bool:
    allowed_raw = getattr(settings, "TELEGRAM_ALLOWED_USERS", "")
    if not allowed_raw:
        return True  # If not configured, allow
    allowed_list = [u.strip().lower() for u in allowed_raw.split(",") if u.strip()]
    if str(chat_id) in allowed_list:
        return True
    if username and username.lower() in allowed_list:
        return True
    return False


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id

    if not is_user_allowed(chat_id, user.username if user else None):
        await update.message.reply_text("⛔ عذراً، هذا البوت مقيد للمستخدمين المصرح لهم فقط.")
        return

    async with AsyncSessionLocal() as session:
        stmt = select(TelegramSubscriber).where(TelegramSubscriber.chat_id == chat_id)
        res = await session.execute(stmt)
        sub = res.scalar_one_or_none()

        if not sub:
            sub = TelegramSubscriber(
                chat_id=chat_id,
                username=user.username if user else None,
                min_alert_level=settings.TELEGRAM_MIN_ALERT_LEVEL,
                is_paused=False,
                is_authorized=True,
            )
            session.add(sub)
            await session.commit()

    msg = (
        f"🌐 *مرحباً بك في نظام الاستخبارات العالمي لمراقبة العملات (Global FX Monitor)*\n\n"
        f"أهلاً بك {user.first_name if user else ''}.\n"
        f"تم تفعيل اشتراكك بنجاح لاستلام تنبيهات الانهيارات النقدية واتساع الفجوات السعرية.\n\n"
        f"📌 *أبرز الأوامر المتاحة (16 أمراً):*\n"
        f"• `/status` - حالة النظام ومحركات الرصد\n"
        f"• `/global` - ملخص المشهد النقدي العالمي\n"
        f"• `/health` - تقرير سلامة المزودين ومعدل الاستجابة\n"
        f"• `/crashes` - أحدث تنبيهات الانهيارات النقدية\n"
        f"• `/top10` - أعلى 10 عملات تراجعاً\n"
        f"• `/official` - أحدث أسعار الصرف الرسمية\n"
        f"• `/parallel` - أسعار السوق الموازي\n"
        f"• `/spread` - أعلى الفجوات النقدية الحالية\n"
        f"• `/country <ISO>` - فحص دولة محددة (مثال: `/country EG`)\n"
        f"• `/currency <ISO>` - فحص عملة محددة (مثال: `/currency ARS`)\n"
        f"• `/history <ISO>` - السجل التاريخي للأسعار\n"
        f"• `/sources` - مزودو البيانات النشطون\n"
        f"• `/pause` - إيقاف مؤقت للتنبيهات\n"
        f"• `/resume` - استئناف استلام التنبيهات\n"
        f"• `/settings` - إعدادات وتخصيص التنبيهات\n"
        f"• `/agent_report` - تقارير استخبارات وكلاء الذكاء الاصطناعي"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        countries_count = (await session.execute(select(func.count(Country.iso_alpha2)))).scalar() or 0
        currencies_count = (await session.execute(select(func.count(Currency.iso_code)))).scalar() or 0
        alerts_count = (await session.execute(select(func.count(CrashAlert.id)))).scalar() or 0
        providers_count = (await session.execute(select(func.count(ExchangeRateProvider.id)))).scalar() or 0

    text = (
        f"⚙ *حالة نظام الاستخبارات العالمي (System Status)*\n\n"
        f"• 🌍 الدول المغطاة: *{countries_count} دولة*\n"
        f"• 💱 العملات المسجلة: *{currencies_count} عملة*\n"
        f"• 🔌 مزودو البيانات النشطون: *{providers_count} مزودين*\n"
        f"• 🚨 التنبيهات المسجلة: *{alerts_count} تنبيه*\n"
        f"• ⏱ وتيرة الفحص: *كل 5 دقائق*\n"
        f"• 🛡 حالة الرادار: *يعمل 24/7 بكفاءة تامة*"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def cmd_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        par_countries = (
            await session.execute(select(func.count(Country.iso_alpha2)).where(Country.has_active_parallel_market == True))
        ).scalar() or 0

    text = (
        f"🌐 *المشهد النقدي العالمي (Global FX Overview)*\n\n"
        f"• العملة المرجعية: *الدولار الأمريكي (USD)*\n"
        f"• الدول ذات الأسواق الموازية النشطة: *{par_countries} دول*\n"
        f"• العملات ذات الفجوات الحرجة: *الأرجنتين (ARS)، فنزويلا (VES)، كوبا (CUP)، نيجيريا (NGN)*\n"
        f"• حالة الربط الخليجي: *مستقر ووثيق*\n\n"
        f"💡 استخدم `/spread` لعرض نسب الفجوة السعرية، أو `/crashes` للاطلاع على العملات المتدهورة."
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def cmd_health(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        providers = (await session.execute(select(ExchangeRateProvider))).scalars().all()
        errors_24h = (await session.execute(select(func.count(DataQualityLog.id)))).scalar() or 0

    lines = ["🏥 *تقرير سلامة النظام والمزودين (Provider Health):*", ""]
    for p in providers:
        status_emoji = "🟢" if (p.error_count or 0) == 0 else "🟡"
        lat = f"{p.latency_ms:.0f}ms" if p.latency_ms else "N/A"
        lines.append(f"{status_emoji} *{p.provider_name}*: زمن الاستجابة `{lat}` | أخطاء: `{p.error_count or 0}`")

    lines.append(f"\n📊 إجمالي سجلات جودة البيانات المسجلة: *{errors_24h}*")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_crashes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        stmt = select(CrashAlert).order_by(CrashAlert.created_at.desc()).limit(5)
        alerts = (await session.execute(stmt)).scalars().all()

    if not alerts:
        await update.message.reply_text("✅ لم يتم رصد أي انهيار نقدي غير معتاد خلال الفترة الأخيرة. الأسواق مستقرة.")
        return

    lines = ["🚨 *أحدث تنبيهات الانهيارات النقدية:*", ""]
    for a in alerts:
        lines.append(
            f"• `{a.currency_iso}` | النوع: *{a.alert_type}* | المستوى: *{a.risk_level}/5*\n"
            f"  نسبة التراجع: *{a.depreciation_percentage or 0:.1f}%* خلال *{a.timeframe_hours}س*"
        )
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_top10(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        stmt = select(FxSpread).order_by(FxSpread.spread_percentage.desc()).limit(10)
        top = (await session.execute(stmt)).scalars().all()

    if not top:
        await update.message.reply_text("📊 جاري جمع البيانات المحدثة...")
        return

    lines = ["📉 *أعلى 10 عملات تعاني من فجوة سعرية وتراجع:*", ""]
    for i, s in enumerate(top, 1):
        lines.append(f"{i}. `{s.currency_iso}`: فجوة موازية *{s.spread_percentage:.1f}%*")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_country(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ يرجى تحديد رمز الدولة (مثال: `/country EG` أو `/country SA`)")
        return
    iso = context.args[0].upper()
    async with AsyncSessionLocal() as session:
        stmt = select(Country).where(
            (Country.iso_alpha2 == iso) | (Country.iso_alpha3 == iso)
        ).limit(1)
        country = (await session.execute(stmt)).scalar_one_or_none()

    if not country:
        await update.message.reply_text(f"❌ لم يتم العثور على دولة بالرمز `{iso}`.")
        return

    par_text = "يوجد سوق موازي نشط ⚠️" if country.has_active_parallel_market else "لا يوجد سوق موازي نشط ✅"
    msg = (
        f"🌍 *بيانات الدولة: {country.country_name_ar} ({country.country_name_en})*\n"
        f"• رمز ISO2: `{country.iso_alpha2}` | ISO3: `{country.iso_alpha3}`\n"
        f"• الإقليم: *{country.region}*\n"
        f"• حالة السوق الموازي: *{par_text}*\n"
        f"• نوع الإقليم: *{country.territory_type}*"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ يرجى تحديد رمز العملة (مثال: `/currency ARS` أو `/currency EGP`)")
        return
    iso = context.args[0].upper()
    async with AsyncSessionLocal() as session:
        curr_stmt = select(Currency).where(Currency.iso_code == iso).limit(1)
        curr = (await session.execute(curr_stmt)).scalar_one_or_none()

        off_stmt = select(OfficialExchangeRate).where(OfficialExchangeRate.currency_iso == iso).order_by(OfficialExchangeRate.recorded_at.desc()).limit(1)
        off = (await session.execute(off_stmt)).scalar_one_or_none()

        par_stmt = select(ParallelExchangeRate).where(ParallelExchangeRate.currency_iso == iso).order_by(ParallelExchangeRate.recorded_at.desc()).limit(1)
        par = (await session.execute(par_stmt)).scalar_one_or_none()

    if not curr:
        await update.message.reply_text(f"❌ لم يتم العثور على العملة `{iso}`.")
        return

    off_str = f"{off.rate_to_usd:,.2f}" if off else "غير متوفر"
    par_str = f"{par.rate_to_usd:,.2f}" if par else "غير متوفر"

    msg = (
        f"💱 *العملة: {curr.currency_name_ar} ({curr.iso_code})*\n"
        f"• الاسم الإنجليزي: *{curr.currency_name_en}*\n"
        f"• نظام الصرف: *{curr.fx_regime}*\n"
        f"• السعر الرسمي (مقابل 1 USD): `{off_str}`\n"
        f"• سعر السوق الموازي: `{par_str}`"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ يرجى تحديد رمز العملة (مثال: `/history ARS`)")
        return
    iso = context.args[0].upper()
    async with AsyncSessionLocal() as session:
        stmt = (
            select(OfficialExchangeRate)
            .where(OfficialExchangeRate.currency_iso == iso)
            .order_by(OfficialExchangeRate.recorded_at.desc())
            .limit(5)
        )
        rates = (await session.execute(stmt)).scalars().all()

    if not rates:
        await update.message.reply_text(f"❌ لا توجد بيانات تاريخية متاحة للعملة `{iso}`.")
        return

    lines = [f"📈 *السجل التاريخي للأسعار الرسمية ({iso}):*", ""]
    for r in rates:
        t_str = r.published_at.strftime("%Y-%m-%d %H:%M UTC") if r.published_at else "N/A"
        lines.append(f"• `{t_str}`: *{r.rate_to_usd:,.2f}* (موثوقية: `{r.confidence_level}`)")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_official(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        majors = ["EUR", "GBP", "JPY", "SAR", "AED", "EGP", "TRY"]
        lines = ["🏛 *عينة من أحدث أسعار الصرف الرسمية المعتمدة (مقابل 1 USD):*", ""]
        for m in majors:
            stmt = select(OfficialExchangeRate).where(OfficialExchangeRate.currency_iso == m).order_by(OfficialExchangeRate.recorded_at.desc()).limit(1)
            rate = (await session.execute(stmt)).scalar_one_or_none()
            if rate:
                lines.append(f"• `{m}`: *{rate.rate_to_usd:,.4f}*")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_parallel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        stmt = select(ParallelExchangeRate).order_by(ParallelExchangeRate.recorded_at.desc()).limit(5)
        rates = (await session.execute(stmt)).scalars().all()

    if not rates:
        await update.message.reply_text("ℹ لا توجد قراءات موازية جديدة في اللحظة الحالية.")
        return

    lines = ["💵 *أسعار السوق الموازي النشطة (مقابل 1 USD):*", ""]
    for r in rates:
        loc = f" ({r.market_location})" if r.market_location else ""
        lines.append(f"• `{r.currency_iso}`{loc}: *{r.rate_to_usd:,.2f}* | مصادر: `{r.supporting_sources_count}`")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_spread(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        stmt = (
            select(FxSpread)
            .order_by(FxSpread.spread_percentage.desc())
            .limit(10)
        )
        res = await session.execute(stmt)
        spreads = list(res.scalars().all())

    if not spreads:
        await update.message.reply_text("⚖ لا توجد قراءات فجوة نقدية مسجلة حتى الآن. جاري تحديث البيانات...")
        return

    lines = ["⚖ *أعلى الفجوات النقدية بين السوق الموازي والرسمي:*", ""]
    for s in spreads:
        lines.append(
            f"• `{s.currency_iso}`: الفجوة: *{s.spread_percentage:.2f}%* "
            f"(رسمي: `{s.official_rate:,.2f}` | موازي: `{s.parallel_rate:,.2f}`)"
        )
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_sources(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with AsyncSessionLocal() as session:
        providers = (await session.execute(select(ExchangeRateProvider))).scalars().all()

    lines = ["📡 *مصادر ومزودو البيانات المعتمدون في النظام:*", ""]
    for p in providers:
        lines.append(f"• *{p.provider_name}* [{p.provider_type}] - فئة: `{p.reliability_tier}`")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_pause(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    async with AsyncSessionLocal() as session:
        stmt = select(TelegramSubscriber).where(TelegramSubscriber.chat_id == chat_id)
        sub = (await session.execute(stmt)).scalar_one_or_none()
        if sub:
            sub.is_paused = True
            await session.commit()
    await update.message.reply_text("⏸ تم إيقاف استلام التنبيهات مؤقتاً. يمكنك استئنافها في أي وقت عبر `/resume`.")


async def cmd_resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    async with AsyncSessionLocal() as session:
        stmt = select(TelegramSubscriber).where(TelegramSubscriber.chat_id == chat_id)
        sub = (await session.execute(stmt)).scalar_one_or_none()
        if sub:
            sub.is_paused = False
            await session.commit()
    await update.message.reply_text("▶️ تم استئناف استلام تنبيهات الانهيارات النقدية بنجاح.")


async def cmd_settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    async with AsyncSessionLocal() as session:
        stmt = select(TelegramSubscriber).where(TelegramSubscriber.chat_id == chat_id)
        sub = (await session.execute(stmt)).scalar_one_or_none()

    lvl = sub.min_alert_level if sub else settings.TELEGRAM_MIN_ALERT_LEVEL
    status_str = "متوقفة مؤقتاً" if (sub and sub.is_paused) else "نشطة"
    msg = (
        f"⚙ *إعدادات المشترك الحالي:*\n\n"
        f"• حالة الإشعارات: *{status_str}*\n"
        f"• الحد الأدنى لمستوى الخطورة: *المستوى {lvl}*\n"
        f"• وتيرة التحديث: *فوري مع فاصل تبريد 60 دقيقة*\n\n"
        f"💡 لتغيير الحالة استخدم `/pause` أو `/resume`."
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_agent_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    currency_arg = context.args[0].upper() if context.args else None

    async with AsyncSessionLocal() as session:
        reports = await AgentOrchestrator.get_recent_reports(session, limit=3, currency_iso=currency_arg)

    if not reports:
        await update.message.reply_text("📑 لا توجد تقارير استخباراتية صادرة من الوكلاء مؤخراً.")
        return

    for r in reports:
        msg = (
            f"🤖 *{r.agent_name}*\n"
            f"*{r.title}*\n"
            f"*{r.summary}*\n\n"
            f"{r.full_content_markdown[:1500]}...\n\n"
            f"🛡 مستوى الموثوقية: `{r.confidence_level}`\n"
            f"⚠️ *ملاحظة:* تحليل ذكاء اصطناعي آلي يخضع للمراجعة البشرية."
        )
        await update.message.reply_text(msg, parse_mode="Markdown")


def build_telegram_application() -> Optional[Application]:
    if not settings.TELEGRAM_BOT_TOKEN:
        print("[TelegramBot] TELEGRAM_BOT_TOKEN is empty. Bot polling is disabled.")
        return None

    app = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

    # All 16 standard commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("global", cmd_global))
    app.add_handler(CommandHandler("health", cmd_health))
    app.add_handler(CommandHandler("crashes", cmd_crashes))
    app.add_handler(CommandHandler("top10", cmd_top10))
    app.add_handler(CommandHandler("country", cmd_country))
    app.add_handler(CommandHandler("currency", cmd_currency))
    app.add_handler(CommandHandler("history", cmd_history))
    app.add_handler(CommandHandler("official", cmd_official))
    app.add_handler(CommandHandler("parallel", cmd_parallel))
    app.add_handler(CommandHandler("spread", cmd_spread))
    app.add_handler(CommandHandler("sources", cmd_sources))
    app.add_handler(CommandHandler("pause", cmd_pause))
    app.add_handler(CommandHandler("resume", cmd_resume))
    app.add_handler(CommandHandler("settings", cmd_settings))

    # AI Agents commands
    app.add_handler(CommandHandler("agent_report", cmd_agent_report))
    app.add_handler(CommandHandler("agents", cmd_agent_report))

    return app
