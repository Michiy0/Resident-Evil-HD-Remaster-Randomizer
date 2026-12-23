"""Fichiers des ennemis (17/12/2026) : recrée l'« Enemy Swap Patch » de Benn Powell depuis le jeu du joueur.

Pour qu'une pièce puisse charger n'importe quel ennemi (ennemis aléatoires), le patch de Benn copiait dans nativePC
2 157 fichiers du jeu (modèles, textures, animations, effets, sons) sortis de ses archives .arc. On ne publie aucun
fichier de Capcom : fichiers_ennemis.json donne seulement, pour chaque fichier, l'archive du jeu qui le contient, son
nom et son type dedans et sa somme MD5 ; on l'extrait ici depuis l'installation du joueur. Les fichiers créés sont notés dans
nativePC/randomizer_ennemis.txt : « retirer » ne supprime qu'eux (jamais un fichier qui était déjà là).
Archives MT Framework (version 7) : « ARC\\0 », version (16 bits), nombre (16 bits), puis 80 octets par fichier
(nom sur 64, type, taille compressée, taille décompressée + drapeaux, position) ; contenu compressé en zlib."""
import hashlib
import json
import os
import struct
import zlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
LISTE = ICI / "fichiers_ennemis.json"
NOM_TRACE = "randomizer_ennemis.txt"


def lire_arc(donnees):
    """Toutes les entrées d'une archive en mémoire : (nom, type, contenu décompressé). Sert à l'outil de liste."""
    for nom, typ, cs, pos in _index(donnees[:8], lambda o, n: donnees[o:o + n]):
        yield nom, typ, _decompresser(donnees[pos:pos + cs])


def _index(entete, lire):
    if entete[:4] != b"ARC\0":
        raise ValueError("pas une archive ARC")
    _version, nombre = struct.unpack_from("<HH", entete, 4)
    table = lire(8, 80 * nombre)
    for i in range(nombre):
        o = 80 * i
        nom = table[o:o + 64].split(b"\0")[0].decode("latin-1")
        typ, cs, _ds, pos = struct.unpack_from("<IIII", table, o + 64)
        yield nom, typ, cs, pos


def _decompresser(brut):
    try:
        return zlib.decompress(brut)
    except zlib.error:
        return brut                     # entrée stockée sans compression


def charger_liste():
    with open(LISTE, encoding="utf-8") as f:
        return json.load(f)


def nombre_total(liste=None):
    liste = liste or charger_liste()
    return sum(len(v) for v in liste["arcs"].values())


def _native(dossier_jeu):
    return Path(dossier_jeu) / "nativePC"


def _lire_trace(native):
    fichiers, dossiers = [], []
    try:
        for ligne in (native / NOM_TRACE).read_text(encoding="utf-8").splitlines():
            genre, _, chemin = ligne.partition("\t")
            (dossiers if genre == "D" else fichiers).append(chemin) if chemin else None
    except OSError:
        pass
    return fichiers, dossiers


def etat(dossier_jeu):
    """(présents, total) : fichiers de la liste qui existent déjà dans nativePC (sans relire leur contenu)."""
    native = _native(dossier_jeu)
    liste = charger_liste()
    total = nombre_total(liste)
    if not native.is_dir():
        return 0, total
    base = str(native) + os.sep
    presents = sum(1 for v in liste["arcs"].values() for e in v if os.path.isfile(base + e[2]))
    return presents, total


def installer(dossier_jeu, progres=None):
    """Extrait les fichiers manquants. progres(fait, total) est appelé de temps en temps (dans le fil de travail).
    Renvoie un dict : crees, deja (identiques déjà là), autres (fichier différent déjà là : laissé), erreurs."""
    native = _native(dossier_jeu)
    if not native.is_dir():
        raise FileNotFoundError(str(native))
    liste = charger_liste()
    total = nombre_total(liste)
    r = {"crees": 0, "deja": 0, "autres": 0, "erreurs": []}
    fait = 0
    with open(native / NOM_TRACE, "a", encoding="utf-8", newline="\n") as trace:
        for arc, entrees in liste["arcs"].items():
            voulues = {}
            for nom, typ, chemin, md5, taille in entrees:
                cible = native / chemin
                if cible.is_file():
                    try:
                        meme = cible.stat().st_size == taille and hashlib.md5(cible.read_bytes()).hexdigest() == md5
                    except OSError:
                        meme = False
                    r["deja" if meme else "autres"] += 1
                    fait += 1
                else:
                    voulues.setdefault((nom.lower(), typ), []).append((chemin, md5))
            if voulues:
                try:
                    with open(native / arc, "rb") as f:
                        def lire(o, n):
                            f.seek(o)
                            return f.read(n)
                        index = list(_index(f.read(8), lire))
                        for nom, typ, cs, pos in index:
                            for chemin, md5 in voulues.pop((nom.lower(), typ), []):
                                donnees = _decompresser(lire(pos, cs))
                                if hashlib.md5(donnees).hexdigest() != md5:
                                    r["erreurs"].append(f"{chemin} : contenu différent dans {arc}")
                                else:
                                    cible = native / chemin
                                    for d in reversed(cible.relative_to(native).parents[:-1]):
                                        if not (native / d).is_dir():
                                            (native / d).mkdir()
                                            trace.write(f"D\t{d.as_posix()}\n")
                                    temp = cible.with_name(cible.name + ".part")
                                    temp.write_bytes(donnees)
                                    os.replace(temp, cible)
                                    trace.write(f"F\t{chemin}\n")
                                    trace.flush()
                                    r["crees"] += 1
                                fait += 1
                                if progres and fait % 50 == 0:
                                    progres(fait, total)
                except OSError as e:
                    r["erreurs"].append(f"{arc} : {e}")
                for restes in voulues.values():
                    for chemin, _md5 in restes:
                        r["erreurs"].append(f"{chemin} : absent de {arc}")
                        fait += 1
            if progres:
                progres(fait, total)
    return r


def retirer(dossier_jeu):
    """Supprime seulement les fichiers créés par installer() (et ses dossiers, s'ils sont vides). Renvoie le nombre."""
    native = _native(dossier_jeu)
    fichiers, dossiers = _lire_trace(native)
    n = 0
    for chemin in fichiers:
        try:
            (native / chemin).unlink()
            n += 1
        except FileNotFoundError:
            pass
    for d in sorted(set(dossiers), key=lambda c: c.count("/"), reverse=True):
        try:
            (native / d).rmdir()
        except OSError:
            pass                        # pas vide : quelque chose d'autre y est rangé
    (native / NOM_TRACE).unlink(missing_ok=True)
    return n
