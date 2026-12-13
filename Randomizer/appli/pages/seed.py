"""Ma seed : Indices et Spoiler réunis (un sélecteur), une seule recherche pour les deux. Le spoiler reste caché
derrière un voile tant qu'on ne l'a pas demandé ; chaque case d'indice se révèle d'un clic."""
import json
import tkinter as tk
import unicodedata
from tkinter import ttk

from .. import systeme
from ..theme import FAMILLES, C
from ..widgets import Bouton, Carte, Segment, Texte
from . import Page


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
        self.reveles, self.graine_indices, self.spoiler_visible = set(), None, False
        self.tri = ("lieu", False)
        barre = tk.Frame(self, bg=C["fond"])
        barre.pack(fill="x", pady=(0, 12))
        Segment(barre, P, (("indices", t("onglet_indices")), ("spoiler", t("onglet_spoiler"))), self.vue,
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
        self.voile = Carte(self.v_spoiler, P)
        tk.Label(self.voile.corps, text="" if P.icones else "◉", font=P.icone(28), fg=C["accent"],
                 bg=C["panneau"]).pack(pady=(30, 8))
        self.voile_texte = Texte(self.voile.corps, P, "", fg=C["doux"], justify="center", anchor="center")
        self.voile_texte.pack(fill="x", padx=60)
        Bouton(self.voile.corps, P, t("afficher_spoiler"), self.montrer_spoiler, genre="primaire").pack(pady=(16, 30))
        cadre, self.tab_spoiler = tableau(self.v_spoiler, P, ("lieu", "origine", "nouveau"), (420, 260, 300),
                                          [t(f"col_{c}") for c in ("lieu", "origine", "nouveau")])
        self.cadre_spoiler = cadre
        for col in ("lieu", "origine", "nouveau"):
            self.tab_spoiler.heading(col, command=lambda c=col: self.trier(c))
        self.changer_vue()

    def sous_titre(self):
        titre, seed = self.seed()
        return f"{titre} · {self.t('graine')} {seed['graine']}" if seed else self.t("spoiler_aucun")

    def a_l_affichage(self):
        self.remplir()

    def nouvelle_seed(self):
        self.spoiler_visible = False
        self.changer_vue()

    def changer_vue(self):
        for v in (self.v_indices, self.v_spoiler):
            v.pack_forget()
        (self.v_indices if self.vue.get() == "indices" else self.v_spoiler).pack(fill="both", expand=True)
        for w in self.legende.winfo_children():
            w.destroy()
        familles = ("cle", "enigme", "arme") if self.vue.get() == "indices" else tuple(FAMILLES)
        for f in familles:
            tk.Label(self.legende, text="●", fg=FAMILLES[f], bg=C["fond"], font=self.P(9)).pack(side="left")
            tk.Label(self.legende, text=self.t(f"legende_{f}"), fg=C["doux"], bg=C["fond"], font=self.P(9)).pack(
                side="left", padx=(4, 14))
        self.remplir()

    def montrer_spoiler(self):
        self.spoiler_visible = True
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
        tab = self.tab_spoiler
        tab.delete(*tab.get_children())
        if not seed:
            self.note.configure(text=self.t("spoiler_aucun"))
            self.cadre_spoiler.pack_forget()
            self.voile.pack_forget()
            return
        if not self.spoiler_visible:
            self.note.configure(text="")
            self.voile_texte.configure(text=self.t("spoiler_masque", titre=titre))
            self.cadre_spoiler.pack_forget()
            self.voile.pack(fill="both", expand=True)
            self.compte.configure(text="")
            return
        self.voile.pack_forget()
        self.cadre_spoiler.pack(fill="both", expand=True)
        self.note.configure(text="  ·  ".join(gen.resume_spoiler(seed, langue)))
        lignes = [(f"{p} · {n}" if n else p, avant, apres, famille)
                  for p, n, avant, apres, famille in gen.lignes_spoiler(seed, langue)]
        if cherche:
            lignes = [l for l in lignes if cherche in sans_accents(" ".join(l[:3]))]
        col, inverse = self.tri
        lignes.sort(key=lambda l: sans_accents(l[("lieu", "origine", "nouveau").index(col)]), reverse=inverse)
        for i, (lieu, avant, apres, famille) in enumerate(lignes):
            tags = ["impair"] if i % 2 else []
            tags.append("meme" if avant == apres else famille) if (avant == apres or famille) else None
            tab.insert("", "end", values=(lieu, avant, apres), tags=tags)
        self.compte.configure(text=self.t("resultats_recherche", n=len(lignes)) if cherche else "")


PAGE = Seed
