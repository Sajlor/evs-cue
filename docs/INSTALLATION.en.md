# EVS Cue installation guide

[Svenska](INSTALLATION.md) · [English](INSTALLATION.en.md)

This guide covers development version v0.1 on Raspberry Pi in a broadcast environment. The hardware and installer still need on-device acceptance testing.

## 1. Recommended equipment

- Raspberry Pi 4 or 5, preferably with 4 GB of RAM.
- Official power supply, suitable cooling, and a microSD card of at least 32 GB or an SSD.
- Raspberry Pi OS Desktop, 64-bit.
- HDMI display, ideally 1920 × 1080 at 50 or 60 Hz to suit the video chain.
- USB-connected Elgato Stream Deck with physical display keys. The standard 15-key model is recommended. Verify compatibility with your exact model.
- Wired Ethernet with a DHCP reservation or static IP set according to the network plan.

## 2. Prepare the operating system

Install Raspberry Pi OS Desktop with Raspberry Pi Imager. Create a regular desktop account, configure networking, and enable SSH if needed. Use the regular account for day-to-day operation.

In Terminal, run:

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y git curl
command -v chromium || command -v chromium-browser
```

If Chromium is missing, install the package for your OS version, typically `sudo apt install chromium`. Set the HDMI resolution and disable screen blanking in the desktop settings.

## 3. Access the private GitHub repository

Use an SSH key. A read-only deploy key scoped to EVS Cue is preferable on a production device.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/evs-cue -C evs-cue-pi
cat ~/.ssh/evs-cue.pub
```

In the repository, go to **Settings → Deploy keys → Add deploy key** and add the public key. Leave write access disabled and keep the private key on the Pi. On the first connection, verify GitHub’s SSH host key against GitHub’s official documentation.

```bash
GIT_SSH_COMMAND="ssh -i $HOME/.ssh/evs-cue -o IdentitiesOnly=yes" git clone git@github.com:Sajlor/evs-cue.git "$HOME/evs-cue"
cd "$HOME/evs-cue"
git config core.sshCommand "ssh -i $HOME/.ssh/evs-cue -o IdentitiesOnly=yes"
```

## 4. Install EVS Cue

Run as the regular desktop user:

```bash
cd "$HOME/evs-cue"
bash install.sh
sudo reboot
```

The installer sets up a Python environment, dependencies, USB permissions, and the `evs-cue` and `evs-streamdeck` systemd services. It also installs the sudoers rule for the two Stream Deck power commands, `systemctl reboot` and `systemctl poweroff`. Connect the Stream Deck. If it is missing after reboot, unplug and reconnect its USB cable.

To verify the installation, run:

```bash
systemctl status evs-cue evs-streamdeck --no-pager
curl -fsS http://127.0.0.1:8080/api/state
hostname -I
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

![Webconfig with queue controls, colour settings, Stream Deck preview, and logo upload](screenshots/webconfig-overview.png)

- **Queue controls** – select a colour to add a cue to the end of the queue. **NEXT** removes the oldest cue and **CLEAR** empties the queue. HDMI and the browser monitor show the first seven cues, and the counter includes the entire queue.
- **Stream Deck configuration** – select your model. Click a colour preset to append it, or drag it onto a key in the preview. In **Colour order**, reorder the colours, pick a colour, or type a custom name. A blank field uses the default colour name. **Clear Names** restores the defaults. Select **Save configuration** to apply your changes.
- **Monitor logo** – choose a PNG and select **Upload PNG** to replace the NEP logo on the HDMI and browser displays. **Remove logo** restores the default NEP logo.
- **Browser monitor** in the sidebar opens the remote display. **About** shows the version, release date, and publisher.

The physical deck opens on **Setup**. Press **Cue** to open the queue controls. To place the return key, choose your model in Webconfig, select **Assign Setup key**, click a key in the preview, and save. **NEXT** and **CLEAR** stay on the bottom-right keys.

![Assigning the Setup return key on the Stream Deck Cue page](screenshots/webconfig-assign-setup.png)

Setup shows the NEP logo and the Pi’s IPv4 address. Hold **Restart** or **Shutdown** for three seconds. The key above counts down, and releasing early cancels. Restart reboots the Pi. Shutdown powers it off.

## 6. HDMI kiosk mode

Test in a Terminal window in the local graphical session:

```bash
cd "$HOME/evs-cue"
bash kiosk.sh
```

For automatic kiosk startup, enable desktop auto-login if permitted by your local policy. On desktops with XDG autostart, run:

```bash
mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/evs-cue.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=EVS Cue
Exec=/bin/bash $HOME/evs-cue/kiosk.sh
Terminal=false
EOF
```

For labwc or another desktop that uses a different autostart mechanism, configure the compositor’s autostart for your OS version. Reboot and verify that Chromium opens the monitor full-screen. Kiosk autostart is configured separately from `install.sh`.

## 7. Acceptance testing before production

- [ ] Both systemd services are active after a cold boot.
- [ ] HDMI shows the full top bar and seven cue rows at the intended resolution.
- [ ] Three different colour keys produce the expected cues in the correct order.
- [ ] NEXT removes the oldest cue and CLEAR empties the queue.
- [ ] More than seven cues still produce the correct total count and queue order.
- [ ] The remote browser monitor and HDMI show the same queue.
- [ ] Saved colours and an uploaded PNG survive a restart.
- [ ] Replacing the PNG updates displays that are already open.
- [ ] The Stream Deck opens on Setup after a cold boot and USB reconnect. Check the IP address and navigation between Setup and Cue.
- [ ] Move the Setup key in Webconfig and save. Verify that its position matches on the physical deck.
- [ ] On a non-production Pi, test the power keys. Release early to cancel, then hold for three seconds to verify restart and shutdown.
- [ ] The kiosk starts automatically after reboot.
- [ ] Network interruption and reconnection work as expected.
- [ ] Latency and stability meet your needs under realistic load.

The queue is stored in RAM and resets when the backend restarts. The monitor polls every 250 ms. Complete the acceptance tests before using EVS Cue in production.

## 8. Security and operations

Webconfig and write APIs require HTTP Basic authentication. The username is `admin`, and the initial password is supplied separately. Monitor and read APIs are public. The local Stream Deck worker can submit queue actions without a password. HTTP traffic is unencrypted. Use an isolated production VLAN and restrict access to port 8080 with a firewall or ACL.

To view the service logs, run:

```bash
journalctl -u evs-cue -u evs-streamdeck -n 100 --no-pager
journalctl -u evs-streamdeck -f
```

If the Stream Deck is missing, check the USB cable, power, udev rules, and group membership with `id`. If Webconfig is unreachable, check the service, IP address, and port 8080. For HDMI problems, test Chromium in the local desktop session.

## 9. Backup and updates

Back up `data/` separately. It contains the configuration and uploaded logo and is excluded from Git. Record the current commit:

```bash
cd "$HOME/evs-cue"
git rev-parse HEAD
```

Update during a maintenance window with an empty queue. Save the current commit and back up your data first.

```bash
git pull --ff-only
.venv/bin/pip install -r requirements.txt
sudo systemctl restart evs-cue evs-streamdeck
```

Reload the kiosk page after updating. Run `bash install.sh` again when a version changes systemd services, USB rules, or power permissions. Also rerun it when first upgrading to the version with the Setup page. If you need to roll back, restore a previously verified commit and compatible dependencies and data. Restart the services and repeat acceptance testing.

See also the [README](../README.md).

## Webconfig password

Set a new password with `sudo systemctl edit evs-cue` and add:

```ini
[Service]
Environment="EVS_CONFIG_PASSWORD=REPLACE_WITH_STRONG_PASSWORD"
```

Apply the change with:

```bash
sudo systemctl daemon-reload
sudo systemctl restart evs-cue evs-streamdeck
```
