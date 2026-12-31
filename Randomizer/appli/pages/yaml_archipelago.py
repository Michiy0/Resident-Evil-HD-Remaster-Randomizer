"""Fenêtre « Mon fichier Archipelago » (Jojo, 31/12/2026) : tout ce que contient le .yaml du joueur se règle ici, à part du
solo : nom, personnage, difficulté, options qui existent dans Archipelago ; un bouton l'écrit. Les lignes d'options sont
celles de Générer (même classe), avec leurs propres valeurs (modele.ModeleArchipelago), gardées à la fermeture."""
import tkinter as tk
from tkinter import ttk

from .. import systeme
from ..modele import LISTES_AP, NOM_AP_MAX, NOTES_AP, PRESETS, SECTIONS_AP, ModeleArchipelago
from ..theme import C, barre_titre_sombre
from ..widgets import Bouton, Carte, Defilable, Flux, Interrupteur, Segment, Texte
from .generer import ALPHA, TITRES_SECTIONS, Generer


class OptionsYaml(Generer):
    """Les options, sans rien du solo (graine, préréglages personnels, génération)."""

    def __init__(self, parent, app, modele, fenetre):
        self.modele_ap, self.fenetre = modele, fenetre
        super().__init__(parent, app)

    def construire(self):
        P, t = self.P, self.t
        m = self.m = self.modele_ap
        self.gen = self.app.gen
        self.lignes, self.listes, self.sections, self.grilles = {}, {}, {}, {}
        self.cartes_perso, self.radios = {}, {}
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        # onglets soulignés, sous leur titre : rien à voir avec les tuiles du départ rapide (Jojo, 31/12/2026)
        haut = tk.Frame(self, bg=C["fond"])
        haut.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        if not self.fenetre.petit:
            tk.Label(haut, text=t("ap2_options"), font=P(12, "bold", titre=True), fg=C["texte"], bg=C["fond"]).pack(anchor="w")
        ancres = Flux(haut, ecart=2)
        ancres.ecart_x = 18
        ancres.pack(fill="x", pady=(4, 0))
        tk.Frame(haut, bg=C["bord"], height=1).pack(fill="x")
        self.zone = Defilable(self)
        self.zone.grid(row=1, column=0, sticky="nsew")
        c = self.zone.interieur
        for cle, options in SECTIONS_AP.items():
            if cle == "carte_retirer":                     # à la suite des armes et objets, comme dans Générer
                self.section_retirer(self.sections["carte_armes"].corps)
                continue
            if cle == "carte_fun":
                continue
            if cle == "carte_fous":
                self.section_chaos(c)
                continue
            carte = Carte(c, P, t(TITRES_SECTIONS.get(cle, cle)), padding=0, contour_ton=False, bandeau=True)
            self.sections[cle] = carte
            if cle in ALPHA:
                Texte(carte.corps, P, t("note_alpha_ennemis"), fg=C["danger"], taille=10, gras=True).pack(
                    fill="x", padx=18, pady=(10, 2))
            for i, o in enumerate(options):
                self.ligne_option(carte.corps, o, premiere=i == 0)
            if cle == "carte_ennemis":
                self._fichiers_ennemis(carte.corps)
        self.onglets_sections = {}
        for cle in self.sections:
            onglet = tk.Frame(ancres, bg=C["fond"], cursor="hand2")
            onglet.nom = tk.Label(onglet, text=t(TITRES_SECTIONS.get(cle, cle)) + ("  · ALPHA" if cle in ALPHA else ""),
                                  font=P(10, "bold"), bg=C["fond"], cursor="hand2", padx=2, pady=6)
            onglet.nom.pack()
            onglet.trait = tk.Frame(onglet, height=3)
            onglet.trait.pack(fill="x")
            for w in (onglet, onglet.nom, onglet.trait):
                w.bind("<ButtonRelease-1>", lambda _, k=cle: self.ouvrir_section(k))
            self.onglets_sections[cle] = onglet
        ancres.placer()
        self.montrer_section(next(iter(self.sections)))
        m.ecouteurs.append(self.rafraichir)
        self.bind("<Destroy>", lambda e: e.widget is self and self.rafraichir in m.ecouteurs and
                  m.ecouteurs.remove(self.rafraichir))
        self._rafraichir_options()

    def _peindre_onglets(self, cle):
        for k, onglet in self.onglets_sections.items():
            onglet.nom.configure(fg=C["texte"] if k == cle else C["discret"])
            onglet.trait.configure(bg=C["accent"] if k == cle else C["fond"])

    def a_liste(self, o):
        return o.liste in LISTES_AP

    def note_de(self, o):
        return NOTES_AP.get(o.var, o.note)

    def ligne_option(self, parent, o, **k):
        return super().ligne_option(parent, o, **k) if o in SECTIONS_AP_TOUTES else None

    def ouvrir_section(self, cle):
        super().ouvrir_section(cle)
        if self.fenetre.winfo_exists():
            self.fenetre.grab_set()                        # rendu par l'alerte « alpha »

    def rafraichir(self):
        self._rafraichir_options()
        self.fenetre.rafraichir()


SECTIONS_AP_TOUTES = [o for options in SECTIONS_AP.values() for o in options]


class FenetreYaml(tk.Toplevel):
    def __init__(self, app, cree):
        super().__init__(app, bg=C["fond"])
        self.withdraw()
        self.app, self.cree, self.P, self.t = app, cree, app.P, app.t
        P, t = self.P, self.t
        self.m = m = ModeleArchipelago(app, app.gen, app.prefs)
        self.title(t("ap2_f_titre"))
        self.petit = self.winfo_screenheight() < 900
        self.transient(app)
        corps = tk.Frame(self, bg=C["fond"])
        corps.pack(fill="both", expand=True, padx=(28, 36), pady=20)
        Texte(corps, P, t("ap2_f_sous"), fg=C["doux"], taille=11).pack(fill="x", pady=(0, 12))

        # en bas d'abord : toujours visible, même dans une petite fenêtre
        bas = tk.Frame(corps, bg=C["fond"])
        bas.pack(side="bottom", fill="x", pady=(12, 0))
        self.b_generer = Bouton(bas, P, t("ap2_generer"), self.generer, genre="primaire", grand=True)
        self.b_generer.pack(side="right")
        Bouton(bas, P, t("ap2_fermer"), self.fermer, grand=True).pack(side="right", padx=(0, 8))
        self.resume = tk.Label(bas, font=P(11, "bold"), fg=C["texte"], bg=C["fond"], anchor="w")
        self.resume.pack(fill="x")
        self.info = tk.Label(bas, font=P(10), fg=C["discret"], bg=C["fond"], anchor="w")
        self.info.pack(fill="x")
        Texte(corps, P, t("ap2_solo"), fg=C["discret"], taille=9).pack(side="bottom", fill="x", pady=(10, 0))

        carte = Carte(corps, P, padding=14)
        carte.pack(fill="x", pady=(0, 12))
        g = tk.Frame(carte.corps, bg=C["panneau"])
        g.pack(fill="x")
        for i, cle in enumerate(("ap2_nom", "ap2_perso", "ap2_diff")):
            tk.Label(g, text=t(cle), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"]).grid(
                row=0, column=i, sticky="w", padx=(0, 24))
        self.nom = tk.StringVar(self, (app.prefs.get("ap_yaml_nom") or app.ap["joueur"].get())[:NOM_AP_MAX])
        self.nom.trace_add("write", lambda *_: self._nom_change())
        self.champ = ttk.Entry(g, textvariable=self.nom, width=20, font=P(11))
        self.champ.grid(row=1, column=0, sticky="w", padx=(0, 24), pady=(4, 0))
        Segment(g, P, (("Chris", "Chris"), ("Jill", "Jill")), m.personnage).grid(row=1, column=1, sticky="w",
                                                                                padx=(0, 24), pady=(4, 0))
        self.choix_diff = ttk.Combobox(g, state="readonly", width=34, font=P(10))
        self.choix_diff.grid(row=1, column=2, sticky="w", pady=(4, 0))
        self.choix_diff.bind("<<ComboboxSelected>>", lambda _: m.choix_partie.set(m.parties()[self.choix_diff.current()]))
        petit = self.petit                                   # petit écran : haut resserré, pour laisser voir les options
        dl = tk.Frame(g if petit else carte.corps, bg=C["panneau"])
        if petit:
            dl.grid(row=1, column=3, sticky="w", padx=(24, 0), pady=(4, 0))
        else:
            Texte(carte.corps, P, t("ap2_nom_note"), fg=C["discret"], taille=9).pack(fill="x", pady=(6, 0))
            dl.pack(anchor="w", pady=(8, 0))
        Interrupteur(dl, app.ap["deathlink"]).pack(side="left")
        tk.Label(dl, text=t("ap_deathlink"), font=P(10), fg=C["texte"], bg=C["panneau"]).pack(side="left", padx=10)

        # départ rapide : sa carte à lui, bien séparée des onglets d'options (Jojo, 31/12/2026)
        carte = Carte(corps, P, padding=14)
        carte.pack(fill="x", pady=(0, 20))
        haut = tk.Frame(carte.corps, bg=C["panneau"])
        haut.pack(fill="x")
        Bouton(haut, P, t("ap2_copier"), self.copier_solo, icone_="copier").pack(side="right", padx=(12, 0))
        tk.Label(haut, text=t("ap2_rapide"), font=P(12, "bold", titre=True), fg=C["texte"], bg=C["panneau"]).pack(anchor="w")
        if not petit:
            Texte(haut, P, t("ap2_rapide_note"), fg=C["discret"], taille=9).pack(fill="x")
        r = tk.Frame(carte.corps, bg=C["panneau"])
        r.pack(fill="x", pady=(10, 0))
        self.presets = {}
        for i, cle in enumerate(PRESETS):
            r.columnconfigure(i, weight=1, uniform="presets")
            self.presets[cle] = self._tuile(r, cle, petit)
            self.presets[cle].grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
        self.options = OptionsYaml(corps, app, m, self)
        self.options.pack(fill="both", expand=True)
        self.options.etat_change(app.etat)
        self.rafraichir()

        self.protocol("WM_DELETE_WINDOW", self.fermer)
        self.bind("<Escape>", lambda _: self.fermer())
        l, h = min(1120, self.winfo_screenwidth() - 40), min(960, self.winfo_screenheight() - 80)
        self.minsize(min(820, l), min(560, h))
        x = app.winfo_rootx() + (app.winfo_width() - l) // 2
        y = app.winfo_rooty() + (app.winfo_height() - h) // 3
        self.geometry(f"{l}x{h}+{min(max(0, x), self.winfo_screenwidth() - l)}+"
                      f"{min(max(0, y), self.winfo_screenheight() - h - 40)}")
        self.deiconify()
        barre_titre_sombre(self)
        self.wait_visibility()
        self.grab_set()
        self.champ.focus_set()

    # ce que Générer et les dialogues attendent d'une fenêtre d'appli
    def _nom_change(self):
        if len(self.nom.get()) > NOM_AP_MAX:
            self.nom.set(self.nom.get()[:NOM_AP_MAX])
        self.rafraichir()

    def dire(self, cle, ton="discret"):
        self.info.configure(text=self.t(cle), fg=C[ton])

    def _tuile(self, parent, cle, petit):
        """Tuile d'un départ rapide : rond à cocher, nom, ce qu'il mélange."""
        P, t = self.P, self.t
        f = tk.Frame(parent, bg=C["carte"], highlightthickness=2, cursor="hand2")
        nom = tk.Frame(f, bg=C["carte"], cursor="hand2")
        nom.pack(fill="x", padx=12, pady=(8, 8 if petit else 0))
        f.rond = tk.Label(nom, font=P(11), bg=C["carte"], cursor="hand2")
        f.rond.pack(side="left")
        f.nom = tk.Label(nom, text=t(cle), font=P(11, "bold"), bg=C["carte"], fg=C["texte"], cursor="hand2")
        f.nom.pack(side="left", padx=(6, 0))
        morceaux = [f, nom, f.rond, f.nom]
        if not petit:
            d = Texte(f, P, t(cle.replace("preset_", "ap2_d_")), fg=C["doux"], bg=C["carte"], taille=9, cursor="hand2")
            d.pack(fill="x", padx=12, pady=(2, 8))
            morceaux.append(d)
        for w in morceaux:
            w.bind("<ButtonRelease-1>", lambda _: self._preset(cle))
        return f

    def _preset(self, cle):
        self.m.appliquer_preset(cle)
        self.dire_rien()

    def dire_rien(self):
        self.info.configure(text="")

    def copier_solo(self):
        self.m.copier_solo(self.app.modele)
        self.dire("ap2_copie", "ok")

    def rafraichir(self):
        if not hasattr(self, "options"):
            return
        t, m = self.t, self.m
        parties = m.parties()
        self.choix_diff.configure(values=[
            f"{t('diff_' + v.split(':')[1])}  ·  {t('partie_ufp' if v.startswith('ufp') else 'partie_nouvelle')}"
            for v in parties])
        if m.choix_partie.get() in parties:
            self.choix_diff.current(parties.index(m.choix_partie.get()))
        choisi = m.preset()
        for cle, f in self.presets.items():
            ton = C["or"] if cle == choisi else C["bord"]
            f.configure(highlightbackground=ton, highlightcolor=ton)
            f.rond.configure(text="●" if cle == choisi else "○", fg=C["or"] if cle == choisi else C["discret"])
        n = len(m.actives())
        singulier = n == 1 or (n == 0 and self.app.langue == "fr")
        self.resume.configure(text="  ·  ".join((self.nom.get().strip() or "?", m.personnage.get(), t("diff_" + m.difficulte),
                                                 t("option_active" if singulier else "options_actives", n=n))))

    def generer(self):
        joueur = self.nom.get().strip()
        if not joueur:
            self.champ.focus_set()
            return self.dire("ap_yaml_nom", "ambre")
        if self.m.probleme_archipelago():                    # sécurité : jamais de .yaml qu'Archipelago refuserait
            return self.dire("ap2_diff", "ambre")
        try:
            chemin = self.m.ecrire(systeme.DOSSIER_YAML, joueur, self.app.ap["deathlink"].get(), systeme.VERSION)
        except OSError as e:
            return self.info.configure(text=str(e), fg=C["danger"])
        self.destroy()
        self.cree(chemin, joueur)

    def fermer(self):
        self.m.garder()                                      # rien n'est perdu : on retrouve ses choix en rouvrant
        self.destroy()
