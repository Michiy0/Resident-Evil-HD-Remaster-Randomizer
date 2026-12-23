"""Logique des portes aléatoires (23/12/2026) : traduit un mélange (melange_portes) en carte pour logique_cles, qui place
ensuite les clés et vérifie que la partie est finissable, et refuse les mélanges où l'on pourrait rester coincé.

Pour chaque côté de porte : ce qu'il faut pour SORTIR de la pièce par là, et pour ENTRER dans la pièce en arrivant par
là. None = rien ; un tuple = ces objets ; False = impossible. Dans le doute, la condition la plus stricte.
« vu_xxx » : la pièce xxx a été atteinte.
"""
import random
from collections import defaultdict, deque

import logique_cles
import melange_portes as mp

EAU = ("eau_videe",)                  # Aqua Ring vidé depuis la salle de contrôle (411)
_PAREIL = object()                    # entrer demande la même chose que sortir
# (pièce, pièce d'à côté dans le jeu d'origine) : (sortir, entrer)
COTES = {
    ("106", "31A"): ((53, "objet_mp_2"), _PAREIL),
    # poignée cassable : jamais 207 -> 10A (voir logique_cles) ; dans l'autre sens, la porte marche toujours
    ("207", "10A"): (False, None),
    ("11A", "11B"): ((53,), _PAREIL),
    ("21C", "200"): (("courant_cuisine",), _PAREIL), ("213", "200"): (("courant_cuisine",), _PAREIL),
    # trou de la salle au plafond : on y descend, mais d'en bas on n'atteint pas le reste de la pièce
    ("20C", "21A"): (None, False),
    ("300", "302"): ((67, "vu_302"), _PAREIL), ("302", "300"): ((67,), _PAREIL),
    # bassin du jardin, vidé puis rempli : passage qui se referme, jamais compté
    ("301", "302"): (False, False), ("302", "301"): (False, False),
    ("302", "307"): ((60, "vu_301"), _PAREIL),                 # cascade à arrêter
    ("305", "500"): ((51, 52), _PAREIL),
    ("307", "30B"): ((61,), _PAREIL), ("30B", "307"): ((61,), _PAREIL),
    ("309", "316"): ((122, 123, "vu_309"), _PAREIL), ("316", "309"): ((122, 123, "vu_309"), _PAREIL),
    ("30C", "30D"): (("coupe_toile",), _PAREIL),               # toile : couteau ou lance-flammes (Jojo, 23/12/2026)
    ("30D", "30F"): ((12,), None),                             # Chris seulement (voir _cote)
    ("314", "319"): (False, None),                             # trappe de la cabane
    ("317", "319"): ((107,), None),
    ("408", "40C"): (False, None),                             # double porte de la Plante 42 (Jojo, 23/12/2026)
    ("40A", "40C"): ((90,), None),
    # réserve inondée (410) : rien n'y est compté avant de vider l'eau, mais on en ressort (à vérifier en jeu)
    ("410", "40D"): (None, EAU), ("410", "411"): (None, EAU), ("410", "412"): (None, EAU),
    ("411", "410"): (EAU, _PAREIL),
    ("501", "50D"): ((97,), None),
    ("50C", "515"): (("capsule_pleine", "vu_50f"), _PAREIL),
    ("508", "50B"): (("codes_mo",), _PAREIL),
}
# Pièces coupées en deux : (pièce, pièces d'à côté) -> nom du second côté ; de ce côté, on ouvre la porte du milieu pour
# toujours
COUPEES = {"103": ("103b", {"10E", "10D", "10C", "101"}), "40D": ("40db", {"410"})}
DONS_EN_PLUS = [("411", "eau_videe", ()), (None, "codes_mo", (93, 94, 95, "vu_507", "vu_50a", "vu_510"))] + [
    (None, "coupe_toile", (x,)) for x in (12,) + logique_cles.IDS_COUTEAUX] + [
    (p, f"vu_{p}", ()) for p in ("301", "302", "309", "50f", "507", "50a", "510", "103b", "40db")]
# Liens de la logique qui ne sont pas des portes mélangées
LIENS_FIXES = [("206", "207", None), ("50d", "303", None), ("10b", "crypte", None), ("crypte", "10b", None),
               ("507", "chirurgien", None), ("chirurgien", "507", None), ("107", "11c", (62,)), ("11c", "107", None),
               ("103b", "103", None), ("103", "103b", ("vu_103b",)), ("40db", "40d", None),
               ("40d", "40db", ("vu_40db",))] + [(p, "malle", None) for p in logique_cles.PIECES_MALLE]
# Pièces d'où l'on doit pouvoir revenir au départ sans rien : sérum (100), chute de la petite bibliothèque (207)
RETOUR_LIBRE = {"100", "207"}
FUITE_MAX = 8                         # pièces à traverser, au plus, du labo principal à l'ascenseur de l'héliport


def _noeud(piece, vers):
    if piece in COUPEES and vers in COUPEES[piece][1]:
        return COUPEES[piece][0]
    return piece.lower()


def _cote(c, personnage):
    piece, vers = c[0][0].piece, c[0][0].vers
    sortir, entrer = COTES.get((piece, vers), (None, None))
    if personnage == "Jill" and (piece, vers) == ("30D", "30F"):
        sortir = None
    return _noeud(piece, vers), sortir, sortir if entrer is _PAREIL else entrer


def liaisons_libres(paires, personnage="Chris"):
    """Numéros des liaisons sans condition particulière : les seules où l'on pose une serrure à clé (une seule raison
    d'être fermée par porte, et jamais deux portes à clé entre les deux mêmes pièces)."""
    vues, libres = defaultdict(list), []
    for i, (c, d) in enumerate(paires):
        x, y = _cote(c, personnage), _cote(d, personnage)
        vues[frozenset((x[0], y[0]))].append(i)
        if x[1:] == y[1:] == (None, None):
            libres.append(i)
    seules = {l[0] for l in vues.values() if len(l) == 1}
    return [i for i in libres if i in seules]


def aretes(paires, serrures=None, personnage="Chris"):
    """Carte pour logique_cles.ARETES."""
    placard = any(x[0][0].piece == "11C" for paire in paires for x in paire)      # sa porte est mélangée comme les autres
    liste = [(a, b, c) for a, b, c in LIENS_FIXES if not (placard and "11c" in (a, b))]
    for i, (c, d) in enumerate(paires):
        code = (serrures or {}).get(i)
        for x, y in ((_cote(c, personnage), _cote(d, personnage)), (_cote(d, personnage), _cote(c, personnage))):
            if x[1] is False or y[2] is False:
                continue
            besoin = (x[1] or ()) + (y[2] or ())
            if code == 0x01:
                cond = None if personnage == "Jill" else "vieille"    # Jill : crochet de serrurier dès le départ
            elif code:
                cond = besoin + (mp.CLE_DE_SERRURE[code],)
            else:
                cond = besoin or None
            liste.append((x[0], y[0], cond))
    return liste


def _voisins(liste, libres=True, sans=()):
    v = defaultdict(set)
    for a, b, c in liste:
        if (c is None or not libres) and (a, b) not in sans:
            v[a].add(b)
    return v


def _distances(voisins, debut):
    dist, file = {debut: 0}, deque([debut])
    while file:
        a = file.popleft()
        for b in voisins[a]:
            if b not in dist:
                dist[b] = dist[a] + 1
                file.append(b)
    return dist


# Ce qui ne dépend que des pièces atteintes : condition -> pièces
EVENEMENTS = {"eau_videe": {"411"}, "courant_cuisine": {"21b"}, "capsule_pleine": {"50a"},
              "codes_mo": {"507", "50a", "510"}}


def _atteintes(liste, depart):
    """Pièces atteintes par quelqu'un qui a déjà tous les objets."""
    sorties = defaultdict(list)
    for a, b, c in liste:
        faut = set()
        for x in c if isinstance(c, tuple) else ():
            faut |= EVENEMENTS.get(x) or ({x[3:]} if isinstance(x, str) and x.startswith("vu_") else set())
        sorties[a].append((b, faut))
    vues, file, attente = {depart}, [depart], []
    while file:
        for b, faut in sorties[file.pop()]:
            attente.append((b, faut))
        reste = []
        for b, faut in attente:
            if b in vues:
                continue
            if faut <= vues:
                vues.add(b)
                file.append(b)
            else:
                reste.append((b, faut))
        attente = reste
        if not file:
            suite = [b for b, faut in attente if faut <= vues and b not in vues]
            vues.update(suite)
            file = list(dict.fromkeys(suite))
    return vues


def defauts(paires, depart, serrures=None, personnage="Chris"):
    """Ce qui rend un mélange inacceptable. Où qu'on passe, si la porte par laquelle on arrive ne se reprend pas toujours
    (condition pour sortir), il faut pouvoir revenir au départ par des portes sans condition : jamais coincé."""
    liste = aretes(paires, serrures, personnage)
    inverse = defaultdict(set)
    for a, b, c in liste:
        if c is None:
            inverse[b].add(a)
    reviennent = set(_distances(inverse, depart))
    a_risque = set(RETOUR_LIBRE)
    for paire in paires:
        for c, autre in (paire, paire[::-1]):
            noeud, sortir, _ = _cote(c, personnage)
            _, partir, revenir = _cote(autre, personnage)
            if sortir is not None or (revenir is False and partir is not False):
                a_risque.add(noeud)
    fautes = [f"retour impossible depuis {p}" for p in sorted(a_risque - reviennent)]
    # avec tous les objets, on doit pouvoir aller partout (dans un ordre possible : l'eau, le courant…)
    perdues = {x for a, b, _ in liste for x in (a, b)} - _atteintes(liste, depart)
    fautes += [f"jamais atteinte : {p}" for p in sorted(perdues)]
    # fuite finale : après le Tyran, la porte du labo vers la fontaine (500 -> 305) est condamnée
    sans = set()
    for c, d in paires:
        for x, y in ((c, d), (d, c)):
            if (x[0][0].piece, x[0][0].vers) == ("500", "305"):
                sans.add(("500", _noeud(y[0][0].piece, y[0][0].vers)))
    fuite = _distances(_voisins(liste, False, sans), "513").get("50d", 999)
    if fuite > FUITE_MAX:
        fautes.append(f"fuite finale trop longue ({fuite})")
    return fautes


def installer(paires, serrures, depart, personnage="Chris", cle_dans_malle=False):
    """Fait jouer logique_cles avec ces portes, jusqu'au prochain choisir_personnage. cle_dans_malle : la clé du placard
    attend dans la malle (option « Clé du placard », ou « Une fois de plus »)."""
    lc = logique_cles
    lc.choisir_personnage(personnage)
    lc.ARETES = aretes(paires, serrures, personnage)
    lc.DEPART = depart
    lc.DONS = [d for d in lc.DONS_JEU if d[1] != "terminal_mo"] + DONS_EN_PLUS + [(None, "capsule_pleine", (31,))] + (
        [("malle", 62, ())] if cle_dans_malle else [])
    lc.EMPLACEMENTS_COTES = {("40d", 25): "40db"}
    lc.CONDITIONS.pop(("40d", 25), None)
    lc.CONDITIONS.pop(("30b", 12), None)       # on ressort toujours par la porte de la toile (voir defauts)
    lc.CONDITIONS[("412", 30)] = EAU


def _poser_au_hasard(fiches, paires, depart, personnage, rng):
    """Pose les serrures du jeu une par une, n'importe où, chacune là où le mélange reste sans défaut. None si une
    serrure ne va nulle part."""
    permises, serrures = liaisons_libres(paires, personnage), {}
    for code in mp.serrures_du_jeu(fiches):
        choix = [i for i in permises if i not in serrures]
        rng.shuffle(choix)
        for i in choix:
            serrures[i] = code
            if not defauts(paires, depart, serrures, personnage):
                break
            del serrures[i]
        else:
            return None
    return serrures


def _serrures_en_place(paires, gardees):
    """Serrures restées sur leur porte ({(pièce, n°): code}) : {liaison : code}, et le nombre de portes qui en ont deux."""
    serrures, doubles = {}, 0
    for i, (c, d) in enumerate(paires):
        codes = [gardees[(f.piece, f.n)] for f in c[0] + d[0] if (f.piece, f.n) in gardees]
        if codes:
            serrures[i] = codes[0]
            doubles += len(codes) - 1
    return serrures, doubles


def tirer(fiches, graine, depart, personnage="Chris", serrures_aleatoires=False, essais=40):
    """(liaisons, serrures, passages internes) d'une seed : jamais coincé, toutes les serrures du jeu posées, une fois
    chacune. serrures_aleatoires : n'importe où ; sinon chacune reste sur l'une des deux portes où le jeu l'a mise."""
    for k in range(essais):
        g = f"{graine}-{k}" if k else graine
        rng = random.Random(f"poser-{g}")
        gardees = {}
        if not serrures_aleatoires:
            for a, b in mp.cotes(fiches)[0]:
                codes = {f.serrure & 0x7F for f in a + b} & set(mp.CLE_DE_SERRURE)
                if codes:
                    # 411 <-> 40E : jamais du côté de la salle de contrôle, sa seule sortie sans condition
                    # ni dans la pièce de départ : elle n'a parfois qu'une porte
                    f = rng.choice([x for x in (a, b) if (x[0].piece, x[0].vers) != ("411", "40E")
                                    and x[0].piece.lower() != depart])[0]
                    gardees[(f.piece, f.n)] = min(codes)

        def compter(liaisons):
            serrures, doubles = _serrures_en_place(liaisons, gardees)
            mal = len(set(serrures) - set(liaisons_libres(liaisons, personnage))) if serrures else 0
            return doubles + mal + len(defauts(liaisons, depart, serrures, personnage))
        try:
            paires, internes, _ = mp.melanger(fiches, g, compter)
        except ValueError:
            continue
        if not serrures_aleatoires:
            return paires, _serrures_en_place(paires, gardees)[0], internes
        for _ in range(8):
            serrures = _poser_au_hasard(fiches, paires, depart, personnage, rng)
            if serrures is not None:
                return paires, serrures, internes
    raise ValueError(f"portes : pas de mélange valable pour la graine {graine}")


DEPART_NORMAL = "105"                 # introduction passée : la partie commence dans la salle à manger
# Pièces où l'on ne commence jamais, en plus de celles dont une porte demande quelque chose (COTES) : boss, scènes,
# ascenseurs, pièces coupées en deux, fin du jeu
JAMAIS_DEPART = {"303", "103", "11B", "11C", "200", "210", "216", "217", "21A", "30A", "30F", "315", "318", "319", "40C", "40D",
                 "40E", "409", "412", "500", "50B", "50D", "50F", "510", "512", "513", "514", "515"}


def departs_possibles(fiches):
    """Portes devant lesquelles une partie peut commencer (la porte mène dans la pièce de départ)."""
    exclues = JAMAIS_DEPART | {p for p, _ in COTES}
    return [f for f in fiches if f.vers not in exclues]


def carte(fiches, graine, personnage="Chris", serrures_aleatoires=False, depart_aleatoire=False):
    """Portes d'une seed : {"paires", "serrures", "internes", "depart" (pièce), "arrivee" (porte, None = départ normal)}."""
    arrivee = None
    if depart_aleatoire:
        rng, choix = random.Random(f"depart-{graine}"), departs_possibles(fiches)
        piece = rng.choice(sorted({f.vers for f in choix}))         # chaque pièce a la même chance
        arrivee = rng.choice([f for f in choix if f.vers == piece])
    depart = arrivee.vers.lower() if arrivee else DEPART_NORMAL
    paires, serrures, internes = tirer(fiches, graine, depart, personnage, serrures_aleatoires)
    return {"paires": paires, "serrures": serrures, "internes": internes, "depart": depart, "arrivee": arrivee}
