"""Mode manette de l'appli (08/12/2026, demande de Jojo, surtout pour le Steam Deck).

Dès qu'un bouton ou un stick de la manette bouge (et que l'appli a le focus), l'appli passe en mode manette : un cadre
de couleur montre l'élément choisi. Bouger la souris fait revenir au mode souris (le cadre disparaît).

  Croix / stick gauche haut-bas : élément précédent / suivant
  Croix / stick gauche gauche-droite : élément précédent / suivant (une liste déroulante ne change jamais sans A :
  Jojo, 08/12/2026, la langue changeait en passant dessus)
  A : cocher, appuyer, ouvrir une liste déroulante (puis A pour choisir)
  B : annuler / fermer une liste déroulante ou une fenêtre
  Gâchettes (LT / RT) : onglet précédent / suivant
  Boutons de tranche (LB / RB) : sous-onglet précédent / suivant (s'il y en a)
  Stick droit : faire défiler
"""
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import manette

PERIODE = 16                     # ms entre deux lectures
REPETITION_DEBUT = 0.38          # s avant qu'une direction tenue se répète
REPETITION = 0.11                # s entre deux répétitions
SEUIL_STICK = 0.55
SEUIL_GACHETTE = 0.5
ZONE_MORTE = 0.25
EPAISSEUR = 3
MARGE_TOUCHE = 56                # px au moins avant le premier onglet en mode manette (place de LT / LB)
FOND_TOUCHES = "#15171c"         # fond de la fenêtre (COULEURS["fond"] de l'appli)


def chemin_journal():
    """journal_manette.txt à côté de l'appli (dossier de l'exe, de l'AppImage ou du script)."""
    if os.environ.get("APPIMAGE"):
        dossier = Path(os.environ["APPIMAGE"]).parent
    elif getattr(sys, "frozen", False):
        dossier = Path(sys.executable).parent
    else:
        dossier = Path(__file__).resolve().parent
    return str(dossier / "journal_manette.txt")


class NavigationManette:
    def __init__(self, app, onglets, couleur, classe_defilable):
        self.app = app
        self.onglets = onglets
        self.couleur = couleur
        self.Defilable = classe_defilable
        # journal de diagnostic : Linux / Steam Deck seulement (sous Windows, XInput ne pose pas de problème et le
        # fichier encombrerait le dossier de l'exe)
        if sys.platform != "win32":
            manette.JOURNAL = chemin_journal()
            try:
                Path(manette.JOURNAL).write_text(f"Journal de la manette ({sys.platform})\n", encoding="utf-8")
            except OSError:
                manette.JOURNAL = None
        self.manette = manette.Manette()
        self.actif = False                       # mode manette (cadre visible)
        self.indications = ()                    # touches LT/RT et LB/RB montrées à côté des onglets
        self.marges = {}                         # style de carnet -> marge à gauche des onglets (centrage)
        self.images = []
        self.rembourrages = {}                   # style d'onglet : marge intérieure d'origine (fenêtre étroite)
        self.tours = 0
        self.precedent = manette.etat_vide()
        self.tenu = {}                           # direction -> (instant du prochain déclenchement)
        self.cadre = []
        self.cadre_parent = None
        self.dernier_defilement = 0.0
        self.souris = None
        if self.manette.source is None:
            return
        app.bind_all("<Motion>", self._souris, add="+")
        app.after(500, self._boucle)

    # ------------------------------------------------------------------ boucle

    def _boucle(self):
        try:
            self._lire()
        except tk.TclError:
            pass
        try:
            self.app.after(PERIODE, self._boucle)
        except tk.TclError:                      # appli fermée
            pass

    def _lire(self):
        import time
        etat = self.manette.lire()
        if etat is None:
            self.precedent = manette.etat_vide()
            return
        if not self._chemin_focus():               # l'appli n'est pas la fenêtre active : on n'agit pas
            self.precedent = etat
            self.tenu.clear()
            return
        maintenant = time.monotonic()
        # directions (croix + stick gauche) avec répétition
        directions = {
            "HAUT": etat["HAUT"] or etat["LY"] < -SEUIL_STICK,
            "BAS": etat["BAS"] or etat["LY"] > SEUIL_STICK,
            "GAUCHE": etat["GAUCHE"] or etat["LX"] < -SEUIL_STICK,
            "DROITE": etat["DROITE"] or etat["LX"] > SEUIL_STICK,
        }
        appuis = []
        for d, presse in directions.items():
            if presse and d not in self.tenu:
                self.tenu[d] = maintenant + REPETITION_DEBUT
                appuis.append(d)
            elif presse and maintenant >= self.tenu[d]:
                self.tenu[d] = maintenant + REPETITION
                appuis.append(d)
            elif not presse:
                self.tenu.pop(d, None)
        for b in ("A", "B", "LB", "RB", "START", "BACK", "X", "Y"):
            if etat[b] and not self.precedent[b]:
                appuis.append(b)
        for g in ("LT", "RT"):
            if etat[g] > SEUIL_GACHETTE >= self.precedent[g]:
                appuis.append(g)
        defilement = etat["RY"] if abs(etat["RY"]) > ZONE_MORTE else 0.0
        self.precedent = etat
        if not appuis and not defilement:
            if self.actif:
                self._placer_cadre()
                self.tours += 1
                if self.tours % 30 == 0:          # fenêtre redimensionnée, onglet changé à la souris…
                    self._placer_indications()
            return
        if not self.actif:
            self.actif = True
            self.souris = None
            focus = self._focus()
            if focus is None or focus == focus.winfo_toplevel() or not self._visible(focus):
                self._focus_premier()
                appuis = [a for a in appuis if a not in ("HAUT", "BAS", "GAUCHE", "DROITE")]
        for a in appuis:
            self._action(a)
        if defilement and maintenant - self.dernier_defilement > 0.05:
            self.dernier_defilement = maintenant
            self._defiler(1 if defilement > 0 else -1, abs(defilement))
        self._placer_cadre()
        self._placer_indications()

    def _souris(self, e):
        # le pointeur bouge vraiment (pas un simple événement de mise en page) : retour au mode souris
        position = (e.x_root, e.y_root)
        if self.souris is None:
            self.souris = position
            return
        if self.actif and (abs(position[0] - self.souris[0]) + abs(position[1] - self.souris[1])) > 8:
            self.actif = False
            self._cacher_cadre()
            self._cacher_indications()
        self.souris = position

    # ------------------------------------------------------------------ actions

    def _chemin_focus(self):
        """Nom Tk de l'élément qui a le focus ("" si l'appli n'est pas active). Passe par Tcl : la liste ouverte
        d'une liste déroulante (…popdown.f.l) n'a pas d'objet Python et ferait planter focus_get()."""
        try:
            return str(self.app.tk.call("focus"))
        except tk.TclError:
            return ""

    def _focus(self):
        chemin = self._chemin_focus()
        if not chemin:
            return None
        try:
            return self.app.nametowidget(chemin)
        except (KeyError, tk.TclError):
            return None

    def _action(self, a):
        manette.journal(f"action {a}")
        chemin = self._chemin_focus()
        if chemin and str(self.app.tk.call("winfo", "class", chemin)) == "Listbox":   # liste déroulante ouverte
            touche = {"HAUT": "<Up>", "BAS": "<Down>", "A": "<Return>", "B": "<Escape>"}.get(a)
            if touche:
                self.app.tk.call("event", "generate", chemin, touche)
            return
        w = self._focus()
        classe = w.winfo_class() if w is not None else ""
        if a in ("LT", "RT"):
            self._changer_onglet(self.onglets, -1 if a == "LT" else 1)
        elif a in ("LB", "RB"):
            sous = self._sous_onglets()
            if sous is not None:
                self._changer_onglet(sous, -1 if a == "LB" else 1)
        elif a in ("HAUT", "BAS"):
            self._deplacer(1 if a == "BAS" else -1)
        elif a in ("GAUCHE", "DROITE"):
            sens = 1 if a == "DROITE" else -1
            if classe in ("TEntry", "Entry", "TSpinbox"):
                w.event_generate("<Right>" if sens > 0 else "<Left>")
            else:
                self._deplacer(sens)
        elif a == "A" and w is not None:
            self._valider(w, classe)
        elif a == "B" and w is not None:
            w.event_generate("<Escape>")

    def _valider(self, w, classe):
        if classe == "TCombobox":
            if str(w.cget("state")) != "disabled":
                w.event_generate("<Down>")                        # ouvre la liste
        elif hasattr(w, "invoke") and classe in ("TButton", "Button", "TCheckbutton", "Checkbutton",
                                                  "TRadiobutton", "Radiobutton", "TMenubutton"):
            w.invoke()
        elif classe == "TNotebook":
            pass
        else:
            w.event_generate("<Return>")

    def _valeur_suivante(self, w, sens):
        if "disabled" in str(w.cget("state")):
            return
        valeurs = list(w.cget("values"))
        if not valeurs:
            return
        try:
            i = valeurs.index(w.get())
        except ValueError:
            i = -1 if sens > 0 else 0
        i = max(0, min(len(valeurs) - 1, i + sens))
        if w.get() != str(valeurs[i]):
            w.set(valeurs[i])
            w.event_generate("<<ComboboxSelected>>")

    def _focusable(self, w):
        return w is not None and w.winfo_class() not in ("TNotebook", "Canvas", "TFrame", "Frame", "Toplevel", "Tk")

    def _deplacer(self, sens):
        w = self._focus()
        if w is None:
            self._focus_premier()
            return
        depart, essais = w, 0
        while essais < 400:
            essais += 1
            try:
                w = w.tk_focusNext() if sens > 0 else w.tk_focusPrev()
            except (KeyError, tk.TclError):                     # widget interne de Tk sans nom Python
                return
            if w is None or w == depart:
                return
            if self._focusable(w) and self._visible(w):
                w.focus_set()
                self._montrer(w)
                return

    def _focus_premier(self):
        page = self._page_courante()
        racine = page if page is not None else self.app
        for w in self._descendants(racine):
            if self._focusable(w) and self._prend_focus(w) and self._visible(w):
                w.focus_set()
                self._montrer(w)
                return

    def _prend_focus(self, w):
        try:
            prend = w.cget("takefocus")
        except tk.TclError:
            return False
        if str(prend) in ("0", ""):
            if str(prend) == "0":
                return False
            return w.winfo_class() in ("TButton", "TCheckbutton", "TRadiobutton", "TCombobox", "TEntry", "Entry",
                                       "Button", "Checkbutton", "Radiobutton", "Treeview", "TSpinbox")
        try:
            return "disabled" not in w.state() if hasattr(w, "state") else True
        except tk.TclError:
            return True

    def _descendants(self, w):
        for enfant in w.winfo_children():
            yield enfant
            yield from self._descendants(enfant)

    def _visible(self, w):
        try:
            return bool(w.winfo_viewable())
        except tk.TclError:
            return False

    def _page_courante(self):
        try:
            return self.app.nametowidget(self.onglets.select())
        except (tk.TclError, KeyError):
            return None

    def _sous_onglets(self):
        page = self._page_courante()
        if page is None:
            return None
        for w in self._descendants(page):
            if isinstance(w, ttk.Notebook) and self._visible(w):
                return w
        return None

    def _changer_onglet(self, carnet, sens):
        onglets = carnet.tabs()
        if not onglets:
            return
        i = carnet.index(carnet.select())
        for _ in range(len(onglets)):
            i = (i + sens) % len(onglets)
            if carnet.tab(i, "state") == "normal":
                carnet.select(i)
                self.app.update_idletasks()
                self._focus_premier_dans(self.app.nametowidget(onglets[i]))
                return

    def _focus_premier_dans(self, page):
        for w in self._descendants(page):
            if self._focusable(w) and self._prend_focus(w) and self._visible(w):
                w.focus_set()
                self._montrer(w)
                return
        self.onglets.focus_set()

    # ------------------------------------------------------------------ défilement

    def _zone_defilable(self, w):
        while w is not None:
            if isinstance(w, self.Defilable):
                return w
            w = w.master
        return None

    def _montrer(self, w):
        """Fait défiler la zone qui contient w pour qu'il soit visible."""
        zone = self._zone_defilable(w)
        if zone is None:
            return
        self.app.update_idletasks()
        total = zone.interieur.winfo_height()
        hauteur = zone.toile.winfo_height()
        if total <= hauteur:
            return
        y = w.winfo_rooty() - zone.interieur.winfo_rooty()
        haut = zone.toile.canvasy(0)
        marge = 24
        if y - marge < haut:
            zone.toile.yview_moveto(max(0, y - marge) / total)
        elif y + w.winfo_height() + marge > haut + hauteur:
            zone.toile.yview_moveto(min(total - hauteur, y + w.winfo_height() + marge - hauteur) / total)

    def _defiler(self, sens, force):
        w = self._focus()
        pas = sens * (1 if force < 0.7 else 2)
        if w is not None and w.winfo_class() in ("Treeview", "Text"):
            w.yview_scroll(pas, "units")
            return
        zone = self._zone_defilable(w) if w is not None else None
        if zone is None:
            page = self._page_courante()
            zone = next((d for d in self._descendants(page) if isinstance(d, self.Defilable) and self._visible(d)),
                        None) if page is not None else None
        if zone is not None:
            zone.defiler(pas)

    # ------------------------------------------------------------------ cadre

    # ------------------------------------------------------------------ touches à côté des onglets

    def _touche(self, texte):
        """Touche Xbox : image touche_LT.png… (creer_touches_manette.py) ; à défaut, le nom en lettres."""
        for dossier in (Path(__file__).resolve().parent, Path(getattr(sys, "_MEIPASS", "") or ".")):
            chemin = dossier / f"touche_{texte}.png"
            if chemin.is_file():
                try:
                    image = tk.PhotoImage(master=self.app, file=str(chemin))
                    self.images.append(image)                       # garder une référence (sinon effacée)
                    return tk.Label(self.app, image=image, bg=FOND_TOUCHES, borderwidth=0, padx=0, pady=0)
                except tk.TclError:
                    pass
        return tk.Label(self.app, text=texte, bg=FOND_TOUCHES, fg="#ffffff", font=("Segoe UI", 9, "bold"),
                        padx=0, pady=0, borderwidth=0)

    def _groupe(self, gauche, droite):
        """(touche de gauche, touche de droite) : placées de part et d'autre de la rangée d'onglets."""
        return self._touche(gauche), self._touche(droite)

    def _rangee(self, carnet):
        """(haut, bas, bord gauche du premier onglet, bord droit du dernier) de la rangée d'onglets, en pixels dans
        le carnet."""
        def onglet(x, y):
            return str(carnet.tk.call(carnet._w, "index", f"@{x},{y}")) != ""
        gauche = self.marges.get(str(carnet.cget("style")) or "TNotebook", 0)
        haut = next((y for y in range(0, 80) if onglet(gauche + 6, y)), None)
        if haut is None:
            return None
        bas = next((y for y in range(haut, 120) if not onglet(gauche + 6, y)), haut + 30)
        milieu = (haut + bas) // 2
        droite = next((x for x in range(carnet.winfo_width(), 0, -4) if onglet(x, milieu)), 0)
        return haut, bas, gauche, droite

    def _placer_groupe(self, groupe, carnet):
        """Touche de gauche juste avant le premier onglet (dans la marge de la fenêtre), touche de droite juste après
        le dernier, centrées sur la rangée d'onglets."""
        gauche, droite_touche = groupe
        rangee = self._rangee(carnet) if carnet is not None and self._visible(carnet) else None
        if rangee is None:
            gauche.place_forget()
            droite_touche.place_forget()
            return
        haut, bas, bord_gauche, droite = rangee
        x0 = carnet.winfo_rootx() - self.app.winfo_rootx()
        y0 = carnet.winfo_rooty() - self.app.winfo_rooty()
        for t in groupe:
            t.update_idletasks()
        y = y0 + (haut + bas - gauche.winfo_reqheight()) // 2
        gauche.place(x=max(0, x0 + bord_gauche - gauche.winfo_reqwidth() - 8), y=y)
        droite_touche.place(x=min(self.app.winfo_width() - droite_touche.winfo_reqwidth(), x0 + droite + 8), y=y)
        gauche.lift()
        droite_touche.lift()

    def _centrer(self, carnet):
        """Mode manette (Jojo, 08/12/2026 : LT écrasé à gauche) : la rangée d'onglets est centrée dans le carnet, par
        une marge à gauche (option tabmargins du style), pour laisser la place à LT/LB et RT/RB."""
        if carnet is None or not self._visible(carnet):
            return
        rangee = self._rangee(carnet)
        if rangee is None:
            return
        style = str(carnet.cget("style")) or "TNotebook"
        actuelle = self.marges.get(style, 0)
        largeur_onglets = rangee[3] - actuelle
        if self._resserrer(carnet, style, largeur_onglets):
            rangee = self._rangee(carnet)
            if rangee is None:
                return
            largeur_onglets = rangee[3] - actuelle
        marge = max(MARGE_TOUCHE, (carnet.winfo_width() - largeur_onglets) // 2)
        if abs(marge - actuelle) > 2:
            ttk.Style(self.app).configure(style, tabmargins=(marge, 0, 0, 0))
            self.marges[style] = marge
            self.app.update_idletasks()

    def _resserrer(self, carnet, style, largeur_onglets):
        """Fenêtre étroite (PC, 1140 px) : pas la place de mettre une touche de chaque côté. On réduit la marge
        intérieure gauche / droite de chaque onglet, le temps du mode manette. Renvoie True si c'est fait."""
        libre = carnet.winfo_width() - largeur_onglets
        if libre >= 2 * MARGE_TOUCHE or style in self.rembourrages:
            return False
        s = ttk.Style(self.app)
        valeur = s.lookup(f"{style}.Tab", "padding")                 # tuple (10, 8, 7, 6) ou texte « 10 8 7 6 »
        try:
            origine = [int(float(str(v))) for v in (valeur if isinstance(valeur, (tuple, list))
                                                     else str(valeur).split())]
        except ValueError:
            return False
        if len(origine) != 4:
            return False
        par_onglet = -(-(2 * MARGE_TOUCHE - libre) // max(1, len(carnet.tabs())))
        nouveau = (max(3, origine[0] - (par_onglet + 1) // 2), origine[1], max(3, origine[2] - par_onglet // 2),
                   origine[3])
        s.configure(f"{style}.Tab", padding=nouveau)
        s.map(f"{style}.Tab", padding=[("selected", nouveau)])
        self.rembourrages[style] = tuple(origine)
        self.app.update_idletasks()
        return True

    def _decentrer(self):
        s = ttk.Style(self.app)
        for style in self.marges:
            s.configure(style, tabmargins=(0, 0, 0, 0))
        for style, origine in self.rembourrages.items():
            s.configure(f"{style}.Tab", padding=origine)
            s.map(f"{style}.Tab", padding=[("selected", origine)])
        self.marges, self.rembourrages = {}, {}

    def _placer_indications(self):
        if not self.indications:
            self.indications = (self._groupe("LT", "RT"), self._groupe("LB", "RB"))
        principal, sous = self.indications
        sous_onglets = self._sous_onglets()
        self._centrer(self.onglets)
        self._centrer(sous_onglets)
        self._placer_groupe(principal, self.onglets)
        self._placer_groupe(sous, sous_onglets)

    def _cacher_indications(self):
        for groupe in self.indications:
            for t in groupe:
                t.place_forget()
        self._decentrer()

    def _cacher_cadre(self):
        for c in self.cadre:
            c.place_forget()

    def _placer_cadre(self):
        w = self._focus()
        if not self.actif or w is None or not self._visible(w) or w == w.winfo_toplevel() or \
                w.winfo_class() == "TNotebook":
            self._cacher_cadre()
            return
        haut_niveau = w.winfo_toplevel()
        if self.cadre_parent is not haut_niveau:
            for c in self.cadre:
                c.destroy()
            self.cadre = [tk.Frame(haut_niveau, bg=self.couleur, highlightthickness=0, borderwidth=0)
                          for _ in range(4)]
            self.cadre_parent = haut_niveau
        x = w.winfo_rootx() - haut_niveau.winfo_rootx()
        y = w.winfo_rooty() - haut_niveau.winfo_rooty()
        l, h, e = w.winfo_width(), w.winfo_height(), EPAISSEUR
        # le cadre ne dépasse pas de la zone visible d'une zone qui défile
        zone = self._zone_defilable(w)
        if zone is not None:
            zy = zone.toile.winfo_rooty() - haut_niveau.winfo_rooty()
            zh = zone.toile.winfo_height()
            if y + h < zy or y > zy + zh:
                self._cacher_cadre()
                return
        for c, (cx, cy, cl, ch) in zip(self.cadre, ((x - e - 1, y - e - 1, l + 2 * e + 2, e),
                                                    (x - e - 1, y + h + 1, l + 2 * e + 2, e),
                                                    (x - e - 1, y - 1, e, h + 2),
                                                    (x + l + 1, y - 1, e, h + 2))):
            c.place(x=cx, y=cy, width=cl, height=ch)
            c.lift()
