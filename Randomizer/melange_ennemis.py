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
- Crimson Heads : debout (animation 10) ou couchés (animation 15 + octet 0x20), réveillés au passage du joueur ;
- chimères : seulement dans des pièces de plain-pied ; araignées : pas dans les pièces trop petites ; Tyrant : une pièce avec un seul ennemi ;
- serpents et abeilles : seulement placés, ceux d'origine restent ;
- Lisa : invincible, à esquiver ; très rare, une seule par seed, dans une pièce avec un seul ennemi ; celles des
  scènes restent à leur place ;
- zombies : une apparence par pièce (manoir, cimetière, labo), aussi pour les zombies d'origine quand toute la pièce
  peut changer ; Forest rare, un seul par seed, seul dans sa pièce, jamais sur le balcon."""
import random

from openpyxl import load_workbook

# identifiant -> (types d'origine, type placé, variantes, poids, sons à charger dans la pièce : None = sons propres)
FAMILLES = {
    "zombies": ((0x14, 0x15, 0x16, 0x20), 0x14, (0, 1, 2), 4, 0x14),
    "crimson": ((), 0x14, (0,), 3, 0x14),
    "chiens": ((0x09,), 0x09, (0, 1), 3, 0x09),
    "corbeaux": ((0x0A,), 0x0A, (0,), 1, 0x0A),
    "hunters": ((0x0F,), 0x0F, (0, 1), 2, None),
    "chimeres": ((0x10,), 0x10, (0,), 2, 0x10),
    "araignees": ((0x18,), 0x18, (0,), 2, 0x18),
    "requins": ((0x1B, 0x1C), 0x1B, (0,), .5, None),
    "tyrant": ((0x31,), 0x31, (0,), .5, None),
    "serpents": ((0x0B,), 0x0B, (0, 1), 2, 0x0B),
    "abeilles": ((0x0C,), 0x0C, (0,), 1.5, 0x0C),
    "lisa": ((0x13,), 0x13, (0,), 0, 0x13),                             # poids 0 : tirée à part (CHANCE_LISA)
}
# Apparences des zombies posés : (type, variantes, sons), poids. Toutes essayées en jeu le 19/12/2026.
APPARENCES = [((0x14, (0, 1, 2), 0x14), 4), ((0x15, (9,), 0x15), 2), ((0x16, (7,), 0x16), 1), ((0x1F, (8,), 0x1F), 1)]
FOREST = (0x21, (3,), 0x21)    # version normale, pas celle du bonus
CHANCE_FOREST, SANS_FOREST = .1, {"203"}            # par pièce à un seul ennemi qui reçoit des zombies
CHANCE_LISA = .25              # par seed
FAMILLE_DU_TYPE = {t: f for f, v in FAMILLES.items() for t in v[0]}
SOURCES = ("zombies", "chiens", "hunters", "chimeres", "araignees")      # familles qui peuvent être remplacées
PERSONNAGES = {0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30}                      # pas des ennemis
CRIMSON_ANCIEN = (0x22, 11)                                             # boss de la crypte : plus de vie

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
SANS_LISA = {"20E"}
REVEIL_CRIMSON = 75            # chance sur 100, à chaque visite, qu'un corps couché se relève au passage du joueur
PART_COUCHES = .6              # Crimson Heads couchés ; les autres sont debout
PART_ANCIEN = .12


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


def tirer(chemin, personnage, difficulte, graine, choisis=None):
    """Ennemis de la seed, ou None si aucun relevé ne convient. choisis : familles cochées (None = toutes).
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
        if piece in PIECES_EXCLUES or type_ in PERSONNAGES:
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
    lisa, forest_place = None, False
    if "lisa" in choisis:
        seules = [k for k, p in sorted(pieces.items()) if len(p["melanges"]) == 1 and not p["restent"]
                 and k not in SANS_LISA]
        if seules and hasard.random() < CHANCE_LISA:
            lisa = hasard.choice(seules)
    for piece, p in sorted(pieces.items()):
        if not p["melanges"]:
            continue
        natives, libre = {f for *_, f in p["melanges"]}, not p["restent"]
        possibles = []
        for famille in FAMILLES:
            if famille not in choisis or famille == "lisa":
                continue
            if libre:
                if famille == "chimeres" and piece not in PIECES_PLATES:
                    continue
                if famille == "araignees" and piece in PIECES_ETROITES:
                    continue
                if famille == "tyrant" and len(p["melanges"]) > 1:
                    continue
            elif famille == "crimson":
                if "zombies" not in natives:
                    continue
            elif famille not in natives | p["restent"] or famille not in ("zombies", "hunters"):
                continue
            possibles.append(famille)
        if piece == lisa:
            possibles = ["lisa"]
        if not possibles:
            continue
        famille = hasard.choices(possibles, [FAMILLES[f][3] or 1 for f in possibles])[0]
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
            if (origine == famille and ordinaire) or (partage and famille in ("zombies", "crimson") and origine != "zombies"):
                continue
            e = {"piece": piece, "nom": p["nom"], "drapeau": drapeau, "ancien": type_, "type": type_pose,
                 "variante": hasard.choice(variantes), "anim": 0, "octet": None, "avant": origine, "apres": famille}
            if famille == "crimson":
                couche = piece in PIECES_SANS_DEBOUT or hasard.random() < PART_COUCHES
                e["anim"], e["octet"] = (15, 0x20) if couche else (10, None)
                if not ancien_place and hasard.random() < PART_ANCIEN:
                    e["type"], e["variante"] = CRIMSON_ANCIEN
                    ancien_place = True
            ennemis.append(e)
            change = True
        if change and banque and not partage:
            sons.append({"piece": piece, "type": banque})
    return {"ennemis": ennemis, "sons": sons, "provisoire": provisoire, "releve": f"{personnage} {vrai}",
            "familles": sorted(choisis)}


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
    """[(pièce, nom, {famille d'origine: nombre}, famille placée)] pour le spoiler."""
    pieces = {}
    for e in (tirage or {}).get("ennemis", ()):
        r = pieces.setdefault(e["piece"], (e["piece"], e["nom"], {}, e["apres"]))
        r[2][e["avant"]] = r[2].get(e["avant"], 0) + 1
    # zombies qui ne changent que d'apparence : rien à annoncer
    return [pieces[k] for k in sorted(pieces) if set(pieces[k][2]) != {pieces[k][3]}]
