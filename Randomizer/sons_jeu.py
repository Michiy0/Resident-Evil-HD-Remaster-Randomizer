"""Bruitages aléatoires et bruitages personnels (27/12/2026, idée de Jojo) : ennemis, armes, portes et décors, chacun à part.
À part des seeds, comme musiques_jeu.py.

Les sons sont dans les archives nativePC/arcPC/sound/se : une banque (SBKR) dit quels fichiers .xsew charger, et une liste de
demandes (SRQR) dit quand les jouer. Rien de cela n'est modifié : on copie depuis le jeu du joueur les sons qui servent de
remplaçants dans nativePC/sound/se/zr, et randomizer_sons.txt dit à la DLL lequel charger à la place de quel autre.

Les bruitages du joueur sont convertis au même format (MS ADPCM, une voie) et posés au même endroit, sous le nom p000, p001... p00a

Ne changent jamais : les pas, les menus, les bruits et la voix du personnage, et les sons en boucle."""
import random
import re
import struct
import zlib
from pathlib import Path

import musiques_jeu
from musiques_jeu import FREQUENCE, MauvaisFichier

np = musiques_jeu.np

FAMILLES = ("ennemis", "armes", "decors")
FICHIER_JEU = "randomizer_sons.txt"                # lu par la DLL au lancement
ENTETE = "# Resident Evil HD Remaster Randomizer : bruitages"
ARCHIVES = Path("nativePC") / "arcPC" / "sound" / "se"
COPIES = Path("nativePC") / "sound" / "se" / "zr" / "wav"
PREFIXE = "sound\\se\\"
T_ONDE, T_BANQUE, T_DEMANDES = 0x724DF879, 0x15D782FB, 0x1BCC4966
DEMANDES_PAS = 18                                  # dans une pièce, les 18 premières demandes : les pas, selon le sol
VOISINS = 40                                       # un son est remplacé par un autre de durée proche : un parmi 40
DUREE_MIN, DUREE_MAX = 0.05, 20                    # secondes, bruitages du joueur
NIVEAU = -20.0                                     # volume des bruitages du joueur (dB), comme la plupart de ceux du jeu
NOTRE_NOM = re.compile(r"\d{4}|p[0-9a-z]{3}", re.ASCII)          # nos fichiers dans le dossier du jeu ; p... : bruitages du joueur
NOM_SON = re.compile(r"(em|wep|r\d)\\\w+\\wav\\\w+", re.ASCII)   # em\em00\wav\19
CHIFFRES = "0123456789abcdefghijklmnopqrstuvwxyz"
PART_DECORS = 3                                    # décors : un son sur 3 sert de remplaçant (sinon plus de 60 Mo de copies)


def _archive(chemin):
    """[(nom, type, données)] d'une archive du jeu."""
    d = Path(chemin).read_bytes()
    if d[:4] != b"ARC\0":
        raise ValueError(f"pas une archive ARC : {chemin}")
    for i in range(struct.unpack_from("<H", d, 6)[0]):
        e = d[8 + i * 80:88 + i * 80]
        type_, taille, _, pos = struct.unpack_from("<IIII", e, 64)
        if type_ in (T_ONDE, T_BANQUE, T_DEMANDES):
            yield e[:64].split(b"\0")[0].decode("ascii"), type_, zlib.decompress(d[pos:pos + taille])


def _mesurer(onde):
    """(durée en secondes, en boucle ?) d'un fichier .xsew (WAV)."""
    pos, debit, taille, boucle = 12, 0, 0, False
    while pos + 8 <= len(onde):
        nom, n = struct.unpack_from("<4sI", onde, pos)
        if nom == b"fmt ":
            debit = struct.unpack_from("<I", onde, pos + 16)[0]
        elif nom == b"data":
            taille = n
        elif nom == b"smpl" and n >= 52:
            boucle = struct.unpack_from("<I", onde, pos + 8 + 48)[0] > 0       # fin de la boucle
        pos += 8 + n + (n & 1)
    return (taille / debit if debit else 0), boucle


def _pas(banque, demandes):
    """Chemins des bruits de pas d'une pièce."""
    n, ondes = struct.unpack_from("<II", banque, 8)
    liens, pos, chemins = [struct.unpack_from("<II", banque, 0x14 + i * 12) for i in range(n)], 0x14 + n * 12, []
    for _ in range(ondes):
        fin = banque.index(b"\0", pos)
        chemins.append(banque[pos:fin].decode("ascii"))
        pos = fin + 1 + 0x50
    par_numero = {ident & 0xFFFF: chemins[i] for ident, i in liens}
    pas = set()
    for i in range(struct.unpack_from("<I", demandes, 8)[0]):
        d = 0x34 + i * 0x84
        if struct.unpack_from("<H", demandes, d)[0] < DEMANDES_PAS and struct.unpack_from("<I", demandes, d + 0x10)[0] == 0:
            pas.add(par_numero.get(struct.unpack_from("<H", demandes, d + 0x1E)[0]))
    return pas - {None}


def lire(dossier, familles):
    """{famille: {chemin du son: (durée, données)}}, sans ceux qui ne changent jamais."""
    base = Path(dossier) / ARCHIVES
    ou = {"ennemis": ["em/*.arc"], "armes": ["wep/*.arc"], "decors": ["eng/r?/*.arc", "jpn/r?/*.arc"]}
    resultat = {}
    for famille in familles:
        sons, pas = {}, set()
        fichiers = [f for motif in ou[famille] for f in sorted(base.glob(motif))]
        if not fichiers:
            raise FileNotFoundError(str(base))
        for f in fichiers:
            banque = demandes = None
            for nom, type_, donnees in _archive(f):
                if type_ == T_BANQUE:
                    banque = donnees
                elif type_ == T_DEMANDES:
                    demandes = donnees
                elif nom not in sons:
                    duree, boucle = _mesurer(donnees)
                    if not boucle:
                        sons[nom] = duree, donnees
            if famille == "decors" and banque and demandes:
                pas |= _pas(banque, demandes)
        resultat[famille] = {n: s for n, s in sons.items() if n not in pas}
    return resultat


def catalogue(dossier):
    """{famille: {groupe: [(son, durée)]}} pour choisir à la main ; groupe : « em00 », « wep02 », « r105 » (pièce). Les sons
    propres à la version japonaise (..._J) suivent celui de l'autre version : pas montrés."""
    resultat = {}
    for famille, sons in lire(dossier, FAMILLES).items():
        groupes = resultat[famille] = {}
        for nom in sorted(sons, key=lambda n: (n.split("\\")[3], int(re.sub(r"\D", "", n.split("\\")[-1]) or 0))):
            if not nom.endswith("_J"):
                groupes.setdefault(nom.split("\\")[3], []).append((nom[len(PREFIXE):], sons[nom][0]))
    return resultat


def lire_un(dossier, son):
    """Données d'un son du jeu (« em\\em00\\wav\\19 »), pour l'écouter."""
    famille, groupe = son.split("\\")[:2]
    base = Path(dossier) / ARCHIVES
    for nom, _, donnees in _archive((base if famille in ("em", "wep") else base / "eng") / famille / f"{groupe}.arc"):
        if nom == PREFIXE + son:
            return donnees
    raise FileNotFoundError(son)


# --------------------------------------------------------------------------------------------------- bruitages du joueur
_COEF = ((256, 0), (512, -256), (0, 0), (192, 64), (240, 0), (460, -208), (392, -232))         # table du format MS ADPCM
_ADAPTE = (230, 230, 230, 230, 307, 409, 512, 614, 768, 614, 512, 409, 307, 230, 230, 230)
_BLOC, _TAILLE = 128, 70                           # échantillons et octets par bloc, comme les sons du jeu


def _adpcm(x):
    """MS ADPCM une voie. Chaque bloc est indépendant : tous calculés ensemble, avec les 7 réglages ; le meilleur est gardé."""
    x = np.concatenate([x, np.zeros(-len(x) % _BLOC, x.dtype)]).reshape(-1, _BLOC).astype(np.int64)
    adapte, tous = np.array(_ADAPTE), []
    for c1, c2 in _COEF:
        s2, s1 = x[:, 0].copy(), x[:, 1].copy()                                # s1 : le plus récent
        prevu = (x[:, 1:4] * c1 + x[:, 0:3] * c2) >> 8
        delta = np.clip(np.abs(x[:, 2:5] - prevu).mean(1).astype(np.int64) // 3, 16, 32767)
        depart, erreur, codes = delta.copy(), np.zeros(len(x)), np.zeros((len(x), _BLOC - 2), np.uint8)
        for i in range(2, _BLOC):
            p = (s1 * c1 + s2 * c2) >> 8
            n = np.clip(np.rint((x[:, i] - p) / delta), -8, 7).astype(np.int64)
            s2, s1 = s1, np.clip(p + n * delta, -32768, 32767)
            erreur += (x[:, i] - s1) ** 2.0
            codes[:, i - 2] = n & 15
            delta = np.maximum(adapte[n & 15] * delta >> 8, 16)
        tous.append((erreur, depart, codes))
    choisi = np.argmin([t[0] for t in tous], 0)
    ligne = np.arange(len(x))
    depart = np.array([t[1] for t in tous])[choisi, ligne]
    codes = np.array([t[2] for t in tous])[choisi, ligne]
    blocs = np.zeros((len(x), _TAILLE), np.uint8)
    blocs[:, 0] = choisi
    for debut, v in ((1, depart), (3, x[:, 1]), (5, x[:, 0])):
        blocs[:, debut:debut + 2] = v.astype("<i2").view(np.uint8).reshape(-1, 2)
    blocs[:, 7:] = codes[:, ::2] << 4 | codes[:, 1::2]
    return blocs.tobytes()


def convertir(source, cible):
    """Convertit un fichier du joueur au format des bruitages du jeu. Renvoie le nombre d'échantillons."""
    x = musiques_jeu.lire_fichier(source, DUREE_MIN, DUREE_MAX).mean(1)
    x = x * musiques_jeu.gain(x, NIVEAU, FREQUENCE // 20)
    temporaire = Path(cible).with_suffix(".tmp")
    temporaire.write_bytes(_fichier(_adpcm(np.rint(x * 32767).astype(np.int16))))
    temporaire.replace(cible)
    return len(x)


def _fichier(donnees):
    """Fichier .xsew complet autour de blocs MS ADPCM."""
    # mêmes morceaux, dans le même ordre, que les fichiers du jeu
    fmt = struct.pack("<HHIIHHHHH", 2, 1, FREQUENCE, FREQUENCE * _TAILLE // _BLOC, _TAILLE, 4, 32, _BLOC, 7)
    fmt += b"".join(struct.pack("<hh", *c) for c in _COEF)
    smpl = struct.pack("<15I", 0, 0, 1000000000 // FREQUENCE, 60, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0)[:60]
    corps = b"".join(n + struct.pack("<I", len(d)) + d for n, d in (
        (b"fmt ", fmt), (b"data", donnees), (b"smpl", smpl), (b"tIME", bytes.fromhex("de07091817101900")),
        (b"ver.", struct.pack("<I", 1))))
    return b"RIFF" + struct.pack("<I", len(corps) - 24) + b"WAVE" + corps


def verifier(fichier):
    """Nombre d'échantillons d'un bruitage de pack : exactement un fichier comme les nôtres, sinon ValueError."""
    donnees = fichier[78:-(68 + 16 + 12)]
    if not donnees or len(donnees) % _TAILLE or fichier != _fichier(donnees) or max(donnees[::_TAILLE]) >= len(_COEF):
        raise ValueError("format")
    n = len(donnees) // _TAILLE * _BLOC
    if n > (DUREE_MAX + 1) * FREQUENCE:
        raise ValueError("durée")
    return n


class Bibliotheque(musiques_jeu.Bibliotheque):
    extension = ".xsew"
    convertir = staticmethod(convertir)

    @staticmethod
    def se_choisit(nom):
        return bool(NOM_SON.fullmatch(nom))


# ------------------------------------------------------------------------------------------------------------- tirage
def tirer(sons, rng=None, part=1):
    """{chemin: chemin joué à la place}, jamais lui-même, de durée proche ; part : un son sur « part » sert de remplaçant."""
    rng = rng or random.Random()
    ordre = sorted(sons, key=lambda n: (sons[n][0], n))
    groupes = [ordre[i:i + VOISINS] for i in range(0, len(ordre), VOISINS)]
    if len(groupes) > 1 and len(groupes[-1]) < VOISINS // 2:
        reste = groupes.pop()
        groupes[-1] += reste
    choix = {}
    for g in groupes:
        if len(g) < 2:
            continue
        rng.shuffle(g)
        sources = g[:max(2, -(-len(g) // part))]
        for i, n in enumerate(g):                             # décalage d'un cran : jamais lui-même
            choix[n] = sources[(i + 1) % len(sources)]
    return choix


def placer(choix, sons, perso, seules=False, rng=None):
    """Met les bruitages du joueur au hasard dans une famille : partout, ou un son sur deux ; chacun autant que les autres."""
    rng = rng or random.Random()
    places = sorted(sons)
    rng.shuffle(places)
    for i, n in enumerate(places if seules else places[:-(-len(places) // 2)]):
        if i % len(perso) == 0:
            tour = rng.sample(list(perso), len(perso))
        choix[n] = tour[i % len(perso)]


# ---------------------------------------------------------------------------------------------------- dossier du jeu
def retirer(dossier):
    """Sons d'origine : la liste et nos copies s'en vont, les fichiers du jeu n'ont jamais bougé."""
    (Path(dossier) / FICHIER_JEU).unlink(missing_ok=True)
    wav = Path(dossier) / COPIES
    if wav.is_dir():
        for f in wav.glob("*.xsew"):
            if NOTRE_NOM.fullmatch(f.stem):
                f.unlink(missing_ok=True)
        for d in (wav, wav.parent):
            try:
                d.rmdir()
            except OSError:                                   # un autre fichier dedans : pas à nous
                break


def installer(dossier, familles, rng=None, perso=(), seules=False, main=None, bibliotheque=None, japonais=True):
    """Tire les sons des familles voulues, copie les remplaçants et écrit la liste pour la DLL. Renvoie etat().
    perso : bruitages du joueur à mêler à ces familles ; main : places choisies une par une (Bibliotheque.choix).
    japonais : les voix de la version japonaise (..._J), jamais entendues dans les autres langues, servent aussi de
    remplaçants (« arigato » dans le hall, gardé pour le clin d'œil : Jojo, 27/12/2026) ; sinon, elles suivent le son de
    l'autre version."""
    dossier = Path(dossier)
    familles = [f for f in FAMILLES if f in familles]
    lus = lire(dossier, FAMILLES if main else familles)        # avant de toucher à quoi que ce soit
    choix, donnees = {}, {}
    for famille in familles:
        sons = {n: s for n, s in lus[famille].items() if japonais or not (n.endswith("_J") and n[:-2] in lus[famille])}
        tire = tirer(sons, rng, PART_DECORS if famille == "decors" else 1)
        if perso:
            placer(tire, sons, perso, seules, rng)
        tire.update({n: tire[n[:-2]] for n in lus[famille] if n not in sons and n[:-2] in tire})
        choix.update(tire)
    for sons in lus.values():
        donnees.update(sons)
    for son, ident in (main or {}).items():
        for nom in (PREFIXE + son, PREFIXE + son + "_J"):      # et celui de la version japonaise
            if nom in donnees:
                choix[nom] = ident
    retirer(dossier)
    wav = dossier / COPIES
    wav.mkdir(parents=True, exist_ok=True)
    lignes, codes, compte = [], {}, {"": 0, "p": 0}
    for nom, autre in sorted(choix.items()):
        if autre not in codes:
            genre = "" if autre in donnees else "p"
            n = compte[genre]                                 # 4 lettres, toujours : la DLL y tient
            codes[autre] = "p" + "".join(CHIFFRES[n // k % 36] for k in (1296, 36, 1)) if genre else f"{n:04}"
            compte[genre] += 1
            (wav / f"{codes[autre]}.xsew").write_bytes(
                bibliotheque.fichier(autre).read_bytes() if genre else donnees[autre][1])
        lignes.append(f"{nom[len(PREFIXE):]} {codes[autre]}")
    (dossier / FICHIER_JEU).write_text("\r\n".join([ENTETE] + sorted(lignes)) + "\r\n", encoding="ascii", newline="")
    return etat(dossier)


def etat(dossier):
    """(bruitages changés, dont ceux du joueur) ; None si rien n'est installé."""
    try:
        texte = (Path(dossier) / FICHIER_JEU).read_text(encoding="ascii", errors="replace")
    except OSError:
        return None
    mots = [l.split() for l in texte.splitlines() if l.strip() and not l.startswith("#")]
    return len(mots), sum(m[-1].startswith("p") for m in mots)
