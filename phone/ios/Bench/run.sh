#!/bin/sh
# Build the bench app, install it on the iPhone plugged into this Mac, run it, and fetch its results.
# Its log prints here (devicectl's console); its JSON lands in out/ios/phone/.
#
# Needs: Xcode with your Apple account (Xcode > Settings > Accounts; a free account signs for your own phone),
# Developer Mode on the phone, and, the first time, the phone's trust of the developer certificate
# (Settings > General > VPN & Device Management).
#
# Usage: phone/ios/Bench/run.sh <team id> [app arguments, e.g. --models piano --sustain 30]
#   TRANSCRIPTOR_DATA  the main checkout's data/ (default: this checkout's data/)
#   DEVICE             the phone's UDID (default: the first one devicectl lists)
set -e
TEAM="$1"; shift
[ -n "$TEAM" ] || { echo "usage: $0 <team id> [app arguments]"; exit 2; }
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DATA="${TRANSCRIPTOR_DATA:-$ROOT/data}"
OUT="$ROOT/out/ios"
case "$(xcode-select -p)" in *CommandLineTools*) export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer ;; esac
DEVICE="${DEVICE:-$(xcrun devicectl list devices 2>/dev/null | grep iPhone | grep -E 'connected|available' | grep -o -E '[0-9A-F]{8}-[0-9A-F]{16}' | head -1)}"
[ -n "$DEVICE" ] || { echo "no iPhone available (plugged in, unlocked, trusted, Developer Mode on?)"; exit 1; }
BUNDLE="transcriptor.bench.$TEAM"

# The phone as destination: a free team gets a signing profile only for a phone it has registered
xcodebuild -quiet -project "$HERE/Bench.xcodeproj" -scheme Bench -configuration Release -destination "id=$DEVICE" \
  -allowProvisioningUpdates -allowProvisioningDeviceRegistration DEVELOPMENT_TEAM="$TEAM" \
  TRANSCRIPTOR_DATA="$DATA" SYMROOT="$OUT/build" OBJROOT="$OUT/obj" build
xcrun devicectl device install app --device "$DEVICE" "$OUT/build/Release-iphoneos/Bench.app"
xcrun devicectl device process launch --device "$DEVICE" --console --terminate-existing "$BUNDLE" -- "$@" --exit
mkdir -p "$OUT/phone"
xcrun devicectl device copy from --device "$DEVICE" --domain-type appDataContainer --domain-identifier "$BUNDLE" \
  --source Documents --destination "$OUT/phone"
ls -t "$OUT/phone"/*.json | head -1
