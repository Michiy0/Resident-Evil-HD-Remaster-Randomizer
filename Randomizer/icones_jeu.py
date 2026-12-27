"""Icônes d'objets pour les messages en jeu (Archipelago, 07/12/2026).

Le jeu range une icône par objet dans nativePC/arc/id/e_rom/subscr/itemicon.arc : iNNNs_ID.tex, 128 x 128, DXT5 avec
transparence, NNN = numéro de l'objet (le même que dans la seed). On en fait une planche PNG de 16 x 16 cases de 64 px
(case n° N = objet N), écrite dans le dossier du jeu sous le nom randomizer_icones.png : la DLL la charge et dessine
l'icône là où un message contient la balise {#N}.

Rien n'est copié du jeu dans le randomizer : la planche est fabriquée sur la machine du joueur, à partir de SON jeu.
"""
import io
import os
import struct

import modeles_sol

NOM_PLANCHE = "randomizer_icones.png"
CASE = 64                  # taille d'une icône dans la planche (pixels)
COLONNES = 16              # 16 x 16 cases : numéros 0 à 255
ARCHIVE = os.path.join("nativePC", "arc", "id", "e_rom", "subscr", "itemicon.arc")


def _dxt5(donnees, largeur, hauteur):
    """Décode une image DXT5 -> bytearray RGBA (largeur x hauteur). Sans Pillow (11/12/2026 : Pillow n'est pas dans
    l'exe, la planche n'était jamais fabriquée chez les joueurs)."""
    rgba = bytearray(largeur * hauteur * 4)
    pos = 0
    for by in range(0, hauteur, 4):
        for bx in range(0, largeur, 4):
            a0, a1 = donnees[pos], donnees[pos + 1]
            bits_a = int.from_bytes(donnees[pos + 2:pos + 8], "little")
            if a0 > a1:
                alphas = [a0, a1] + [((7 - k) * a0 + k * a1) // 7 for k in range(1, 7)]
            else:
                alphas = [a0, a1] + [((5 - k) * a0 + k * a1) // 5 for k in range(1, 5)] + [0, 255]
            c0, c1, bits_c = struct.unpack_from("<HHI", donnees, pos + 8)
            pos += 16
            couleurs = []
            for c in (c0, c1):
                r, g, b = (c >> 11) & 31, (c >> 5) & 63, c & 31
                couleurs.append(((r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)))
            (r0, g0, b0), (r1, g1, b1) = couleurs
            couleurs.append(((2 * r0 + r1) // 3, (2 * g0 + g1) // 3, (2 * b0 + b1) // 3))
            couleurs.append(((r0 + 2 * r1) // 3, (g0 + 2 * g1) // 3, (b0 + 2 * b1) // 3))
            for k in range(16):
                x, y = bx + (k & 3), by + (k >> 2)
                if x >= largeur or y >= hauteur:
                    continue
                r, g, b = couleurs[(bits_c >> (2 * k)) & 3]
                i = (y * largeur + x) * 4
                rgba[i:i + 4] = bytes((r, g, b, alphas[(bits_a >> (3 * k)) & 7]))
    return rgba


def _image_tex(donnees):
    """Texture MT Framework (TEX v0x9D, une seule image DXT5) -> (largeur, hauteur, RGBA). None si le format diffère."""
    if len(donnees) < 20 or donnees[:4] != b"TEX\0":
        return None
    d1, d2, d3 = struct.unpack_from("<III", donnees, 4)
    if d1 & 0xFFF != 0x9D:
        return None
    largeur, hauteur = (d2 >> 6) & 0x1FFF, (d2 >> 19) & 0x1FFF
    mips, format_ = d2 & 0x3F, (d3 >> 8) & 0xFF
    if format_ != 0x18 or mips != 1:        # 0x18 = DXT5 (seul format vu dans itemicon.arc)
        return None
    debut = 16 + 4 * mips                    # en-tête + table des positions des niveaux
    taille = (largeur // 4) * (hauteur // 4) * 16
    if len(donnees) < debut + taille:
        return None
    return largeur, hauteur, _dxt5(donnees[debut:debut + taille], largeur, hauteur)


def _reduire(largeur, hauteur, rgba):
    """Réduit à CASE x CASE par moyenne de blocs (couleurs pondérées par l'opacité, bords nets)."""
    pas_x, pas_y = largeur // CASE, hauteur // CASE
    sortie = bytearray(CASE * CASE * 4)
    n = pas_x * pas_y
    for y in range(CASE):
        for x in range(CASE):
            r = g = b = a = 0
            for dy in range(pas_y):
                i = ((y * pas_y + dy) * largeur + x * pas_x) * 4
                for _ in range(pas_x):
                    al = rgba[i + 3]
                    r += rgba[i] * al
                    g += rgba[i + 1] * al
                    b += rgba[i + 2] * al
                    a += al
                    i += 4
            j = (y * CASE + x) * 4
            if a:
                sortie[j:j + 4] = bytes((r // a, g // a, b // a, a // n))
    return sortie


def _ecrire_png(chemin, largeur, hauteur, rgba):
    import zlib

    def bloc(type_, donnees):
        return struct.pack(">I", len(donnees)) + type_ + donnees + struct.pack(">I", zlib.crc32(type_ + donnees))
    lignes = b"".join(b"\0" + bytes(rgba[y * largeur * 4:(y + 1) * largeur * 4]) for y in range(hauteur))
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", largeur, hauteur, 8, 6, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(lignes, 9)) + bloc(b"IEND", b""))


def fabriquer(dossier_jeu):
    """Fabrique randomizer_icones.png dans le dossier du jeu. Renvoie le nombre d'icônes placées."""
    cote = CASE * COLONNES
    planche = bytearray(cote * cote * 4)
    placees = 0
    for nom, donnees in modeles_sol.lire_arc(os.path.join(dossier_jeu, ARCHIVE)):
        base = nom.replace("\\", "/").rsplit("/", 1)[-1]          # i046s_ID.tex
        if not (base.startswith("i") and base[1:4].isdigit() and base[4:].lower() == "s_id.tex"):
            continue
        numero = int(base[1:4])
        image = _image_tex(donnees)
        if image is None or numero >= COLONNES * COLONNES or image[0] < CASE or image[1] < CASE:
            continue
        petite = _reduire(*image)
        ox, oy = (numero % COLONNES) * CASE, (numero // COLONNES) * CASE
        for y in range(CASE):
            i = ((oy + y) * cote + ox) * 4
            planche[i:i + CASE * 4] = petite[y * CASE * 4:(y + 1) * CASE * 4]
        placees += 1
    chemin = os.path.join(dossier_jeu, NOM_PLANCHE)
    temporaire = chemin + ".tmp"
    _ecrire_png(temporaire, cote, cote, planche)
    os.replace(temporaire, chemin)
    return placees


# Plan de la pièce (interface en jeu, 27/12/2026) : les formes des pièces, dessinées en blanc plein dans les cartes du jeu
# (map_stNN.arc, pages stNN_1P), réunies sur une planche que la DLL colore. Les blocs DXT5 sont repris tels quels, avec leur
# transparence ; seule leur couleur est mise en blanc.
NOM_PLANS = "randomizer_plans.dds"
ARCHIVE_PLANS = "nativePC/arc/id/e_rom/subscr/map_st{:02}.arc"
LARGEUR_PLANS, HAUTEUR_PLANS = 2048, 3072
# page -> place dans la planche et taille ; les mêmes places sont dans randomizer.c (plan_piece)
PAGES_PLANS = {"st01_10": (0, 0, 1024, 1024), "st02_10": (1024, 0, 1024, 1024), "st03_10": (0, 1024, 1024, 1024),
               "st04_10": (1024, 1024, 1024, 1024), "st05_10": (0, 2048, 1024, 512), "st03_11": (1024, 2048, 512, 1024)}


def fabriquer_plans(dossier_jeu):
    """Fabrique randomizer_plans.dds dans le dossier du jeu. Une page absente ou d'un autre format (jeu modifié) reste vide :
    seules ses pièces n'ont pas de plan. Lève ValueError si aucune page ne va."""
    rangee = LARGEUR_PLANS // 4 * 16                     # octets d'une rangée de blocs 4 x 4
    planche, vues = bytearray(rangee * (HAUTEUR_PLANS // 4)), set()
    for stade in range(1, 6):
        try:
            pages = list(modeles_sol.lire_arc(os.path.join(dossier_jeu, ARCHIVE_PLANS.format(stade))))
        except Exception:                                # archive absente ou illisible
            continue
        for nom, donnees in pages:
            page = nom.replace("\\", "/").rsplit("/", 1)[-1][:7]
            if page not in PAGES_PLANS or donnees[:4] != b"TEX\0":
                continue
            x, y, largeur, hauteur = PAGES_PLANS[page]
            d2, d3 = struct.unpack_from("<II", donnees, 8)
            if ((d2 >> 6) & 0x1FFF, (d2 >> 19) & 0x1FFF, d2 & 0x3F, (d3 >> 8) & 0xFF) != (largeur, hauteur, 1, 0x2B) \
                    or len(donnees) != 20 + largeur * hauteur:
                continue
            pas = largeur // 4 * 16
            for r in range(hauteur // 4):
                i = (y // 4 + r) * rangee + x // 4 * 16
                planche[i:i + pas] = donnees[20 + r * pas:20 + (r + 1) * pas]
            vues.add(page)
    if not vues:
        raise ValueError("pages de carte absentes")
    blocs = len(planche) // 16
    for k in range(8, 16):                               # couleur de chaque bloc : blanc
        planche[k::16] = (b"\xff" if k < 12 else b"\0") * blocs
    entete = struct.pack("<4s7I44x", b"DDS ", 124, 0x81007, HAUTEUR_PLANS, LARGEUR_PLANS, len(planche), 0, 1)
    entete += struct.pack("<2I4s5I5I", 32, 4, b"DXT5", 0, 0, 0, 0, 0, 0x1000, 0, 0, 0, 0)
    chemin = os.path.join(dossier_jeu, NOM_PLANS)
    with open(chemin + ".tmp", "wb") as f:
        f.write(entete + planche)
    os.replace(chemin + ".tmp", chemin)


def plans_presents(dossier_jeu):
    return os.path.isfile(os.path.join(dossier_jeu, NOM_PLANS))


def presente(dossier_jeu):
    return os.path.isfile(os.path.join(dossier_jeu, NOM_PLANCHE))


def retirer(dossier_jeu):
    try:
        os.remove(os.path.join(dossier_jeu, NOM_PLANCHE))
    except FileNotFoundError:
        pass


if __name__ == "__main__":
    import sys
    dossier = sys.argv[1] if len(sys.argv) > 1 else \
        r"C:\Program Files (x86)\Steam\steamapps\common\Resident Evil Biohazard HD REMASTER"
    print(f"{fabriquer(dossier)} icônes -> {os.path.join(dossier, NOM_PLANCHE)}")
