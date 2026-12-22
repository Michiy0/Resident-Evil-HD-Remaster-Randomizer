"""Crédits, sur une page qui tient sans défiler :
  - un bandeau « projet » sur toute la largeur (nom, version, description, liens) avec l'auteur à droite ;
  - les très gros bêta-testeurs (cadre doré) et les testeurs côte à côte, une petite tuile par personne ;
  - les remerciements en grille de 4 tuiles (titre en gras, explication, lien) ;
  - licence et mention « projet de fan » en pied de page.
Les listes sont dans credits_donnees.py (avant : lues dans application.py, qui disparaît)."""
import re
import tkinter as tk
import webbrowser

from .. import systeme
from ..theme import C
from ..widgets import Defilable, Texte
from . import Page

from ..credits_donnees import LOGO, REMERCIEMENTS


def credits():
    from .. import credits_donnees as d
    return {"AUTEURS": d.AUTEURS, "GRANDS_TESTEURS": d.GRANDS_TESTEURS, "TESTEURS": d.TESTEURS}


class Credits(Page):
    sous = "info_description"

    def construire(self):
        P, t = self.P, self.t
        cr = credits()
        zone = Defilable(self)
        zone.pack(fill="both", expand=True)
        c = zone.interieur
        c.columnconfigure(0, weight=1, uniform="credits")
        c.columnconfigure(1, weight=2, uniform="credits")

        # --- bandeau du projet, l'auteur à droite
        b = self.carte(c, row=0, column=0, columnspan=2)
        image = systeme.ressource_logo("logo_credits.png")
        try:
            self._logo = tk.PhotoImage(master=self, file=str(image)) if image else None
        except tk.TclError:
            self._logo = None
        if self._logo:
            tk.Label(b, image=self._logo, bg=C["panneau"], borderwidth=0).pack(side="left", padx=(0, 20))
        gauche = tk.Frame(b, bg=C["panneau"])
        gauche.pack(side="left", fill="both", expand=True)
        self.surtitre(gauche, t("carte_projet"))
        tk.Label(gauche, text=systeme.NOM_APPLI, font=P(15, "bold", titre=True), fg=C["texte"], bg=C["panneau"],
                 anchor="w").pack(fill="x")
        tk.Label(gauche, text=f"v{systeme.VERSION}", font=P(10), fg=C["doux"],
                 bg=C["panneau"], anchor="w").pack(fill="x", pady=(2, 0))
        self.lien(gauche, t("lien_projet"), systeme.URL_DEPOT, pady=(10, 0))
        for nom, complet, url in cr.get("AUTEURS", []):
            tk.Frame(b, bg=C["bord"], width=1).pack(side="left", fill="y", padx=28)
            auteur = tk.Frame(b, bg=C["panneau"])
            auteur.pack(side="left", fill="y", padx=(0, 12))
            self.surtitre(auteur, t("carte_auteur"))
            tk.Label(auteur, text=nom, font=P(15, "bold", titre=True), fg=C["texte"], bg=C["panneau"],
                     anchor="w").pack(fill="x")
            tk.Label(auteur, text=complet, font=P(10), fg=C["doux"], bg=C["panneau"], anchor="w").pack(fill="x",
                                                                                                         pady=(2, 0))
            if url:
                self.lien(auteur, t("lien_profil"), url, pady=(10, 0))
        tk.Frame(b, bg=C["bord"], width=1).pack(side="left", fill="y", padx=28)
        logo = tk.Frame(b, bg=C["panneau"])
        logo.pack(side="left", fill="y", padx=(0, 12))
        self.surtitre(logo, "Logo")
        tk.Label(logo, text=LOGO[0], font=P(15, "bold", titre=True), fg=C["texte"], bg=C["panneau"],
                 anchor="w").pack(fill="x")
        tk.Label(logo, text=t(LOGO[1]), font=P(10), fg=C["doux"], bg=C["panneau"], anchor="w").pack(fill="x", pady=(2, 0))

        # --- testeurs : une tuile par personne
        gros = self.carte(c, row=1, column=0, bord=C["or"], pady=(14, 0), padx=(0, 7))
        self.surtitre(gros, t("carte_grands_testeurs"), C["or"])
        for personne in cr.get("GRANDS_TESTEURS", []):
            self.tuile_personne(gros, *personne, couleur=C["or"]).pack(fill="both", expand=True)   # même hauteur
        tests = self.carte(c, row=1, column=1, pady=(14, 0), padx=(7, 0))
        self.surtitre(tests, t("carte_tests"))
        rangee = tk.Frame(tests, bg=C["panneau"])
        rangee.pack(fill="both", expand=True)
        liste = cr.get("TESTEURS", [])
        for i, personne in enumerate(liste):
            rangee.columnconfigure(i, weight=1, uniform="testeur")
            self.tuile_personne(rangee, *personne).grid(row=0, column=i, sticky="nsew",
                                                       padx=(0 if i == 0 else 6, 0))

        # --- remerciements en grille
        merci = self.carte(c, row=2, column=0, columnspan=2, pady=(14, 0))
        self.surtitre(merci, t("carte_remerciements"))
        grille = tk.Frame(merci, bg=C["panneau"])
        grille.pack(fill="x")
        liens = dict(REMERCIEMENTS)
        for i, (cle, _) in enumerate(REMERCIEMENTS):
            grille.columnconfigure(i, weight=1, uniform="merci")
            titre, texte = (re.split(r"\s?:\s|：", t(cle), maxsplit=1) + [""])[:2]
            if not texte:
                titre, texte = "", titre
            f = tk.Frame(grille, bg=C["carte"], padx=14, pady=12)
            f.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 6, 0))
            if titre:
                Texte(f, P, titre, fg=C["texte"], bg=C["carte"], gras=True).pack(fill="x")     # passe à la ligne
            Texte(f, P, texte[:1].upper() + texte[1:], fg=C["doux"], taille=9).pack(fill="x", pady=(4, 0))
            if liens[cle]:
                # lien Steam : juste « Steam » (l'adresse entière débordait de la tuile ; Jojo, 16/12/2026)
                texte_lien = "Steam" if "steampowered.com" in liens[cle] else liens[cle].split("//")[1]
                self.lien(f, texte_lien, liens[cle], pady=(8, 0), fond=C["carte"])

        pied = tk.Frame(c, bg=C["fond"])
        pied.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        Texte(pied, P, f"{t('info_licence')}   ·   {t('info_fan')}", fg=C["discret"], taille=9).pack(fill="x")

    # ------------------------------------------------------------------ briques
    def carte(self, parent, bord=None, **grille):
        cadre = tk.Frame(parent, bg=C["panneau"], highlightthickness=1, highlightbackground=bord or C["bord"],
                         highlightcolor=bord or C["bord"])
        grille.setdefault("sticky", "nsew")
        cadre.grid(**grille)
        corps = tk.Frame(cadre, bg=C["panneau"])
        corps.pack(fill="both", expand=True, padx=20, pady=16)
        return corps

    def surtitre(self, parent, texte, couleur=None):
        tk.Label(parent, text=texte.upper(), font=self.P(8, "bold"), fg=couleur or C["discret"], bg=parent["bg"],
                 anchor="w").pack(fill="x", pady=(0, 8))

    def tuile_personne(self, parent, nom, complet, mot, role, couleur=None):
        P, t = self.P, self.t
        f = tk.Frame(parent, bg=C["carte"], padx=16, pady=12)
        tk.Label(f, text=nom, font=P(13, "bold", titre=True), fg=couleur or C["texte"], bg=C["carte"],
                 anchor="w").pack(fill="x")
        if role:
            Texte(f, P, t(role), fg=C["doux"], bg=C["carte"], taille=9).pack(fill="x", pady=(2, 0))
        if mot:
            tk.Label(f, text=f"« {mot} »", font=P(9, "italic"), fg=C["doux"], bg=C["carte"], anchor="w").pack(
                fill="x", pady=(4, 0))
        if complet:
            tk.Label(f, text=complet, font=P(9), fg=C["discret"], bg=C["carte"], anchor="w").pack(fill="x",
                                                                                                  pady=(6, 0))
        return f

    def lien(self, parent, texte, url, pady=(4, 0), fond=None):
        l = tk.Label(parent, text=f"{texte}  ↗", font=self.P(10, "bold"), fg=C["lien"], bg=fond or C["panneau"],
                     cursor="hand2", anchor="w")
        l.pack(anchor="w", pady=pady)
        l.bind("<ButtonRelease-1>", lambda _: webbrowser.open(url))


PAGE = Credits
