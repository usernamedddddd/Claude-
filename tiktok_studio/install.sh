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
.venv/bin/pip install -q -e '.[llm,voice,film]'

# Blender (bpy) for the blocky film pipeline: needs Python 3.11 and, on Linux, software EGL for Eevee.
if command -v python3.11 >/dev/null; then
  BV=studio_data/blender-venv
  [ -d "$BV" ] || python3.11 -m venv "$BV"
  "$BV/bin/python" -c 'import bpy' 2>/dev/null || "$BV/bin/pip" install -q bpy==5.0.1
  if command -v apt-get >/dev/null; then sudo apt-get install -y -q libegl1 libegl-mesa0 libgl1-mesa-dri; fi
else
  echo "Python 3.11 not found: skipping Blender setup (needed only for 'studio film')." >&2
fi

if [ ! -f .env ]; then
  cp .env.example .env
  key=$(.venv/bin/studio keygen)
  sed -i.bak "s|^STUDIO_SECRET_KEY=.*|STUDIO_SECRET_KEY=$key|" .env && rm -f .env.bak
  echo "Created .env with a new STUDIO_SECRET_KEY. Add API keys there if you have them."
fi

echo "Starting the studio at http://127.0.0.1:8000 (Ctrl+C to stop)."
exec .venv/bin/studio serve
