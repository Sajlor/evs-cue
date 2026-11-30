#!/usr/bin/env bash
set -euo pipefail
profile="${XDG_DATA_HOME:-$HOME/.local/share}/evs-cue/chromium"
mkdir -p -- "$profile"
until curl -fsS --max-time 2 http://127.0.0.1:8080/api/state >/dev/null; do sleep 2; done
browser="$(command -v chromium || command -v chromium-browser)"
exec flock -n -E 0 "$profile/.evs-cue-kiosk.lock" "$browser" --user-data-dir="$profile" --kiosk --no-first-run --noerrdialogs http://127.0.0.1:8080/monitor
