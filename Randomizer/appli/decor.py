"""Thèmes de saison (Jojo, 16-17/12/2026) : décorations animées et icônes des boutons de thème.

  - Noël : guirlande électrique en haut de la fenêtre (ampoules qui clignotent) et neige sur toute la fenêtre
    (Windows ; ailleurs, dans la barre latérale).
  - Halloween : guirlande de citrouilles-lanternes dont la bougie vacille, pluie de sang (traits rouges fins) sur
    toute la fenêtre (Windows), et un danseur à tête de citrouille dans la barre latérale.
Tout est dessiné sur des Canvas (Tk ne sait pas superposer un dessin transparent sur des widgets) ; les animations
s'arrêtent d'elles-mêmes quand leur Canvas est détruit (changement de langue ou de thème)."""
import hashlib
import json
import math
import os
import random
import struct
import threading
import time
import tkinter as tk
import zlib
from pathlib import Path

from . import systeme
from .theme import C, melange

AMPOULES = ("#ff4d4d", "#ffd43b", "#3dd68c", "#5aa9ff", "#ff8fc7")


_repos = threading.local()


def _souffler():
    """Dans un fil de calcul : rend la main toutes les 2 ms, pour que les images calculées d'avance ne ralentissent jamais
    l'interface (sans thème, l'ouverture de l'appli prenait 4 s à cause d'elles)."""
    if threading.current_thread() is threading.main_thread():
        return
    if time.perf_counter() - getattr(_repos, "fin", 0) > .002:
        time.sleep(.003)
        _repos.fin = time.perf_counter()


def _empreinte():
    """Change avec la version de l'appli (et avec ce fichier, quand on lance le code) : jamais de vieilles images."""
    try:
        code = Path(__file__).read_bytes()
    except OSError:                                             # programme construit : pas de fichier source
        code = b""
    return hashlib.sha256(systeme.VERSION.encode() + code).hexdigest()[:12]


def _relire(nom):
    """Images déjà calculées une autre fois (petit fichier à côté des préférences), sinon None."""
    try:
        return json.loads((systeme.dossier_preferences() / "decors" / f"{nom}-{_empreinte()}.json").read_text("ascii"))
    except (OSError, ValueError):
        return None


def _garder(nom, images):
    try:
        dossier, bon = systeme.dossier_preferences() / "decors", _empreinte()
        dossier.mkdir(parents=True, exist_ok=True)
        for f in dossier.glob("*.json"):                        # images d'une ancienne version
            if not f.stem.endswith(bon):
                f.unlink()
        temp = dossier / f"{nom}.part"
        temp.write_text(json.dumps(images), "ascii")
        os.replace(temp, dossier / f"{nom}-{bon}.json")
    except OSError:
        pass                                                    # recalculées la prochaine fois, sans gravité


def _donnees(largeur, hauteur, pixel):
    """Texte des pixels pour PhotoImage.put (calcul pur, possible hors du fil de Tk)."""
    return " ".join("{" + " ".join(pixel(x + .5, y + .5) for x in range(largeur)) + "}" for y in range(hauteur))


def _image(largeur, hauteur, pixel):
    """PhotoImage calculée pixel par pixel : pixel(px, py) -> couleur « #rrggbb » (centres de pixels)."""
    img = tk.PhotoImage(width=largeur, height=hauteur)
    img.put(_donnees(largeur, hauteur, pixel))
    return img


def _rgb(couleur):
    return int(couleur[1:3], 16), int(couleur[3:5], 16), int(couleur[5:7], 16)


def _png(largeur, hauteur, pixel):
    """Image PNG en base64 avec vraie transparence par pixel : pixel(px, py) -> (r, v, b, alpha 0-1). Tk l'affiche
    par-dessus le reste du Canvas sans fond rectangulaire (personnages qui se croisent). Calcul pur : possible hors
    du fil de Tk."""
    import base64
    import struct
    import zlib
    brut = bytearray()
    for y in range(hauteur):
        brut.append(0)
        _souffler()
        for x in range(largeur):
            r, v, b, a = pixel(x + .5, y + .5)
            brut += bytes((round(r), round(v), round(b), round(255 * max(0., min(1., a))))) if a > 0 else b"\0\0\0\0"

    def bloc(type_, donnees):
        return struct.pack(">I", len(donnees)) + type_ + donnees + struct.pack(">I", zlib.crc32(type_ + donnees))
    return base64.b64encode(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", largeur, hauteur, 8, 6, 0, 0, 0))
                            + bloc(b"IDAT", zlib.compress(bytes(brut))) + bloc(b"IEND", b"")).decode("ascii")


def _composer(couches, x, y, distance):
    """Couches ((r, v, b), formes) de l'arrière vers l'avant au point (x, y) -> (r, v, b, alpha)."""
    R = V = B = A = 0.
    for (r, v, b), formes in couches:
        a = _couvre(distance(x, y, **formes))
        if a:
            R, V, B, A = r * a + R * (1 - a), v * a + V * (1 - a), b * a + B * (1 - a), a + A * (1 - a)
    return (R / A, V / A, B / A, A) if A else (0, 0, 0, 0)


def _couvre(d):
    return min(max(.5 - d, 0), 1)


# Goutte de sang (Jojo, 17/12/2026 : l'ancienne n'était pas belle) : vraie forme de larme (profil
# x = sin t · sin^m(t/2)), bas bien rond, pointe fine ; ombrée du rouge sombre (bords) au rouge vif (cœur), avec un
# reflet net en haut à gauche du ventre. Couverture calculée par suréchantillonnage 4 × 4 : bords lissés partout.
_M = 1.6
_K = max((1 - y * y) ** .5 * ((1 - y) / 2) ** (_M / 2) for y in (i / 500 - 1 for i in range(1001)))


def _dans_goutte(x, y, l, h):
    yn = 1 - 2 * y / h                                          # 1 : pointe (en haut), -1 : bas
    if not -1 < yn < 1:
        return False
    return abs(x - l / 2) <= l / 2 * (1 - yn * yn) ** .5 * ((1 - yn) / 2) ** (_M / 2) / _K


def goutte_pixel(x, y, l, h):
    """(couverture 0-1, (r, v, b)) du point (x, y) d'une goutte de l × h (pointe en haut)."""
    n = sum(_dans_goutte(x + (i - 1.5) / 4, y + (j - 1.5) / 4, l, h) for i in range(4) for j in range(4))
    if not n:
        return 0, (0, 0, 0)
    d = (((x - l * .42) / (l * .55)) ** 2 + ((y - h * .66) / (h * .42)) ** 2) ** .5
    t = max(0., min(1., 1 - d)) ** .7                           # 1 au cœur, 0 sur les bords
    rgb = [a + (b - a) * t for a, b in zip((96, 4, 12), (222, 26, 40))]
    rf = (((x - l * .33) / (l * .12)) ** 2 + ((y - h * .63) / (h * .11)) ** 2) ** .5
    k = max(0., min(1., (1 - rf) * 1.8)) * (.3 + .5 * min(1, l / 24))   # reflet, discret sur les petites gouttes
    rgb = [a + (255 - a) * k for a in rgb]
    return n / 16, tuple(round(c) for c in rgb)


class Guirlande(tk.Canvas):
    """Fil qui pend en arcs sur toute la largeur. Noël : ampoules qui changent de couleur à tour de rôle ; Halloween :
    citrouilles-lanternes dont la bougie vacille. Fil et lanternes sont des images lissées (les ovales et les lignes
    du Canvas ne le sont pas : crénelés). Les lanternes tiennent entières dans la hauteur de la bande."""
    PAS, ARC, HAUT = 46, 6, 3                                   # haut du fil, creux des arcs
    TAILLE = {"noel": (18, 20), "halloween": (20, 20)}          # taille des images des lanternes
    _sprites = {}                                               # cache partagé

    def __init__(self, parent, saison):
        self.saison = saison
        self.hauteur = self.HAUT + self.ARC + self.TAILLE[saison][1] + 1
        super().__init__(parent, height=self.hauteur, bg=C["fond"], highlightthickness=0, borderwidth=0)
        self.tour, self.items, self._attente, self.flammes = 0, [], None, {}
        self.bind("<Configure>", lambda _: self._plus_tard())
        self.after(700, self.clignoter)

    def _y(self, x):
        return self.HAUT + self.ARC * abs(math.sin(math.pi * x / (self.PAS * 3)))

    def _plus_tard(self):                                       # pendant un redimensionnement : une seule fois
        if self._attente:
            self.after_cancel(self._attente)
        self._attente = self.after_idle(self.dessiner)

    def dessiner(self):
        self._attente = None
        largeur = self.winfo_width()
        if largeur < 10:
            return
        fond, fil, motif = C["fond"], melange(C["fond"], "#8a8f99", .55), self.PAS * 3

        def pixel_fil(px, py):                                  # trait de 1,4 px, lissé verticalement
            y = self._y(px)
            pente = abs(self._y(px + 1) - y)
            return melange(fond, fil, _couvre(abs(py - y) / (1 + pente * pente) ** .5 - .7))
        cle = ("fil", self.hauteur, fond)
        if cle not in self._sprites:                            # les arcs se répètent : une seule image, côte à côte
            self._sprites[cle] = _image(motif, self.hauteur, pixel_fil)
        self.delete("all")
        for x in range(0, largeur, motif):
            self.create_image(x, 0, image=self._sprites[cle], anchor="nw")
        self.items = []
        for i, x in enumerate(range(self.PAS // 2, largeur, self.PAS)):
            self.items.append((self.create_image(x, round(self._y(x)) - 1, anchor="n"), i))
        self.colorer()

    @classmethod
    def ampoule(cls, couleur, allumee, fond):
        """Douille grise, ampoule en goutte, halo doux si elle est allumée ; 18 × 20 px."""
        cle = ("ampoule", couleur, allumee, fond)
        if cle not in cls._sprites:
            teinte = couleur if allumee else melange(fond, couleur, .3)

            def pixel(px, py):
                c = fond
                if allumee:                                     # halo
                    d = ((px - 9) ** 2 + ((py - 11) * .85) ** 2) ** .5
                    c = melange(c, couleur, max(0, .3 * (1 - d / 9)))
                douille = max(abs(px - 9) - 1.8, abs(py - 3.5) - 2.2)
                c = melange(c, "#6b707a", _couvre(douille))
                corps = ((px - 9) ** 2 / 3.8 ** 2 + (py - 11.5) ** 2 / 5.4 ** 2) ** .5 * 3.8 - 3.8
                c = melange(c, teinte, _couvre(corps))
                if allumee:                                     # petit reflet
                    c = melange(c, "#ffffff", _couvre(((px - 7.8) ** 2 + (py - 9.5) ** 2) ** .5 - 1) * .55)
                return c
            cls._sprites[cle] = _image(18, 20, pixel)
        return cls._sprites[cle]

    @classmethod
    def citrouille(cls, flamme, fond):
        """Citrouille-lanterne (tige, côtes, yeux et bouche éclairés) ; flamme de 0 (éteinte) à 3 ; 20 × 20 px."""
        cle = ("citrouille", flamme, fond)
        if cle not in cls._sprites:
            f = flamme / 3
            peau = melange("#b8480c", "#ff8424", .35 + .45 * f)
            sillon = melange(peau, "#000000", .3)
            lueur = melange("#3a1806", "#ffd447", .25 + .75 * f)

            def ellipse(px, py, cx, cy, rx, ry):
                return (((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2) ** .5 * min(rx, ry) - min(rx, ry)

            def pixel(px, py):
                c = fond
                d = ((px - 10) ** 2 + (py - 12.5) ** 2) ** .5    # halo orangé, plus fort quand la flamme monte
                c = melange(c, "#ff7a1a", max(0, (.12 + .2 * f) * (1 - d / 10)))
                tige = max(abs(px - 10.4) - 1.1, abs(py - 3.2) - 2.2)
                c = melange(c, "#5d8a3a", _couvre(tige))
                corps = min(ellipse(px, py, 10, 12.4, 4.4, 6.3), ellipse(px, py, 6.9, 12.8, 3.8, 5.5),
                            ellipse(px, py, 13.1, 12.8, 3.8, 5.5))
                dedans = _couvre(corps)
                c = melange(c, peau, dedans)
                for sx in (7.9, 12.1):                          # côtes
                    c = melange(c, sillon, _couvre(abs(px - sx) - .35) * _couvre(corps + 1.4) * .7)
                yeux = min(ellipse(px, py, 7.9, 10.8, 1.3, 1.1), ellipse(px, py, 12.1, 10.8, 1.3, 1.1))
                bouche = max(ellipse(px, py, 10, 14.2, 3.4, 1.9), 13.9 - py)   # demi-lune
                c = melange(c, lueur, _couvre(min(yeux, bouche)) * dedans)
                return c
            cls._sprites[cle] = _image(20, 20, pixel)
        return cls._sprites[cle]

    def colorer(self):
        fond = C["fond"]
        for item, i in self.items:
            if self.saison == "halloween":
                image = self.citrouille(self.flammes.get(i, 3), fond)
            else:
                couleur = AMPOULES[(i + self.tour) % len(AMPOULES)]
                allumee = (i + self.tour) % 3 != 0              # une ampoule sur trois s'éteint à chaque tour
                image = self.ampoule(couleur, allumee, fond)
            self.itemconfigure(item, image=image)

    def clignoter(self):
        if not self.winfo_exists():
            return
        self.tour += 1
        if self.saison == "halloween":                          # bougies : vacillent, s'éteignent parfois un instant
            for _, i in self.items:
                self.flammes[i] = random.choices((0, 1, 2, 3), (1, 4, 10, 18))[0]
            self.colorer()
            self.after(170, self.clignoter)
        else:
            self.colorer()
            self.after(650, self.clignoter)


class NeigeFenetre:
    """Neige (Noël) ou gouttes de sang (Halloween) sur TOUTE la fenêtre (Windows) : un calque transparent (fenêtre « en
    couches », transparence par pixel : dessin lissé) que les clics traversent. Il est DANS la fenêtre de l'appli
    (fenêtre enfant), au-dessus du reste : un partage d'écran de la fenêtre seule (Discord) le montre aussi (Nefer,
    23/12/2026). Flocons et gouttes sont de petites images précalculées (alpha
    prémultiplié), copiées à chaque image (25 / s)."""

    def __init__(self, app, sang=False):
        self.sang = sang
        self._calque(app)
        if sang:
            self.sprites = {m: self._trait(m) for m in ((18, 1.4, .65), (24, 1.6, .75), (30, 1.7, .82), (38, 1.9, .9))}
        else:
            self.sprites = {r: self._sprite(r) for r in (1.2, 1.6, 2.0, 2.5, 3.0)}
        self.flocons = []
        self.nombre = 55 if sang else 90
        self.actif = True
        self.tour()

    def _calque(self, app):
        """Crée la fenêtre transparente (vide) dans la fenêtre de l'appli."""
        import ctypes
        from ctypes import wintypes as wt
        self.ct, self.wt, self.app = ctypes, wt, app
        self.u32, self.gdi = ctypes.windll.user32, ctypes.windll.gdi32
        # types des fonctions Windows utilisées (les poignées sont des entiers 64 bits : sans ça, ctypes les tronque)
        vp = ctypes.c_void_p
        for dll, nom, args, retour in (
                (self.u32, "GetParent", (wt.HWND,), wt.HWND), (self.u32, "GetDC", (wt.HWND,), wt.HDC),
                (self.u32, "ReleaseDC", (wt.HWND, wt.HDC), ctypes.c_int),
                (self.u32, "CreateWindowExW", (wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD) + (ctypes.c_int,) * 4
                 + (wt.HWND, vp, vp, vp), wt.HWND),
                (self.u32, "DestroyWindow", (wt.HWND,), wt.BOOL),
                (self.u32, "SetWindowPos", (wt.HWND, wt.HWND) + (ctypes.c_int,) * 4 + (wt.UINT,), wt.BOOL),
                (self.u32, "UpdateLayeredWindow", (wt.HWND, wt.HDC, vp, vp, wt.HDC, vp, wt.DWORD, vp, wt.DWORD),
                 wt.BOOL),
                (self.gdi, "CreateCompatibleDC", (wt.HDC,), wt.HDC), (self.gdi, "DeleteDC", (wt.HDC,), wt.BOOL),
                (self.gdi, "CreateDIBSection", (wt.HDC, vp, wt.UINT, ctypes.POINTER(vp), wt.HANDLE, wt.DWORD),
                 wt.HBITMAP),
                (self.gdi, "SelectObject", (wt.HDC, wt.HGDIOBJ), wt.HGDIOBJ),
                (self.gdi, "DeleteObject", (wt.HGDIOBJ,), wt.BOOL)):
            fonction = getattr(dll, nom)
            fonction.argtypes, fonction.restype = args, retour
        # en couches, traversé par les clics, jamais actif ; enfant de la vraie fenêtre de l'appli
        self.hwnd = self.u32.CreateWindowExW(0x80000 | 0x20 | 0x08000000, "Static", None, 0x40000000 | 0x04000000,
                                             0, 0, 1, 1, self.u32.GetParent(app.winfo_id()), None, None, None)
        if not self.hwnd:
            raise OSError("calque refusé")
        self.montre = False
        self.dc_ecran = self.u32.GetDC(None)
        self.dc = self.gdi.CreateCompatibleDC(self.dc_ecran)
        self.bits, self.taille, self.bitmap = None, (0, 0), None

    @staticmethod
    def _sprite(rayon):
        """Flocon lissé, blanc légèrement transparent, BGRA prémultiplié : (côté, [lignes en bytes])."""
        cote = int(rayon * 2 + 3)
        c = cote / 2
        lignes = []
        for y in range(cote):
            ligne = bytearray()
            for x in range(cote):
                a = _couvre(((x + .5 - c) ** 2 + (y + .5 - c) ** 2) ** .5 - rayon) * .85
                v = round(255 * a)
                ligne += bytes((v, v, v, v))
            lignes.append(bytes(ligne))
        return cote, lignes

    @staticmethod
    def _trait(modele):
        """Pluie de sang (Jojo, 17/12/2026) : un trait rouge fin, vertical, qui s'efface vers le haut ; lissé sur
        les côtés (position au sous-pixel). BGRA prémultiplié : (largeur, [lignes en bytes])."""
        longueur, epaisseur, opacite = modele
        largeur, cx = 4, 2.0
        lignes = []
        for y in range(longueur):
            fondu = ((y + .5) / longueur) ** 1.6 * opacite        # transparent en haut, plein en bas
            ligne = bytearray()
            for x in range(largeur):
                a = max(0., min(1., epaisseur / 2 + .5 - abs(x + .5 - cx))) * fondu
                r, v, b = 205, 22, 34
                ligne += bytes((round(b * a), round(v * a), round(r * a), round(255 * a)))
            lignes.append(bytes(ligne))
        return largeur, lignes

    def _preparer(self, l, h):
        if (l, h) == self.taille:
            return
        ct, wt = self.ct, self.wt

        class BMI(ct.Structure):
            _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                        ("biBitCount", wt.WORD), ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD),
                        ("biXPelsPerMeter", wt.LONG), ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
                        ("biClrImportant", wt.DWORD)]
        bmi = BMI(ct.sizeof(BMI), l, -h, 1, 32, 0, 0, 0, 0, 0, 0)     # de haut en bas, 32 bits
        bits = ct.c_void_p()
        bitmap = self.gdi.CreateDIBSection(self.dc, ct.byref(bmi), 0, ct.byref(bits), None, 0)
        ancien = self.gdi.SelectObject(self.dc, bitmap)
        if self.bitmap:
            self.gdi.DeleteObject(self.bitmap)
        elif ancien:
            pass
        self.bitmap, self.bits, self.taille = bitmap, bits.value, (l, h)
        if not self.flocons:
            for _ in range(self.nombre):
                self.flocons.append([random.uniform(0, l), random.uniform(0, h), random.choice(list(self.sprites)),
                                     random.uniform(20, 30) if self.sang else random.uniform(0, 6.3)])

    def tour(self):
        if not self.actif:
            return
        try:
            self._image()
        except Exception:
            self.fermer()                                       # jamais d'erreur à l'écran pour un décor
            return
        self.app.after(30 if self.sang else 40, self.tour)

    def _image(self):
        ct, app = self.ct, self.app
        visible = app.winfo_viewable() and app.state() != "iconic"
        if not visible:
            return
        l, h = app.winfo_width(), app.winfo_height()
        if l < 2 or h < 2:
            return
        self._preparer(l, h)
        ct.memset(self.bits, 0, l * h * 4)
        rangee = l * 4
        for f in self.flocons:
            rayon = f[2]
            cote, lignes = self.sprites[rayon]
            if self.sang:                                       # pluie : chute rapide, les longs traits plus vite
                f[3] = min(f[3] + 1.5, 18 + rayon[0] * .8)      # px par image (33 / s) : ~1000 à 1200 px / s
                f[1] += f[3]
            else:
                f[3] += .045
                f[1] += .35 + rayon * .38                       # les gros flocons tombent plus vite
                f[0] += math.sin(f[3]) * .45
            if f[1] > h + 6:
                f[0], f[1] = random.uniform(0, l), -len(lignes) - random.uniform(0, h * .6)
                if self.sang:
                    f[3] = random.uniform(12, 20)
            fx, fy = int(f[0]), int(f[1])
            if fx < 0 or fx + cote > l:
                continue
            for j, ligne in enumerate(lignes):
                yy = fy + j
                if 0 <= yy < h:
                    ct.memmove(self.bits + yy * rangee + fx * 4, ligne, cote * 4)

        class POINT(ct.Structure):
            _fields_ = [("x", ct.c_long), ("y", ct.c_long)]

        class SIZE(ct.Structure):
            _fields_ = [("cx", ct.c_long), ("cy", ct.c_long)]
        melange_ = (ct.c_ubyte * 4)(0, 0, 255, 1)              # AC_SRC_OVER, opacité 255, AC_SRC_ALPHA
        self.u32.UpdateLayeredWindow(self.hwnd, self.dc_ecran, None, ct.byref(SIZE(l, h)), self.dc,
                                     ct.byref(POINT(0, 0)), 0, melange_, 2)
        if not self.montre:                                     # tout devant, montré sans prendre le focus
            self.u32.SetWindowPos(self.hwnd, None, 0, 0, 0, 0, 0x1 | 0x2 | 0x10 | 0x40)
            self.montre = True

    def fermer(self):
        if not self.actif:
            return
        self.actif = False
        try:
            self.u32.DestroyWindow(self.hwnd)
            if self.bitmap:
                self.gdi.DeleteObject(self.bitmap)
            self.gdi.DeleteDC(self.dc)
            self.u32.ReleaseDC(None, self.dc_ecran)
        except Exception:
            pass


class _PersoWindows(NeigeFenetre):
    """Petit calque transparent (même principe que la neige) de la taille d'un personnage, déplacé dans la fenêtre."""

    def __init__(self, app, images, l, h):
        self._calque(app)
        self.flocons, self.nombre, self.actif = [], 0, True
        self._preparer(l, h)
        self.source, self.images, self.image = images, {}, None

    def _bvra(self, nom):
        """Image prête pour Windows (RVBA -> BVRA prémultiplié), calculée la première fois qu'elle sert."""
        if nom not in self.images:
            rvba = self.source(nom)
            b = bytearray(len(rvba))
            for i in range(0, len(rvba), 4):
                a = rvba[i + 3]
                if a:
                    b[i], b[i + 1], b[i + 2], b[i + 3] = (rvba[i + 2] * a // 255, rvba[i + 1] * a // 255,
                                                          rvba[i] * a // 255, a)
            self.images[nom] = bytes(b)
        return self.images[nom]

    def placer(self, x, y, nom):
        ct, wt = self.ct, self.wt
        if nom != self.image:
            self.image = nom
            ct.memmove(self.bits, self._bvra(nom), self.taille[0] * self.taille[1] * 4)
            self.u32.UpdateLayeredWindow(self.hwnd, self.dc_ecran, None, ct.byref(wt.SIZE(*self.taille)), self.dc,
                                         ct.byref(wt.POINT(0, 0)), 0, (ct.c_ubyte * 4)(0, 0, 255, 1), 2)
        # sans changer la taille ni prendre le focus ; montré et mis tout devant la première fois
        self.u32.SetWindowPos(self.hwnd, None, x, y, 0, 0, 0x1 | 0x10 | (0x4 if self.montre else 0x40))
        self.montre = True


class _PersoLinux:
    """Linux : une étiquette posée sur la fenêtre et découpée à la forme du personnage (extension SHAPE de X11)."""

    def __init__(self, app, images, l, h):
        import ctypes
        import ctypes.util
        self.ct = ctypes
        self.x11 = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
        self.xext = ctypes.CDLL(ctypes.util.find_library("Xext") or "libXext.so.6")
        vp, ent, lng = ctypes.c_void_p, ctypes.c_int, ctypes.c_ulong
        self.x11.XOpenDisplay.argtypes, self.x11.XOpenDisplay.restype = (ctypes.c_char_p,), vp
        self.x11.XFlush.argtypes = self.x11.XCloseDisplay.argtypes = (vp,)
        self.xext.XShapeCombineRectangles.argtypes = (vp, lng, ent, ent, ent, vp, ent, ent, ent)
        self.app, self.source, self.photos, self.formes = app, images, {}, {}
        self.d = self.x11.XOpenDisplay(app.winfo_screen().encode())
        if not self.d:
            raise OSError("affichage refusé")
        self.etiquette = tk.Label(app, borderwidth=0, highlightthickness=0, padx=0, pady=0, bg="#2a1512")
        self.l, self.h, self.image = l, h, None
        self._preparer(0)
        self.etiquette.winfo_id()
        self.etiquette.winfo_pointerxy()                        # aller-retour avec X11 : la fenêtre existe pour de bon

    def _preparer(self, nom):
        """Image et contour, calculés la première fois qu'ils servent."""
        rvba, l, h, rects = self.source(nom), self.l, self.h, []
        self.photos[nom] = tk.PhotoImage(master=self.app, data=_png_rvba(rvba, l, h))
        for y in range(h):                                      # suites de points opaques de chaque ligne
            alphas, x = rvba[y * l * 4 + 3:(y + 1) * l * 4:4], 0
            while x < l:
                debut = x
                while x < l and alphas[x] > 127:
                    x += 1
                if x > debut:
                    rects.append(struct.pack("hhHH", debut, y, x - debut, 1))
                x += 1
        self.formes[nom] = (b"".join(rects), len(rects))

    def placer(self, x, y, nom):
        e = self.etiquette
        if nom != self.image:
            if nom not in self.formes:
                self._preparer(nom)
            rects, n = self.formes[nom]
            e.configure(image=self.photos[nom])
            self.xext.XShapeCombineRectangles(self.d, e.winfo_id(), 0, 0, 0, rects, n, 0, 0)
            self.x11.XFlush(self.d)
        e.place(x=x, y=y, width=self.l, height=self.h)
        if self.image is None:
            e.lift()
        self.image = nom

    def fermer(self):
        if self.d:
            self.etiquette.destroy()
            self.x11.XCloseDisplay(self.d)
            self.d = None


def _png_rvba(rvba, l, h):
    def bloc(nom, x):
        return struct.pack(">I", len(x)) + nom + x + struct.pack(">I", zlib.crc32(nom + x))
    lignes = b"".join(b"\0" + rvba[y * l * 4:(y + 1) * l * 4] for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0))
            + bloc(b"IDAT", zlib.compress(lignes, 1)) + bloc(b"IEND", b""))


class Traversee:
    """Un personnage traverse toute la fenêtre pendant un son, exactement le temps du son : départ à gauche ou à droite et
    hauteur tirés au hasard. Il glisse, tourne sur lui-même, puis sautille, aux mêmes moments de la chanson.
    Images : 24 cases côte à côte dans un PNG RVBA sans filtre (outil privé assembler_bana.py), numérotées à partir de 0 :
    0 à 9 vers la droite, puis deux tours sur elle-même."""
    NOMBRE = 24
    AVANCE = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 8, 7, 6, 5, 4, 3, 2, 1)      # en boucle quand elle ne tourne pas
    CADENCE = 10                                                # images par seconde de cette boucle
    # (seconde du son, image ; None : elle avance)
    POSES = ((0, None), (6.66, 10), (6.76, 11), (6.85, 12), (6.93, 13), (7.0, 14), (7.06, 15), (7.14, 16), (7.23, 17),
             (7.32, 18), (7.4, 19), (7.47, 20), (7.55, 21), (7.62, 22), (7.74, 23), (7.88, 12), (8.0, 13), (8.06, 14),
             (8.13, 15), (8.2, 16), (8.27, 10), (8.36, 11), (8.46, 18), (8.53, 19), (8.6, 20), (8.67, None))
    SAUTS = 8.73                                                # il sautille à partir de là
    DUREE = 11.6                                                # si le son ne peut pas être joué
    en_cours = None

    @classmethod
    def lancer(cls, app, fichier, suivi):
        """Un nouveau clic recommence la traversée, à une autre place."""
        if cls.en_cours:
            cls.en_cours.fermer()
        cls.en_cours = None
        try:
            cls.en_cours = cls(app, fichier, suivi)
        except Exception:
            pass                                                # pas de personnage plutôt qu'une erreur

    def __init__(self, app, fichier, suivi):
        from . import systeme
        self.app, self.suivi, self.actif, self.perso = app, suivi, True, None
        if systeme.SOUS_WINE:
            return
        images, self.l, self.h = self._lire(systeme.ressource(fichier))
        self.vers_droite = random.random() < .5
        self.hauteur = random.random()
        self.perso = (_PersoWindows if systeme.SOUS_WINDOWS else _PersoLinux)(
            app, lambda n: images[n] if self.vers_droite else self._miroir(images[n], self.l), self.l, self.h)
        self.demande = time.perf_counter()
        self.tour()

    @classmethod
    def _lire(cls, fichier):
        donnees = fichier.read_bytes()
        l, h = struct.unpack(">II", donnees[16:24])
        n = struct.unpack(">I", donnees[33:37])[0]              # un seul bloc IDAT, juste après l'en-tête
        brut, pas = zlib.decompress(donnees[41:41 + n]), l * 4 + 1
        u = l // cls.NOMBRE
        return [b"".join(brut[y * pas + 1 + i * u * 4:y * pas + 1 + (i + 1) * u * 4] for y in range(h))
                for i in range(cls.NOMBRE)], u, h

    @staticmethod
    def _miroir(rvba, l):
        m = memoryview(rvba).cast("I")
        return b"".join(m[y:y + l][::-1].tobytes() for y in range(0, len(m), l))

    def tour(self):
        if not self.actif:
            return
        try:
            if not self._avancer():
                self.fermer()
                return
        except Exception:
            self.fermer()                                       # jamais d'erreur à l'écran pour un décor
            return
        self.app.after(15, self.tour)

    def _avancer(self):
        maintenant = time.perf_counter()
        debut = self.suivi.get("debut")
        if debut is None:                                       # le son se prépare (carte son)
            return maintenant - self.demande < 10
        t, duree = maintenant - debut, self.suivi["duree"] or self.DUREE
        if t >= duree:
            return False
        largeur, hauteur = self.app.winfo_width(), self.app.winfo_height()
        x = round(-self.l + (largeur + self.l) * t / duree)
        if not self.vers_droite:
            x = largeur - self.l - x
        y = 12 + self.hauteur * max(0, hauteur - self.h - 16)
        if t > self.SAUTS:
            y -= 11 * abs(math.sin((t - self.SAUTS) * math.pi / .27))
        pose = [p for s, p in self.POSES if s <= t][-1]
        if pose is None:
            pose = self.AVANCE[int(t * self.CADENCE) % len(self.AVANCE)]
        self.perso.placer(x, round(y), pose)
        return True

    def fermer(self):
        if self.actif:
            self.actif = False
            try:
                if self.perso:
                    self.perso.fermer()
            except Exception:
                pass


class Cliche:
    """Windows : photo de la fenêtre posée par-dessus elle le temps de refaire l'interface (changement de thème) : on
    passe d'un coup de l'ancienne à la nouvelle, sans la voir se dessiner."""

    def __init__(self, app):
        import ctypes
        from ctypes import wintypes as wt
        vp, entier = ctypes.c_void_p, ctypes.c_int
        self.u32, self.gdi = u, g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
        for f, args, retour in (
                (u.GetParent, (wt.HWND,), wt.HWND), (u.GetDC, (wt.HWND,), wt.HDC),
                (u.ReleaseDC, (wt.HWND, wt.HDC), entier), (u.DestroyWindow, (wt.HWND,), wt.BOOL),
                (u.PrintWindow, (wt.HWND, wt.HDC, wt.UINT), wt.BOOL),
                (u.CreateWindowExW, (wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, entier, entier, entier, entier, wt.HWND,
                                     vp, vp, vp), wt.HWND),
                (u.SetWindowPos, (wt.HWND, wt.HWND, entier, entier, entier, entier, wt.UINT), wt.BOOL),
                (u.UpdateLayeredWindow, (wt.HWND, wt.HDC, vp, vp, wt.HDC, vp, wt.DWORD, vp, wt.DWORD), wt.BOOL),
                (g.CreateCompatibleDC, (wt.HDC,), wt.HDC), (g.DeleteDC, (wt.HDC,), wt.BOOL),
                (g.CreateCompatibleBitmap, (wt.HDC, entier, entier), wt.HBITMAP),
                (g.SelectObject, (wt.HDC, wt.HGDIOBJ), wt.HGDIOBJ), (g.DeleteObject, (wt.HGDIOBJ,), wt.BOOL)):
            f.argtypes, f.restype = args, retour
        fenetre, l, h = u.GetParent(app.winfo_id()), app.winfo_width(), app.winfo_height()
        ecran = u.GetDC(None)
        dc = g.CreateCompatibleDC(ecran)
        image = g.CreateCompatibleBitmap(ecran, l, h)
        ancienne = g.SelectObject(dc, image)
        self.hwnd = None
        if u.PrintWindow(fenetre, dc, 3):                       # intérieur de la fenêtre, neige comprise
            self.hwnd = u.CreateWindowExW(0x80000 | 0x20 | 0x08000000, "Static", None, 0x40000000 | 0x04000000, 0, 0, 1, 1,
                                          fenetre, None, None, None)
        if self.hwnd:
            u.UpdateLayeredWindow(self.hwnd, ecran, None, ctypes.byref(wt.SIZE(l, h)), dc, ctypes.byref(wt.POINT(0, 0)), 0,
                                  (ctypes.c_ubyte * 4)(0, 0, 255, 0), 2)      # opaque
            u.SetWindowPos(self.hwnd, None, 0, 0, 0, 0, 0x1 | 0x2 | 0x10 | 0x40)
        g.SelectObject(dc, ancienne)
        g.DeleteObject(image)
        g.DeleteDC(dc)
        u.ReleaseDC(None, ecran)

    def retirer(self):
        if self.hwnd:
            self.u32.DestroyWindow(self.hwnd)
            self.hwnd = None


class Neige(tk.Canvas):
    """Flocons qui tombent en se balançant (barre latérale)."""

    def __init__(self, parent, nombre=34):
        super().__init__(parent, bg=C["rail"], highlightthickness=0, borderwidth=0)
        self.flocons = []
        self.nombre = nombre
        self.bind("<Configure>", lambda _: self.semer())
        self.after(60, self.tomber)

    def semer(self):
        l, h = max(self.winfo_width(), 1), max(self.winfo_height(), 1)
        if self.flocons:                                        # barre réduite ou dépliée : flocons ramenés dedans
            for item, _, _ in self.flocons:
                x0, y0, x1, y1 = self.coords(item)
                if x0 > l:
                    self.move(item, random.uniform(0, l) - x0, 0)
            return
        for _ in range(self.nombre):
            r = random.uniform(1, 2.6)
            x, y = random.uniform(0, l), random.uniform(0, h)
            gris = melange(C["rail"], "#ffffff", random.uniform(.45, .9))
            item = self.create_oval(x - r, y - r, x + r, y + r, fill=gris, outline="")
            self.flocons.append([item, random.uniform(.4, 1.2) * r, random.uniform(0, 6.3)])

    def tomber(self):
        if not self.winfo_exists():
            return
        l, h = self.winfo_width(), self.winfo_height()
        for f in self.flocons:
            item, vitesse, phase = f
            f[2] = phase + .05
            self.move(item, math.sin(f[2]) * .4, vitesse)
            x0, y0, x1, y1 = self.coords(item)
            if y0 > h:                                          # retour en haut, à une place au hasard
                self.move(item, random.uniform(0, l) - x0, -h - (y1 - y0) - random.uniform(0, 20))
        self.after(50, self.tomber)


def _pose(hx=0, hy=0, penche=0, tete=(0, 0, 0), g=((-16, 10), (-14, 23)), d=((16, 10), (14, 23)),
          pieds=((-7, 88), (7, 88)), dos=0):
    """Pose du danseur : bassin (hx, hy vers le bas), buste penché, tête (dx, dy, inclinaison en degrés), bras gauche
    et droit (coude, main ; par rapport au milieu des épaules), pieds (par rapport au centre ; y absolu), de dos."""
    return [hx, hy, penche, *tete, *g[0], *g[1], *d[0], *d[1], *pieds[0], *pieds[1], dos]


def _miroir(p):
    """La même pose, inversée gauche / droite."""
    hx, hy, pe, tx, ty, ti, a, b, c, d, e, f, g, h, i, j, k, l, dos = p
    return [-hx, hy, -pe, -tx, ty, -ti, -e, f, -g, h, -a, b, -c, d, -k, l, -i, j, dos]


def _choregraphie():
    """[(durée en s, pose)] : l'enchaînement des pas, en boucle."""
    large = ((-12, 88), (12, 88))
    salut = _pose(hy=1, tete=(0, 5, 0), g=((-17, 10), (-4, 15)), d=((17, 10), (4, 15)))
    droit = _pose(g=((-17, 10), (-4, 14)), d=((17, 10), (4, 14)))
    muscle = _pose(hx=-2, hy=1, tete=(1, 0, 4), g=((-20, -1), (-22, -15)), d=((20, -1), (22, -15)), pieds=large)
    haut = _pose(g=((-15, -12), (-14, -26)), d=((15, -12), (14, -26)), pieds=large)
    toit = _pose(hy=2, g=((-19, -8), (-6, -25)), d=((19, -8), (6, -25)), pieds=large)
    epaules = _pose(hy=1, g=((-20, -3), (-12, -13)), d=((20, -3), (12, -13)), pieds=large)
    croix = _pose(g=((-18, 3), (-29, 5)), d=((18, 3), (29, 5)), pieds=large)
    genou = _pose(hx=5, hy=3, penche=4, tete=(3, 0, 10), g=((-12, 9), (-10, -4)), d=((14, 11), (5, 13)),
                  pieds=((-12, 77), (8, 88)))
    entre = _pose(hy=0, tete=(0, 0, 0), g=((-14, 11), (-5, 13)), d=((15, 11), (12, 22)))
    bras_haut = _pose(hx=-5, hy=2, penche=6, tete=(3, 1, 9), g=((-16, -11), (-10, -26)), d=((16, -11), (13, -26)),
                      pieds=large)
    paumes = _pose(hx=-2, hy=1, penche=-1, tete=(-5, 1, -3), g=((-15, 9), (-27, -1)), d=((15, 9), (27, -3)))
    moulin = _pose(hx=-2, hy=6, tete=(-1, 1, -6), g=((-15, 10), (1, 4)), d=((15, 10), (-1, 13)), pieds=large)
    arriere = _pose(hx=5, hy=5, penche=-13, tete=(-4, 3, -16), g=((-13, 10), (1, 11)), d=((13, 9), (24, 11)),
                    pieds=((-10, 88), (12, 88)))
    priere = _pose(hy=3, g=((-16, -11), (-1.5, -28)), d=((16, -11), (1.5, -28)), pieds=large)
    priere_g = _pose(hx=-5, hy=5, penche=6, tete=(4, 1, 12), g=((-15, -12), (-1, -28)), d=((17, -9), (2, -28)),
                     pieds=large)
    dos = _pose(hx=-3, hy=4, penche=3, tete=(1, 1, 5), g=((-15, 9), (-9, 0)), d=((15, 9), (12, 18)),
                pieds=((-11, 80), (8, 88)), dos=1)
    pas = [(.5, salut), (.45, salut), (.35, droit)]
    pas += [(.3, muscle), (.3, _miroir(muscle))] * 3
    pas += [(.35, haut), (.35, toit), (.35, epaules), (.35, croix), (.2, croix)]
    pas += [(.26, genou), (.2, entre), (.26, _miroir(genou)), (.2, _miroir(entre))] * 3
    pas += [(.3, bras_haut), (.3, _miroir(bras_haut))] * 4
    pas += [(.3, paumes), (.12, paumes), (.3, _miroir(paumes)), (.12, _miroir(paumes))] * 3
    pas += [(.18, moulin), (.18, _miroir(moulin))] * 5
    pas += [(.35, arriere), (.2, arriere), (.3, moulin), (.35, _miroir(arriere)), (.2, _miroir(arriere)), (.3, moulin)]
    pas += [(.25, dos), (.25, _miroir(dos))] * 2
    pas += [(.3, croix), (.12, croix), (.35, priere)] + [(.28, priere_g), (.28, _miroir(priere_g))] * 4
    pas += [(.3, epaules), (.35, droit)]
    return pas


class Danseur(tk.Canvas):
    """Halloween (Jojo, 23/12/2026 ; remplace l'araignée) : un danseur en combinaison noire à tête de citrouille, dans
    la place libre de la barre latérale. Squelette animé (_choregraphie) : les poses s'enchaînent en douceur, 15
    images par seconde ; images calculées une fois dans un fil à part, à la taille disponible, puis rejouées."""
    L, H, HAUT = 72, 98, 4                                      # repère du dessin (sol en y = 90), marge en haut
    CADENCE = 15
    _pretes = {}                                                # hauteur -> {n° d'image : PNG}, puis PhotoImage
    _photos = {}
    _nombre = 0

    def __init__(self, parent):
        super().__init__(parent, bg=C["rail"], highlightthickness=0, borderwidth=0)
        self.taille, self.image, self.avance = None, 0, 0.0
        self.tombes = self.create_image(0, 0, anchor="nw")      # petit cimetière, derrière lui
        self._cimetiere = None                                  # (largeur, hauteur, taille) affiché
        self.item = self.create_image(0, 0, anchor="s")
        self._attente = None
        self.bind("<Configure>", lambda _: self._plus_tard())
        self.after(100, self.bouger)

    # ------------------------------------------------------------------ dessin
    @classmethod
    def _images(cls):
        """Les poses image par image : passage adouci d'une pose à la suivante."""
        pas = _choregraphie()
        poses = []
        for i, (duree, cible) in enumerate(pas):
            depart = pas[i - 1][1]
            n = max(2, round(duree * cls.CADENCE))
            for k in range(1, n + 1):
                t = k / n
                t = t * t * (3 - 2 * t)
                p = [a + (b - a) * t for a, b in zip(depart, cible)]
                poses.append(p)
        return poses

    @staticmethod
    def _genou(hanche, pied, cote):
        """Genou plié vers l'extérieur (cuisse et tibia de 18)."""
        (ax, ay), (bx, by) = hanche, pied
        d = max(1e-3, min(35.9, math.hypot(bx - ax, by - ay)))
        h = max(0., 18 ** 2 - (d / 2) ** 2) ** .5
        vx, vy = (bx - ax) / d, (by - ay) / d
        return (ax + bx) / 2 + cote * vy * h, (ay + by) / 2 - cote * vx * h

    @classmethod
    def _couches(cls, p):
        """Pose -> [(couleur, formes)] de l'arrière vers l'avant. Formes : ("t", x0, y0, r0, x1, y1, r1) membre qui
        s'affine ; ("e", x, y, rx, ry, angle) ellipse ; ("p", points) polygone convexe."""
        hx, hy, penche, tx, ty, tilt, gx, gy, gmx, gmy, dx, dy, dmx, dmy, px, py, qx, qy, dos = p
        c = cls.L / 2 + hx
        bassin = (c, 54 + hy)
        ex, ey = c + penche, 31 + hy                            # milieu des épaules
        hg, hd = (c - 4, 55 + hy), (c + 4, 55 + hy)
        pg, pd = (cls.L / 2 + px, py), (cls.L / 2 + qx, qy)
        kg, kd = cls._genou(hg, pg, -1), cls._genou(hd, pd, 1)
        jambes = [("t", *hg, 5.0, *kg, 3.7), ("t", *kg, 3.7, *pg, 2.5), ("t", *hd, 5.0, *kd, 3.7),
                  ("t", *kd, 3.7, *pd, 2.5), ("t", *pg, 2.2, pg[0] - 3.5, pg[1] + .6, 1.8),
                  ("t", *pd, 2.2, pd[0] + 3.5, pd[1] + .6, 1.8)]
        buste = [("t", ex - 7, ey + 1, 4.2, ex + 7, ey + 1, 4.2), ("t", ex, ey + 4, 8.0, *bassin, 6.8),
                 ("t", ex, ey, 4.0, ex + tx * .5, ey - 6 + ty * .5, 3.6)]
        bras, mains = [], []
        for s, (cx_, cy_), (mx, my) in ((-1, (gx, gy), (gmx, gmy)), (1, (dx, dy), (dmx, dmy))):
            coude, main = (ex + cx_, ey + cy_), (ex + mx, ey + my)
            bras += [("t", ex + s * 8, ey + 1, 3.7, *coude, 3.0), ("t", *coude, 3.0, *main, 2.1)]
            d = max(1e-3, math.hypot(main[0] - coude[0], main[1] - coude[1]))
            vx, vy = (main[0] - coude[0]) / d, (main[1] - coude[1]) / d
            mains += [("t", main[0] + vx * 1.2, main[1] + vy * 1.2, 2.3, main[0] + vx * 4.2, main[1] + vy * 4.2, 1.5),
                      ("t", main[0] + vx * 1.5, main[1] + vy * 1.5, 1.0, main[0] + vx * 3 + vy * 2.4 * s,
                       main[1] + vy * 3 - vx * 2.4 * s, .8)]
        # tête : capuche noire, puis la citrouille (visage caché de dos)
        ox, oy, a = ex + tx, ey - 15 + ty, math.radians(tilt)
        cos, sin = math.cos(a), math.sin(a)

        def r(x, y):
            return ox + x * cos - y * sin, oy + x * sin + y * cos

        def forme(*points):
            return ("p", [r(*q) for q in points])
        capuche = [("e", *r(0, -2.6), 8.9, 9.3, a)]
        lisere, noir, gris = "#75659a", "#19211d", "#3d3850"

        def grossi(formes, m):
            return [(f[0], f[1], f[2], f[3] + m, f[4], f[5], f[6] + m) if f[0] == "t" else
                    (f[0], f[1], f[2], f[3] + m, f[4] + m, f[5]) for f in formes]
        couches = [("#07040b", [("e", cls.L / 2 + hx * .6, 91, 20, 2.2, 0)]),                     # ombre au sol
                   (lisere, grossi(jambes + buste + bras + capuche, .9)),
                   (noir, jambes + buste)]
        devant = [(gris, grossi(bras, .5)), (noir, bras), ("#e6b99c", mains)]
        if dos > .5:                                            # de dos : bras et mains cachés derrière le buste
            return couches[:2] + [(noir, bras), ("#e6b99c", mains), (gris, grossi(jambes[:0] + buste, .3)),
                                  (noir, jambes + buste + capuche), ("#c65c12", [("e", *r(-8.2, 1.5), 1.6, 5, a)])]
        trait = "#401804"
        leves = gmy < -18 and dmy < -18                         # bras au-dessus de la tête : derrière la citrouille
        if leves:
            couches += devant[:2]
        couches += [(noir, capuche),
                    ("#c65c12", [("e", *r(0, .8), 9.0, 8.6, a)]),                                 # citrouille
                    ("#ee7d1e", [("e", *r(-4.4, .8), 3.5, 7.9, a), ("e", *r(0, .8), 3.4, 8.2, a),
                                 ("e", *r(4.4, .8), 3.5, 7.9, a)]),
                    ("#ffa24a", [("e", *r(-3.6, -3.6), 1.7, 1.5, a)]),                            # reflet
                    ("#6f8a3a", [("t", *r(0, -7.4), 1.3, *r(1.2, -10.4), .9)]),                   # tige
                    (trait, [forme((-6.6, -3.4), (-1.6, -.6), (-5.4, 1.4)),                        # yeux fâchés
                             forme((6.6, -3.4), (5.4, 1.4), (1.6, -.6)),
                             forme((0, .8), (1.3, 3), (-1.3, 3)),
                             ("t", *r(-5.6, 4.1), .5, *r(-2.4, 5.9), 1.0), ("t", *r(-2.4, 5.9), 1.0, *r(2.4, 5.9), 1.0),
                             ("t", *r(2.4, 5.9), 1.0, *r(5.6, 4.1), .5)]),
                    ("#ee7d1e", [forme((-1.9, 4.6), (-.5, 4.6), (-1.2, 6.2)),
                                 forme((.5, 4.6), (1.9, 4.6), (1.2, 6.2))])]                       # dents
        return couches + devant[2 if leves else 0:]

    @staticmethod
    def _distance(f, x, y):
        if f[0] == "t":
            _, ax, ay, r0, bx, by, r1 = f
            vx, vy = bx - ax, by - ay
            k = max(0., min(1., ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy or 1e-6)))
            return math.hypot(x - ax - k * vx, y - ay - k * vy) - r0 - (r1 - r0) * k
        if f[0] == "e":
            _, cx, cy, rx, ry, a = f
            u, v = x - cx, y - cy
            if a:
                u, v = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
            return (math.hypot(u / rx, v / ry) - 1) * min(rx, ry)
        points = f[1]                                           # polygone convexe, remis dans le sens attendu
        if sum((bx - ax) * (by + ay) for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1])) > 0:
            points = points[::-1]
        d = -99.
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            n = math.hypot(bx - ax, by - ay)
            d = max(d, ((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / n)
        return d

    @staticmethod
    def _bornes(f):
        if f[0] == "t":
            m = max(f[3], f[6])
            return min(f[1], f[4]) - m, min(f[2], f[5]) - m, max(f[1], f[4]) + m, max(f[2], f[5]) + m
        if f[0] == "e":
            m = max(f[3], f[4])
            return f[1] - m, f[2] - m, f[1] + m, f[2] + m
        xs, ys = [q[0] for q in f[1]], [q[1] for q in f[1]]
        return min(xs), min(ys), max(xs), max(ys)

    @classmethod
    def _dessiner(cls, pose, hauteur):
        """PNG transparent d'une pose. Chaque forme n'est calculée que dans son rectangle (≈ 10 fois plus rapide)."""
        e = hauteur / cls.H                                     # échelle
        l = round(cls.L * e)
        tampon = {}
        for couleur, formes in cls._couches(pose):
            couvert = {}
            for f in formes:
                x0, y0, x1, y1 = cls._bornes(f)
                for y in range(max(0, int((y0 + cls.HAUT) * e - 1)), min(hauteur, int((y1 + cls.HAUT) * e) + 2)):
                    for x in range(max(0, int((x0 * e) - 1)), min(l, int(x1 * e) + 2)):
                        a = _couvre(cls._distance(f, (x + .5) / e, (y + .5) / e - cls.HAUT) * e)
                        if a > couvert.get((x, y), 0):
                            couvert[x, y] = a
            r, v, b = _rgb(couleur)
            for cle, a in couvert.items():
                R, V, B, A = tampon.get(cle, (0., 0., 0., 0.))
                tampon[cle] = (r * a + R * (1 - a), v * a + V * (1 - a), b * a + B * (1 - a), a + A * (1 - a))

        def pixel(px, py):
            R, V, B, A = tampon.get((int(px), int(py)), (0, 0, 0, 0))
            return (min(255, R / A), min(255, V / A), min(255, B / A), A) if A else (0, 0, 0, 0)
        return _png(l, hauteur, pixel)

    # ------------------------------------------------------------------ cimetière (Jojo, 23/12/2026)
    # tombes, dans le repère du danseur (milieu, largeur, hauteur, inclinaison, forme, gravure) ; les lointaines d'abord
    LOINTAINES = [(-2, 38, 60, 0, "ronde", ""), (-43, 24, 40, -5, "ronde", ""), (42, 22, 44, 4, "croix", ""),
                  (-88, 22, 34, 4, "croix", ""), (88, 24, 36, -4, "ronde", ""), (-126, 24, 38, -3, "ronde", ""),
                  (128, 22, 40, 5, "croix", ""), (-168, 22, 34, 4, "croix", ""), (170, 24, 34, -4, "ronde", "")]
    PROCHES = [(-66, 32, 44, -4, "ronde", "rip"), (66, 32, 40, 6, "ronde", "traits"), (-107, 26, 46, 5, "croix", ""),
               (107, 32, 48, 0, "ronde", "rip"), (-147, 32, 40, -7, "ronde", "traits"), (149, 26, 42, -5, "croix", "")]
    RIP = [(-8, 0, -8, -8), (-8, -8, -5, -7.4), (-5, -7.4, -5, -5), (-5, -5, -8, -4), (-7, -4, -4.6, 0),      # R
           (0, 0, 0, -8), (5, 0, 5, -8), (5, -8, 8, -7.4), (8, -7.4, 8, -4.6), (8, -4.6, 5, -4)]               # I, P
    _cimetieres = {}

    @classmethod
    def _dessiner_cimetiere(cls, largeur, hauteur, taille):
        e, milieu, sol = taille / cls.H, largeur / 2, hauteur - (cls.H - cls.HAUT - 90) * taille / cls.H
        tampon = [None] * (largeur * hauteur)

        def peindre(couleur, x0, y0, x1, y1, distance):         # une forme, seulement dans son rectangle
            r, v, b = _rgb(couleur)
            for y in range(max(0, int(y0)), min(hauteur, int(y1) + 1)):
                for x in range(max(0, int(x0)), min(largeur, int(x1) + 1)):
                    a = _couvre(distance((x + .5 - milieu) / e, (y + .5 - sol) / e) * e)
                    if a:
                        R, V, B, A = tampon[y * largeur + x] or (0., 0., 0., 0.)
                        tampon[y * largeur + x] = (r * a + R * (1 - a), v * a + V * (1 - a), b * a + B * (1 - a),
                                                   a + A * (1 - a))

        def tombe(cx, l, h, angle, forme, gravure, bord, pierre, creux):
            a = math.radians(angle)
            cos, sin, r = math.cos(a), math.sin(a), l / 2

            def local(x, y):
                return (x - cx) * cos + y * sin, y * cos - (x - cx) * sin

            def contour(retrait, dx=0., dy=0.):
                def d(x, y):
                    u, v = local(x, y)
                    u, v = u - dx, v - dy
                    if forme == "croix":
                        bras, k = -h * .68, l * .17
                        return max(min(max(abs(u) - k, -h - v), max(abs(u) - r * .95, abs(v - bras) - k)), v - 6) + retrait
                    return max(math.hypot(u, v + h - r) - r if v < r - h else abs(u) - r, v - 6) + retrait
                return d
            x0, x1 = milieu + (cx - r - h * .15) * e, milieu + (cx + r + h * .15) * e
            y0 = sol - (h + r * .2 + 2) * e
            peindre(bord, x0, y0, x1, sol, contour(0))          # bord éclairé par la lune, puis la pierre
            peindre(pierre, x0, y0, x1, sol, contour(1.3, .9, .9))
            if gravure:
                traits = cls.RIP if gravure == "rip" else [(-8, -6, 8, -6), (-8, -1, 5, -1), (-8, 4, 7, 4)]
                base = -h * .42 if gravure == "rip" else -h * .55

                def grave(x, y):
                    u, v = local(x, y)
                    return min(_segment(u, v - base, *t) for t in traits) - .75
                peindre(creux, x0, y0, x1, sol, grave)

        for t in cls.LOINTAINES:
            tombe(*t, "#4b4163", "#2d2540", "#1c1629")
        for t in cls.PROCHES:
            tombe(*t, "#8d82a6", "#574c6e", "#251d35")
        alea = random.Random(31)                                # touffes d'herbe, toujours les mêmes
        demi = int(largeur / 2 / e)
        for cx in range(-demi, demi, 7):
            for k in (-1, 0, 1):
                x, haut = cx + alea.uniform(-3, 3), alea.uniform(3, 8)
                bx = x + k * 2 + alea.uniform(-1, 1)
                peindre("#26402f", milieu + (min(x, bx) - 2) * e, sol - (haut + 2) * e, milieu + (max(x, bx) + 2) * e, hauteur,
                        lambda u, v, t=(x, 3, bx, -haut): _segment(u, v, *t) - .7)

        def pixel(px, py):
            c = tampon[int(py) * largeur + int(px)]
            if not c or not c[3]:
                return 0, 0, 0, 0
            R, V, B, A = c
            return min(255, R / A), min(255, V / A), min(255, B / A), A
        return _png(largeur, hauteur, pixel)

    def _poser_cimetiere(self):
        """Affiche le cimetière dès que le fil l'a dessiné, à la taille de la place libre."""
        cle = (self.winfo_width(), self.winfo_height(), self.taille)
        if self._cimetiere == cle or not self.taille:
            return
        image = self._cimetieres.get(cle)
        if isinstance(image, str):                              # PNG fait par le fil
            image = self._cimetieres[cle] = tk.PhotoImage(format="png", data=image)
        if image:
            self.itemconfigure(self.tombes, image=image)
            self._cimetiere = cle

    # ------------------------------------------------------------------ lecture
    def _plus_tard(self):                                       # pendant un redimensionnement : une seule fois
        if self._attente:
            self.after_cancel(self._attente)
        self._attente = self.after(200, self._preparer)

    def _preparer(self):
        """Choisit la taille (paliers de 4 px ; bras écartés compris dans la largeur) et lance le calcul des images si cette taille n'a jamais servi."""
        self._attente = None
        libre = min(self.winfo_height(), 112, self.winfo_width() * self.H // self.L)
        taille = libre // 4 * 4 if libre >= 48 else None        # trop petit : pas de danseur
        cle = (self.winfo_width(), self.winfo_height(), taille)
        if taille and cle not in self._cimetieres:
            Danseur._cimetieres[cle] = None

            def dessiner():
                Danseur._cimetieres[cle] = Danseur._dessiner_cimetiere(*cle)
            threading.Thread(target=dessiner, daemon=True).start()
        if taille == self.taille:
            return
        self.taille = taille
        if taille is None:
            self.itemconfigure(self.item, image="")
            self.itemconfigure(self.tombes, image="")
            self._cimetiere = None
        elif taille not in Danseur._pretes:
            Danseur._pretes[taille], Danseur._photos[taille] = {}, {}
            threading.Thread(target=self._calculer, args=(taille,), daemon=True).start()

    @classmethod
    def _calculer(cls, taille):
        poses = cls._images()
        cls._nombre = len(poses)
        garde = _relire(f"danseur_{taille}")
        if garde and len(garde[1]) == len(poses):
            images, ordre = garde
            cls._pretes[taille].update({i: images[n] for i, n in enumerate(ordre)})
            return
        deja = {}                                               # poses identiques (tenues, reprises) : une seule image
        for i, p in enumerate(poses):
            cle = tuple(round(v, 2) for v in p)
            if cle not in deja:
                deja[cle] = cls._dessiner(p, taille)
            cls._pretes[taille][i] = deja[cle]
        images = list(dict.fromkeys(deja.values()))
        rang = {png: n for n, png in enumerate(images)}
        _garder(f"danseur_{taille}", [images, [rang[cls._pretes[taille][i]] for i in range(len(poses))]])

    def bouger(self):
        if not self.winfo_exists():
            return
        self._poser_cimetiere()
        if self.taille:
            pretes, photos = Danseur._pretes[self.taille], Danseur._photos[self.taille]
            suivante = (self.image + 1) % max(1, Danseur._nombre)
            if suivante in pretes:                              # sinon : attend l'image, sans sauter de pas
                self.image = suivante
                png = pretes[suivante]
                if png not in photos:
                    photos[png] = tk.PhotoImage(format="png", data=png)
                self.itemconfigure(self.item, image=photos[png])
            self.coords(self.item, self.winfo_width() // 2, self.winfo_height())
        self.after(round(1000 / self.CADENCE), self.bouger)


def _segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    k = max(0, min(1, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)))
    return ((px - ax - k * vx) ** 2 + (py - ay - k * vy) ** 2) ** .5


class Traineau(tk.Canvas):
    """Noël, pendant de l'araignée (Jojo, 17/12/2026) : de temps en temps, le traîneau du Père Noël tiré par deux
    rennes (celui de tête au nez rouge) traverse la barre en galopant dans le ciel, en semant des étincelles
    dorées qui s'éteignent derrière lui. Silhouettes lissées, deux images de galop, dans les deux sens.
    Un passage sur quatre (idée de Nico, 23/12/2026), Chris arrive en face avec le lance-roquettes de la fin du jeu et
    tire : explosion, les cadeaux et le bonnet retombent, le renne au nez rouge s'enfuit, Chris repart."""
    L, H = 66, 24                                               # taille du dessin
    CHANCE_CHRIS = .25
    LC, HC = 38, 38                                             # taille du dessin de Chris

    def __init__(self, parent):
        super().__init__(parent, bg=C["rail"], highlightthickness=0, borderwidth=0)
        self.item = self.create_image(-200, -200, anchor="nw")
        self.etincelles = []                                    # [item, x, y, âge]
        self.x, self.sens, self.base, self.tour, self.attente = 0.0, 1, 0.0, 0, 50
        self.en_vol = False
        self.scene = None                                       # passage avec Chris : dict, sinon None
        threading.Thread(target=self._precalculer, daemon=True).start()
        self.after(80, self.bouger)

    # ------------------------------------------------------------------ Chris et sa roquette
    _pretes = {}                                                # clé -> PNG, calculés dans un fil
    _calcul = False

    @classmethod
    def _precalculer(cls):
        if cls._calcul:
            return
        cls._calcul = True
        for sens in (-1, 1):
            for pose in ("pas0", "pas1", "vise", "tir"):
                cls._pretes["chris", pose, sens] = cls._png_chris(pose, sens)
            cls._pretes["roquette", sens] = cls._png_roquette(sens)
        for i in range(10):
            cls._pretes["explosion", i] = cls._png_explosion(i)
        for i in range(4):
            cls._pretes["fumee", i] = _png(9, 9, lambda px, py, i=i: (
                170, 170, 176, .5 * (1 - i / 4) * max(0, 1 - math.hypot(px - 4.5, py - 4.5) / (2.2 + .7 * i))))
        objets = {"cadeau0": ("#d8353f", "#ffe08a"), "cadeau1": ("#3f8fe0", "#f2f4f8"), "cadeau2": ("#3aa55f", "#ff6b6b")}
        for nom, (papier, ruban) in objets.items():
            couches = [(_rgb(papier), dict(boites=[(1, 3, 8, 9)])),
                       (_rgb(ruban), dict(boites=[(4, 3, 5, 9), (1, 5.5, 8, 6.3)], ronds=[(3.4, 2, 1), (5.6, 2, 1)]))]
            cls._objet(nom, 9, 10, couches)
        cls._objet("bonnet", 13, 10, [(_rgb("#e23b3b"), dict(traits=[(4.5, 7, 6.5, 4, 2.2), (6.5, 4, 10, 4.5, 1)])),
                                      (_rgb("#f4efe6"), dict(traits=[(2, 8.3, 8, 8.3, 1)], ronds=[(11, 5.3, 1.3)]))])
        cls._pretes["fini"] = True

    @classmethod
    def _objet(cls, nom, l, h, couches):
        for force in (4, 3, 2, 1):                              # s'efface en quatre étapes
            def pixel(px, py):
                r, v, b, a = _composer(couches, px, py, Duel._dist)
                return r, v, b, a * force / 4
            cls._pretes[nom, force] = _png(l, h, pixel)

    @classmethod
    def _png_chris(cls, pose, sens):
        """Chris de profil (dessiné vers la droite) : cheveux bruns courts, t-shirt blanc, gilet vert, pantalon sombre,
        gants et rangers ; lance-roquettes à quatre tubes sur l'épaule, levé pour viser. Pieds en y = 36."""
        peau, brun, blanc, gilet, sombre = "#e2b497", "#4a3222", "#dfe2e6", "#5f7a4e", "#3f5a3a"
        pantalon, noir, tube, bouche = "#6b5f4a", "#1f2024", "#6f7a5e", "#23271f"
        if pose == "pas1":
            jambes = [(15, 23, 15.6, 29, 1.9), (15.6, 29, 15, 34, 1.6), (15.6, 23, 16.8, 29, 1.9), (16.8, 29, 17.4, 34, 1.6)]
            pieds = [(13.4, 33.2, 17.4, 36), (15.8, 33.2, 20, 36)]
        else:
            e = 1 if pose == "pas0" else 1.35                   # campé sur ses jambes pour tirer
            jambes = [(15, 23, 15 - 2.6 * e, 29, 1.9), (15 - 2.6 * e, 29, 15 - 3.6 * e, 34, 1.6),
                      (15.6, 23, 15.6 + 2.6 * e, 29, 1.9), (15.6 + 2.6 * e, 29, 15.6 + 3 * e, 34, 1.6)]
            pieds = [(13.4 - 3.6 * e, 33.2, 17.4 - 3.6 * e, 36), (14.2 + 3 * e, 33.2, 18.4 + 3 * e, 36)]
        angle = 0 if pose.startswith("pas") else math.radians(24)
        recul = 2 if pose == "tir" else 0
        cos, sin = math.cos(angle), math.sin(angle)

        def pt(u, v):                                           # point du lance-roquettes, autour de l'épaule
            return 16 - recul * cos + u * cos + v * sin, 11 + recul * sin - u * sin + v * cos
        lance = [(*pt(-9, -1.2), *pt(14, -1.2), 1.5), (*pt(-9, 1.2), *pt(14, 1.2), 1.5)]
        main, main2 = pt(9.5, 3.4), pt(3, 4.2)
        couches = [
            (peau, dict(traits=[(17, 15, 20.5, 17.5, 1.2), (20.5, 17.5, *main, 1.1)])),            # bras du fond
            (pantalon, dict(traits=jambes)),
            (noir, dict(boites=pieds + [(11.8, 21.4, 18.8, 23.2)])),                                # rangers, ceinture
            (blanc, dict(traits=[(15.3, 14, 15.3, 19, 3.6)])),
            (gilet, dict(traits=[(15.2, 14.5, 15.2, 19.8, 3.4)])),
            (sombre, dict(traits=[(12.6, 20, 18, 20, .6), (16.8, 13, 16.8, 20, .5)])),             # poches, fermeture
            (peau, dict(traits=[(15.6, 9.4, 15.6, 11.5, 1.3)], ronds=[(16.2, 6.8, 3.1)])),        # cou, visage
            (brun, dict(ellipses=[(15.1, 5, 3.5, 2.2), (13.6, 6.6, 1.5, 2.2)])),
            (tube, dict(traits=lance)),
            (bouche, dict(traits=[(*pt(-3, 0), *pt(12, 0), .3)],
                          ronds=[(*pt(15, -1.2), .95), (*pt(15, 1.2), .95)])),                   # bouches des tubes
            (sombre, dict(traits=[(*pt(3, 1.5), *pt(3, 4), .6), (*pt(9.5, 1.5), *pt(9.5, 3.4), .6)])),
            (blanc, dict(traits=[(14.2, 13.6, 16.2, 16, 1.7)])),                                   # manche courte
            (peau, dict(traits=[(16.4, 16.4, *main2, 1.15)])),
            (noir, dict(ronds=[(*main2, 1.4), (*main, 1.3)])),                                     # gants
        ]
        couches = [(_rgb(c), formes) for c, formes in couches]
        return _png(cls.LC, cls.HC, lambda px, py: _composer(couches, px if sens > 0 else cls.LC - px, py, Duel._dist))

    @staticmethod
    def _png_roquette(sens):
        couches = [(_rgb(c), dict(traits=[t])) for c, t in (("#ff9a2e", (1.5, 9.2, 5, 7.6, 1.5)), ("#fff0b0", (3, 8.5, 5, 7.6, .8)),
                                                            ("#c9ced6", (6, 7.2, 11, 5, 1.1)), ("#c4282c", (11, 5, 12.5, 4.3, .9)))]
        return _png(14, 12, lambda px, py: _composer(couches, px if sens > 0 else 14 - px, py, Duel._dist))

    @staticmethod
    def _png_explosion(i):
        """Boule de feu (0 à 9) : éclair blanc, flammes qui gonflent, puis fumée qui se dissipe. 64 × 48."""
        alea = random.Random(7)
        boules = [(alea.uniform(0, 6.28), alea.uniform(.2, 1), alea.uniform(.5, 1)) for _ in range(13)]
        t = i / 9
        ouvre, R = 6 + 20 * t ** .45, 11 * (1 - .35 * t)
        feu, coeur, fumee = max(0, 1 - t * 1.5), max(0, 1 - t * 2.4), max(0, min(1, t * 2.2) * (1 - t) * 1.5)
        points = [(32 + math.cos(a) * d * ouvre, 25 + math.sin(a) * d * ouvre * .62 - 5 * t, R * k) for a, d, k in boules]

        def pixel(px, py):
            m = max((1 - math.hypot(px - x, py - y) / k for x, y, k in points), default=0)
            if m <= 0:
                return 0, 0, 0, 0
            bord = min(1, m * 3)
            if feu > 0:
                q = min(1, m * 1.1 + coeur * .3)                # du rouge (bord) au blanc (cœur)
                c = (255, 70 + 180 * q, 24 + 190 * max(0, q - .45) / .55 if q > .45 else 24)
                k = feu / (feu + fumee * .8)
                return 96 + (c[0] - 96) * k, 88 + (c[1] - 88) * k, 90 + (c[2] - 90) * k, bord * min(1, feu * 1.6 + fumee)
            return 96, 88, 90, bord * fumee
        return _png(64, 48, pixel)

    @classmethod
    def _sprite(cls, *cle):
        if ("noel",) + cle not in Guirlande._sprites:
            Guirlande._sprites[("noel",) + cle] = tk.PhotoImage(format="png", data=cls._pretes[cle])
        return Guirlande._sprites[("noel",) + cle]

    def _commencer_scene(self, l):
        vers = -self.sens                                       # Chris arrive en face du traîneau
        i = self.create_image(-200, -200, anchor="nw")
        self.scene = dict(etat="arrive", t=0, vers=vers, item=i, x=float(l if vers < 0 else -self.LC),
                          place=l - self.LC - 10 if vers < 0 else 10, roquette=None, fumees=[], debris=[], feu=None)
        self.base = 18                                          # le traîneau passe plus haut que lui

    def _jouer_scene(self, l, h, y):
        """Une image de la scène ; y : hauteur du traîneau."""
        s, sol = self.scene, h - 4
        s["t"] += 1
        vers, pose = s["vers"], "vise"
        if s["etat"] == "arrive":
            s["x"] += 1.7 * vers
            pose = f"pas{s['t'] // 5 % 2}"
            if (s["x"] - s["place"]) * vers >= 0:
                s["x"], s["etat"], s["t"] = s["place"], "vise", 0
        elif s["etat"] == "vise":
            if s["t"] >= 9 and (self.x + self.L / 2 - l * .24) * self.sens >= (0 if self.sens > 0 else l * .52 * self.sens):
                s["etat"], s["t"] = "tir", 0
                rx = s["x"] + (26 if vers > 0 else self.LC - 26)
                s["roquette"] = [self.create_image(-50, -50, image=self._sprite("roquette", vers)), rx, sol - self.HC + 5]
        elif s["etat"] == "tir":
            pose = "tir" if s["t"] < 6 else "vise"
            if s["t"] > 62:
                s["etat"], s["t"] = "repart", 0
        else:
            s["x"] -= 1.7 * vers
            pose = f"pas{s['t'] // 5 % 2}"
        regard = -vers if s["etat"] == "repart" else vers
        self.itemconfigure(s["item"], image=self._sprite("chris", pose, regard))
        self.coords(s["item"], round(s["x"]), sol - self.HC)

        if s["roquette"]:                                       # file vers le traîneau
            q, cx, cy = s["roquette"], self.x + self.L / 2, y + 12
            d = max(1., math.hypot(cx - q[1], cy - q[2]))
            q[1] += (cx - q[1]) / d * 6.5
            q[2] += (cy - q[2]) / d * 6.5
            self.coords(q[0], round(q[1]), round(q[2]))
            s["fumees"].append([self.create_image(round(q[1] - 5 * vers), round(q[2] + 2), image=self._sprite("fumee", 0)), 0])
            if d < 14:
                self._exploser(cx, cy)
        for f in s["fumees"][:]:
            f[1] += 1
            if f[1] >= 20:
                self.delete(f[0])
                s["fumees"].remove(f)
            elif f[1] % 5 == 0:
                self.itemconfigure(f[0], image=self._sprite("fumee", f[1] // 5))
        if s["feu"]:
            f = s["feu"]
            f[1] += 1
            if f[1] // 3 > 9:
                self.delete(f[0])
                s["feu"] = None
            else:
                self.itemconfigure(f[0], image=self._sprite("explosion", f[1] // 3))
        for o in s["debris"][:]:                                # cadeaux qui rebondissent, bonnet qui plane, renne qui fuit
            o["t"] += 1
            if o["nom"] == "renne":
                o["x"] += 5.2 * self.sens
                o["y"] -= .5
                self.itemconfigure(o["item"], image=self._renne(o["t"] // 3 % 2))
                self.coords(o["item"], round(o["x"]), round(o["y"]))
                if not -30 < o["x"] < l + 30:
                    self.delete(o["item"])
                    s["debris"].remove(o)
                continue
            bas = sol - 4
            if o["nom"] == "bonnet" and o["y"] < bas:
                o["y"] += .55
                o["x"] += math.sin(o["t"] / 7) * .9
            elif o["y"] < bas or o["vy"] < 0:
                o["vy"] += .3
                o["x"] += o["vx"]
                o["y"] += o["vy"]
                if o["y"] >= bas:
                    o["y"], o["vx"] = bas, o["vx"] * .5
                    o["vy"] = -o["vy"] * .4 if o["vy"] > 1.2 else 0
            reste = 150 - o["t"]
            if reste <= 0:
                self.delete(o["item"])
                s["debris"].remove(o)
                continue
            if reste < 32:
                self.itemconfigure(o["item"], image=self._sprite(o["nom"], 1 + reste // 8))
            self.coords(o["item"], round(o["x"]), round(o["y"]))
        self.tag_raise(s["item"])
        if s["feu"]:
            self.tag_raise(s["feu"][0])
        if s["etat"] == "repart" and not -self.LC <= s["x"] <= l and not s["debris"] and not s["fumees"]:
            self.delete(s["item"])
            self.scene, self.attente = None, random.randint(150, 400)

    def _renne(self, galop):
        """Le renne de tête seul, découpé dans le dessin du traîneau."""
        cle = ("renne", galop, self.sens, C["rail"])
        if cle not in Guirlande._sprites:
            i = tk.PhotoImage(width=23, height=self.H)
            x = 43 if self.sens > 0 else 0
            i.tk.call(i, "copy", self.dessin(galop, self.sens, C["rail"]), "-from", x, 0, x + 23, self.H)
            Guirlande._sprites[cle] = i
        return Guirlande._sprites[cle]

    def _exploser(self, cx, cy):
        s = self.scene
        self.delete(s["roquette"][0])
        s["roquette"], self.en_vol = None, False
        self.coords(self.item, -200, -200)
        s["feu"] = [self.create_image(round(cx), round(cy), image=self._sprite("explosion", 0)), 0]

        def objet(nom, x, y, vx=0., vy=0.):
            image = self._renne(0) if nom == "renne" else self._sprite(nom, 4)
            s["debris"].append(dict(nom=nom, x=x, y=y, vx=vx, vy=vy, t=random.randint(0, 12) if nom != "renne" else 0,
                                    item=self.create_image(round(x), round(y), image=image)))
        for i in range(8):
            objet(f"cadeau{i % 3}", cx + random.uniform(-8, 8), cy, random.uniform(-2.4, 2.4), random.uniform(-2.6, -.4))
        objet("bonnet", cx - 6 * self.sens, cy - 6)
        objet("renne", cx + 22 * self.sens, cy)

    @classmethod
    def dessin(cls, image_galop, sens, fond):
        cle = ("traineau", image_galop, sens, fond)
        if cle in Guirlande._sprites:
            return Guirlande._sprites[cle]
        silhouette = melange(fond, "#f0dca0", .85)              # silhouette crème dorée, comme sous la lune
        rouge = "#ff4d4d"
        traits, ronds, ellipses = [], [], []
        # traîneau : caisse au dossier relevé, patin recourbé devant
        traits += [(3, 19, 21, 19, .8), (21, 19, 23.5, 16.5, .8), (6, 16, 6, 19, .6), (17, 16, 17, 19, .6)]
        ellipses += [(12, 13.5, 8, 3), (5.5, 10.5, 2.2, 4.5)]
        # rênes
        traits += [(14.5, 8.5, 33, 11, .35), (33, 11, 51, 11, .35)]
        for x0, tete in ((30, False), (46, True)):
            ellipses += [(x0 + 6, 13, 5.2, 2.7)]                 # corps
            traits += [(x0 + 10, 12, x0 + 12.5, 8.5, 1.1)]       # cou
            ellipses += [(x0 + 13.5, 8, 2.2, 1.6)]               # tête
            traits += [(x0 + 12.5, 7, x0 + 11.5, 2.5, .45), (x0 + 11.8, 4.5, x0 + 9.8, 3.2, .4),
                       (x0 + 13, 6.8, x0 + 14.3, 3, .45), (x0 + 13.8, 4.8, x0 + 15.8, 3.6, .4)]   # bois
            traits += [(x0 + 1, 12, x0 - 1.5, 11, .6)]           # queue
            if image_galop == 0:                                 # pattes tendues (galop)
                traits += [(x0 + 9, 14.5, x0 + 13, 19, .6), (x0 + 8, 14.5, x0 + 11.5, 19.5, .6),
                           (x0 + 3, 14.5, x0 - 1, 19, .6), (x0 + 2, 14.5, x0 - 2, 18.5, .6)]
            else:                                                # pattes repliées
                traits += [(x0 + 9, 14.5, x0 + 10.5, 18, .6), (x0 + 10.5, 18, x0 + 9, 19.5, .5),
                           (x0 + 3, 14.5, x0 + 4.5, 18, .6), (x0 + 4.5, 18, x0 + 3, 19.5, .5)]
            if tete:
                ronds.append((x0 + 15.6, 8.6, 1.1, rouge))       # nez rouge

        def pixel(px, py):
            if sens < 0:
                px = cls.L - px
            d = 9.0
            for ax, ay, bx, by, e in traits:
                d = min(d, _segment(px, py, ax, ay, bx, by) - e)
            for cx, cy, rx, ry in ellipses:
                d = min(d, (((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2) ** .5 * min(rx, ry) - min(rx, ry))
            # Père Noël en rouge (manteau, bonnet), barbe blanche, assis derrière le bord de la caisse
            pere = min((((px - 12) / 3.3) ** 2 + ((py - 9.5) / 3.6) ** 2) ** .5 * 3.3 - 3.3,
                       _segment(px, py, 12, 3.6, 8.2, 4.8) - 1.1)
            c = melange(fond, "#e23b3b", _couvre(pere))
            c = melange(c, "#f4efe6", _couvre(((px - 13) ** 2 + (py - 5.6) ** 2) ** .5 - 1.9))
            c = melange(c, "#f4efe6", _couvre(((px - 7.8) ** 2 + (py - 5) ** 2) ** .5 - .9))   # pompon
            c = melange(c, silhouette, _couvre(d))
            for rond in ronds:
                cx, cy, r = rond[:3]
                c = melange(c, rond[3] if len(rond) > 3 else silhouette,
                            _couvre(((px - cx) ** 2 + (py - cy) ** 2) ** .5 - r))
            return c
        Guirlande._sprites[cle] = _image(cls.L, cls.H, pixel)
        return Guirlande._sprites[cle]

    @staticmethod
    def etincelle(force, fond):
        """Petit point doré flou, de plus en plus pâle (force 1 à 4)."""
        cle = ("etincelle", force, fond)
        if cle not in Guirlande._sprites:
            Guirlande._sprites[cle] = _image(5, 5, lambda px, py: melange(
                fond, "#ffd66b", max(0, 1 - ((px - 2.5) ** 2 + (py - 2.5) ** 2) ** .5 / 2.4) * force / 4))
        return Guirlande._sprites[cle]

    def bouger(self):
        if not self.winfo_exists():
            return
        l, h = self.winfo_width(), self.winfo_height()
        fond = C["rail"]
        self.tour += 1
        y = self.base
        if not self.en_vol and not self.scene and h > self.H + 10:
            self.attente -= 1
            if self.attente <= 0:                               # nouveau passage, d'un côté ou de l'autre
                self.en_vol, self.sens = True, random.choice((-1, 1))
                self.x = -self.L if self.sens > 0 else l
                self.base = random.uniform(h * .35, h - self.H - 4)
                if l >= 150 and h >= 52 and "fini" in self._pretes and random.random() < self.CHANCE_CHRIS:
                    self._commencer_scene(l)
        if self.en_vol:
            self.x += 2.2 * self.sens
            avance = (self.x + self.L) / (l + 2 * self.L) if self.sens > 0 else (l - self.x) / (l + self.L)
            y = self.base - avance * 14 + math.sin(self.tour / 5) * 2   # monte doucement en ondulant
            self.coords(self.item, round(self.x), round(y))
            self.itemconfigure(self.item, image=self.dessin((self.tour // 4) % 2, self.sens, fond))
            if self.tour % 2 == 0:                              # étincelles semées derrière le traîneau
                ex = self.x + (2 if self.sens > 0 else self.L - 2)
                self.etincelles.append([self.create_image(round(ex), round(y + 18), image=self.etincelle(4, fond)),
                                        ex, y + 18, 0])
            if self.x > l + 4 or self.x < -self.L - 4:
                self.en_vol, self.attente = False, random.randint(150, 400)
                self.coords(self.item, -200, -200)
        if self.scene:
            self._jouer_scene(l, h, y)
        for e in self.etincelles[:]:                            # elles tombent un peu et s'éteignent
            e[3] += 1
            e[2] += .35
            if e[3] >= 24:
                self.delete(e[0])
                self.etincelles.remove(e)
            else:
                self.coords(e[0], round(e[1] + random.uniform(-.5, .5)), round(e[2]))
                if e[3] % 6 == 0:
                    self.itemconfigure(e[0], image=self.etincelle(4 - e[3] // 6, fond))
        self.after(40, self.bouger)


def _lerp(a, b, t):
    return a + (b - a) * t


def _monstre_zombie(pas, t):
    """Zombie (tourné vers la droite) : veste olive déchirée, chemise ouverte tachée de sang, pantalon brun foncé
    retroussé, peau gris-vert. Repère : pieds en y = 32, x des pieds ≈ 18."""
    if pas == 0:
        jambes = [(18, 21, 20, 26.5, 1.6), (20, 26.5, 21, 30, 1.45), (17.5, 21, 15.2, 26.5, 1.6), (15.2, 26.5, 14.8, 30, 1.45)]
        chevilles = [(21, 30, 21.2, 32, 1.1), (14.8, 30, 14.6, 32, 1.1)]
    else:
        jambes = [(18, 21, 18.8, 26.5, 1.6), (18.8, 26.5, 19, 30, 1.45), (17.5, 21, 16.4, 26.5, 1.6), (16.4, 26.5, 16.2, 30, 1.45)]
        chevilles = [(19, 30, 19.2, 32, 1.1), (16.2, 30, 16, 32, 1.1)]
    peau = "#aab39b"
    return [
        ("#40362b", dict(traits=jambes + [(17.7, 19.5, 17.7, 21.5, 2.6)])),
        (peau, dict(traits=chevilles)),
        ("#5a6442", dict(traits=[(20.5, 11, 19, 16, 3.2), (19, 16, 17.7, 21, 2.6),          # veste, dos voûté
                                 (21, 12, 25, 14.6, 1.3), (20, 13.5, 24, 16.6, 1.2)])),  # manches
        ("#cfc8b0", dict(traits=[(22.5, 12.5, 21, 19, .9)])),                            # chemise ouverte
        ("#9c2a20", dict(ronds=[(22.2, 14.2, .9), (21.4, 17.2, .8), (19.5, 12.5, .7)])),  # sang
        (peau, dict(traits=[(25, 14.6, 29.5, 16, 1.05), (24, 16.6, 28.5, 18.5, .95),     # avant-bras, mains
                            (22, 9.5, 20.5, 11, 1.3)])),                                 # cou
        ("#b9bfab", dict(ronds=[(23.7, 8.6, 3.2)])),                                     # tête
        ("#3a3d35", dict(ronds=[(25.3, 7.9, .7)])),                                      # orbite
        ("#8e2a1e", dict(traits=[(25.4, 10.3, 26.4, 10.1, .45)])),                       # bouche
    ]


def _monstre_crimson(pas, t):
    """Crimson Head (Jojo, 17/12/2026) : zombie revenu à la vie, peau rouge vif, les habits du zombie (veste olive,
    pantalon brun) pleins de sang, yeux blancs qui brillent, longues griffes ; il COURT, penché en avant (pas 0 : grande foulée, 1 : jambes
    croisées). Pieds en y = 32, x ≈ 17."""
    peau, sang, habit, chemise, pantalon, os = "#c2453a", "#7e1712", "#5a6442", "#cfc8b0", "#40362b", "#e8dcc4"
    if pas == 0:
        jambes = [(16, 20, 12, 25.5, 1.6), (12, 25.5, 9.5, 30.5, 1.4), (17.5, 20, 21.5, 24.5, 1.6),
                  (21.5, 24.5, 22.5, 30.5, 1.4)]
        pieds = [(9.5, 30.5, 8, 32, 1.0), (22.5, 30.5, 24.5, 32, 1.0)]
        bras = [(22, 12.5, 26.5, 15, 1.3), (26.5, 15, 30.5, 16.5, 1.1)]
        bras_loin = [(21, 13.5, 24, 18, 1.2), (24, 18, 27.5, 19.5, 1.0)]
    else:
        jambes = [(16, 20, 17, 25.5, 1.6), (17, 25.5, 15, 30.5, 1.4), (17.5, 20, 18.5, 25.5, 1.6),
                  (18.5, 25.5, 19.5, 30.5, 1.4)]
        pieds = [(15, 30.5, 14, 32, 1.0), (19.5, 30.5, 21.5, 32, 1.0)]
        bras = [(22, 12.5, 25.5, 16.5, 1.3), (25.5, 16.5, 29.5, 18.5, 1.1)]
        bras_loin = [(21, 13.5, 25, 15.5, 1.2), (25, 15.5, 29, 15.5, 1.0)]
    main, main_loin = bras[1][2:4], bras_loin[1][2:4]
    griffes = [(main[0], main[1], main[0] + 3, main[1] - .8, .4), (main[0], main[1], main[0] + 3, main[1] + 1, .4),
               (main_loin[0], main_loin[1], main_loin[0] + 2.6, main_loin[1] + .6, .35)]
    return [
        (peau, dict(traits=bras_loin)),                                                  # bras du fond
        (pantalon, dict(traits=jambes + [(16.8, 19, 16.8, 21, 2.6)])),
        (peau, dict(traits=pieds)),
        (habit, dict(traits=[(22, 11, 19.5, 16, 3.3), (19.5, 16, 17, 20.5, 2.7),          # veste, penché en avant
                             (22, 12.5, 24.5, 14, 1.4)])),                               # manche
        (chemise, dict(traits=[(23.6, 12, 21, 19, .9)])),                                # chemise ouverte
        (sang, dict(ronds=[(23.2, 13.8, 1.0), (21.6, 16.8, .9), (19.6, 12.2, .8), (18.4, 18.6, .7),
                           (20.5, 22, .6)])),                                            # sang partout
        (peau, dict(traits=bras + [(23.2, 9.6, 21.6, 11, 1.3)])),                         # bras, cou
        (os, dict(traits=griffes)),
        (peau, dict(ronds=[(25.3, 8.6, 3.1)])),                                          # tête rouge
        (sang, dict(traits=[(23.4, 7.2, 25.8, 6, .5), (26.3, 10.4, 27.4, 10.1, .45)])),  # chair à vif, bouche
        ("#fff4e0", dict(ronds=[(26.6, 8, .75)])),                                       # œil blanc
    ]


def _monstre_hunter(pas, t):
    """Hunter (refait, Jojo : « un lézard mutant, pas un singe ») : corps penché en avant, hanches fines et
    épaules massives, queue, tête basse à la mâchoire ouverte, œil jaune, longs bras aux griffes osseuses, pattes
    digitigrades griffues ; écailles plus sombres. pas 0 : bond (pattes tendues), 1 : accroupi. Pieds en y = 28."""
    vert, sombre, ventre, os = "#6f7d3e", "#4a5629", "#c2bd8c", "#e0d6ad"
    if pas == 0:                                                # en plein bond : tout tendu vers l'avant
        proche = [(13, 16, 17, 20, 2.4), (17, 20, 12.5, 24, 1.5), (12.5, 24, 7.5, 27, .9)]
        loin = [(12, 16, 14.5, 20.5, 2.0), (14.5, 20.5, 10, 24.5, 1.3), (10, 24.5, 5.5, 27.5, .8)]
        bras = [(23, 10, 28.5, 14.5, 2.2), (28.5, 14.5, 34, 17, 1.7)]
        griffes = [(34, 17, 38, 15.5, .5), (34, 17, 38.2, 18, .5), (34, 17, 37, 20, .5)]
        bras_loin = [(21, 11, 26, 16, 1.7), (26, 16, 31, 19, 1.3)]
    else:                                                       # accroupi, prêt à bondir
        proche = [(13, 16, 18.5, 21, 2.6), (18.5, 21, 14.5, 25.5, 1.6), (14.5, 25.5, 20.5, 28, 1.0)]
        loin = [(12, 16, 15.5, 21.5, 2.2), (15.5, 21.5, 11, 26, 1.4), (11, 26, 16.5, 28, .9)]
        bras = [(23, 10, 27, 17, 2.3), (27, 17, 29.5, 24.5, 1.8)]
        griffes = [(29.5, 24.5, 34, 27.8, .5), (29.5, 24.5, 32.5, 28.6, .5), (29.5, 24.5, 35, 26.2, .5)]
        bras_loin = [(21, 11, 23, 18, 1.8), (23, 18, 24, 25, 1.4)]
    return [
        (sombre, dict(traits=loin + bras_loin + [(10.5, 16.5, 5.5, 19.5, 1.0), (5.5, 19.5, 2, 23.5, .6)])),  # + queue
        (vert, dict(traits=[(13, 15.5, 18, 12, 2.9), (18, 12, 23, 9.8, 4.0),          # dos : fin → épaules
                            (24, 10, 26.5, 11.4, 2.3)] + proche,                       # cou court, tête rentrée
                    ellipses=[(12.6, 16.2, 2.8, 2.4), (28.4, 11.6, 2.7, 2.5)])),       # hanches, crâne rond
        (ventre, dict(ellipses=[(22.2, 13.6, 2.4, 2.0)])),
        (sombre, dict(ronds=[(16, 12.6, .7), (19.4, 9.6, .8), (22.6, 8.1, .7), (14.2, 14.6, .6), (25.5, 9.6, .5)])),
        (vert, dict(traits=bras + [(28.6, 11.9, 31.4, 12.5, 1.15), (28.2, 13.4, 30.6, 15.4, 1.0)])),  # mâchoires courtes
        (os, dict(traits=griffes + [(proche[2][2], proche[2][3], proche[2][2] + 2, proche[2][3] + .4, .4)])),
        (sombre, dict(traits=[(27.2, 9.6, 30, 10, .5)])),                              # arcade
        ("#ffd84a", dict(ronds=[(29.4, 10.7, .7)])),
        ("#4a1a16", dict(traits=[(28.8, 13.2, 30.8, 13.9, .55)])),                    # gueule grande ouverte
        (os, dict(ronds=[(30.6, 13.3, .35), (29.8, 14.4, .3)])),                      # crocs
    ]


def _monstre_cerbere(pas, t):
    """Cerberus : doberman décharné noir-brun aux plaies rougeâtres, oreilles pointues ; galop (pas) ; t : 0 debout
    → 1 couché (chute). Pieds en y = 24, x ≈ 18."""
    if pas == 0:
        av = [(26, 15, 30.5, 19.5), (30.5, 19.5, 33, 24)]
        ar = [(12, 14, 8, 19), (8, 19, 5, 23.5)]
    else:
        av = [(25, 15, 24, 19.5), (24, 19.5, 26.5, 24)]
        ar = [(13, 14, 16, 19), (16, 19, 14, 24)]
    couche_av = [(26, 20, 31, 22), (31, 22, 37, 23.5)]
    couche_ar = [(13, 20, 8, 22.5), (8, 22.5, 3, 23.5)]
    pattes = []
    for (debout, couche) in ((av, couche_av), (ar, couche_ar)):
        for (ax, ay, bx, by), (cx, cy, dx, dy) in zip(debout, couche):
            pattes.append((_lerp(ax, cx, t), _lerp(ay, cy, t), _lerp(bx, dx, t), _lerp(by, dy, t),
                           1.6 if ay < 17 else 1.25))
    dy, dt = 7 * t, 12 * t                                      # corps puis tête qui tombent au sol
    poil, plaie = "#57493f", "#b5603f"
    return [
        (poil, dict(traits=pattes + [(10, 10.5 + dy, 6.5, 9.5 + dy, .7), (25.5, 11 + dy, 29.5, 6.5 + dt, 2.4),
                                     (32, 6.6 + dt, 36.8, 7.6 + dt, 1.35), (29.8, 4.6 + dt, 28.6, 1.6 + dt, .75)],
                    ellipses=[(18.5, 12 + dy, 9.2, 3.8), (24.5, 13 + dy, 4.8, 4.4), (31, 5.9 + dt, 3.2, 2.4)])),
        (plaie, dict(ronds=[(16.5, 11 + dy, 1.4), (22, 12.6 + dy, 1.1), (28.6, 8 + (dy + dt) / 2, .8)])),
        ("#e6e1d6", dict(ronds=[(32.2, 5 + dt, .5)])),
    ]


def _monstre_tyran(pas, t):
    """Tyran : géant pâle et chauve, cœur rouge à nu sur la poitrine, bras droit terminé par de longues griffes.
    Pieds en y = 42, x ≈ 16."""
    if pas == 0:
        jambes = [(15, 27, 13, 34.5, 2.4), (13, 34.5, 12.5, 41.5, 2.0), (17, 27, 19.5, 34.5, 2.4), (19.5, 34.5, 20, 41.5, 2.0)]
    else:
        jambes = [(15, 27, 14.6, 34.5, 2.4), (14.6, 34.5, 14.8, 41.5, 2.0), (17, 27, 17.8, 34.5, 2.4), (17.8, 34.5, 18, 41.5, 2.0)]
    pale, ombre, os = "#cbc6bd", "#9f988e", "#e6dfcd"
    return [
        (ombre, dict(traits=[(13, 14, 10.5, 21.5, 1.7), (10.5, 21.5, 11.5, 28, 1.5)])),  # bras gauche (derrière)
        (pale, dict(traits=jambes + [(16, 14, 16, 25, 4.6), (16, 25, 16, 28, 3.6), (12, 13, 20, 13, 2.6),
                                     (17, 10, 17, 12.5, 1.6),
                                     (20, 14, 25, 20, 2.2), (25, 20, 31, 24, 2.5)],          # bras griffu
                    ellipses=[(17.5, 7.5, 3.0, 3.6)])),                                  # tête chauve
        ("#8f3a52", dict(traits=[(25, 20, 30, 23, .4), (14, 19, 12.5, 24, .35)])),       # veines
        ("#c4282c", dict(ellipses=[(19.2, 16, 2.7, 2.5)])),                              # cœur
        ("#ff6a5c", dict(ronds=[(18.5, 15.2, .7)])),
        (os, dict(traits=[(31, 24, 40.5, 21.5, .7), (31, 24.5, 40.5, 26.5, .7), (30.5, 25, 37.5, 30, .7)])),
        ("#3a2a2a", dict(ronds=[(19.2, 6.8, .55)])),
    ]


# nom : dessin, largeur et hauteur du dessin, x des pieds, balles, vitesse, chute (rotation ou couché), tête, poids
MONSTRES = {
    "zombie": dict(dessin=_monstre_zombie, l=32, h=34, pieds=18, balles=3, vitesse=.55, rotation=True, tete=(23.7, 8.6),
                   poids=6),
    "hunter": dict(dessin=_monstre_hunter, l=50, h=30, pieds=16, balles=4, vitesse=1.0, rotation=False,
                   affaisse=True, tete=(28.4, 11.6),
                   poids=2),
    "crimson": dict(dessin=_monstre_crimson, l=34, h=34, pieds=17, balles=5, vitesse=1.3, rotation=True,
                    tete=(25.3, 8.6), poids=2),                 # même rareté que le Hunter (Jojo)
    "cerbere": dict(dessin=_monstre_cerbere, l=40, h=26, pieds=18, balles=2, vitesse=1.7, rotation=False,
                    tete=(31.3, 5.6), poids=5),
    "tyran": dict(dessin=_monstre_tyran, l=42, h=44, pieds=16, balles=14, debut=.15, vitesse=.35, rotation=True,
                  tete=(17.5, 7.5),
                  poids=.35),                                   # boss : très rare (~3 %)
}


class Duel(tk.Canvas):
    """Sans thème (Jojo, 17/12/2026) : clin d'œil aux jeux de survie. Une survivante (silhouette simplifiée aux
    couleurs d'une tenue de policière d'élite : béret et épaulières bleu ardoise, t-shirt gris, pantalon bleu nuit,
    gants et rangers noirs ; aucun logo ni insigne) tient la droite de la barre et tire vers la gauche ; les monstres
    arrivent en boucle par la gauche (MONSTRES : zombie le plus souvent, Hunter qui bondit, Cerberus qui galope,
    Tyran lent et coriace), chacun ses balles (éclair au canon, sang, recul), puis il tombe, le corps s'efface
    doucement pendant que le suivant approche : jamais de coupure.
    Barre repliée : seule la survivante se voit, elle tire sur quelque chose hors champ (déplier pour voir quoi)."""
    L_SURV, H = 26, 34
    LARGEUR_SCENE = 232                                         # scène calculée à cette largeur, même barre repliée

    def __init__(self, parent):
        super().__init__(parent, bg=C["rail"], highlightthickness=0, borderwidth=0)
        self.survivante = self.create_image(-100, -100, anchor="nw")
        self.eclair = self.create_image(-100, -100, anchor="center")
        self.zombies = []                                       # dicts : x, etat, coups, recul, angle, age, item
        self.gouttes = []                                       # [item, x, y, vx, vy] (x dans la scène)
        self.tour, self.flash = 0, 0
        self.after(80, self.bouger)
        threading.Thread(target=self._precalculer, args=(C["rail"],), daemon=True).start()

    _pretes = {}                                                # clé -> (largeur, hauteur, pixels) prêts à poser

    @classmethod
    def _precalculer(cls, fond):
        """Fil à part : calcule d'avance les pixels de toutes les poses des monstres, pour qu'aucune arrivée ni chute
        ne fasse d'à-coup (Tk ne pose ensuite que l'image, instantané)."""
        with cls._un_seul:
            poses = [(nom, pas, angle, force) for nom in MONSTRES for pas, angle, force in (
                [(0, 0, 1), (1, 0, 1)] + [(0, a, 1) for a in range(6, 91, 6)] + [(0, 90, f / 8) for f in range(1, 8)])]
            garde = _relire("duel")                             # les dessins ne dépendent pas du fond (transparents)
            if garde and len(garde) == len(poses):
                images = garde
            else:
                images = []
                for p in poses:
                    images.append(cls._calcul_monstre(*p, fond))
                    cls._pretes[("monstre", *p, fond)] = images[-1]
                _garder("duel", images)
            for p, image in zip(poses, images):
                cle = ("monstre", *p, fond)
                if cle not in Guirlande._sprites:
                    cls._pretes[cle] = image

    _un_seul = threading.Lock()

    # ------------------------------------------------------------------ dessins
    @staticmethod
    def _dist(px, py, traits=(), ronds=(), boites=(), ellipses=()):
        d = 9.0
        for ax, ay, bx, by, e in traits:
            d = min(d, _segment(px, py, ax, ay, bx, by) - e)
        for cx, cy, r in ronds:
            d = min(d, ((px - cx) ** 2 + (py - cy) ** 2) ** .5 - r)
        for x0, y0, x1, y1 in boites:
            d = min(d, max(x0 - px, px - x1, y0 - py, py - y1))
        for cx, cy, rx, ry in ellipses:
            d = min(d, (((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2) ** .5 * min(rx, ry) - min(rx, ry))
        return d

    @classmethod
    def dessin_survivante(cls, recul, fond):
        """Survivante de profil, tournée vers la GAUCHE, pistolet tendu à deux mains ; recul : bras relevés. Couches
        dessinées de l'arrière vers l'avant. 26 × 34."""
        cle = ("survivante", recul, fond)
        if cle in Guirlande._sprites:
            return Guirlande._sprites[cle]
        r = 1.3 if recul else 0
        pantalon, rangers, tshirt = "#3c5872", "#2a2c31", "#b8bcc4"
        bleu, peau, cheveux, noir, arme = "#466178", "#e2b497", "#8a5634", "#1f2024", "#6b7079"
        couches = [
            (pantalon, dict(traits=[(10, 19.5, 7.8, 25.5, 1.7), (7.8, 25.5, 7, 30.5, 1.5),
                                    (10.6, 19.5, 12.8, 25.5, 1.7), (12.8, 25.5, 13.5, 30.5, 1.5)])),
            (rangers, dict(boites=[(5.2, 29.5, 9.2, 32.4), (11.6, 29.5, 15.8, 32.4)])),
            (tshirt, dict(traits=[(10, 11.5, 10, 17.5, 3.0)])),
            (noir, dict(boites=[(7, 17.6, 13, 19.4)])),           # ceinture
            (tshirt, dict(traits=[(10.5, 11.5, 13.5, 11.4 - r * .4, 1.3)])),   # manche courte
            (peau, dict(traits=[(13.5, 11.4 - r * .4, 18.6, 11.4 - r, 1.05), (10.5, 12.9, 18, 12.4 - r, 1.0)])),
            (noir, dict(ronds=[(18.6, 11.7 - r, 1.3)])),          # gants
            (arme, dict(boites=[(18.4, 10 - r, 23.8, 11.8 - r), (18.7, 11 - r, 20.4, 14.2 - r)])),
            (bleu, dict(ellipses=[(9.6, 11.2, 3.6, 2.0)])),        # épaulière
            (peau, dict(traits=[(10.2, 8, 10.2, 10, 1.2)], ronds=[(10.6, 5.6, 3.0)])),   # cou, visage
            (cheveux, dict(ellipses=[(8.9, 6.2, 2.4, 3.0)])),      # carré court derrière
            (bleu, dict(ellipses=[(10.2, 3.2, 3.9, 1.7)])),        # béret
        ]

        couches = [(_rgb(couleur), formes) for couleur, formes in couches]
        Guirlande._sprites[cle] = tk.PhotoImage(format="png", data=_png(
            cls.L_SURV, cls.H, lambda px, py: _composer(couches, cls.L_SURV - px, py, cls._dist)))   # vers la gauche
        return Guirlande._sprites[cle]

    @classmethod
    def dessin_monstre(cls, nom, pas, angle, force, fond):
        """Monstre tourné vers la droite ; pas : 0/1 (marche) ; angle : chute vers la gauche, en degrés (Cerberus :
        se couche) ; force : 1 → 0 quand le corps s'efface. Image élargie à gauche pour le corps au sol.
        Les pixels viennent du fil de précalcul s'il les a déjà faits (sinon calculés ici)."""
        cle = ("monstre", nom, pas, angle, force, fond)
        if cle not in Guirlande._sprites:
            donnees = cls._pretes.pop(cle, None) or cls._calcul_monstre(nom, pas, angle, force, fond)
            Guirlande._sprites[cle] = tk.PhotoImage(format="png", data=donnees)
        return Guirlande._sprites[cle]

    @classmethod
    def _calcul_monstre(cls, nom, pas, angle, force, fond):
        m = MONSTRES[nom]
        couches = [(_rgb(couleur), formes) for couleur, formes in m["dessin"](pas, 0 if m["rotation"] else angle / 90)]
        a = math.radians(angle if m["rotation"] else 0)
        cos, sin, cx, cy = math.cos(a), math.sin(a), m["pieds"], m["h"] - 2
        decalage = m["h"]                                       # place à gauche pour le corps couché

        tasse = angle / 90 if m.get("affaisse") else 0          # Hunter : s'écrase au sol au lieu de basculer

        def pixel(px, py):
            dx, dy = px - decalage - cx, py - cy                # point ramené dans la pose debout
            qx, qy = cx + dx * cos - dy * sin, cy + dx * sin + dy * cos
            if tasse:
                qx, qy = cx + (qx - cx) / (1 + .3 * tasse), cy + (qy - cy) / (1 - .6 * tasse)
            r, v, b, a = _composer(couches, qx, qy, cls._dist)
            return r, v, b, a * force                           # le corps s'efface en devenant transparent
        return _png(m["l"] + m["h"], m["h"], pixel)

    @staticmethod
    def dessin_eclair(fond):
        cle = ("eclair", fond)
        if cle not in Guirlande._sprites:
            def pixel(px, py):
                halo = max(0, 1 - ((px - 4.5) ** 2 + (py - 4.5) ** 2) ** .5 / 4.5)
                etoile = _couvre(min(abs(px - 4.5) * 2.2 + abs(py - 4.5) * .5,
                                     abs(py - 4.5) * 2.2 + abs(px - 4.5) * .5) - 2.2)
                a = etoile + halo * (1 - etoile)
                if not a:
                    return 0, 0, 0, 0
                k = etoile / a
                return 255, 179 + (243 - 179) * k, 71 + (196 - 71) * k, a
            Guirlande._sprites[cle] = tk.PhotoImage(format="png", data=_png(9, 9, pixel))
        return Guirlande._sprites[cle]

    @staticmethod
    def dessin_goutte(fond):
        cle = ("sang", fond)
        if cle not in Guirlande._sprites:
            Guirlande._sprites[cle] = tk.PhotoImage(format="png", data=_png(4, 4, lambda px, py: (
                200, 24, 44, _couvre(((px - 2) ** 2 + (py - 2) ** 2) ** .5 - 1.3))))
        return Guirlande._sprites[cle]

    # ------------------------------------------------------------------ scène
    def _nouveau_zombie(self):
        noms = list(MONSTRES)
        nom = random.choices(noms, [MONSTRES[n]["poids"] for n in noms])[0]
        if nom == "tyran" and getattr(self, "dernier", None) == "tyran":
            nom = "zombie"                                      # jamais deux Tyrans de suite
        self.dernier, m = nom, MONSTRES[nom]
        self.zombies.append({"nom": nom, "x": -float(m["l"] - m["pieds"]), "etat": "marche", "coups": 0, "recul": 0,
                             "angle": 0, "age": 0, "vitesse": m["vitesse"] * random.uniform(.9, 1.15),
                             "item": self.create_image(-100, -100, anchor="nw")})

    def bouger(self):
        if not self.winfo_exists():
            return
        l, h = self.winfo_width(), self.winfo_height()
        if l < 20 or h < 45:
            self.after(80, self.bouger)
            return
        fond = C["rail"]
        self.tour += 1
        sol = h - 6
        S = max(l, self.LARGEUR_SCENE)                          # largeur de la scène
        xs_scene = S - 14 - self.L_SURV                         # survivante, à droite
        xs = min(l - 14 - self.L_SURV, (l - self.L_SURV) // 2 + 6) if l < 150 else xs_scene
        decalage = xs - xs_scene                                # scène -> barre (barre repliée : zombies hors champ)
        self.coords(self.survivante, xs, sol - self.H)
        if not self.zombies:
            self._nouveau_zombie()
        cible = xs_scene - 60                                   # là où le zombie tomberait sans balle
        for z in self.zombies[:]:
            m = MONSTRES[z["nom"]]
            z["age"] += 1
            if z["etat"] == "marche":
                if z["recul"] > 0:                              # touché : repoussé un instant (le Tyran à peine)
                    z["recul"] -= 1
                    z["x"] -= .3 if z["nom"] == "tyran" else .8
                    z["dy"] = min(0, z.get("dy", 0) + 2)        # touché en plein bond : retombe
                elif z["nom"] == "hunter":                      # grands bonds rapides, puis s'accroupit
                    k = z["age"] % 26
                    if k < 12:
                        z["x"] += z["vitesse"] * 2.8
                        z["dy"] = -9 * math.sin(math.pi * k / 12)
                    else:
                        z["x"] += .15
                        z["dy"] = 0
                elif z["nom"] == "zombie":
                    z["x"] += z["vitesse"] + .15 * math.sin(self.tour / 3)   # titube
                else:
                    z["x"] += z["vitesse"]
                n = m["balles"]
                debut = m.get("debut", .35)                     # Tyran : on lui tire dessus plus tôt
                seuil = -24 + (cible + 24) * (debut + (.82 - debut) * z["coups"] / max(1, n - 1))
                if z["x"] > seuil and z["recul"] == 0:          # coup de feu
                    z["coups"] += 1
                    z["recul"], self.flash = 6, 3
                    tx, ty = z["x"] + m["tete"][0] - m["pieds"], sol - (m["h"] - 2) + m["tete"][1] + z.get("dy", 0)
                    for _ in range(5):                          # sang projeté vers l'arrière (la gauche)
                        self.gouttes.append([self.create_image(-100, -100, image=self.dessin_goutte(fond)),
                                             tx, ty, random.uniform(-1.4, -.3), random.uniform(-1.6, -.4)])
                    if z["coups"] == n:
                        z["etat"] = "chute"
                        self._nouveau_zombie()                  # le suivant arrive déjà
                cadence = 3 if z["nom"] == "cerbere" else 4 if z["nom"] == "crimson" else 6
                pas = (0 if z["age"] % 26 < 12 else 1) if z["nom"] == "hunter" else (self.tour // cadence) % 2
                image = self.dessin_monstre(z["nom"], pas, 0, 1, fond)
            elif z["etat"] == "chute":
                z["dy"] = min(0, z.get("dy", 0) + 2)            # retombe s'il était en l'air
                z["angle"] = min(90, z["angle"] + (10 if z["nom"] == "cerbere" else 6))
                z["x"] -= .3
                if z["angle"] >= 90:
                    z["etat"], z["age"] = "sol", 0
                image = self.dessin_monstre(z["nom"], 0, round(z["angle"] / 6) * 6, 1, fond)
            else:                                               # au sol, puis s'efface doucement
                force = 1 if z["age"] < 60 else max(0, 1 - (z["age"] - 60) / 40)
                force = round(force * 8) / 8
                if force <= 0:
                    self.delete(z["item"])
                    self.zombies.remove(z)
                    continue
                image = self.dessin_monstre(z["nom"], 0, 90, force, fond)
            self.itemconfigure(z["item"], image=image)
            self.coords(z["item"], round(z["x"] - m["h"] - m["pieds"] + decalage),
                        round(sol - (m["h"] - 2) + (z.get("dy", 0) if z["etat"] != "sol" else 0)))
        # éclair au canon et recul de l'arme
        if self.flash > 0:
            self.flash -= 1
            self.itemconfigure(self.survivante, image=self.dessin_survivante(True, fond))
            self.itemconfigure(self.eclair, image=self.dessin_eclair(fond))
            self.coords(self.eclair, xs - 1, sol - self.H + 10)
        else:
            self.itemconfigure(self.survivante, image=self.dessin_survivante(False, fond))
            self.coords(self.eclair, -100, -100)
        for g in self.gouttes[:]:                               # gouttes : projetées puis retombent
            g[1] += g[3]
            g[2] += g[4]
            g[4] += .22
            if g[2] > sol:
                self.delete(g[0])
                self.gouttes.remove(g)
            else:
                self.coords(g[0], round(g[1] + decalage), round(g[2]))
        self.tag_raise(self.survivante)
        self.tag_raise(self.eclair)
        self.after(40, self.bouger)


# ---------------------------------------------------------------- icônes des boutons de thème (dessinées, lissées)
_icones = {}


def icone_theme(nom, taille, fond):
    """« aucun » : cercle barré ; « halloween » : citrouille ; « noel » : sapin avec son étoile ; « neige » : flocon ;
    « sang » : goutte ; « neige_non » / « sang_non » : le même, pâli, sous un panneau d'interdiction rouge."""
    cle = (nom, taille, fond)
    if cle in _icones:
        return _icones[cle]
    s = taille
    couvre = lambda d: min(max(.5 - d, 0), 1)                   # noqa: E731

    def ellipse(px, py, cx, cy, rx, ry):
        return (((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2) ** .5 * min(rx, ry) - min(rx, ry)

    def triangle(px, py, haut, bas, demi):                      # triangle isocèle pointe en haut (distance approchée)
        if py < haut or py > bas:
            return max(haut - py, py - bas)
        largeur = demi * (py - haut) / (bas - haut)
        return abs(px - s / 2) - largeur

    def segment(px, py, ax, ay, bx, by):
        vx, vy = bx - ax, by - ay
        k = max(0, min(1, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)))
        return ((px - ax - k * vx) ** 2 + (py - ay - k * vy) ** 2) ** .5

    def flocon(px, py):                                         # 6 branches, chacune avec un petit « V »
        d = 9
        for k in range(6):
            a = k * math.pi / 3
            ex, ey = s / 2 + math.cos(a) * s * .38, s / 2 + math.sin(a) * s * .38
            d = min(d, segment(px, py, s / 2, s / 2, ex, ey))
            mx, my = s / 2 + math.cos(a) * s * .24, s / 2 + math.sin(a) * s * .24
            for b in (a + .7, a - .7):
                d = min(d, segment(px, py, mx, my, mx + math.cos(b) * s * .11, my + math.sin(b) * s * .11))
        return d - s * .035

    img = tk.PhotoImage(width=s, height=s)
    lignes = []
    for y in range(s):
        ligne = []
        for x in range(s):
            px, py = x + .5, y + .5
            c = fond
            if nom == "aucun":
                d = abs(((px - s / 2) ** 2 + (py - s / 2) ** 2) ** .5 - s * .36) - s * .045
                barre = abs((px - py) / 1.414) - s * .045 if abs(px - s / 2) < s * .3 else 9
                c = melange(fond, C["doux"], max(couvre(d), couvre(barre)))
            elif nom == "halloween":
                corps = min(ellipse(px, py, s * .5, s * .6, s * .2, s * .3), ellipse(px, py, s * .32, s * .6, s * .2, s * .27),
                            ellipse(px, py, s * .68, s * .6, s * .2, s * .27))
                c = melange(c, "#ff7a1a", couvre(corps))
                c = melange(c, melange("#ff7a1a", "#000000", .35),
                            couvre(abs(px - s * .41) - s * .015) * couvre(corps + 1) * .8)
                c = melange(c, melange("#ff7a1a", "#000000", .35),
                            couvre(abs(px - s * .59) - s * .015) * couvre(corps + 1) * .8)
                tige = max(abs(px - s * .52) - s * .05, abs(py - s * .24) - s * .09)
                c = melange(c, "#5fae3e", couvre(tige))
            elif nom == "palette":                              # palette de peintre (bouton de la barre repliée)
                corps = ellipse(px, py, s * .5, s * .52, s * .4, s * .33)
                trou = ((px - s * .64) ** 2 + (py - s * .66) ** 2) ** .5 - s * .08
                c = melange(c, C["doux"], couvre(max(corps, -trou)))
                for bx, by, couleur in ((.3, .44, "#ff4d4d"), (.45, .3, "#ffd43b"), (.62, .36, "#3dd68c"),
                                        (.34, .64, "#5aa9ff")):
                    c = melange(c, couleur, couvre(((px - s * bx) ** 2 + (py - s * by) ** 2) ** .5 - s * .065))
            elif nom.startswith(("neige", "sang")):
                barre_ = nom.endswith("_non")
                if nom.startswith("neige"):
                    c = melange(c, "#e4eef8", couvre(flocon(px, py)) * (.55 if barre_ else 1))
                else:
                    gl, gh = s * .6, s * .9
                    a, rgb = goutte_pixel(px - (s - gl) / 2, py - s * .04, gl, gh)
                    c = melange(c, "#%02x%02x%02x" % rgb, a * (.55 if barre_ else 1))
                if barre_:                                      # panneau d'interdiction
                    rond = abs(((px - s / 2) ** 2 + (py - s / 2) ** 2) ** .5 - s * .42) - s * .05
                    trait = abs((px - py) / 1.414) - s * .05 if abs(px - s / 2) < s * .32 else 9
                    c = melange(c, "#ff4f57", max(couvre(rond), couvre(trait)))
            else:
                sapin = min(triangle(px, py, s * .12, s * .5, s * .26), triangle(px, py, s * .3, s * .7, s * .34),
                            triangle(px, py, s * .48, s * .86, s * .42))
                c = melange(c, "#2fa86b", couvre(sapin))
                tronc = max(abs(px - s * .5) - s * .06, abs(py - s * .92) - s * .06)
                c = melange(c, "#8a5a32", couvre(tronc))
                etoile = ((px - s * .5) ** 2 + (py - s * .12) ** 2) ** .5 - s * .08
                c = melange(c, "#ffd43b", couvre(etoile))
                for bx, by, couleur in ((.42, .45, "#ff4d4d"), (.6, .62, "#5aa9ff"), (.4, .76, "#ffd43b")):
                    c = melange(c, couleur, couvre(((px - s * bx) ** 2 + (py - s * by) ** 2) ** .5 - s * .045))
            ligne.append(c)
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _icones[cle] = img
    return img
