"""Portraits de Chris et de Jill pour le choix du personnage (Jojo, 12/12/2026).

Ce sont les images de l'écran de sélection du personnage du jeu : nativePC/arc/id/e_rom/introduction/introduction.arc,
cs_chris01_ID_RAW.tex et cs_jill01_ID_RAW.tex (tenues de base), 1024 × 1024, pixels bruts BGRA (format 0x28).
Comme les icônes des messages en jeu (icones_jeu.py), rien n'est copié du jeu dans le randomizer : les portraits
sont fabriqués en mémoire au lancement, à partir du jeu installé du joueur, puis cadrés sur le visage.

Tout est en Python pur, sans Pillow (absent de l'exe) : lecture des pixels, cadrage, réduction (moyenne par blocs),
gris pour le personnage non choisi, coins arrondis lissés. Le résultat est une chaîne de pixels prête pour
tk.PhotoImage.put (environ 0,2 s pour les quatre images, dans un fil). Sans le jeu : pas de portrait."""
import struct
from pathlib import Path

ARCHIVE = Path("nativePC") / "arc" / "id" / "e_rom" / "introduction" / "introduction.arc"
TEXTURES = {"Chris": "cs_chris01_ID_RAW.tex", "Jill": "cs_jill01_ID_RAW.tex"}
SEUIL = 40                     # alpha au-dessus duquel un pixel fait partie du personnage
# réglage fin du centrage, en pixels de la texture (Jojo, 12/12/2026 : Jill « pile au milieu ») : la peau éclairée de
# son cou et ses cheveux châtains tirent la détection de 20 px vers la droite ; vérifié en comparant 375 / 385 / 395
AJUSTEMENT_X = {"Jill": -20}


def _texture_brute(donnees):
    """TEX (v0x9D) au format 0x28 -> (largeur, hauteur, pixels BGRA), sinon None."""
    if donnees[:4] != b"TEX\0":
        return None
    d1, d2, d3 = struct.unpack_from("<III", donnees, 4)
    largeur, hauteur, mips, format_ = (d2 >> 6) & 0x1FFF, (d2 >> 19) & 0x1FFF, d2 & 0x3F, (d3 >> 8) & 0xFF
    debut = 16 + 4 * mips
    if d1 & 0xFFF != 0x9D or format_ != 0x28 or len(donnees) < debut + largeur * hauteur * 4:
        return None
    return largeur, hauteur, donnees[debut:debut + largeur * hauteur * 4]


def _cadre(largeur, hauteur, pixels, decalage=0):
    """(x, y, côté) du carré centré sur le visage. Le haut de la silhouette donne le sommet de la tête ; l'axe
    vertical est le milieu des pixels de peau à hauteur du visage (Jojo, 12/12/2026 : centrer sur la silhouette
    décalait Jill, dont les cheveux et le béret débordent d'un côté)."""
    alpha = pixels[3::4]
    lignes = [y for y in range(hauteur) if max(alpha[y * largeur:(y + 1) * largeur]) > SEUIL]
    y0, y1 = lignes[0], lignes[-1]
    h = y1 - y0
    xs = []
    for y in range(y0 + int(h * 0.06), y0 + int(h * 0.20), 2):     # du front au menton, une ligne sur deux
        base = y * largeur * 4
        for x in range(0, largeur, 2):
            i = base + x * 4
            b, g, r, a = pixels[i], pixels[i + 1], pixels[i + 2], pixels[i + 3]
            if a > 200 and r > 90 and r > g + 12 and g > b and r - b > 30:    # teinte de peau
                xs.append(x)
    if len(xs) > 50:
        xs.sort()
        cx = (xs[len(xs) // 10] + xs[len(xs) * 9 // 10]) // 2    # milieu du visage (sans les pixels isolés)
    else:                                                        # repli : milieu de la silhouette
        cx = (min(x for x in range(largeur) if max(alpha[x::largeur]) > SEUIL)
              + max(x for x in range(largeur) if max(alpha[x::largeur]) > SEUIL)) // 2
    cx += decalage
    cote = int(h * 0.38)
    return cx - cote // 2, max(0, y0 - cote // 12), cote


def _melange(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _hex(c):
    return "#%02x%02x%02x" % c


def _rgb(couleur):
    return tuple(int(couleur[i:i + 2], 16) for i in (1, 3, 5))


def fabriquer(dossier_jeu, taille, fonds):
    """{personnage: {fond: données pour PhotoImage.put}} (appelé dans un fil). fonds : {nom: (couleur de la carte,
    couleur du médaillon derrière la tête, en couleurs ?)} ; un portrait par fond (Tk n'a pas de transparence
    partielle), en gris et plus sombre pour le personnage non choisi. {} si le jeu ou l'archive manque."""
    import modeles_sol
    chemin = Path(dossier_jeu or ".") / ARCHIVE
    if not chemin.is_file():
        return {}
    try:
        textures = {n.replace("\\", "/").rsplit("/", 1)[-1]: d for n, d in modeles_sol.lire_arc(chemin)}
    except (OSError, ValueError):
        return {}
    # coins arrondis : part de chaque pixel dans le carré arrondi (distance signée, lissée)
    r = taille / 8
    demi = taille / 2

    def dans_carre(x, y):
        qx, qy = abs(x + .5 - demi) - (demi - r), abs(y + .5 - demi) - (demi - r)
        d = (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** .5 + min(max(qx, qy), 0) - r + .5
        return min(max(.5 - d, 0), 1)
    masque = [[dans_carre(x, y) for x in range(taille)] for y in range(taille)]

    resultat = {}
    for perso, nom in TEXTURES.items():
        texture = _texture_brute(textures.get(nom, b""))
        if texture is None:
            continue
        largeur, hauteur, pixels = texture
        x0, y0, cote = _cadre(largeur, hauteur, pixels, AJUSTEMENT_X.get(perso, 0))
        # réduction : chaque pixel du portrait = moyenne (pondérée par l'alpha) du bloc source qu'il couvre
        vignette = []
        for y in range(taille):
            sy0, sy1 = y0 + y * cote // taille, y0 + (y + 1) * cote // taille
            ligne = []
            for x in range(taille):
                sx0, sx1 = x0 + x * cote // taille, x0 + (x + 1) * cote // taille
                rr = gg = bb = aa = n = 0
                for sy in range(sy0, max(sy1, sy0 + 1)):
                    if not 0 <= sy < hauteur:
                        continue
                    base = sy * largeur
                    for sx in range(max(sx0, 0), min(max(sx1, sx0 + 1), largeur)):
                        i = (base + sx) * 4
                        a = pixels[i + 3]
                        bb += pixels[i] * a
                        gg += pixels[i + 1] * a
                        rr += pixels[i + 2] * a
                        aa += a
                        n += 1
                ligne.append((rr / aa, gg / aa, bb / aa, aa / n / 255) if aa else (0, 0, 0, 0))
            vignette.append(ligne)
        resultat[perso] = {}
        for fond, (couleur, medaillon, en_couleurs) in fonds.items():
            c_fond, c_med = _rgb(couleur), _rgb(medaillon)
            lignes = []
            for y in range(taille):
                rangee = []
                for x in range(taille):
                    rr, gg, bb, a = vignette[y][x]
                    if not en_couleurs:                       # gris (15 % de couleur) et plus sombre
                        lum = .3 * rr + .59 * gg + .11 * bb
                        rr, gg, bb = ((lum + (c - lum) * .15) * .65 for c in (rr, gg, bb))
                    pixel = _melange(c_med, (rr, gg, bb), a)                  # tête sur le médaillon
                    rangee.append(_hex(_melange(c_fond, pixel, masque[y][x])))  # médaillon arrondi sur la carte
                lignes.append("{" + " ".join(rangee) + "}")
            resultat[perso][fond] = " ".join(lignes)
    return resultat
