#!/usr/bin/env bash
set -e
until curl -fsS http://127.0.0.1:8080/api/state >/dev/null; do sleep 2; done
BROWSER="$(command -v chromium || command -v chromium-browser)"
exec "$BROWSER" --kiosk --no-first-run --noerrdialogs http://127.0.0.1:8080/monitor
