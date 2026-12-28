"""Crédits, sur une page qui tient sans défiler :
  - un bandeau « projet » sur toute la largeur (nom, version, description, liens) avec l'auteur à droite ;
  - les très gros bêta-testeurs (cadre doré) et les testeurs côte à côte, une petite tuile par personne ;
  - les remerciements en grille de 4 tuiles (titre en gras, explication, lien) ;
  - licence et mention « projet de fan » en pied de page.
Les listes sont dans credits_donnees.py (avant : lues dans application.py, qui disparaît)."""
import os
import random
import re
import tkinter as tk
import webbrowser

from .. import systeme
from ..theme import C
from ..version import SIMPLE
from ..widgets import Defilable, Texte
from . import Page

from ..credits_donnees import LOGO, POING, POINGS, REMERCIEMENTS, SONS, TRAVERSEES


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
        # largeur selon le nombre de personnes : toutes les tuiles ont à peu près la même
        c.columnconfigure(0, weight=max(1, len(cr["GRANDS_TESTEURS"])), uniform="credits")
        c.columnconfigure(1, weight=max(1, len(cr["TESTEURS"])), uniform="credits")

        # --- bandeau du projet, l'auteur à droite
        bandeau = self.carte(c, row=0, column=0, columnspan=2)
        bandeau.columnconfigure(0, weight=1)
        b, droite = tk.Frame(bandeau, bg=C["panneau"]), tk.Frame(bandeau, bg=C["panneau"])
        b.grid(row=0, column=0, sticky="nsew")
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
            tk.Frame(droite, bg=C["bord"], width=1).pack(side="left", fill="y", padx=24)
            self.avatar(droite, nom, side="left", padx=(0, 14))
            auteur = tk.Frame(droite, bg=C["panneau"])
            auteur.pack(side="left", fill="y", padx=(0, 12))
            self.surtitre(auteur, t("carte_auteur"))
            tk.Label(auteur, text=nom, font=P(15, "bold", titre=True), fg=C["texte"], bg=C["panneau"],
                     anchor="w").pack(fill="x")
            tk.Label(auteur, text=complet, font=P(10), fg=C["doux"], bg=C["panneau"], anchor="w").pack(fill="x",
                                                                                                         pady=(2, 0))
            if url:
                self.lien(auteur, t("lien_profil"), url, pady=(10, 0))
        tk.Frame(droite, bg=C["bord"], width=1).pack(side="left", fill="y", padx=24)
        self.avatar(droite, LOGO[0], side="left", padx=(0, 14))
        logo = tk.Frame(droite, bg=C["panneau"])
        logo.pack(side="left", fill="y", padx=(0, 12))
        self.surtitre(logo, "Logo")
        tk.Label(logo, text=LOGO[0], font=P(15, "bold", titre=True), fg=C["texte"], bg=C["panneau"],
                 anchor="w").pack(fill="x")
        tk.Label(logo, text=self.role(LOGO[1]), font=P(10), fg=C["doux"], bg=C["panneau"], anchor="w",
                 justify="left").pack(fill="x", pady=(2, 0))

        def disposer(e=None):                                    # fenêtre étroite : l'auteur et le logo passent dessous
            cote = bandeau.winfo_width() >= b.winfo_reqwidth() + droite.winfo_reqwidth()
            if cote != getattr(self, "_cote", None):
                self._cote = cote
                droite.grid(row=0 if cote else 1, column=1 if cote else 0, sticky="nsew" if cote else "w",
                            pady=(0 if cote else 16, 0))
        bandeau.bind("<Configure>", disposer)
        self._cote = None
        droite.grid(row=0, column=1, sticky="nsew")

        # --- testeurs : une tuile par personne
        gros = self.carte(c, row=1, column=0, bord=C["or"], pady=(9, 0), padx=(0, 7))
        self.surtitre(gros, t("carte_grands_testeurs"), C["or"])
        self.rangee_personnes(gros, cr["GRANDS_TESTEURS"], C["or"])
        tests = self.carte(c, row=1, column=1, pady=(9, 0), padx=(7, 0))
        self.surtitre(tests, t("carte_tests"))
        self.rangee_personnes(tests, cr["TESTEURS"])

        # --- remerciements en grille
        merci = self.carte(c, row=2, column=0, columnspan=2, pady=(9, 0))
        self.surtitre(merci, t("carte_remerciements"))
        grille = tk.Frame(merci, bg=C["panneau"])
        grille.pack(fill="x")
        liens = dict(REMERCIEMENTS)
        for i, (cle, _) in enumerate(REMERCIEMENTS):
            grille.columnconfigure(i, weight=1, uniform="merci")
            titre, texte = (re.split(r"\s?:\s|：", t(cle), maxsplit=1) + [""])[:2]
            if not texte:
                titre, texte = "", titre
            f = tk.Frame(grille, bg=C["carte"], padx=14, pady=9)
            f.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 6, 0))
            if titre:
                Texte(f, P, titre, fg=C["texte"], bg=C["carte"], gras=True).pack(fill="x")     # passe à la ligne
            Texte(f, P, texte[:1].upper() + texte[1:], fg=C["doux"], taille=9).pack(fill="x", pady=(2, 0))
            if liens[cle]:
                # lien Steam : juste « Steam » (l'adresse entière débordait de la tuile ; Jojo, 16/12/2026)
                texte_lien = "Steam" if "steampowered.com" in liens[cle] else liens[cle].split("//")[1]
                self.lien(f, texte_lien, liens[cle], pady=(4, 0), fond=C["carte"])

        pied = tk.Frame(c, bg=C["fond"])
        pied.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(7, 0))
        Texte(pied, P, f"{t('info_licence')}   ·   {t('info_fan')}", fg=C["discret"], taille=9).pack(fill="x")

    # ------------------------------------------------------------------ briques
    def carte(self, parent, bord=None, **grille):
        cadre = tk.Frame(parent, bg=C["panneau"], highlightthickness=1, highlightbackground=bord or C["bord"],
                         highlightcolor=bord or C["bord"])
        grille.setdefault("sticky", "nsew")
        cadre.grid(**grille)
        corps = tk.Frame(cadre, bg=C["panneau"])
        corps.pack(fill="both", expand=True, padx=20, pady=11)
        return corps

    def surtitre(self, parent, texte, couleur=None):
        tk.Label(parent, text=texte.upper(), font=self.P(8, "bold"), fg=couleur or C["discret"], bg=parent["bg"],
                 anchor="w").pack(fill="x", pady=(0, 5))

    def rangee_personnes(self, parent, liste, couleur=None):
        rangee = tk.Frame(parent, bg=C["panneau"])
        rangee.pack(fill="both", expand=True)
        rangee.rowconfigure(0, weight=1)                         # même hauteur que la carte d'à côté
        for i, personne in enumerate(liste):
            rangee.columnconfigure(i, weight=1, uniform="testeur")
            self.tuile_personne(rangee, *personne, couleur=couleur).grid(row=0, column=i, sticky="nsew",
                                                                         padx=(0 if i == 0 else 6, 0))

    def tuile_personne(self, parent, nom, complet, mot, role, couleur=None):
        P, t = self.P, self.t
        f = tk.Frame(parent, bg=C["carte"], padx=16, pady=9)
        entete = tk.Frame(f, bg=C["carte"])                      # avatar, puis pseudo et nom complet à côté
        entete.pack(fill="x", pady=(0, 5))
        self.avatar(entete, nom, side="left", padx=(0, 12))
        noms = tk.Frame(entete, bg=C["carte"])
        noms.pack(side="left", fill="x", expand=True)
        tk.Label(noms, text=nom, font=P(13, "bold", titre=True), fg=couleur or C["texte"], bg=C["carte"],
                 anchor="w").pack(fill="x")
        if complet:
            Texte(noms, P, complet, fg=C["discret"], bg=C["carte"], taille=9).pack(fill="x")     # passe à la ligne
        if role:
            Texte(f, P, self.role(role), fg=C["doux"], bg=C["carte"], taille=9).pack(fill="x", pady=(2, 0))
        if mot:
            ligne = tk.Frame(f, bg=C["carte"])
            ligne.pack(fill="x", pady=(2, 0))
            tk.Label(ligne, text=mot if "«" in mot else f"« {mot} »", font=P(9, "italic"), fg=C["doux"],
                     bg=C["carte"], anchor="w").pack(side="left")
            if nom in POINGS:
                self._poing = tk.PhotoImage(master=self, data=POING)
                tk.Label(ligne, image=self._poing, bg=C["carte"], borderwidth=0).pack(side="left", padx=(4, 0))
        return f

    def role(self, cle):
        """Version simplifiée : sans la deuxième ligne, qui parle des thèmes de saison."""
        return self.t(cle).split("\n")[0] if SIMPLE else self.t(cle)

    def avatar(self, parent, nom, **place):
        """Avatar rond d'une personne (avatar_<premier mot du pseudo>.png, livré avec l'appli) ; rien s'il manque."""
        fichier = systeme.ressource(f"avatar_{nom.split()[0].lower()}.png")
        try:
            image = tk.PhotoImage(master=self, file=str(fichier)) if fichier else None
        except tk.TclError:
            image = None
        if image:
            l = tk.Label(parent, image=image, bg=parent["bg"], borderwidth=0)
            l.image = image                                      # gardée tant que l'étiquette existe
            l.pack(**place)
            if not SIMPLE:
                self.animer(l, nom)
            if nom in SONS and not SIMPLE:
                l.bind("<ButtonRelease-1>", lambda _: self.surprise(nom))

    def surprise(self, nom):
        """Clic sur un avatar : un de ses sons, au même volume que la musique (la barre le règle en direct) ; certains sons font aussi traverser la
        fenêtre à un personnage, le temps du son. Les sons de deux personnes peuvent jouer ensemble."""
        son = random.choices(*zip(*SONS[nom]))[0]
        suivi = {}
        if son in TRAVERSEES and systeme.ressource(son):
            from ..decor import Traversee
            images = os.environ.get("RANDOMIZER_TRAVERSEE")      # nom du fichier d'images : pour les essais
            Traversee.lancer(self.app, images or random.choices(*zip(*TRAVERSEES[son]))[0], suivi)
        systeme.jouer_son(son, self.app.musique.puissance(), suivi, canal=nom)

    def animer(self, etiquette, nom):
        """Avatar animé : avatar_<pseudo>_anime.png, images côte à côte (même taille que l'avatar fixe), 25 par
        seconde. En pause quand la page n'est pas affichée."""
        fichier = systeme.ressource(f"avatar_{nom.split()[0].lower()}_anime.png")
        if not fichier:
            return
        images = self.app.__dict__.setdefault("images_animees", {}).setdefault(nom, {})   # gardées d'une fois à l'autre
        etiquette.images = images

        def suivante(n=0):
            if not etiquette.winfo_exists():
                return
            if not etiquette.winfo_viewable():
                self.after(400, suivante, n)
                return
            if "bande" not in images:
                try:
                    images["bande"] = tk.PhotoImage(master=self.app, file=str(fichier))
                except tk.TclError:
                    return
            bande = images["bande"]
            cote = bande.height()
            if n not in images:                                  # découpées une à une, au premier passage
                images[n] = tk.PhotoImage(master=self.app, width=cote, height=cote)
                self.tk.call(images[n], "copy", bande, "-from", n * cote, 0, (n + 1) * cote, cote)
            etiquette.configure(image=images[n])
            self.after(40, suivante, (n + 1) % (bande.width() // cote))
        self.after(150, suivante)

    def lien(self, parent, texte, url, pady=(4, 0), fond=None):
        l = tk.Label(parent, text=f"{texte}  ↗", font=self.P(10, "bold"), fg=C["lien"], bg=fond or C["panneau"],
                     cursor="hand2", anchor="w")
        l.pack(anchor="w", pady=pady)
        l.bind("<ButtonRelease-1>", lambda _: webbrowser.open(url))


PAGE = Credits
