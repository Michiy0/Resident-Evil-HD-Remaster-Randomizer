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


def _image_tex(donnees):
    """Texture MT Framework (TEX v0x9D, une seule image DXT5) -> image Pillow RGBA. None si le format diffère."""
    from PIL import Image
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
    entete = (b"DDS " + struct.pack("<7I", 124, 0x1 | 0x2 | 0x4 | 0x1000 | 0x80000, hauteur, largeur, taille, 0, 1)
              + b"\0" * 44 + struct.pack("<2I4s5I", 32, 4, b"DXT5", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0))
    return Image.open(io.BytesIO(entete + donnees[debut:debut + taille])).convert("RGBA")


def fabriquer(dossier_jeu):
    """Fabrique randomizer_icones.png dans le dossier du jeu. Renvoie le nombre d'icônes placées."""
    from PIL import Image
    planche = Image.new("RGBA", (CASE * COLONNES, CASE * COLONNES), (0, 0, 0, 0))
    placees = 0
    for nom, donnees in modeles_sol.lire_arc(os.path.join(dossier_jeu, ARCHIVE)):
        base = nom.replace("\\", "/").rsplit("/", 1)[-1]          # i046s_ID.tex
        if not (base.startswith("i") and base[1:4].isdigit() and base[4:].lower() == "s_id.tex"):
            continue
        numero = int(base[1:4])
        image = _image_tex(donnees)
        if image is None or numero >= COLONNES * COLONNES:
            continue
        image = image.resize((CASE, CASE), Image.LANCZOS)
        planche.paste(image, ((numero % COLONNES) * CASE, (numero // COLONNES) * CASE))
        placees += 1
    chemin = os.path.join(dossier_jeu, NOM_PLANCHE)
    temporaire = chemin + ".tmp"
    planche.save(temporaire, "PNG", optimize=True)
    os.replace(temporaire, chemin)
    return placees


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
