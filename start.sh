#!/usr/bin/env bash
set -e

PORT="${PORT:-10000}"

# Start PHP server in background on Render's $PORT
php -S 0.0.0.0:"$PORT" -t . &

# Start Python Telegram Bot in foreground
python render_bot/bot.py
