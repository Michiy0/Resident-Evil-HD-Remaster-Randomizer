"""Pack de sons (27/12/2026) : les musiques et bruitages ajoutés par le joueur, avec les places choisies, dans un seul fichier
.zip à donner à quelqu'un d'autre. Aucun fichier du jeu dedans : seulement les sons du joueur, déjà convertis.

Un pack vient d'une autre personne : rien n'est extrait tel quel. Chaque son est relu et vérifié (format, taille, durée), les
noms de fichiers viennent de nous, et tout ce qui est inconnu est laissé de côté."""
import io
import json
import re
import zipfile

import musiques_jeu
import sons_jeu

FORMAT, VERSION = "re_hd_remaster_sons", 1
PARTIES = ("musiques", "bruits")
IDENT = re.compile(r"[0-9a-f]{16}")
TAILLE_MAX = {"musiques": 80 * 1024 * 1024, "bruits": 2 * 1024 * 1024}     # octets, un son
NOMBRE_MAX = 500                                   # sons par partie
INDEX_MAX = 4 * 1024 * 1024


class MauvaisPack(Exception):
    """Pas un pack de sons, ou fichier abîmé."""


def _verifier_musique(donnees):
    """Nombre d'échantillons d'une musique au format du jeu ; ValueError sinon."""
    with musiques_jeu.soundfile.SoundFile(io.BytesIO(donnees)) as f:
        if (f.format, f.subtype, f.samplerate, f.channels) != ("OGG", "VORBIS", musiques_jeu.FREQUENCE, musiques_jeu.CANAUX):
            raise ValueError("format")
        lus = sum(len(b) for b in f.blocks(65536, dtype="float32"))            # lue en entier : pas abîmée
        if lus != f.frames or not musiques_jeu.DUREE_MIN <= lus / musiques_jeu.FREQUENCE <= musiques_jeu.DUREE_MAX:
            raise ValueError("durée")
    return lus


VERIFIER = {"musiques": _verifier_musique, "bruits": sons_jeu.verifier}


def exporter(fichier, bibliotheques, a_la_main):
    """bibliotheques : {partie: Bibliotheque} ; a_la_main : parties réglées sur « Je choisis ». Renvoie le nombre de sons."""
    index, total = {"format": FORMAT, "version": VERSION}, 0
    temporaire = f"{fichier}.tmp"
    try:
        with zipfile.ZipFile(temporaire, "w", zipfile.ZIP_STORED) as z:       # déjà compressés
            for partie in PARTIES:
                b = bibliotheques[partie]
                sons = b.liste()
                index[partie] = {"sons": sons, "choix": b.choix(), "a_la_main": partie in a_la_main}
                for m in sons:
                    z.write(b.fichier(m["id"]), f"{partie}/{m['id']}{b.extension}")
                total += len(sons)
            z.writestr("pack.json", json.dumps(index, ensure_ascii=False, indent=1))
        musiques_jeu.os.replace(temporaire, fichier)
    finally:
        musiques_jeu.Path(temporaire).unlink(missing_ok=True)
    return total


def importer(fichier, bibliotheques):
    """Ajoute les sons du pack à ceux du joueur ; les places du pack remplacent les siennes, les autres restent.
    Renvoie {partie: {"ajoutes", "deja", "refuses", "places", "a_la_main"}}."""
    with open(fichier, "rb") as f:
        try:                                                  # tout peut manquer ou être abîmé
            z = zipfile.ZipFile(f)
            if z.getinfo("pack.json").file_size > INDEX_MAX:
                raise MauvaisPack
            index = json.loads(z.read("pack.json").decode("utf-8"))
            if index["format"] != FORMAT or index["version"] != VERSION:
                raise MauvaisPack
        except Exception as e:
            raise MauvaisPack from e
        return {partie: _importer_partie(z, partie, index.get(partie), bibliotheques[partie]) for partie in PARTIES}


def _importer_partie(z, partie, contenu, b):
    contenu = contenu if isinstance(contenu, dict) else {}
    sons = contenu.get("sons") if isinstance(contenu.get("sons"), list) else []
    choix = contenu.get("choix") if isinstance(contenu.get("choix"), dict) else {}
    r = {"ajoutes": 0, "deja": 0, "refuses": max(0, len(sons) - NOMBRE_MAX), "places": 0, "a_la_main": False}
    connus = {m["id"] for m in b.liste()}
    for m in sons[:NOMBRE_MAX]:
        ident = m.get("id") if isinstance(m, dict) else None
        if not isinstance(ident, str) or not IDENT.fullmatch(ident):
            r["refuses"] += 1
        elif ident in connus:
            r["deja"] += 1
        else:
            try:
                chemin = f"{partie}/{ident}{b.extension}"
                if z.getinfo(chemin).file_size > TAILLE_MAX[partie]:
                    raise ValueError("taille")
                donnees = z.read(chemin)
                echantillons = VERIFIER[partie](donnees)
            except Exception:                                 # absent, abîmé, autre format : seul ce son est laissé
                r["refuses"] += 1
                continue
            b.ajouter_converti(ident, _nom(m.get("nom"), ident), echantillons, donnees)
            connus.add(ident)
            r["ajoutes"] += 1
    places = {n: i for n, i in choix.items() if b.se_choisit(n) and isinstance(i, str) and i in connus}
    if places:
        b.choisir_places(places)
    r["places"], r["a_la_main"] = len(places), bool(places) and contenu.get("a_la_main") is True
    return r


def _nom(nom, defaut):
    nom = "".join(c for c in nom if c.isprintable()).strip()[:120] if isinstance(nom, str) else ""
    return nom or defaut
