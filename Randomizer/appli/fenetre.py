"""Fenêtre principale : barre latérale, en-tête, pages construites à la demande, tâches de fond.

Démarrage : la fenêtre s'affiche tout de suite (rien de lourd n'est importé) ; generateur_seed (openpyxl),
la recherche du jeu, le SHA-256 de bhd.exe et la vérification des mises à jour partent dans des fils. Chaque page
n'est construite qu'à sa première visite ; changer de langue détruit les pages, la page visible est refaite seule."""
import os
from pathlib import Path
import queue
import sys
import threading
import tkinter as tk
import webbrowser
from tkinter import font as tkfont, ttk

from . import i18n, systeme, theme
from .theme import C, icone
from .version import MISES_A_JOUR, SIMPLE
from .widgets import Bouton, Defilable, Infobulle, Pastille, case_icone, logo_steam, logo_steam_officiel

PAGES = ("accueil", "generer", "seed", "qualite", "sons", "archipelago", "projet", "credits")
TITRES = {"accueil": "nav_accueil", "generer": "onglet_generer", "seed": "nav_seed", "qualite": "onglet_qualite",
          "sons": "onglet_sons", "archipelago": "onglet_archipelago", "projet": "onglet_aide", "credits": "credits"}
VERROUILLEES = {"generer", "seed"}                 # seulement avec la DLL installée et à jour
VERIF_MAJ_MS = 10 * 60 * 1000


class Application(tk.Tk):
    def __init__(self):
        if systeme.SOUS_WINDOWS:
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Michiy0.ResidentEvilHDRandomizer")
            except (OSError, AttributeError):
                pass
        super().__init__()
        self.withdraw()
        sys.setswitchinterval(.001)                  # l'interface reprend vite la main sur les fils de calcul
        from .version import PROTOTYPE
        self.title(f"{systeme.NOM_APPLI} v{systeme.VERSION}" + (" — prototype" if PROTOTYPE else ""))
        l, h = self.winfo_screenwidth(), self.winfo_screenheight()
        self.minsize(960, 600)
        # plus large que haute (Jojo, 12/12/2026 : tuiles trop serrées en 1240) et assez haute pour le danseur
        # d'Halloween à sa pleine taille (27/12/2026 : 820 ne lui laissait que 20 px) ; centrée, sans dépasser l'écran
        # (Steam Deck 1280×800 : elle prend toute la largeur disponible)
        largeur, hauteur = min(1640, l - 40), min(920, h - 80)
        self.geometry(f"{largeur}x{hauteur}+{max(0, (l - largeur) // 2)}+{max(0, (h - hauteur) // 3)}")
        icone_ico = systeme.ressource_logo("icone.ico" if systeme.SOUS_WINDOWS else "icone.png")
        try:
            if icone_ico and systeme.SOUS_WINDOWS:
                self.iconbitmap(default=str(icone_ico))
                self.after(50, lambda: self._icone_nette(icone_ico))
            elif icone_ico:
                self.iconphoto(True, tk.PhotoImage(file=str(icone_ico)))
        except tk.TclError:
            pass
        self.prefs = systeme.Preferences()
        self.preference_langue = self.prefs.get("langue", "auto")
        import textes
        self.langue = textes.langue_systeme() if self.preference_langue == "auto" else self.preference_langue
        self.P = theme.Polices(self.langue)
        self.theme = self._theme_effectif()          # thème de saison détecté au lancement (ou choix gardé)
        theme.appliquer_palette(self.theme)
        theme.appliquer(self, self.P)

        self.file = queue.Queue()                    # (fonction, résultat) des fils, traités par la boucle Tk
        self.gen = self.modele = None
        self.en_attente_gen = []
        self.etat = systeme.EtatJeu()
        self.dossier_jeu = tk.StringVar(self, self.prefs.get("dossier_jeu", ""))
        self.dernier_resultat = None                 # (messages, seed, ok) de la dernière génération
        self.resultat_maj = None
        self.versions_test = tk.BooleanVar(self, self.prefs.get("versions_test") == "1")
        self.pages, self.page = {}, None
        self.neige = None
        from .musique import Musique
        self.musique = Musique(self)                 # coupée de base (Jojo, 23/12/2026)
        self.construire()
        self.after(30, self._lire_file)
        self.after(1200, self.musique.actualiser)

        # tout ce qui est lent part dans des fils
        self.executer(self._charger_metier, self._metier_pret)
        from . import discord_linux
        discord_linux.demarrer(lambda: self.etat.dossier if self.etat.trouve else "")
        if MISES_A_JOUR:
            self.executer(self._chercher_maj, self._maj_recue)
            self.after(VERIF_MAJ_MS, self._verif_reguliere)
        # la molette ne change jamais le choix d'un menu déroulant fermé (Jojo, 22/12/2026 : langue changée par erreur) ;
        # elle fait défiler la page, comme partout ailleurs
        for evenement in ("<MouseWheel>", "<Shift-MouseWheel>", "<Button-4>", "<Button-5>", "<Shift-Button-4>",
                          "<Shift-Button-5>", "<TouchpadScroll>"):
            try:
                self.unbind_class("TCombobox", evenement)
            except tk.TclError:             # évènement inconnu de cette version de Tk
                pass
        self.bind_all("<MouseWheel>", lambda e: self._molette(e, -1 if e.delta > 0 else 1))
        self.bind_all("<Button-4>", lambda e: self._molette(e, -1))
        self.bind_all("<Button-5>", lambda e: self._molette(e, 1))
        self.afficher("accueil")
        self.update_idletasks()
        theme.barre_titre_sombre(self)
        self.deiconify()

    # ------------------------------------------------------------------ outils
    def t(self, cle, **valeurs):
        return i18n.tr(cle, self.langue, **valeurs)

    def executer(self, travail, fin=None, *args):
        """Lance travail(*args) dans un fil ; fin(résultat ou exception) est appelée ensuite dans le fil Tk."""
        def fil():
            try:
                r = travail(*args)
            except Exception as e:                  # l'erreur est rendue à fin, jamais perdue
                r = e
            if fin:
                self.file.put((fin, r))
        threading.Thread(target=fil, daemon=True).start()

    def _lire_file(self):
        try:
            while True:
                fin, r = self.file.get_nowait()
                try:
                    fin(r)
                except tk.TclError:              # page détruite entre-temps (changement de langue) : sans objet
                    pass
        except queue.Empty:
            pass
        self.after(30, self._lire_file)

    def quand_metier_pret(self, fonction):
        """Appelle fonction() dès que generateur_seed est chargé (tout de suite s'il l'est déjà)."""
        if self.gen:
            fonction()
        else:
            self.en_attente_gen.append(fonction)

    def toast(self, texte, ton="ok"):
        """Petit message en bas de la fenêtre, effacé après quelques secondes (remplace les boîtes d'info)."""
        couleur = theme.TONS.get(ton, C["texte"])
        self.bandeau.configure(text=f"  {texte}  ", fg=couleur, bg=C["carte"])
        self.bandeau.place(relx=.5, rely=1, y=-18, anchor="s")
        self.bandeau.lift()
        if getattr(self, "_toast", None):
            self.after_cancel(self._toast)
        bandeau = self.bandeau
        self._toast = self.after(4500, lambda: bandeau.winfo_exists() and bandeau.place_forget())

    def _molette(self, e, sens):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
        except KeyError:                    # liste ouverte d'un menu déroulant : elle défile toute seule
            return
        while w is not None:
            if isinstance(w, (tk.Text, ttk.Treeview)):
                return
            if isinstance(w, Defilable):
                w.defiler(3 * sens)
                return
            w = w.master

    # ------------------------------------------------------------------ chargement en arrière-plan
    def _charger_metier(self):
        import generateur_seed
        dossier = self.dossier_jeu.get() or systeme.trouver_jeu()
        return generateur_seed, dossier, systeme.etat_jeu(dossier)

    def _metier_pret(self, r):
        if isinstance(r, Exception):
            self.toast(str(r), "danger")
            return
        self.gen, dossier, etat = r
        from .modele import Modele
        self.modele = Modele(self, self.gen)
        if not self.dossier_jeu.get():
            self.dossier_jeu.set(dossier)
        self.dossier_jeu.trace_add("write", lambda *_: self.actualiser_etat())
        self._etat_recu(etat)
        for f in self.en_attente_gen:
            f()
        self.en_attente_gen.clear()
        self.after(1500, self._precharger)

    def _precharger(self):
        """« Générer », la plus grosse page (0,4 s), est construite d'avance, sans l'afficher."""
        if self.gen and "generer" not in self.pages and not self._bloquee("generer"):
            from . import pages
            self.pages["generer"] = pages.creer("generer", self.zone, self)
            self.pages["generer"].etat_change(self.etat)

    def actualiser_etat(self):
        """Relit l'état du jeu (dans un fil : le SHA-256 de bhd.exe ne bloque jamais l'interface)."""
        self.prefs.set("dossier_jeu", self.dossier_jeu.get())
        self.executer(systeme.etat_jeu, self._etat_recu, self.dossier_jeu.get())

    def _etat_recu(self, etat):
        if isinstance(etat, Exception):
            return
        self.etat = etat
        self._textes_discord()
        self._peindre_rail()
        self._peindre_entete()
        for page in self.pages.values():
            page.etat_change(etat)
        if self._bloquee(self.page):
            self.afficher("projet" if etat.releve else "accueil")

    def _textes_discord(self):
        """Activité Discord (envoyée par la DLL) : ses textes suivent la langue de l'appli."""
        if self.etat.trouve and self.etat.dll == "ok":
            systeme.ecrire_textes_discord(self.etat.dossier, self.langue)
            systeme.ecrire_commande_archipelago(self.etat.dossier)
            self.executer(systeme.ecrire_interface, None, self.etat.dossier, self.langue)

    def _bloquee(self, nom):
        """Page fermée : sans la DLL à jour ; et « Générer » tant que le mode relevé est coché (Nefer, 18/12/2026 :
        on pouvait générer une seed en mode relevé ; plus de fenêtre d'alerte, la page est simplement fermée)."""
        e = self.etat
        return (nom in VERROUILLEES and not e.pret) or (nom == "generer" and e.releve)

    # ------------------------------------------------------------------ construction
    def construire(self):
        self.racine = tk.Frame(self, bg=C["fond"])
        self.racine.place(relwidth=1, relheight=1)
        self.racine.lower()                          # changement de thème : préparée derrière l'ancienne
        self.construire_rail()
        principal = tk.Frame(self.racine, bg=C["fond"])
        principal.pack(side="left", fill="both", expand=True)
        if self.theme != "aucun":                    # guirlande (Noël : ampoules ; Halloween : citrouilles)
            from .decor import Guirlande
            Guirlande(principal, self.theme).pack(fill="x")
        # neige (Noël) ou gouttes de sang (Halloween) sur toute la fenêtre (Windows : fenêtre transparente posée dessus)
        self._regler_neige()
        self.construire_entete(principal)
        self.zone = tk.Frame(principal, bg=C["fond"])
        self.zone.pack(fill="both", expand=True, padx=32, pady=(0, 24))
        self.bandeau = tk.Label(self.racine, font=self.P(10, "bold"), pady=8)

    def _icone_nette(self, ico):
        """Windows : donne à la barre des tâches l'icône à sa taille exacte (24 px à 100 %). Tk ne fournit que du
        32 px, que Windows réduit en la rendant floue (Jojo, 22/12/2026)."""
        try:
            import ctypes
            u = ctypes.windll.user32
            u.LoadImageW.restype = u.GetAncestor.restype = u.SendMessageW.restype = ctypes.c_void_p
            u.LoadImageW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p] + [ctypes.c_uint] * 4
            u.GetAncestor.argtypes = [ctypes.c_void_p, ctypes.c_uint]
            u.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_void_p]
            fenetre = u.GetAncestor(self.winfo_id(), 2)                         # 2 : la vraie fenêtre, avec son titre
            echelle = self.winfo_fpixels("1i") / 96
            for genre, taille in ((1, 24), (0, 16)):                            # 1 : barre des tâches, 0 : titre
                n = round(taille * echelle)
                icone = u.LoadImageW(None, str(ico), 1, n, n, 0x10)             # 1 : icône, 0x10 : depuis un fichier
                if icone:
                    u.SendMessageW(fenetre, 0x80, genre, icone)                 # WM_SETICON
        except (OSError, AttributeError, tk.TclError):
            pass                                                                # il reste l'icône de Tk

    def construire_rail(self):
        P = self.P
        rail = self.rail = tk.Frame(self.racine, bg=C["rail"], width=232)
        rail.pack(side="left", fill="y")
        rail.pack_propagate(False)
        self.rail_caches, self.rail_serre, self.rail_attente = [], False, None
        rail.bind("<Configure>", lambda e: self._ajuster_rail_bientot())
        haut = self.rail_haut = tk.Frame(rail, bg=C["rail"])
        haut.pack(fill="x", padx=12, pady=(18, 22))
        # bouton « ☰ » (comme sur mobile) : réduit la barre à ses icônes, ou la redéplie. Dans la colonne des icônes (même
        # case de 34) ; le logo commence dans celle des noms (Jojo, 27/12/2026 : il était décalé et collé au logo)
        self.rail_bouton = tk.Frame(haut, bg=C["rail"], width=34, height=34)
        self.rail_bouton.pack(side="left", padx=(15, 8))
        self.bouton_rail = tk.Label(self.rail_bouton, text="\uE700" if P.icones else "☰", font=P.icone(13), fg=C["doux"],
                                    bg=C["rail"], cursor="hand2")
        self.bouton_rail.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.bouton_rail.bind("<ButtonRelease-1>", lambda _: self.basculer_rail())
        self.bouton_rail.bind("<Enter>", lambda _: self.bouton_rail.configure(bg=C["panneau"], fg=C["texte"]))
        self.bouton_rail.bind("<Leave>", lambda _: self.bouton_rail.configure(bg=C["rail"], fg=C["doux"]))
        self.rail_marque = tk.Frame(haut, bg=C["rail"])
        self.rail_marque.pack(side="left")
        logo = systeme.ressource_logo("logo_entete.png")
        try:
            self._logo = tk.PhotoImage(file=str(logo)) if logo else None
        except tk.TclError:
            self._logo = None
        if self._logo:
            tk.Label(self.rail_marque, image=self._logo, bg=C["rail"]).pack(side="left", padx=(0, 8))
        noms = tk.Frame(self.rail_marque, bg=C["rail"])
        noms.pack(side="left")
        tk.Label(noms, text="RE HD REMASTER", font=P(9, "bold"), fg=C["discret"], bg=C["rail"]).pack(anchor="w")
        tk.Label(noms, text="Randomizer", font=P(15, "bold", titre=True), fg=C["texte"], bg=C["rail"]).pack(anchor="w")
        haut.update_idletasks()                      # hauteur gardée barre repliée : les icônes ne sautent pas
        haut.configure(height=self.rail_marque.winfo_reqheight())
        haut.pack_propagate(False)

        self.entrees, self.bulles_rail = {}, []
        for nom in PAGES:
            ligne = tk.Frame(rail, bg=C["rail"], cursor="hand2")
            ligne.pack(fill="x", padx=12, pady=1)
            barre = tk.Frame(ligne, bg=C["rail"], width=3)
            barre.pack(side="left", fill="y")
            case, ic = case_icone(ligne, P, nom, 13, 34, 24, bg=C["rail"])
            case.pack(side="left", padx=(12, 8), pady=6)
            ic.case = case
            ic.ligne = ligne
            lib = tk.Label(ligne, text=self.t(TITRES[nom]), font=P(10, "bold"), bg=C["rail"], anchor="w")
            # cadenas placé avant le libellé : un nom long ne le recouvre plus (Nico, 23/12/2026)
            cadenas = tk.Label(ligne, text="", font=P.icone(9), bg=C["rail"], fg=C["grise"])
            if nom in VERROUILLEES:
                cadenas.pack(side="right", padx=10)
            lib.pack(side="left", fill="x", expand=True)
            for w in (ligne, ic, case, lib, cadenas):
                w.bind("<ButtonRelease-1>", lambda _, n=nom: self.afficher(n))
                w.bind("<Enter>", lambda _, n=nom: self._peindre_entree(n, True))
                w.bind("<Leave>", lambda _, n=nom: self._peindre_entree(n, False))
            self.entrees[nom] = (ligne, barre, ic, lib, cadenas)
            self.bulles_rail.append((Infobulle(ic, P, "", cote="droite"), self.t(TITRES[nom])))

        # pied de la barre : « Ajouter à Steam » (une action, présentée comme une entrée), puis les réglages
        pied_rail = self.rail_pied = tk.Frame(rail, bg=C["rail"])
        pied_rail.pack(side="bottom", fill="x")
        ligne = tk.Frame(pied_rail, bg=C["rail"], cursor="hand2")
        # trait de séparation au-dessus d'« Ajouter à Steam » (Jojo, 12/12/2026) : il sépare les pages des actions
        tk.Frame(pied_rail, bg=C["bord"], height=1).pack(side="top", fill="x", padx=16, pady=(0, 10))
        if not SIMPLE:
            self.construire_themes(pied_rail)            # trois boutons de thème, au-dessus d'« Ajouter à Steam »
        ligne.pack(side="top", fill="x", padx=12, pady=(0, 4))
        tk.Frame(ligne, bg=C["rail"], width=3).pack(side="left", fill="y")
        # logo dessiné dans l'esprit de celui de Steam (deux images : fond de la barre et fond au survol)
        taille_logo = round(20 * self.tk.call("tk", "scaling") / 1.333)
        # le vrai logo, pris dans l'installation de Steam ; notre dessin seulement si on ne le trouve pas
        images = {fond: logo_steam_officiel(taille_logo, C[fond], C["doux"]) or logo_steam(taille_logo, C[fond],
                                                                                          C["doux"])
                  for fond in ("rail", "panneau")}
        ic = tk.Label(ligne, image=images["rail"], bg=C["rail"], borderwidth=0, width=taille_logo + 8)
        # logo + libellé centrés ensemble dans la barre (Jojo, 17/12/2026 : décalé à gauche sous les thèmes) :
        # chacun prend la moitié de la place libre, le logo collé à droite de la sienne, le libellé à gauche
        ic.pack(side="left", padx=(0, 8), pady=9, expand=True, anchor="e")
        lib = tk.Label(ligne, text=self.t("ajouter_steam"), font=P(10, "bold"), bg=C["rail"], fg=C["doux"],
                       anchor="w")
        lib.pack(side="left", expand=True, anchor="w")
        tk.Frame(ligne, bg=C["rail"], width=3).pack(side="right", fill="y")   # pendant du liseré de gauche
        for w in (ligne, ic, lib):
            w.bind("<ButtonRelease-1>", lambda _: self.ajouter_steam())
            w.bind("<Enter>", lambda _, l=(ligne, ic, lib): ([x.configure(bg=C["panneau"]) for x in l],
                                                              ic.configure(image=images["panneau"])))
            w.bind("<Leave>", lambda _, l=(ligne, ic, lib): ([x.configure(bg=C["rail"]) for x in l],
                                                              ic.configure(image=images["rail"])))
        self.entree_steam = (ic, lib)
        self.entree_steam_ligne = ligne
        self.bulles_rail.append((Infobulle(ic, P, "", cote="droite"), self.t("ajouter_steam")))
        bas = self.rail_bas = tk.Frame(pied_rail, bg=C["rail"])
        bas.pack(side="bottom", fill="x", padx=20, pady=18)
        # barre réduite : à la place des réglages du bas, une icône de langue (redéplie la barre) et la version
        reduit = self.rail_bas_reduit = tk.Frame(pied_rail, bg=C["rail"])
        # mises à jour (Jojo, 12/12/2026) : l'icône d'état reste visible en barre réduite ; un clic redéplie la barre
        # sur la zone des mises à jour (avec le bouton « Mettre à jour » s'il y en a une)
        # thème, Steam, mise à jour, langue : même case (44 × 38, comme la ligne Steam), même survol, même écart
        # (Jojo, 17/12/2026)
        def case(texte, fg, action=None):
            cadre = tk.Frame(reduit, bg=C["rail"], height=38, cursor="hand2")
            cadre.pack(fill="x", padx=12, pady=(0, 4))
            cadre.pack_propagate(False)
            lib = tk.Label(cadre, text=texte, font=P.icone(13), fg=fg, bg=C["rail"])
            lib.place(relx=.5, rely=.5, anchor="center")
            for w in (cadre, lib):
                w.bind("<ButtonRelease-1>", lambda _: (action or self.basculer_rail)())
                w.bind("<Enter>", lambda _: [x.configure(bg=C["panneau"]) for x in (cadre, lib)])
                w.bind("<Leave>", lambda _: [x.configure(bg=C["rail"]) for x in (cadre, lib)])
            return cadre, lib
        self.maj_case_reduit, self.maj_icone_reduit = case("", C["doux"])
        self.bulle_maj_reduit = Infobulle(self.maj_icone_reduit, P, "", cote="droite")
        if not MISES_A_JOUR:
            self.maj_case_reduit.pack_forget()
        # version disponible sous l'icône : affichée seulement s'il y en a une (vide, elle laissait un grand trou)
        self.maj_point = tk.Label(reduit, text="", font=P(8, "bold"), fg=C["accent"], bg=C["rail"])
        _, lang = case(icone(P, "langue"), C["doux"])
        Infobulle(lang, P, self.t("langue"), cote="droite")
        # café sous la langue : page Ko-fi directement (Jojo, 18/12/2026)
        import webbrowser
        self.cafe_reduit, cafe = case(icone(P, "cafe"), C["accent"], lambda: webbrowser.open(systeme.URL_KOFI))
        Infobulle(cafe, P, self.t("soutenir_kofi"), cote="droite")
        # mises à jour (refaites, Jojo 12/12/2026) : plus de boîte, alignées sur les entrées de la barre.
        #   [icône d'état]  À jour / v… disponible                ⟳
        #                   v0.9.9.3.9        [Stable | Test]
        #   [ Mise à jour v… ]   (seulement s'il y en a une)
        maj = self.rail_maj = tk.Frame(bas, bg=C["rail"])
        if MISES_A_JOUR:
            maj.pack(fill="x", pady=(0, 18))
        haut_maj = tk.Frame(maj, bg=C["rail"])
        haut_maj.pack(fill="x")
        self.maj_icone = tk.Label(haut_maj, font=P.icone(13), bg=C["rail"], fg=C["doux"], width=2)
        self.maj_icone.pack(side="left", anchor="n", pady=(4, 0))
        textes_maj = tk.Frame(haut_maj, bg=C["rail"])
        textes_maj.pack(side="left", fill="x", expand=True, padx=(8, 0))
        ligne = tk.Frame(textes_maj, bg=C["rail"])
        ligne.pack(fill="x")
        self.maj_etat = tk.Label(ligne, text="…", font=P(10, "bold"), fg=C["doux"], bg=C["rail"], anchor="w")
        self.maj_etat.pack(side="left", fill="x", expand=True)
        rafraichir = tk.Label(ligne, text=icone(P, "rafraichir"), font=P.icone(10), fg=C["doux"], bg=C["rail"],
                              cursor="hand2", padx=7, pady=4, highlightthickness=1,
                              highlightbackground=C["bord"], highlightcolor=C["bord"])
        rafraichir.pack(side="right")
        rafraichir.bind("<ButtonRelease-1>", lambda _: self.executer(self._chercher_maj, lambda r: self._maj_recue(
            r, manuelle=True)))
        rafraichir.bind("<Enter>", lambda _: rafraichir.configure(fg=C["texte"]))
        rafraichir.bind("<Leave>", lambda _: rafraichir.configure(fg=C["doux"]))
        Infobulle(rafraichir, P, self.t("maj_verifier"))
        # canal : deux petits boutons dans un contour, le choisi éclairé (Stable en blanc, Test en ambre)
        self.choix_canal = tk.StringVar(self, "test" if self.versions_test.get() else "stable")
        self.mots_canal = {}
        # toute la largeur de la barre et la hauteur de la liste des langues (Jojo, 12/12/2026 : trop petits)
        canal = tk.Frame(maj, bg=C["rail"], highlightthickness=1, highlightbackground=C["bord"],
                         highlightcolor=C["bord"], padx=2, pady=2)
        canal.pack(fill="x", pady=(12, 0))
        canal.columnconfigure((0, 1), weight=1, uniform="canal")
        for i, valeur in enumerate(("stable", "test")):
            mot = tk.Label(canal, text=self.t(f"seg_{valeur}"), font=P(10, "bold"), bg=C["rail"], cursor="hand2",
                           pady=5)
            mot.grid(row=0, column=i, sticky="ew", padx=(0, 2) if i == 0 else 0)
            mot.bind("<ButtonRelease-1>", lambda _, v=valeur: (self.choix_canal.set(v), self._changer_canal()))
            Infobulle(mot, P, self.t("info_versions_test"))
            self.mots_canal[valeur] = mot
        self.bouton_maj = Bouton(maj, P, "", self._mettre_a_jour, genre="primaire", icone_="maj", centre=True)

        auto = f"{self.t('langue_auto')} ({i18n.LANGUES[self._langue_systeme()]})"
        self.noms_langues = [auto] + list(i18n.LANGUES.values())
        choix = ttk.Combobox(bas, values=self.noms_langues, state="readonly", font=P(10))
        choix.set(auto if self.preference_langue == "auto" else i18n.LANGUES[self.langue])
        choix.pack(fill="x")
        choix.bind("<<ComboboxSelected>>", lambda _: self.changer_langue(choix.current()))
        # « Soutenir sur Ko-fi » sous le choix de langue (Jojo, 18/12/2026), comme la tasse de la barre repliée
        kofi = self.rail_kofi = tk.Frame(bas, bg=C["rail"], cursor="hand2")
        kofi.pack(fill="x", pady=(10, 0))
        # icône + texte centrés ensemble, comme « Ajouter à Steam » : chacun prend la moitié de la place libre
        ick = tk.Label(kofi, text=icone(P, "cafe"), font=P.icone(13), fg=C["accent"], bg=C["rail"], pady=4)
        ick.pack(side="left", padx=(0, 8), expand=True, anchor="e")
        libk = tk.Label(kofi, text=self.t("soutenir_kofi"), font=P(10, "bold"), fg=C["doux"], bg=C["rail"], anchor="w")
        libk.pack(side="left", expand=True, anchor="w")
        for w in (kofi, ick, libk):
            w.bind("<ButtonRelease-1>", lambda _: webbrowser.open(systeme.URL_KOFI))
            w.bind("<Enter>", lambda _, l=(kofi, ick, libk): [x.configure(bg=C["panneau"]) for x in l])
            w.bind("<Leave>", lambda _, l=(kofi, ick, libk): [x.configure(bg=C["rail"]) for x in l])
        pied = tk.Frame(bas, bg=C["rail"])
        pied.pack(fill="x", pady=(12, 0))
        # numéro de version en tout petit, dans le coin en bas à gauche (Jojo, 12/12/2026)
        version = tk.Label(pied, text=f"v{systeme.VERSION}", font=P(8), fg=C["discret"], bg=C["rail"])
        version.pack(side="left")
        version.bind("<Button-1>", lambda _: self._clic_version())
        from .version import PROTOTYPE
        if PROTOTYPE:
            tk.Label(pied, text="PROTOTYPE", font=P(8, "bold"), fg=C["ambre"], bg=C["ambre_fond"], padx=6).pack(
                side="right")
        self._construire_musique(pied, case)
        if systeme.SOUS_LINUX:
            Bouton(bas, P, self.t("quitter"), self.destroy, genre="danger").pack(fill="x", pady=(10, 0))
        self._afficher_maj()
        self._appliquer_rail()
        if self.theme != "aucun":                    # danseur (Halloween) ou traîneau (Noël) dans la place libre
            from .decor import Danseur, Neige, Traineau
            if self.theme == "halloween":
                Danseur(rail).pack(fill="both", expand=True)      # il danse sur le trait de séparation
            elif self._effet_actif() and (not systeme.SOUS_WINDOWS or systeme.SOUS_WINE):   # ailleurs : dans la barre
                Neige(rail).pack(fill="both", expand=True, pady=(8, 8))
            else:
                Traineau(rail).pack(fill="both", expand=True, pady=(0, 8))
        elif not SIMPLE:                             # sans thème : le duel survivant / zombie (Jojo, 17/12/2026)
            from .decor import Duel
            Duel(rail).pack(fill="both", expand=True, pady=(0, 8))

    # ------------------------------------------------------------------ musique de fond (Jojo, 23/12/2026)
    def _construire_musique(self, pied, case):
        """Haut-parleur (activer / couper) et petite barre de volume, sous Ko-fi ; barre repliée : le haut-parleur."""
        from . import musique
        from .widgets import Volume
        P, m = self.P, self.musique
        if SIMPLE and musique.miniaudio:             # pas de musique : la barre règle les aperçus de Sons et musiques
            hp = tk.Label(pied, text=icone(P, "son" if m.volume() else "muet"), font=P.icone(11), bg=C["rail"],
                          fg=C["doux"], width=2)

            def regler(n, garder=True):
                m.regler_volume(n, garder)
                hp.configure(text=icone(P, "son" if n else "muet"))
            volume = Volume(pied, m.volume(), regler, lambda: None)
            volume.actif(True)
            volume.pack(side="right")
            hp.pack(side="right", padx=(0, 4))
            Infobulle(volume, P, self.t("apercus_volume"))
        if not musique.possible():
            return
        volume = Volume(pied, m.volume(), m.regler_volume,
                        lambda: m.active() or m.pause or basculer())      # aperçu en cours : la musique reste coupée
        volume.pack(side="right")
        hp = tk.Label(pied, font=P.icone(11), bg=C["rail"], cursor="hand2", width=2)
        hp.pack(side="right", padx=(0, 4))
        cadre, hp_reduit = case("", C["doux"], lambda: basculer())
        bulles = [Infobulle(hp, P, ""), Infobulle(hp_reduit, P, "", cote="droite")]
        Infobulle(volume, P, self.t("musique_volume"))

        def peindre():
            oui = m.active()
            for l in (hp, hp_reduit):
                l.configure(text=icone(P, "son" if oui else "muet"), fg=C["doux"] if oui else C["discret"])
            for b in bulles:
                b.texte = self.t("musique_couper" if oui else "musique_activer")
            volume.actif(oui)

        def basculer():
            m.activer(not m.active())
            peindre()
        hp.bind("<ButtonRelease-1>", lambda _: basculer())
        peindre()

    def destroy(self):
        if getattr(self, "musique", None):
            self.musique.fermer()
        super().destroy()

    # ------------------------------------------------------------------ thèmes de saison (Jojo, 16-17/12/2026)
    def _theme_effectif(self):
        """Thème au lancement. Un choix fait pendant la période en cours est gardé ; sinon la saison décide
        (Halloween du 10/10 au 2/11, Noël du 1/12 au 6/01), sauf si le joueur a déjà refusé ce thème (« Aucun thème »
        pendant sa saison) : il ne revient plus tout seul, seulement s'il le rechoisit."""
        if SIMPLE:
            return "aucun"
        import datetime
        jour = datetime.date.today()
        if self.prefs.get("theme_choisi") and self.prefs.get("theme_choisi_saison") == theme.id_saison(jour):
            return self.prefs.get("theme_choisi")
        saison = theme.saison(jour)
        refuses = set(filter(None, (self.prefs.get("themes_refuses") or "").split(",")))
        return saison if saison and saison not in refuses else "aucun"

    def _effet_possible(self):
        """Le thème a-t-il un effet qui tombe ? Noël : neige (partout) ; Halloween : sang (Windows seulement)."""
        if self.theme == "noel":
            return True
        return self.theme == "halloween" and systeme.SOUS_WINDOWS and not systeme.SOUS_WINE

    def _effet_actif(self):
        return self.prefs.get(f"effet_{self.theme}") != "0"   # activé tant que le joueur ne l'a pas coupé

    def choisir_effet(self, oui):
        """Boutons sous les thèmes : neige (Noël) ou sang (Halloween) oui / non, gardé pour chaque thème."""
        if oui == self._effet_actif():
            return
        self.prefs.set(f"effet_{self.theme}", "1" if oui else "0")
        if not systeme.SOUS_WINDOWS or systeme.SOUS_WINE:
            self._reconstruire()                     # neige dans la barre latérale : elle remplace le traîneau
            return
        self._regler_neige()                         # seulement l'effet et ses deux boutons : rien d'autre ne change
        for w in self.rail_themes.winfo_children():
            w.destroy()
        self._remplir_themes(self.rail_themes)
        self._ajuster_rail_bientot()
        self.update_idletasks()

    def _regler_neige(self):
        """Neige ou sang sur toute la fenêtre (Windows) : garde l'effet en cours s'il est bon, sinon le coupe ou le lance."""
        voulu = self._effet_possible() and self._effet_actif() and systeme.SOUS_WINDOWS and not systeme.SOUS_WINE
        neige = getattr(self, "neige", None)
        if neige and not (voulu and neige.actif and neige.sang == (self.theme == "halloween")):
            neige.fermer()
            self.neige = None
        if voulu and not self.neige:
            self.after(90, self._lancer_neige)

    def _lancer_neige(self):
        if not self._effet_possible() or not self._effet_actif() or self.neige:
            return
        try:
            from .decor import NeigeFenetre
            self.neige = NeigeFenetre(self, sang=self.theme == "halloween")
        except Exception:
            self.neige = None                        # pas de neige plutôt qu'une erreur

    def construire_themes(self, parent):
        """Rangée « THÈME » (barre dépliée) et, barre repliée, un bouton qui déplie la barre pour la montrer."""
        from .decor import icone_theme
        P = self.P
        cadre = self.rail_themes = tk.Frame(parent, bg=C["rail"])
        cadre.pack(side="top", fill="x", padx=20, pady=(0, 12))
        self._remplir_themes(cadre)
        # barre repliée (Jojo, 17/12/2026) : icône du thème en cours (palette sans thème) ; un clic déplie la barre
        taille = round(20 * self.tk.call("tk", "scaling") / 1.333)
        icone_ = "palette" if self.theme == "aucun" else self.theme
        images = {f: icone_theme(icone_, taille, C[f]) for f in ("rail", "panneau")}
        # même construction que la ligne « Ajouter à Steam » : même case au survol (Jojo : la citrouille était plus
        # petite que Steam)
        r = self.rail_themes_reduit = tk.Frame(parent, bg=C["rail"], cursor="hand2")
        ic = tk.Label(r, image=images["rail"], bg=C["rail"], borderwidth=0, width=taille + 8)
        ic.pack(expand=True, pady=9)
        for w in (r, ic):
            w.bind("<ButtonRelease-1>", lambda _: self.basculer_rail())
            w.bind("<Enter>", lambda _: (r.configure(bg=C["panneau"]), ic.configure(bg=C["panneau"],
                                                                                     image=images["panneau"])))
            w.bind("<Leave>", lambda _: (r.configure(bg=C["rail"]), ic.configure(bg=C["rail"], image=images["rail"])))
        self.bulles_rail.append((Infobulle(ic, P, "", cote="droite"), self.t("theme")))

    def _remplir_themes(self, cadre):
        from .decor import icone_theme
        P = self.P
        tk.Label(cadre, text=self.t("theme").upper(), font=P(8, "bold"), fg=C["discret"], bg=C["rail"],
                 anchor="w").pack(fill="x", pady=(0, 6))
        boutons = tk.Frame(cadre, bg=C["rail"], highlightthickness=1, highlightbackground=C["bord"],
                           highlightcolor=C["bord"], padx=2, pady=2)
        boutons.pack(fill="x")
        boutons.columnconfigure((0, 1, 2), weight=1, uniform="theme")
        taille = round(18 * self.tk.call("tk", "scaling") / 1.333)
        for i, nom in enumerate(("aucun", "halloween", "noel")):
            choisi = nom == self.theme
            fond = C["panneau"] if choisi else C["rail"]
            b = tk.Label(boutons, image=icone_theme(nom, taille, fond), bg=fond, cursor="hand2", pady=5,
                         highlightthickness=1 if choisi else 0, highlightbackground=C["accent"],
                         highlightcolor=C["accent"])
            b.grid(row=0, column=i, sticky="ew", padx=(0, 2) if i < 2 else 0)
            b.bind("<ButtonRelease-1>", lambda _, n=nom: self.choisir_theme(n))
            Infobulle(b, P, self.t(f"theme_{nom}"))
        if self._effet_possible():                   # effet qui tombe : oui / non (Jojo, 17/12/2026)
            mot = "neige" if self.theme == "noel" else "sang"
            effets = tk.Frame(cadre, bg=C["rail"], highlightthickness=1, highlightbackground=C["bord"],
                              highlightcolor=C["bord"], padx=2, pady=2)
            effets.pack(fill="x", pady=(6, 0))
            effets.columnconfigure((0, 1), weight=1, uniform="effet")
            actif = self._effet_actif()
            # icônes comme les thèmes (Jojo) : l'effet qui tombe, puis le même sous un panneau d'interdiction
            for i, (oui, cle, icone_) in enumerate(((True, f"effet_{mot}", mot),
                                                    (False, f"effet_sans_{mot}", f"{mot}_non"))):
                choisi = oui == actif
                fond = C["panneau"] if choisi else C["rail"]
                b = tk.Label(effets, image=icone_theme(icone_, taille, fond), bg=fond, cursor="hand2", pady=5,
                             highlightthickness=1 if choisi else 0, highlightbackground=C["accent"],
                             highlightcolor=C["accent"])
                b.grid(row=0, column=i, sticky="ew", padx=(0, 2) if i == 0 else 0)
                b.bind("<ButtonRelease-1>", lambda _, o=oui: self.choisir_effet(o))
                Infobulle(b, P, self.t(cle))

    def choisir_theme(self, nom):
        """Choix du joueur : gardé pour la période en cours ; « Aucun thème » pendant une saison = ce thème est
        refusé (il ne s'activera plus tout seul) ; choisir un thème le retire des refus."""
        import datetime
        if nom == self.theme:
            return
        refuses = set(filter(None, (self.prefs.get("themes_refuses") or "").split(",")))
        if nom == "aucun" and self.theme == theme.saison(datetime.date.today()):
            refuses.add(self.theme)              # thème de la saison en cours retiré : refusé pour les prochaines
        refuses.discard(nom)
        self.prefs.set("themes_refuses", ",".join(sorted(refuses)))
        self.prefs.set("theme_choisi", nom)
        self.prefs.set("theme_choisi_saison", theme.id_saison(datetime.date.today()))
        self.theme = nom
        theme.appliquer_palette(nom)
        theme.appliquer(self, self.P)
        self._reconstruire()
        self.musique.actualiser()                # chaque thème a sa musique

    def _reconstruire(self):
        """Refait toute l'interface (thème ou langue) sans clignotement : la nouvelle est préparée derrière l'ancienne,
        sous une photo de la fenêtre, puis tout apparaît d'un coup."""
        page, ancienne = self.page, self.racine      # les choix vivent dans le modèle : rien n'est perdu
        cliche = self._cliche()
        try:
            self.pages, self.page = {}, None
            self.construire()
            self._peindre_entete()
            self._afficher_maj()
            self.afficher(page)
            self.update_idletasks()
        finally:
            ancienne.destroy()
            self.update_idletasks()
            if cliche:
                self.after(70, cliche.retirer)
        self.after(1500, self._precharger)
        theme.barre_titre_sombre(self)               # barre de titre à la couleur du nouveau thème

    def _cliche(self):
        if not systeme.SOUS_WINDOWS or systeme.SOUS_WINE or not self.winfo_viewable() or self.state() == "iconic":
            return None
        try:
            from .decor import Cliche
            return Cliche(self)
        except Exception:
            return None                              # au pire, l'interface se redessine sous les yeux

    def basculer_rail(self):
        self.prefs.set("rail_reduit", "0" if self.prefs.get("rail_reduit") == "1" else "1")
        self._appliquer_rail()

    def _largeur_rail(self):
        """Largeur de la barre dépliée : 232, ou plus si un nom de page (avec son cadenas) n'y tient pas (espagnol,
        portugais : Nico, 23/12/2026). Marges : 24 autour des lignes, 57 pour le liseré et l'icône (le logo et le nom de
        l'appli commencent aussi après)."""
        mesure = tkfont.Font(self, font=self.P.icone(9)).measure("\uE72E") + 26
        return max([232, 24 + 57 + self.rail_marque.winfo_reqwidth()] + [24 + 57 + lib.winfo_reqwidth() + (mesure if nom in VERROUILLEES else 4)
                            for nom, (_, _, _, lib, _) in self.entrees.items()])

    def _appliquer_rail(self):
        """Barre latérale dépliée (icônes + noms + réglages) ou réduite à ses icônes (choix mémorisé)."""
        self._rail_entier()
        reduit = self.prefs.get("rail_reduit") == "1"
        self.rail.configure(width=68 if reduit else self._largeur_rail())
        self.rail_bouton.pack_configure(padx=(6, 0) if reduit else (15, 8))    # au-dessus des icônes
        if reduit:
            if not SIMPLE:
                self.rail_themes.pack_forget()       # barre repliée : un seul bouton, qui déplie la barre
            if not SIMPLE and not self.rail_themes_reduit.winfo_manager():
                self.rail_themes_reduit.pack(side="top", fill="x", padx=12, pady=(0, 4), before=self.entree_steam_ligne)
            self.rail_marque.pack_forget()
            self.rail_bas.pack_forget()
            self.rail_bas_reduit.pack(side="bottom", fill="x", pady=(0, 12))
        else:
            if not SIMPLE:
                self.rail_themes_reduit.pack_forget()
            if not SIMPLE and not self.rail_themes.winfo_manager():
                self.rail_themes.pack(side="top", fill="x", padx=20, pady=(0, 12), before=self.entree_steam_ligne)
            self.rail_marque.pack(side="left")
            self.rail_bas_reduit.pack_forget()
            self.rail_bas.pack(side="bottom", fill="x", padx=20, pady=18)
        for nom, (ligne, barre, ic, lib, cadenas) in self.entrees.items():
            if reduit:
                lib.pack_forget()
                cadenas.pack_forget()
                ic.case.pack_configure(padx=0, expand=True)                   # icône centrée dans la barre
            else:
                ic.case.pack_configure(padx=(12, 8), expand=False)
                if nom in VERROUILLEES:
                    cadenas.pack(side="right", padx=10)
                lib.pack(side="left", fill="x", expand=True)
        ic, lib = self.entree_steam
        if reduit:
            lib.pack_forget()
            ic.pack_configure(padx=0, expand=True, anchor="center")
        else:
            ic.pack_configure(padx=(0, 8), expand=True, anchor="e")
            lib.pack(side="left", expand=True, anchor="w")
        for bulle, texte in self.bulles_rail:          # nom de la page en bulle quand il n'est plus écrit
            bulle.cacher()
            bulle.texte = texte if reduit else ""
        self._ajuster_rail_bientot()

    # Petite fenêtre (28/12/2026) : le bas de la barre (langue, mises à jour, volume) était coupé sous 760 pixels de haut
    def _ajuster_rail_bientot(self):
        if self.rail_attente is None:
            self.rail_attente = self.after_idle(self._ajuster_rail)

    def _ajuster_rail(self):
        """Barre trop haute pour la fenêtre : on resserre les lignes, puis on cache le moins utile d'abord, jusqu'à ce que
        tout tienne. Tout revient dès qu'il y a la place."""
        self.rail_attente = None
        rail = self.rail
        if not rail.winfo_exists() or not rail.winfo_ismapped():
            return
        self._rail_entier()
        place = rail.winfo_height()
        if self._hauteur_rail() <= place:
            return
        self._serrer_rail(True)
        reduit = self.prefs.get("rail_reduit") == "1"
        themes = [] if SIMPLE else [self.rail_themes_reduit] if reduit else [self.rail_themes.winfo_children()[0]]
        # Ko-fi est aussi dans la page « Aider le projet » ; Steam ne sert qu'une fois
        moins_utiles = themes + ([self.cafe_reduit] if reduit else [self.rail_kofi] + ([] if SIMPLE else [self.rail_themes])) + [
            self.entree_steam_ligne]
        for w in moins_utiles:
            if self._hauteur_rail() <= place:
                return
            if w.winfo_manager():
                voisins = w.master.pack_slaves()
                suivant = voisins[voisins.index(w) + 1:][:1]
                self.rail_caches.append((w, {k: v for k, v in w.pack_info().items() if k != "in"}, suivant))
                w.pack_forget()

    def _hauteur_rail(self):
        self.rail.update_idletasks()
        lignes = [self.rail_haut] + [e[2].ligne for e in self.entrees.values()]
        marges = 0
        for w in lignes:
            y = w.pack_info()["pady"]
            marges += sum(y) if isinstance(y, tuple) else 2 * int(y)
        return marges + sum(w.winfo_reqheight() for w in lignes) + self.rail_pied.winfo_reqheight()

    def _serrer_rail(self, oui):
        if oui == self.rail_serre:
            return
        self.rail_serre = oui
        self.rail_haut.pack_configure(pady=(8, 8) if oui else (18, 22))
        for e in self.entrees.values():
            e[2].case.pack_configure(pady=2 if oui else 6)
        if self.rail_bas.winfo_manager():
            self.rail_bas.pack_configure(pady=8 if oui else 18)
        if self.rail_maj.winfo_manager():
            self.rail_maj.pack_configure(pady=(0, 8 if oui else 18))
        if not SIMPLE and self.rail_themes.winfo_manager():
            self.rail_themes.pack_configure(pady=(0, 6 if oui else 12))

    def _rail_entier(self):
        """Remet tout ce qui a été caché ou resserré."""
        while self.rail_caches:
            w, info, suivant = self.rail_caches.pop()
            if w.winfo_exists():
                suivant = [s for s in suivant if s.winfo_exists() and s.winfo_manager()]
                w.pack(**info, **({"before": suivant[0]} if suivant else {}))
        self._serrer_rail(False)

    def construire_entete(self, parent):
        P = self.P
        e = tk.Frame(parent, bg=C["fond"])
        e.pack(fill="x", padx=32, pady=(26, 18))
        droite = tk.Frame(e, bg=C["fond"])
        droite.pack(side="right", anchor="n")             # placé d'abord : le sous-titre ne le pousse jamais
        gauche = tk.Frame(e, bg=C["fond"])
        gauche.pack(side="left", fill="x", expand=True, padx=(0, 20))
        ligne_titre = tk.Frame(gauche, bg=C["fond"])
        ligne_titre.pack(anchor="w")
        # icône de la page (la même que dans la barre latérale), à gauche du titre
        case, self.icone_titre = case_icone(ligne_titre, P, "accueil", 20, 40, 36, fg=C["accent"], bg=C["fond"])
        case.pack(side="left", padx=(0, 12), pady=(4, 0))
        self.titre = tk.Label(ligne_titre, font=P(22, "bold", titre=True), fg=C["texte"], bg=C["fond"], anchor="w")
        self.titre.pack(side="left")
        self.sous_titre = tk.Label(gauche, font=P(10), fg=C["discret"], bg=C["fond"], anchor="w", justify="left")
        self.sous_titre.pack(fill="x", pady=(2, 0))
        self.sous_titre.bind("<Configure>", lambda ev: self.sous_titre.configure(wraplength=max(ev.width, 100)))
        # contour visible : sans lui, la tuile sombre paraît plus petite que le bouton rouge (même hauteur pourtant)
        etat = tk.Frame(droite, bg=C["panneau"], padx=14, pady=7, highlightthickness=1,
                        highlightbackground=C["bord"], highlightcolor=C["bord"])
        etat.pack(side="left", fill="y", padx=(0, 12))
        self.puce_dll = Pastille(etat, P, self.t("recherche_jeu"), "chargement")
        self.puce_dll.pack(side="left")
        self.puce_seed = Pastille(etat, P)
        self.puce_seed.pack(side="left", padx=(16, 0))
        # tuile à part : partie Archipelago activée ou non (Jojo, 22/12/2026) ; clic : page Archipelago
        self.tuile_ap = tk.Frame(droite, bg=C["panneau"], padx=14, pady=7, highlightthickness=1, cursor="hand2",
                                 highlightbackground=C["bord"], highlightcolor=C["bord"])
        self.tuile_ap.pack(side="left", fill="y", padx=(0, 12))
        self.puce_ap = Pastille(self.tuile_ap, P)
        self.puce_ap.pack(side="left")
        self.bulle_ap = Infobulle(self.tuile_ap, P, "")
        for w in (self.tuile_ap, self.puce_ap, self.puce_ap.point, self.puce_ap.texte_):
            w.bind("<ButtonRelease-1>", lambda _: self.afficher("archipelago"))
        self.bouton_jouer = Bouton(droite, P, self.t("lancer_jeu"), self.lancer_jeu, genre="primaire",
                                   icone_="jouer")
        self.bouton_jouer.pack(side="left", fill="y")      # même hauteur que la carte d'état
        self.entete, self.entete_droite, self.tuile_etat = e, droite, etat
        e.bind("<Configure>", lambda _: self.peindre_archipelago())
        self.peindre_archipelago()

    def peindre_archipelago(self):
        """Tuile Archipelago de l'en-tête (rappelée par la page Archipelago à chaque changement)."""
        ap = vars(self).get("ap") or {}                 # créé seulement quand la page Archipelago a été ouverte
        en_cours, actif = ap.get("client") is not None, self.prefs.get("ap_auto") == "1"
        cle, ton = ("ap_etat_connexion", "alerte") if en_cours else ("ap_tuile_active", "ok") if actif else (
            "ap_tuile_inactive", "neutre")
        complet = f"Archipelago : {self.t(cle)}" if en_cours else self.t(cle)
        niveau = self._ap_niveau = self._niveau_entete(complet)
        self.puce_ap.regler((complet, "Archipelago", icone(self.P, "archipelago"), "Archipelago")[niveau], ton)
        self.puce_ap.texte_.configure(font=self.P.icone(12) if niveau == 2 else self.P(10, "bold"))
        joueur = f"{self.prefs.get('ap_joueur') or ''}  ·  {self.prefs.get('ap_serveur') or ''}" if actif else ""
        self.bulle_ap.texte = "\n".join(x for x in (complet if niveau else "", joueur) if x)
        # très étroit : les tuiles et le bouton passent sur leur propre ligne, au-dessus du titre
        if (niveau == 3) != (self.entete_droite.pack_info()["side"] == "top"):
            self.entete_droite.pack_configure(side="top" if niveau == 3 else "right", anchor="e" if niveau == 3 else "n",
                                              pady=(0, 10) if niveau == 3 else 0)

    def _niveau_entete(self, complet):
        """Place de la tuile Archipelago, selon la largeur : 0 texte entier, 1 « Archipelago », 2 icône seule,
        3 rien ne tient à côté du titre. Calculé sur le titre le plus long : rien ne bouge d'une page à l'autre."""
        largeur = self.entete.winfo_width()
        if largeur <= 1:                                       # pas encore affiché
            return 0
        titre = tkfont.Font(font=self.titre.cget("font"))
        gras = tkfont.Font(font=self.P(10, "bold"))
        reste = largeur - 56 - 20 - max(titre.measure(self.t(c)) for c in TITRES.values()) - 8
        reste -= self.tuile_etat.winfo_reqwidth() + self.bouton_jouer.winfo_reqwidth() + 24
        cadre = 30 + self.puce_ap.point.winfo_reqwidth() + 10
        for n, w in enumerate((gras.measure(complet), gras.measure("Archipelago"), 24)):
            if cadre + w <= reste:
                return n
        return 3

    # ------------------------------------------------------------------ navigation
    def _clic_version(self):
        import time
        maintenant = time.monotonic()
        clics = [c for c in getattr(self, "_clics_version", []) if maintenant - c < 3] + [maintenant]
        self._clics_version = clics
        if len(clics) < 7:
            return
        self._clics_version = []
        actif = self.prefs.get("mode_dev") != "1"
        self.prefs.set("mode_dev", "1" if actif else "0")
        self.toast(self.t("dev_active" if actif else "dev_desactive"), "alerte" if actif else "ok")
        page = self.pages.get("qualite")
        if page is not None and hasattr(page, "afficher_mode_dev"):
            page.afficher_mode_dev()

    def afficher(self, nom):
        if self._bloquee(nom):
            if nom == "generer" and self.etat.releve and self.etat.pret:
                self.toast(self.t("generer_bloque_releve"), "alerte")
                nom = "projet"
            else:
                self.toast(i18n.sans_pastille(self.t("badge_origine" if self.etat.trouve else "badge_jeu_introuvable")),
                           "alerte")
                nom = "accueil"
        if self.page in self.pages:
            self.pages[self.page].pack_forget()
        self.page = nom
        if nom not in self.pages:
            from . import pages
            self.pages[nom] = pages.creer(nom, self.zone, self)
            self.pages[nom].etat_change(self.etat)
        self.pages[nom].pack(fill="both", expand=True)
        self.pages[nom].a_l_affichage()
        self.titre.configure(text=self.t(TITRES[nom]))
        self.icone_titre.icone(nom)
        sous = self.pages[nom].sous_titre()
        self.sous_titre.configure(text=sous)
        if sous and not self.sous_titre.winfo_manager():
            self.sous_titre.pack(fill="x", pady=(2, 0))
        elif not sous:
            self.sous_titre.pack_forget()           # pas de ligne vide sous le titre
        for n in PAGES:
            self._peindre_entree(n, False)

    def _peindre_entree(self, nom, survol):
        ligne, barre, ic, lib, cadenas = self.entrees[nom]
        choisi = nom == self.page
        bloque = self._bloquee(nom)
        fond = C["panneau"] if choisi else (C["panneau"] if survol else C["rail"])
        for w in (ligne, ic, ic.case, lib, cadenas):
            w.configure(bg=fond)
        barre.configure(bg=C["accent"] if choisi else fond)
        ic.configure(fg=C["accent"] if choisi else (C["grise"] if bloque else C["doux"]))
        lib.configure(fg=C["texte"] if choisi else (C["grise"] if bloque else C["doux"]))
        cadenas.configure(text="" if bloque and self.P.icones else ("•" if bloque else ""))

    def _peindre_rail(self):
        for n in PAGES:
            self._peindre_entree(n, False)

    def _peindre_entete(self):
        e, t = self.etat, self.t
        if not e.trouve:
            self.puce_dll.regler(i18n.sans_pastille(t("badge_jeu_introuvable")).split(":")[0], "danger")
        elif e.dll == "ok":
            self.puce_dll.regler(i18n.sans_pastille(t("badge_installe")), "ok")
        elif e.dll in ("ancienne", "etrangere"):
            self.puce_dll.regler(i18n.sans_pastille(t("badge_dll_ancienne" if e.dll == "ancienne"
                                                      else "badge_autre_dll")).split("(")[0], "alerte")
        else:
            self.puce_dll.regler(i18n.sans_pastille(t("badge_origine")).split("(")[0].strip(), "alerte")
        if e.seed:
            self.puce_seed.regler(i18n.sans_pastille(t("badge_seed", graine=e.seed[0], armes="")), "ok")
        else:
            self.puce_seed.regler(i18n.sans_pastille(t("badge_aucune_seed")), "neutre")
        self.musique.en_pause(bool(e.tourne))            # silence pendant le jeu
        if e.tourne:
            self.bouton_jouer.texte(self.t("jeu_tourne"))
            self.bouton_jouer.actif(False)
            self._guetter_fin_du_jeu()
        else:
            self.bouton_jouer.texte(self.t("lancer_jeu"))
            self.bouton_jouer.actif(e.trouve)
        self.peindre_archipelago()                       # la place restante dépend des textes ci-dessus

    # ------------------------------------------------------------------ langue
    def _langue_systeme(self):
        import textes
        return textes.langue_systeme()

    def changer_langue(self, index):
        preference = "auto" if index <= 0 else i18n.ORDRE[index - 1]
        code = self._langue_systeme() if preference == "auto" else preference
        self.prefs.set("langue", preference)
        if code == self.langue:
            self.preference_langue = preference
            return
        self.preference_langue, self.langue = preference, code
        self.P = theme.Polices(code)
        theme.appliquer(self, self.P)
        self._textes_discord()
        self._reconstruire()

    # ------------------------------------------------------------------ jeu
    def lancer_jeu(self):
        if systeme.jeu_lance():
            self.toast(self.t("jeu_deja_lance"), "alerte")
            return
        import qualite_vie
        systeme.ouvrir("steam://rungameid/" + qualite_vie.ID_STEAM)
        self.toast(self.t("lancer_jeu") + "…", "ok")
        self.after(8000, self.actualiser_etat)

    def _guetter_fin_du_jeu(self):
        """Jeu lancé : vérifie toutes les 3 s s'il tourne encore ; à sa fermeture, l'état est relu et le bouton
        « Lancer le jeu » revient (Nico et Nefer, 18/12/2026 : il restait sur « Jeu en cours » après la fermeture,
        impossible de relancer)."""
        if getattr(self, "_guet_jeu", False):
            return
        self._guet_jeu = True

        def verifier():
            self.executer(systeme.jeu_lance, resultat)

        def resultat(tourne):
            if tourne is True:
                self.after(3000, verifier)
            else:
                self._guet_jeu = False
                self.actualiser_etat()
        self.after(3000, verifier)

    def ajouter_steam(self):
        """Ajoute l'appli à Steam comme jeu hors Steam, avec ses images (steam_raccourci.py de l'appli)."""
        if systeme.SOUS_WINE:
            self.toast(self.t("steam_version_linux"), "alerte")
            return
        import steam_raccourci
        try:
            steam_raccourci.ajouter(str(systeme.POINT_ENTREE), lambda nom: systeme.ressource(nom))   # cette appli
        except RuntimeError as e:
            self.toast(self.t(str(e)), "alerte")
            return
        except (OSError, ValueError) as e:
            self.toast(self.t("steam_erreur", e=e), "danger")
            return
        self.toast(self.t("steam_ajoute"), "ok")

    # ------------------------------------------------------------------ mises à jour
    def _chercher_maj(self):
        """(fil) Demande à GitHub les dernières versions (stable et de test) ; supprime d'abord les restes d'une
        mise à jour précédente (programme .ancien / .nouveau)."""
        import mise_a_jour
        mise_a_jour.nettoyer()
        return mise_a_jour.chercher_tout(systeme.VERSION)

    def _maj_recue(self, r, manuelle=False):
        if getattr(self, "telechargement", False):
            return                                   # téléchargement en cours : on ne touche pas au bouton
        if isinstance(r, Exception) or r is None:
            self.maj_hors_ligne = True
            minutes = self._attente_github()
            if minutes and not getattr(self, "_maj_reprise", None):       # nouvel essai dès que GitHub l'accepte
                def reprendre():
                    self._maj_reprise = None
                    self.executer(self._chercher_maj, self._maj_recue)
                self._maj_reprise = self.after(minutes * 60000, reprendre)
            self._afficher_maj()
            if manuelle:
                self.toast(self.t("maj_limite_note", n=minutes) if minutes else self.t("maj_hors_ligne"), "alerte")
            return
        self.maj_hors_ligne = False
        self.resultat_maj = r
        if self.prefs.get("versions_test") is None and r.get("locale_test"):
            self.choix_canal.set("test")
            self.versions_test.set(True)
        self._afficher_maj()
        if manuelle and not self._maj_courante():
            self.toast(self.t("maj_a_jour"), "ok")

    @staticmethod
    def _attente_github():
        """Minutes à attendre quand GitHub a refusé (trop de demandes dans l'heure), 0 sinon."""
        import time

        import mise_a_jour
        reste = mise_a_jour.limite_jusqu_a - time.time()
        return int(reste // 60) + 1 if reste > 0 else 0

    def _verif_reguliere(self):
        if not getattr(self, "telechargement", False):
            self.executer(self._chercher_maj, self._maj_recue)
        self.after(VERIF_MAJ_MS, self._verif_reguliere)

    def _changer_canal(self):
        self.versions_test.set(self.choix_canal.get() == "test")
        self.prefs.set("versions_test", "1" if self.versions_test.get() else "0")
        self._afficher_maj()

    def _maj_courante(self):
        r = self.resultat_maj
        return r and (r["test"] if self.versions_test.get() else r["stable"])

    def _afficher_maj(self):
        """Icône, texte et bouton de la zone des mises à jour, selon la dernière réponse de GitHub et le canal."""
        if not MISES_A_JOUR:
            return
        maj = self._maj_courante()
        for valeur, mot in self.mots_canal.items():
            choisi = valeur == self.choix_canal.get()
            mot.configure(fg=(C["ambre"] if valeur == "test" else C["texte"]) if choisi else C["grise"],
                          bg=C["panneau"] if choisi else C["rail"])
        if maj:
            couleur = C["ambre"] if maj.get("test") else C["accent"]
            self.maj_icone.configure(text=icone(self.P, "maj"), fg=couleur)
            self.maj_icone_reduit.configure(text=icone(self.P, "maj"), fg=couleur)
            self.bulle_maj_reduit.texte = self.t("maj_test_disponible" if maj.get("test") else "maj_disponible",
                                                 version=maj["version"])
            self.maj_etat.configure(text=f"v{maj['version']}", fg=couleur)
            self.bouton_maj.texte(self.t("maj_installer"))       # la version est déjà écrite juste au-dessus
            self.bouton_maj.genre_("ambre" if maj.get("test") else "primaire")
            self.bouton_maj.pack(fill="x", pady=(14, 0))
            self.maj_point.configure(text=f"● v{maj['version']}", fg=couleur)
            self.maj_point.pack(after=self.maj_case_reduit, pady=(0, 6))
        else:
            if getattr(self, "maj_hors_ligne", False) and not self.resultat_maj:
                attente = self._attente_github()
                icone_, texte, couleur = (("rafraichir", self.t("maj_limite"), C["ambre"]) if attente else
                                          ("alerte", self.t("maj_hors_ligne"), C["ambre"]))
            elif self.resultat_maj:
                icone_, texte, couleur = "ok", self.t("maj_a_jour"), C["ok"]
            else:
                icone_, texte, couleur = "rafraichir", "…", C["discret"]
            self.maj_icone.configure(text=icone(self.P, icone_), fg=couleur)
            self.maj_icone_reduit.configure(text=icone(self.P, icone_), fg=couleur)
            self.bulle_maj_reduit.texte = texte if texte != "…" else self.t("maj_verifier")
            self.maj_etat.configure(text=texte, fg=C["texte"] if self.resultat_maj else C["doux"])
            self.bouton_maj.pack_forget()
            self.maj_point.configure(text="")
            self.maj_point.pack_forget()
        self._ajuster_rail_bientot()

    def _mettre_a_jour(self):
        """Comme l'appli actuelle (mise_a_jour.py) : l'exe compilé se télécharge, se remplace et se relance ;
        lancée depuis Python, l'appli propose d'ouvrir la page de la version."""
        import mise_a_jour
        from .widgets import dialogue
        info, cible = self._maj_courante(), mise_a_jour.programme_actuel()
        if not info:
            return
        page = info.get("page") or systeme.URL_DEPOT + "/releases/latest"
        if not cible:
            if dialogue(self, self.t("maj_installer"), self.t("maj_page", version=info["version"],
                                                               actuelle=systeme.VERSION),
                        self.t("maj_installer"), self.t("annuler"), "ok"):
                webbrowser.open(page)
            return
        if not dialogue(self, self.t("maj_installer"), self.t("maj_confirmer", version=info["version"],
                                                               actuelle=systeme.VERSION),
                        self.t("maj_installer"), self.t("annuler"), "ok"):
            return
        self.telechargement = True
        self.bouton_maj.actif(False)
        self.bouton_maj.texte(self.t("maj_telechargement", pct=0))

        def progres(fraction):                       # (fil) : passe par la file, jamais d'appel Tk direct
            self.file.put((lambda pct: self.bouton_maj.texte(self.t("maj_telechargement", pct=pct)),
                           int(fraction * 100)))

        def fin(r):
            if isinstance(r, Exception):
                return self._echec_maj(r, page)
            try:
                mise_a_jour.remplacer_et_relancer(r, cible)
            except Exception as e:
                return self._echec_maj(e, page)
            self.destroy()                            # le nouveau programme vient d'être lancé
        self.executer(mise_a_jour.telecharger, fin, info, cible, progres)

    def _echec_maj(self, erreur, page):
        from .widgets import dialogue
        self.telechargement = False
        self.bouton_maj.actif(True)
        self._afficher_maj()
        if dialogue(self, self.t("maj_installer"), self.t("maj_erreur", e=erreur), "GitHub", self.t("annuler")):
            webbrowser.open(page)


def client_invisible():
    """Mode --archipelago (lancé par la DLL, ligne ClientArchipelago= de randomizer.ini, ou par l'option de lancement
    Steam sous Linux) : client Archipelago sans fenêtre, comme client_invisible() de l'appli actuelle, avec les mêmes
    préférences (ap_auto, ap_serveur, ap_joueur, ap_mdp, ap_dossier, ap_deathlink, langue)."""
    import json
    import client_archipelago
    import textes
    chemin = systeme.ressource(client_archipelago.FICHIER_DONNEES)
    try:
        donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
    except (OSError, TypeError, ValueError):
        return 1
    preferences = systeme.Preferences()
    prefs = preferences.tout()
    langue = prefs.get("langue", "auto")
    if langue == "auto" or langue not in textes.LANGUES:
        langue = textes.langue_systeme()
    return client_archipelago.mode_automatique(prefs, donnees, langue, garder=preferences.set,
                                               apres_connexion=systeme.finir_activation_archipelago)


def lancer():
    if "--archipelago" in sys.argv:
        sys.exit(client_invisible())
    Application().mainloop()
