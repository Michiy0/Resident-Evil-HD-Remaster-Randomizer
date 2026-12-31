"""Tout ce qui touche au disque et au système, sans interface : chemins, préférences, randomizer.ini, état du jeu.

Les modules métier de l'appli (Randomizer/*.py) sont importés tels quels, en lecture seule. Les plus lourds
(generateur_seed tire openpyxl : ~0,5 s) ne sont chargés qu'à la demande, dans un fil, jamais au démarrage."""
import array
import atexit
import hashlib
import os
import queue
import random
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from .version import NOM_APPLI, SIMPLE, VERSION  # noqa: F401  (réexportés : systeme.VERSION, systeme.NOM_APPLI)

FIGE = getattr(sys, "frozen", False)                         # exe (PyInstaller) ou script Python
ICI = Path(__file__).resolve().parent.parent                 # dossier du point d'entrée (lancer.pyw)
PROJET = ICI.parent
RANDOMIZER = PROJET / "Randomizer"                            # modules métier (en développement)
if RANDOMIZER.is_dir() and str(RANDOMIZER) not in sys.path:
    sys.path.insert(0, str(RANDOMIZER))
# dossier du programme : celui de l'exe, sinon celui du script. Les seeds et les .yaml y sont rangés, comme dans
# l'appli actuelle (application.py) : une fois le point d'entrée posé dans Randomizer/, ce sont les mêmes dossiers
BASE = Path(sys.executable).resolve().parent if FIGE else ICI
POINT_ENTREE = ICI / "lancer.pyw"                             # pour le client invisible et le raccourci Steam
URL_DEPOT = "https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer"
URL_KOFI = "https://ko-fi.com/jojo_michiy0"   # page de dons (Jojo, 18/12/2026)
TAILLE_BHD_EXE = 9640360
SHA256_BHD_EXE = "39B840663E4B1A6835C60CBD176E4EE6C21B9197FC2C2DD733F2A7C36A0B429A"
SOUS_WINDOWS = sys.platform == "win32"
SOUS_WINE = SOUS_WINDOWS and bool(os.environ.get("STEAM_COMPAT_DATA_PATH") or os.environ.get("WINEPREFIX"))
SOUS_LINUX = not SOUS_WINDOWS or SOUS_WINE or bool(os.environ.get("RANDOMIZER_LINUX"))
OPTION_PROTON = 'WINEDLLOVERRIDES="xinput1_4=n,b" %command%'
OPTION_PROTON_DINPUT8 = 'WINEDLLOVERRIDES="xinput1_4=n,b;dinput8=n,b" %command%'
DOSSIER_SEEDS = BASE / "seeds"
DOSSIER_YAML = BASE / "yaml_archipelago"


def ressource(nom):
    """Fichier livré avec l'appli (tableur, DLL, données Archipelago, images…), comme trouver_ressource de l'appli :
    d'abord à côté du programme (mise à jour des données sans reconstruire), puis la copie embarquée dans l'exe."""
    dossiers = [BASE, BASE.parent, BASE.parent / "DLL", BASE / "DLL"]
    if not FIGE:
        dossiers.append(RANDOMIZER)                           # en développement : les fichiers de Randomizer/
    if getattr(sys, "_MEIPASS", None):
        dossiers.append(Path(sys._MEIPASS))
    for dossier in dossiers:
        if (dossier / nom).exists():
            return (dossier / nom).resolve()
    return None


_logo = None


def ressource_logo(nom):
    """Image du logo (« icone.png », « logo_entete.png »…). Une ouverture sur mille, l'autre version du logo (« _2 »),
    une petite surprise de Bana, qui l'a créé. Tiré une fois par lancement, à part : les seeds n'en dépendent pas."""
    global _logo
    if SIMPLE:
        return ressource(nom)
    if _logo is None:
        force = os.environ.get("RANDOMIZER_LOGO")             # « 1 » ou « 2 » : pour les essais
        _logo = "_2" if force == "2" or (not force and random.SystemRandom().randrange(1000) == 0) else ""
    base, point, fin = nom.rpartition(".")
    return (ressource(f"{base}{_logo}{point}{fin}") if _logo else None) or ressource(nom)


_sons = queue.Queue()                                         # (fichier, volume, suivi, canal) ; nombre : volume ; None : fermer
_fil_sons = None


def jouer_son(nom, volume=1.0, suivi=None, canal=""):
    """Joue un son livré avec l'appli (volume de 0 à 1) ; un nouveau son coupe le précédent du même canal, et
    joue en même temps que ceux des autres canaux. Tout se passe dans un fil :
    ouvrir ou fermer la carte son peut prendre une demi-seconde. Fichier, module ou carte son absents : silence.
    « suivi » (dictionnaire) reçoit « duree » (secondes ; 0 si le son ne peut pas être joué) puis « debut »
    (time.perf_counter), quand le son part vraiment."""
    global _fil_sons
    fichier = ressource(nom)
    if not fichier:
        return
    if _fil_sons is None:
        _fil_sons = threading.Thread(target=_tenir_sons, daemon=True)
        _fil_sons.start()
        atexit.register(fermer_sons)
    _sons.put((str(fichier), min(max(volume, 0.0), 1.0), suivi, canal))


def regler_sons(volume):
    """Change le volume des sons en cours (0 à 1) ; par le fil des sons, seul à toucher à sa carte son."""
    if _fil_sons and _fil_sons.is_alive():
        _sons.put(min(max(float(volume), 0.0), 1.0))


def fermer_sons():
    """À la fermeture : une carte son encore ouverte empêcherait le programme de se terminer."""
    if _fil_sons and _fil_sons.is_alive():
        _sons.put(None)
        _fil_sons.join(3)


def _melanger(blocs, taille):
    """Additionne des morceaux de son (16 bits), complétés par du silence jusqu'à « taille » octets."""
    blocs = [b + bytes(taille - len(b)) for b in blocs]
    if len(blocs) < 2:
        return blocs[0] if blocs else bytes(taille)
    return array.array("h", [max(-32768, min(32767, sum(v)))
                             for v in zip(*(memoryview(b).cast("h") for b in blocs))]).tobytes()


def _tenir_sons():
    appareil, decodes, voix = None, {}, {}                   # voix : {canal: [son, position]}

    def lecture():
        n = yield b""
        while True:
            blocs = []
            for canal_, v in list(voix.items()):
                bloc = v[0][v[1]:v[1] + n * 4]               # 2 voies de 16 bits
                v[1] += len(bloc)
                if bloc:
                    blocs.append(bloc)
                elif voix.get(canal_) is v:                  # son fini
                    del voix[canal_]
            n = yield _melanger(blocs, n * 4)
    while True:
        try:
            demande = _sons.get(timeout=6 if appareil else None)
        except queue.Empty:                                  # plus de clic depuis un moment : carte son rendue
            if voix:                                         # … sauf si un son long joue encore
                continue
            demande = ()
        if isinstance(demande, float):                       # la barre de volume a bougé
            try:
                if appareil:
                    appareil.set_master_volume(demande)
            except Exception:
                pass
            continue
        try:
            if not demande:
                if appareil:
                    appareil.close()
                    appareil = None
                if demande is None:
                    return
                continue
            import miniaudio
            fichier, volume, suivi, canal = demande
            if fichier not in decodes:
                decodes[fichier] = miniaudio.decode_file(fichier, nchannels=2, sample_rate=44100).samples.tobytes()
            if appareil is None:
                appareil = miniaudio.PlaybackDevice(sample_rate=44100, buffersize_msec=50, app_name=NOM_APPLI)
                source = lecture()
                next(source)
                appareil.start(source)
            appareil.set_master_volume(volume)
            voix[canal] = [decodes[fichier], 0]
            if suivi is not None:
                suivi["duree"] = len(decodes[fichier]) / (44100 * 4)
                suivi["debut"] = time.perf_counter()
        except Exception:
            appareil = None
            voix.clear()
            if demande and demande[2] is not None:
                demande[2].update(duree=0, debut=time.perf_counter())


# ---------------------------------------------------------------- préférences
def _fichier_prefs_appli():
    """Comme fichier_preferences de l'appli actuelle (ancien dossier RandomizerREHD recopié une fois)."""
    base = Path(os.environ["APPDATA"]) if os.environ.get("APPDATA") else \
        Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    fichier = base / "ResidentEvilHDRemasterRandomizer" / "preferences.ini"
    ancien = base / "RandomizerREHD" / "preferences.ini"
    if not fichier.exists() and ancien.exists():
        try:
            fichier.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ancien, fichier)
        except OSError:
            return ancien
    return fichier


def dossier_preferences():
    return _fichier_prefs_appli().parent


class Preferences:
    """Préférences « clé=valeur » : le MÊME fichier que l'appli actuelle (langue, versions de test, Archipelago…),
    pour que les joueurs retrouvent leurs réglages. Le client invisible (--archipelago) les lit aussi.
    Les réglages propres à la nouvelle appli (rail_reduit, dossier_jeu) s'y ajoutent ; l'appli actuelle les ignore.
    Reprise unique de l'ancien preferences_prototype.ini (essais du prototype) pour ces seules clés."""
    PROPRES_AU_PROTOTYPE = ("rail_reduit", "dossier_jeu")

    def __init__(self):
        self.fichier = _fichier_prefs_appli()
        ancien = ICI / "preferences_prototype.ini"
        if ancien.exists():
            prefs, avant = self._lire(self.fichier), self._lire(ancien)
            manquantes = {k: v for k, v in avant.items() if k in self.PROPRES_AU_PROTOTYPE and k not in prefs}
            if manquantes:
                prefs.update(manquantes)
                self._ecrire(prefs)

    def _ecrire(self, prefs):
        try:
            self.fichier.parent.mkdir(parents=True, exist_ok=True)
            self.fichier.write_text("".join(f"{k}={v}\n" for k, v in prefs.items()), encoding="utf-8")
        except OSError:
            pass                                              # préférence perdue, sans gravité

    def tout(self):
        return self._lire(self.fichier)

    @staticmethod
    def _lire(fichier):
        try:
            return {k.strip(): v.strip() for k, v in (l.split("=", 1) for l in
                                                         fichier.read_text(encoding="utf-8").splitlines() if "=" in l)}
        except OSError:
            return {}

    def get(self, cle, defaut=None):
        return self._lire(self.fichier).get(cle, defaut)

    def set(self, cle, valeur):
        prefs = self._lire(self.fichier)
        prefs[cle] = str(valeur)
        self._ecrire(prefs)


# ---------------------------------------------------------------- randomizer.ini (lu par la DLL au lancement)
INTERFACE = ("randomizer_interface.ini", "Interface")        # réglages du menu en jeu, écrits aussi par la DLL


def lire_ini(dossier, cle, ou=("randomizer.ini", "Randomizer")):
    ini, entete = Path(dossier) / ou[0], f"[{ou[1]}]"
    section = False
    try:
        lignes = ini.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    for ligne in lignes:
        l = ligne.strip()
        if l.startswith("["):
            section = l.lower() == entete.lower()
        elif section and not l.startswith(";") and "=" in l and l.split("=", 1)[0].strip().lower() == cle.lower():
            return l.split("=", 1)[1].strip()
    return None


def ecrire_ini(dossier, cle, valeur, ou=("randomizer.ini", "Randomizer")):
    """Règle (ou retire si None) une option de [Randomizer] (ou d'un autre fichier : « ou »), le reste du fichier intact (fins de ligne CRLF)."""
    if jeu_lance():
        raise JeuLance()
    ini, entete = Path(dossier) / ou[0], f"[{ou[1]}]"
    lignes = ini.read_text(encoding="utf-8", errors="replace").splitlines() if ini.exists() else []
    if not any(l.strip().lower() == entete.lower() for l in lignes):
        lignes = [entete] + lignes
    sortie, section, fait = [], False, False
    for ligne in lignes:
        l = ligne.strip()
        if l.startswith("["):
            if section and not fait and valeur is not None:
                sortie.append(f"{cle}={valeur}")
                fait = True
            section = l.lower() == entete.lower()
        elif section and not l.startswith(";") and "=" in l and l.split("=", 1)[0].strip().lower() == cle.lower():
            if valeur is not None and not fait:
                sortie.append(f"{cle}={valeur}")
                fait = True
            continue
        sortie.append(ligne)
    if section and not fait and valeur is not None:
        sortie.append(f"{cle}={valeur}")
    ini.write_text("\r\n".join(sortie) + "\r\n", encoding="utf-8", newline="")


TEXTES_DISCORD = {"menu": "discord_menu", "d0": "diff_Facile", "d1": "diff_Normal", "d2": "diff_Difficile",
                  "d3": "diff_Très facile", "ennemis": "discord_ennemis", "bouton": "discord_bouton"}


def ecrire_textes_discord(dossier, langue):
    """Textes de l'activité Discord pour la DLL, dans la langue de l'application : « clé<TAB>texte » (UTF-8)."""
    from textes import tr
    fichier = Path(dossier) / "randomizer_discord_textes.txt"
    contenu = "".join(f"{cle}\t{tr(texte, langue)}\n" for cle, texte in TEXTES_DISCORD.items()).encode("utf-8")
    try:
        if (fichier.exists() and fichier.read_bytes() == contenu) or jeu_lance():
            return
        fichier.write_bytes(contenu)
    except OSError:
        pass


def commande_client():
    """Ligne de commande du client Archipelago invisible : cette appli (exe ou script), avec --archipelago."""
    import steam_raccourci
    exe, _d, options = steam_raccourci.commande_appli(POINT_ENTREE)
    return " ".join(x for x in (f'"{exe}"', options, "--archipelago") if x)


def ecrire_commande_archipelago(dossier):
    """CommandeArchipelago= de randomizer.ini : ce que la DLL lance quand on se connecte depuis le menu en jeu, même si
    Archipelago n'a jamais été activé dans l'appli. Pas sous Linux : là, c'est l'option de lancement Steam."""
    if not SOUS_WINDOWS or SOUS_WINE:
        return
    try:
        commande = commande_client()
        if lire_ini(dossier, "CommandeArchipelago") != commande:
            ecrire_ini(dossier, "CommandeArchipelago", commande)
    except (OSError, JeuLance):
        pass


def dernier_yaml(prefs):
    """Dernier .yaml créé (Path), ou None."""
    dernier = Path(prefs.get("ap_yaml", "") or ".")
    if dernier.is_file():
        return dernier
    fichiers = sorted(DOSSIER_YAML.glob("*.yaml"), key=lambda f: f.stat().st_mtime) if DOSSIER_YAML.is_dir() else []
    return fichiers[-1] if fichiers else None


def finir_activation_archipelago(dossier):
    """Après une connexion réussie (dans l'appli, ou en jeu une fois le jeu fermé) : messages, icônes, client lancé
    avec le jeu."""
    ecrire_ini(dossier, "MessagesJeu", "1")
    import icones_jeu
    icones_jeu.fabriquer(dossier)
    if SOUS_WINDOWS:
        ecrire_ini(dossier, "ClientArchipelago", commande_client())


_interface_faite, _verrou_interface = {}, threading.Lock()


def ecrire_interface(dossier, langue):
    """Textes et icônes de l'interface en jeu (menu, tracker, messages), sauf si le joueur l'a coupée. Dans un fil."""
    with _verrou_interface:                  # appelée à chaque relecture de l'état du jeu : écrite une fois
        if _interface_faite.get(str(dossier)) == langue or lire_ini(dossier, "MenuJeu") == "0":
            return
        import textes_interface
        if textes_interface.ecrire(dossier, langue):
            _interface_faite[str(dossier)] = langue


class JeuLance(Exception):
    """Le jeu tourne : on ne touche pas à son dossier (il réécrit ses fichiers et garde la DLL ouverte)."""


def jeu_lance():
    import qualite_vie
    return qualite_vie.jeu_lance()


# ---------------------------------------------------------------- état du jeu (calculé dans un fil)
_hash_cache = {}


def version_ok(dossier):
    exe = Path(dossier) / "bhd.exe"
    try:
        st = exe.stat()
    except OSError:
        return False
    cle = (str(exe), st.st_size, st.st_mtime)
    if cle not in _hash_cache:
        ok = st.st_size == TAILLE_BHD_EXE
        if ok:
            h = hashlib.sha256()
            with open(exe, "rb") as f:
                for bloc in iter(lambda: f.read(1 << 20), b""):
                    h.update(bloc)
            ok = h.hexdigest().upper() == SHA256_BHD_EXE
        _hash_cache[cle] = ok
    return _hash_cache[cle]


def est_notre_dll(chemin):
    try:
        contenu = Path(chemin).read_bytes()
    except OSError:
        return False
    return b"Resident Evil HD Remaster Randomizer" in contenu or b"Randomizer RE HD" in contenu


@dataclass
class EtatJeu:
    dossier: str = ""
    trouve: bool = False
    dll: str = "absente"          # absente | ok | ancienne | etrangere
    version_ok: bool = True
    seed: tuple = None            # (graine, armes) ou None
    releve: bool = False
    dinput8: bool = False
    tourne: bool = False

    @property
    def pret(self):
        return self.trouve and self.dll == "ok"


def etat_jeu(dossier):
    """Photographie de l'état du jeu (lecture seule ; ~0,1 s la première fois pour le SHA-256 de bhd.exe)."""
    import generateur_seed as gen
    d = Path(dossier) if dossier else None
    if not d or not (d / "bhd.exe").exists():
        return EtatJeu(dossier=dossier or "")
    dll, fournie = d / "xinput1_4.dll", ressource("xinput1_4.dll")
    if not dll.exists():
        etat_dll = "absente"
    elif not est_notre_dll(dll):
        etat_dll = "etrangere"
    else:
        try:
            a_jour = fournie is None or dll.read_bytes() == fournie.read_bytes()
        except OSError:
            a_jour = True
        etat_dll = "ok" if a_jour else "ancienne"
    return EtatJeu(dossier=str(d), trouve=True, dll=etat_dll, version_ok=version_ok(d),
                   seed=gen.seed_installee(d), releve=lire_ini(d, "Releve") == "1",
                   dinput8=(d / "dinput8.dll").exists(), tourne=jeu_lance())


def trouver_jeu():
    import generateur_seed as gen
    jeu = gen.trouver_dossier_jeu()
    return str(jeu) if jeu else ""


# ---------------------------------------------------------------- actions sur le dossier du jeu
def installer_dll(dossier):
    """Copie la DLL et fabrique les modèles faits maison (comme l'appli). Refuse si le jeu tourne."""
    if jeu_lance():
        raise JeuLance()
    import importlib
    cible = Path(dossier) / "xinput1_4.dll"
    shutil.copyfile(ressource("xinput1_4.dll"), cible)
    # chaque module est chargé DANS le try : un module qui manque (numpy absent des versions Linux et Deck, Jojo,
    # 22/12/2026) ne doit jamais empêcher la copie de la DLL
    for module in ("modeles_sol", "modele_archipelago", "icones_jeu"):
        try:
            importlib.import_module(module).fabriquer(dossier)
        except Exception as e:    # sans eux, le jeu marche : la DLL garde les modèles du jeu
            print(f"{module} : {type(e).__name__} {e}", file=sys.stderr)
    return cible


def _modules_embarques():         # jamais appelée : montre à PyInstaller les modules chargés par leur nom ci-dessus
    import icones_jeu, modele_archipelago, modeles_sol  # noqa: E401, F401


def copier_texte(fenetre, texte):
    """Presse-papiers (Tk). update : sous Linux, la copie n'est annoncée aux autres programmes qu'à ce moment-là."""
    fenetre.clipboard_clear()
    fenetre.clipboard_append(texte)
    fenetre.update()


def retirer_dll(dossier):
    if jeu_lance():
        raise JeuLance()
    import modele_archipelago
    import modeles_sol
    import musiques_jeu
    import sons_jeu
    dll = Path(dossier) / "xinput1_4.dll"
    if not est_notre_dll(dll):
        raise PermissionError("pas_notre_dll")
    dll.unlink()
    for retire in (modeles_sol.retirer, modele_archipelago.retirer, musiques_jeu.retirer,
                   sons_jeu.retirer):
        try:
            retire(dossier)
        except OSError:
            pass


def retirer_seed(dossier):
    if jeu_lance():
        raise JeuLance()
    import generateur_seed as gen
    (Path(dossier) / gen.NOM_SEED_JEU).unlink(missing_ok=True)


def installer_fichiers_ennemis(dossier, progres=None):
    """Extrait les fichiers des ennemis depuis les archives du jeu (fichiers_ennemis.py). Refuse si le jeu tourne."""
    if jeu_lance():
        raise JeuLance()
    import fichiers_ennemis
    return fichiers_ennemis.installer(dossier, progres)


def retirer_fichiers_ennemis(dossier):
    if jeu_lance():
        raise JeuLance()
    import fichiers_ennemis
    return fichiers_ennemis.retirer(dossier)


def etat_fichiers_ennemis(dossier):
    """(présents, total), ou None si la liste manque ou si le dossier du jeu n'est pas connu."""
    try:
        import fichiers_ennemis
        return fichiers_ennemis.etat(dossier) if dossier else None
    except (OSError, ValueError, ImportError):
        return None


def ouvrir(chemin):
    if SOUS_WINDOWS:
        os.startfile(chemin)
    else:
        subprocess.Popen(["xdg-open", str(chemin)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def montrer_fichier(chemin):
    """Ouvre le dossier avec le fichier sélectionné (Explorateur), sinon juste le dossier."""
    chemin = Path(chemin)
    try:
        if SOUS_WINDOWS and not SOUS_WINE:
            subprocess.Popen(["explorer", "/select,", str(chemin)])
            return
    except OSError:
        pass
    ouvrir(chemin.parent)
