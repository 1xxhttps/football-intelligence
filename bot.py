import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from .config import BOT_TOKEN, ADMIN_ID
from .football import (
    today_fixtures, live_fixtures, fixture_by_id, fixture_stats,
    search_team, team_recent, fmt_fixture, fmt_stats, FootballAPIError
)
from .ai import summarize_match

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log=logging.getLogger("football-intelligence")
LAST_ERROR="هنوز خطایی ثبت نشده است."

def is_admin(user_id):
    return bool(ADMIN_ID and user_id == ADMIN_ID)

def main_menu(user_id):
    rows=[
        [InlineKeyboardButton("📅 بازی‌های امروز", callback_data="today"),
         InlineKeyboardButton("🔴 بازی‌های زنده", callback_data="live")],
        [InlineKeyboardButton("🔎 جستجوی تیم", callback_data="team_help"),
         InlineKeyboardButton("📊 راهنما", callback_data="help")],
    ]
    if is_admin(user_id):
        rows.append([InlineKeyboardButton("⚙️ مدیریت ربات", callback_data="admin")])
    return InlineKeyboardMarkup(rows)

async def safe_reply(update, text, **kwargs):
    if update.message:
        await update.message.reply_text(text, **kwargs)
    elif update.callback_query:
        await update.callback_query.message.reply_text(text, **kwargs)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⚽ به Football Intelligence خوش آمدی.\n"
        "برای دیدن امکانات از منوی زیر استفاده کن.",
        reply_markup=main_menu(update.effective_user.id)
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg=(
        "📚 راهنمای ربات\n"
        "/today — مسابقات امروز\n"
        "/live — مسابقات زنده\n"
        "/match شناسه — جزئیات و آمار مسابقه\n"
        "/team نام تیم — جستجوی تیم و پنج بازی اخیر\n"
        "/status — وضعیت اتصال سرویس‌ها\n"
    )
    if is_admin(update.effective_user.id):
        msg += "\nدستورات مدیر:\n/admin — منوی مدیریت\n/errors — آخرین خطای ثبت‌شده"
    await update.message.reply_text(msg)

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from .config import FOOTBALL_API_KEY, GEMINI_API_KEY
    await update.message.reply_text(
        "🟢 عملية ربات: فعال\n"
        f"⚽ API-Football: {'کلید تنظیم شده' if FOOTBALL_API_KEY else 'تنظیم نشده'}\n"
        f"🤖 Gemini: {'کلید تنظیم شده' if GEMINI_API_KEY else 'تنظیم نشده'}\n"
        f"🛡 شناسه مدیر: {'تنظیم شده' if ADMIN_ID else 'تنظیم نشده'}"
    )

async def send_fixtures(update, fixtures, title):
    if not fixtures:
        await safe_reply(update, f"{title}\nمسابقه‌ای پیدا نشد.")
        return
    lines=[title]
    for item in fixtures[:15]:
        lines.append(fmt_fixture(item))
    await safe_reply(update, "\n\n".join(lines))

async def today_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await send_fixtures(update, await today_fixtures(), "📅 مسابقات امروز")
    except FootballAPIError as e:
        global LAST_ERROR
        LAST_ERROR=str(e); log.exception("today fixtures failed")
        await safe_reply(update, f"❌ {e}")

async def live_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await send_fixtures(update, await live_fixtures(), "🔴 مسابقات زنده")
    except FootballAPIError as e:
        global LAST_ERROR
        LAST_ERROR=str(e); log.exception("live fixtures failed")
        await safe_reply(update, f"❌ {e}")

async def match_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("فرمت درست: /match 123456")
        return
    await show_match(update, int(context.args[0]))

async def show_match(update, fixture_id):
    global LAST_ERROR
    try:
        items=await fixture_by_id(fixture_id)
        if not items:
            await safe_reply(update,"مسابقه‌ای با این شناسه پیدا نشد.")
            return
        item=items[0]
        stats=await fixture_stats(fixture_id)
        stats_text=fmt_stats(stats)
        await safe_reply(update, fmt_fixture(item)+"\n\n📊 آمار:\n"+stats_text)
        summary=await summarize_match(item,stats_text)
        await safe_reply(update,"🤖 جمع‌بندی آماری:\n"+summary)
    except FootballAPIError as e:
        LAST_ERROR=str(e); log.exception("match lookup failed")
        await safe_reply(update,f"❌ {e}")

async def team_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("فرمت درست: /team نام تیم")
        return
    name=" ".join(context.args)
    global LAST_ERROR
    try:
        teams=await search_team(name)
        if not teams:
            await update.message.reply_text("تیمی پیدا نشد.")
            return
        team=teams[0].get("team",{})
        recent=await team_recent(team.get("id"),5)
        msg=f"🔎 {team.get('name','تیم')} — پنج مسابقه اخیر\n\n"
        if recent:
            msg+="\n\n".join(fmt_fixture(x) for x in recent)
        else:
            msg+="داده‌ای برای مسابقات اخیر موجود نیست."
        await update.message.reply_text(msg)
    except FootballAPIError as e:
        LAST_ERROR=str(e); log.exception("team search failed")
        await update.message.reply_text(f"❌ {e}")

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ دسترسی ندارید.")
        return
    keyboard=InlineKeyboardMarkup([
        [InlineKeyboardButton("📡 بررسی اتصال API فوتبال",callback_data="check_api")],
        [InlineKeyboardButton("📋 آخرین خطا",callback_data="errors")],
        [InlineKeyboardButton("🔄 تازه‌سازی وضعیت",callback_data="admin")]
    ])
    await update.message.reply_text("⚙️ مدیریت ربات\nاز گزینه‌های زیر استفاده کن.",reply_markup=keyboard)

async def errors_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ دسترسی ندارید.")
        return
    await update.message.reply_text("📋 آخرین خطا:\n"+LAST_ERROR)

async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global LAST_ERROR
    q=update.callback_query
    await q.answer()
    if q.data=="help":
        await q.message.reply_text("/today\n/live\n/match شناسه\n/team نام تیم\n/status")
    elif q.data=="today":
        try: await send_fixtures(update,await today_fixtures(),"📅 مسابقات امروز")
        except FootballAPIError as e:
            LAST_ERROR=str(e); await q.message.reply_text(f"❌ {e}")
    elif q.data=="live":
        try: await send_fixtures(update,await live_fixtures(),"🔴 مسابقات زنده")
        except FootballAPIError as e:
            LAST_ERROR=str(e); await q.message.reply_text(f"❌ {e}")
    elif q.data=="team_help":
        await q.message.reply_text("برای جستجو بنویس:\n/team نام تیم\nمثال: /team Arsenal")
    elif q.data in ("admin","check_api","errors"):
        if not is_admin(q.from_user.id):
            await q.message.reply_text("⛔ دسترسی ندارید.")
        elif q.data=="errors":
            await q.message.reply_text("📋 آخرین خطا:\n"+LAST_ERROR)
        elif q.data=="check_api":
            try:
                data=await live_fixtures()
                await q.message.reply_text(f"✅ اتصال API فوتبال برقرار است.\nبازی زنده فعلی: {len(data)}")
            except FootballAPIError as e:
                LAST_ERROR=str(e)
                await q.message.reply_text(f"❌ اتصال برقرار نشد: {e}")
        else:
            await admin_cmd_from_callback(q)

async def admin_cmd_from_callback(q):
    keyboard=InlineKeyboardMarkup([
        [InlineKeyboardButton("📡 بررسی اتصال API فوتبال",callback_data="check_api")],
        [InlineKeyboardButton("📋 آخرین خطا",callback_data="errors")]
    ])
    await q.message.reply_text("⚙️ مدیریت ربات",reply_markup=keyboard)

def main():
    if not BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN در فایل .env تنظیم نشده است.")
    if not ADMIN_ID:
        log.warning("ADMIN_TELEGRAM_ID تنظیم نشده؛ منوی مدیریت غیرفعال است.")
    app=Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("help",help_cmd))
    app.add_handler(CommandHandler("status",status_cmd))
    app.add_handler(CommandHandler("today",today_cmd))
    app.add_handler(CommandHandler("live",live_cmd))
    app.add_handler(CommandHandler("match",match_cmd))
    app.add_handler(CommandHandler("team",team_cmd))
    app.add_handler(CommandHandler("admin",admin_cmd))
    app.add_handler(CommandHandler("errors",errors_cmd))
    app.add_handler(CallbackQueryHandler(callbacks))
    log.info("Telegram bot is starting")
    app.run_polling()

if __name__=="__main__":
    main()
