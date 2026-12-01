#!/usr/bin/env bash
# One-time setup on macOS or Linux, then start the studio: ./install.sh
# Re-running is safe: it skips steps that are already done.
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg
  elif command -v apt-get >/dev/null; then sudo apt-get install -y ffmpeg
  else echo "Install ffmpeg first, then re-run." >&2; exit 1; fi
fi
PY=$(command -v python3 || command -v python)
[ -d .venv ] || "$PY" -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -e '.[llm,voice]'

if [ ! -f .env ]; then
  cp .env.example .env
  key=$(.venv/bin/studio keygen)
  sed -i.bak "s|^STUDIO_SECRET_KEY=.*|STUDIO_SECRET_KEY=$key|" .env && rm -f .env.bak
  echo "Created .env with a new STUDIO_SECRET_KEY. Add API keys there if you have them."
fi

echo "Starting the studio at http://127.0.0.1:8000 (Ctrl+C to stop)."
exec .venv/bin/studio serve
