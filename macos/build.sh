#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
python="${PYTHON:-$PWD/.venv/bin/python3}"
deps="${EVS_DEPS:-}"
PYTHONPATH="$deps" "$python" -s -c 'import flask, waitress, PIL, requests'
out="${1:-$PWD/macos/.build/EVS Cue.app}"
res="$out/Contents/Resources"
mkdir -p "$out/Contents/MacOS" "$res/backend/macos"
swiftc -parse-as-library -target "$(uname -m)-apple-macosx14.0" macos/Sources/EVSCue/*.swift -o "$out/Contents/MacOS/EVSCue"
mkdir -p "$res/backend/static"
cp static/nep-logo.svg "$res/backend/static/"
cp macos/web_monitor.py macos/monitor.html macos/monitor.js "$res/backend/macos/"
cp static/nep-logo.svg "$res/"
cp app.py deck_layout.py github_release.py update_package.py version.json "$res/backend/"
cp macos/native.py macos/poc.py macos/xl.py "$res/backend/macos/"
printf '%s\n%s\n' "$python" "$deps" > "$res/runtime.txt"
cat > "$out/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleName</key><string>EVS Cue</string>
<key>CFBundleExecutable</key><string>EVSCue</string>
<key>CFBundleIdentifier</key><string>se.sajlor.evscue.dev</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.0.0</string>
<key>CFBundleVersion</key><string>2</string>
<key>LSMinimumSystemVersion</key><string>14.0</string>
<key>NSBonjourServices</key><array><string>_http._tcp</string></array>
<key>NSLocalNetworkUsageDescription</key><string>Share the read-only cue monitor with devices on your production network.</string>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
codesign --force --sign - "$out"
