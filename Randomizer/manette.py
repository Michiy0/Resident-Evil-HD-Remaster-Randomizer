"""Lecture de la manette pour l'appli (08/12/2026, demande de Jojo : « un vrai support manette »).

Sans dépendance :
  Windows : XInput (xinput1_4.dll de System32, chargée par son chemin complet : l'appli embarque aussi notre
            xinput1_4.dll pour le jeu, qu'il ne faut surtout pas charger ici) ;
  Linux   : périphériques evdev /dev/input/event* qui ont un bouton A (BTN_SOUTH), lus sans attente. Sur Steam Deck,
            c'est la manette virtuelle de Steam Input (type Xbox 360).

lire() renvoie un état simple, le même partout :
  {"A", "B", "X", "Y", "LB", "RB", "BACK", "START", "HAUT", "BAS", "GAUCHE", "DROITE" : bool,
   "LX", "LY", "RX", "RY" : -1..1 (Y vers le bas positif), "LT", "RT" : 0..1}
ou None si aucune manette n'est branchée.
"""
import os
import struct
import sys
import time

BOUTONS = ("A", "B", "X", "Y", "LB", "RB", "BACK", "START", "HAUT", "BAS", "GAUCHE", "DROITE")


def etat_vide():
    e = dict.fromkeys(BOUTONS, False)
    e.update(LX=0.0, LY=0.0, RX=0.0, RY=0.0, LT=0.0, RT=0.0)
    return e


# ------------------------------------------------------------------ Windows : XInput

class _XInput:
    MASQUES = {"HAUT": 0x0001, "BAS": 0x0002, "GAUCHE": 0x0004, "DROITE": 0x0008, "START": 0x0010,
               "BACK": 0x0020, "LB": 0x0100, "RB": 0x0200, "A": 0x1000, "B": 0x2000, "X": 0x4000, "Y": 0x8000}

    def __init__(self):
        import ctypes

        class Pad(ctypes.Structure):
            _fields_ = [("boutons", ctypes.c_ushort), ("lt", ctypes.c_ubyte), ("rt", ctypes.c_ubyte),
                        ("lx", ctypes.c_short), ("ly", ctypes.c_short), ("rx", ctypes.c_short),
                        ("ry", ctypes.c_short)]

        class Etat(ctypes.Structure):
            _fields_ = [("paquet", ctypes.c_uint), ("pad", Pad)]

        systeme = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
        self.dll = None
        for nom in ("xinput1_4.dll", "xinput9_1_0.dll", "xinput1_3.dll"):
            try:
                self.dll = ctypes.WinDLL(os.path.join(systeme, nom))
                break
            except OSError:
                continue
        if self.dll is None:
            raise OSError("XInput absent")
        self.Etat, self.ctypes = Etat, ctypes
        self.dll.XInputGetState.argtypes = (ctypes.c_uint, ctypes.POINTER(Etat))
        self.dll.XInputGetState.restype = ctypes.c_uint
        self.absents_jusqu_a = [0.0] * 4        # un emplacement vide coûte cher à interroger : pas plus d'1 fois/s

    def lire(self):
        sortie, trouve = etat_vide(), False
        maintenant = time.monotonic()
        for i in range(4):
            if maintenant < self.absents_jusqu_a[i]:
                continue
            e = self.Etat()
            if self.dll.XInputGetState(i, self.ctypes.byref(e)) != 0:
                self.absents_jusqu_a[i] = maintenant + 1.0
                continue
            trouve = True
            p = e.pad
            for nom, masque in self.MASQUES.items():
                sortie[nom] = sortie[nom] or bool(p.boutons & masque)
            for nom, v in (("LX", p.lx / 32767), ("LY", -p.ly / 32767), ("RX", p.rx / 32767), ("RY", -p.ry / 32767),
                           ("LT", p.lt / 255), ("RT", p.rt / 255)):
                if abs(v) > abs(sortie[nom]):
                    sortie[nom] = max(-1.0, min(1.0, v))
        return sortie if trouve else None


# ------------------------------------------------------------------ journal (diagnostic, Steam Deck)

# Jojo (08/12/2026, test-deck-3) : sur le Deck, la croix marchait mais ni les gâchettes ni LB/RB. Pour savoir ce que
# le système envoie vraiment, l'appli note dans journal_manette.txt (à côté de l'appli) les périphériques trouvés et
# la première fois qu'elle voit chaque bouton ou axe.
JOURNAL = None
_lignes_journal = 0


def journal(texte):
    global _lignes_journal
    if not JOURNAL or _lignes_journal > 600:
        return
    _lignes_journal += 1
    try:
        with open(JOURNAL, "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + texte + "\n")
    except OSError:
        pass


# ------------------------------------------------------------------ Linux : evdev

EV_KEY, EV_ABS = 0x01, 0x03
BTN_SOUTH = 0x130
TOUCHES = {0x130: "A", 0x131: "B", 0x133: "X", 0x134: "Y", 0x136: "LB", 0x137: "RB", 0x13a: "BACK", 0x13b: "START",
           0x220: "HAUT", 0x221: "BAS", 0x222: "GAUCHE", 0x223: "DROITE",
           0x138: "LT_NUM", 0x139: "RT_NUM"}            # gâchettes numériques (BTN_TL2 / BTN_TR2)
# Gâchettes analogiques : ABS_Z / ABS_RZ (manette virtuelle de Steam, Xbox), ABS_BRAKE / ABS_GAS, et ABS_HAT2Y /
# ABS_HAT2X (manette du Steam Deck vue par le pilote hid-steam du noyau)
AXES = {0x00: "LX", 0x01: "LY", 0x03: "RX", 0x04: "RY", 0x02: "LT", 0x05: "RT", 0x0a: "LT", 0x09: "RT",
        0x15: "LT", 0x14: "RT", 0x10: "CROIX_X", 0x11: "CROIX_Y"}
FORMAT_EVENEMENT = "llHHi"
TAILLE_EVENEMENT = struct.calcsize(FORMAT_EVENEMENT)


def _manettes_linux():
    """[(chemin /dev/input/eventN, nom)] des périphériques qui ont un bouton A (d'après /proc/bus/input/devices)."""
    try:
        texte = open("/proc/bus/input/devices", encoding="utf-8", errors="replace").read()
    except OSError:
        return []
    trouves = []
    for bloc in texte.split("\n\n"):
        evenement, touches, nom = None, None, "?"
        for ligne in bloc.splitlines():
            if ligne.startswith("N: Name="):
                nom = ligne.split("=", 1)[1].strip().strip('"')
            elif ligne.startswith("H: Handlers="):
                for h in ligne.split("=", 1)[1].split():
                    if h.startswith("event"):
                        evenement = h
            elif ligne.startswith("B: KEY="):
                touches = ligne.split("=", 1)[1].split()
        if evenement and touches:
            mots = list(reversed(touches))                    # le mot de poids faible est à la fin
            taille = 64 if sys.maxsize > 2 ** 32 else 32
            index, bit = divmod(BTN_SOUTH, taille)
            if index < len(mots) and int(mots[index], 16) >> bit & 1:
                trouves.append(("/dev/input/" + evenement, nom))
    return trouves


class _PeripheriqueLinux:
    def __init__(self, chemin, nom="?"):
        import fcntl
        self.chemin, self.nom = chemin, nom
        self.fd = os.open(chemin, os.O_RDONLY | os.O_NONBLOCK)
        self.etat = etat_vide()
        self.bornes = {}
        self.vus = set()
        for code in AXES:
            tampon = bytearray(24)
            try:
                fcntl.ioctl(self.fd, 0x80184540 + code, tampon)   # EVIOCGABS(code) : valeur, min, max, …
                valeur, mini, maxi = struct.unpack_from("iii", tampon)
                if maxi > mini:
                    self.bornes[code] = [mini, maxi]
                    self._axe(code, valeur)
            except OSError:
                pass
        journal(f"ouvert {chemin} « {nom} » ; axes connus : "
                + ", ".join(f"{c:#x}={AXES[c]} [{b[0]}..{b[1]}]" for c, b in sorted(self.bornes.items())))

    def _axe(self, code, valeur):
        nom = AXES[code]
        if code not in self.bornes:                 # plage inconnue : apprise au fil des valeurs vues
            self.bornes[code] = [0, 255] if nom in ("LT", "RT") else [-32768, 32767]
        b = self.bornes[code]
        b[0], b[1] = min(b[0], valeur), max(b[1], valeur)
        mini, maxi = b
        if nom in ("LT", "RT"):
            self.etat[nom] = (valeur - mini) / (maxi - mini)
        elif nom == "CROIX_X":
            self.etat["GAUCHE"], self.etat["DROITE"] = valeur < 0, valeur > 0
        elif nom == "CROIX_Y":
            self.etat["HAUT"], self.etat["BAS"] = valeur < 0, valeur > 0
        else:
            self.etat[nom] = max(-1.0, min(1.0, (2 * (valeur - mini) / (maxi - mini)) - 1))

    def lire(self):
        """Vide les événements en attente. Renvoie False si le périphérique a disparu."""
        while True:
            try:
                donnees = os.read(self.fd, TAILLE_EVENEMENT * 64)
            except BlockingIOError:
                return True
            except OSError:
                return False
            if not donnees:
                return True
            for i in range(0, len(donnees) - TAILLE_EVENEMENT + 1, TAILLE_EVENEMENT):
                _, _, genre, code, valeur = struct.unpack_from(FORMAT_EVENEMENT, donnees, i)
                if genre not in (EV_KEY, EV_ABS):
                    continue
                if (genre, code) not in self.vus and (genre == EV_KEY or abs(valeur) > 1000 or code in AXES):
                    self.vus.add((genre, code))
                    connu = (TOUCHES if genre == EV_KEY else AXES).get(code, "non utilisé")
                    journal(f"{self.chemin} : {'bouton' if genre == EV_KEY else 'axe'} {code:#x} = {valeur} "
                            f"({connu})")
                if genre == EV_KEY and code in TOUCHES:
                    nom = TOUCHES[code]
                    if nom in ("LT_NUM", "RT_NUM"):
                        self.etat[nom[:2]] = 1.0 if valeur else 0.0
                    else:
                        self.etat[nom] = valeur != 0
                elif genre == EV_ABS and code in AXES:
                    self._axe(code, valeur)

    def fermer(self):
        try:
            os.close(self.fd)
        except OSError:
            pass


class _Evdev:
    def __init__(self):
        self.peripheriques = {}
        self.refuses = set()
        self.prochaine_recherche = 0.0

    def lire(self):
        maintenant = time.monotonic()
        if maintenant >= self.prochaine_recherche:          # manettes branchées après coup
            self.prochaine_recherche = maintenant + 3.0
            for chemin, nom in _manettes_linux():
                if chemin not in self.peripheriques and chemin not in self.refuses:
                    try:
                        self.peripheriques[chemin] = _PeripheriqueLinux(chemin, nom)
                    except OSError as e:
                        self.refuses.add(chemin)
                        journal(f"illisible {chemin} « {nom} » : {e}")
        for chemin, p in list(self.peripheriques.items()):
            if not p.lire():
                journal(f"débranché {chemin}")
                p.fermer()
                del self.peripheriques[chemin]
        if not self.peripheriques:
            return None
        # plusieurs périphériques (ex. Steam Deck : manette virtuelle de Steam + manette du noyau) : on les fusionne
        # (bouton appuyé sur l'un ou l'autre, axe le plus poussé) ; un même appui vu deux fois ne compte qu'une fois
        sortie = etat_vide()
        for p in self.peripheriques.values():
            for cle, v in p.etat.items():
                if isinstance(v, bool):
                    sortie[cle] = sortie[cle] or v
                elif abs(v) > abs(sortie[cle]):
                    sortie[cle] = v
        return sortie


class Manette:
    def __init__(self):
        self.source = None
        try:
            self.source = _XInput() if sys.platform == "win32" else _Evdev()
        except (OSError, AttributeError, ImportError) as e:
            journal(f"pas de lecture de manette : {e}")
            self.source = None
        journal(f"lecture de la manette : {type(self.source).__name__ if self.source else 'aucune'}")

    def lire(self):
        if self.source is None:
            return None
        try:
            return self.source.lire()
        except (OSError, ValueError, struct.error) as e:
            journal(f"erreur de lecture : {e}")
            return None
