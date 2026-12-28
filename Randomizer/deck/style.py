"""Couleurs, polices et petits dessins de l'appli Deck.

Couleurs : celles de l'appli ordinateur (appli.theme.C, thème de saison compris) converties pour pygame.
Polices : système (Segoe UI sous Windows ; Noto Sans / DejaVu Sans / Cantarell sur le Deck), CJK en secours.
Tailles pensées pour l'écran 7 pouces du Deck en 1280 × 800 : rien sous 20 px."""
import pygame

from appli import theme

LARGEUR, HAUTEUR = 1280, 800
MARGE = 56                                     # marge gauche / droite du contenu


def rgb(couleur):
    couleur = couleur.lstrip("#")
    return tuple(int(couleur[i:i + 2], 16) for i in (0, 2, 4))


def melange(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Couleurs:
    """Lues dans theme.C à chaque appel (le thème de saison peut changer)."""

    def __getattr__(self, nom):
        return rgb(theme.C[nom])


C = Couleurs()

# ------------------------------------------------------------------ polices
_NOMS = {
    "normal": ("segoeui", "notosans", "notosansdisplay", "dejavusans", "cantarell", "liberationsans", "arial"),
    "gras": ("segoeuisemibold", "segoeuibold", "notosanssemibold", "notosansbold", "dejavusansbold",
             "cantarellbold", "liberationsansbold", "arialbold"),
    "cjk": ("yugothicui", "msgothic", "microsoftyahei", "notosanscjkjp", "notosanscjksc", "notosanscjk",
            "droidsansfallback", "wenquanyimicrohei"),
    # chinois simplifié : les polices japonaises de Windows n'ont pas tous ses signes (carrés à la place)
    "zh": ("microsoftyahei", "notosanscjksc", "notosanscjkjp", "notosanscjk", "droidsansfallback", "wenquanyimicrohei",
           "yugothicui", "msgothic"),
}
_cache = {}


def _chemin(famille):
    for nom in _NOMS[famille]:
        chemin = pygame.font.match_font(nom)
        if chemin:
            return chemin
    return None


def police(taille, gras=False, cjk=None):
    """Police mise en cache ; cjk : « cjk » (japonais) ou « zh » (chinois), les polices latines n'ont pas ces signes."""
    cle = (taille, gras, cjk)
    if cle not in _cache:
        chemin = (_chemin(cjk) if cjk else None) or _chemin("gras" if gras else "normal")
        f = pygame.font.Font(chemin, taille)
        if gras and chemin and "bold" not in chemin.lower() and "semibold" not in chemin.lower() and "bd" not in chemin.lower():
            f.set_bold(True)                       # pas de fichier gras : gras simulé
        _cache[cle] = f
    return _cache[cle]


LANGUE_CJK = {"ja": "cjk", "zh": "zh"}
langue_courante = "fr"


def P(taille, gras=False):
    """Police pour la langue de l'interface."""
    return police(taille, gras, LANGUE_CJK.get(langue_courante))


def _a_cjk(chaine):
    return any(ord(c) >= 0x2E80 for c in chaine)


def police_pour(chaine, taille, gras=False):
    """Police de la langue, ou police japonaise / chinoise si le texte en contient (noms des langues…)."""
    return police(taille, gras, "zh") if _a_cjk(chaine) and langue_courante not in LANGUE_CJK else P(taille, gras)


def largeur_texte(chaine, taille, gras=False):
    return police_pour(str(chaine), taille, gras).size(str(chaine))[0]


def texte(surface, chaine, pos, taille=24, couleur=None, gras=False, ancre="topleft"):
    """Écrit une ligne ; renvoie son rectangle."""
    chaine = str(chaine)
    img = police_pour(chaine, taille, gras).render(chaine, True, couleur or C.texte)
    rect = img.get_rect(**{ancre: pos})
    surface.blit(img, rect)
    return rect


def couper(chaine, taille, largeur, gras=False):
    """Découpe un texte en lignes qui tiennent dans largeur (mots ; caractères pour le japonais/chinois)."""
    f = P(taille, gras)
    lignes = []
    for paragraphe in str(chaine).split("\n"):
        mots = list(paragraphe) if langue_courante in LANGUE_CJK else paragraphe.split(" ")
        sep = "" if langue_courante in LANGUE_CJK else " "
        ligne = ""
        for mot in mots:
            essai = ligne + (sep if ligne else "") + mot
            if f.size(essai)[0] <= largeur or not ligne:
                ligne = essai
            else:
                lignes.append(ligne)
                ligne = mot
        lignes.append(ligne)
    return lignes


def paragraphe(surface, chaine, pos, largeur, taille=22, couleur=None, interligne=1.3, gras=False):
    """Texte sur plusieurs lignes ; renvoie la hauteur occupée."""
    x, y = pos
    pas = round(P(taille, gras).get_linesize() * interligne / 1.15)
    for ligne in couper(chaine, taille, largeur, gras):
        texte(surface, ligne, (x, y), taille, couleur, gras)
        y += pas
    return y - pos[1]


def hauteur_paragraphe(chaine, largeur, taille=22, interligne=1.3, gras=False):
    pas = round(P(taille, gras).get_linesize() * interligne / 1.15)
    return pas * len(couper(chaine, taille, largeur, gras))


def boite(surface, rect, couleur, rayon=14, bord=None, epaisseur=2):
    """Rectangle arrondi ; couleur None : contour seul."""
    if couleur is not None:
        pygame.draw.rect(surface, couleur, rect, border_radius=rayon)
    if bord:
        pygame.draw.rect(surface, bord, rect, epaisseur, border_radius=rayon)


def pastille(surface, centre, rayon, couleur):
    """Rond lissé (pygame ne lisse pas les cercles : dessin 4× plus grand puis réduit)."""
    r4 = rayon * 4
    img = pygame.Surface((r4 * 2 + 4, r4 * 2 + 4), pygame.SRCALPHA)
    pygame.draw.circle(img, couleur, (r4 + 2, r4 + 2), r4)
    img = pygame.transform.smoothscale(img, (rayon * 2 + 1, rayon * 2 + 1))
    surface.blit(img, img.get_rect(center=centre))


# ------------------------------------------------------------------ glyphes des boutons de la manette
COULEURS_BOUTONS = {"A": "#3dd68c", "B": "#ff6369", "X": "#5aa9ff", "Y": "#f5b544"}


def glyphe(surface, bouton, centre, taille=34):
    """Dessine un bouton de manette (A/B/X/Y ronds de couleur, LB/RB/LT/RT pastilles, croix, Start/Select).
    Renvoie la largeur occupée."""
    cx, cy = centre
    if bouton in COULEURS_BOUTONS:
        pastille(surface, centre, taille // 2, rgb("#2a2e38"))
        texte(surface, bouton, (cx, cy + 1), round(taille * .55), rgb(COULEURS_BOUTONS[bouton]), True, "center")
        return taille
    if bouton in ("LB", "RB", "LT", "RT", "L1", "R1", "L2", "R2"):
        largeur = round(taille * 1.45)
        r = pygame.Rect(0, 0, largeur, round(taille * .78))
        r.center = centre
        boite(surface, r, rgb("#2a2e38"), rayon=r.height // 2)
        texte(surface, bouton, r.center, round(taille * .45), rgb("#d6dae3"), True, "center")
        return largeur
    if bouton in ("START", "SELECT"):
        r = pygame.Rect(0, 0, round(taille * .9), round(taille * .9))
        r.center = centre
        pastille(surface, centre, r.width // 2, rgb("#2a2e38"))
        if bouton == "START":                     # trois traits (≡)
            for dy in (-6, 0, 6):
                pygame.draw.line(surface, rgb("#d6dae3"), (cx - 7, cy + dy), (cx + 7, cy + dy), 2)
        else:                                     # deux carrés (⧉)
            pygame.draw.rect(surface, rgb("#d6dae3"), (cx - 7, cy - 6, 9, 9), 2)
            pygame.draw.rect(surface, rgb("#d6dae3"), (cx - 2, cy - 2, 9, 9), 2)
        return r.width
    if bouton in ("CROIX", "HAUTBAS", "GAUCHEDROITE"):
        s = round(taille * .3)
        couleur = rgb("#d6dae3")
        fond = rgb("#2a2e38")
        pastille(surface, centre, taille // 2, fond)
        if bouton in ("CROIX", "HAUTBAS"):
            pygame.draw.polygon(surface, couleur, [(cx, cy - s - 4), (cx - s // 2 - 1, cy - 4), (cx + s // 2 + 1, cy - 4)])
            pygame.draw.polygon(surface, couleur, [(cx, cy + s + 4), (cx - s // 2 - 1, cy + 4), (cx + s // 2 + 1, cy + 4)])
        if bouton in ("CROIX", "GAUCHEDROITE"):
            pygame.draw.polygon(surface, couleur, [(cx - s - 4, cy), (cx - 4, cy - s // 2 - 1), (cx - 4, cy + s // 2 + 1)])
            pygame.draw.polygon(surface, couleur, [(cx + s + 4, cy), (cx + 4, cy - s // 2 - 1), (cx + 4, cy + s // 2 + 1)])
        return taille
    return 0


# ------------------------------------------------------------------ icônes des pages (dessinées 4× puis réduites : lissées)
_icones = {}


def icone(surface, nom, centre, taille, couleur):
    cle = (nom, taille, couleur)
    if cle not in _icones:
        import math
        k = 4
        s = taille * k
        img = pygame.Surface((s + 8 * k, s + 8 * k), pygame.SRCALPHA)
        x = y = s // 2 + 4 * k
        r = s // 2
        e = 3 * k                                         # épaisseur du trait
        if nom == "accueil":
            pygame.draw.polygon(img, couleur, [(x - r, y - r * .05), (x, y - r), (x + r, y - r * .05)], e)
            pygame.draw.rect(img, couleur, (x - r * .68, y - r * .1, r * 1.36, r * 1.05), e,
                             border_radius=2 * k)
        elif nom == "generer":
            pygame.draw.rect(img, couleur, (x - r, y - r, 2 * r, 2 * r), e, border_radius=6 * k)
            for dx, dy in ((-.45, -.45), (.45, .45), (0, 0), (.45, -.45), (-.45, .45)):
                pygame.draw.circle(img, couleur, (round(x + dx * r), round(y + dy * r)), round(r * .16))
        elif nom == "seed":
            pygame.draw.rect(img, couleur, (x - r * .78, y - r, r * 1.56, 2 * r), e, border_radius=4 * k)
            for d in (-.42, 0, .42):
                pygame.draw.line(img, couleur, (x - r * .42, y + d * r), (x + r * .42, y + d * r), e)
        elif nom == "qualite":
            pygame.draw.circle(img, couleur, (x, y), round(r * .5), e)
            for i in range(8):
                a = i * math.pi / 4
                pygame.draw.line(img, couleur, (x + math.cos(a) * r * .62, y + math.sin(a) * r * .62),
                                 (x + math.cos(a) * r, y + math.sin(a) * r), round(e * 1.4))
        elif nom == "sons":                               # deux croches
            for dx in (-.55, .7):
                pygame.draw.circle(img, couleur, (round(x + dx * r), round(y + r * .68)), round(r * .3))
                pygame.draw.line(img, couleur, (x + dx * r + r * .2, y + r * .68), (x + dx * r + r * .2, y - r * .8), e)
            pygame.draw.line(img, couleur, (x - r * .35, y - r * .8), (x + r * .9, y - r * .8), round(e * 1.8))
        elif nom == "ap":
            pygame.draw.circle(img, couleur, (x, y), r, e)
            pygame.draw.ellipse(img, couleur, (x - r * .46, y - r, r * .92, 2 * r), e)
            pygame.draw.line(img, couleur, (x - r, y), (x + r, y), e)
        _icones[cle] = pygame.transform.smoothscale(img, (img.get_width() // k, img.get_height() // k))
    img = _icones[cle]
    surface.blit(img, img.get_rect(center=centre))
