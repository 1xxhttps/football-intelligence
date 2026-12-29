import os, logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv()
logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⚽ به Football Intelligence خوش آمدید.\n"
        "این نسخه در حالت آزمایشی است و هنوز به API فوتبال متصل نشده.\n"
        "دستور /status برای وضعیت سرویس."
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("وضعیت ربات: فعال\nوضعیت داده فوتبال: حالت آزمایشی")

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        logging.warning("TELEGRAM_BOT_TOKEN is empty; bot will not start.")
        return
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.run_polling()

if __name__ == "__main__":
    main()
