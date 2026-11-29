# EVS Cue v0.1-rc.1
FIFO colour cue display for broadcast operations on Raspberry Pi.

## Install on a Raspberry Pi

**v0.1-rc.1** is the hardware-test package. On Raspberry Pi OS Desktop (64-bit), copy the versioned ZIP to the Pi and run the commands below. The installer needs internet access for dependencies.

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.1-rc.1.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

Choose a password for `admin` and whether the HDMI kiosk should start at desktop sign-in. The installer starts the services and prints the Webconfig URL. Connect HDMI and the Stream Deck. The monitor shows the first seven cues, and the queue counter includes all pending cues.

For upgrades, extract the newer ZIP into the same location. The `data/` directory holds the configuration, uploaded logo, and installer-managed password. Back it up before updating. The queue resets on service restart.

[Installation guide in English](docs/INSTALLATION.en.md) · [Installationsguide på svenska](docs/INSTALLATION.md)

## HDMI kiosk
Run `bash kiosk.sh` from the desktop session. The installer can create the autostart entry. If you configure it manually, create `~/.config/autostart/evs-cue.desktop` with:
```ini
[Desktop Entry]
Type=Application
Name=EVS Cue
Exec=/bin/bash /absolute/path/to/evs-cue/kiosk.sh
Terminal=false
```
On desktops that do not honor XDG autostart, use the compositor's autostart configuration instead. Disable screen blanking in Raspberry Pi settings.

## Stream Deck
The deck opens on **Setup** when the worker starts or the deck connects. Setup shows the NEP logo and the Pi's IPv4 address. Hold **Restart** or **Shutdown** for three seconds. The key above the control counts down to zero. Release early to cancel. Restart reboots the Pi and Shutdown powers it off. On the Mini, the Restart countdown temporarily replaces the IP display.

Press **Cue** to operate the queue. The last two keys are **NEXT** (with counter) and **CLEAR**. The **Setup** return key defaults to the third key from the end. In Webconfig, select your Stream Deck model, choose **Assign Setup key**, select its position, then save. Colours fill the other keys in order. Extra colours remain available in Webconfig.

After extracting a newer ZIP into the same directory, run `bash install.sh` to update the worker service and install the sudoers rule for its account. The rule permits only `systemctl reboot` and `systemctl poweroff` without a password. Test the power keys on a Pi outside production.

## Operations
`sudo systemctl status evs-cue evs-streamdeck`
`journalctl -u evs-streamdeck -f`

Webconfig and write APIs require HTTP Basic authentication (username `admin`; password chosen during installation). Monitor and read APIs remain public. Local Stream Deck queue actions are exempt. HTTP has no TLS; use only on an isolated trusted production network and restrict port 8080 with ACLs. Polling interval is 250 ms, not frame-accurate.

## Validation
Initial implementation; physical Raspberry Pi, HDMI and Stream Deck acceptance testing required before live production.

## Webconfig authentication / Lösenord
Username / Användarnamn: `admin`. Override the installer-managed password using `sudo systemctl edit evs-cue` and add:
```ini
[Service]
Environment="EVS_CONFIG_PASSWORD=REPLACE_WITH_STRONG_PASSWORD"
```
Then run `sudo systemctl daemon-reload` and `sudo systemctl restart evs-cue evs-streamdeck`. Basic authentication is not encrypted over HTTP. Do not expose the service to untrusted networks. Authentication and local Stream Deck operation require acceptance testing.
