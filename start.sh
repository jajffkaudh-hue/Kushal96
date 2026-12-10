#!/usr/bin/env bash
set -e

PORT="${PORT:-10000}"

php -S 0.0.0.0:"$PORT" -t . &
PHP_PID=$!

cleanup() {
  kill "$PHP_PID" 2>/dev/null || true
}
trap cleanup EXIT

while true; do
  python bot.py || true
  sleep 4
done
