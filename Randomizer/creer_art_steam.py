"""
Images Steam du raccourci « Resident Evil HD Remaster Randomizer » (bouton « Ajouter à Steam », 07/12/2026).
Faites à partir du logo de Bana (creer_logo.py : le dé mordu), sans rien du jeu ni de son logo officiel :
  steam_jaquette.png  600 × 900   (bibliothèque, « pochette »)
  steam_banniere.png  920 × 430   (bannière horizontale, récents)
  steam_fond.png      1920 × 620  (haut de la page du jeu, sous le logo)
  steam_logo.png      1280 × 360  (logo transparent posé sur le fond)

    python creer_art_steam.py     (nécessite Pillow ; à refaire seulement si le dessin change)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import creer_logo

ICI = Path(__file__).resolve().parent
FOND, ROUGE, CLAIR = (17, 18, 23), (214, 57, 66), (236, 232, 226)
POLICES_TITRE = ("georgiab.ttf", "timesbd.ttf", "DejaVuSerif-Bold.ttf")
POLICES_SOUS = ("segoeuisb.ttf", "seguisb.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf")


def police(noms, taille):
    for nom in noms:
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default()


def fond(largeur, hauteur):
    """Fond sombre uni, léger halo rouge en haut, fin trait rouge en bas (Jojo, 27/12/2026 : plus de sang qui coule)."""
    im = Image.new("RGB", (largeur, hauteur), FOND)
    halo = Image.new("L", (largeur, hauteur), 0)
    ImageDraw.Draw(halo).ellipse((largeur * 0.15, -hauteur * 0.52, largeur * 0.85, hauteur * 0.44), fill=46)
    halo = halo.filter(ImageFilter.GaussianBlur(max(largeur, hauteur) / 9))
    im.paste(Image.new("RGB", im.size, (150, 34, 42)), (0, 0), halo)
    ImageDraw.Draw(im).rectangle((0, hauteur - max(4, hauteur // 135), largeur, hauteur), fill=(170, 40, 48))
    return im.convert("RGBA")


def embleme(taille):
    return creer_logo.dessiner().resize((taille, taille), Image.LANCZOS)


def texte_centre(im, y, texte, fonte, couleur, espacement=0):
    d = ImageDraw.Draw(im)
    largeur = d.textlength(texte, font=fonte) + espacement * (len(texte) - 1)
    x = (im.width - largeur) / 2
    for lettre in texte:
        d.text((x, y), lettre, font=fonte, fill=couleur)
        x += d.textlength(lettre, font=fonte) + espacement


def titre(im, x, y, largeur_max, echelle=1.0, centre=True):
    """« RANDOMIZER » en rouge, « RESIDENT EVIL HD REMASTER » au-dessus en clair. Renvoie la hauteur utilisée."""
    grand = police(POLICES_TITRE, round(110 * echelle))
    petit = police(POLICES_SOUS, round(34 * echelle))
    while ImageDraw.Draw(im).textlength("RANDOMIZER", font=grand) + 9 * 10 * echelle > largeur_max:
        echelle *= 0.95
        grand = police(POLICES_TITRE, round(110 * echelle))
        petit = police(POLICES_SOUS, round(34 * echelle))
    calque = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    haut = "RESIDENT EVIL HD REMASTER"
    esp_haut, esp_bas = 6 * echelle, 10 * echelle
    l_haut = d.textlength(haut, font=petit) + esp_haut * (len(haut) - 1)
    l_bas = d.textlength("RANDOMIZER", font=grand) + esp_bas * 9

    def ecrire(texte, fonte, couleur, esp, gauche, yy):
        xx = gauche
        for lettre in texte:
            d.text((xx, yy), lettre, font=fonte, fill=couleur)
            xx += d.textlength(lettre, font=fonte) + esp

    gauche_haut = x + ((largeur_max - l_haut) / 2 if centre else 0)
    gauche_bas = x + ((largeur_max - l_bas) / 2 if centre else 0)
    ecrire(haut, petit, CLAIR + (255,), esp_haut, gauche_haut, y)
    y_bas = y + 50 * echelle
    ombre = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ombre)
    ecrire("RANDOMIZER", grand, ROUGE + (255,), esp_bas, gauche_bas, y_bas)
    flou = calque.filter(ImageFilter.GaussianBlur(6 * echelle))
    noir = Image.new("RGBA", im.size, (0, 0, 0, 255))
    noir.putalpha(flou.getchannel("A").point(lambda v: v * 0.8))
    im.alpha_composite(noir)
    im.alpha_composite(calque)
    return 50 * echelle + 130 * echelle


def jaquette():
    im = fond(600, 900)
    e = embleme(330)
    im.alpha_composite(e, ((600 - 330) // 2, 210))
    titre(im, 30, 600, 540, echelle=0.62)
    return im


def banniere():
    im = fond(920, 430)
    e = embleme(270)
    im.alpha_composite(e, (60, (430 - 270) // 2 + 10))
    titre(im, 360, 150, 520, echelle=0.62, centre=False)
    return im


def fond_page():
    im = fond(1920, 620)
    # le dé, grand et effacé, à droite : le logo de Steam se pose à gauche
    e = embleme(560).filter(ImageFilter.GaussianBlur(2))
    e.putalpha(e.getchannel("A").point(lambda v: v * 0.35))
    im.alpha_composite(e, (1920 - 560 - 120, 50))
    return im


def logo():
    im = Image.new("RGBA", (1280, 360), (0, 0, 0, 0))
    im.alpha_composite(embleme(300), (20, 30))
    titre(im, 360, 95, 900, echelle=0.95, centre=False)
    return im


if __name__ == "__main__":
    for nom, image in (("steam_jaquette.png", jaquette()), ("steam_banniere.png", banniere()),
                       ("steam_fond.png", fond_page()), ("steam_logo.png", logo())):
        image.save(ICI / nom, optimize=True)
        print(nom, image.size)
