#!/bin/sh
# Rebuild the patched user-local copy from the installed /opt/yandex-music (after a package update).
set -eu

BASE="$(cd "$(dirname "$0")" && pwd)"
SRC="${YM_SRC:-/opt/yandex-music}"
[ -f "$BASE/backup/inject.js" ] || { echo "inject.js missing, run install.sh first" >&2; exit 1; }
[ -f "$SRC/resources/app.asar" ] || { echo "Yandex Music not found in $SRC" >&2; exit 1; }

rm -rf "$BASE/app.new"
cp -a "$SRC" "$BASE/app.new"
cp "$SRC/resources/app.asar" "$BASE/backup/app.asar.orig"
python3 "$BASE/patch_asar.py" "$BASE/app.new/resources/app.asar" "$BASE/backup/inject.js"
rm -rf "$BASE/app.old"
[ ! -d "$BASE/app" ] || mv "$BASE/app" "$BASE/app.old"
mv "$BASE/app.new" "$BASE/app"
rm -rf "$BASE/app.old"
echo "Yandex Music copy re-patched in $BASE/app"
