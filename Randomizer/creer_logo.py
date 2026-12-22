"""
Prépare les images du logo de l'appli. Le logo (un dé mordu qui saigne) a été créé par Bana Tarbiflette (22/12/2026).

Source : logo_bana.png (le logo de Bana, coins rendus transparents). Produit :
  logo.png (512 px), icone.png (256 px, fenêtre), icone.ico (16 à 256 px, exe), logo_entete.png (40 px),
  logo_credits.png (96 px).

    python creer_logo.py          (nécessite Pillow : python -m pip install pillow)
    python creer_logo.py importer image.png [suffixe]     nouvelle image de Bana, à fond noir opaque
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ICI = Path(__file__).resolve().parent
SOURCE = ICI / "logo_bana.png"


def detourer(image):
    """Rend transparent le noir autour du cadre rouge, sans toucher à l'intérieur ; bord du cadre adouci."""
    im = image.convert("RGB")
    n = im.width
    dehors = im.copy()
    for coin in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)):
        ImageDraw.floodfill(dehors, coin, (0, 255, 0), thresh=60)
    masque = Image.eval(ImageChops.subtract(dehors.getchannel("G"), im.getchannel("G")), lambda v: 255 if v > 120 else 0)
    # les 3 pixels du bord : opacité = part de rouge, couleur = rouge pur (sinon un liseré noir reste)
    bord = ImageChops.multiply(masque.filter(ImageFilter.MaxFilter(7)), ImageChops.invert(masque))
    alpha = Image.composite(im.getchannel("R"), ImageChops.invert(masque), bord)
    rouge = Image.composite(Image.new("RGB", im.size, (254, 0, 0)), im, bord)
    rouge.putalpha(alpha)
    return rouge.crop(rouge.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())


def dessiner():
    """Le logo, en grand, fond transparent."""
    return Image.open(SOURCE).convert("RGBA")


def reduire(image, n):
    return image.resize((n, n), Image.LANCZOS)


def petite(image, n):
    """Icône de 16 à 40 px : le dé agrandi, réduit directement à la bonne taille puis renforcé, et le cadre rouge
    redessiné en pixels entiers (1 ou 2) : tout reste net dans la barre des tâches."""
    k, trait = image.width, 1 if n < 28 else 2
    gauche, haut, cote = round(k * .125), round(k * .10), round(k * .76)
    de = image.convert("RGB").crop((gauche, haut, gauche + cote, haut + cote))
    dedans = n - 2 * trait
    de = de.resize((dedans, dedans), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6, 130, 0))

    def tuile(marge):                                     # carré aux coins arrondis, adouci seulement dans les coins
        grand = Image.new("L", (n * 8, n * 8), 0)
        ImageDraw.Draw(grand).rounded_rectangle((marge * 8, marge * 8, (n - marge) * 8 - 1, (n - marge) * 8 - 1),
                                                radius=round(n * 8 * .2) - marge * 8, fill=255)
        return grand.resize((n, n), Image.BOX)
    im = Image.new("RGB", (n, n), (254, 0, 0))
    fond = Image.new("RGB", (n, n), (0, 0, 0))
    fond.paste(de, (trait, trait))
    im.paste(fond, (0, 0), tuile(trait))
    im.putalpha(tuile(0))
    return im


if __name__ == "__main__":
    if sys.argv[1:2] == ["importer"]:
        suffixe = sys.argv[3] if len(sys.argv) > 3 else ""
        logo = detourer(Image.open(sys.argv[2]))
        if not suffixe:
            logo.save(SOURCE, optimize=True)
    else:
        suffixe, logo = "", dessiner()
    reduire(logo, 256).save(ICI / f"icone{suffixe}.png", optimize=True)
    reduire(logo, 40).save(ICI / f"logo_entete{suffixe}.png", optimize=True)
    reduire(logo, 96).save(ICI / f"logo_credits{suffixe}.png", optimize=True)
    if not suffixe:
        reduire(logo, 512).save(ICI / "logo.png", optimize=True)
    # barre des tâches : 24 px à 100 %, 30 à 125 %, 36 à 150 %, 48 à 200 % ; titre : 16, 20, 24, 32
    tailles = (16, 20, 24, 28, 30, 32, 36, 40, 48, 64, 128, 256)
    images = [petite(logo, n) if n <= 40 else reduire(logo, n) for n in tailles]
    images[-1].save(ICI / f"icone{suffixe}.ico", sizes=[(n, n) for n in tailles], append_images=images[:-1])
    print("Images du logo écrites dans", ICI)
