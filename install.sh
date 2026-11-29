#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$(pwd)"
USER_NAME="$(id -un)"
if [ "$USER_NAME" = root ]; then echo "Run as normal desktop user"; exit 1; fi
sudo apt-get update
sudo apt-get install -y python3-venv libhidapi-libusb0 libhidapi-hidraw0 fonts-dejavu-core
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="0fd9", MODE="0660", TAG+="uaccess", GROUP="plugdev"' | sudo tee /etc/udev/rules.d/70-evs-streamdeck.rules
sudo usermod -aG plugdev "$USER_NAME"
sudo udevadm control --reload-rules
sudo udevadm trigger

# Permit only the two power commands used by the local Stream Deck worker.
if [[ ! "$USER_NAME" =~ ^[a-z_][a-z0-9_-]*$ ]]; then
    echo "Unsupported account name for the Stream Deck sudoers rule" >&2
    exit 1
fi
POWER_RULE="$(mktemp)"
trap 'rm -f "$POWER_RULE"' EXIT
printf '%s ALL=(root) NOPASSWD: /usr/bin/systemctl reboot, /usr/bin/systemctl poweroff\n' "$USER_NAME" > "$POWER_RULE"
sudo /usr/sbin/visudo -cf "$POWER_RULE"
sudo install -o root -g root -m 0440 "$POWER_RULE" /etc/sudoers.d/evs-streamdeck-power

for service in evs-cue evs-streamdeck; do
 if [ "$service" = evs-cue ]; then
    CMD="$ROOT/.venv/bin/waitress-serve --listen=0.0.0.0:8080 app:app"
    POWER_ENV=""
 else
    CMD="$ROOT/.venv/bin/python $ROOT/streamdeck_worker.py"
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
echo "Installed. Reboot or replug Stream Deck. Open http://localhost:8080/config"
