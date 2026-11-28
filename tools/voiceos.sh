#!/bin/sh
# VoiceOS Agent Mode starts this over stdio. The app's PATH is /usr/bin:/bin,
# so this finds the repo venv instead of relying on `python` being installed.
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd) || exit 1
PY="$ROOT/.venv/bin/python"
if [ ! -x "$PY" ]; then
  echo "voicecad: no $PY" >&2
  echo "from the repo: python3 -m venv .venv && .venv/bin/pip install 'mcp>=1.10'" >&2
  exit 1
fi
echo "voicecad supervisor on stdio" >&2
exec "$PY" "$ROOT/supervisor/server.py"
