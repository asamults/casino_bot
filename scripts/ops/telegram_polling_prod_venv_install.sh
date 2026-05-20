#!/usr/bin/env bash
# Install full requirements into the production venv used by systemd Telegram polling.
#
# Default paths match ops/systemd/casino-bot-telegram-polling.service.
# Run on the host as root (sudo).
#
# Usage:
#   sudo ./scripts/ops/telegram_polling_prod_venv_install.sh
#   APP_ROOT=/opt/casino-bot/app SERVICE_USER=casino-bot sudo -E ./scripts/ops/telegram_polling_prod_venv_install.sh

set -Eeuo pipefail

APP_ROOT="${APP_ROOT:-/opt/casino-bot/app}"
SERVICE_USER="${SERVICE_USER:-casino-bot}"
UNIT_NAME="${TELEGRAM_POLLING_UNIT:-casino-bot-telegram-polling.service}"
VENV_PY="${APP_ROOT}/.venv/bin/python"
VENV_PIP="${APP_ROOT}/.venv/bin/pip"

if [[ "$(id -u)" -ne 0 ]]; then
  echo "error: run as root (sudo)" >&2
  exit 2
fi

if [[ ! -x "$VENV_PY" ]]; then
  echo "error: venv python not found: $VENV_PY" >&2
  exit 2
fi

if [[ ! -f "${APP_ROOT}/requirements.txt" ]]; then
  echo "error: ${APP_ROOT}/requirements.txt not found" >&2
  exit 2
fi

echo "== stop ${UNIT_NAME} (avoid restart loop) =="
systemctl stop "$UNIT_NAME" 2>/dev/null || true

echo "== pip install into ${APP_ROOT}/.venv =="
"$VENV_PY" -m pip install --upgrade pip
"$VENV_PIP" install -r "${APP_ROOT}/requirements.txt"
if [[ -f "${APP_ROOT}/pyproject.toml" ]] || [[ -f "${APP_ROOT}/setup.py" ]]; then
  "$VENV_PIP" install -e "${APP_ROOT}"
fi

echo "== ownership =="
chown -R "${SERVICE_USER}:${SERVICE_USER}" "${APP_ROOT}/.venv"

echo "== import check as ${SERVICE_USER} =="
sudo -u "$SERVICE_USER" "$VENV_PY" -c \
  "from telegram.error import InvalidToken; import casino_bot; print('OK')"
sudo -u "$SERVICE_USER" "$VENV_PIP" show python-telegram-bot 2>/dev/null | head -5 || true

echo "== restart ${UNIT_NAME} =="
systemctl daemon-reload
systemctl reset-failed "$UNIT_NAME" 2>/dev/null || true
systemctl start "$UNIT_NAME"
sleep 2
systemctl status "$UNIT_NAME" --no-pager || true
echo
journalctl -u "$UNIT_NAME" -n 30 --no-pager || true
echo
pgrep -af "python -m casino_bot.telegram_bot.polling" || true

echo
echo "If active but exits: check preflight env in /etc/casino-bot/telegram.env"
echo "  TELEGRAM_BOT_ENABLED, TELEGRAM_BOT_TOKEN, TELEGRAM_POLLING_ALLOWED_ENVIRONMENTS, ENVIRONMENT, DATABASE_URL"
