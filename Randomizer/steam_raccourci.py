"""Bouton « Ajouter à Steam » (07/12/2026, demande de Jojo, surtout pour le Steam Deck) : ajoute l'appli comme jeu
hors Steam, avec ses images (jaquette, bannière, fond, logo, icône).

Steam range les jeux hors Steam dans userdata/<compte>/config/shortcuts.vdf (VDF binaire : 00 = dictionnaire,
01 = texte, 02 = entier 32 bits, 08 = fin) et leurs images dans userdata/<compte>/config/grid/<appid>p.png (jaquette),
<appid>.png (bannière), <appid>_hero.png (fond), <appid>_logo.png (logo). appid = crc32(exe + nom) | 0x80000000.
Steam réécrit shortcuts.vdf en quittant : il doit être FERMÉ pendant l'ajout. Les autres raccourcis sont gardés tels
quels ; une copie shortcuts.vdf.avant_randomizer est faite la première fois. Un raccourci du même nom est mis à jour
au lieu d'être ajouté en double.
"""
import os
import re
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

NOM = "Resident Evil HD Remaster Randomizer"
IMAGES = (("steam_jaquette.png", "p.png"), ("steam_banniere.png", ".png"), ("steam_fond.png", "_hero.png"),
          ("steam_logo.png", "_logo.png"))
DECALAGE_STEAMID = 76561197960265728


# ------------------------------------------------------------------ Steam et le compte

def racines_steam():
    racines = []
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
                racines.append(Path(winreg.QueryValueEx(k, "SteamPath")[0]))
        except OSError:
            pass
        racines.append(Path(r"C:\Program Files (x86)\Steam"))
    else:
        maison = Path.home()
        racines += [maison / ".steam" / "steam", maison / ".local" / "share" / "Steam",
                    maison / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam",
                    Path("/home/deck/.local/share/Steam")]
    vues, sortie = set(), []
    for r in racines:
        try:
            reel = r.resolve()
            if (reel / "userdata").is_dir() and reel not in vues:
                vues.add(reel)
                sortie.append(reel)
        except OSError:
            pass
    return sortie


def compte_recent(racine):
    """Dossier userdata/<id> du dernier compte connecté (loginusers.vdf), sinon le plus récemment utilisé."""
    userdata = racine / "userdata"
    comptes = [d for d in userdata.iterdir() if d.is_dir() and d.name.isdigit() and d.name != "0"]
    try:
        texte = (racine / "config" / "loginusers.vdf").read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'"(\d{17})"\s*\{([^}]*)\}', texte):
            if re.search(r'"MostRecent"\s*"1"', m.group(2)):
                d = userdata / str(int(m.group(1)) - DECALAGE_STEAMID)
                if d.is_dir():
                    return d
    except OSError:
        pass
    if not comptes:
        return None

    def recent(d):
        try:
            return (d / "config" / "localconfig.vdf").stat().st_mtime
        except OSError:
            return 0
    return max(comptes, key=recent)


def steam_lance():
    try:
        if sys.platform == "win32":
            sortie = subprocess.run(["tasklist", "/fi", "imagename eq steam.exe", "/nh"], capture_output=True,
                                    text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
            return "steam.exe" in sortie.lower()
        for proc in Path("/proc").glob("[0-9]*"):
            try:
                if (proc / "comm").read_text().strip() in ("steam", "steamwebhelper"):
                    return True
            except OSError:
                pass
    except OSError:
        pass
    return False


# ------------------------------------------------------------------ VDF binaire

def _lire_dict(d, i):
    sortie = {}
    while True:
        genre = d[i]
        i += 1
        if genre == 0x08:
            return sortie, i
        fin = d.index(b"\0", i)
        cle = d[i:fin].decode("utf-8", errors="replace")
        i = fin + 1
        if genre == 0x00:
            sortie[cle], i = _lire_dict(d, i)
        elif genre == 0x01:
            fin = d.index(b"\0", i)
            sortie[cle] = d[i:fin].decode("utf-8", errors="replace")
            i = fin + 1
        elif genre == 0x02:
            sortie[cle] = struct.unpack_from("<i", d, i)[0]
            i += 4
        elif genre == 0x07:
            sortie[cle] = ("u64", struct.unpack_from("<Q", d, i)[0])
            i += 8
        else:
            raise ValueError(f"type VDF inconnu {genre:#x}")


def lire_vdf(chemin):
    d = Path(chemin).read_bytes()
    if not d:
        return {}
    if d[0] != 0x00:
        raise ValueError("shortcuts.vdf : début inattendu")
    fin = d.index(b"\0", 1)
    valeur, _ = _lire_dict(d, fin + 1)
    return {d[1:fin].decode("utf-8", errors="replace"): valeur}


def _ecrire_dict(dico):
    sortie = bytearray()
    for cle, v in dico.items():
        k = cle.encode("utf-8") + b"\0"
        if isinstance(v, dict):
            sortie += b"\x00" + k + _ecrire_dict(v)
        elif isinstance(v, tuple) and v[0] == "u64":
            sortie += b"\x07" + k + struct.pack("<Q", v[1])
        elif isinstance(v, int):
            sortie += b"\x02" + k + struct.pack("<i", v)
        else:
            sortie += b"\x01" + k + str(v).encode("utf-8") + b"\0"
    return bytes(sortie) + b"\x08"


def ecrire_vdf(chemin, racine):
    (cle, valeur), = racine.items()
    donnees = b"\x00" + cle.encode("utf-8") + b"\0" + _ecrire_dict(valeur) + b"\x08"
    temporaire = Path(str(chemin) + ".tmp")
    temporaire.write_bytes(donnees)
    os.replace(temporaire, chemin)


# ------------------------------------------------------------------ ajout

def commande_appli(script):
    """(exe, dossier de départ, options) pour lancer l'appli : l'exe (ou l'AppImage) si elle est compilée, sinon
    Python avec le script."""
    if os.environ.get("APPIMAGE"):
        exe = Path(os.environ["APPIMAGE"])
        return exe, exe.parent, ""
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable)
        return exe, exe.parent, ""
    python = Path(sys.executable)
    if sys.platform == "win32" and python.with_name("pythonw.exe").exists():
        python = python.with_name("pythonw.exe")             # pas de console noire
    script = Path(script).resolve()
    return python, script.parent, f'"{script}"'


def ajouter(script, trouver_image):
    """Ajoute (ou met à jour) le raccourci. trouver_image(nom) -> chemin d'une image de l'appli, ou None.
    Renvoie (compte, appid). Lève RuntimeError avec une clé de texte si c'est impossible."""
    racines = racines_steam()
    if not racines:
        raise RuntimeError("steam_introuvable")
    if steam_lance():
        raise RuntimeError("steam_ouvert")
    compte = compte_recent(racines[0])
    if compte is None:
        raise RuntimeError("steam_introuvable")
    config = compte / "config"
    config.mkdir(parents=True, exist_ok=True)
    fichier = config / "shortcuts.vdf"
    racine = lire_vdf(fichier) if fichier.exists() else {}
    raccourcis = racine.setdefault("shortcuts", {})
    if fichier.exists():
        copie = config / "shortcuts.vdf.avant_randomizer"
        if not copie.exists():
            shutil.copyfile(fichier, copie)

    exe, depart, options = commande_appli(script)
    exe_vdf = f'"{exe}"'
    appid = (zlib.crc32((exe_vdf + NOM).encode("utf-8")) & 0xFFFFFFFF) | 0x80000000
    grille = config / "grid"
    grille.mkdir(exist_ok=True)
    for source, suffixe in IMAGES:
        chemin = trouver_image(source)
        if chemin:
            shutil.copyfile(chemin, grille / f"{appid}{suffixe}")
    icone = trouver_image("icone.png")
    chemin_icone = ""
    if icone:
        chemin_icone = str(grille / f"{appid}_icon.png")
        shutil.copyfile(icone, chemin_icone)

    entree = None
    for cle, valeur in raccourcis.items():
        if isinstance(valeur, dict) and (valeur.get("AppName") or valeur.get("appname")) == NOM:
            entree = valeur
            break
    if entree is None:
        index = str(max([int(k) for k in raccourcis if k.isdigit()] + [-1]) + 1)
        entree = raccourcis[index] = {}
    entree.update({
        "appid": struct.unpack("<i", struct.pack("<I", appid))[0],
        "AppName": NOM,
        "Exe": exe_vdf,
        "StartDir": f'"{depart}"',
        "icon": chemin_icone,
        "ShortcutPath": "",
        "LaunchOptions": options,
        "IsHidden": 0,
        "AllowDesktopConfig": 1,
        "AllowOverlay": 1,
        "OpenVR": 0,
        "Devkit": 0,
        "DevkitGameID": "",
        "DevkitOverrideAppID": 0,
        "LastPlayTime": entree.get("LastPlayTime", 0),
        "FlatpakAppID": "",
    })
    entree.setdefault("tags", {})
    ecrire_vdf(fichier, racine)
    return compte, appid
