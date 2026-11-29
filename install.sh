#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$(pwd -P)"
USER_NAME="$(id -un)"

if [ "$USER_NAME" = root ]; then
    echo "Run as your normal desktop user." >&2
    exit 1
fi
if [[ ! "$USER_NAME" =~ ^[a-z_][a-z0-9_-]*$ ]]; then
    echo "Unsupported account name for the Stream Deck sudoers rule." >&2
    exit 1
fi

PASSWORD_FILE="$ROOT/data/webconfig-password"
# Existing systemd password overrides take precedence.
SERVICE_ENV="$(systemctl show evs-cue.service --property=Environment --value 2>/dev/null || true)"
if [[ ! -s "$PASSWORD_FILE" && ! "$SERVICE_ENV" =~ (^|[[:space:]])\"?EVS_CONFIG_PASSWORD= ]]; then
    while true; do
        if ! IFS= read -rsp 'Choose a Webconfig password for admin: ' password; then
            printf '\nA Webconfig password is required. Run the installer in a terminal.\n' >&2
            exit 1
        fi
        printf '\n'
        IFS= read -rsp 'Confirm the Webconfig password: ' confirm
        printf '\n'
        if [[ -n "${password//[[:space:]]/}" && "$password" == "$confirm" ]]; then
            break
        fi
        echo "Enter matching, non-blank passwords."
    done
    mkdir -p "$ROOT/data"
    password_tmp="$(mktemp "$ROOT/data/.webconfig-password.XXXXXX")"
    printf '%s\n' "$password" > "$password_tmp"
    mv "$password_tmp" "$PASSWORD_FILE"
    unset password confirm
fi
unset SERVICE_ENV

packages=(curl python3-venv libhidapi-libusb0 libhidapi-hidraw0 fonts-dejavu-core)
if ! command -v chromium >/dev/null && ! command -v chromium-browser >/dev/null; then
    packages+=(chromium)
fi
sudo apt-get update
sudo apt-get install -y "${packages[@]}"
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

printf '%s\n' 'SUBSYSTEM=="usb", ATTR{idVendor}=="0fd9", MODE="0660", TAG+="uaccess", GROUP="plugdev"' |
    sudo tee /etc/udev/rules.d/70-evs-streamdeck.rules >/dev/null
sudo usermod -aG plugdev "$USER_NAME"
sudo udevadm control --reload-rules
sudo udevadm trigger

POWER_RULE="$(mktemp)"
trap 'rm -f "$POWER_RULE"' EXIT
printf '%s ALL=(root) NOPASSWD: /usr/bin/systemctl reboot, /usr/bin/systemctl poweroff\n' "$USER_NAME" > "$POWER_RULE"
sudo /usr/sbin/visudo -cf "$POWER_RULE"
sudo install -o root -g root -m 0440 "$POWER_RULE" /etc/sudoers.d/evs-streamdeck-power

for service in evs-cue evs-streamdeck; do
    if [ "$service" = evs-cue ]; then
        CMD="\"$ROOT/.venv/bin/waitress-serve\" --listen=0.0.0.0:8080 app:app"
        POWER_ENV=""
    else
        CMD="\"$ROOT/.venv/bin/python\" \"$ROOT/streamdeck_worker.py\""
        POWER_ENV="Environment=EVS_ENABLE_POWER=1"
    fi
    sudo tee "/etc/systemd/system/$service.service" >/dev/null <<EOF
[Unit]
Description=$service
After=network.target
[Service]
User=$USER_NAME
WorkingDirectory=$ROOT
ExecStart=$CMD
$POWER_ENV
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF
done
sudo systemctl daemon-reload
sudo systemctl enable evs-cue evs-streamdeck
sudo systemctl restart evs-cue evs-streamdeck

AUTOSTART="${XDG_CONFIG_HOME:-$HOME/.config}/autostart/evs-cue.desktop"
if [[ -t 0 && ! -e "$AUTOSTART" ]]; then
    if IFS= read -rp 'Start the HDMI kiosk when this user signs in? [y/N] ' kiosk &&
        [[ "$kiosk" == [yY] || "$kiosk" == [yY][eE][sS] ]]; then
        mkdir -p "$(dirname "$AUTOSTART")"
        cat > "$AUTOSTART" <<EOF
[Desktop Entry]
Type=Application
Name=EVS Cue
Exec=/bin/bash "$ROOT/kiosk.sh"
Terminal=false
EOF
    fi
fi

for attempt in {1..15}; do
    if curl -fsS --max-time 2 http://127.0.0.1:8080/api/state >/dev/null 2>&1; then
        echo "Webconfig (admin): http://localhost:8080/config"
        for address in $(hostname -I); do
            if [[ "$address" == *.* && "$address" != *:* ]]; then
                echo "Webconfig on the network: http://$address:8080/config"
            fi
        done
        echo "Connect the Stream Deck. Reconnect USB or reboot if it has already been plugged in."
        exit 0
    fi
    sleep 1
done
echo "EVS Cue did not respond. Check: journalctl -u evs-cue -n 50 --no-pager" >&2
exit 1
