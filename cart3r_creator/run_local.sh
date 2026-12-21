#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[ -f .env ] || cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data
echo "Starting web on :8000 ..."
uvicorn app.main:app --host 127.0.0.1 --port 8000 &
WEB_PID=$!
sleep 1
echo "Starting Discord bot ..."
python -m app.bot_discord &
BOT_PID=$!
trap 'kill $WEB_PID $BOT_PID 2>/dev/null' EXIT
wait
