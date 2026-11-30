#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$0")" && pwd -P)"
profile="${XDG_DATA_HOME:-$HOME/.local/share}/evs-cue/chromium"
mkdir -p -- "$profile"
until curl -fsS --max-time 2 http://127.0.0.1:8080/api/state >/dev/null; do sleep 2; done
browser="$(command -v chromium || command -v chromium-browser)"
exec python3 "$ROOT/kiosk_session.py" "$browser" --user-data-dir="$profile" --kiosk --no-first-run --noerrdialogs http://127.0.0.1:8080/monitor
