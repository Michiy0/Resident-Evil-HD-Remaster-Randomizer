"""Couleurs du tracker en jeu selon l'accès (31/12/2026, idée de Jojo) : la logique des lieux, dans un petit format texte que la
DLL sait lire. Portes d'origine : tables déjà dans la DLL (acces_carte.h). Portes mélangées : lignes « acces = » de la seed.

    D piece                                   pièce de départ
    P piece vers forme                        passage
    J piece jeton forme                       jeton obtenu dans cette pièce (énigme, objet jamais mélangé)
    L piece empreinte objet region risque forme     lieu ; risque = 1 : la logique n'y met jamais rien d'important
forme : « - » = rien ; « 45&72|48 » = (45 et 72) ou 48 ; « jeton*3 » = trois fois. Jeton : numéro d'objet du jeu ou nom ;
« vu_xxx » : la région xxx est atteinte."""
VIEILLE_CLE = 44


def empreinte(texte):
    """Première empreinte du lieu ; 0 pour les repères spéciaux (« examen69 », « objD7 » …) : la pièce et l'objet suffisent."""
    try:
        return int(str(texte), 16)
    except ValueError:
        return 0


def forme(alternatives):
    """[[[jeton, nombre], …], …] -> texte. Vieilles clés : une seule suffit, la DLL regarde celles qu'on porte encore."""
    def un(j, n):
        j = str(j).replace("region:", "vu_")
        return f"{j}*{n}" if n > 1 and j != str(VIEILLE_CLE) else j
    textes = ["&".join(un(j, n) for j, n in alt) for alt in alternatives]
    return "-" if "" in textes or not textes else "|".join(textes)


def ligne_lieu(piece, empreinte, objet, region, risque, alternatives):
    if (piece, objet) == ("116", 6):         # fusil du mur : le piège est coupé si un autre objet y est (31/12/2026), sinon risqué
        risque, alternatives = 1, [[]]
    if (piece, objet) == ("30b", 12):        # Chris : la porte se referme ; sans le lance-flammes sur soi, on n'en ressort pas
        risque, alternatives = 1, [[b for b in alt if str(b[0]) != "12"] for alt in alternatives]
    return f"L {piece} {empreinte:X} {objet} {region} {int(bool(risque))} {forme(alternatives)}"


def lignes_logique(logique):
    """Passages et énigmes, depuis les données du monde Archipelago."""
    return ([f"D {logique['depart']}"] + [f"P {a} {b} {forme(f)}" for a, b, f in logique["aretes"]] +
            [f"J {e['region']} {e['jeton']} {forme(e['forme'])}" for e in logique["evenements"]])


def lignes_portes(emplacements):
    """Seed à portes mélangées : la logique telle que logique_portes vient de la régler (à appeler avant choisir_personnage).
    emplacements : (piece, empreinte, objet, risque)"""
    import logique_cles as lc

    def cond(c):
        if c is None:
            return [[]]
        if isinstance(c, tuple):
            return [[[x, 1] for x in c]]
        speciales = {
            "vieille": [[[VIEILLE_CLE, 1]]], "couteau": [[["couteau", 1]]], "objet_mp": [[[53, 1]]],
            "deux_objets_mp": [[[53, 1], ["objet_mp_2", 1]]], "grotte": [[[67, 1], [60, 1]]], "poignee": [[[45, 1]], [[48, 1]]],
            "carburant": [[["capsule_pleine", 1]], [[31, 1]]], "medailles": [[[51, 1], [52, 1]]],
            "codes_mo": [[[93, 1], [94, 1], [95, 1], ["terminal_mo", 3]]],
            "arbre_cylindre": [[[122, 1], [123, 1]]], "courant_cuisine": [[["courant_cuisine", 1]]]}
        return speciales.get(c) or [[[lc.CLE[c], 1]]]
    lignes = [f"D {lc.DEPART}"] + [f"P {a} {b} {forme(cond(c))}" for a, b, c in lc.ARETES]
    lieux = {(p, o) for p, _, o, _ in emplacements}         # dons remplacés par un lieu mélangé : comme logique_cles.parcourir
    inutiles = {("216", 52) if ("216", 92) in lieux else (None, 52)} | ({("10f", 70)} & lieux)
    lignes += [f"J {p or lc.DEPART} {o} {forme([[[x, 1] for x in besoin]])}" for p, o, besoin in lc.DONS if (p, o) not in inutiles]
    for piece, empreinte, objet, risque in emplacements:
        besoin = [[x, 1] for x in lc.CONDITIONS.get((piece, objet), ()) + lc.CONDITIONS_APRES.get(piece, ())]
        if piece in lc.PIECES_APRES:
            besoin.append([f"vu_{lc.PIECES_APRES[piece]}", 1])
        lignes.append(ligne_lieu(piece.rstrip("+"), empreinte, objet, lc.piece_logique(piece, objet), risque, [besoin]))
    return lignes
