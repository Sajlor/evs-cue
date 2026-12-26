# EVS Cue v1.0-beta.1 for macOS

Internal test build for Apple Silicon Macs running macOS 14 or later. Python, HIDAPI and the cue engine ship inside the app. No Homebrew, Python installation or Raspberry Pi is needed.

## Install on a second Mac

1. Transfer EVS-Cue-v1.0-beta.1-macOS-arm64.dmg and its .sha256 file together. In their folder, run `shasum -a 256 -c EVS-Cue-v1.0-beta.1-macOS-arm64.dmg.sha256`. Expect OK.
2. Open the DMG, drag EVS Cue to Applications and eject the disk image. Keep an existing production installation separate.
3. Quit Elgato Stream Deck, connect the XL and open EVS Cue from Applications. This build has an ad hoc signature and no Apple notarization. If macOS blocks launch, record the exact message and macOS version. Leave security protections enabled.

## Acceptance checks

- Confirm About shows v1.0-beta.1. Start without development tools and select Connect XL. Add RED in the app, press GREEN and NEXT on the XL and confirm GREEN remains with a count of one. CLEAR should empty both displays.
- Save a custom label, colour and blank key. Restart Cue Engine and verify the XL reconnects, settings survive and the queue is empty. Press the blank key and check that the count stays at zero.
- On a trusted network enable Web sharing. Check live cues from a second device using the IP and Bonjour QR codes. Change the selected interface's IP and check the link and QR refresh. Turn sharing off and verify the monitor stops responding.
- Quit and reopen the app. Check configuration persistence and XL access. Record Mac model, OS version, any permission prompts and failures. Avoid live production use until testing is complete.

## Build from source

Use Apple Silicon, Xcode tools and uv from the repository root. Start with a fresh build directory. The M2 developer build uses a different launch path.

```bash
set -e
uv python install 3.12.16
uv venv --managed-python --python 3.12.16 .venv-beta
export PYTHON="$PWD/.venv-beta/bin/python" BUILD="$PWD/macos/.build/beta.1"
uv pip install --python "$PYTHON" -r macos/release/requirements.txt
mkdir -p "$BUILD"
curl -fL https://codeload.github.com/libusb/hidapi/tar.gz/refs/tags/hidapi-0.15.0 -o "$BUILD/hid.tar.gz"
echo "5d84dec684c27b97b921d2f3b73218cb773cf4ea915caee317ac8fc73cef8136  $BUILD/hid.tar.gz" | shasum -a 256 -c -
tar -xzf "$BUILD/hid.tar.gz" -C "$BUILD"
export HID_SOURCE="$BUILD/hidapi-hidapi-0.15.0"
bash macos/release/freeze.sh
bash macos/release/assemble.sh
app="$(cat "$BUILD/stage")/EVS Cue.app"
"$PYTHON" macos/release/audit.py "$app"
"$PYTHON" macos/release/smoke.py "$app"
bash macos/release/image.sh
```

The DMG and checksum are written to the build directory. Mount the DMG, copy the app elsewhere and repeat the smoke test against that copy before handoff.
