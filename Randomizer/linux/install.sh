#!/bin/sh
# Resident Evil HD Remaster Randomizer: optional installer for Linux (no root needed).
# Copies the app to ~/.local/opt and adds it to the applications menu. Run it again to update.
# Idea: ViliHun609 (GitHub).
set -eu

NAME="Resident Evil HD Remaster Randomizer"
ID="resident-evil-hd-remaster-randomizer"
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
DEST="$HOME/.local/opt/ResidentEvilHDRemasterRandomizer"
ICON="$DATA/icons/hicolor/256x256/apps/$ID.png"
ENTRY="$DATA/applications/$ID.desktop"

case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in fr*) FR=1 ;; *) FR= ;; esac
say() { if [ -n "$FR" ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }

if [ "$(id -u)" = 0 ]; then
    say "Do not run this script as root or with sudo: it installs into your home folder." \
        "Ne lance pas ce script en root ni avec sudo : il installe dans ton dossier personnel." >&2
    exit 1
fi
for f in "$NAME" icon.png uninstall.sh; do
    if [ ! -f "$HERE/$f" ]; then
        say "Missing file: $f. Extract the whole archive, then run install.sh again." \
            "Fichier absent : $f. Extrais toute l'archive, puis relance install.sh." >&2
        exit 1
    fi
done

mkdir -p "$DEST" "$(dirname -- "$ICON")" "$(dirname -- "$ENTRY")"
# Copy then rename: works even if the app is open, or if this folder is already the installed one.
put() { cp -- "$1" "$2.new"; chmod "$3" "$2.new"; mv -f -- "$2.new" "$2"; }
put "$HERE/$NAME" "$DEST/$NAME" 755
put "$HERE/uninstall.sh" "$DEST/uninstall.sh" 755
put "$HERE/icon.png" "$DEST/icon.png" 644
for f in LICENSE NOTICE; do if [ -f "$HERE/$f" ]; then put "$HERE/$f" "$DEST/$f" 644; fi; done
put "$HERE/icon.png" "$ICON" 644

# Seeds and Archipelago files made with the portable app are next to it: bring them along, never overwrite.
if [ "$HERE" != "$DEST" ]; then
    for d in seeds yaml_archipelago; do
        if [ -d "$HERE/$d" ]; then mkdir -p "$DEST/$d"; cp -R -n -- "$HERE/$d/." "$DEST/$d/" || true; fi
    done
fi

# Path inside quotes in Exec=: \ " ` $ take a backslash, itself doubled in a .desktop file; % is doubled.
QUOTED=$(printf '%s' "$DEST/$NAME" | sed -e 's/[\\"`$]/\\\\&/g' -e 's/%/%%/g')
cat > "$ENTRY.new" <<EOF
[Desktop Entry]
Type=Application
Name=$NAME
Comment=Item randomizer for Resident Evil HD Remaster
Comment[fr]=Mélange les objets de Resident Evil HD Remaster
Exec="$QUOTED"
Icon=$ID
Terminal=false
Categories=Game;
EOF
mv -f -- "$ENTRY.new" "$ENTRY"
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database "$DATA/applications" >/dev/null 2>&1 || true; fi

say "Installed: $DEST" "Installé : $DEST"
say "The app is now in your applications menu (Games). Your settings are kept." \
    "L'application est dans ton menu d'applications (Jeux). Tes réglages sont gardés."
say "To remove it: sh \"$DEST/uninstall.sh\"" "Pour l'enlever : sh \"$DEST/uninstall.sh\""
