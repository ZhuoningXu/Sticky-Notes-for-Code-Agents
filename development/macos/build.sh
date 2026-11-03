#!/bin/bash
set -euo pipefail
PACKAGE_DIR="$(cd "$(dirname "$0")" && pwd)"
DEV_DIR="$(dirname "$PACKAGE_DIR")"
TASK_CACHE="$DEV_DIR/.cache/native-prototype"
mkdir -p "$TASK_CACHE/clang" "$TASK_CACHE/swift-modules"
export CLANG_MODULE_CACHE_PATH="$TASK_CACHE/clang"
export SWIFTPM_MODULECACHE_OVERRIDE="$TASK_CACHE/swift-modules"
swift build --package-path "$PACKAGE_DIR" \
    --scratch-path "$TASK_CACHE/build" \
    --cache-path "$TASK_CACHE/swiftpm" \
    --config-path "$TASK_CACHE/config" \
    --security-path "$TASK_CACHE/security" \
    --disable-sandbox
APP_DIR="$TASK_CACHE/Sticky Notes.app"
mkdir -p "$APP_DIR/Contents/MacOS"
cp "$TASK_CACHE/build/debug/StickyNotesPrototype" "$APP_DIR/Contents/MacOS/StickyNotesPrototype"
cat > "$APP_DIR/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Sticky Notes</string>
  <key>CFBundleDisplayName</key><string>Sticky Notes</string>
  <key>CFBundleIdentifier</key><string>edu.nyu.stickynotes.prototype</string>
  <key>CFBundleExecutable</key><string>StickyNotesPrototype</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>CFBundleShortVersionString</key><string>0.1.0</string>
  <key>LSMinimumSystemVersion</key><string>13.0</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
printf 'Built app: %s\n' "$APP_DIR"
printf 'Data: %s\n' "$DEV_DIR/.data/native-ui-prototype"
