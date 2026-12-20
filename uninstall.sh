#!/bin/sh
# Remove the patched copy and launcher override (system /opt/yandex-music is untouched).
set -eu
BASE="$HOME/.local/share/yandex-music-fc"
rm -rf "$BASE"
rm -f "$HOME/.local/share/applications/yandexmusic.desktop"
rm -rf "$HOME/.local/share/F_ckCensor"
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi
echo "F_ckCensor Yandex Music removed"
