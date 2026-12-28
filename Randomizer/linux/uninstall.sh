#!/bin/sh
# Resident Evil HD Remaster Randomizer: removes what install.sh added. Settings and the game are not touched.
set -eu

NAME="Resident Evil HD Remaster Randomizer"
ID="resident-evil-hd-remaster-randomizer"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
DEST="$HOME/.local/opt/ResidentEvilHDRemasterRandomizer"

rm -f -- "$DATA/applications/$ID.desktop" "$DATA/icons/hicolor/256x256/apps/$ID.png"
rm -f -- "$DEST/$NAME" "$DEST/icon.png" "$DEST/uninstall.sh" "$DEST/LICENSE" "$DEST/NOTICE"
rmdir -- "$DEST" 2>/dev/null || true          # kept if you put other files in it
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database "$DATA/applications" >/dev/null 2>&1 || true; fi

case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in
fr*) printf '%s\n' "Application enlevée. Tes réglages restent dans ${XDG_CONFIG_HOME:-$HOME/.config}/ResidentEvilHDRemasterRandomizer." \
        "La DLL dans le dossier du jeu n'est pas touchée." ;;
*)   printf '%s\n' "App removed. Your settings stay in ${XDG_CONFIG_HOME:-$HOME/.config}/ResidentEvilHDRemasterRandomizer." \
        "The DLL in the game folder is not touched." ;;
esac
