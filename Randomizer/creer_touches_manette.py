"""
Touches de manette montrées à côté des onglets en mode manette (navigation_manette.py, 08/12/2026, demande de Jojo :
le dessin de Tk était crénelé et « très moche », les lettres seules pas assez visibles).
Dessinées à 4× puis réduites (bords lisses) :
  touche_LT.png, touche_RT.png  gâchettes : dessus arrondi, bas droit
  touche_LB.png, touche_RB.png  boutons de tranche : pastille

    python creer_touches_manette.py     (nécessite Pillow ; à refaire seulement si le dessin change)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
LARGEUR, HAUTEUR, ECHELLE = 46, 28, 4
FOND_APPLI = (21, 23, 28)              # COULEURS["fond"] de l'appli (#15171c)
CORPS, BORD, TEXTE = (52, 57, 68), (138, 144, 156), (255, 255, 255)
POLICES = ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf")


def police(taille):
    for nom in POLICES:
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default()


def forme(taille, boite, r_haut, r_bas):
    """Masque : rectangle aux coins du haut arrondis de r_haut, ceux du bas de r_bas."""
    masque = Image.new("L", taille, 0)
    milieu = (boite[1] + boite[3]) // 2
    haut = Image.new("L", taille, 0)
    ImageDraw.Draw(haut).rounded_rectangle(boite, radius=r_haut, fill=255)
    bas = Image.new("L", taille, 0)
    ImageDraw.Draw(bas).rounded_rectangle(boite, radius=r_bas, fill=255)
    masque.paste(haut.crop((0, 0, taille[0], milieu)), (0, 0))
    masque.paste(bas.crop((0, milieu, taille[0], taille[1])), (0, milieu))
    return masque


def touche(texte, gachette):
    l, h, e = LARGEUR * ECHELLE, HAUTEUR * ECHELLE, ECHELLE
    image = Image.new("RGBA", (l, h), FOND_APPLI + (0,))
    boite = (e, e, l - e - 1, h - e - 1)
    rond = h // 2 - e
    # gâchette : dessus très arrondi, bas presque droit ; bouton de tranche : pastille
    r_haut, r_bas = (rond, 3 * e) if gachette else (rond, rond)
    bord = int(1.5 * e)
    image.paste(BORD + (255,), (0, 0), forme((l, h), boite, r_haut, r_bas))
    interieur = (boite[0] + bord, boite[1] + bord, boite[2] - bord, boite[3] - bord)
    image.paste(CORPS + (255,), (0, 0), forme((l, h), interieur, max(1, r_haut - bord), max(1, r_bas - bord)))
    d = ImageDraw.Draw(image)
    f = police(13 * ECHELLE)
    x0, y0, x1, y1 = d.textbbox((0, 0), texte, font=f)
    d.text(((l - (x1 - x0)) / 2 - x0, (h - (y1 - y0)) / 2 - y0), texte, font=f, fill=TEXTE)
    return image.resize((LARGEUR, HAUTEUR), Image.LANCZOS)


if __name__ == "__main__":
    for nom, gachette in (("LT", True), ("RT", True), ("LB", False), ("RB", False)):
        touche(nom, gachette).save(ICI / f"touche_{nom}.png")
        print("écrit :", ICI / f"touche_{nom}.png")
