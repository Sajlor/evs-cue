#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${BUILD:?Set an absolute build directory}" "${PYTHON:?Set the build interpreter}" "${HID_SOURCE:?Set the HIDAPI 0.15.0 source directory}"
export MACOSX_DEPLOYMENT_TARGET=14.0
export PYINSTALLER_CONFIG_DIR="$BUILD/cache"
mkdir -p "$BUILD"
clang -arch arm64 -mmacosx-version-min=14.0 -O2 -dynamiclib -I"$HID_SOURCE/hidapi" "$HID_SOURCE/mac/hid.c" \
    -framework IOKit -framework CoreFoundation -install_name @rpath/libhidapi.dylib -o "$BUILD/libhidapi.dylib"
printf '{"version":"v1.0-beta.1","date":"2026-12-26","display_date":"26 December 2026"}\n' > "$BUILD/version.json"
"$PYTHON" -m PyInstaller --noconfirm --onedir --name CueWorker --target-arch arm64 \
    --paths "$PWD" --specpath "$BUILD" --distpath "$BUILD/dist" --workpath "$BUILD/freeze" \
    --add-data "$BUILD/version.json:." --add-data "$PWD/static/nep-logo.svg:static" \
    --add-data "$PWD/macos/monitor.html:macos" --add-data "$PWD/macos/monitor.js:macos" \
    --add-binary "$BUILD/libhidapi.dylib:." --exclude-module tkinter --exclude-module pytest \
    "$PWD/macos/release/worker.py"
