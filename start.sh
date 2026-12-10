#!/usr/bin/env sh
set -e

PORT_NUM="${PORT:-10000}"

# Start Python Telegram bot in background
python /app/bot.py &

# Start PHP built-in server on Render's main PORT for index.php, login.php, admin.php, logout.php
exec php -S "0.0.0.0:${PORT_NUM}" -t /app
