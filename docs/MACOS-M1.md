# M1 – macOS feasibility review

Baseline 65d2217. This proposal precedes implementation. SwiftUI, minimum OS and distribution choices remain open.

## Existing boundaries

- app.py loads version.json and EVS_DATA at import. One Flask process owns the RLock-protected 500-entry FIFO. Entries snapshot button values. Restart loses the queue. JSON settings and logo persist. Use one threaded Waitress instance, never multiple independent queue workers.
- GET /api/state feeds the monitor and worker. POST /api/action validates add/index, next and clear. The existing loopback worker exception requires JSON, X-EVS-Local set to streamdeck and no Origin. Other writes and /config require Basic auth. Local processes remain trusted. Bind only to IPv4 loopback for M1.
- deck_layout.cue_keys maps model-specific colour slots and controls. The separate setup_page and streamdeck_worker.DeckPage carry Pi power bindings, hold logic and Chromium exit. The worker polls state, paints changed keys via Pillow and dispatches ordered HTTP requests. Its Linux fonts, IP discovery and systemctl calls are unsuitable for Mac.
- Keep install.sh, systemd, sudoers, udev, kiosk_session.py, Chromium autostart and update_package.py installation on Pi. Exclude release staging from the Mac service. Do not run Pi setup or import the Pi worker. Leave Pi production sources intact.

## Dependencies and risks

Use requirements.txt unchanged. Apple Silicon trial on macOS 27.2.1, Python 3.12.16 resolved Flask 3.1.3, Waitress 3.0.2, Pillow 12.3.0, requests 2.34.2 and streamdeck 0.10.0. The latter uses ctypes to load libhidapi.dylib. Installing the Python hidapi wheel alone did not satisfy DeviceManager. Verify native architecture, device ownership and reconnection before choosing a shipping transport. Test with Elgato software closed and running. Never take over a busy device automatically.

## Proposed process model

1. M1 uses an isolated Python entry point and per-user data. A separate foreground Deck adapter consumes the existing state and layout, with a Mac-only Setup page. Allow only cue operations. No OS power controls, privilege grants or forwarding, including future Remote Mode.
2. M2–M4 proposal: SwiftUI supervises one packaged engine child. Keep monitor and Deck clients outside its lifetime. Send Restart Cue Engine to the supervisor through local IPC after a three-second Deck hold or Setup confirmation. Show RESTARTING, discard pending commands, restart only the child, reload settings, verify empty FIFO and reconnect clients before READY. Log failures, use bounded backoff and show ENGINE FAULT with stale cues suppressed. Three failed attempts is a proposal. Never retry an ambiguous cue write.
3. M5 remote clients should use a typed queue-only command list, never a generic proxy. Resolve credential storage, authenticated transport, port conflicts and signing before distribution.

## Exit criteria

Exercise real loopback HTTP and simulated key input, then confirm physical Mini, Standard and XL rendering, press order, unplug/replug and contention. Compare the original suite with baseline and run on Pi before merging. A simulated deck cannot establish USB compatibility.

## Developer trial – 2026-12-20

From the repository root with Python 3.12 and a matching native HIDAPI library (for example via Homebrew), use a separate environment.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python -m unittest macos.test_poc
python -m macos.poc probe
python -m macos.poc server
```

Open http://127.0.0.1:8080/monitor. In a second terminal activate the same environment, close Elgato software and run `python -m macos.poc deck` with exactly one supported device attached. Press Cue, two colours, NEXT, then CLEAR. Check the first cue disappears before the queue empties. Setup returns to the single Cue key. Stop both processes with Ctrl-C. Relaunch the worker after disconnect. Stop if port 8080 is occupied. No Webconfig, automatic recovery, packaging or engine restart controls in this trial. Use Pillow 12.3.0 as tested for sized default fonts and streamdeck 0.10.0 for the image helpers.

**Results on arm64:** 24 existing tests passed and the separate M1 integration test passed with real Waitress HTTP, simulated press/release callbacks and native image encoding for Mini, Original and XL. The test checks queue order and rejects hardware power actions. Socket tests required permission to bind locally. A workspace build of HIDAPI 0.15.0 loaded via DYLD_FALLBACK_LIBRARY_PATH enabled enumeration, which reported zero devices. No hardware writes or physical Pi checks were performed. Physical Deck tests and Pi regression remain open.
