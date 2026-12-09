#!/usr/bin/env bash
# Instalación de ValoPlay en un VPS Ubuntu/Debian (Hostinger VPS).
# Uso:  sudo bash deploy/install_vps.sh TU_DOMINIO_O_IP
# Ejecutalo desde la carpeta del proyecto ya subida a /var/www/valoplay.
set -euo pipefail

SERVER_NAME="${1:-_}"
APP_DIR=/var/www/valoplay

apt-get update
apt-get install -y python3 python3-venv python3-pip nginx

cd "$APP_DIR"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

if [ ! -f .env ]; then
  SECRET=$(python3 -c "import secrets; print(secrets.token_hex(32))")
  printf "HOST=127.0.0.1\nPORT=8000\nVALOPLAY_SECRET=%s\n" "$SECRET" > .env
fi

mkdir -p instance
chown -R www-data:www-data "$APP_DIR"

cp deploy/valoplay.service /etc/systemd/system/valoplay.service
sed "s/TU_DOMINIO_O_IP/${SERVER_NAME}/" deploy/nginx.conf > /etc/nginx/sites-available/valoplay
ln -sf /etc/nginx/sites-available/valoplay /etc/nginx/sites-enabled/valoplay
rm -f /etc/nginx/sites-enabled/default

systemctl daemon-reload
systemctl enable --now valoplay
nginx -t && systemctl reload nginx

echo "Listo. Abrí http://${SERVER_NAME}/"
echo "HTTPS (si tenés dominio): apt-get install -y certbot python3-certbot-nginx && certbot --nginx -d ${SERVER_NAME}"
