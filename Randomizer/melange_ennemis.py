"""Ennemis aléatoires (22/12/2026, première version, ALPHA) : tirage des ennemis d'une seed.

Données : onglet « Ennemis » du tableur (relevés faits en jeu). Un ennemi = (pièce, numéro de drapeau, type
d'origine) ; la DLL ne remplace que si les trois correspondent et si son animation de départ est ordinaire.

Règles (essais en jeu du 17 au 22/12/2026) :
- un seul type d'ennemi par pièce ; chaque pièce ne charge qu'une banque de sons d'ennemis ;
- jamais un ennemi de scène : seulement ceux dont TOUTES les animations de départ relevées sont 0 ou 3 ;
- jamais un boss, une plante, des abeilles, des serpents ni un personnage ; corbeaux et requins d'origine laissés
  (ils partent en l'air ou dans l'eau) ;
- pièce qui garde des ennemis d'origine : elle ne reçoit que des familles qui y sont déjà (ou des Crimson Heads à la
  place de ses zombies) ;
- Crimson ancien (celui de la crypte, plus de vie) : un seul par pièce ; les autres ennemis de la pièce deviennent des
  Crimson Heads ordinaires (si le joueur n'en veut pas : seulement dans une pièce à un ennemi) ;
- Crimson Heads : debout (animation 10) ou couchés (animation 15 + octet 0x20), réveillés au passage du joueur ;
- chimères : seulement dans des pièces de plain-pied ; araignées : pas dans les pièces trop petites ;
- serpents et abeilles : seulement placés, ceux d'origine restent ;
- Lisa (invincible, à esquiver) et Tyrant : le joueur choisit combien il y en a (1 à 5, ou au hasard) ; un seul par
  pièce, à la place du seul ennemi du premier passage ; ceux des scènes restent à leur place ;
- les autres familles : une fréquence de 0 à 100 chacune, par rapport aux autres (Jojo, 23/12/2026) ;
- zombies : une apparence par pièce (manoir, cimetière, labo), aussi pour les zombies d'origine quand toute la pièce
  peut changer ; Forest rare, un seul par seed, seul dans sa pièce, jamais sur le balcon."""
import random

from openpyxl import load_workbook

# identifiant -> (types d'origine, type placé, variantes, fréquence de départ, sons à charger dans la pièce : None = sons propres)
FAMILLES = {
    "zombies": ((0x14, 0x15, 0x16, 0x20), 0x14, (0, 1, 2), 100, 0x14),
    "crimson": ((), 0x14, (0,), 75, 0x14),
    "ancien": ((), 0x22, (11,), 15, 0x14),                              # Crimson Head de la crypte (Jojo, 23/12/2026 : à part)
    "chiens": ((0x09,), 0x09, (0, 1), 75, 0x09),
    "corbeaux": ((0x0A,), 0x0A, (0,), 25, 0x0A),
    "hunters": ((0x0F,), 0x0F, (0, 1), 50, None),
    "chimeres": ((0x10,), 0x10, (0,), 50, 0x10),
    "araignees": ((0x18,), 0x18, (0,), 50, 0x18),
    "requins": ((0x1B, 0x1C), 0x1B, (0,), 10, None),
    "tyrant": ((0x31,), 0x31, (0,), None, None),                             # None : nombre choisi (NOMBRES)
    "serpents": ((0x0B,), 0x0B, (0, 1), 50, 0x0B),
    "abeilles": ((0x0C,), 0x0C, (0,), 40, 0x0C),
    "lisa": ((0x13,), 0x13, (0,), None, 0x13),
}
# noms des familles dans le .yaml Archipelago (enemy_types, enemy_frequencies, enemy_counts)
NOMS_AP = {
    "zombies": "zombies", "crimson_heads": "crimson", "elder_crimson_head": "ancien", "dogs": "chiens", "crows": "corbeaux",
    "hunters": "hunters", "chimeras": "chimeres", "spiders": "araignees", "sharks": "requins", "tyrants": "tyrant",
    "snakes": "serpents", "bees": "abeilles", "lisa": "lisa"}
FREQUENCES = {f: v[3] for f, v in FAMILLES.items() if v[3] is not None}
NOMBRES = {"lisa": 1, "tyrant": 1}                  # combien par seed au départ ; de 1 à NOMBRE_MAX, ou None : au hasard
NOMBRE_MAX = 5
# Apparences des zombies posés : (type, variantes, sons), poids. Toutes essayées en jeu le 19/12/2026.
APPARENCES = [((0x14, (0, 1, 2), 0x14), 4), ((0x15, (9,), 0x15), 2), ((0x16, (7,), 0x16), 1), ((0x1F, (8,), 0x1F), 1)]
FOREST = (0x21, (3,), 0x21)    # version normale, pas celle du bonus
CHANCE_FOREST, SANS_FOREST = .1, {"203"}            # par pièce à un seul ennemi qui reçoit des zombies
FAMILLE_DU_TYPE = {t: f for f, v in FAMILLES.items() for t in v[0]}
# « Un zombie très dangereux » (option forest) : dans ces 6 pièces, le jeu prend d'autres groupes d'ennemis, prévus pour Forest,
# avec sa banque de sons. Le tirage n'y remplaçait rien et y mettait les mauvais sons (journal de Nefer, 31/12/2026).
PIECES_FOREST_BONUS = {"101", "103", "10A", "202", "203", "20F"}
SOURCES = ("zombies", "chiens", "hunters", "chimeres", "araignees")      # familles qui peuvent être remplacées
PERSONNAGES = {0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30}                      # pas des ennemis

# Difficultés sans relevé d'ennemis : celui d'une difficulté proche, en attendant (idée de Jojo, 22/12/2026)
RELEVE_PROVISOIRE = {("Chris", "Très facile"): "Normal", ("Chris", "Facile"): "Normal",
                     ("Chris", "Difficile"): "Normal", ("Jill", "Très facile"): "Facile"}

# Pièces jamais touchées : 103 (corps de Kenneth), 106 (scène des chiens), 107 (scène de l'Art Room), 114 (chiens
# derrière la grille : un autre ennemi y reste coincé), 30C (boss)
PIECES_EXCLUES = {"103", "106", "107", "114", "30C"}
# Pièces de plain-pied, plafond ordinaire : chimères possibles
PIECES_PLATES = {"204", "20D", "20E", "20F", "213", "21B", "401", "406"}
# Trop petites pour une araignée : coincée entre les murs dans la 406 (Nefer, 22/12/2026) ; 401 aussi petite.
# La 111 est assez grande (Jojo, 23/12/2026)
PIECES_ETROITES = {"401", "406"}
# Fausse porte : on entend un Crimson Head debout avant d'entrer ; seulement couchés
PIECES_SANS_DEBOUT = {"111"}
# Un zombie d'origine arrive par la porte quand on allume la lumière (événement absent des relevés, Jojo, 22/12/2026) :
# c'est celui de la 20E, qui est alors vide.
RESTENT_AUSSI = {"20F": "zombies"}
# Ni Lisa, ni Tyrant : 20E (vide si on allume d'abord la lumière de la 20F, Lisa y manquait) et 10A (couloir étroit où
# l'on est obligé de passer).
# 401 et 406 (Residence, Room 001 et 002) : passage trop serré, le Tyrant y est coincé (Jojo, 406, 23/12/2026).
SANS_NOMBRES = {"10A", "20E", "401", "406"}
# Trois ennemis arrivent d'un coup, tôt dans la partie : trois Hunters y sont inesquivables (Nico, 23/12/2026)
SANS_HUNTERS = {"207"}
REVEIL_CRIMSON = 75            # chance sur 100, à chaque visite, qu'un corps couché se relève au passage du joueur
PART_COUCHES = .6              # Crimson Heads couchés ; les autres sont debout


def lire_releves(chemin):
    """{(personnage, difficulté): {(pièce, drapeau, type): {"nom", "anims"}}} depuis l'onglet « Ennemis »."""
    classeur = load_workbook(chemin, read_only=True, data_only=True)
    try:
        lignes = classeur["Ennemis"].iter_rows(values_only=True)
        titres = [str(x) for x in next(lignes)]
        releves = {}
        for ligne in lignes:
            d = dict(zip(titres, ligne))
            if not d.get("Pièce ID") or d.get("Drapeau") is None or d.get("Type") is None:
                continue
            cle = (str(d["Pièce ID"]).upper(), int(d["Drapeau"]), int(str(d["Type"]), 16))
            anims = {int(a) for a in str(d["Animations de départ"] or "").replace(";", ",").split(",") if a.strip()}
            releves.setdefault((d["Personnage"], d["Difficulté"]), {})[cle] = {"nom": d["Pièce"], "anims": anims}
        return releves
    finally:
        classeur.close()


def releve_utilise(personnage, difficulte):
    """(difficulté du relevé utilisé, provisoire ou non)."""
    autre = RELEVE_PROVISOIRE.get((personnage, difficulte))
    return (autre, True) if autre else (difficulte, False)


def place_unique(piece, p):
    """[L'ennemi que Lisa ou un Tyrant peut remplacer] dans cette pièce, sinon []. Il doit être seul au premier passage ;
    les Hunters qui arrivent plus tard dans la partie restent à leur place (ils ont leurs propres sons)."""
    if piece in SANS_NOMBRES or not p["restent"] <= {"hunters"}:
        return []
    if len(p["melanges"]) == 1 and (not p["restent"] or p["melanges"][0][2] == "zombies"):
        return list(p["melanges"])
    zombies = [e for e in p["melanges"] if e[2] == "zombies"]
    return zombies if len(zombies) == 1 and all(e[2] in ("zombies", "hunters") for e in p["melanges"]) else []


def placer_nombres(pieces, choisis, nombres, hasard):
    """({pièce: famille}, {famille: [voulus, placés]}) pour Lisa et les Tyrants. Pas assez de pièces : moins d'ennemis,
    partagés entre les deux."""
    voulus = {}
    for famille, depart in NOMBRES.items():
        n = (nombres or {}).get(famille, depart)
        auto = hasard.randint(1, NOMBRE_MAX)                 # toujours tiré : le reste du hasard ne bouge pas
        if famille in choisis:
            voulus[famille] = auto if n is None else min(max(int(n), 1), NOMBRE_MAX)
    libres = [k for k, p in sorted(pieces.items()) if place_unique(k, p)]
    hasard.shuffle(libres)
    ordre = [f for f, n in voulus.items() for _ in range(n)]
    hasard.shuffle(ordre)
    if len(ordre) > len(libres):                             # à tour de rôle, pour que chacun ait sa part
        rang = {f: 0 for f in voulus}
        tours = []
        for f in ordre:
            tours.append((rang[f], f))
            rang[f] += 1
        ordre = [f for _, f in sorted(tours, key=lambda x: x[0])]
    places, comptes = dict(zip(libres, ordre)), {f: [n, 0] for f, n in voulus.items()}
    for famille in places.values():
        comptes[famille][1] += 1
    return places, comptes


def tirer(chemin, personnage, difficulte, graine, choisis=None, frequences=None, nombres=None, forest=False):
    """Ennemis de la seed, ou None si aucun relevé ne convient. choisis : familles cochées (None = toutes).
    frequences : {famille: 0 à 100, None = au hasard} ; nombres : {"lisa" ou "tyrant": 1 à 5, None = au hasard} (absent : départ).
    forest : option « Un zombie très dangereux » ; ses pièces gardent les ennemis du jeu.
    Le hasard est à part : cocher l'option ne change pas les objets de la même graine."""
    releves = lire_releves(chemin)
    vrai, provisoire = releve_utilise(personnage, difficulte)
    if (personnage, difficulte) in releves:                  # le vrai relevé est arrivé : il passe avant
        vrai, provisoire = difficulte, False
    base = releves.get((personnage, vrai))
    if not base:
        return None
    choisis = set(FAMILLES) if choisis is None else set(choisis) & set(FAMILLES)
    toutes_anims = {}                                        # une scène vue dans un seul relevé suffit à l'écarter
    for releve in releves.values():
        for cle, d in releve.items():
            toutes_anims.setdefault(cle, set()).update(d["anims"])
    pieces = {}
    for (piece, drapeau, type_), d in sorted(base.items()):
        if piece in PIECES_EXCLUES or type_ in PERSONNAGES or (forest and piece in PIECES_FOREST_BONUS):
            continue
        p = pieces.setdefault(piece, {"nom": d["nom"], "melanges": [], "restent": set()})
        famille, anims = FAMILLE_DU_TYPE.get(type_), toutes_anims[(piece, drapeau, type_)]
        if famille in SOURCES and famille in choisis and anims and anims <= {0, 3}:
            p["melanges"].append((drapeau, type_, famille))
        elif not (famille == "zombies" and anims <= {9, 14}):       # cadavre inerte : sans effet sur la pièce
            p["restent"].add(famille or "autre")
    for piece, famille in RESTENT_AUSSI.items():
        if piece in pieces:
            pieces[piece]["restent"].add(famille)
    hasard = random.Random(f"{graine}-ennemis")
    ennemis, sons = [], []
    forest_place = False
    poids, caches = {}, [f for f in NOMBRES if f in choisis and (nombres or {}).get(f, 1) is None]
    for f, n in FREQUENCES.items():
        n = (frequences or {}).get(f, n)
        if n is None:                                        # au hasard : dépend de la graine, jamais annoncé au joueur
            n = 5 * random.Random(f"{graine}-frequence-{f}").randint(0, 20)
            caches += [f] if f in choisis else []
        poids[f] = min(max(int(n), 0), 100)
    places, comptes = placer_nombres(pieces, choisis, nombres, hasard)
    for piece in places:
        pieces[piece]["melanges"] = place_unique(piece, pieces[piece])
    for piece, p in sorted(pieces.items()):
        if not p["melanges"]:
            continue
        natives, libre = {f for *_, f in p["melanges"]}, not p["restent"]
        possibles = []
        for famille in FAMILLES:
            if famille not in choisis or not poids.get(famille) or (famille == "hunters" and piece in SANS_HUNTERS):
                continue
            if famille == "ancien" and len(p["melanges"]) > 1 and not ("crimson" in choisis and poids["crimson"]):
                continue
            if libre:
                if famille == "chimeres" and piece not in PIECES_PLATES:
                    continue
                if famille == "araignees" and piece in PIECES_ETROITES:
                    continue
            elif famille in ("crimson", "ancien"):
                if "zombies" not in natives:
                    continue
            elif famille not in natives | p["restent"] or famille not in ("zombies", "hunters"):
                continue
            possibles.append(famille)
        if piece in places:
            famille = places[piece]
        elif possibles:
            famille = hasard.choices(possibles, [poids[f] for f in possibles])[0]
        else:
            continue
        _, type_pose, variantes, _, banque = FAMILLES[famille]
        # sons partagés avec un ennemi qui reste (chiens, corbeaux…) : on ne change que les zombies d'origine
        partage = bool(p["restent"] - {"zombies", "hunters"})
        ordinaire = True                                     # les zombies d'origine restent comme ils sont
        if famille == "zombies":
            if any(t == 0x20 for _, t, _ in p["melanges"]):
                type_pose, variantes, banque = 0x20, (0, 1, 5), 0x20    # comme les zombies déjà dans la pièce
            if libre:
                apparence = hasard.choices(*zip(*APPARENCES))[0]
                if (not forest_place and len(p["melanges"]) == 1 and piece not in SANS_FOREST
                        and hasard.random() < CHANCE_FOREST):
                    apparence, forest_place = FOREST, True
                if apparence[0] != 0x14:
                    (type_pose, variantes, banque), ordinaire = apparence, False
        ancien_place, change = False, False
        for drapeau, type_, origine in p["melanges"]:
            if (origine == famille and ordinaire) or (partage and famille in ("zombies", "crimson", "ancien") and origine != "zombies"):
                continue
            e = {"piece": piece, "nom": p["nom"], "drapeau": drapeau, "ancien": type_, "type": type_pose,
                 "variante": hasard.choice(variantes), "anim": 0, "octet": None, "avant": origine, "apres": famille}
            if famille in ("crimson", "ancien"):
                couche = piece in PIECES_SANS_DEBOUT or hasard.random() < PART_COUCHES
                e["anim"], e["octet"] = (15, 0x20) if couche else (10, None)
                if ancien_place:                             # un seul ancien par pièce
                    e["type"], e["variante"], e["apres"] = FAMILLES["crimson"][1], 0, "crimson"
                ancien_place = famille == "ancien"
            ennemis.append(e)
            change = True
        if change and banque and not partage:
            sons.append({"piece": piece, "type": banque})
    return {"ennemis": ennemis, "sons": sons, "provisoire": provisoire, "releve": f"{personnage} {vrai}",
            "familles": sorted(choisis), "frequences": {f: n for f, n in poids.items() if f in choisis},
            "nombres": comptes, "caches": sorted(caches)}


def lignes_lua(tirage):
    """Lignes de la seed lues par la DLL (clés inconnues des DLL plus anciennes, qui les ignorent)."""
    if not tirage:
        return []
    lignes = [f"  reveil_crimson = {REVEIL_CRIMSON},", "  ennemis = {"]
    for e in tirage["ennemis"]:
        octet = 256 if e["octet"] is None else e["octet"]        # 256 : octet de la fiche laissé tel quel
        lignes.append(f"    {{ ennemi = 0x{e['piece']}, drapeau = {e['drapeau']}, ancien = 0x{e['ancien']:X}, "
                      f"type = 0x{e['type']:X}, variante = {e['variante']}, anim = {e['anim']}, octet = {octet} }},")
    for s in tirage["sons"]:
        lignes.append(f"    {{ sons = 0x{s['piece']}, type = 0x{s['type']:X} }},")
    return lignes + ["  },"]


def resume_pieces(tirage):
    """[(pièce, nom, {famille d'origine: nombre}, famille placée ou « ancien+crimson »)] pour le spoiler."""
    pieces = {}
    for e in (tirage or {}).get("ennemis", ()):
        r = pieces.setdefault(e["piece"], (e["piece"], e["nom"], {}, e["apres"]))
        r[2][e["avant"]] = r[2].get(e["avant"], 0) + 1
        if e["apres"] not in r[3].split("+"):                # Crimson ancien avec des Crimson Heads
            pieces[e["piece"]] = r[:3] + (r[3] + "+" + e["apres"],)
    # zombies qui ne changent que d'apparence : rien à annoncer
    return [pieces[k] for k in sorted(pieces) if set(pieces[k][2]) != {pieces[k][3]}]
