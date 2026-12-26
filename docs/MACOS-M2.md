# EVS Cue for macOS • M2 developer build

This is a local SwiftUI console for an isolated cue queue. The app launches its own copy of the shared Python engine. A physical Stream Deck XL can operate the same queue. No Pi connection is required.

## Build and launch

Use a Mac with Xcode and Python 3.12. The provisional deployment target is macOS 14. The first run was verified on Apple Silicon with macOS 27.2.1. From the feature/macos checkout, run these commands at the repository root.

```sh
python3.12 -m venv .venv
.venv/bin/python3 -m pip install -r requirements.txt
bash macos/build.sh
open "macos/.build/EVS Cue.app"
```

Open macos/Package.swift in Xcode to edit or compile the Swift target. Use the build script to assemble the runnable bundle with Python sources and runtime paths. The ad hoc signed build depends on the local interpreter and installed dependencies. Keep the environment in place and rebuild after moving the checkout. The build script accepts an absolute PYTHON path and optional EVS_DEPS directory for development. Do not distribute this bundle.

## Operator check

1. Wait for READY. An empty queue shows Queue 0 with no rows.
2. Select RED, GREEN and BLUE. The current cue should be RED, followed by GREEN and BLUE in the same list. The total includes the current cue.
3. Press Return or click NEXT. GREEN becomes current. CLEAR immediately empties the queue.
4. Add YELLOW. In the gear menu, choose Restart Cue Engine and confirm. The window stays open. The new engine should show READY with an empty queue.
5. Closing the window quits the app. Queue contents are volatile. The Mac data directory is ~/Library/Application Support/EVS Cue. The engine reads existing compatible settings on startup.

## NEP monitor and branding

The first seven cues appear in one list with the current cue at the top. Queue includes all entries. Select **Monitor only** or press Shift-Command-M to hide the operator strip. **Show controls** restores it. The XL remains active in both views.

Open **Configuration** with Command-comma and choose **Name & logo**. Save up to 50 characters or save a blank name to restore EVS Cue. **Choose logo** immediately uploads a PNG or JPEG using the Pi image limits (4 megapixels, 4 MiB request including form data). **Restore NEP** removes the custom image. These settings persist locally as config.json and logo.png and do not modify any Pi.

## View cues on an iPad or another computer

1. Open **Configuration**, select the network shared with the other device and turn **Web sharing** on. The switch takes effect immediately, independently of Save configuration. You can also use **Web monitor** in the cue window and choose **Start sharing**.
2. Open the link shown in the cue window, or click **Web monitor** again and scan the QR code. The usual address is `http://MAC-IP:8080/monitor`. If that port is busy, use the actual port displayed in the window.
3. Add a cue from the Mac or XL. The browser displays the first seven cues, total count, title, logo and the viewing device’s local clock. The browser checks the queue every 250 ms. On request failure it hides the cues and retries automatically.
4. Turn **Web sharing** off in Configuration or choose **Web monitor → Stop sharing** to turn off access. Sharing starts off and stops on engine restart or app exit. Enable it again after restarting.

### Automatic address changes and Bonjour

While sharing is enabled, the Mac checks its interfaces every second. If the selected interface changes private IPv4 address, EVS Cue rebinds the web listener and refreshes the numeric link and QR code. Losing that interface hides stale links and shows a waiting message. Sharing resumes on that same interface when it returns. To use a different interface, stop sharing and select it explicitly. Turn sharing off before moving the same adapter or Wi-Fi interface to an untrusted network.

In **Web monitor** or **Configuration → QR code**, choose **IP address** or **Bonjour**. Copy link and the QR code use the selected form. A browser already opened by numeric IP must scan the new code after an address change. For viewers on the same multicast network, prefer `http://evs-cue.local:8080/monitor` when shown. Allow time for cached addresses to expire. If the port changes, reopen the link shown in the app.

EVS Cue publishes an interface-scoped IPv4 alias and an EVS Cue HTTP service with the monitor path via DNS-SD. This does not rename the Mac. If the name is taken, Bonjour is unavailable, or multicast is filtered, use the numeric address. Bonjour discovery is for the read-only monitor only.

Use a trusted production network. Anyone who can reach the selected address can view the monitor without signing in. HTTP is unencrypted. The separate viewer serves only the monitor page, script, logos and display data. It has no queue actions or configuration endpoints. The link stays visible in monitor-only mode while sharing is active.

If the Mac can open the link but another device cannot, check the selected network, routing, local network permissions, wireless client isolation and firewall rules. Do not expose the port to the internet.

## Configuration

Open **Configuration** from the operator strip or press Command-comma. The monitor remains available while you edit. The preview starts on XL. Selecting Mini, Standard / MK.2 or XL edits that model’s key positions independently. The colour list and names are shared. Physical operation in M2 currently supports the XL.

- Click a common colour to add it, or drag a swatch onto a numbered key. **Add button** creates a grey cue. Use the colour well to choose any RGB colour. Keep between 1 and 30 cues.
- Type a name of up to 40 characters. A blank name uses the preset name or the hex colour. **Clear names** restores all defaults.
- The number beside each colour is its key on the selected model. A dash means unassigned. Arrows change dashboard order. Previously placed keys retain their assignments.
- Drag an assigned colour or **Move** onto a key, or click **Move** and choose a destination. Occupied colours swap. Right-click a colour key to unassign it without deleting the cue. The trash button removes the cue across all layouts.
- Choose **Assign Setup**, **Assign NEXT** or **Assign CLEAR**, then select a colour or empty key. A displaced colour moves to the old control position. Control keys cannot overlap.
- **Save configuration** (Command-S) writes all model layouts together. The dashboard and connected XL read the updated state. Existing queued cues retain their names and colours. **Revert** discards the draft. Name and logo controls save separately.

## Connect the Stream Deck XL

Install native HIDAPI (for example with `brew install hidapi`) alongside the Python requirements. Connect one XL and quit Elgato Stream Deck if it owns the device. Select **Connect XL** in the dashboard. The app opens the Cue page and reports **XL connected** after painting the keys. Click that button again to release the device. An unavailable XL leaves the dashboard usable. The app never terminates Elgato.

Add RED in the dashboard. The physical NEXT key should show 1. Press GREEN on the XL, check that GREEN appears below RED and press NEXT. GREEN should become current and the count should return to 1. CLEAR from either surface empties the shared queue. Setup on the deck opens a single Cue return key.

Swift passes the active engine port and credential to a separate XL process over a private pipe. The worker polls the same state and posts authenticated actions in press order. No local bypass or second server is used. On manual engine restart the app requests a new connection if the XL was active. USB hotplug recovery remains deferred. Select Connect XL to retry manually.

## Process and failure behaviour

Swift launches macos.native with a dedicated stdin pipe. Waitress selects an available IPv4 loopback port and sends it and a random per-process credential to Swift over stdout. The allowlist covers GET /api/state, POST /api/action, POST /api/config, POST /api/sharing, POST /api/monitor-title, GET /logo.png and POST or DELETE /api/logo. All require the session header. Writes also use the existing Flask Basic authentication. The Pi worker bypass is disabled. EOF on stdin tells the child to exit.

The console sends commands in order and refreshes state after each write. An uncertain command is never replayed. Check the displayed queue before continuing after an error. On transport failure the dashboard hides stale cues and offers manual recovery. If startup fails, check runtime.txt in the bundle and rebuild with the environment above.

## Regression tests

```sh
.venv/bin/python3 -m unittest discover -s tests
.venv/bin/python3 -m unittest macos.test_poc macos.test_native macos.test_web_monitor
swift test --package-path macos
```

On 2026-12-26 all 37 tests (32 Python and 5 Swift) passed on Mac. The native window also passed operator checks 1–4. The M1 Deck process uses a separate endpoint and cannot operate this queue. The integrated M2 XL passed the mixed dashboard and physical key check above, with CLEAR issued from SwiftUI. Automatic crash recovery, external monitor output and standalone Python packaging remain open. USB reconnection testing is deferred. No hardware power controls are available.
