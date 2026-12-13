"""NON UTILISÉ par la version Windows / Linux (Jojo, 12/12/2026 : plus de manette sur ordinateur) ; gardé comme
base pour la future appli Steam Deck.

Navigation à la manette (Steam Deck, XInput) : version courte de navigation_manette.py, adaptée à la barre
latérale. Lecture par le module manette.py de l'appli (importé tel quel).

  Croix / stick gauche : élément suivant / précédent     A : activer (cocher, appuyer, ouvrir une liste)
  LT / RT : page précédente / suivante                     Stick droit : faire défiler
Bouger la souris rend la main à la souris (le cadre disparaît)."""
import time
import tkinter as tk
from tkinter import ttk

import manette

from .theme import C
from .widgets import Defilable


class Navigation:
    def __init__(self, app):
        self.app, self.m = app, manette.Manette()
        if self.m.source is None:
            return
        self.avant, self.tenu, self.actif, self.cadre = manette.etat_vide(), {}, False, []
        app.bind_all("<Motion>", lambda _: self.actif and self._quitter(), add="+")
        app.after(300, self._boucle)

    def _boucle(self):
        try:
            etat = self.m.lire()
            self._traiter(etat) if etat else None
            self.app.after(16 if etat else 250, self._boucle)
        except tk.TclError:
            pass

    def _traiter(self, e):
        if self.app.focus_get() is None:              # l'appli n'a pas le focus
            self.avant = e
            return
        t = time.monotonic()
        appuis = []
        for d, presse in {"HAUT": e["HAUT"] or e["LY"] < -.55, "BAS": e["BAS"] or e["LY"] > .55,
                          "GAUCHE": e["GAUCHE"] or e["LX"] < -.55, "DROITE": e["DROITE"] or e["LX"] > .55}.items():
            if presse and (d not in self.tenu or t >= self.tenu[d]):
                self.tenu[d] = t + (.11 if d in self.tenu else .38)
                appuis.append(d)
            elif not presse:
                self.tenu.pop(d, None)
        appuis += [b for b in ("A", "B") if e[b] and not self.avant[b]]
        appuis += [g for g in ("LT", "RT") if e[g] > .5 >= self.avant[g]]
        if abs(e["RY"]) > .25:
            self._defiler(1 if e["RY"] > 0 else -1)
        self.avant = e
        for a in appuis:
            self.actif = True
            self._action(a)
        if self.actif:
            self._cadre()

    def _action(self, a):
        f = self.app.focus_get()
        if a in ("BAS", "DROITE", "HAUT", "GAUCHE"):
            suivant = f.tk_focusNext() if a in ("BAS", "DROITE") else f.tk_focusPrev()
            if suivant:
                suivant.focus_set()
                self._montrer(suivant)
        elif a == "A" and f is not None:
            if isinstance(f, ttk.Combobox):
                f.tk.call("ttk::combobox::Post", f)
            else:
                f.event_generate("<Return>")
        elif a in ("LT", "RT"):
            from .fenetre import PAGES
            i = (PAGES.index(self.app.page) + (1 if a == "RT" else -1)) % len(PAGES)
            self.app.afficher(PAGES[i])

    def _zone(self, w):
        while w is not None and not isinstance(w, Defilable):
            w = w.master
        return w

    def _defiler(self, sens):
        page = self.app.pages.get(self.app.page)
        zone = self._zone(self.app.focus_get()) or next((w for w in page.winfo_children()
                                                         if isinstance(w, Defilable)), None) if page else None
        if zone:
            zone.defiler(sens)

    def _montrer(self, w):
        zone = self._zone(w)
        if zone:
            haut = w.winfo_rooty() - zone.winfo_rooty()
            if haut < 0 or haut + w.winfo_height() > zone.winfo_height():
                zone.voir(w)

    def _cadre(self):
        f = self.app.focus_get()
        if f is None or f == self.app:
            return
        if not self.cadre:
            self.cadre = [tk.Frame(self.app, bg=C["accent_survol"]) for _ in range(4)]
        x, y = f.winfo_rootx() - self.app.winfo_rootx() - 3, f.winfo_rooty() - self.app.winfo_rooty() - 3
        l, h, e = f.winfo_width() + 6, f.winfo_height() + 6, 2
        for c, (cx, cy, cl, ch) in zip(self.cadre, ((x, y, l, e), (x, y + h - e, l, e), (x, y, e, h),
                                                    (x + l - e, y, e, h))):
            c.place(x=cx, y=cy, width=cl, height=ch)
            c.lift()

    def _quitter(self):
        self.actif = False
        for c in self.cadre:
            c.place_forget()
