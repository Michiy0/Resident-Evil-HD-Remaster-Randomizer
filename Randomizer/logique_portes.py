"""Logique des portes aléatoires (23/12/2026) : traduit un mélange (melange_portes) en carte pour logique_cles, qui place
ensuite les clés et vérifie que la partie est finissable, et refuse les mélanges où l'on pourrait rester coincé.

Pour chaque côté de porte : ce qu'il faut pour SORTIR de la pièce par là, et pour ENTRER dans la pièce en arrivant par
là. None = rien ; un tuple = ces objets ; False = impossible. Dans le doute, la condition la plus stricte.
« vu_xxx » : la pièce xxx a été atteinte.
"""
import heapq
import random
from collections import Counter, defaultdict, deque, namedtuple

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
    # médaillons : posés en haut de la fontaine, donc d'abord y être venu par là (Nefer, 27/12/2026 : bloqué en bas)
    ("305", "500"): ((51, 52, "vu_305"), _PAREIL),
    ("309", "316"): ((122, 123, "vu_309"), _PAREIL), ("316", "309"): ((122, 123, "vu_309"), _PAREIL),
    ("30C", "30D"): (("coupe_toile",), _PAREIL),               # toile : couteau ou lance-flammes (Jojo, 23/12/2026)
    ("30D", "30F"): ((12,), None),                             # Chris seulement (voir _cote)
    ("314", "319"): (False, None),                             # trappe de la cabane
    ("317", "319"): ((107,), None),
    ("408", "40C"): (False, None),                             # double porte de la Plante 42 (Jojo, 23/12/2026)
    # petite porte : elle ne se passe que vers la plante (Nico, seed 642552, 28/12/2026 : enfermé ; 10 passages relevés, aucun
    # au retour). Bibliothèque de la Room 003 : le jeu la referme dès qu'on est allé en 40C (bhd.exe+C2E0D), jamais comptée.
    ("40C", "40A"): (False, None), ("40A", "40C"): (False, None),
    # réserve (410) et bassin (412) : toujours à sec dans le jeu. L'énigme de l'eau ne bloque que la petite porte de la salle de
    # contrôle, et seulement pour en sortir (essayé par Jojo ; journal de Nico, 29/12/2026)
    ("411", "410"): (EAU, None),
    ("501", "50D"): ((97,), None),
    ("50C", "515"): (("capsule_pleine", "vu_50f"), _PAREIL),
    ("508", "50B"): (("codes_mo",), _PAREIL),
    # serrures électroniques : coupées tant que l'ordinateur de la salle d'opération (506) ne les a pas ouvertes ; on arrive
    # quand même par elles, sans pouvoir les reprendre (Nico, seed 130782, 28/12/2026)
    ("508", "50A"): (("vu_506",), None), ("503", "504"): (("vu_506",), None),
}
# Digicode de la Gallery (408) vers la Medical Room (409) : ouvert d'office, ou fermé (option, Jojo, 25/12/2026). Fermé, son code
# change à chaque partie et se lit dans la Rec Room (404) : la logique attend qu'on ait pu y aller.
PORTE_DIGICODE, BESOIN_DIGICODE = ("408", "409"), ("vu_404",)
digicode_ouvert = True


def regler_digicode(ouvert):
    global digicode_ouvert
    digicode_ouvert = bool(ouvert)


# Pièces coupées : pièce -> [(nom de l'autre côté, pièces d'à côté dans le jeu d'origine)] ; de ce côté-là, on ouvre le passage
# du milieu pour toujours.
# Rochers (Nefer, seed 389411, 27/12/2026) : 30B ne s'ouvre qu'en venant de 307, 30F qu'en venant de 30D. Côté 40E de 40D :
# l'eau vidée, on ne rejoint plus l'échelle (406) ; ce côté n'est jamais relié aux autres.
# Murs à tourner (Nico, seed 130782, 27/12/2026) : la manivelle hexagonale (61) ne se pose que d'un côté, celui de 302 et 308
# dans 307, celui de 30D dans 30F (zones d'action et collisions du jeu).
# Grande galerie (117 ; Nico, seed 642552, 29/12/2026) : le mur du fond ne s'ouvre qu'avec l'énigme des portraits, faite du
# côté de 10A. Derrière : l'objet et la grille du cimetière (10B).
COUPEES = {"103": [("103b", {"10E", "10D", "10C", "101"})], "40D": [("40db", {"410"}), ("40dc", {"40E"})],
           "30B": [("30bb", {"307"})], "30F": [("30fb", {"30D"})], "307": [("307b", {"302", "308"})],
           "117": [("117b", {"10A"})]}
S_OUVRE = ("103b", "40db", "30bb", "30fb", "307b", "117b")
MUR_A_TOURNER = {n: (61,) for n in ("30fb", "307b")}         # ce qu'il faut pour ouvrir le passage du milieu
MOITIES = {n: p.lower() for p, cotes in COUPEES.items() for n, _ in cotes}
DONS_EN_PLUS = [("411", "eau_videe", ()), (None, "codes_mo", (93, 94, 95, "vu_507", "vu_50a", "vu_510"))] + [
    (None, "coupe_toile", (x,)) for x in (12,) + logique_cles.IDS_COUTEAUX] + [
    (p, f"vu_{p}", ()) for p in ("301", "302", "305", "309", "404", "506", "50f", "507", "50a", "510", "40dc") + S_OUVRE]
# Liens de la logique qui ne sont pas des portes mélangées
LIENS_FIXES = [("206", "207", None), ("50d", "303", None), ("10b", "crypte", None), ("crypte", "10b", None),
               ("507", "chirurgien", None), ("chirurgien", "507", None), ("107", "11c", (62,)), ("11c", "107", None)] + [
    x for n in S_OUVRE for x in ((n, MOITIES[n], MUR_A_TOURNER.get(n)),
                                   (MOITIES[n], n, (f"vu_{n}",) + MUR_A_TOURNER.get(n, ())))] + [
    (p, "malle", None) for p in logique_cles.PIECES_MALLE]
# Pièces d'où l'on doit pouvoir revenir au départ sans rien : sérum (100), chute de la petite bibliothèque (207),
# côté 40E de 40D (on y passe avant de vider l'eau, plus après)
RETOUR_LIBRE = {"100", "207", "40dc"}
FUITE_MAX = 8                         # pièces à traverser, au plus, du labo principal à l'ascenseur de l'héliport


def _noeud(piece, vers):
    return next((n for n, voisines in COUPEES.get(piece, ()) if vers in voisines), piece.lower())


def _cote(c, personnage):
    piece, vers = c[0][0].piece, c[0][0].vers
    sortir, entrer = COTES.get((piece, vers), (None, None))
    if personnage == "Jill" and (piece, vers) == ("30D", "30F"):
        sortir = None
    if (piece, vers) == PORTE_DIGICODE and not digicode_ouvert:
        sortir, entrer = BESOIN_DIGICODE, None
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
    return [l[:3] for l in liens(paires, serrures, personnage)]


# Passage du bassin (301 <-> 302), vidé avec la manivelle carrée : il se referme pour de bon plus tard, la logique ne le compte
# jamais. Dans les seeds d'avant le 25/12/2026, une pièce peut n'être que derrière lui : la recherche de chemin le propose en
# dernier recours.
BASSIN, BESOIN_BASSIN = {("301", "302"), ("302", "301")}, (60, "vu_301", "bassin")


def liens(paires, serrures=None, personnage="Chris", bassin=False):
    """[(pièce, pièce où l'on arrive, condition, porte)] ; porte : la pièce où elle menait dans le jeu, None si ce n'est pas
    une porte mélangée."""
    placard = any(x[0][0].piece == "11C" for paire in paires for x in paire)      # sa porte est mélangée comme les autres
    liste = [(a, b, c, None) for a, b, c in LIENS_FIXES if not (placard and "11c" in (a, b))]
    for i, (c, d) in enumerate(paires):
        code = (serrures or {}).get(i)
        for depuis, but in ((c, d), (d, c)):
            x, y = _cote(depuis, personnage), _cote(but, personnage)
            if bassin:
                x, y = [(z[0], BESOIN_BASSIN, BESOIN_BASSIN) if (w[0][0].piece, w[0][0].vers) in BASSIN else z
                        for z, w in ((x, depuis), (y, but))]
            if x[1] is False or y[2] is False:
                continue
            besoin = (x[1] or ()) + (y[2] or ())
            if code == 0x01:
                cond = None if personnage == "Jill" else "vieille"    # Jill : crochet de serrurier dès le départ
            elif code:
                cond = besoin + (mp.CLE_DE_SERRURE[code],)
            else:
                cond = tuple(dict.fromkeys(besoin)) or None
            liste.append((x[0], y[0], cond, depuis[0][0].vers))
    return liste


# --------------------------------------------------------------------- recherche de chemin (Ma seed ; Jojo, 25/12/2026)
_Porte = namedtuple("_Porte", "piece vers")
HORS_CHEMIN = {"malle", "crypte", "chirurgien"}
VERROUS = {f"vu_{n}" for n in S_OUVRE}                            # porte du milieu : ne s'ouvre que de l'autre côté


def liens_de_seed(portes, personnage="Chris"):
    """liens() d'une seed, depuis la partie « portes » de son fichier .json (generateur_seed.resume_portes)."""
    liste, codes = portes["liste"], {cle: code for code, cle in mp.CLE_DE_SERRURE.items()}
    par, paires, serrures, vues = {(p, v): i for i, (p, v, _, _) in enumerate(liste)}, [], {}, set()
    for i, (p, v, q, cle) in enumerate(liste):
        if i in vues:
            continue
        if "faces" in portes:
            j = par[(q, portes["faces"][i])]
        else:                              # seeds d'avant le 25/12/2026 : l'autre côté n'est pas noté
            j = next(j for j, x in enumerate(liste) if j not in vues and j != i and (x[0], x[2], x[3]) == (q, p, cle))
        vues |= {i, j}
        if cle:
            serrures[len(paires)] = codes[cle]
        paires.append([([_Porte(*x[:2])], [_Porte(*x[1::-1])]) for x in (liste[i], liste[j])])
    avant = digicode_ouvert
    regler_digicode(portes.get("digicode", False))            # pas noté : seed d'avant l'option, digicode fermé
    try:
        return [l for l in liens(paires, serrures, personnage, bassin=True) if not HORS_CHEMIN & set(l[:2])]
    finally:
        regler_digicode(avant)


def chemin(portes, depart, arrivee, court=False, personnage="Chris"):
    """Chemin d'une pièce à une autre : [(pièce, pièce suivante, conditions, porte)], ou None. Le moins de portes qui demandent
    quelque chose, puis le plus court ; court : l'inverse. Dans une pièce coupée en deux, on part du côté qui ne s'ouvre pas ;
    sa porte du milieu, fermée de ce côté, n'est proposée que s'il n'y a pas d'autre chemin (27/12/2026)."""
    sorties = defaultdict(list)
    for a, b, c, porte in liens_de_seed(portes, personnage):
        sorties[a].append((b, (logique_cles.VIEILLE_CLE,) if c == "vieille" else c or (), porte))
    depart, arrivee = depart.lower(), arrivee.lower()
    file, vus, n = [((0, 0), 0, depart, ())], set(), 0
    while file:
        cout, _, a, pas = heapq.heappop(file)
        if MOITIES.get(a, a) == arrivee:
            return list(pas)
        if a in vus:
            continue
        vus.add(a)
        passees = {depart, a} | {x[0] for x in pas}
        for b, besoin, porte in sorties[a]:
            besoin = tuple(x for x in besoin if not (isinstance(x, str) and x[:3] == "vu_" and x[3:] in passees))
            k = (1, bool(besoin)) if court else (bool(besoin), 1)
            if "bassin" in besoin:
                k = (1000, 1)                                    # dernier recours
            elif VERROUS & set(besoin):
                k = (100, 1)                                     # avant-dernier : impossible à ouvrir d'ici
            n += 1
            heapq.heappush(file, ((cout[0] + k[0], cout[1] + k[1]), n, b, pas + ((a, b, besoin, porte),)))
    return None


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
    a_risque, pieges = set(RETOUR_LIBRE), set()
    for paire in paires:
        for c, autre in (paire, paire[::-1]):
            noeud, sortir, entrer = _cote(c, personnage)
            _, partir, revenir = _cote(autre, personnage)
            if sortir is not None or (revenir is False and partir is not False):
                a_risque.add(noeud)
            # trou de la 20C : on y tombe sans pouvoir remonter, donc jamais derrière un passage encore fermé (28/12/2026)
            if revenir is False and partir is not False and entrer is not None:
                pieges.add(noeud)
    fautes = [f"retour impossible depuis {p}" for p in sorted(a_risque - reviennent)]
    fautes += [f"enfermé derrière un passage fermé : {p}" for p in sorted(pieges)]
    # avec tous les objets, on doit pouvoir aller partout (dans un ordre possible : l'eau, le courant…)
    # une pièce qui n'aurait que le passage du bassin n'est pas dans la liste : refusée aussi (Jojo, 25/12/2026)
    pieces = {x for a, b, _ in liste for x in (a, b)} | {_cote(c, personnage)[0] for paire in paires for c in paire}
    perdues = pieces - _atteintes(liste, depart)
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


# Niveau des portes (Jojo, 25/12/2026). ouvertes : pièces où l'on peut aller dès le début sans rien trouver (de, à) ; loin :
# clés et objets d'énigme placés loin (True) ou près (False) de l'endroit où ils servent. « normal » : tout au hasard.
# Avec les serrures aléatoires, le niveau les place aussi : « ouvertes_serrures » remplace « ouvertes », et « bloquees » est le
# nombre de pièces que les portes à clé doivent bloquer au départ, au moins.
NIVEAUX = {"facile": {"ouvertes": (60, 999), "ouvertes_serrures": (75, 999), "bloquees": 0, "loin": False},
           "difficile": {"ouvertes": (8, 16), "ouvertes_serrures": (8, 16), "bloquees": 50, "loin": True}}
PASSES_NIVEAU = 2500                  # échanges de portes essayés, au plus, pour atteindre le nombre de pièces voulu
PART_GARDEE = 0.25                    # part des emplacements possibles gardée : les plus proches, ou les plus loin


def pieces_ouvertes(liste, depart):
    """Vraies pièces où l'on va sans rien trouver (une pièce coupée en deux compte une fois ; ni la malle, ni la crypte)."""
    return {MOITIES.get(p, p) for p in _distances(_voisins(liste), depart)} - {"malle", "crypte", "chirurgien"}


def sans_serrures(liste):
    """La même carte, avec toutes les portes à clé ouvertes."""
    cles = set(mp.CLE_DE_SERRURE.values())
    return [(a, b, None if c == "vieille" or isinstance(c, tuple) and set(c) <= cles else c) for a, b, c in liste]


def regler_ouverture(paires, serrures_de, depart, personnage, rng, voulu, bloquees=0, mobiles=None):
    """Échange des portes du mélange, sans jamais y mettre de défaut, jusqu'à ce que le nombre de pièces ouvertes au départ
    soit entre voulu[0] et voulu[1]. serrures_de : liaisons -> {liaison : code}, ou None si une serrure est mal placée.
    mobiles : les serrures (serrures aléatoires), déplacées elles aussi pour que les portes à clé bloquent au moins « bloquees »
    pièces ; modifié sur place."""
    paires = [list(p) for p in paires]
    piece = lambda c: c[0][0].piece                                             # noqa: E731
    valide = lambda c, d: piece(d) not in (piece(c), c[0][0].vers) and piece(c) != d[0][0].vers    # noqa: E731

    def ecart():
        liste = aretes(paires, serrures_de(paires), personnage)
        n = len(pieces_ouvertes(liste, depart))
        manque = max(0, bloquees - len(pieces_ouvertes(sans_serrures(liste), depart)) + n) if bloquees else 0
        return max(voulu[0] - n, n - voulu[1], 0) + manque
    actuel = ecart()
    for _ in range(PASSES_NIVEAU):
        if not actuel:
            break
        if mobiles and rng.random() < 0.5:                       # déplace une serrure
            i, j = rng.choice(sorted(mobiles)), rng.randrange(len(paires))
            if j in mobiles:
                continue
            mobiles[j] = mobiles.pop(i)
            if serrures_de(paires) is not None:
                nouveau = ecart()
                if nouveau <= actuel and not defauts(paires, depart, mobiles, personnage):
                    actuel = nouveau
                    continue
            mobiles[i] = mobiles.pop(j)
            continue
        i, j = rng.sample(range(len(paires)), 2)
        k = rng.randrange(2)
        paires[i][1], paires[j][k] = paires[j][k], paires[i][1]
        if valide(*paires[i]) and valide(*paires[j]) and serrures_de(paires) is not None:
            nouveau = ecart()
            if nouveau <= actuel and not defauts(paires, depart, serrures_de(paires), personnage):
                actuel = nouveau
                continue
        paires[i][1], paires[j][k] = paires[j][k], paires[i][1]
    return paires, actuel


def preference(niveau):
    """Pour logique_cles.PREFERER : garde les emplacements les plus proches (ou les plus loin) de l'endroit où l'objet sert,
    dans les portes de cette seed. Un objet dont on ne connaît pas l'endroit : au hasard."""
    lc, voisins, usages, memoire = logique_cles, defaultdict(set), defaultdict(set), {}
    for a, b, c in lc.ARETES:
        voisins[a].add(b)
        voisins[b].add(a)
        for x in (lc.VIEILLE_CLE,) if c == "vieille" else c if isinstance(c, tuple) else ():
            usages[x] |= {a, b}
    for (p, o), besoin in lc.CONDITIONS.items():
        for x in besoin:
            usages[x].add(lc.piece_logique(p, o))
    for p, _, besoin in lc.DONS:
        for x in besoin if p else ():
            usages[x].add(p)

    def distance(objet, p):
        if objet not in memoire:
            memoire[objet] = {}
            for u in usages.get(objet, ()):
                for q, d in _distances(voisins, u).items():
                    memoire[objet][q] = min(d, memoire[objet].get(q, 999))
        return memoire[objet].get(p, 0)

    def garder(objet, candidats):
        tries = sorted(candidats, key=lambda x: (distance(objet, x[1]), x), reverse=NIVEAUX[niveau]["loin"])
        if not usages.get(objet):
            return [i for i, _ in candidats]
        return [i for i, _ in tries[:max(4, round(len(tries) * PART_GARDEE))]]
    return garder


ECHANGES_NIVEAU = 400                 # échanges de clés essayés pour raccourcir ou rallonger le parcours


def longueur(emplacements, contenu, utiles):
    """Portes à passer jusqu'à la fin pour un joueur qui sait où tout se trouve et va toujours à l'objet utile le plus
    proche. None s'il n'y arrive pas. Sert à comparer deux placements, avec les portes installées."""
    lc = logique_cles
    sorties = defaultdict(list)
    for a, b, c in lc.ARETES:
        if b not in ("malle", "crypte", "chirurgien", "50d", "303"):     # rattachés à une pièce, ou après la fin
            sorties[a].append((b, c))
    par, dons = defaultdict(list), defaultdict(list)
    for i, (p, o) in enumerate(emplacements):
        if lc._id(contenu[i]) in utiles:
            par[lc.piece_logique(p, o)].append((lc._id(contenu[i]), lc.PIECES_APRES.get(p),
                                                lc.CONDITIONS.get((p, o), ()) + lc.CONDITIONS_APRES.get(p, ())))
    for p, o, besoin in lc.DONS:
        dons[p].append((o, None, besoin))
    par = {p: par[p] + (dons[p] if p else []) for p in set(par) | set(dons)}
    libres = par.setdefault(None, []) + dons[None]
    possede, vues, vieilles, ici, total = Counter(), {lc.DEPART}, set(), lc.DEPART, 0
    ok = lambda besoin: all(lc._possede(possede, x) for x in besoin)     # noqa: E731
    la = lambda x: [x, "inventaire"] + (["malle"] if x in lc.PIECES_MALLE else []) + (    # noqa: E731
        ["crypte"] if x == "10b" else ["chirurgien"] if x == "507" else [])
    but = {p for p, _ in lc.BUT if p != "303"}
    besoin_final = [x for _, n in lc.BUT for x in n if x != lc.ID_FUSEES]
    pret = lambda x: any((not y or y in vues) and ok(b) for p in la(x) for _, y, b in par.get(p, ()))    # noqa: E731
    for _ in range(600):
        change = True
        while change:
            change = False
            for liste in [par.get(p) or [] for p in la(ici)] + [libres]:
                for x in list(liste):
                    if (not x[1] or x[1] in vues) and ok(x[2]):
                        liste.remove(x)
                        possede[x[0]] += 1
                        change = True
        if but <= vues and ok(besoin_final):
            return total
        prec, file, cles, trouve, nouvelle = {ici: None}, deque([ici]), {ici: 0}, None, None
        while file and trouve is None:
            a = file.popleft()
            for b, c in sorties[a]:
                if b in prec:
                    continue
                neuve = c == "vieille" and frozenset((a, b)) not in vieilles
                if neuve and possede[lc.VIEILLE_CLE] <= len(vieilles) + cles[a] or isinstance(c, tuple) and not ok(c):
                    continue
                prec[b], cles[b] = a, cles[a] + neuve
                file.append(b)
                if b in but - vues or pret(b):
                    trouve = b
                    break
                nouvelle = nouvelle or (b if b not in vues else None)
        b = trouve or nouvelle
        if b is None:
            return None
        ici, chemin = b, [b]
        while prec[b] is not None:
            b = prec[b]
            chemin.append(b)
        total += len(chemin) - 1
        vues.update(chemin)
        for y, x in zip(chemin, chemin[1:]):
            conditions = [c for z, c in sorties[x] if z == y]
            if "vieille" in conditions and None not in conditions:
                vieilles.add(frozenset((x, y)))
    return None


def ajuster(emplacements, contenu, graine, interdits, ids, avant, niveau):
    """Échange des clés et objets d'énigme de place pour raccourcir (facile) ou rallonger (difficile) le parcours. Un échange
    n'est gardé que si la partie reste finissable, quel que soit l'ordre des vieilles clés. contenu : modifié sur place."""
    lc, loin, rng = logique_cles, NIVEAUX[niveau]["loin"], random.Random(f"parcours-{graine}")
    utiles = set(ids) | {lc._id(x) for x in contenu} & ({12, 31} | set(lc.IDS_COUTEAUX) | lc.IDS_CLES | lc.IDS_ENIGMES)
    actuel = longueur(emplacements, contenu, utiles)
    libres = [i for i in range(len(contenu)) if i not in interdits]
    for _ in range(ECHANGES_NIVEAU if actuel is not None else 0):
        i = rng.choice([k for k in libres if lc._id(contenu[k]) in ids])
        j = rng.choice(libres)
        a, b = lc._id(contenu[i]), lc._id(contenu[j])
        if a == b or lc.piece_sans_cle(emplacements[j][0], a) or b in ids and lc.piece_sans_cle(emplacements[i][0], b):
            continue
        contenu[i], contenu[j] = contenu[j], contenu[i]
        n = longueur(emplacements, contenu, utiles)
        if n is not None and (n > actuel if loin else n < actuel) and lc.finissable(
                emplacements, contenu, ids, avant=avant) and lc.vieilles_sures(emplacements, contenu):
            actuel = n
        else:
            contenu[i], contenu[j] = contenu[j], contenu[i]
    return actuel


def installer(paires, serrures, depart, personnage="Chris", niveau="normal"):
    """Fait jouer logique_cles avec ces portes, jusqu'au prochain choisir_personnage."""
    lc = logique_cles
    lc.choisir_personnage(personnage)
    lc.ARETES = aretes(paires, serrures, personnage)
    lc.DEPART = depart
    lc.DONS = [d for d in lc.DONS_JEU if d[1] != "terminal_mo"] + DONS_EN_PLUS + [(None, "capsule_pleine", (31,))]
    lc.EMPLACEMENTS_COTES = {("40d", 25): "40db", ("307", 68): "307b", ("307", 36): "307b"}
    lc.CONDITIONS.pop(("307", 34), None)       # du côté de 30B, devant la porte
    lc.CONDITIONS[("306", 123)] = (61,)        # derrière la statue, tournée avec la manivelle hexagonale
    lc.CONDITIONS.pop(("40d", 25), None)
    lc.CONDITIONS.pop(("30b", 12), None)       # on ressort toujours par la porte de la toile (voir defauts)
    lc.CONDITIONS[("412", 30)] = EAU
    # de quel côté du rocher ou de l'eau sont ces objets ? Pas vérifié en jeu : comptés une fois les deux côtés atteints
    for place, cote in ((("30b", 18), "30bb"), (("30b", 12), "30bb"), (("30f", 101), "30fb"), (("40d", 34), "40dc")):
        lc.CONDITIONS[place] = lc.CONDITIONS.get(place, ()) + (f"vu_{cote}",) + MUR_A_TOURNER.get(cote, ())
    if niveau in NIVEAUX:
        lc.PREFERER = preference(niveau)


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


def tirer(fiches, graine, depart, personnage="Chris", serrures_aleatoires=False, essais=40, niveau="normal"):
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

        def regler(serrures_de, mobiles=None):
            """Au niveau demandé, ou None si ces portes n'y arrivent pas."""
            regle, reste = regler_ouverture(paires, serrures_de, depart, personnage, random.Random(f"niveau-{g}"),
                                            NIVEAUX[niveau]["ouvertes_serrures" if mobiles else "ouvertes"],
                                            NIVEAUX[niveau]["bloquees"] if mobiles else 0, mobiles)
            return None if reste else (regle, serrures_de(regle), internes)

        def en_place(l):
            s, doubles = _serrures_en_place(l, gardees)
            return None if doubles or set(s) - set(liaisons_libres(l, personnage)) else s

        def posees(l):
            return serrures if set(serrures) <= set(liaisons_libres(l, personnage)) else None
        if not serrures_aleatoires:
            if niveau in NIVEAUX:
                resultat = regler(en_place)
                if resultat:
                    return resultat
                continue
            return paires, _serrures_en_place(paires, gardees)[0], internes
        for _ in range(8):
            serrures = _poser_au_hasard(fiches, paires, depart, personnage, rng)
            if serrures is not None and niveau in NIVEAUX:
                resultat = regler(posees, serrures)
                if resultat:
                    return resultat
            elif serrures is not None:
                return paires, serrures, internes
    raise ValueError(f"portes : pas de mélange valable pour la graine {graine}")


DEPART_NORMAL = "105"                 # introduction passée : la partie commence dans la salle à manger
# Pièces où l'on ne commence jamais, en plus de celles dont une porte demande quelque chose (COTES) : boss, scènes,
# ascenseurs, pièces coupées en deux, fin du jeu
JAMAIS_DEPART = {"303", "103", "117", "11B", "11C", "200", "210", "216", "217", "21A", "30A", "30F", "315", "318", "319", "40C", "40D",
                 "40E", "409", "412", "500", "50B", "50D", "50F", "510", "512", "513", "514", "515"}


def departs_possibles(fiches):
    """Portes devant lesquelles une partie peut commencer (la porte mène dans la pièce de départ)."""
    exclues = JAMAIS_DEPART | {p for p, _ in COTES}
    return [f for f in fiches if f.vers not in exclues]


def carte(fiches, graine, personnage="Chris", serrures_aleatoires=False, depart_aleatoire=False, niveau="normal"):
    """Portes d'une seed : {"paires", "serrures", "internes", "depart" (pièce), "arrivee" (porte, None = départ normal)}."""
    arrivee = None
    if depart_aleatoire:
        rng, choix = random.Random(f"depart-{graine}"), departs_possibles(fiches)
        piece = rng.choice(sorted({f.vers for f in choix}))         # chaque pièce a la même chance
        arrivee = rng.choice([f for f in choix if f.vers == piece])
    depart = arrivee.vers.lower() if arrivee else DEPART_NORMAL
    paires, serrures, internes = tirer(fiches, graine, depart, personnage, serrures_aleatoires, niveau=niveau)
    return {"paires": paires, "serrures": serrures, "internes": internes, "depart": depart, "arrivee": arrivee}
