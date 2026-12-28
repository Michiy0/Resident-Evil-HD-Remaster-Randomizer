#!/bin/sh
# Construit l'appli STEAM DECK du randomizer (pygame, manette, plein écran) : un seul fichier Linux à ajouter à
# Steam comme jeu non-Steam, puis à lancer en mode Jeu. Point d'entrée : lancer_deck.py, paquets deck/ et appli/.
# Avec --archipelago, ce même fichier est le client Archipelago invisible (option de lancement du jeu).
# Prérequis une seule fois (Ubuntu / WSL) :
#   sudo apt install python3 python3-venv python3-tk gcc-mingw-w64-i686
# Le script crée son propre environnement Python (openpyxl, pyinstaller, pygame-ce, numpy) dans ~/.randomizer-deck-venv.
set -e
cd "$(dirname "$0")"
RES="$(pwd)"

[ -f "$RES/../DLL/xinput1_4.dll" ] || sh "$RES/../DLL/compiler.sh"
[ -f "$RES/icone.png" ] || python3 "$RES/creer_icone.py"

VENV="$HOME/.randomizer-deck-venv"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
# toujours vérifié, même si l'environnement existe déjà ; numpy : modèle au sol Archipelago (modele_archipelago.py)
"$VENV/bin/pip" install --quiet openpyxl pyinstaller pygame-ce numpy
"$VENV/bin/python" -c "import numpy, openpyxl, pygame"

"$VENV/bin/python" -m PyInstaller --noconfirm --clean --onefile --windowed \
    --name "Resident Evil HD Remaster Randomizer Deck" \
    --paths "$RES" --collect-submodules appli --collect-submodules deck \
    --distpath "$RES/dist" --workpath /tmp/rehdr_deck_build --specpath /tmp/rehdr_deck_build \
    --add-data "$RES/../donnees_randomizer_RE1.xlsx:." \
    --add-data "$RES/../DLL/xinput1_4.dll:." \
    --add-data "$RES/icone.png:." --add-data "$RES/icone_2.png:." \
    --add-data "$RES/steam_jaquette.png:." --add-data "$RES/steam_banniere.png:." \
    --add-data "$RES/steam_fond.png:." --add-data "$RES/steam_logo.png:." \
    --add-data "$RES/manette_steam_deck.vdf:." \
    --add-data "$RES/archipelago_donnees.json:." \
    --add-data "$RES/fichiers_ennemis.json:." --hidden-import fichiers_ennemis \
    --add-data "$RES/re_hd_remaster.apworld:." \
    "$RES/lancer_deck.py"
echo "OK : $RES/dist/Resident Evil HD Remaster Randomizer Deck"
