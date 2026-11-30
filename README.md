# EVS Cue v0.1-rc.8
FIFO colour cue display for broadcast operations on Raspberry Pi.

## Install on a Raspberry Pi

**v0.1-rc.8** is the hardware-test package. On Raspberry Pi OS Desktop (64-bit), copy the versioned ZIP to the Pi and run the commands below. The installer needs internet access for dependencies.

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.1-rc.8.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

Choose a password for `admin` and whether the Pi should boot straight into the HDMI kiosk. The installer starts the services and prints the Webconfig URL. Connect HDMI and the Stream Deck. The monitor shows the first seven cues, and the queue counter includes all pending cues. Set its title and upload a replacement PNG or JPG logo in Webconfig under **Monitor title and logo**.

For upgrades, use **About → Version update** to download a published GitHub release or stage a ZIP. Direct downloads use a repository-scoped read-only token stored on the Pi. Follow the setup and checksum steps in the installation guide. You can also extract the newer ZIP into the same location. The `data/` directory holds the configuration, uploaded logo, and installer-managed password. Back it up before updating. The queue resets on service restart.

[Installation guide in English](docs/INSTALLATION.en.md) · [Installationsguide på svenska](docs/INSTALLATION.md)

## HDMI kiosk

If you skipped kiosk setup during installation, open Terminal in the Raspberry Pi desktop and run:

```bash
cd "$HOME/evs-cue"
bash setup-kiosk.sh
```

This enables desktop auto-login, disables screen blanking, and configures Chromium to open the HDMI monitor full-screen. Reboot when ready. To preview the kiosk in your current desktop session, run `bash kiosk.sh`.

## Stream Deck
The deck opens on **Setup** when the worker starts or the deck connects. Setup shows the NEP logo and the Pi's IPv4 address. **Quit Chromium** at the top-right closes the kiosk and returns to the desktop. To reopen it, run `bash kiosk.sh`. Hold **Restart** or **Shutdown** for three seconds. The key above the control counts down to zero. Release early to cancel. Restart reboots the Pi and Shutdown powers it off. On the Mini, the Restart countdown temporarily replaces the IP display.

Press **Cue** to operate the queue. **NEXT** shows the queue count and **CLEAR** empties the queue. The **Setup** return key defaults to the third key from the end. In Webconfig, select your Stream Deck model, choose **Assign Setup key**, select its position, then save. Use **Assign NEXT key** and **Assign CLEAR key** to place those controls separately. Colours fill the remaining keys in order. Extra colours remain available in Webconfig. **Queue controls** is a touch panel that mirrors the selected deck model and its saved key positions.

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
