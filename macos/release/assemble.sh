#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${BUILD:?}" "${PYTHON:?}" "${HID_SOURCE:?}"
stage=$(mktemp -d "$BUILD/image.XXXXXXXX")
app="$stage/EVS Cue.app"
res="$app/Contents/Resources"
mkdir -p "$app/Contents/MacOS" "$res" "$BUILD/EVSCue.iconset"
swiftc -parse-as-library -O -D STANDALONE -target arm64-apple-macosx14.0 \
    macos/Sources/EVSCue/*.swift -o "$app/Contents/MacOS/EVSCue"
swift macos/release/Icon.swift "$BUILD/EVSCue.iconset"
iconutil -c icns "$BUILD/EVSCue.iconset" -o "$res/EVSCue.icns"
cp macos/release/Info.plist "$app/Contents/Info.plist"
cp static/nep-logo.svg "$res/"
ditto --noextattr --noqtn "$BUILD/dist/CueWorker" "$res/Runtime"
"$PYTHON" macos/release/notices.py "$res/ThirdPartyNotices.txt" "$HID_SOURCE"
codesign --force --sign - "$app"
codesign --verify --deep --strict "$app"
ln -s /Applications "$stage/Applications"
cp macos/release/ReadMe.txt "$stage/Read Me.txt"
printf '%s\n' "$stage" > "$BUILD/stage"
