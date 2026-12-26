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

1. Wait for READY. The empty queue shows Standby.
2. Select RED, GREEN and BLUE. The current cue should be RED, with GREEN and BLUE under UP NEXT. The total includes the current cue.
3. Press Return or click NEXT. GREEN becomes current. CLEAR immediately empties the queue.
4. Add YELLOW. In the gear menu, choose Restart Cue Engine and confirm. The window stays open. The new engine should show READY with an empty queue.
5. Closing the window quits the app. Queue contents are volatile. The Mac data directory is ~/Library/Application Support/EVS Cue. The engine reads existing compatible settings on startup. A native settings editor is pending.

## Connect the Stream Deck XL

Install native HIDAPI (for example with `brew install hidapi`) alongside the Python requirements. Connect one XL and quit Elgato Stream Deck if it owns the device. Select **Connect XL** in the dashboard. The app opens the Cue page and reports **XL connected** after painting the keys. Click that button again to release the device. An unavailable XL leaves the dashboard usable. The app never terminates Elgato.

Add RED in the dashboard. The physical NEXT key should show 1. Press GREEN on the XL, check that GREEN appears under UP NEXT and press NEXT. GREEN should become current and the count should return to 1. CLEAR from either surface empties the shared queue. Setup on the deck opens a single Cue return key.

Swift passes the active engine port and credential to a separate XL process over a private pipe. The worker polls the same state and posts authenticated actions in press order. No local bypass or second server is used. On manual engine restart the app requests a new connection if the XL was active. USB hotplug recovery remains deferred. Select Connect XL to retry manually.

## Process and failure behaviour

Swift launches macos.native with a dedicated stdin pipe. Waitress selects an available IPv4 loopback port and sends it and a random per-process credential to Swift over stdout. Only GET /api/state and POST /api/action are exposed. Both require the session header. Writes also use the existing Flask Basic authentication. The Pi worker bypass is disabled. EOF on stdin tells the child to exit.

The console sends commands in order and refreshes state after each write. An uncertain command is never replayed. Check the displayed queue before continuing after an error. On transport failure the dashboard hides stale cues and offers manual recovery. If startup fails, check runtime.txt in the bundle and rebuild with the environment above.

## Regression tests

```sh
.venv/bin/python3 -m unittest discover -s tests
.venv/bin/python3 -m unittest macos.test_poc macos.test_native
```

On 2026-12-26 all 27 tests passed on Mac. The native window also passed operator checks 1–4. The M1 Deck process uses a separate endpoint and cannot operate this queue. The integrated M2 XL passed the mixed dashboard and physical key check above, with CLEAR issued from SwiftUI. Automatic crash recovery, external monitor output and standalone Python packaging remain open. USB reconnection testing is deferred. No hardware power controls are available.
