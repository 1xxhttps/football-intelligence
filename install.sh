#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/football-intelligence"
SERVICE_USER="football"
if [[ $EUID -ne 0 ]]; then
  echo "اجرا: sudo ./install.sh"
  exit 1
fi

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-venv python3-pip
if ! id "$SERVICE_USER" >/dev/null 2>&1; then
  useradd --system --home "$APP_DIR" --shell /usr/sbin/nologin "$SERVICE_USER"
fi
mkdir -p "$APP_DIR"
cp -a . "$APP_DIR/"
mkdir -p "$APP_DIR/data"
if [[ ! -f "$APP_DIR/.env" ]]; then
  echo "تنظیم اولیه ربات تلگرام"
  read -rp "توکن BotFather: " BOT_TOKEN
  read -rp "Telegram ID مدیر (فقط عدد): " ADMIN_ID
  read -rp "API-Football key: " FOOTBALL_KEY
  read -rp "Gemini API key (اختیاری، برای رد شدن Enter): " GEMINI_KEY
  cat > "$APP_DIR/.env" <<EOF
TELEGRAM_BOT_TOKEN=$BOT_TOKEN
ADMIN_TELEGRAM_ID=$ADMIN_ID
FOOTBALL_API_KEY=$FOOTBALL_KEY
GEMINI_API_KEY=$GEMINI_KEY
TIMEZONE=Asia/Tehran
EOF
  chmod 600 "$APP_DIR/.env"
fi
python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install --upgrade pip
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"
chown -R "$SERVICE_USER:$SERVICE_USER" "$APP_DIR"
cat >/etc/systemd/system/football-intelligence.service <<EOF
[Unit]
Description=Football Intelligence Telegram Bot
After=network-online.target
Wants=network-online.target
[Service]
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/.venv/bin/python -m app.bot
Restart=always
RestartSec=8
NoNewPrivileges=true
PrivateTmp=true
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now football-intelligence
echo "نصب شد."
echo "وضعیت: sudo systemctl status football-intelligence"
echo "لاگ: sudo journalctl -u football-intelligence -f"
