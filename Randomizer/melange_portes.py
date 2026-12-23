"""Portes aléatoires (23/12/2026) : toutes les portes du jeu mélangées ensemble, manoir, cour, résidence et laboratoire.

Une liaison = deux portes, une de chaque côté. Mélanger, c'est former de nouvelles liaisons : la porte A mène devant la
porte B, et la porte B ramène devant la porte A. Chaque porte prend donc l'arrivée que donnait l'autre côté de sa
nouvelle voisine. Toutes les pièces restent reliées entre elles.
"""
import random
from collections import defaultdict, namedtuple

try:
    from portes_jeu import PORTES
except ImportError:                    # données absentes : l'option reste grisée dans l'appli
    PORTES = []

# n : numéro de la porte dans sa pièce ; vers, camera, pos, angle : où elle mène dans le jeu d'origine ; serrure : code
Fiche = namedtuple("Fiche", "piece n vers camera pos angle serrure")
SERRURE_DU_JEU = 255
# Fiches laissées par le jeu mais sans porte (arrivée par défaut, la même partout, ou à zéro)
SANS_PORTE = {("10E", 0), ("111", 0), ("115", 2), ("118", 0), ("20C", 0), ("20D", 2), ("20E", 3), ("213", 0),
              ("21B", 0), ("401", 0), ("40A", 0), ("40F", 0), ("502", 0), ("50A", 0)}

# Vraies portes du décor, mais verrouillées des deux côtés jusqu'à la fin du jeu : jamais dans le mélange.
# 507 <-> 50C : la seconde porte de la morgue ; on n'y entre que par la salle O (505) (23/12/2026)
FAUSSES_PORTES = {("50C", 4), ("507", 1)}
# Porte pas encore vérifiée en jeu : laissée à sa place
PORTES_DOUTEUSES = {("213", 2), ("216", 0)}
# Placard des tenues (107 <-> 11C) : mélangé seulement si la partie donne sa clé (le jeu n'active cette porte qu'à cette
# condition : ligne « placard = 1 » de la seed, ou « une fois de plus »)
PORTES_PLACARD = {("107", 2), ("11C", 0)}


def lire_fiches(classeur, placard=False):
    """Onglet « Portes » du tableur (openpyxl). placard : la clé du placard des tenues est dans la partie."""
    fiches, exclues = [], SANS_PORTE | FAUSSES_PORTES | PORTES_DOUTEUSES | (set() if placard else PORTES_PLACARD)
    for r in classeur["Portes"].iter_rows(min_row=2, values_only=True):
        if r and r[0] and (str(r[0]).upper(), int(r[2])) not in exclues:
            fiches.append(Fiche(str(r[0]).upper(), int(r[2]), str(r[3]).upper(), int(r[5]),
                                (float(r[6]), float(r[7]), float(r[8])), float(r[9]), int(str(r[10] or "0"), 16)))
    return fiches


def fiches_du_jeu(placard=False):
    """Comme lire_fiches, depuis portes_jeu.py (livré avec l'appli)."""
    exclues = SANS_PORTE | FAUSSES_PORTES | PORTES_DOUTEUSES | (set() if placard else PORTES_PLACARD)
    return [Fiche(*p) for p in PORTES if p[:2] not in exclues]


def cotes(fiches):
    """[(portes du côté A, portes du côté B)] des liaisons du jeu (deux fiches pour une même porte : même côté), puis
    les fiches à part : passages dans une même pièce, portes sans retour."""
    par = defaultdict(list)
    for f in fiches:
        par[(f.piece, f.vers)].append(f)
    liaisons, internes, sans_retour = [], [], []
    for (a, b), l in sorted(par.items()):
        if a == b:
            internes += l
        elif (b, a) not in par:
            sans_retour += l
        elif a < b:
            liaisons.append((l, par[(b, a)]))
    return liaisons, internes, sans_retour


def _composantes(pieces, liens):
    parent = {p: p for p in pieces}

    def racine(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in liens:
        parent[racine(a)] = racine(b)
    return len({racine(p) for p in pieces})


PATIENCE = 3000                       # échanges sans progrès avant d'abandonner ce mélange (un autre est tiré)


def melanger(fiches, graine, defauts_logique=None):
    """Nouvelles liaisons : [(côté, côté)], un côté = (ses portes, les portes qui lui faisaient face).
    defauts_logique : fonction donnant le nombre de défauts d'une liste de liaisons (voir logique_portes)."""
    rng = random.Random(f"portes-{graine}")
    liaisons, internes, sans_retour = cotes(fiches)
    tous = [c for a, b in liaisons for c in ((a, b), (b, a))]
    piece = lambda c: c[0][0].piece                                             # noqa: E731
    pieces = sorted({f.piece for f in fiches} | {f.vers for f in fiches})
    fixes = [(f.piece, f.vers) for f in sans_retour]
    valide = lambda c, d: piece(d) not in (piece(c), c[0][0].vers) and piece(c) != d[0][0].vers    # noqa: E731
    rng.shuffle(tous)
    n = len(tous) // 2
    paires = [[tous[2 * i], tous[2 * i + 1]] for i in range(n)]

    def defauts(l):
        return sum(not valide(*p) for p in l)

    def score():
        fautes = defauts(paires) * 1000 + _composantes(pieces, [(piece(c), piece(d)) for c, d in paires] + fixes)
        return fautes + (100 * defauts_logique(paires) if defauts_logique else 0)
    actuel, depuis = score(), 0
    for _ in range(20000):
        depuis += 1
        if actuel == 1 or depuis > PATIENCE:
            break
        i, j = rng.sample(range(n), 2)
        k = rng.randrange(2)
        paires[i][1], paires[j][k] = paires[j][k], paires[i][1]
        nouveau = score()
        if nouveau <= actuel:
            depuis = depuis if nouveau == actuel else 0
            actuel = nouveau
        else:
            paires[i][1], paires[j][k] = paires[j][k], paires[i][1]
    if actuel != 1:
        raise ValueError(f"portes : pas de mélange valable pour la graine {graine}")
    return paires, internes, sans_retour



# (0x0B, le placard des tenues : seulement si sa porte est mélangée)
# Codes de serrure du jeu (bits 0 à 6) qui demandent une clé -> objet (table du jeu en bhd.exe+82FF20). Le bit 0x80 ne
# ferme rien : il interdit la porte au personnage qui accompagne. 15 / 16 : verrou, côté qui ouvre / côté fermé.
CLE_DE_SERRURE = {0x01: 44, 0x03: 45, 0x04: 46, 0x05: 47, 0x06: 48, 0x07: 49, 0x08: 50, 0x09: 54, 0x0B: 62, 0x0C: 63, 0x0D: 110,
                  0x14: 30}
PREMIER_DRAPEAU = 0x80


def serrures_du_jeu(fiches):
    """Codes des portes à clé du jeu, une fois par liaison. La quantité d'une clé dans le jeu est le nombre de serrures
    qu'elle ouvre (elle baisse à chaque porte, à zéro le jeu propose de la jeter) : on garde donc ces nombres."""
    codes = []
    for a, b in cotes(fiches)[0]:
        c = {f.serrure & 0x7F for f in a + b} & set(CLE_DE_SERRURE)
        codes += sorted(c)[:1]
    return codes


def melanger_serrures(fiches, paires, graine, permises=None):
    """{numéro de la liaison dans « paires » : code} : les serrures à clé du jeu, posées au hasard sur les liaisons
    (permises : numéros où l'on peut en poser)."""
    codes = serrures_du_jeu(fiches)
    choix = sorted(permises) if permises is not None else range(len(paires))
    return dict(zip(random.Random(f"serrures-{graine}").sample(choix, len(codes)), codes))


def lignes_seed(paires, serrure=SERRURE_DU_JEU, internes=(), serrures=None):
    """Lignes « porte = » de la seed, lues par la DLL. serrure : code imposé à toutes les portes (essais).
    serrures : {numéro de la liaison : code} ; la même des deux côtés, ouverte une fois pour toutes (un drapeau chacune)."""
    def ligne(f, but, code, drapeau=0):
        return (f"    {{ porte = 0x{f.piece}, {f.n}, 0x{but.vers}, {but.camera}, {code}, {but.pos[0]:.2f}, "
                f"{but.pos[1]:.2f}, {but.pos[2]:.2f}, {but.angle:.4f}{f', {drapeau}' if drapeau else ''} }},")
    lignes = []
    drapeaux = {i: PREMIER_DRAPEAU + k for k, i in enumerate(sorted(serrures or {}))}
    for i, (c, d) in enumerate(paires):
        code = (serrures or {}).get(i, serrure)
        drapeau = drapeaux.get(i, 0)
        for (portes, _), (_, face) in ((c, d), (d, c)):
            lignes += [ligne(f, face[0], code, drapeau) for f in portes]     # face[0] menait devant l'autre porte
    if serrure != SERRURE_DU_JEU:
        lignes += [ligne(f, f, serrure) for f in internes]
    return sorted(lignes)
