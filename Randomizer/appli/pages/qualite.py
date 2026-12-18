"""Qualité de vie : réglages d'affichage du jeu (config.ini) et confort en jeu (randomizer.ini), en lignes de
réglages. La recherche de config.ini et la liste des modes d'écran se font dans un fil (relue à chaque visite)."""
import tkinter as tk
from tkinter import ttk

from .. import systeme
from ..theme import C
from ..widgets import Bouton, Carte, Defilable, Interrupteur, Segment, Texte
from . import Page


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
        aff = Carte(c, P, t("carte_qdv_affichage"))
        aff.pack(fill="x")
        g = tk.Frame(aff.corps, bg=C["panneau"])
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)

        def ligne(n, cle):
            tk.Label(g, text=t(cle), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"]).grid(
                row=n, column=0, sticky="w", pady=5, padx=(0, 24))
            f = tk.Frame(g, bg=C["panneau"])
            f.grid(row=n, column=1, sticky="w", pady=5)
            return f
        self.choix_res = ttk.Combobox(ligne(0, "qdv_resolution"), textvariable=self.resolution, state="readonly",
                                      width=16, font=P(10))
        self.choix_res.pack(side="left")
        self.choix_res.bind("<<ComboboxSelected>>", lambda _: self.frequences())
        f = ligne(1, "qdv_frequence")
        self.choix_freq = ttk.Combobox(f, textvariable=self.frequence, state="readonly", width=16, font=P(10))
        self.choix_freq.pack(side="left")
        self.mention_freq = tk.Label(f, font=P(9), fg=C["discret"], bg=C["panneau"])
        self.mention_freq.pack(side="left", padx=10)
        Segment(ligne(2, "qdv_mode"), P, (("ON", t("qdv_plein_ecran")), ("OFF", t("qdv_fenetre")),
                                          ("SANS", t("qdv_sans_bordure"))), self.mode, self.mode_change).pack()
        f = ligne(3, "qdv_images")
        Segment(f, P, (("30FPS", t("qdv_30")), ("60FPS", t("qdv_60")), ("VARIABLE", t("qdv_variable"))),
                self.images, self.mode_change).pack(side="left")
        self.mention_120 = tk.Label(f, font=P(9), fg=C["discret"], bg=C["panneau"])
        self.mention_120.pack(side="left", padx=10)
        f = ligne(4, "qdv_vsync")
        Interrupteur(f, self.vsync).pack(side="left")
        Texte(aff.corps, P, t("qdv_note_sans_bordure"), fg=C["discret"], taille=9).pack(fill="x", pady=(8, 0))
        Texte(aff.corps, P, t("qdv_note_images"), fg=C["discret"], taille=9).pack(fill="x", pady=(4, 0))
        bas = tk.Frame(aff.corps, bg=C["panneau"])
        bas.pack(fill="x", pady=(12, 0))
        self.b_appliquer = Bouton(bas, P, t("qdv_appliquer"), self.appliquer, genre="primaire")
        self.b_appliquer.pack(side="left")
        # état (fichier, enregistré, erreur) à droite du bouton : une ligne de gagnée, la page tient sans défiler
        self.etat = Texte(bas, P, "", fg=C["discret"], taille=9)
        self.etat.pack(side="left", fill="x", expand=True, padx=(16, 0))

        confort = Carte(c, P, t("carte_qdv_confort"))
        confort.pack(fill="x", pady=(12, 0))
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
            Texte(txt, P, t(note), fg=C["discret"], taille=9).pack(fill="x")
            var.trace_add("write", lambda *_, o=option: self.basculer(o))
            self.options[option] = var
        self.etat_confort = Texte(confort.corps, P, t("qdv_note_confort"), fg=C["discret"], taille=9)
        self.etat_confort.pack(fill="x", pady=(6, 0))

        # mode développeur (caché : 7 clics sur le numéro de version, voir fenetre._clic_version)
        self.carte_dev = Carte(c, P, t("dev_titre"), ton="alerte")
        l = tk.Frame(self.carte_dev.corps, bg=C["panneau"])
        l.pack(fill="x", pady=7)
        var = tk.BooleanVar(self)
        Interrupteur(l, var).pack(side="right", anchor="n", padx=(16, 0))
        txt = tk.Frame(l, bg=C["panneau"])
        txt.pack(side="left", fill="x", expand=True)
        tk.Label(txt, text=t("dev_malle"), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"], anchor="w").pack(fill="x")
        Texte(txt, P, t("dev_note_malle"), fg=C["discret"], taille=9).pack(fill="x")
        var.trace_add("write", lambda *_: self.basculer("MalleDev"))
        self.options["MalleDev"] = var
        Texte(self.carte_dev.corps, P, t("dev_note"), fg=C["ambre"], taille=9).pack(fill="x", pady=(6, 0))
        self.afficher_mode_dev()
        self._chargement = False

    def afficher_mode_dev(self):
        if self.app.prefs.get("mode_dev") == "1":
            if not self.carte_dev.winfo_manager():
                self.carte_dev.pack(fill="x", pady=(12, 0))
        else:
            self.carte_dev.pack_forget()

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
            var.set(bool(dossier) and systeme.lire_ini(dossier, option) == "1")
        self._chargement = False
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
        images = v.get("FrameRate", "60FPS").upper()
        self.images.set(images if images in ("30FPS", "60FPS", "VARIABLE") else "60FPS")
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
        if plein and self.images.get() == "VARIABLE":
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
        try:
            qualite_vie.ecrire(self.chemin, {"Resolution": self.resolution.get(), "RefreshRate": self.frequence.get(),
                                             "FullScreen": "ON" if mode == "ON" else "OFF",
                                             "VSYNC": "ON" if self.vsync.get() else "OFF",
                                             "FrameRate": self.images.get()})
            if dossier:
                systeme.ecrire_ini(dossier, "SansBordure", "1" if mode == "SANS" else None)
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
            systeme.ecrire_ini(dossier, option, "1" if voulu else None)
        except systeme.JeuLance:
            self._annuler(var, voulu, self.t("qdv_jeu_lance_option"))
            return
        except OSError as e:
            self._annuler(var, voulu, str(e))
            return
        self.etat_confort.configure(text=self.t("qdv_enregistre"), fg=C["ok"])

    def _annuler(self, var, voulu, message):
        self._chargement = True
        var.set(not voulu)
        self._chargement = False
        self.etat_confort.configure(text=message, fg=C["ambre"])


PAGE = Qualite
