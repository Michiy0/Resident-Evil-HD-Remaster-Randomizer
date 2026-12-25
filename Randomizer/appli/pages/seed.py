"""Ma seed : quatre vues (un sélecteur), une seule recherche pour toutes : Indices, Objets, Ennemis, Pièces et portes (Jojo,
25/12/2026). Objets, ennemis et portes restent cachés derrière un voile tant qu'on ne les a pas demandés ; chaque case d'indice
se révèle d'un clic. Pièces et portes : recherche de chemin d'une pièce à une autre."""
import json
import tkinter as tk
import unicodedata
from tkinter import ttk

from .. import systeme
from ..theme import FAMILLES, C
from ..widgets import Bouton, Carte, Segment, Texte
from . import Page

# vues du spoiler -> (partie du résumé, titres des trois colonnes)
SPOILERS = {"spoiler": ("objets", ("col_lieu", "col_origine", "col_nouveau")),
            "ennemis": ("ennemis", ("col_lieu", "col_ennemis_avant", "col_nouveau")),
            "portes": ("portes", ("col_lieu", "col_porte", "col_porte_mene"))}
COLONNES = ("lieu", "origine", "nouveau")


def sans_accents(texte):
    return "".join(unicodedata.normalize("NFD", c)[0] for c in texte).lower()


def tableau(parent, P, colonnes, largeurs, titres):
    cadre = tk.Frame(parent, bg=C["panneau"])
    t = ttk.Treeview(cadre, columns=colonnes, show="headings", style="Tableau.Treeview", selectmode="browse")
    for col, l, titre in zip(colonnes, largeurs, titres):
        t.heading(col, text=titre.upper(), anchor="w")
        t.column(col, width=l, minwidth=80, anchor="w", stretch=True)
    t.tag_configure("impair", background=C["carte"])
    for famille, couleur in FAMILLES.items():
        t.tag_configure(famille, foreground=couleur)
    t.tag_configure("important", foreground="#ff6b6b")
    t.tag_configure("cache", foreground=C["grise"])
    barre = ttk.Scrollbar(cadre, orient="vertical", style="Fin.Vertical.TScrollbar", command=t.yview)
    t.configure(yscrollcommand=barre.set)
    barre.pack(side="right", fill="y")
    t.pack(side="left", fill="both", expand=True)
    return cadre, t


class Seed(Page):
    def construire(self):
        P, t = self.P, self.t
        self.vue = tk.StringVar(self, "indices")
        self.recherche = tk.StringVar(self)
        self.recherche.trace_add("write", lambda *_: self.remplir())
        self.reveles, self.graine_indices, self.visibles = set(), None, set()
        self.tri = ("lieu", False)
        barre = tk.Frame(self, bg=C["fond"])
        barre.pack(fill="x", pady=(0, 12))
        Segment(barre, P, (("indices", t("onglet_indices")), ("spoiler", t("onglet_objets")),
                          ("ennemis", t("carte_ennemis")), ("portes", t("onglet_pieces"))), self.vue,
                self.changer_vue).pack(side="left")
        champ = tk.Frame(barre, bg=C["carte"], padx=10)
        champ.pack(side="right")
        tk.Label(champ, text="" if P.icones else "⌕", font=P.icone(10), fg=C["discret"], bg=C["carte"]).pack(
            side="left")
        e = tk.Entry(champ, textvariable=self.recherche, font=P(10), bg=C["carte"], fg=C["texte"], relief="flat",
                     insertbackground=C["texte"], width=28, highlightthickness=0)
        e.pack(side="left", ipady=7, padx=(8, 0))
        self.compte = tk.Label(barre, font=P(9), fg=C["discret"], bg=C["fond"])
        self.compte.pack(side="right", padx=12)
        self.note = Texte(self, P, "", fg=C["doux"], bg=C["fond"])
        self.note.pack(fill="x", pady=(0, 10))
        self.legende = tk.Frame(self, bg=C["fond"])
        self.legende.pack(fill="x", pady=(0, 10))
        self.corps = tk.Frame(self, bg=C["fond"])
        self.corps.pack(fill="both", expand=True)

        # indices : deux tableaux côte à côte
        self.v_indices = tk.Frame(self.corps, bg=C["fond"])
        self.v_indices.columnconfigure((0, 1), weight=1, uniform="ind")
        self.v_indices.rowconfigure(0, weight=1)
        self.tables = {}
        for i, (cle, cols, larg) in enumerate((("carte_indices_objets", ("objet", "zone", "piece"), (170, 130, 190)),
                                               ("carte_indices_pieces", ("piece", "indice"), (240, 200)))):
            carte = Carte(self.v_indices, P, t(cle), padding=14)
            carte.grid(row=0, column=i, sticky="nsew", padx=(0, 8) if i == 0 else (8, 0))
            cadre, tab = tableau(carte.corps, P, cols, larg, [t(f"col_indice_{c}") for c in cols])
            cadre.pack(fill="both", expand=True)
            tab.bind("<ButtonRelease-1>", lambda e, c=cle: self.reveler(c, e))
            self.tables[cle] = tab

        # spoiler : un tableau, caché derrière un voile
        self.v_spoiler = tk.Frame(self.corps, bg=C["fond"])
        self._construire_chemin()
        self.voile = Carte(self.v_spoiler, P)
        tk.Label(self.voile.corps, text="" if P.icones else "◉", font=P.icone(28), fg=C["accent"],
                 bg=C["panneau"]).pack(pady=(30, 8))
        self.voile_texte = Texte(self.voile.corps, P, "", fg=C["doux"], justify="center", anchor="center")
        self.voile_texte.pack(fill="x", padx=60)
        Bouton(self.voile.corps, P, t("afficher_spoiler"), self.montrer_spoiler, genre="primaire").pack(pady=(16, 30))
        self.cadre_spoiler, self.tab_spoiler = tableau(self.v_spoiler, P, COLONNES, (330, 360, 430), [""] * 3)
        for col in COLONNES:
            self.tab_spoiler.heading(col, command=lambda c=col: self.trier(c))
        self.cadre_chemin, self.tab_chemin = tableau(
            self.v_spoiler, P, ("n", "de", "porte", "arrivee", "besoin"), (80, 310, 300, 310, 180),
            ["", t("col_chemin_de"), t("col_chemin_porte"), t("col_chemin_arrivee"), t("col_chemin_besoin")])
        self.tab_chemin.column("n", width=44, minwidth=44, stretch=False)
        self.tab_chemin.tag_configure("besoin", foreground=FAMILLES["cle"])
        self.changer_vue()

    # ------------------------------------------------------------------ recherche de chemin
    def _construire_chemin(self):
        P, t = self.P, self.t
        self.carte_chemin = Carte(self.v_spoiler, P, t("carte_chemin"), t("note_chemin"), padding=14)
        f = self.carte_chemin.corps
        f.columnconfigure((0, 1), weight=1, uniform="chemin")
        self.lieux, self.choix = {}, {}
        for i, cle in enumerate(("chemin_de", "chemin_vers")):
            tk.Label(f, text=t(cle), font=P(9), fg=C["discret"], bg=C["panneau"], anchor="w").grid(
                row=0, column=i, sticky="w", padx=(0, 12))
            c = ttk.Combobox(f, font=P(10), height=16)
            c.grid(row=1, column=i, sticky="ew", padx=(0, 12), pady=(4, 0))
            c.bind("<KeyRelease>", lambda e, c=c: self._filtrer(c, e))
            c.bind("<<ComboboxSelected>>", lambda e: self.chercher_chemin())
            c.bind("<Return>", lambda e, c=c: self._valider(c))
            self.choix[cle] = c
        self.court = tk.StringVar(self, "simple")
        Segment(f, P, (("simple", t("chemin_simple")), ("court", t("chemin_court"))), self.court, self.chercher_chemin,
                petit=True).grid(row=1, column=2, pady=(4, 0))
        self.b_toutes = Bouton(f, P, t("chemin_toutes"), self.effacer_chemin)
        self.b_toutes.grid(row=1, column=3, padx=(12, 0), pady=(4, 0))
        self.reponse = Texte(f, P, "", fg=C["doux"])
        self.reponse.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(10, 0))
        self.graine_chemin, self.etapes = None, None

    def _lieux_possibles(self, texte):
        cherche = sans_accents(texte.strip())
        return [n for n in self.lieux if cherche in sans_accents(n)]

    def _filtrer(self, champ, e):
        if e.keysym not in ("Return", "Up", "Down", "Tab", "Escape"):
            champ.configure(values=self._lieux_possibles(champ.get()))

    def _valider(self, champ):
        """Entrée : le nom exact, ou la première pièce qui contient ce qui est tapé."""
        possibles = self._lieux_possibles(champ.get())
        if champ.get() not in self.lieux and possibles and champ.get().strip():
            champ.set(possibles[0])
        self.chercher_chemin()

    def chercher_chemin(self):
        _, seed = self.seed()
        de, vers = (self.lieux.get(c.get()) for c in self.choix.values())
        for c in self.choix.values():
            c.configure(values=list(self.lieux))
        self.etapes = None
        texte = ""
        if seed and de and vers:
            self.etapes = self.app.gen.chemin(seed, de, vers, self.court.get() == "court", self.app.langue)
            texte = self.t("chemin_deja") if de == vers else self.t("chemin_aucun") if self.etapes is None else self.t(
                "chemin_resume", n=len(self.etapes), m=sum(bool(x[3]) for x in self.etapes))
        self.reponse.configure(text=texte)
        self.remplir()

    def effacer_chemin(self):
        self.choix["chemin_vers"].set("")
        self.chercher_chemin()

    def _preparer_chemin(self, gen, seed):
        """Nouvelle seed : la liste de ses pièces, et sa pièce de départ si elle est au hasard."""
        cle = (seed["graine"], id(seed["portes"]) if self.app.dernier_resultat else 0)
        if cle != self.graine_chemin:
            self.graine_chemin, self.etapes = cle, None
            self.lieux = {nom: p for p, nom in gen.pieces_chemin(seed)}
            depart = next((n for n, p in self.lieux.items() if p == seed["portes"]["depart"]), "")
            for c, valeur in zip(self.choix.values(), (depart, "")):
                c.configure(values=list(self.lieux))
                c.set(valeur)
            self.reponse.configure(text="")

    def sous_titre(self):
        titre, seed = self.seed()
        return f"{titre} · {self.t('graine')} {seed['graine']}" if seed else self.t("spoiler_aucun")

    def a_l_affichage(self):
        self.remplir()

    def nouvelle_seed(self):
        self.visibles = set()
        self.changer_vue()

    def changer_vue(self):
        for v in (self.v_indices, self.v_spoiler):
            v.pack_forget()
        (self.v_indices if self.vue.get() == "indices" else self.v_spoiler).pack(fill="both", expand=True)
        for w in self.legende.winfo_children():
            w.destroy()
        familles = {"indices": ("cle", "enigme", "arme"),
                    "spoiler": tuple(f for f in FAMILLES if f not in ("ennemi", "porte"))}.get(self.vue.get(), ())
        for f in familles:
            tk.Label(self.legende, text="●", fg=FAMILLES[f], bg=C["fond"], font=self.P(9)).pack(side="left")
            tk.Label(self.legende, text=self.t(f"legende_{f}"), fg=C["doux"], bg=C["fond"], font=self.P(9)).pack(
                side="left", padx=(4, 14))
        self.tri = ("lieu", False)
        if self.vue.get() in SPOILERS:
            for col, titre in zip(COLONNES, SPOILERS[self.vue.get()][1]):
                self.tab_spoiler.heading(col, text=self.t(titre).upper())
        self.remplir()

    def montrer_spoiler(self):
        self.visibles.add(self.vue.get())
        self.remplir()

    def trier(self, col):
        actuelle, inverse = self.tri
        self.tri = (col, not inverse if col == actuelle else False)
        self.remplir()

    # ------------------------------------------------------------------ données
    def seed(self):
        """(titre, contenu .json) : dernière seed générée, sinon celle installée (spoiler cherché dans les seeds du
        prototype puis, en lecture seule, dans celles de l'appli)."""
        app = self.app
        if app.dernier_resultat and app.dernier_resultat[1]:
            return self.t("spoiler_genere"), app.dernier_resultat[1]
        s = app.etat.seed
        if not s:
            return None, None
        base = f"seed_{s[0]}{'_armes' if s[1] else ''}"
        fichiers = [d / f"{base}{suffixe}.json" for d in (systeme.DOSSIER_SEEDS, systeme.RANDOMIZER / "seeds")
                    for suffixe in ("", "_bonus")]
        fichiers = [f for f in fichiers if f.exists()]
        if fichiers:
            try:
                return self.t("spoiler_installe"), json.loads(max(fichiers, key=lambda f: f.stat().st_mtime)
                                                              .read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
        return None, None

    def remplir(self):
        gen = self.app.gen
        if gen is None:
            return
        titre, seed = self.seed()
        cherche = sans_accents(self.recherche.get().strip())
        langue = self.app.langue
        self.app.sous_titre.configure(text=self.sous_titre()) if self.app.page == "seed" else None
        if self.vue.get() == "indices":
            self._indices(gen, seed, cherche, langue)
        else:
            self._spoiler(gen, titre, seed, cherche, langue)
        for w, montre in ((self.note, self.note["text"]), (self.legende, self.legende.winfo_children())):   # pas de vide
            w.pack_forget()
            if montre:
                w.pack(fill="x", pady=(0, 10), before=self.corps)

    def _indices(self, gen, seed, cherche, langue):
        graine = seed["graine"] if seed else None
        if graine != self.graine_indices:
            self.graine_indices, self.reveles = graine, set()
        importants = seed and gen.objets_importants(seed)
        self.note.configure(text=self.t("note_indices", graine=graine) if importants else
                            self.t("indices_aucun") if seed else self.t("spoiler_aucun"))
        objets, pieces = gen.indices(seed, langue) if importants else ([], [])
        cache = self.t("indice_cache")
        n = 0
        for nom, lignes in (("carte_indices_objets", objets),
                            ("carte_indices_pieces", [(l, self.t("indice_important" if f else "indice_rien"), f)
                                                      for l, _, f in pieces])):
            tab = self.tables[nom]
            tab.delete(*tab.get_children())
            lignes = [(f"l{k}", v) for k, v in enumerate(lignes) if not cherche or cherche in sans_accents(v[0])]
            n += len(lignes)
            for i, (iid, v) in enumerate(lignes):
                vu = lambda c: (nom, iid, c) in self.reveles         # noqa: E731
                tags = ["impair"] if i % 2 else []
                if nom == "carte_indices_objets":
                    valeurs = (v[0], v[1] if vu("#2") else cache, v[2] if vu("#3") else cache)
                    if v[3]:
                        tags.append(v[3])
                else:
                    valeurs = (v[0], v[1] if vu("#2") else cache)
                    if vu("#2") and v[2]:
                        tags.append("important")
                tab.insert("", "end", iid=iid, values=valeurs, tags=tags)
        self.compte.configure(text=self.t("resultats_recherche", n=n) if cherche and seed else "")

    def reveler(self, table, e):
        tab = self.tables[table]
        ligne, col = tab.identify_row(e.y), tab.identify_column(e.x)
        if ligne and col != "#1":
            self.reveles.add((table, ligne, col))
            self.remplir()

    def _spoiler(self, gen, titre, seed, cherche, langue):
        tab, vue = self.tab_spoiler, self.vue.get()
        tab.delete(*tab.get_children())
        for v in (self.carte_chemin, self.voile, self.cadre_spoiler, self.cadre_chemin):
            v.pack_forget()
        self.compte.configure(text="")
        vide = "spoiler_aucun" if not seed else "seed_sans_ennemis" if vue == "ennemis" and not seed.get("ennemis") else \
            "seed_sans_portes" if vue == "portes" and not seed.get("portes") else None
        if vide:
            self.note.configure(text=self.t(vide))
            return
        self.note.configure(text="")
        if vue == "portes":
            self._preparer_chemin(gen, seed)
            self.carte_chemin.pack(fill="x", pady=(0, 10))
            if self.etapes:
                self._etapes(cherche)
                return
        if vue not in self.visibles:
            self.voile_texte.configure(text=self.t("spoiler_masque_vue", titre=titre))
            self.voile.pack(fill="both", expand=True)
            return
        self.cadre_spoiler.pack(fill="both", expand=True)
        self.note.configure(text="  ·  ".join(gen.resume_spoiler(seed, langue, (SPOILERS[vue][0],))))
        voulue = {"ennemis": "ennemi", "portes": "porte"}.get(vue)
        lignes = [(f"{p} · {n}" if n else p, avant, apres, famille)
                  for p, n, avant, apres, famille in gen.lignes_spoiler(seed, langue)
                  if (famille == voulue if voulue else famille not in ("ennemi", "porte"))]
        if cherche:
            lignes = [l for l in lignes if cherche in sans_accents(" ".join(l[:3]))]
        col, inverse = self.tri
        lignes.sort(key=lambda l: sans_accents(l[COLONNES.index(col)]), reverse=inverse)
        for i, (lieu, avant, apres, famille) in enumerate(lignes):
            tags = ["impair"] if i % 2 else []
            tags.append("meme" if avant == apres else famille) if (avant == apres or famille) else None
            tab.insert("", "end", values=(lieu, avant, apres), tags=tags)
        self.compte.configure(text=self.t("resultats_recherche", n=len(lignes)) if cherche else "")

    def _etapes(self, cherche):
        tab = self.tab_chemin
        tab.delete(*tab.get_children())
        self.cadre_chemin.pack(fill="both", expand=True)
        for i, etape in enumerate(self.etapes):
            if not cherche or cherche in sans_accents(" ".join(etape)):
                tab.insert("", "end", values=(i + 1, *etape), tags=(["impair"] if i % 2 else []) + (["besoin"] if etape[3] else []))


PAGE = Seed
