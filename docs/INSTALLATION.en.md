# EVS Cue installation guide

[Svenska](INSTALLATION.md) · [English](INSTALLATION.en.md)

This guide covers **v0.1-rc.8** on Raspberry Pi OS Desktop (64-bit). This release candidate is for hardware testing before the final v0.1 release.

## 1. Recommended equipment

- Raspberry Pi 4 or 5, preferably with 4 GB of RAM.
- Official power supply, suitable cooling, and a microSD card of at least 32 GB or an SSD.
- Raspberry Pi OS Desktop, 64-bit.
- HDMI display, ideally 1920 × 1080 at 50 or 60 Hz to suit the video chain.
- USB-connected Elgato Stream Deck with physical display keys. The standard 15-key model is recommended. Verify compatibility with your exact model.
- Wired Ethernet with a DHCP reservation or static IP set according to the network plan.

## 2. Prepare the Raspberry Pi

Install Raspberry Pi OS Desktop (64-bit) with Raspberry Pi Imager and create a regular desktop user. Connect Ethernet, HDMI, and the Stream Deck. The installer needs internet access to download dependencies. If the `unzip` command is missing, install it with `sudo apt update && sudo apt install unzip`.

## 3. Copy the versioned ZIP

Copy `evs-cue-v0.1-rc.8.zip` to the Pi, for example to its **Downloads** folder with a USB drive. The Pi does not need Git or GitHub credentials.

## 4. Install EVS Cue

Open Terminal as the regular desktop user. If the ZIP is in Downloads, run:

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.1-rc.8.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

On the first install, choose and confirm a Webconfig password for `admin`. The installer keeps the existing password on upgrades. It installs Chromium if needed, creates the Python environment, configures Stream Deck USB permissions, and starts both EVS Cue services. It also installs the sudoers rule for `systemctl reboot` and `systemctl poweroff`, which the physical Stream Deck uses.

Choose whether to boot straight into the HDMI kiosk. The installer prints the Webconfig addresses once the app responds. Reconnect the Stream Deck if it was already plugged in. Reboot if necessary for new USB group membership.

To verify the installation, run:

```bash
systemctl status evs-cue evs-streamdeck --no-pager
curl -fsS http://127.0.0.1:8080/api/state
```

## 5. Webconfig and monitor

Replace `PI-IP` with the Raspberry Pi’s IP address.

| Address | Use |
| --- | --- |
| `http://PI-IP:8080/config` | Configure EVS Cue and operate the queue |
| `http://PI-IP:8080/monitor` | Remote browser monitor |
| `http://PI-IP:8080/` | HDMI display |
| `http://PI-IP:8080/api/state` | JSON state |

Open **Webconfig** and sign in as `admin` with the configured password. The screenshots show sample data.

![Webconfig with colour settings, Stream Deck preview, and logo upload](screenshots/webconfig-overview.png)

- **Queue controls** in the sidebar opens a full-width touch panel. Choose the deck model to mirror its key count and saved assignments. **Setup** returns to Webconfig. Select a colour to add a cue to the end of the queue. **NEXT** (skip-forward icon) removes the oldest cue and **CLEAR** (trash icon) empties the queue. HDMI and the browser monitor show the first seven cues, and the counter includes the entire queue.
- **Stream Deck configuration** – select your model. Click a colour preset to append it, or drag it onto a key in the preview. In **Colour order**, reorder the colours, pick a colour, or type a custom name. A blank field uses the default colour name. **Clear Names** restores the defaults. Select **Save configuration** to apply your changes.
- **Monitor title and logo** – change the HDMI and browser monitor heading with **Save title**. Save an empty title to restore **EVS Cue**. Choose a PNG or JPG and select **Upload logo** to replace the NEP logo on the HDMI and browser displays. **Remove logo** restores the default NEP logo.
- **Browser monitor** in the sidebar opens the remote display. **About** shows the version, release date, and publisher.

![Touch panel with the selected Stream Deck model’s key layout](screenshots/webconfig-queue-controls.png)

The physical deck opens on **Setup**. Press **Cue** to open the queue controls. To place the return key, choose your model in Webconfig, select **Assign Setup key**, click a key in the preview, and save. Use **Assign NEXT key** and **Assign CLEAR key** to place the controls independently. Save to apply the new positions.

![Assigning Stream Deck controls on the Cue page](screenshots/webconfig-assign-controls.png)

Setup shows the NEP logo and the Pi’s IPv4 address. Press **Quit Chromium** in the top-right to return to the Pi desktop. On two-row decks, the Shutdown countdown temporarily replaces that key. Hold **Restart** or **Shutdown** for three seconds. The key above counts down, and releasing early cancels. Restart reboots the Pi. Shutdown powers it off.

## 6. HDMI kiosk mode

If you skipped kiosk setup during installation, open Terminal in the Raspberry Pi desktop and run:

```bash
cd "$HOME/evs-cue"
bash setup-kiosk.sh
```

The script enables desktop auto-login, disables screen blanking, and configures Chromium to open the HDMI monitor full-screen. Use a dedicated kiosk account where local policy calls for one. Reboot when ready and verify that the monitor opens without signing in. To open it again from the desktop, run `bash kiosk.sh`. After upgrading, relaunch or reboot the kiosk once to enable the new Stream Deck control.

## 7. Acceptance testing before production

- [ ] Both systemd services are active after a cold boot.
- [ ] HDMI shows the full top bar and seven cue rows at the intended resolution.
- [ ] Three different colour keys produce the expected cues in the correct order.
- [ ] NEXT removes the oldest cue and CLEAR empties the queue.
- [ ] More than seven cues still produce the correct total count and queue order.
- [ ] The remote browser monitor and HDMI show the same queue.
- [ ] Saved colours and an uploaded PNG or JPEG survive a restart.
- [ ] Replacing the PNG updates displays that are already open.
- [ ] The Stream Deck opens on Setup after a cold boot and USB reconnect. Check the IP address and navigation between Setup and Cue.
- [ ] Move the Setup key in Webconfig and save. Verify that its position matches on the physical deck.
- [ ] On a non-production Pi, test the power keys. Release early to cancel, then hold for three seconds to verify restart and shutdown.
- [ ] The kiosk starts automatically after reboot. Press **Quit Chromium** in Stream Deck Setup and verify that the Pi desktop appears.
- [ ] Network interruption and reconnection work as expected.
- [ ] Latency and stability meet your needs under realistic load.

The queue is stored in RAM and resets when the backend restarts. The monitor polls every 250 ms. Complete the acceptance tests before using EVS Cue in production.

## 8. Security and operations

Webconfig and write APIs require HTTP Basic authentication. Sign in as `admin` with the password chosen during installation. Monitor and read APIs are public. The local Stream Deck worker can submit queue actions without a password. HTTP traffic is unencrypted. Use an isolated production VLAN and restrict access to port 8080 with a firewall or ACL.

To view the service logs, run:

```bash
journalctl -u evs-cue -u evs-streamdeck -n 100 --no-pager
journalctl -u evs-streamdeck -f
```

If the Stream Deck is missing, check the USB cable, power, udev rules, and group membership with `id`. If Webconfig is unreachable, check the service, IP address, and port 8080. For HDMI problems, test Chromium in the local desktop session.

## 9. Backup and updates

Back up `$HOME/evs-cue/data/` before each update. It contains the saved colours, Setup key positions, uploaded logo, and the installer-managed password file. Keep the backup private.

Use a maintenance window with an empty queue. In Webconfig, open **About → Version update** and stage the newer ZIP. On the Pi, run the command below with the SHA-256 checksum from your trusted copy of that ZIP. The staged version and checksum are shown in Webconfig for comparison.

```bash
cd "$HOME/evs-cue"
python3 update_package.py TRUSTED_SHA256
```

The local installer applies the update and restarts both services. For a direct installation or a device that cannot stage an update, use the ZIP workflow below.

 Copy the newer versioned ZIP to the Pi and run the same commands from section 4 with the new filename. Extract to the same directory and run `bash install.sh` again. Saved settings and the password stay in `data/`, and existing systemd password overrides stay in effect. Reload the kiosk once the installation finishes.

If you need to roll back, use the previously verified ZIP and restore its matching data backup. Run the installer and repeat acceptance testing.

### Download updates directly from GitHub

Create a [fine-grained GitHub token](https://github.com/settings/personal-access-tokens/new) for resource owner **Sajlor**. Under **Only select repositories**, select **evs-cue** and grant **Contents: Read-only**. On the Pi, as the same user that installed EVS Cue, save the token in the default private token file:

```bash
cd "$HOME/evs-cue"
install -m 600 /dev/null data/github-release-token
nano data/github-release-token
```

In **About → Version update**, choose **Download from GitHub**. Leave the tag blank for the latest published release, or enter the exact tag for a specific release or prerelease. The release must contain an asset named `evs-cue-<tag>.zip`. Webconfig verifies GitHub’s checksum before staging the ZIP. Apply it from the Pi terminal using the command above. Keep backups of `data/` private because they may contain this token.

See also the [README](../README.md).

## Webconfig password

To override the installer-managed password, run `sudo systemctl edit evs-cue` and add:

```ini
[Service]
Environment="EVS_CONFIG_PASSWORD=REPLACE_WITH_STRONG_PASSWORD"
```

Apply the change with:

```bash
sudo systemctl daemon-reload
sudo systemctl restart evs-cue evs-streamdeck
```
