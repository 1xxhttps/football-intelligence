# Football Intelligence — Telegram only

نسخه سبک و فقط ربات تلگرام؛ پنل وب، FastAPI، قالب HTML و Nginx ندارد.

## امکانات
- منوی تلگرام برای مسابقات امروز و زنده
- جستجوی تیم و نمایش پنج مسابقه اخیر
- جزئیات مسابقه با شناسه و آمار موجود از API-Football
- جمع‌بندی آماری فارسی با Gemini (اختیاری)
- منوی مدیر محدود به Telegram ID مشخص‌شده
- بررسی اتصال API و نمایش آخرین خطای ثبت‌شده
- نصب خودکار به‌صورت systemd service روی Ubuntu 22.04

## نصب روی VPS
```bash
unzip football-intelligence-telegram.zip
cd football-intelligence-telegram
chmod +x install.sh
sudo ./install.sh
```
در نصب، توکن BotFather، Telegram ID مدیر، کلید API-Football و در صورت تمایل Gemini را وارد کن.

## دستورات
- `/start`
- `/today`
- `/live`
- `/match 123456`
- `/team Arsenal`
- `/status`
- `/admin` (فقط مدیر)
- `/errors` (فقط مدیر)

## مدیریت سرویس از SSH
```bash
sudo systemctl status football-intelligence
sudo systemctl restart football-intelligence
sudo systemctl stop football-intelligence
sudo systemctl start football-intelligence
sudo journalctl -u football-intelligence -f
```

## نکات
- این نسخه فقط ربات تلگرام است و هیچ وب‌سرور یا پنل وبی نصب نمی‌کند.
- منوی مدیریتی داخل تلگرام برای وضعیت و بررسی اتصال است. توقف/شروع خود سرویس از SSH انجام می‌شود تا دسترسی سیستمی خطرناک از طریق چت تلگرام داده نشود.
- اطلاعات مسابقات و آمار از API-Football می‌آید؛ محدودیت پلن API ممکن است روی نتایج اثر بگذارد.
- Gemini اختیاری است؛ بدون آن آمار خام همچنان نمایش داده می‌شود.
- کلیدها را در GitHub قرار نده؛ فایل `.env` در `.gitignore` است.
- این ابزار برای بررسی آماری ورزشی است و نتیجه قطعی یا توصیه شرط‌بندی ارائه نمی‌کند.
