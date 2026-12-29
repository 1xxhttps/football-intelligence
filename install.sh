#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/football-intelligence"
SERVICE_USER="football"
CURRENT_USER="${SUDO_USER:-$USER}"

if [[ $EUID -ne 0 ]]; then
  echo "لطفاً با sudo اجرا کنید: sudo ./install.sh"
  exit 1
fi

echo "== Football Intelligence installer =="
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-venv python3-pip nginx git openssl

if ! id "$SERVICE_USER" >/dev/null 2>&1; then
  useradd --system --home "$APP_DIR" --shell /usr/sbin/nologin "$SERVICE_USER"
fi

mkdir -p "$APP_DIR"
cp -a . "$APP_DIR/"
mkdir -p "$APP_DIR/data"
chown -R "$SERVICE_USER:$SERVICE_USER" "$APP_DIR"

if [[ ! -f "$APP_DIR/.env" ]]; then
  SECRET="$(openssl rand -hex 32)"
  read -rp "نام کاربری مدیر [admin]: " ADMIN_USER
  ADMIN_USER="${ADMIN_USER:-admin}"
  read -rsp "رمز عبور قوی مدیر (حداقل 12 کاراکتر): " ADMIN_PASS; echo
  if [[ ${#ADMIN_PASS} -lt 12 ]]; then echo "رمز باید حداقل 12 کاراکتر باشد."; exit 1; fi
  read -rp "توکن تلگرام (اختیاری؛ فعلاً خالی بگذارید): " BOT_TOKEN
  cat > "$APP_DIR/.env" <<EOF
APP_ENV=production
APP_SECRET=$SECRET
ADMIN_USERNAME=$ADMIN_USER
ADMIN_PASSWORD=$ADMIN_PASS
TELEGRAM_BOT_TOKEN=$BOT_TOKEN
FOOTBALL_API_BASE_URL=
FOOTBALL_API_KEY=
DATABASE_PATH=$APP_DIR/data/football.db
EOF
  chmod 600 "$APP_DIR/.env"
  chown "$SERVICE_USER:$SERVICE_USER" "$APP_DIR/.env"
fi

python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install --upgrade pip
"$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt"
chown -R "$SERVICE_USER:$SERVICE_USER" "$APP_DIR"

cat >/etc/systemd/system/football-panel.service <<EOF
[Unit]
Description=Football Intelligence Web Panel
After=network.target
[Service]
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
[Install]
WantedBy=multi-user.target
EOF

cat >/etc/systemd/system/football-bot.service <<EOF
[Unit]
Description=Football Intelligence Telegram Bot
After=network.target
[Service]
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/python -m app.bot
Restart=always
RestartSec=10
NoNewPrivileges=true
PrivateTmp=true
[Install]
WantedBy=multi-user.target
EOF

cat >/etc/nginx/sites-available/football-intelligence <<'EOF'
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;
    client_max_body_size 1m;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF
ln -sf /etc/nginx/sites-available/football-intelligence /etc/nginx/sites-enabled/football-intelligence
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl daemon-reload
systemctl enable --now football-panel
systemctl enable football-bot
systemctl restart nginx

echo
echo "نصب پنل تمام شد."
echo "آدرس تست: http://$(hostname -I | awk '{print $1}')/"
echo "وضعیت: systemctl status football-panel"
echo "برای ربات: توکن را در $APP_DIR/.env وارد کنید، سپس:"
echo "sudo systemctl enable --now football-bot"
echo "توجه: پیش از استفاده عمومی، دامنه و HTTPS و محدودیت دسترسی را تنظیم کنید."
