# EVS Cue installation guide for Raspberry Pi

[Svenska](RASPBERRY-PI-INSTALLATION.md) · [English](RASPBERRY-PI-INSTALLATION.en.md) · [Deutsch](RASPBERRY-PI-INSTALLATION.de.md)

This guide covers **v0.9** on Raspberry Pi OS Desktop (64-bit). Run the acceptance checklist on the target hardware before production use.

## 1. Recommended equipment

- Raspberry Pi 4 or 5, preferably with 4 GB of RAM.
- Official power supply, suitable cooling, and a microSD card of at least 32 GB or an SSD.
- Raspberry Pi OS Desktop, 64-bit.
- HDMI display, ideally 1920 × 1080 at 50 or 60 Hz to suit the video chain.
- USB-connected Elgato Stream Deck with physical display keys. The standard 15-key model is recommended. Verify compatibility with your exact model.
- Wired Ethernet with a DHCP reservation or static IP set according to the network plan.

## 2. Prepare the Raspberry Pi desktop

In Raspberry Pi Imager, select your Pi model, **Raspberry Pi OS (64-bit)** with the desktop, and the Pi’s microSD card or SSD. If Raspberry Pi OS Desktop is already installed, skip imaging. Boot the Pi and sign in to the desktop with the account that will run EVS Cue. Connect HDMI, the Stream Deck, and Ethernet or Wi-Fi. The installer needs internet access to download dependencies.

## 3. Copy and extract the ZIP in File Manager

1. Download `evs-cue-v0.9.zip` from the [v0.9 GitHub release](https://github.com/Sajlor/evs-cue/releases/tag/v0.9) and copy it to a USB drive on your computer. Plug the drive into the Pi.
2. On the Pi, open **File Manager** from the taskbar. Select the USB drive in the sidebar, right-click the ZIP, and choose **Copy**. Open **Downloads** and choose **Paste**.
3. Double-click the ZIP in **Downloads** to open it in **Archive Manager**. Choose **Extract**, select your own **Home** folder as the destination, and extract all files. If offered an option to create an extra folder named after the ZIP, leave it off. The archive already contains its own `evs-cue` folder.
4. In File Manager, open **Home → evs-cue**. You should see `install.sh`, `kiosk.sh`, and `setup-kiosk.sh` directly in that folder. Keep it there so the start-up settings point to a permanent location.

The Pi does not need Git or GitHub credentials to install from the copied ZIP.

## 4. Run the installer from the desktop

1. Double-click `install.sh` in **Home → evs-cue** and choose **Execute in Terminal** when asked. The installer opens its own window. You only need to answer the prompts.
2. Choose and confirm the Webconfig password for `admin`. If the Pi asks for your desktop account password to approve installation, enter that password. Password characters are hidden as you type.
3. Answer **y** and press **Enter** if the Pi should boot straight into the HDMI kiosk. This enables desktop auto-login and disables screen blanking. Otherwise accept **No**.
4. After installation, open Chromium and go to `http://localhost:8080/config` on the Pi. Sign in as `admin` with the Webconfig password you just chose. Open **About** and check that the version matches the package.
5. If you enabled the kiosk, use the desktop menu’s power options to **Reboot**. Check that the HDMI display opens full-screen and the Stream Deck opens on **Setup**. The Pi’s IP address is shown on that page. If the deck was plugged in during installation and is missing, unplug it and reconnect it.

The installer sets up Chromium if needed, the Python environment, Stream Deck USB access, and the two EVS Cue services. It also grants the desktop account permission to run the two power commands used by the Stream Deck.

If double-click opens a text editor, close it. In File Manager, right-click `install.sh`, open **Properties → Permissions**, and make sure **Execute** allows the owner to run it. On versions of File Manager that run executable files without asking, turn off that option in **Edit → Preferences** so you can select **Execute in Terminal**.

<details>
<summary>Terminal alternative</summary>

With the ZIP in Downloads, run:

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.9.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

</details>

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
- **Stream Deck configuration** – select your model. Click a colour preset to add it, or drop it directly onto the key you want in the preview. Empty keys stay empty. Drag one assigned colour onto another to swap them. In **Colour order**, reorder the colours, pick a colour, or type a custom name. A blank field uses the default colour name. **Clear Names** restores the defaults. Select **Save configuration** to apply your changes.
- **Monitor title and logo** – change the HDMI and browser monitor heading with **Save title**. Save an empty title to restore **EVS Cue**. Choose a PNG or JPG and select **Upload logo** to replace the NEP logo on the HDMI and browser displays. **Remove logo** restores the default NEP logo.
- **Browser monitor** in the sidebar opens the remote display. **About** shows the version, release date, and publisher.

![Touch panel with the selected Stream Deck model’s key layout](screenshots/webconfig-queue-controls.png)

The physical deck opens on **Setup**. Press **Cue** to open the queue controls. To place the return key, choose your model in Webconfig, select **Assign Setup key**, click a key in the preview, and save. Use **Assign NEXT key** and **Assign CLEAR key** to place the controls independently. Save to apply the new positions.

![Assigning Stream Deck controls on the Cue page](screenshots/webconfig-assign-controls.png)

Setup shows the NEP logo and the Pi’s IPv4 address. Press **Quit Chromium** in the top-right to return to the Pi desktop. On two-row decks, the Shutdown countdown temporarily replaces that key. Hold **Restart** or **Shutdown** for three seconds. The key above counts down, and releasing early cancels. Restart reboots the Pi. Shutdown powers it off.

## 6. HDMI kiosk mode

If you skipped kiosk setup during installation, open **Home → evs-cue** in File Manager. Double-click `setup-kiosk.sh` and choose **Execute in Terminal**. The script enables desktop auto-login, disables screen blanking, and sets Chromium to open the HDMI monitor full-screen. Use the desktop power menu to reboot and verify it starts without a manual sign-in.

To start the kiosk in the current desktop session, double-click `kiosk.sh` in the same folder and choose **Execute in Terminal**. You can return to the desktop using **Quit Chromium** on the Stream Deck’s **Setup** page. After upgrading, reopen or reboot the kiosk once to enable that key.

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

Use a maintenance window with an empty queue.

### Update from the desktop

Copy the new ZIP to Downloads and repeat sections 3 and 4. Extract into **Home** again so the archive merges its `evs-cue` folder with the existing one. Allow matching application files to be replaced, keep the existing `data` folder, and launch the extracted `install.sh` from File Manager. Saved settings and the password stay in `data/`, and existing systemd password overrides stay in effect. Reload the kiosk once the installation finishes.

### Apply a ZIP staged in Webconfig

In Webconfig, open **About → Version update** and stage the newer ZIP. On the Pi, run the command below with the SHA-256 checksum from your trusted copy of that ZIP. The staged version and checksum are shown in Webconfig for comparison.

```bash
cd "$HOME/evs-cue"
python3 update_package.py TRUSTED_SHA256
```

The local installer applies the update and restarts both services.

If you need to roll back, use the previously verified ZIP and restore its matching data backup. Run the installer and repeat acceptance testing.

### Download updates directly from GitHub

Published releases from a public repository can be downloaded without a token. For a private repository, create a [fine-grained GitHub token](https://github.com/settings/personal-access-tokens/new) for resource owner **Sajlor**. Under **Only select repositories**, select **evs-cue** and grant **Contents: Read-only**. On the Pi, as the same user that installed EVS Cue, save the token in the default private token file:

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
