# Football Intelligence

نسخه‌ی اولیه‌ی قابل نصب برای پنل فارسی تحلیل فوتبال و ربات تلگرام.

## امکانات فعلی
- پنل وب فارسی و واکنش‌گرا
- ورود مدیر با رمز عبور
- API داخلی برای وضعیت سیستم و مسابقات نمونه
- حالت Demo تا زمان تهیه API فوتبال
- ربات تلگرام با `/start` و `/status`
- SQLite
- اجرای Backend و Bot با systemd
- نصب خودکار روی Ubuntu 22.04

> این نسخه زیرساخت و MVP است؛ تحلیل‌های آماری معتبر و داده زنده پس از اتصال ارائه‌دهنده داده و تکمیل مدل‌ها فعال می‌شوند. داده‌های نمایشی را با داده واقعی اشتباه نگیرید.

## نصب
```bash
git clone YOUR_REPOSITORY_URL football-intelligence
cd football-intelligence
chmod +x install.sh
./install.sh
```

اسکریپت نصب از شما رمز مدیر و در صورت تمایل توکن تلگرام می‌گیرد. کلیدها را داخل GitHub یا چت قرار ندهید.

پس از نصب:
- پنل: `http://SERVER_IP/`
- وضعیت API: `http://SERVER_IP/api/health`

برای دسترسی عمومی، پیش از استفاده واقعی HTTPS و دامنه تنظیم کنید. ورود با HTTP فقط برای تست در شبکه مورد اعتماد است.

## فرمان‌های سرویس
```bash
sudo systemctl status football-panel
sudo systemctl status football-bot
sudo systemctl restart football-panel
sudo systemctl restart football-bot
sudo journalctl -u football-panel -f
sudo journalctl -u football-bot -f
```

## اتصال API فوتبال
در `.env` مقدارهای `FOOTBALL_API_BASE_URL` و `FOOTBALL_API_KEY` را فقط از ارائه‌دهنده‌ای که مجوز استفاده‌اش را دارید وارد کنید. آداپتور نمونه فعلاً داده زنده را واکشی نمی‌کند تا قرارداد API ارائه‌دهنده مشخص شود.

## به‌روزرسانی
پس از commit/push نسخه جدید در GitHub:
```bash
cd ~/football-intelligence
git pull
sudo systemctl restart football-panel football-bot
```
قبل از به‌روزرسانی از فایل `.env` و `data/football.db` نسخه پشتیبان بگیرید.
