"""Qualité de vie : réglages d'affichage du jeu (config.ini) et confort en jeu (randomizer.ini), en lignes de
réglages. La recherche de config.ini et la liste des modes d'écran se font dans un fil (relue à chaque visite)."""
import sys
import tkinter as tk
from tkinter import ttk

from .. import systeme
from ..theme import C
from ..widgets import Bouton, Carte, Defilable, Interrupteur, Segment, Texte
from . import Page
from .archipelago import DU_MENU, nom_touche, touches_interface, vk


ACTIVES = ("Discord", "MenuJeu")          # options actives sans rien dans randomizer.ini


class Qualite(Page):
    sous = "qdv_intro"

    def construire(self):
        P, t = self.P, self.t
        self.chemin, self.modes = None, {}
        self.resolution, self.frequence = tk.StringVar(self), tk.StringVar(self)
        self.mode, self.images = tk.StringVar(self, "ON"), tk.StringVar(self, "60FPS")
        self.vsync = tk.BooleanVar(self, True)
        zone = Defilable(self)
        zone.pack(fill="both", expand=True)
        c = zone.interieur
        # deux tuiles côte à côte, pour tout voir sans défiler à la taille de base de l'appli (Jojo, 22/12/2026) ;
        # l'une sous l'autre si la fenêtre est trop étroite (_disposer)
        self.gauche, self.droite = tk.Frame(c, bg=C["fond"]), tk.Frame(c, bg=C["fond"])
        self.colonnes = None
        c.bind("<Configure>", lambda e: self._disposer(c, e.width), add="+")
        aff = Carte(self.gauche, P, t("carte_qdv_affichage"))
        aff.pack(fill="both", expand=True)

        def reglage(parent, cle, mention=False):
            """Libellé (et mention éventuelle à sa droite), le réglage dessous."""
            f = tk.Frame(parent, bg=C["panneau"])
            haut = tk.Frame(f, bg=C["panneau"])
            haut.pack(fill="x", pady=(0, 4))
            tk.Label(haut, text=t(cle), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"]).pack(side="left")
            if not mention:
                return f
            m = tk.Label(haut, font=P(9), fg=C["discret"], bg=C["panneau"])
            m.pack(side="left", padx=(8, 0))
            return f, m
        ecran = tk.Frame(aff.corps, bg=C["panneau"])
        ecran.pack(fill="x")
        f = reglage(ecran, "qdv_resolution")
        f.pack(side="left", anchor="n")
        self.choix_res = ttk.Combobox(f, textvariable=self.resolution, state="readonly", width=16, font=P(10))
        self.choix_res.pack(anchor="w")
        self.choix_res.bind("<<ComboboxSelected>>", lambda _: self.frequences())
        f, self.mention_freq = reglage(ecran, "qdv_frequence", True)
        f.pack(side="left", anchor="n", padx=(24, 0))
        self.choix_freq = ttk.Combobox(f, textvariable=self.frequence, state="readonly", width=16, font=P(10))
        self.choix_freq.pack(anchor="w")
        f = reglage(aff.corps, "qdv_mode")
        f.pack(fill="x", pady=(12, 0))
        Segment(f, P, (("ON", t("qdv_plein_ecran")), ("OFF", t("qdv_fenetre")), ("SANS", t("qdv_sans_bordure"))),
                self.mode, self.mode_change).pack(anchor="w")
        f, self.mention_120 = reglage(aff.corps, "qdv_images", True)
        f.pack(fill="x", pady=(12, 0))
        Segment(f, P, (("30FPS", t("qdv_30")), ("60FPS", t("qdv_60")), ("90FPS", t("qdv_90")),
                       ("VARIABLE", t("qdv_variable"))), self.images, self.mode_change).pack(anchor="w")
        f = tk.Frame(aff.corps, bg=C["panneau"])
        f.pack(fill="x", pady=(14, 0))
        tk.Label(f, text=t("qdv_vsync"), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"]).pack(side="left")
        Interrupteur(f, self.vsync).pack(side="left", padx=(16, 0))
        Texte(aff.corps, P, t("qdv_note_sans_bordure"), taille=9).pack(fill="x", pady=(12, 0))
        Texte(aff.corps, P, t("qdv_note_images"), taille=9).pack(fill="x", pady=(4, 0))
        bas = tk.Frame(aff.corps, bg=C["panneau"])
        bas.pack(fill="x", pady=(12, 0))
        self.b_appliquer = Bouton(bas, P, t("qdv_appliquer"), self.appliquer, genre="primaire")
        self.b_appliquer.pack(side="left")
        # état (fichier, enregistré, erreur) à droite du bouton : une ligne de gagnée, la page tient sans défiler
        self.etat = Texte(bas, P, "", fg=C["discret"], taille=9)
        self.etat.pack(side="left", fill="x", expand=True, padx=(16, 0))

        confort = Carte(self.droite, P, t("carte_qdv_confort"))
        confort.pack(fill="x")
        self.options = {}
        for i, (option, cle, note) in enumerate((("DoorSkip", "qdv_door_skip", "qdv_note_door_skip"),
                                                 ("CurseurCache", "qdv_curseur", "qdv_note_curseur"),
                                                 ("PasserIntro", "qdv_passer_intro", "qdv_note_passer_intro"),
                                                 ("PasserOuverture", "qdv_passer_ouverture",
                                                  "qdv_note_passer_ouverture"))):
            if i:
                tk.Frame(confort.corps, bg=C["bord"], height=1).pack(fill="x")
            l = tk.Frame(confort.corps, bg=C["panneau"])
            l.pack(fill="x", pady=7)
            var = tk.BooleanVar(self)
            inter = Interrupteur(l, var)
            inter.pack(side="right", anchor="n", padx=(16, 0))
            txt = tk.Frame(l, bg=C["panneau"])
            txt.pack(side="left", fill="x", expand=True)
            tk.Label(txt, text=t(cle), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"], anchor="w").pack(fill="x")
            Texte(txt, P, t(note), taille=9).pack(fill="x")
            var.trace_add("write", lambda *_, o=option: self.basculer(o))
            self.options[option] = var
        self.etat_confort = Texte(confort.corps, P, t("qdv_note_confort"), fg=C["discret"], taille=9)
        self.etat_confort.pack(fill="x", pady=(6, 0))

        # interface en jeu (27/12/2026) : à part, sous le confort ; cochée de base, tout le reste se règle en jeu (F1)
        self.carte_tracker = Carte(self.droite, P, t("carte_interface"))
        self.carte_tracker.pack(fill="both", expand=True, pady=(12, 0))
        var = tk.BooleanVar(self)
        haut = tk.Frame(self.carte_tracker.corps, bg=C["panneau"])
        haut.pack(fill="x")
        Interrupteur(haut, var).pack(side="right", anchor="n", padx=(16, 0))
        txt = tk.Frame(haut, bg=C["panneau"])
        txt.pack(side="left", fill="x", expand=True)
        tk.Label(txt, text=t("interface_activer"), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"], anchor="w").pack(fill="x")
        self.note_interface = Texte(txt, P, t("interface_note"), taille=9)
        self.note_interface.pack(fill="x")
        # touches du clavier (Jojo, 28/12/2026) : aussi réglables en jeu, dans le menu ; ici, utile si F1 est déjà prise
        r = tk.Frame(self.carte_tracker.corps, bg=C["panneau"])
        r.pack(fill="x", pady=(10, 0))
        self.b_touches, self.capture = {}, None
        for i, (cle, texte) in enumerate((("touche_menu", "touche_menu"), ("touche_tracker", "touche_tracker"))):
            tk.Label(r, text=t(texte), font=P(10), fg=C["texte"], bg=C["panneau"], anchor="w").grid(row=i, column=0, sticky="w", pady=2)
            b = self.b_touches[cle] = Bouton(r, P, "", lambda c=cle: self.capturer(c), icone_="clavier")
            b.grid(row=i, column=1, sticky="w", padx=(16, 0), pady=2)
        self.etat_touches = Texte(self.carte_tracker.corps, P, "", fg=C["discret"], taille=9)
        var.trace_add("write", lambda *_: self.basculer("MenuJeu"))
        self.options["MenuJeu"] = var

        # Discord : sous les deux tuiles, les deux réglages côte à côte (la page tient sans défiler)
        self.carte_discord = Carte(c, P, t("carte_discord"))
        self.carte_discord.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        self.carte_discord.corps.columnconfigure((0, 1), weight=1, uniform="discord")
        for i, (option, cle, note) in enumerate((("Discord", "discord_activer", "discord_note"),
                                                 ("DiscordSeed", "discord_seed", "discord_note_seed"))):
            l = tk.Frame(self.carte_discord.corps, bg=C["panneau"])
            l.grid(row=0, column=i, sticky="new", padx=(0, 16) if i == 0 else (16, 0))
            var = tk.BooleanVar(self)
            Interrupteur(l, var).pack(side="right", anchor="n", padx=(16, 0))
            txt = tk.Frame(l, bg=C["panneau"])
            txt.pack(side="left", fill="x", expand=True)
            tk.Label(txt, text=t(cle), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"], anchor="w").pack(fill="x")
            texte = t(note)
            if option == "Discord" and not sys.platform.startswith("win"):
                texte += " " + t("discord_note_linux")
            Texte(txt, P, texte, taille=9).pack(fill="x")
            var.trace_add("write", lambda *_, o=option: self.basculer(o))
            self.options[option] = var

        # options de test (cachées)
        self.carte_dev = Carte(c, P, t("dev_titre"), ton="alerte")       # sous les deux tuiles, toute la largeur (Jojo)
        for option, cle, note in (("MalleDev", "dev_malle", "dev_note_malle"),
                                  ("NomPiece", "dev_piece", "dev_note_piece")):
            l = tk.Frame(self.carte_dev.corps, bg=C["panneau"])
            l.pack(fill="x", pady=7)
            var = tk.BooleanVar(self)
            Interrupteur(l, var).pack(side="right", anchor="n", padx=(16, 0))
            txt = tk.Frame(l, bg=C["panneau"])
            txt.pack(side="left", fill="x", expand=True)
            tk.Label(txt, text=t(cle), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"], anchor="w").pack(fill="x")
            Texte(txt, P, t(note), fg=C["discret"], taille=9).pack(fill="x")
            var.trace_add("write", lambda *_, o=option: self.basculer(o))
            self.options[option] = var
        Texte(self.carte_dev.corps, P, t("dev_note"), fg=C["ambre"], taille=9).pack(fill="x", pady=(6, 0))
        self.afficher_mode_dev()
        self._chargement = False

    def _disposer(self, c, largeur):
        colonnes = 2 if largeur >= 1000 * float(self.tk.call("tk", "scaling")) / 1.333 else 1
        if colonnes == self.colonnes:
            return
        self.colonnes = colonnes
        c.columnconfigure(0, weight=1, uniform="qdv" if colonnes == 2 else "")
        c.columnconfigure(1, weight=1 if colonnes == 2 else 0, uniform="qdv" if colonnes == 2 else "")
        self.gauche.grid(row=0, column=0, sticky="nsew", padx=(0, 6) if colonnes == 2 else 0, pady=0)
        self.droite.grid(row=0 if colonnes == 2 else 1, column=colonnes - 1, sticky="nsew",
                         padx=(6, 0) if colonnes == 2 else 0, pady=0 if colonnes == 2 else (12, 0))

    def afficher_mode_dev(self):
        if self.app.prefs.get("mode_dev") == "1":
            if not self.carte_dev.winfo_manager():
                self.carte_dev.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        else:
            self.carte_dev.grid_forget()

    def a_l_affichage(self):
        """Relit config.ini à chaque visite (le jeu réécrit ses réglages en quittant)."""
        import qualite_vie
        dossier = self.app.dossier_jeu.get()
        self.app.executer(lambda: (qualite_vie.chemin_config(dossier or None), qualite_vie.modes_ecran(),
                                   qualite_vie.resolution_bureau()), self.charger)

    def charger(self, r):
        if isinstance(r, Exception):
            return
        import qualite_vie
        self.chemin, self.modes, self.bureau = r
        dossier = self.app.dossier_jeu.get()
        self._chargement = True
        for option, var in self.options.items():
            valeur = systeme.lire_ini(dossier, option) if dossier else None
            var.set(valeur != "0" if option in ACTIVES else valeur == "1")
        self._chargement = False
        self.afficher_touches()
        actif = self.chemin is not None
        for w in (self.choix_res, self.choix_freq):
            w.state(["!disabled", "readonly"] if actif else ["disabled"])
        self.b_appliquer.actif(actif)
        if not actif:
            self.etat.configure(text=self.t("qdv_pas_de_config"), fg=C["ambre"])
            return
        try:
            v = qualite_vie.lire(self.chemin)
        except OSError:
            v = {}
        res = v.get("Resolution", "1920x1080")
        if res not in self.modes:
            self.modes = {res: [v.get("RefreshRate", "60.00Hz")], **self.modes}
        self.choix_res.configure(values=list(self.modes))
        self.resolution.set(res)
        self.frequence.set(v.get("RefreshRate", "60.00Hz"))
        self.frequences()
        sans_bordure = bool(dossier) and systeme.lire_ini(dossier, "SansBordure") == "1"
        self.mode.set(("SANS" if sans_bordure else "OFF") if v.get("FullScreen", "ON").upper() == "OFF" else "ON")
        self.vsync.set(v.get("VSYNC", "ON").upper() != "OFF")
        self.images.set(qualite_vie.images_lues(v.get("FrameRate"),
                                                systeme.lire_ini(dossier, "LimiteImages") if dossier else None))
        self.mode_change()
        self.etat.configure(text=self.t("qdv_fichier", chemin=str(self.chemin)), fg=C["discret"])

    def frequences(self):
        f = self.modes.get(self.resolution.get(), ["60.00Hz"])
        self.choix_freq.configure(values=f)
        if self.frequence.get() not in f:
            self.frequence.set("60.00Hz" if "60.00Hz" in f else f[0])

    def mode_change(self):
        plein = self.mode.get() == "ON"
        if self.mode.get() == "SANS" and getattr(self, "bureau", None) in self.modes:
            self.resolution.set(self.bureau)
            self.frequences()
        if plein and self.images.get() in ("90FPS", "VARIABLE"):
            self.images.set("60FPS")
        if self.chemin:
            self.choix_freq.state(["!disabled", "readonly"] if plein else ["disabled"])
        self.mention_freq.configure(text="" if plein else self.t("qdv_seulement_plein_ecran"))
        self.mention_120.configure(text=self.t("qdv_pas_plein_ecran") if plein else "")

    def appliquer(self):
        import qualite_vie
        if systeme.jeu_lance():
            self.etat.configure(text=self.t("qdv_jeu_lance"), fg=C["ambre"])
            return
        mode, dossier = self.mode.get(), self.app.dossier_jeu.get()
        images, limite = qualite_vie.images_a_ecrire(self.images.get())
        try:
            qualite_vie.ecrire(self.chemin, {"Resolution": self.resolution.get(), "RefreshRate": self.frequence.get(),
                                             "FullScreen": "ON" if mode == "ON" else "OFF",
                                             "VSYNC": "ON" if self.vsync.get() else "OFF",
                                             "FrameRate": images})
            if dossier:
                systeme.ecrire_ini(dossier, "SansBordure", "1" if mode == "SANS" else None)
                systeme.ecrire_ini(dossier, "LimiteImages", limite)
        except (OSError, systeme.JeuLance) as e:
            self.etat.configure(text=self.t("qdv_erreur", erreur=str(e)), fg=C["danger"])
            return
        self.etat.configure(text=self.t("qdv_enregistre"), fg=C["ok"])
        self.app.toast(self.t("qdv_enregistre"), "ok")

    def basculer(self, option):
        if self._chargement:
            return
        var, dossier = self.options[option], self.app.dossier_jeu.get()
        voulu = var.get()
        try:
            if not dossier:
                raise FileNotFoundError(self.t("qdv_pas_de_jeu"))
            if option in ACTIVES:                           # active par défaut : on n'écrit que le refus
                systeme.ecrire_ini(dossier, option, None if voulu else "0")
            else:
                systeme.ecrire_ini(dossier, option, "1" if voulu else None)
            if option == "MenuJeu" and voulu:
                self.app.executer(systeme.ecrire_interface, None, dossier, self.app.langue)
        except systeme.JeuLance:
            self._annuler(var, voulu, self.t("qdv_jeu_lance_option"))
            return
        except OSError as e:
            self._annuler(var, voulu, str(e))
            return
        self.etat_confort.configure(text=self.t("qdv_enregistre"), fg=C["ok"])

    # ------------------------------------------------------------------ touches du menu en jeu et du tracker
    def afficher_touches(self):
        touches = touches_interface(self.app.dossier_jeu.get())
        for cle, b in self.b_touches.items():
            b.texte(nom_touche(touches[cle]))
        self.note_interface.configure(text=self.t("interface_note").replace("F1", nom_touche(touches["touche_menu"])))

    def _dire_touches(self, cle, couleur):
        self.etat_touches.configure(text=self.t(cle), fg=C[couleur])
        self.etat_touches.pack(fill="x", pady=(6, 0))

    def capturer(self, cle):
        if self.capture is not None or getattr(self.app, "capture_touche", False):
            return
        if not self.app.dossier_jeu.get():
            self._dire_touches("qdv_pas_de_jeu", "ambre")
            return
        self.app.capture_touche = True
        self.b_touches[cle].texte("…")
        self._dire_touches("ap_touche_attente", "ambre")

        def touche(e):
            self.app.unbind_all("<KeyPress>")
            self.capture, self.app.capture_touche = None, False
            if not self.winfo_exists():
                return "break"
            if e.keysym == "Escape":
                self.etat_touches.pack_forget()
            else:
                self._choisir_touche(cle, vk(e.keysym))
            self.afficher_touches()
            return "break"
        self.capture = self.app.bind_all("<KeyPress>", touche)

    def _choisir_touche(self, cle, code):
        dossier = self.app.dossier_jeu.get()
        if code is None or code in DU_MENU:
            self._dire_touches("touche_refusee", "ambre")
        elif code in [v for k, v in touches_interface(dossier).items() if k != cle]:
            self._dire_touches("touche_prise", "ambre")
        else:
            try:
                systeme.ecrire_ini(dossier, cle, str(code), systeme.INTERFACE)
                self._dire_touches("ap_touches_enregistrees", "ok")
            except systeme.JeuLance:
                self._dire_touches("qdv_jeu_lance_option", "ambre")
            except OSError as e:
                self.etat_touches.configure(text=str(e), fg=C["ambre"])
                self.etat_touches.pack(fill="x", pady=(6, 0))

    def _annuler(self, var, voulu, message):
        self._chargement = True
        var.set(not voulu)
        self._chargement = False
        self.etat_confort.configure(text=message, fg=C["ambre"])


PAGE = Qualite
