#!/bin/sh
# Construit Resident Evil HD Remaster Randomizer (un seul fichier, à lancer sur Linux ou Steam Deck en mode Bureau),
# pour la NOUVELLE appli (point d'entrée : lancer.pyw, paquet appli/). Équivalent de Randomizer/construire_linux.sh.
# Prérequis une seule fois (Ubuntu / WSL) :
#   sudo apt install python3 python3-venv python3-tk gcc-mingw-w64-i686
# Le script crée son propre environnement Python (openpyxl, pyinstaller, numpy) dans ~/.randomizer-venv.
# Fonctionne là où il est posé : dans prototype_appli/ (fichiers de Randomizer/ à côté) ou dans Randomizer/.
set -e
cd "$(dirname "$0")"
ICI="$(pwd)"
if [ -f ../Randomizer/generateur_seed.py ]; then RES="$(cd ../Randomizer && pwd)"; else RES="$ICI"; fi

[ -f "$RES/../DLL/xinput1_4.dll" ] || sh "$RES/../DLL/compiler.sh"
[ -f "$RES/icone.png" ] || python3 "$RES/creer_icone.py"

VENV="$HOME/.randomizer-venv"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
# toujours vérifié, même si l'environnement existe déjà ; numpy : modèle au sol Archipelago (modele_archipelago.py)
"$VENV/bin/pip" install --quiet openpyxl pyinstaller numpy miniaudio soundfile
"$VENV/bin/python" -c "import miniaudio, numpy, openpyxl, soundfile"

"$VENV/bin/python" -m PyInstaller --noconfirm --clean --onefile --windowed --name "Resident Evil HD Remaster Randomizer" \
    --paths "$RES" --collect-submodules appli \
    --add-data "$RES/logo_entete.png:." --add-data "$RES/logo_entete_2.png:." \
    --add-data "$RES/logo_credits.png:." --add-data "$RES/logo_credits_2.png:." --add-data "$RES/icone_2.png:." \
    --distpath "$ICI/dist" --workpath /tmp/rehdr_appli_build --specpath /tmp/rehdr_appli_build \
    --add-data "$RES/../donnees_randomizer_RE1.xlsx:." \
    --add-data "$RES/../DLL/xinput1_4.dll:." \
    --add-data "$RES/icone.png:." \
    --add-data "$RES/steam_jaquette.png:." --add-data "$RES/steam_banniere.png:." \
    --add-data "$RES/steam_fond.png:." --add-data "$RES/steam_logo.png:." --add-data "$RES/manette_steam_deck.vdf:." \
    --add-data "$RES/archipelago_donnees.json:." \
    --add-data "$RES/fichiers_ennemis.json:." --hidden-import fichiers_ennemis \
    --add-data "$RES/re_hd_remaster.apworld:." \
    --add-data "$RES/avatar_nico.png:." --add-data "$RES/avatar_nefer.png:." --add-data "$RES/avatar_arver.png:." \
    --add-data "$RES/avatar_bana.png:." --add-data "$RES/avatar_jojo.png:." --add-data "$RES/avatar_jojo_anime.png:." \
    --add-data "$RES/nico_1.wav:." --add-data "$RES/nico_2.wav:." --add-data "$RES/bana_noel.mp3:." --add-data "$RES/bana_noel.png:." --add-data "$RES/bana_noel_2.png:." \
    --add-data "$RES/musique_aucun.ogg:." --add-data "$RES/musique_halloween.ogg:." --add-data "$RES/musique_noel.ogg:." --hidden-import _cffi_backend --collect-all soundfile --collect-all _soundfile_data --hidden-import _soundfile \
    "$ICI/lancer.pyw"
echo "OK : $ICI/dist/Resident Evil HD Remaster Randomizer"
