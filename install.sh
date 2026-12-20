#!/bin/sh
# Install F_ckCensor patch onto the installed Linux Yandex Music app (user-local, no root).
# Based on S4YN3X/F_ckCensor (MIT).
set -eu

FC_TAG="${FC_TAG:-v2.4.1}"
INJECT_URL="https://raw.githubusercontent.com/S4YN3X/F_ckCensor/$FC_TAG/assets/inject.js"
SRC="${YM_SRC:-/opt/yandex-music}"
BASE="$HOME/.local/share/yandex-music-fc"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ ! -x "$SRC/yandexmusic" ] || [ ! -f "$SRC/resources/app.asar" ]; then
    echo "Yandex Music not found in $SRC (expected $SRC/yandexmusic and resources/app.asar)" >&2
    echo "Install the yandex-music package first." >&2
    exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 is required" >&2
    exit 1
fi
if ! command -v curl >/dev/null 2>&1; then
    echo "curl is required" >&2
    exit 1
fi

echo "==> Copying Yandex Music to $BASE/app"
mkdir -p "$BASE/backup" "$HOME/.local/share/F_ckCensor" "$HOME/.local/share/applications"
rm -rf "$BASE/app.new"
cp -a "$SRC" "$BASE/app.new"
cp "$SRC/resources/app.asar" "$BASE/backup/app.asar.orig"

echo "==> Downloading F_ckCensor $FC_TAG inject.js"
curl -fsSL "$INJECT_URL" -o "$BASE/backup/inject.upstream.js"
python3 "$SCRIPT_DIR/adapt_inject.py" "$BASE/backup/inject.upstream.js" "$BASE/backup/inject.js"

echo "==> Patching app.asar"
python3 "$SCRIPT_DIR/patch_asar.py" "$BASE/app.new/resources/app.asar" "$BASE/backup/inject.js"

rm -rf "$BASE/app.old"
[ ! -d "$BASE/app" ] || mv "$BASE/app" "$BASE/app.old"
mv "$BASE/app.new" "$BASE/app"
rm -rf "$BASE/app.old"

# Installed helpers (used by update.sh / uninstall.sh / launcher)
cp "$SCRIPT_DIR/patch_asar.py" "$SCRIPT_DIR/adapt_inject.py" "$SCRIPT_DIR/update.sh" \
   "$SCRIPT_DIR/uninstall.sh" "$SCRIPT_DIR/yandexmusic-fc" "$BASE/"
chmod +x "$BASE/yandexmusic-fc" "$BASE/update.sh" "$BASE/uninstall.sh" \
         "$BASE/patch_asar.py" "$BASE/adapt_inject.py"

cat > "$HOME/.local/share/applications/yandexmusic.desktop" <<DESK
[Desktop Entry]
Name=Yandex Music
Name[ru]=Яндекс Музыка
Exec="$BASE/yandexmusic-fc" --gtk-version=3 %U
Terminal=false
Type=Application
Icon=yandexmusic
StartupWMClass=YandexMusic
Comment=Personal recommendations, mixes for any occasion and the latest musical releases
MimeType=x-scheme-handler/yandexmusic;
Categories=AudioVideo;Audio;
DESK
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi

if pgrep -f "$BASE/app/yandexmusic" >/dev/null 2>&1; then
    echo "NOTE: restart Yandex Music to apply the patch."
fi
echo "Done. Launch Yandex Music from the app menu (patched copy)."
echo "Log: $HOME/.local/share/F_ckCensor/ym.log"
