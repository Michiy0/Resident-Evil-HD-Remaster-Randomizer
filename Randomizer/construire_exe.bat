@echo off
rem Construit Resident Evil HD Remaster Randomizer.exe (un seul fichier) avec PyInstaller, pour la NOUVELLE appli
rem (point d'entree : lancer.pyw, paquet appli\). Equivalent de Randomizer\construire_exe.bat.
rem Prerequis une seule fois :  python -m pip install pyinstaller openpyxl
rem Le tableur et la DLL sont embarques ; s'ils sont aussi poses a cote de l'exe, ce sont ces copies-la qui sont
rem utilisees (mise a jour des donnees sans reconstruire).
rem Fonctionne la ou il est pose : dans prototype_appli\ (fichiers de Randomizer\ a cote) ou dans Randomizer\.
rem Le nom de l'exe reste le meme que l'appli actuelle : la mise a jour automatique (mise_a_jour.py) le retrouve.
setlocal
cd /d "%~dp0"
set "ICI=%~dp0"
rem dossier des modules metier et des images : Randomizer\ (a cote) ou ce dossier lui-meme
if exist "%ICI%..\Randomizer\generateur_seed.py" (set "RES=%ICI%..\Randomizer\") else (set "RES=%ICI%")
if not exist "%RES%icone.ico" python "%RES%creer_icone.py"
rem informations de version de l'exe (proprietes > Details), lues dans appli\version.py
python "%ICI%creer_version_exe.py" "%TEMP%\rehdr_version_exe.txt"
if errorlevel 1 exit /b 1
rem musique de fond de l'appli (facultatif : sans ce module, l'appli marche sans musique)
python -c "import miniaudio" 2>nul || python -m pip install --quiet miniaudio
rem musiques des joueurs (onglet Sons et musiques) : lecture et conversion
python -c "import soundfile, numpy" 2>nul || python -m pip install --quiet soundfile numpy
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "Resident Evil HD Remaster Randomizer" ^
    --version-file "%TEMP%\rehdr_version_exe.txt" ^
    --paths "%RES%." --collect-submodules appli ^
    --icon "%RES%icone.ico" --add-data "%RES%icone.ico;." --add-data "%RES%logo_entete.png;." ^
    --add-data "%RES%logo_entete_2.png;." --add-data "%RES%logo_credits.png;." ^
    --add-data "%RES%logo_credits_2.png;." --add-data "%RES%icone_2.png;." --add-data "%RES%icone_2.ico;." ^
    --distpath "%ICI%dist" --workpath "%TEMP%\rehdr_appli_build" --specpath "%TEMP%\rehdr_appli_build" ^
    --add-data "%RES%..\donnees_randomizer_RE1.xlsx;." ^
    --add-data "%RES%..\DLL\xinput1_4.dll;." ^
    --add-data "%RES%icone.png;." --add-data "%RES%steam_jaquette.png;." --add-data "%RES%steam_banniere.png;." ^
    --add-data "%RES%steam_fond.png;." --add-data "%RES%steam_logo.png;." --add-data "%RES%manette_steam_deck.vdf;." ^
    --add-data "%RES%archipelago_donnees.json;." ^
    --add-data "%RES%fichiers_ennemis.json;." --hidden-import fichiers_ennemis ^
    --add-data "%RES%re_hd_remaster.apworld;." ^
    --add-data "%RES%avatar_nico.png;." --add-data "%RES%avatar_nefer.png;." --add-data "%RES%avatar_arver.png;." ^
    --add-data "%RES%avatar_bana.png;." --add-data "%RES%avatar_jojo.png;." --add-data "%RES%avatar_jojo_anime.png;." ^
    --add-data "%RES%nico_1.wav;." --add-data "%RES%nico_2.wav;." --add-data "%RES%bana_noel.mp3;." --add-data "%RES%bana_noel.png;." --add-data "%RES%bana_noel_2.png;." ^
    --add-data "%RES%musique_aucun.ogg;." --add-data "%RES%musique_halloween.ogg;." --add-data "%RES%musique_noel.ogg;." --hidden-import _cffi_backend --collect-all soundfile --collect-all _soundfile_data --hidden-import _soundfile ^
    "%ICI%lancer.pyw"
if errorlevel 1 (
    echo ECHEC de la construction.
    exit /b 1
)
echo OK : %ICI%dist\Resident Evil HD Remaster Randomizer.exe
