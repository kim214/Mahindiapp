#!/usr/bin/env bash
# Build MahindAI release APK on Ubuntu (GCP VM). Run from repo root after Android SDK is installed.
set -euo pipefail

export ANDROID_HOME="${ANDROID_HOME:-$HOME/android-sdk}"
export PATH="$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools"

echo "Using ANDROID_HOME=$ANDROID_HOME"
java -version
chmod +x ./gradlew
./gradlew assembleRelease --no-daemon -x lint

APK="app/build/outputs/apk/release/app-release.apk"
if [[ -f "$APK" ]]; then
  cp "$APK" "$HOME/mahindai-release.apk"
  echo ""
  echo "Built: $HOME/mahindai-release.apk"
  ls -lh "$HOME/mahindai-release.apk"
else
  echo "Build finished but APK not found at $APK" >&2
  exit 1
fi
