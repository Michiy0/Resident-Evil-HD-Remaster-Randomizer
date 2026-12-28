"""Petite boîte à outils de widgets dessinés (tk pur, sans dépendance) : cartes, boutons, interrupteurs, segments,
pastilles, zone défilante, bulles et dialogue. Chaque widget garde son état dans une variable Tk : changer de langue
refait les pages sans rien perdre."""
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from tkinter import ttk

from .theme import C, TONS, icone, melange, police_icone

# ---------------------------------------------------------------- images lissées (calculées une fois, en cache)
_images = {}


def _capsule(largeur, hauteur, fond, couleur, bouton=None, rond=None):
    """Capsule lissée (distance signée, 1 calcul par pixel), avec un rond éventuel (x du centre)."""
    cle = (largeur, hauteur, fond, couleur, bouton, rond)
    if cle in _images:
        return _images[cle]
    r = hauteur / 2
    img = tk.PhotoImage(width=largeur, height=hauteur)
    lignes = []
    for y in range(hauteur):
        ligne = []
        for x in range(largeur):
            px, py = x + .5, y + .5
            cx = min(max(px, r), largeur - r)
            d = ((px - cx) ** 2 + (py - r) ** 2) ** .5 - (r - .5)
            a = min(max(.5 - d, 0), 1)
            c = melange(fond, couleur, a)
            if rond is not None:
                d2 = ((px - rond) ** 2 + (py - r) ** 2) ** .5 - (r - 3.5)
                b = min(max(.5 - d2, 0), 1)
                c = melange(c, bouton, b)
            ligne.append(c)
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _images[cle] = img
    return img


def badge(taille, fond_parent, fond, trait=None):
    """Carré arrondi lissé (badge d'étape), avec une coche lissée si trait est donné. Distance signée, un calcul
    par pixel, mis en cache : bords nets sans crénelage, contrairement au caractère « ✓ » d'une police."""
    cle = ("badge", taille, fond_parent, fond, trait)
    if cle in _images:
        return _images[cle]
    s = taille / 26                                   # dessin prévu pour 26 px, mis à l'échelle
    demi, r = taille / 2, 6 * s
    points = [(7.5 * s, 13.5 * s), (11.5 * s, 17.5 * s), (19 * s, 9 * s)]
    epaisseur = 2.6 * s

    def segment(px, py, a, b):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        h = min(max(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0), 1)
        return ((px - ax - h * dx) ** 2 + (py - ay - h * dy) ** 2) ** .5

    img = tk.PhotoImage(width=taille, height=taille)
    lignes = []
    for y in range(taille):
        ligne = []
        for x in range(taille):
            px, py = x + .5, y + .5
            qx, qy = abs(px - demi) - (demi - r), abs(py - demi) - (demi - r)
            d = (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** .5 + min(max(qx, qy), 0) - r + .5
            c = melange(fond_parent, fond, min(max(.5 - d, 0), 1))
            if trait:
                dc = min(segment(px, py, points[0], points[1]), segment(px, py, points[1], points[2])) - epaisseur / 2
                c = melange(c, trait, min(max(.5 - dc, 0), 1))
            ligne.append(c)
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _images[cle] = img
    return img


def _alpha_png(chemin):
    """Canal alpha d'un PNG (8 bits, RGBA ou gris + alpha, non entrelacé), décodé en Python pur (zlib seulement) :
    (largeur, hauteur, bytes). None pour un autre format."""
    import struct
    import zlib
    d = Path(chemin).read_bytes()
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, idat, entete = 8, [], None
    while pos < len(d):
        longueur, genre = struct.unpack_from(">I4s", d, pos)
        bloc = d[pos + 8:pos + 8 + longueur]
        if genre == b"IHDR":
            entete = struct.unpack(">IIBBBBB", bloc)
        elif genre == b"IDAT":
            idat.append(bloc)
        elif genre == b"IEND":
            break
        pos += 12 + longueur
    largeur, hauteur, profondeur, type_couleur, _, _, entrelace = entete
    canaux = {6: 4, 4: 2}.get(type_couleur)
    if profondeur != 8 or not canaux or entrelace:
        return None
    brut, pas = zlib.decompress(b"".join(idat)), largeur * canaux
    lignes, avant = [], bytearray(pas)
    for y in range(hauteur):                       # les 5 filtres de ligne du PNG
        filtre, ligne = brut[y * (pas + 1)], bytearray(brut[y * (pas + 1) + 1:(y + 1) * (pas + 1)])
        for i in range(pas):
            a = ligne[i - canaux] if i >= canaux else 0
            b, c = avant[i], avant[i - canaux] if i >= canaux else 0
            if filtre == 1:
                ligne[i] = (ligne[i] + a) & 255
            elif filtre == 2:
                ligne[i] = (ligne[i] + b) & 255
            elif filtre == 3:
                ligne[i] = (ligne[i] + (a + b) // 2) & 255
            elif filtre == 4:
                p_ = a + b - c
                pa, pb, pc = abs(p_ - a), abs(p_ - b), abs(p_ - c)
                ligne[i] = (ligne[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        lignes.append(ligne[canaux - 1::canaux])  # l'alpha est le dernier canal
        avant = ligne
    return largeur, hauteur, b"".join(lignes)


def logo_steam_officiel(taille, fond, couleur):
    """Le vrai logo de Steam : steam_tray_mono.png (48 px, blanc sur transparent), livré par Steam lui-même dans
    son dossier public/. Lu sur l'installation de Steam du joueur (jamais copié dans l'appli), sans les marges,
    réduit proprement (chaque pixel = moyenne pondérée de la surface qu'il couvre) et teinté de la couleur des
    icônes. Tout en Python pur (pas de Pillow, absent de l'exe). None si Steam est absent : on dessine alors notre
    version."""
    cle = ("steam_officiel", taille, fond, couleur)
    if cle in _images:
        return _images[cle]
    try:
        import steam_raccourci
        chemin = next((r / "public" / "steam_tray_mono.png" for r in steam_raccourci.racines_steam()
                       if (r / "public" / "steam_tray_mono.png").is_file()), None)
        png = _alpha_png(chemin) if chemin else None
        if png is None:
            return None
        l, h, alpha = png
        pleins = [(x, y) for y in range(h) for x in range(l) if alpha[y * l + x]]
        x0, x1 = min(x for x, _ in pleins), max(x for x, _ in pleins) + 1
        y0, y1 = min(y for _, y in pleins), max(y for _, y in pleins) + 1
        cote = max(x1 - x0, y1 - y0)                     # carré autour du logo (sans les marges)
        x0, y0 = x0 - (cote - (x1 - x0)) / 2, y0 - (cote - (y1 - y0)) / 2

        def poids(debut, fin):                           # part de chaque pixel source dans [debut, fin[
            return [(k, min(fin, k + 1) - max(debut, k)) for k in range(int(debut), int(-(-fin // 1)))
                    if min(fin, k + 1) > max(debut, k)]
        echelle = cote / taille
        img = tk.PhotoImage(width=taille, height=taille)
        lignes = []
        for y in range(taille):
            py = poids(y0 + y * echelle, y0 + (y + 1) * echelle)
            rangee = []
            for x in range(taille):
                px = poids(x0 + x * echelle, x0 + (x + 1) * echelle)
                total = sum(wy * wx * (alpha[sy * l + sx] if 0 <= sx < l and 0 <= sy < h else 0)
                            for sy, wy in py for sx, wx in px)
                rangee.append(melange(fond, couleur, total / (echelle * echelle) / 255))
            lignes.append("{" + " ".join(rangee) + "}")
        img.put(" ".join(lignes))
    except Exception:
        return None
    _images[cle] = img
    return img


def logo_steam(taille, fond, couleur):
    """Icône dans l'esprit du logo Steam, dessinée et lissée (distance signée, mise en cache) : un disque plein, et
    découpés dedans un anneau en haut à droite relié par une tige à un petit rond en bas à gauche."""
    cle = ("steam", taille, fond, couleur)
    if cle in _images:
        return _images[cle]
    s = taille / 20                                     # dessin prévu pour 20 px
    c, r = taille / 2, 9.4 * s
    anneau, r_ext, r_int = (12.9 * s, 7.0 * s), 4.4 * s, 2.3 * s     # grand anneau (centre plein)
    point, p_ext, p_int = (6.0 * s, 13.7 * s), 3.0 * s, 1.6 * s      # petit anneau (centre plein)
    epaisseur = 2.6 * s                                                # tige entre les deux

    def segment(px, py, a, b):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        h = min(max(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0), 1)
        return ((px - ax - h * dx) ** 2 + (py - ay - h * dy) ** 2) ** .5

    couvre = lambda d: min(max(.5 - d, 0), 1)          # noqa: E731
    img = tk.PhotoImage(width=taille, height=taille)
    lignes = []
    for y in range(taille):
        ligne = []
        for x in range(taille):
            px, py = x + .5, y + .5
            disque = couvre(((px - c) ** 2 + (py - c) ** 2) ** .5 - r)
            da = ((px - anneau[0]) ** 2 + (py - anneau[1]) ** 2) ** .5
            dp = ((px - point[0]) ** 2 + (py - point[1]) ** 2) ** .5
            centres = max(couvre(da - r_int), couvre(dp - p_int))           # les centres restent pleins
            trou = max(couvre(da - r_ext), couvre(dp - p_ext),
                       couvre(segment(px, py, point, anneau) - epaisseur / 2)) * (1 - centres)
            ligne.append(melange(fond, couleur, disque * (1 - trou)))
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _images[cle] = img
    return img


def image_de(taille, fond, couleur):
    """Dé dessiné au trait (face à cinq points), lissé, dans le style des icônes Fluent ; mis en cache."""
    cle = ("de", taille, fond, couleur)
    if cle in _images:
        return _images[cle]
    s = taille
    demi, cote = s / 2, s * 0.44                        # demi-côté du carré (centré)
    r, trait, rayon = s * 0.2, max(1.3, s * 0.085), s * 0.075
    points = [(s * x, s * y) for x, y in ((.33, .33), (.67, .33), (.5, .5), (.33, .67), (.67, .67))]
    img = tk.PhotoImage(width=s, height=s)
    lignes = []
    for y in range(s):
        ligne = []
        for x in range(s):
            px, py = x + .5, y + .5
            qx, qy = abs(px - demi) - (cote - r), abs(py - demi) - (cote - r)
            d = (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** .5 + min(max(qx, qy), 0) - r     # bord du carré arrondi
            contour = min(max(trait / 2 + .5 - abs(d), 0), 1)
            point = max(min(max(rayon + .5 - ((px - a) ** 2 + (py - b) ** 2) ** .5, 0), 1) for a, b in points)
            ligne.append(melange(fond, couleur, max(contour, point)))
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _images[cle] = img
    return img


class EtiquetteIcone(tk.Label):
    """Étiquette d'icône : un caractère de la police d'icônes, ou un dessin (theme.DESSINS) redessiné à chaque
    changement de couleur (survol, page choisie, bouton grisé)."""

    def __init__(self, parent, P, nom, taille, **options):
        self._P, self._taille, self._nom = P, taille, None
        super().__init__(parent, borderwidth=0, padx=0, pady=0, **options)
        self.icone(nom)

    def icone(self, nom):
        from .theme import DESSINS
        self._nom = nom
        if nom in DESSINS:
            self._dessiner()
        else:
            super().configure(image="", text=icone(self._P, nom), font=police_icone(self._P, nom, self._taille))

    def _dessiner(self):
        pixels = round(self._taille * float(self.tk.call("tk", "scaling")) * 1.05)
        en_hex = lambda c: "#%02x%02x%02x" % tuple(v // 257 for v in self.winfo_rgb(c))   # noqa: E731 (noms Tk)
        super().configure(image=image_de(pixels, en_hex(self["bg"]), en_hex(self["fg"])), text="")

    def configure(self, cnf=None, **options):
        resultat = super().configure(cnf, **options)
        from .theme import DESSINS
        if self._nom in DESSINS and ({"fg", "bg", "foreground", "background"} & set(options or {})):
            self._dessiner()
        return resultat

    config = configure


def case_icone(parent, P, nom, taille, largeur, hauteur, **options):
    """Icône dans une case de taille fixe (les lignes gardent la même hauteur quelle que soit l'icône).
    Renvoie (case à placer, étiquette)."""
    case = tk.Frame(parent, width=largeur, height=hauteur, bg=options.get("bg", parent["bg"]))
    case.pack_propagate(False)
    etiquette = EtiquetteIcone(case, P, nom, taille, **options)
    etiquette.place(relx=0, rely=0, relwidth=1, relheight=1)
    return case, etiquette


def image_case(taille, fond, etat):
    """Case à cocher dessinée et lissée (Jojo, 12/12/2026 : les ☑ / ☐ de la police étaient laids).
    etat : « coche » (carré rouge plein, coche blanche), « vide » (contour gris arrondi), « gris » (indisponible)."""
    cle = ("case", taille, fond, etat)
    if cle in _images:
        return _images[cle]
    s, demi = taille, taille / 2
    r, trait = s * 0.22, max(1.2, s * 0.08)
    points = [(s * .27, s * .52), (s * .43, s * .68), (s * .74, s * .34)]
    plein = {"coche": C["accent"], "vide": None, "gris": None}[etat]
    contour = {"coche": C["accent"], "vide": C["doux"], "gris": C["grise"]}[etat]

    def segment(px, py, a, b):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        h = min(max(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0), 1)
        return ((px - ax - h * dx) ** 2 + (py - ay - h * dy) ** 2) ** .5
    img = tk.PhotoImage(width=s, height=s)
    lignes = []
    for y in range(s):
        ligne = []
        for x in range(s):
            px, py = x + .5, y + .5
            qx, qy = abs(px - demi) - (demi - .5 - r), abs(py - demi) - (demi - .5 - r)
            d = (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** .5 + min(max(qx, qy), 0) - r
            if plein:
                c = melange(fond, plein, min(max(.5 - d, 0), 1))
                dc = min(segment(px, py, points[0], points[1]), segment(px, py, points[1], points[2])) - s * .075
                c = melange(c, "#ffffff", min(max(.5 - dc, 0), 1))
            else:
                c = melange(fond, contour, min(max(trait / 2 + .5 - abs(d + trait / 2), 0), 1))
            ligne.append(c)
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _images[cle] = img
    return img


def image_rond(taille, fond, couleur, plein):
    """Rond de choix dessiné et lissé (Jojo, 22/12/2026 : les ◉ / ○ de la police étaient crénelés et mal remplis) :
    disque entièrement plein (choisi) ou simple cercle."""
    cle = ("rond", taille, fond, couleur, plein)
    if cle in _images:
        return _images[cle]
    demi, trait = taille / 2, max(1.2, taille * 0.09)
    img = tk.PhotoImage(width=taille, height=taille)
    lignes = []
    for y in range(taille):
        ligne = []
        for x in range(taille):
            d = ((x + .5 - demi) ** 2 + (y + .5 - demi) ** 2) ** .5 - (demi - .5)       # < 0 : dans le disque
            dessin = d if plein else abs(d + trait / 2) - trait / 2
            ligne.append(melange(fond, couleur, min(max(.5 - dessin, 0), 1)))
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _images[cle] = img
    return img


# ---------------------------------------------------------------- conteneurs
class Carte(tk.Frame):
    """Carte : fond « panneau », fin contour, titre et sous-titre facultatifs ; le contenu va dans .corps.
    bandeau : titre plus grand sur une bande plus claire, toute la largeur (onglets de Générer ; Jojo, 22/12/2026)."""

    def __init__(self, parent, P, titre=None, sous=None, ton=None, padding=18, contour_ton=True, bandeau=False):
        bord = TONS.get(ton, C["bord"]) if ton and contour_ton else C["bord"]   # contour_ton : bord coloré ou non
        super().__init__(parent, bg=C["panneau"], highlightthickness=1, highlightbackground=bord,
                         highlightcolor=bord)
        couleur = TONS.get(ton, C["texte"]) if ton else C["texte"]
        if titre and bandeau:
            tk.Label(self, text=titre, bg=C["carte"], fg=couleur, font=P(14, "bold", titre=True), anchor="w",
                     padx=18, pady=11).pack(fill="x")
            tk.Frame(self, bg=C["bord"], height=1).pack(fill="x")
        elif titre:
            tk.Label(self, text=titre, bg=C["panneau"], fg=couleur,
                     font=P(12, "bold", titre=True), anchor="w").pack(fill="x", padx=18, pady=(16, 0))
        if sous:
            Texte(self, P, sous, fg=C["discret"], bg=C["panneau"]).pack(fill="x", padx=18, pady=(2, 0))
        self.corps = tk.Frame(self, bg=C["panneau"])
        haut = (10 if padding else 4) + (4 if bandeau else 0) if titre else padding
        self.corps.pack(fill="both", expand=True, padx=padding, pady=(haut, padding))


class Texte(tk.Label):
    """Texte qui passe à la ligne selon la largeur disponible (plus de wraplength fixe à régler à la main).
    À placer avec fill="x" (ou sticky "we") : il ne demande aucune largeur (width=1). Sinon sa demande suivait la
    largeur qu'on venait de lui donner, et deux colonnes se renvoyaient un pixel sans fin (Crédits en portugais, 22/12/2026)."""

    def __init__(self, parent, P, texte, taille=10, fg=None, bg=None, gras=False, **kw):
        kw.setdefault("justify", "left")
        kw.setdefault("anchor", "w")
        kw.setdefault("width", 1)
        super().__init__(parent, text=texte, bg=bg or parent["bg"], fg=fg or C["doux"],
                         font=P(taille, "bold") if gras else P(taille), **kw)
        self.bind("<Configure>", lambda e: self.configure(wraplength=max(e.width - 4, 60)))


class Flux(tk.Frame):
    """Range ses enfants à la suite, en passant à la ligne quand la largeur manque (ancres, boutons, puces)."""

    def __init__(self, parent, ecart=6):
        super().__init__(parent, bg=parent["bg"], height=1)
        self.ecart = ecart
        self.bind("<Configure>", self._placer)

    def placer(self):
        self.after_idle(self._placer)

    def _placer(self, _=None):
        largeur = self.winfo_width()
        if largeur <= 1:
            return
        x = y = h = 0
        for w in self.winfo_children():
            lw, lh = w.winfo_reqwidth(), w.winfo_reqheight()
            if x and x + lw > largeur:
                x, y, h = 0, y + h + self.ecart, 0
            w.place(x=x, y=y)
            x, h = x + lw + getattr(self, "ecart_x", self.ecart), max(h, lh)
        if int(self["height"]) != y + h:
            self.configure(height=y + h)


class Defilable(tk.Frame):
    """Zone qui défile verticalement ; la barre n'apparaît que si elle sert. Contenu dans .interieur.
    La barre est posée dans la marge à droite de la page (32 px), HORS de la zone : elle ne change jamais la largeur du
    contenu. Avant (Jojo, 22/12/2026, en russe), elle la rétrécissait : les textes changeaient de hauteur, la barre
    n'était plus utile, disparaissait, et ainsi de suite sans fin : clignotement violent, puis appli figée."""

    def __init__(self, parent, bg=None):
        bg = bg or parent["bg"]
        super().__init__(parent, bg=bg)
        self.toile = tk.Canvas(self, bg=bg, highlightthickness=0, borderwidth=0, yscrollincrement=20)
        self.barre = ttk.Scrollbar(self.winfo_toplevel(), orient="vertical", style="Fin.Vertical.TScrollbar",
                                   command=self.toile.yview)
        self.barre_visible = False
        self.bind("<Destroy>", lambda e: e.widget is self and self.barre.destroy())
        self.interieur = tk.Frame(self.toile, bg=bg)
        fenetre = self.toile.create_window(0, 0, window=self.interieur, anchor="nw")
        self.toile.configure(yscrollcommand=self._barre)
        self.toile.pack(side="left", fill="both", expand=True)
        self.interieur.bind("<Configure>", lambda _: self.toile.configure(scrollregion=self.toile.bbox("all")))
        self.toile.bind("<Configure>", lambda e: self.toile.itemconfigure(fenetre, width=e.width))

    def _barre(self, debut, fin):
        self.barre.set(debut, fin)
        for f in getattr(self, "au_defilement", ()):    # ex. : raccourci de la section visible (Générer)
            f()
        utile = float(debut) > 0 or float(fin) < 1
        if utile != self.barre_visible:
            self.barre_visible = utile
            if utile:
                self.barre.place(in_=self, relx=1, x=8, y=0, relheight=1, anchor="nw")
                self.barre.lift()
            else:
                self.barre.place_forget()

    def defiler(self, pas):
        if self.toile.yview() != (0.0, 1.0):
            self.toile.yview_scroll(pas, "units")

    def voir(self, widget):
        """Fait défiler jusqu'au widget (ancres de sections)."""
        self.update_idletasks()
        y = widget.winfo_rooty() - self.interieur.winfo_rooty()
        hauteur = max(self.interieur.winfo_height(), 1)
        self.toile.yview_moveto(max(0, y - 8) / hauteur)

    def montrer(self, haut, bas):
        """Glisse vers le bas juste assez pour voir tout « bas » (une liste qui vient de s'ouvrir), sans jamais faire
        sortir « haut » (la ligne cliquée) par le haut (Jojo, 22/12/2026). Rien si tout est déjà visible."""
        def aller(etape):
            if not (self.winfo_exists() and haut.winfo_exists() and bas.winfo_exists()):
                return
            self.update_idletasks()
            if not bas.winfo_ismapped():                    # liste pas encore dessinée : on attend un peu
                if etape:
                    self.after(20, aller, etape - 1)
                return
            base, pas = self.interieur.winfo_rooty(), 20                       # 20 = yscrollincrement
            fin = bas.winfo_rooty() + bas.winfo_height() - base + 14
            # en crans entiers : au-dessus pour voir la fin, en dessous pour garder la ligne
            but = min(-(-(fin - self.toile.winfo_height()) // pas), (haut.winfo_rooty() - base - 4) // pas)
            ici = int(self.toile.canvasy(0)) // pas
            if etape and but > ici:
                self.toile.yview_scroll(min(but - ici, 2), "units")
                if int(self.toile.canvasy(0)) // pas > ici:                    # pas encore tout en bas
                    self.after(12, aller, etape - 1)
        self.after(40, aller, 60)               # le temps que la liste prenne sa place


# ---------------------------------------------------------------- boutons
class Bouton(tk.Frame):
    """Bouton plat (icône facultative) : primaire (rouge), secondaire, fantome (sans fond), danger ou ambre.
    .actif(False) le grise, .texte() change son libellé."""
    @staticmethod
    def genres():                                   # lues à chaque fois : suivent le thème de saison choisi
        return {"primaire": (C["accent"], C["accent_survol"], "#ffffff"),
                "secondaire": (C["carte"], C["survol"], C["texte"]),
                "fantome": (None, C["carte"], C["doux"]),
                "danger": (C["carte"], C["danger_fond"], C["danger"]),
                "ambre": (C["ambre"], "#ffc75e", "#1a1206")}

    def __init__(self, parent, P, texte, commande, genre="secondaire", icone_=None, grand=False, centre=False):
        self.P, self.commande, self.genre, self._actif = P, commande, genre, True
        self.fond_parent = parent["bg"]
        super().__init__(parent, cursor="hand2", takefocus=1, padx=20 if grand else 13, pady=9 if grand else 5)
        self.parties = []
        self.parties_fond = []
        # centre=True : icône et texte centrés quand le bouton est plus large qu'eux (pack fill="x"), comme le
        # bouton « Mettre à jour » de la barre latérale (Jojo, 19/12/2026 : il était calé à gauche)
        boite = self
        if centre:
            boite = tk.Frame(self, cursor="hand2")
            boite.pack(anchor="center")
            self.parties_fond.append(boite)
        if icone_:
            taille = 11 if grand else 10
            hauteur = tkfont.Font(font=P(taille, "bold")).metrics("linespace")
            self.case_ic, self.ic = case_icone(boite, P, icone_, taille, hauteur + 4, hauteur)
            self.case_ic.pack(side="left", padx=(0, 8) if texte else 0)
            self.parties.append(self.ic)
            self.parties_fond.append(self.case_ic)
        self.lib = tk.Label(boite, font=P(11 if grand else 10, "bold"))
        self.parties.append(self.lib)
        self.texte(texte)
        for w in [self] + self.parties + self.parties_fond:
            w.bind("<Enter>", lambda _: self._peindre(True))
            w.bind("<Leave>", lambda _: self._peindre(False))
            w.bind("<ButtonRelease-1>", self._clic)
        self.bind("<Return>", self._clic)
        self.bind("<space>", self._clic)
        self._peindre(False)

    def texte(self, texte):
        """Libellé (vide : bouton icône seule)."""
        self.lib.configure(text=texte)
        if texte and not self.lib.winfo_manager():
            self.lib.pack(side="left")
            if hasattr(self, "ic"):
                self.case_ic.pack_configure(padx=(0, 8))
        elif not texte and self.lib.winfo_manager():
            self.lib.pack_forget()
            if hasattr(self, "ic"):
                self.case_ic.pack_configure(padx=0)

    def _peindre(self, survol):
        fond, survol_c, fg = self.genres()[self.genre]
        if not self._actif:
            fond, fg = (C["carte"] if fond else None), C["grise"]
        elif survol:
            fond = survol_c
        b = fond or self.fond_parent
        self.configure(bg=b)
        for w in getattr(self, "parties_fond", []):
            w.configure(bg=b)
        for w in self.parties:
            w.configure(bg=b, fg=fg, cursor="hand2" if self._actif else "arrow")

    def _clic(self, _=None):
        if self._actif and self.commande:
            self.commande()

    def actif(self, oui=True):
        self._actif = bool(oui)
        self.configure(cursor="hand2" if oui else "arrow")
        self._peindre(False)

    def genre_(self, genre):
        self.genre = genre
        self._peindre(False)


class Interrupteur(tk.Label):
    """Interrupteur (glissière) lissé, lié à une BooleanVar."""
    L, H = 40, 22

    def __init__(self, parent, variable, actif=True, commande=None):
        super().__init__(parent, bg=parent["bg"], borderwidth=0, cursor="hand2", takefocus=1)
        self.variable, self._actif, self.commande = variable, actif, commande
        self.bind("<ButtonRelease-1>", lambda _: self.basculer())
        self.bind("<space>", lambda _: self.basculer())
        self.bind("<Return>", lambda _: self.basculer())
        self._trace = variable.trace_add("write", lambda *_: self.peindre())
        self.bind("<Destroy>", lambda _: self._oublier())
        self.peindre()

    def _oublier(self):
        try:
            self.variable.trace_remove("write", self._trace)
        except tk.TclError:
            pass

    def basculer(self):
        if self._actif:
            self.variable.set(not self.variable.get())
            if self.commande:
                self.commande()

    def actif(self, oui):
        self._actif = oui
        self.configure(cursor="hand2" if oui else "arrow")
        self.peindre()

    def peindre(self):
        oui = bool(self.variable.get()) and self._actif
        piste = C["accent"] if oui else (C["survol"] if self._actif else C["carte"])
        bouton = "#ffffff" if self._actif else C["grise"]
        x = self.L - self.H / 2 if oui else self.H / 2
        try:
            self.configure(image=_capsule(self.L, self.H, self["bg"], piste, bouton, x))
        except tk.TclError:
            pass


def _glissiere(largeur, hauteur, fond, couleur, piste, bouton, x):
    """Piste fine lissée, remplie jusqu'à x, avec son rond (x = None : pointillés, sans rond, valeur secrète)."""
    cle = ("glissiere", largeur, hauteur, fond, couleur, piste, bouton, x)
    if cle in _images:
        return _images[cle]
    r, e = hauteur / 2, 2.5                                  # rayon du rond, demi-épaisseur de la piste
    img = tk.PhotoImage(width=largeur, height=hauteur)
    lignes = []
    for y in range(hauteur):
        ligne = []
        for i in range(largeur):
            px, py = i + .5, y + .5
            cx = min(max(px, r), largeur - r)
            d = ((px - cx) ** 2 + (py - r) ** 2) ** .5 - e
            if x is None:
                ligne.append(melange(fond, couleur if i % 12 < 6 else piste, min(max(.5 - d, 0), 1)))
                continue
            c = melange(fond, couleur if px < x else piste, min(max(.5 - d, 0), 1))
            d2 = ((px - x) ** 2 + (py - r) ** 2) ** .5 - (r - .5)
            ligne.append(melange(c, bouton, min(max(.5 - d2, 0), 1)))
        lignes.append("{" + " ".join(ligne) + "}")
    img.put(" ".join(lignes))
    _images[cle] = img
    return img


class Barre(tk.Frame):
    """Barre de 0 à 100 % (pas de 5) liée à une StringVar ; grisée quand sa case (coche) est décochée.
    Souris : cliquer ou glisser ; clavier : flèches. Le dé met la variable à « hasard » : le pourcentage est tiré avec la
    seed et reste secret (« ? ») ; recliquer, ou bouger la barre, revient à un pourcentage choisi (Jojo, 23/12/2026)."""
    L, H, PAS = 150, 16, 5

    def __init__(self, parent, P, variable, coche, actif=True, bulle=""):
        super().__init__(parent, bg=parent["bg"])
        self.variable, self.coche, self._permis = variable, coche, actif
        self.piste = tk.Label(self, bg=parent["bg"], borderwidth=0, padx=0, pady=0, takefocus=1)
        self.piste.pack(side="left")
        self.valeur = tk.Label(self, bg=parent["bg"], font=P(10), width=6, anchor="e")
        self.valeur.pack(side="left")
        self.de = EtiquetteIcone(self, P, "de", 12, bg=parent["bg"], fg=C["doux"], takefocus=1)
        self.de.pack(side="left", padx=(10, 0))
        for e in ("<ButtonRelease-1>", "<space>", "<Return>"):
            self.de.bind(e, lambda _: self.au_hasard())
        Infobulle(self.de, P, bulle)
        self._avant = "50" if self.secret() else variable.get()
        for e in ("<Button-1>", "<B1-Motion>"):
            self.piste.bind(e, self._glisser)
        for touche, sens in (("Left", -1), ("Down", -1), ("Right", 1), ("Up", 1)):
            self.piste.bind(f"<{touche}>", lambda _, s=sens: self._mettre(
                (int(self._avant) if self.secret() else self.nombre()) + s * self.PAS))
        self._traces = [(v, v.trace_add("write", lambda *_: self.peindre())) for v in (variable, coche)]
        self.bind("<Destroy>", lambda _: self._oublier())
        self.peindre()

    def _oublier(self):
        for v, trace in self._traces:
            try:
                v.trace_remove("write", trace)
            except tk.TclError:
                pass
        self._traces = []

    def actif(self):
        return self._permis and bool(self.coche.get())

    def secret(self):
        return self.variable.get() == "hasard"

    def au_hasard(self):
        if self.actif():
            if self.secret():
                self.variable.set(self._avant)
            else:
                self._avant = self.variable.get()
                self.variable.set("hasard")

    def nombre(self):
        if self.secret():
            return -1
        try:
            return min(max(int(float(self.variable.get())), 0), 100)
        except ValueError:
            return 0

    def _mettre(self, n):
        n = min(max(round(n / self.PAS) * self.PAS, 0), 100)
        if self.actif() and n != self.nombre():
            self.variable.set(str(n))

    def _glisser(self, e):
        self.piste.focus_set()
        self._mettre((e.x - self.H / 2) / (self.L - self.H) * 100)

    def peindre(self):
        oui, n = self.actif(), self.nombre()
        x = None if self.secret() else self.H / 2 + (self.L - self.H) * n / 100
        try:
            self.piste.configure(cursor="hand2" if oui else "arrow", image=_glissiere(
                self.L, self.H, self["bg"], C["accent"] if oui else C["survol"], C["survol"],
                "#ffffff" if oui else C["grise"], x))
            self.valeur.configure(text="?" if self.secret() else f"{n} %", fg=C["texte"] if oui else C["grise"])
            self.de.configure(cursor="hand2" if oui else "arrow",
                              fg=C["grise"] if not oui else C["accent"] if self.secret() else C["doux"])
        except tk.TclError:
            pass


class Volume(tk.Label):
    """Petite barre de volume discrète (0 à 100) : cliquer, glisser ou flèches. La toucher rallume la musique."""
    L, H = 84, 12

    def __init__(self, parent, valeur, commande, rallumer):
        super().__init__(parent, bg=parent["bg"], borderwidth=0, padx=0, pady=4, cursor="hand2", takefocus=1)
        self.n, self.commande, self.rallumer, self._actif = valeur, commande, rallumer, False
        self.bind("<Button-1>", self._glisser)
        self.bind("<B1-Motion>", self._glisser)
        self.bind("<ButtonRelease-1>", lambda _: self.commande(self.n))
        for touche, pas in (("Left", -5), ("Down", -5), ("Right", 5), ("Up", 5)):
            self.bind(f"<{touche}>", lambda _, p=pas: self._mettre(self.n + p, True))
        self.peindre()

    def _glisser(self, e):
        self.focus_set()
        self._mettre(round((e.x - self.H / 2) / (self.L - self.H) * 100), False)

    def _mettre(self, n, garder):
        self.n = min(max(n, 0), 100)
        self.rallumer()
        self.commande(self.n, garder)                    # écrit sur le disque seulement au relâchement
        self.peindre()

    def actif(self, oui):
        self._actif = oui
        self.peindre()

    def peindre(self):
        self.configure(image=_glissiere(self.L, self.H, self["bg"], C["doux"] if self._actif else C["survol"],
                                        C["survol"], C["texte"] if self._actif else C["grise"],
                                        self.H / 2 + (self.L - self.H) * self.n / 100))


class Case(tk.Label):
    """Petite case à cocher (sous-listes : armes, clés, objets d'énigme)."""

    def __init__(self, parent, P, texte, variable, actif=True, commande=None):
        super().__init__(parent, bg=parent["bg"], font=P(10), anchor="w", cursor="hand2", padx=0, pady=1,
                         takefocus=1)
        self.P, self.variable, self.texte_, self._actif, self.commande = P, variable, texte, actif, commande
        for e in ("<ButtonRelease-1>", "<space>", "<Return>"):
            self.bind(e, lambda _: self.basculer())
        self._trace = variable.trace_add("write", lambda *_: self.peindre())
        self.bind("<Destroy>", lambda _: self._oublier())
        self.peindre()

    def _oublier(self):
        try:
            self.variable.trace_remove("write", self._trace)
        except tk.TclError:
            pass

    def basculer(self):
        if self._actif:
            self.variable.set(not self.variable.get())
            if self.commande:
                self.commande()

    def peindre(self):
        coche = self.variable.get()
        taille = round(15 * float(self.tk.call("tk", "scaling")) / 1.333)
        etat = "gris" if not self._actif else "coche" if coche else "vide"
        self.configure(image=image_case(taille, self["bg"], etat), compound="left", text=f"  {self.texte_}",
                       fg=(C["texte"] if coche else C["doux"]) if self._actif else C["grise"])


class Segment(tk.Frame):
    """Contrôle segmenté : une valeur parmi quelques-unes (StringVar)."""

    def __init__(self, parent, P, choix, variable, commande=None, petit=False):
        super().__init__(parent, bg=C["carte"], padx=3, pady=3)
        self.variable, self.commande, self.boutons = variable, commande, {}
        for valeur, texte in choix:
            b = tk.Label(self, text=texte, font=P(9 if petit else 10, "bold"), padx=12 if petit else 16,
                         pady=3 if petit else 6, cursor="hand2", bg=C["carte"], fg=C["doux"])
            b.pack(side="left", padx=1)
            b.bind("<ButtonRelease-1>", lambda _, v=valeur: self.choisir(v))
            self.boutons[valeur] = b
        self._trace = variable.trace_add("write", lambda *_: self.peindre())
        self.bind("<Destroy>", lambda _: variable.trace_remove("write", self._trace))
        self.peindre()

    def choisir(self, valeur):
        self.variable.set(valeur)
        if self.commande:
            self.commande()

    def peindre(self):
        for valeur, b in self.boutons.items():
            choisi = valeur == self.variable.get()
            b.configure(bg=C["survol"] if choisi else C["carte"], fg=C["texte"] if choisi else C["doux"])


class Pastille(tk.Frame):
    """Pastille d'état : point coloré + texte (ok, alerte, danger, neutre)."""

    def __init__(self, parent, P, texte="", ton="neutre"):
        super().__init__(parent, bg=parent["bg"])
        self.point = tk.Label(self, text="●", font=P(9), bg=parent["bg"])
        self.point.pack(side="left")
        self.texte_ = tk.Label(self, font=P(10, "bold"), bg=parent["bg"], fg=C["texte"])
        self.texte_.pack(side="left", padx=(6, 0))
        self.regler(texte, ton)

    def regler(self, texte, ton="neutre"):
        self.point.configure(fg={"neutre": C["discret"], "chargement": C["doux"]}.get(ton) or TONS.get(ton,
                                                                                                         C["discret"]))
        self.texte_.configure(text=texte)


class Infobulle:
    """Bulle d'aide posée DANS la fenêtre (pas de fenêtre à part : gamescope du Steam Deck n'aime pas)."""

    def __init__(self, widget, P, texte, cote="dessous"):
        self.widget, self.P, self.texte, self.bulle, self.cote = widget, P, texte, None, cote
        widget.bind("<Enter>", self.montrer, add="+")
        # bouton retiré ou refait sous la souris (thème, effet, langue, page) : pas de « Leave », la bulle restait affichée
        for evenement in ("<Leave>", "<Unmap>", "<Destroy>"):
            widget.bind(evenement, self.cacher, add="+")

    _ouverte = None                                 # une seule bulle à la fois dans toute l'appli

    def montrer(self, _=None):
        if self.bulle or not self.texte:
            return
        if Infobulle._ouverte:
            Infobulle._ouverte.cacher()
        Infobulle._ouverte = self
        f = self.widget.winfo_toplevel()
        self.bulle = tk.Label(f, text=self.texte, bg=C["survol"], fg=C["texte"], padx=10, pady=6, font=self.P(9),
                              justify="left", wraplength=360)
        self.bulle.update_idletasks()
        wx, wy = self.widget.winfo_rootx() - f.winfo_rootx(), self.widget.winfo_rooty() - f.winfo_rooty()
        if self.cote == "droite":
            x, y = wx + self.widget.winfo_width() + 8, wy + (self.widget.winfo_height() - self.bulle.winfo_reqheight()) // 2
        else:
            x = min(max(4, wx), f.winfo_width() - self.bulle.winfo_reqwidth() - 4)
            y = wy + self.widget.winfo_height() + 6
            if y + self.bulle.winfo_reqheight() > f.winfo_height() - 4:     # pas de place dessous : au-dessus
                y = wy - self.bulle.winfo_reqheight() - 6
        self.bulle.place(x=x, y=y)

    def cacher(self, _=None):
        bulle, self.bulle = self.bulle, None
        if Infobulle._ouverte is self:
            Infobulle._ouverte = None
        if bulle:
            try:
                bulle.destroy()
            except tk.TclError:                     # l'appli se ferme
                pass


def journal(parent, P, hauteur=6):
    """Zone de texte en lecture seule (journaux), avec sa barre fine."""
    cadre = tk.Frame(parent, bg=C["panneau"])
    t = tk.Text(cadre, height=hauteur, width=1, wrap="word", state="disabled", font=(P.mono, 9),
                bg=C["panneau"], fg=C["doux"], relief="flat", borderwidth=0, padx=4, pady=4,
                highlightthickness=0, selectbackground=C["accent"], insertbackground=C["texte"])
    barre = ttk.Scrollbar(cadre, orient="vertical", style="Fin.Vertical.TScrollbar", command=t.yview)
    t.configure(yscrollcommand=barre.set)
    barre.pack(side="right", fill="y")
    t.pack(side="left", fill="both", expand=True)
    for ton, couleur in TONS.items():
        t.tag_configure(ton, foreground=couleur)
    cadre.texte = t
    return cadre


def ecrire(texte_widget, ligne, ton=None, effacer=False):
    texte_widget.configure(state="normal")
    if effacer:
        texte_widget.delete("1.0", "end")
    texte_widget.insert("end", ligne + "\n", (ton,) if ton else ())
    texte_widget.see("end")
    texte_widget.configure(state="disabled")


def dialogue(app, titre, texte, oui, non=None, ton="alerte", attente=0, case=None):
    """Fenêtre de confirmation au style de l'appli (remplace messagebox). Renvoie True pour « oui ».
    attente : secondes avant de pouvoir choisir « oui », comptées sur le bouton ; case : (texte, BooleanVar) à cocher."""
    P = app.P
    choix = {"oui": False}
    f = tk.Toplevel(app, bg=C["panneau"])
    f.title(titre)
    f.resizable(False, False)
    f.transient(app)
    cadre = tk.Frame(f, bg=C["panneau"], padx=26, pady=22)
    cadre.pack(fill="both", expand=True)
    tk.Label(cadre, text=icone(P, "alerte"), font=P.icone(22), fg=TONS.get(ton, C["ambre"]),
             bg=C["panneau"]).grid(row=0, column=0, rowspan=2, sticky="n", padx=(0, 18))
    tk.Label(cadre, text=titre, font=P(13, "bold", titre=True), fg=C["texte"], bg=C["panneau"]).grid(
        row=0, column=1, sticky="w")
    tk.Label(cadre, text=texte, font=P(10), fg=C["doux"], bg=C["panneau"], wraplength=440, justify="left").grid(
        row=1, column=1, sticky="w", pady=(6, 18))
    if case:
        Case(cadre, P, *case).grid(row=2, column=1, sticky="w", pady=(0, 18))
    boutons = tk.Frame(cadre, bg=C["panneau"])
    boutons.grid(row=3, column=0, columnspan=2, sticky="e")

    def fermer(valeur):
        choix["oui"] = valeur
        f.destroy()
    if non:
        Bouton(boutons, P, non, lambda: fermer(False)).grid(row=0, column=0, padx=(0, 8))
    b_oui = Bouton(boutons, P, oui, lambda: fermer(True), genre="primaire", centre=True)
    b_oui.grid(row=0, column=1, sticky="ew")
    if attente:
        def compter(reste):
            if not f.winfo_exists():
                return
            b_oui.texte(f"{oui} ({reste})" if reste else oui)
            b_oui.actif(not reste)
            if reste:
                f.after(1000, compter, reste - 1)
        compter(attente)
        boutons.update_idletasks()
        boutons.columnconfigure(1, minsize=b_oui.winfo_reqwidth())      # le bouton garde sa taille à la fin du compte
    f.protocol("WM_DELETE_WINDOW", lambda: fermer(False))
    f.bind("<Escape>", lambda _: fermer(False))
    f.update_idletasks()
    x = app.winfo_rootx() + (app.winfo_width() - f.winfo_reqwidth()) // 2
    y = app.winfo_rooty() + (app.winfo_height() - f.winfo_reqheight()) // 3
    f.geometry(f"+{max(0, x)}+{max(0, y)}")
    from .theme import barre_titre_sombre
    barre_titre_sombre(f)
    f.grab_set()
    f.focus_set()
    app.wait_window(f)
    return choix["oui"]


def demander_texte(app, titre, texte, ok, annuler, defaut=""):
    """Petite fenêtre avec un champ de texte, au style de l'appli. Renvoie le texte (nettoyé) ou None."""
    P = app.P
    resultat = {"texte": None}
    f = tk.Toplevel(app, bg=C["panneau"])
    f.title(titre)
    f.resizable(False, False)
    f.transient(app)
    cadre = tk.Frame(f, bg=C["panneau"], padx=26, pady=22)
    cadre.pack(fill="both", expand=True)
    tk.Label(cadre, text=titre, font=P(13, "bold", titre=True), fg=C["texte"], bg=C["panneau"]).pack(anchor="w")
    tk.Label(cadre, text=texte, font=P(10), fg=C["doux"], bg=C["panneau"], wraplength=440, justify="left").pack(
        anchor="w", pady=(6, 12))
    valeur = tk.StringVar(f, defaut)
    champ = ttk.Entry(cadre, textvariable=valeur, font=P(11), width=40)
    champ.pack(fill="x")
    boutons = tk.Frame(cadre, bg=C["panneau"])
    boutons.pack(anchor="e", pady=(18, 0))

    def fermer(garder):
        texte_ = valeur.get().strip()
        if garder and not texte_:
            return
        resultat["texte"] = texte_ if garder else None
        f.destroy()
    Bouton(boutons, P, annuler, lambda: fermer(False)).pack(side="left", padx=(0, 8))
    Bouton(boutons, P, ok, lambda: fermer(True), genre="primaire").pack(side="left")
    f.protocol("WM_DELETE_WINDOW", lambda: fermer(False))
    f.bind("<Escape>", lambda _: fermer(False))
    f.bind("<Return>", lambda _: fermer(True))
    f.update_idletasks()
    x = app.winfo_rootx() + (app.winfo_width() - f.winfo_reqwidth()) // 2
    y = app.winfo_rooty() + (app.winfo_height() - f.winfo_reqheight()) // 3
    f.geometry(f"+{max(0, x)}+{max(0, y)}")
    from .theme import barre_titre_sombre
    barre_titre_sombre(f)
    f.grab_set()
    champ.focus_set()
    champ.select_range(0, "end")
    app.wait_window(f)
    return resultat["texte"]
