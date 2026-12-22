"""Bouton « Ajouter à Steam » (07/12/2026, demande de Jojo, surtout pour le Steam Deck) : ajoute l'appli comme jeu
hors Steam, avec ses images (jaquette, bannière, fond, logo, icône).

Steam range les jeux hors Steam dans userdata/<compte>/config/shortcuts.vdf (VDF binaire : 00 = dictionnaire,
01 = texte, 02 = entier 32 bits, 08 = fin) et leurs images dans userdata/<compte>/config/grid/<appid>p.png (jaquette),
<appid>.png (bannière), <appid>_hero.png (fond), <appid>_logo.png (logo). appid = crc32(exe + nom) | 0x80000000.
Steam réécrit shortcuts.vdf en quittant : il doit être FERMÉ pendant l'ajout. Les autres raccourcis sont gardés tels
quels ; une copie shortcuts.vdf.avant_randomizer est faite la première fois. Un raccourci du même nom est mis à jour
au lieu d'être ajouté en double.

Manette du Steam Deck (08/12/2026, demande de Jojo) : l'appli a son mode manette (navigation_manette.py) ; on lui
installe en plus une configuration Steam Input (manette_steam_deck.vdf) où les boutons restent ceux d'une manette, le
pad droit est la souris et le pad gauche la molette. Steam lit le choix dans steamapps/common/Steam Controller
Configs/<compte>/config/configset_controller_neptune.vdf (VDF texte), clé = nom du raccourci en minuscules (comme
Steam ROM Manager) ; « autosave » = configuration personnelle rangée dans config/<clé>/controller_neptune.vdf.
Le joueur peut toujours changer de configuration dans Steam ensuite.
"""
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import zlib
from pathlib import Path

NOM = "Resident Evil HD Remaster Randomizer"
IMAGES = (("steam_jaquette.png", "p.png"), ("steam_banniere.png", ".png"), ("steam_fond.png", "_hero.png"),
          ("steam_logo.png", "_logo.png"))
DECALAGE_STEAMID = 76561197960265728
MODELES_MANETTE = {"neptune": "controller_neptune_mouse.vdf"}     # Steam Deck : « Mouse Only »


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
                if (proc / "comm").read_text().strip() in ("steam", "steamwebhelper") and \
                        (proc / "stat").read_text().rpartition(")")[2].split()[0] not in ("Z", "X"):
                    return True               # Z : déjà terminé (notre propre « steam -shutdown »), ne compte pas
            except OSError:
                pass
    except OSError:
        pass
    return False


def depuis_steam():
    """Vrai si l'appli a été lancée PAR Steam (mode Jeu du Deck, ou bibliothèque) : fermer Steam la fermerait aussi."""
    env = os.environ
    return any(env.get(v) not in (None, "", "0") for v in ("SteamGameId", "SteamClientLaunch")) or \
        env.get("XDG_CURRENT_DESKTOP", "").lower() == "gamescope"


def _env_systeme():
    """Environnement d'origine : l'exécutable PyInstaller met ses propres bibliothèques dans LD_LIBRARY_PATH, ce qui
    peut empêcher un programme du système (Steam) de démarrer."""
    env = dict(os.environ)
    if getattr(sys, "frozen", False) and sys.platform != "win32":
        origine = env.pop("LD_LIBRARY_PATH_ORIG", None)
        env.pop("LD_LIBRARY_PATH", None)
        if origine:
            env["LD_LIBRARY_PATH"] = origine
    return env


def _commande_steam():
    if sys.platform == "win32":
        exe = next((r / "steam.exe" for r in racines_steam() if (r / "steam.exe").is_file()), None)
        return [str(exe)] if exe else None
    if shutil.which("steam"):
        return ["steam"]
    if shutil.which("flatpak") and (Path.home() / ".var" / "app" / "com.valvesoftware.Steam").is_dir():
        return ["flatpak", "run", "com.valvesoftware.Steam"]
    return None


def lancer_steam(*options):
    """Démarre Steam (ou lui passe une option, comme -shutdown) ; False si sa commande est introuvable."""
    commande = _commande_steam()
    if not commande:
        return False
    try:
        subprocess.Popen(commande + list(options), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         env=_env_systeme(), start_new_session=sys.platform != "win32")
    except OSError:
        return False
    return True


def fermer_steam(attente=40):
    """Demande à Steam de se fermer (comme Steam > Quitter) et attend qu'il soit vraiment parti. Vrai si c'est fait."""
    if not steam_lance():
        return True
    if not lancer_steam("-shutdown"):
        return False
    limite, absent = time.monotonic() + attente, 0
    while time.monotonic() < limite:
        time.sleep(.5)
        absent = 0 if steam_lance() else absent + 1
        if absent >= 3:                              # 1,5 s sans lui : il a fini d'écrire ses fichiers
            return True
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


# ------------------------------------------------------------------ VDF texte (configuration manette)

def _jetons_vdf(texte):
    i, n = 0, len(texte)
    while i < n:
        c = texte[i]
        if c.isspace():
            i += 1
        elif texte.startswith("//", i):
            fin = texte.find("\n", i)
            i = n if fin < 0 else fin
        elif c in "{}":
            yield c
            i += 1
        elif c == '"':
            j, morceaux = i + 1, []
            while j < n and texte[j] != '"':
                if texte[j] == "\\" and j + 1 < n:
                    morceaux.append(texte[j:j + 2])
                    j += 2
                else:
                    morceaux.append(texte[j])
                    j += 1
            yield ("txt", "".join(morceaux))
            i = j + 1
        else:
            j = i
            while j < n and not texte[j].isspace() and texte[j] not in '{}"':
                j += 1
            yield ("txt", texte[i:j])
            i = j


def lire_vdf_texte(texte):
    """{"cle": "valeur" | {...}} ; l'ordre est gardé."""
    pile, courant, cle = [], {}, None
    for jeton in _jetons_vdf(texte):
        if jeton == "{":
            nouveau = {}
            courant[cle] = nouveau
            pile.append(courant)
            courant, cle = nouveau, None
        elif jeton == "}":
            courant, cle = pile.pop(), None
        elif cle is None:
            cle = jeton[1]
        else:
            courant[cle], cle = jeton[1], None
    return courant


def ecrire_vdf_texte(dico, niveau=0):
    tab, lignes = "\t" * niveau, []
    for cle, v in dico.items():
        if isinstance(v, dict):
            lignes += [f'{tab}"{cle}"', tab + "{"] + ([ecrire_vdf_texte(v, niveau + 1)] if v else []) + [tab + "}"]
        else:
            lignes.append(f'{tab}"{cle}"\t\t"{v}"')
    return "\n".join(lignes)


def regler_manette(racine, compte, config_deck=None, nom=NOM):
    """Donne au raccourci sa configuration manette du Steam Deck. config_deck : texte de manette_steam_deck.vdf
    (manette + pad droit souris + pad gauche molette), installé comme configuration personnelle (« autosave ») ;
    sans lui, le modèle « Mouse Only » de Steam. Renvoie la liste des fichiers écrits."""
    dossier = racine / "steamapps" / "common" / "Steam Controller Configs" / compte.name / "config"
    cle = re.sub(r'[/\\?%*:|"<>.]', "", nom.lower())
    modeles = racine / "controller_base" / "templates"
    ecrits = []
    for type_manette, modele in MODELES_MANETTE.items():
        choix = {"template": modele}
        if config_deck and type_manette == "neptune":
            perso = dossier / cle / f"controller_{type_manette}.vdf"
            perso.parent.mkdir(parents=True, exist_ok=True)
            if perso.exists():
                copie = perso.with_name(perso.name + ".avant_randomizer")
                if not copie.exists():
                    shutil.copyfile(perso, copie)
            url = "autosave://" + perso.as_posix()
            perso.write_text(config_deck.replace("{URL}", url), encoding="utf-8", newline="\n")
            ecrits.append(perso)
            choix = {"autosave": "1"}
        elif modeles.is_dir() and not (modeles / modele).is_file():
            continue                                           # modèle absent de cette version de Steam
        fichier = dossier / f"configset_controller_{type_manette}.vdf"
        donnees = {}
        if fichier.exists():
            texte = fichier.read_text(encoding="utf-8", errors="replace")
            donnees = lire_vdf_texte(texte)
            copie = fichier.with_name(fichier.name + ".avant_randomizer")
            if not copie.exists():
                copie.write_text(texte, encoding="utf-8")
        configs = donnees.setdefault("controller_config", {})
        if not isinstance(configs, dict):
            configs = donnees["controller_config"] = {}
        configs[cle] = choix
        dossier.mkdir(parents=True, exist_ok=True)
        temporaire = fichier.with_name(fichier.name + ".tmp")
        temporaire.write_text(ecrire_vdf_texte(donnees) + "\n", encoding="utf-8")
        os.replace(temporaire, fichier)
        ecrits.append(fichier)
    return ecrits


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


def ajouter(script, trouver_image, nom=NOM):
    """Ajoute (ou met à jour) le raccourci. trouver_image(nom) -> chemin d'une image de l'appli, ou None.
    nom : celui du raccourci (l'appli Steam Deck a le sien, à côté de l'appli ordinateur).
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
    appid = (zlib.crc32((exe_vdf + nom).encode("utf-8")) & 0xFFFFFFFF) | 0x80000000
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
        if isinstance(valeur, dict) and (valeur.get("AppName") or valeur.get("appname")) == nom:
            entree = valeur
            break
    if entree is None:
        index = str(max([int(k) for k in raccourcis if k.isdigit()] + [-1]) + 1)
        entree = raccourcis[index] = {}
    entree.update({
        "appid": struct.unpack("<i", struct.pack("<I", appid))[0],
        "AppName": nom,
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
    try:
        source = trouver_image("manette_steam_deck.vdf")
        regler_manette(racines[0], compte, Path(source).read_text(encoding="utf-8") if source else None,
                       nom)
    except (OSError, ValueError, IndexError, KeyError):
        pass                                                    # le raccourci est là ; la manette se règle à la main
    return compte, appid
