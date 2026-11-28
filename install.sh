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
for service in evs-cue evs-streamdeck; do
 if [ "$service" = evs-cue ]; then CMD="$ROOT/.venv/bin/waitress-serve --listen=0.0.0.0:8080 app:app"; else CMD="$ROOT/.venv/bin/python $ROOT/streamdeck_worker.py"; fi
 sudo tee "/etc/systemd/system/$service.service" >/dev/null <<EOF
[Unit]
Description=$service
After=network.target
[Service]
User=$USER_NAME
WorkingDirectory=$ROOT
ExecStart=$CMD
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF
done
sudo systemctl daemon-reload
sudo systemctl enable --now evs-cue evs-streamdeck
echo "Installed. Reboot or replug Stream Deck. Open http://localhost:8080/config"
