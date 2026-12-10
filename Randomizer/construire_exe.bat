@echo off
rem Construit Resident Evil HD Remaster Randomizer.exe (un seul fichier) avec PyInstaller.
rem Prerequis une seule fois :  python -m pip install pyinstaller openpyxl
rem Le tableur et la DLL sont embarques ; s'ils sont aussi poses a cote de l'exe,
rem ce sont ces copies-la qui sont utilisees (mise a jour des donnees sans reconstruire).
setlocal
cd /d "%~dp0"
if not exist "%~dp0icone.ico" python "%~dp0creer_icone.py"
rem informations de version de l'exe (proprietes > Details), lues dans application.py
python "%~dp0creer_version_exe.py" "%TEMP%\rehdr_version_exe.txt"
if errorlevel 1 exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "Resident Evil HD Remaster Randomizer" ^
    --version-file "%TEMP%\rehdr_version_exe.txt" ^
    --icon "%~dp0icone.ico" --add-data "%~dp0icone.ico;." --add-data "%~dp0logo_entete.png;." ^
    --distpath "%~dp0dist" --workpath "%TEMP%\rehdr_randomizer_build" --specpath "%TEMP%\rehdr_randomizer_build" ^
    --add-data "%~dp0..\donnees_randomizer_RE1.xlsx;." ^
    --add-data "%~dp0..\DLL\xinput1_4.dll;." ^
    --add-data "%~dp0icone.png;." --add-data "%~dp0steam_jaquette.png;." --add-data "%~dp0steam_banniere.png;." ^
    --add-data "%~dp0steam_fond.png;." --add-data "%~dp0steam_logo.png;." --add-data "%~dp0manette_steam_deck.vdf;." ^
    --add-data "%~dp0archipelago_donnees.json;." ^
    --add-data "%~dp0re_hd_remaster.apworld;." ^
    --add-data "%~dp0touche_LT.png;." --add-data "%~dp0touche_RT.png;." --add-data "%~dp0touche_LB.png;." --add-data "%~dp0touche_RB.png;." ^
    application.py
if errorlevel 1 (
    echo ECHEC de la construction.
    exit /b 1
)
echo OK : %~dp0dist\Resident Evil HD Remaster Randomizer.exe
