#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${BUILD:?}"
stage=$(cat "$BUILD/stage")
out="${1:-$BUILD}"
mkdir -p "$out"
name="EVS-Cue-v1.0-beta.1-macOS-arm64.dmg"
codesign --verify --strict --deep "$stage/EVS Cue.app"
hdiutil create -quiet -volname "EVS Cue 1.0-beta.1" -fs HFS+ -format UDZO -srcfolder "$stage" "$out/$name"
hdiutil verify "$out/$name"
(cd "$out" && shasum -a 256 "$name" > "$name.sha256")
