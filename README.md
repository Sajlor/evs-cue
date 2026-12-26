# EVS Cue v0.9
FIFO colour cue display for broadcast operations on Raspberry Pi.

## macOS development

[Standalone macOS beta](docs/MACOS-BETA.md) · [Build and test the M2 SwiftUI app](docs/MACOS-M2.md) · [macOS roadmap](docs/MACOS-ROADMAP.md)

## Install on a Raspberry Pi

[Raspberry Pi roadmap](docs/RASPBERRY-PI-ROADMAP.md)

**v0.9** is the release package for Raspberry Pi OS Desktop (64-bit). Download `evs-cue-v0.9.zip` from the [v0.9 GitHub release](https://github.com/Sajlor/evs-cue/releases/tag/v0.9). The Pi needs internet access during installation.

1. Copy the ZIP to the Pi’s **Downloads** folder with File Manager.
2. Open the ZIP in Archive Manager and extract it to **Home**. The archive creates `Home/evs-cue`.
3. Open **Home → evs-cue**, double-click `install.sh`, and choose **Execute in Terminal**. Answer the installer’s prompts to set the Webconfig password and optionally enable HDMI kiosk boot.
4. Open `http://localhost:8080/config` in Chromium on the Pi and sign in as `admin`.

For upgrades from the desktop, extract the new ZIP into the same **Home** folder and launch the installer again. Keep a backup of `data/` with your settings, uploaded logo, and password. The queue resets on service restart. To stage a published release from Webconfig, use **About → Version update**. A public release needs no GitHub token.

**Raspberry Pi installation guides** · [English](docs/RASPBERRY-PI-INSTALLATION.en.md) · [Svenska](docs/RASPBERRY-PI-INSTALLATION.md) · [Deutsch](docs/RASPBERRY-PI-INSTALLATION.de.md)

## HDMI kiosk

If you skipped kiosk setup during installation, open **Home → evs-cue** in File Manager. Double-click `setup-kiosk.sh` and choose **Execute in Terminal**.

This enables desktop auto-login, disables screen blanking, and configures Chromium to open the HDMI monitor full-screen. Reboot when ready. To open the kiosk in the current desktop session, double-click `kiosk.sh` and choose **Execute in Terminal**.

## Stream Deck
The deck opens on **Setup** when the worker starts or the deck connects. Setup shows the NEP logo and the Pi's IPv4 address. **Quit Chromium** at the top-right closes the kiosk and returns to the desktop. To reopen it, run `bash kiosk.sh`. Hold **Restart** or **Shutdown** for three seconds. The key above the control counts down to zero. Release early to cancel. Restart reboots the Pi and Shutdown powers it off. On the Mini, the Restart countdown temporarily replaces the IP display.

Press **Cue** to operate the queue. **NEXT** shows the queue count and **CLEAR** empties the queue. The **Setup** return key defaults to the third key from the end. In Webconfig, select your Stream Deck model, choose **Assign Setup key**, select its position, then save. Use **Assign NEXT key** and **Assign CLEAR key** to place those controls separately. Drag colours onto exact keys in the selected model’s preview. Saved layouts can leave gaps. Extra colours remain available in Webconfig. **Queue controls** is a touch panel that mirrors the selected deck model and its saved key positions.

Reopen `install.sh` from File Manager after extracting a newer ZIP into the same folder. This updates the worker service and installs its sudoers rule. The rule permits only `systemctl reboot` and `systemctl poweroff` without a password. Test the power keys on a Pi outside production.

## Operations
`sudo systemctl status evs-cue evs-streamdeck`
`journalctl -u evs-streamdeck -f`

Webconfig and write APIs require HTTP Basic authentication (username `admin`; password chosen during installation). Monitor and read APIs remain public. Local Stream Deck queue actions are exempt. HTTP has no TLS; use only on an isolated trusted production network and restrict port 8080 with ACLs. Polling interval is 250 ms, not frame-accurate.

## Validation
Run the physical Raspberry Pi, HDMI, and Stream Deck acceptance checks in the installation guide before production use.

## Webconfig authentication / Lösenord
Username / Användarnamn: `admin`. Override the installer-managed password using `sudo systemctl edit evs-cue` and add:
```ini
[Service]
Environment="EVS_CONFIG_PASSWORD=REPLACE_WITH_STRONG_PASSWORD"
```
Then run `sudo systemctl daemon-reload` and `sudo systemctl restart evs-cue evs-streamdeck`. Basic authentication is not encrypted over HTTP. Do not expose the service to untrusted networks. Authentication and local Stream Deck operation require acceptance testing.
