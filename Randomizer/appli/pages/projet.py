"""Aider le projet : le mode relevé, puis l'avancement des relevés en dessous, sur toute la largeur. Les crédits ont leur propre
page (credits.py)."""
import tkinter as tk
import webbrowser

from .. import systeme
from ..theme import C
from ..widgets import Bouton, Carte, Defilable, Flux, Interrupteur, Texte
from . import Page


class Projet(Page):
    sous = None

    def construire(self):
        P, t = self.P, self.t
        zone = Defilable(self)
        zone.pack(fill="both", expand=True)
        c = zone.interieur
        c.columnconfigure(0, weight=1)

        gauche = tk.Frame(c, bg=C["fond"])
        gauche.grid(row=0, column=0, sticky="nsew")
        r = Carte(gauche, P, t("carte_releve"))
        r.pack(fill="x")
        Texte(r.corps, P, t("releve_intro"), fg=C["doux"]).pack(fill="x")
        ligne = tk.Frame(r.corps, bg=C["panneau"])
        ligne.pack(fill="x", pady=(12, 4))
        self.releve = tk.BooleanVar(self, self.app.etat.releve)
        self.inter = Interrupteur(ligne, self.releve)
        self.inter.pack(side="right")
        self.libelle_releve = tk.Label(ligne, text=t("releve_case"), font=P(10, "bold"), fg=C["texte"], bg=C["panneau"])
        self.libelle_releve.pack(side="left")
        self.releve.trace_add("write", lambda *_: self.basculer_releve())
        # pas de mode relevé avec une seed installée (Jojo et Nefer, 17/12/2026 : une seed d'une autre difficulté,
        # restée dans le jeu, coupait la note des objets ramassés) : il faut d'abord retirer la seed
        self.note_seed = Texte(r.corps, P, t("releve_seed_installee"), fg=C["danger"], taille=9)
        self.note_seed.pack(fill="x", pady=(0, 4))
        self.note_seed.pack_forget()
        self._apres_ligne = ligne
        Texte(r.corps, P, t("releve_prevention"), fg=C["ambre"], taille=9).pack(fill="x")
        for etape in ("etape1", "etape2", "etape3", "etape4", "releve_saccade"):
            Texte(r.corps, P, t(etape), fg=C["discret"], taille=9).pack(fill="x", pady=1)
        b = Flux(r.corps)
        b.pack(fill="x", pady=(12, 0))
        Bouton(b, P, t("journal_du_jeu"), lambda: self.journal(False))
        Bouton(b, P, t("journal_emplacement"), lambda: self.journal(True), icone_="dossier")
        # bouton normal (Nico, 16/12/2026 : en « fantome », sans fond à côté des deux autres, il paraissait grisé)
        Bouton(b, P, t("signaler_github"), lambda: webbrowser.open(systeme.URL_DEPOT + "/issues"), icone_="lien")
        # page de dons (Jojo, 18/12/2026)
        Bouton(b, P, t("soutenir_kofi"), lambda: webbrowser.open(systeme.URL_KOFI), icone_="cafe")
        b.placer()

        droite = tk.Frame(c, bg=C["fond"])
        droite.grid(row=1, column=0, sticky="nsew", pady=(16, 0))      # sous le mode relevé (Jojo, 12/12/2026)
        a = Carte(droite, P, t("carte_avancement"))
        a.pack(fill="x")
        self.toile = tk.Canvas(a.corps, bg=C["panneau"], highlightthickness=0, height=300)
        self.toile.pack(fill="x")
        self.note_av = Texte(a.corps, P, "", fg=C["discret"], taille=9)
        self.note_av.pack(fill="x", pady=(6, 0))
        self.avancement = getattr(self.app, "_avancement", None)
        self.toile.bind("<Configure>", lambda _: self.dessiner())
        if self.avancement is None:
            self.app.executer(self.calculer, self.calcule)


    # ------------------------------------------------------------------ relevé
    def etat_change(self, e):
        if hasattr(self, "releve") and self.releve.get() != e.releve:
            self._sans_ecrire = True
            self.releve.set(e.releve)
            self._sans_ecrire = False
        if hasattr(self, "inter"):
            # seed installée : la case ne peut plus être cochée (décocher reste possible)
            permis = e.trouve and (not e.seed or self.releve.get())
            self.inter.actif(permis)
            self.libelle_releve.configure(fg=C["texte"] if permis else C["grise"])
            if e.seed and not self.note_seed.winfo_manager():
                self.note_seed.pack(fill="x", pady=(0, 4), after=self._apres_ligne)
            elif not e.seed:
                self.note_seed.pack_forget()

    def basculer_releve(self):
        if getattr(self, "_sans_ecrire", False):
            return
        actif = self.releve.get()
        if actif and self.app.etat.seed:              # seed installée : refusé (voir etat_change)
            self.app.toast(self.t("releve_seed_installee"), "danger")
            self._sans_ecrire = True
            self.releve.set(False)
            self._sans_ecrire = False
            return
        try:
            systeme.ecrire_ini(self.app.etat.dossier, "Releve", "1" if actif else None)
        except (OSError, systeme.JeuLance) as e:
            self.app.toast(self.t("err_ini", e=e or self.t("install_jeu_lance")), "danger")
            self._sans_ecrire = True
            self.releve.set(not actif)
            self._sans_ecrire = False
            return
        self.app.toast(self.t("releve_active" if actif else "releve_desactive").split("\n")[0], "ok")
        self.app.actualiser_etat()

    def journal(self, emplacement):
        from pathlib import Path
        j = Path(self.app.etat.dossier or ".") / "randomizer_journal.txt"
        if not j.exists():
            return self.app.toast(self.t("pas_de_journal"), "alerte")
        systeme.montrer_fichier(j) if emplacement else systeme.ouvrir(j)

    # ------------------------------------------------------------------ avancement
    @staticmethod
    def calculer():
        import progression
        return progression.calculer(systeme.ressource("donnees_randomizer_RE1.xlsx"))

    def calcule(self, r):
        if isinstance(r, Exception):
            self.note_av.configure(text=self.t("avancement_indispo", e=r))
            return
        self.avancement = self.app._avancement = r
        self.dessiner()

    def dessiner(self):
        t, P, toile, res = self.t, self.P, self.toile, self.avancement
        toile.delete("all")
        if not res:
            toile.create_text(0, 14, text=self.t("recherche_jeu"), anchor="w", fill=C["discret"], font=P(9))
            return
        larg = max(toile.winfo_width(), 400)
        xb, xp = 170, larg - 120
        lb = max(xp - xb - 16, 60)
        total, y = res["total_pieces"] or 1, 12

        def barre(y, plein, pale):
            toile.create_rectangle(xb, y - 4, xb + lb, y + 4, fill=C["carte"], outline="")
            if pale > 0:
                toile.create_rectangle(xb, y - 4, xb + max(round(lb * (plein + pale)), 4), y + 4,
                                       fill=C["accent_fond"], outline="")
            if plein > 0:
                toile.create_rectangle(xb, y - 4, xb + max(round(lb * plein), 4), y + 4, fill=C["accent"], outline="")
        avant = None
        for (perso, diff), s in res["scenarios"].items():
            if avant and perso != avant:
                y += 6
            if perso != avant:
                toile.create_text(0, y, text=perso, anchor="w", fill=C["texte"], font=P(10, "bold"))
            avant = perso
            toile.create_text(62, y, text=t(f"diff_{diff}"), anchor="w", fill=C["doux"], font=P(9))
            barre(y, s["completes"] / total, s["visitees"] / total)
            toile.create_text(xp, y, text=f"{round(100 * s['completes'] / total)} %", anchor="w", fill=C["texte"],
                              font=P(10, "bold"))
            toile.create_text(xp + 46, y, text=f"{s['completes']}/{res['total_pieces']}", anchor="w",
                              fill=C["discret"], font=P(8))
            y += 22                     # lignes resserrées : la page tient sans défiler en 1480×820
        y += 4
        toile.create_text(0, y, text=t("armes_bonus"), anchor="w", fill=C["texte"], font=P(10, "bold"))
        if res["bonus_total"]:
            barre(y, res["bonus_connus"] / res["bonus_total"], 0)
            toile.create_text(xp, y, text=f"{res['bonus_connus']}/{res['bonus_total']}", anchor="w",
                              fill=C["texte"], font=P(10, "bold"))
        toile.configure(height=y + 10)
        self.note_av.configure(text=t("note_avancement", total=res["total_pieces"], version=systeme.VERSION))



PAGE = Projet
