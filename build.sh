#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE="$(cd "$ROOT/.." && pwd)"
BT="${BT:-$WORKSPACE/.android-build/android-15}"
ANDROID_JAR="${ANDROID_JAR:-$WORKSPACE/.android-build/android-35/android.jar}"
LINK_JAR="${LINK_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}"
BUILD="$ROOT/build"
DIST="$ROOT/dist"
APK_NAME="ERROR67-Fusion-R2.apk"

for tool in aapt2 javac keytool zipalign apksigner; do
    command -v "$tool" >/dev/null || { echo "Missing: $tool"; exit 1; }
done
test -x "$BT/d8" || { echo "Missing d8 at $BT/d8"; exit 1; }
test -f "$ANDROID_JAR" || { echo "Missing Android platform at $ANDROID_JAR"; exit 1; }
test -f "$LINK_JAR" || { echo "Missing Android platform at $LINK_JAR"; exit 1; }

rm -rf "$BUILD"
mkdir -p "$BUILD/classes" "$BUILD/dex" "$DIST"

aapt2 compile --dir "$ROOT/res" -o "$BUILD/res.zip"
aapt2 link \
    --manifest "$ROOT/AndroidManifest.xml" \
    -I "$LINK_JAR" \
    -A "$ROOT/assets" \
    -o "$BUILD/unsigned.apk" \
    "$BUILD/res.zip"

find "$ROOT/src" -name '*.java' -print0 |
    xargs -0 javac -encoding UTF-8 -source 8 -target 8 \
        -bootclasspath "$ANDROID_JAR" -d "$BUILD/classes"

find "$BUILD/classes" -name '*.class' -print0 |
    xargs -0 "$BT/d8" --release --min-api 23 \
        --lib "$ANDROID_JAR" --output "$BUILD/dex"

python3 - "$BUILD/unsigned.apk" "$BUILD/dex/classes.dex" <<'PY'
import sys
import zipfile

apk, dex = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(apk, "a", zipfile.ZIP_DEFLATED) as archive:
    archive.write(dex, "classes.dex")
PY

zipalign -f -p 4 "$BUILD/unsigned.apk" "$BUILD/aligned.apk"

KEYSTORE="$ROOT/keystore/67-release.keystore"
if [ ! -f "$KEYSTORE" ]; then
    mkdir -p "$(dirname "$KEYSTORE")"
    keytool -genkeypair -v \
        -keystore "$KEYSTORE" -alias 67 -keyalg RSA -keysize 2048 \
        -validity 10000 -storepass 67global -keypass 67global \
        -dname "CN=67 Global Holdings, O=SidBlack, C=CN" >/dev/null
fi

apksigner sign \
    --ks "$KEYSTORE" --ks-key-alias 67 \
    --ks-pass pass:67global --key-pass pass:67global \
    --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
    --out "$DIST/$APK_NAME" "$BUILD/aligned.apk"

apksigner verify --verbose --print-certs "$DIST/$APK_NAME"
echo
echo "Built: $DIST/$APK_NAME"
