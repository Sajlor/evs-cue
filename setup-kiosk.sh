#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$0")" && pwd -P)"

if [ "$(id -u)" -eq 0 ]; then
    echo "Run as the desktop user. The script will call sudo when needed." >&2
    exit 1
fi
if ! command -v raspi-config >/dev/null; then
    echo "This script requires Raspberry Pi OS Desktop and raspi-config." >&2
    exit 1
fi
if ! command -v chromium >/dev/null && ! command -v chromium-browser >/dev/null; then
    echo "Run bash install.sh to install EVS Cue and Chromium first." >&2
    exit 1
fi

config_home="${XDG_CONFIG_HOME:-$HOME/.config}"
labwc_session="$(pgrep -a -u "$(id -u)" -x labwc || true)"
if [[ -n "$labwc_session" ]]; then
    autostart="$config_home/labwc/autostart"
elif pgrep -u "$(id -u)" -x lxsession >/dev/null; then
    autostart="$config_home/autostart/evs-cue.desktop"
else
    echo "Open Terminal in the Raspberry Pi desktop and run this script there." >&2
    exit 1
fi

sudo raspi-config nonint do_boot_behaviour B4
sudo raspi-config nonint do_blanking 1

mkdir -p -- "$(dirname -- "$autostart")"
temp="$(mktemp "$(dirname -- "$autostart")/.evs-cue.XXXXXX")"
trap 'rm -f -- "$temp"' EXIT
if [[ -n "$labwc_session" ]]; then
    start='# BEGIN EVS Cue kiosk'
    end='# END EVS Cue kiosk'
    if [[ -s "$autostart" ]]; then
        awk -v start="$start" -v end="$end" '
            $0 == start { inside=1; next }
            $0 == end { inside=0; next }
            !inside { print }
        ' "$autostart" > "$temp"
    elif [[ ! "$labwc_session" =~ (^|[[:space:]])(-m|--merge-config)([[:space:]]|$) ]]; then
        # Without config merging, preserve the system desktop startup.
        printf '%s\n' '[ ! -r /etc/xdg/labwc/autostart ] || . /etc/xdg/labwc/autostart' > "$temp"
    fi
    quoted_launcher="$(python3 -c 'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$ROOT/kiosk.sh")"
    printf '%s\n' "$start" "/bin/bash $quoted_launcher &" "$end" >> "$temp"
    /bin/sh -n "$temp"
else
    # Exec uses Desktop Entry quoting rather than shell quoting.
    exec_path="$(python3 -c 'import sys; b=chr(92); s=sys.argv[1].replace("%", "%%"); print("".join(b*4 if ch==b else b*2+ch if ord(ch) in (34,36,96) else ch for ch in s))' "$ROOT/kiosk.sh")"
    if [[ ! -e "$autostart" ]]; then
        cat > "$temp" <<EOF
[Desktop Entry]
Type=Application
Name=EVS Cue
Exec=/bin/bash "$exec_path"
Terminal=false
EOF
    else
        # Keep an existing XDG launcher.
        cp -- "$autostart" "$temp"
    fi
fi
mv -- "$temp" "$autostart"

printf 'Kiosk autostart configured in %s.\n' "$autostart"
echo 'Reboot the Raspberry Pi when ready to verify desktop auto-login and full-screen HDMI output.'
