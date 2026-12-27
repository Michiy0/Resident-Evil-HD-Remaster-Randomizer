"""Onglet « Qualité de vie » : réglages d'affichage du jeu (07/12/2026).

Le jeu range ses réglages dans config.ini, lu à son démarrage :
  Windows        : %LOCALAPPDATA%\\CAPCOM\\Resident Evil - biohazard@HD REMASTER\\config.ini
  Linux (Proton) : <bibliothèque Steam>/steamapps/compatdata/304240/pfx/drive_c/users/steamuser/AppData/Local/CAPCOM/
                   Resident Evil - biohazard@HD REMASTER/config.ini
Section [DISPLAY] : Resolution=2560x1440, RefreshRate=60.00Hz, FullScreen=ON|OFF, VSYNC=ON|OFF,
FrameRate=30FPS|60FPS|VARIABLE (valeurs relevées dans le code du jeu). Le reste du fichier (graphismes, manette) n'est
jamais touché ; une copie config.ini.avant_randomizer est faite la première fois.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ID_STEAM = "304240"
DOSSIER_CAPCOM = "Resident Evil - biohazard@HD REMASTER"
SECTION = "DISPLAY"
FREQUENCES_IMAGES = ("60FPS", "30FPS", "VARIABLE")
# 90 images/s (Jojo, 22/12/2026 : écran 90 Hz du Steam Deck OLED) : le jeu ne le connaît pas. config.ini est mis en
# VARIABLE et la DLL limite (LimiteImages=90 dans randomizer.ini)
LIMITE_90 = "90FPS"


def images_lues(frame_rate, limite):
    """Choix à montrer d'après FrameRate (config.ini) et LimiteImages (randomizer.ini)."""
    f = (frame_rate or "60FPS").upper()
    if f == "VARIABLE" and limite == "90":
        return LIMITE_90
    return f if f in FREQUENCES_IMAGES else "60FPS"


def images_a_ecrire(choix):
    """(FrameRate pour config.ini, LimiteImages pour randomizer.ini ou None pour la retirer)."""
    return ("VARIABLE", "90") if choix == LIMITE_90 else (choix, None)


RESOLUTIONS_COURANTES = ("3840x2160", "2560x1440", "1920x1200", "1920x1080", "1680x1050", "1600x900", "1366x768",
                         "1280x800", "1280x720")


PREFIXES_VUS = []          # dossiers Proton du jeu (compatdata/304240) trouvés à la dernière recherche (diagnostic)


def _bibliotheques_steam():
    """Dossiers « steamapps » possibles (Linux / Steam Deck : mémoire interne, carte SD, Steam Flatpak ; aussi vus
    depuis la version Windows de l'appli lancée sous Proton, par le lecteur Z:)."""
    prefixe = ""
    if sys.platform == "win32":
        if not Path("Z:/home").is_dir():
            return []
        prefixe = "Z:"
    racines = []
    maisons = {Path(prefixe + "/home/deck")}
    try:
        maisons |= set(Path(prefixe + "/home").iterdir())
    except OSError:
        pass
    if not prefixe:
        maisons.add(Path.home())
    for m in maisons:
        racines += [m / ".steam" / "steam", m / ".steam" / "root", m / ".local" / "share" / "Steam",
                    m / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam"]
    for base in ("/run/media", "/media", "/mnt"):                 # cartes SD, disques montés
        try:
            for d in Path(prefixe + base).iterdir():
                racines += [d, d / "SteamLibrary"] + [e for e in d.iterdir() if e.is_dir()]
        except OSError:
            pass
    bibliotheques = []
    for r in racines:
        bibliotheques.append(r / "steamapps")
        try:                                                   # autres bibliothèques déclarées par Steam
            texte = (r / "steamapps" / "libraryfolders.vdf").read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r'"path"\s+"([^"]+)"', texte):
                bibliotheques.append(Path(prefixe + m.group(1).replace("\\\\", "\\")) / "steamapps")
        except OSError:
            pass
    return bibliotheques


def chemin_config(dossier_jeu=None):
    """config.ini du jeu, ou None s'il n'existe pas encore (jeu jamais lancé).
    Le vrai nom du dossier contient un caractère invisible (U+0081 avant le « @ », vu le 07/12/2026) : on cherche
    donc le dossier CAPCOM dont le nom ressemble, au lieu de l'écrire en dur.
    Linux / Steam Deck (Jojo, 08/12/2026 : « introuvable » alors que le jeu avait déjà été lancé) : le préfixe Proton
    du jeu est cherché dans toutes les bibliothèques Steam possibles, pas seulement à côté du dossier du jeu."""
    capcoms = []
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        capcoms.append(Path(os.environ["LOCALAPPDATA"]) / "CAPCOM")
    bibliotheques = ([Path(dossier_jeu).parent.parent] if dossier_jeu else []) + _bibliotheques_steam()
    PREFIXES_VUS.clear()
    for steamapps in bibliotheques:
        pfx = steamapps / "compatdata" / ID_STEAM / "pfx"
        try:
            if not pfx.is_dir() or any(pfx.resolve() == p.resolve() for p in PREFIXES_VUS):
                continue
        except OSError:
            continue
        PREFIXES_VUS.append(pfx)
        utilisateurs = pfx / "drive_c" / "users"
        try:
            noms = [u.name for u in utilisateurs.iterdir() if u.is_dir()]
        except OSError:
            noms = []
        for nom in ["steamuser"] + [n for n in noms if n != "steamuser"]:   # steamuser d'habitude
            capcoms.append(utilisateurs / nom / "AppData" / "Local" / "CAPCOM")
    for capcom in capcoms:
        try:
            for dossier in sorted(capcom.iterdir()):
                if re.search(r"HD.?REMASTER", dossier.name, re.I) and (dossier / "config.ini").is_file():
                    return dossier / "config.ini"
        except OSError:
            pass
    return None


def lire(chemin):
    """Valeurs de la section [DISPLAY] (clés telles qu'écrites par le jeu)."""
    valeurs, section = {}, None
    for ligne in Path(chemin).read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\s*\[(.+?)\]\s*$", ligne)
        if m:
            section = m.group(1)
        elif section == SECTION and "=" in ligne:
            cle, valeur = ligne.split("=", 1)
            valeurs[cle.strip()] = valeur.strip()
    return valeurs


def ecrire(chemin, nouvelles):
    """Remplace seulement les clés données dans [DISPLAY] ; le reste du fichier est gardé tel quel."""
    chemin = Path(chemin)
    brut = chemin.read_bytes()
    fin_ligne = "\r\n" if b"\r\n" in brut else "\n"
    lignes = brut.decode("utf-8", errors="replace").splitlines()
    sauvegarde = chemin.with_name(chemin.name + ".avant_randomizer")
    if not sauvegarde.exists():
        sauvegarde.write_bytes(brut)
    restantes, section, sortie, fin_section = dict(nouvelles), None, [], None
    for ligne in lignes:
        m = re.match(r"\s*\[(.+?)\]\s*$", ligne)
        if m:
            if section == SECTION:
                fin_section = len(sortie)
            section = m.group(1)
        elif section == SECTION and "=" in ligne:
            cle = ligne.split("=", 1)[0].strip()
            if cle in restantes:
                ligne = f"{cle}={restantes.pop(cle)}"
        sortie.append(ligne)
    if section == SECTION:
        fin_section = len(sortie)
    if restantes:                                # clés absentes : ajoutées à la fin de la section (ou section créée)
        ajout = [f"{c}={v}" for c, v in restantes.items()]
        if fin_section is None:
            sortie += [f"[{SECTION}]"] + ajout
        else:
            sortie[fin_section:fin_section] = ajout
    temporaire = chemin.with_name(chemin.name + ".tmp")
    temporaire.write_bytes((fin_ligne.join(sortie) + fin_ligne).encode("utf-8"))
    os.replace(temporaire, chemin)


def modes_ecran():
    """{"2560x1440": ["144.00Hz", "60.00Hz", …]} d'après les modes de l'écran principal (Windows), sinon une liste
    de résolutions courantes avec 60 Hz."""
    modes = {}
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes

            class DEVMODEW(ctypes.Structure):
                _fields_ = [("dmDeviceName", wintypes.WCHAR * 32), ("dmSpecVersion", wintypes.WORD),
                            ("dmDriverVersion", wintypes.WORD), ("dmSize", wintypes.WORD),
                            ("dmDriverExtra", wintypes.WORD), ("dmFields", wintypes.DWORD),
                            ("dmPositionX", ctypes.c_long), ("dmPositionY", ctypes.c_long),
                            ("dmDisplayOrientation", wintypes.DWORD), ("dmDisplayFixedOutput", wintypes.DWORD),
                            ("dmColor", ctypes.c_short), ("dmDuplex", ctypes.c_short),
                            ("dmYResolution", ctypes.c_short), ("dmTTOption", ctypes.c_short),
                            ("dmCollate", ctypes.c_short), ("dmFormName", wintypes.WCHAR * 32),
                            ("dmLogPixels", wintypes.WORD), ("dmBitsPerPel", wintypes.DWORD),
                            ("dmPelsWidth", wintypes.DWORD), ("dmPelsHeight", wintypes.DWORD),
                            ("dmDisplayFlags", wintypes.DWORD), ("dmDisplayFrequency", wintypes.DWORD),
                            ("dmICMMethod", wintypes.DWORD), ("dmICMIntent", wintypes.DWORD),
                            ("dmMediaType", wintypes.DWORD), ("dmDitherType", wintypes.DWORD),
                            ("dmReserved1", wintypes.DWORD), ("dmReserved2", wintypes.DWORD),
                            ("dmPanningWidth", wintypes.DWORD), ("dmPanningHeight", wintypes.DWORD)]

            dm = DEVMODEW()
            dm.dmSize = ctypes.sizeof(DEVMODEW)
            i = 0
            while ctypes.windll.user32.EnumDisplaySettingsW(None, i, ctypes.byref(dm)):
                i += 1
                if dm.dmBitsPerPel != 32 or dm.dmPelsWidth < 800:
                    continue
                cle = f"{dm.dmPelsWidth}x{dm.dmPelsHeight}"
                frequence = f"{dm.dmDisplayFrequency}.00Hz"
                if frequence not in modes.setdefault(cle, []):
                    modes[cle].append(frequence)
        except (OSError, AttributeError, ValueError):
            modes = {}
    if not modes:
        modes = {r: ["60.00Hz"] for r in RESOLUTIONS_COURANTES}
        modes["1280x800"] = ["90.00Hz", "60.00Hz"]              # écran du Steam Deck OLED : 90 Hz
    for cle in modes:
        modes[cle].sort(key=lambda f: -float(f[:-2]))
    return dict(sorted(modes.items(), key=lambda kv: [-int(x) for x in kv[0].split("x")]))


def resolution_bureau():
    """Résolution actuelle de l'écran principal (« 2560x1440 »), ou None hors Windows."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        u = ctypes.windll.user32
        return f"{u.GetSystemMetrics(0)}x{u.GetSystemMetrics(1)}"
    except (OSError, AttributeError):
        return None


def _bhd_dans_la_liste():
    """Windows : bhd.exe dans la liste des processus, lue directement (CreateToolhelp32Snapshot, environ 1 ms) au
    lieu de lancer tasklist (60 ms et un programme à chaque fois ; l'appli vérifie toutes les 3 s tant que le jeu
    tourne, 18/12/2026). None si l'appel échoue (on retombe alors sur tasklist)."""
    import ctypes
    from ctypes import wintypes

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD),
                    ("cntThreads", wintypes.DWORD), ("th32ParentProcessID", wintypes.DWORD),
                    ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                    ("szExeFile", ctypes.c_wchar * 260)]
    try:
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k32.CreateToolhelp32Snapshot.argtypes = (wintypes.DWORD, wintypes.DWORD)
        k32.Process32FirstW.argtypes = k32.Process32NextW.argtypes = (wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W))
        k32.CloseHandle.argtypes = (wintypes.HANDLE,)
        instantane = k32.CreateToolhelp32Snapshot(0x2, 0)          # TH32CS_SNAPPROCESS
        if not instantane or instantane == wintypes.HANDLE(-1).value:
            return None
        try:
            e = PROCESSENTRY32W()
            e.dwSize = ctypes.sizeof(e)
            ok = k32.Process32FirstW(instantane, ctypes.byref(e))
            while ok:
                if e.szExeFile.lower() == "bhd.exe":
                    return True
                ok = k32.Process32NextW(instantane, ctypes.byref(e))
            return False
        finally:
            k32.CloseHandle(instantane)
    except (OSError, AttributeError, ValueError):
        return None


def _est_le_jeu(comm, cmdline):
    """Linux : ce processus est-il le jeu, ou Proton en train de le lancer ? Un programme qui ne fait que citer bhd.exe
    dans ses options (GPU Screen Recorder : « app:bhd.exe|app:… ») ne compte pas (ViliHun609, GitHub, 27/12/2026)."""
    def nom(argument):
        return argument.replace(b"\\", b"/").rsplit(b"/", 1)[-1].strip().lower()
    if comm.strip().lower() == b"bhd.exe":
        return True
    noms = [nom(a) for a in cmdline.split(b"\0") if a]
    if not noms or b"bhd.exe" not in noms:
        return False
    # Wine donne au jeu sa ligne de commande Windows ; avant lui : reaper (Steam), python3 …/proton, wine…
    return noms[0] == b"bhd.exe" or noms[0] == b"reaper" or b"proton" in noms or noms[0].startswith(b"wine")


def jeu_lance():
    """Vrai si bhd.exe tourne (le jeu réécrit config.ini en quittant : on n'y touche pas pendant ce temps)."""
    try:
        if sys.platform == "win32":
            trouve = _bhd_dans_la_liste()
            if trouve is not None:
                return trouve
            sortie = subprocess.run(["tasklist", "/fi", "imagename eq bhd.exe", "/nh"], capture_output=True,
                                    text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
            return "bhd.exe" in sortie.lower()
        for proc in Path("/proc").glob("[0-9]*"):
            try:
                if _est_le_jeu((proc / "comm").read_bytes(), (proc / "cmdline").read_bytes()):
                    return True
            except OSError:
                pass
    except OSError:
        pass
    return False
