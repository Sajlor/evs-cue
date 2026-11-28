# EVS Cue v0.1
FIFO colour cue display for broadcast operations on Raspberry Pi.

## Install
Use Raspberry Pi OS Desktop (64-bit), with Chromium and curl installed. Clone this private repository using your GitHub credentials, then:
```sh
cd evs-cue
bash install.sh
sudo reboot
```
Connect HDMI and a USB Stream Deck. Open http://localhost:8080/config to configure colours, upload a PNG logo and operate the queue. Remote monitor: http://PI-IP:8080/monitor. The first seven cues are displayed; the counter includes all pending cues. NEXT removes the oldest; CLEAR removes all. Configuration and logo persist; the queue intentionally resets on service restart.

## HDMI kiosk
Run `bash kiosk.sh` from the desktop session. For automatic desktop startup, enable desktop auto-login and create ~/.config/autostart/evs-cue.desktop with:
```ini
[Desktop Entry]
Type=Application
Name=EVS Cue
Exec=/bin/bash /absolute/path/to/evs-cue/kiosk.sh
Terminal=false
```
On desktops that do not honor XDG autostart, use the compositor's autostart configuration instead. Disable screen blanking in Raspberry Pi settings.

## Stream Deck
Physical keys map to configured colours in order. Last two keys are NEXT (with counter) and CLEAR. Remaining configured colours beyond physical capacity are available in webconfig. Replug after installation if necessary. USB device support depends on python-elgato-streamdeck.

## Operations
`sudo systemctl status evs-cue evs-streamdeck`
`journalctl -u evs-streamdeck -f`

The HTTP service has no authentication or TLS: use only on an isolated trusted production network, never expose to the Internet. Anyone with network access can modify or clear the queue. Restrict port 8080 with network ACLs. Polling interval is 250 ms, not frame-accurate.

## Validation
Initial implementation; physical Raspberry Pi, HDMI and Stream Deck acceptance testing required before live production.
