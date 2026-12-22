"""Accueil : les trois étapes (jeu, DLL, seed) l'une sous l'autre, chacune avec son état et ses actions ; l'option
Proton en dessous (Linux). Remplace l'onglet Installation et le pied de page de l'appli actuelle."""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from .. import i18n, systeme
from ..theme import C
from ..widgets import Bouton, Carte, badge, Defilable, Infobulle, Pastille, Texte, dialogue
from . import Page


class Accueil(Page):
    sous = "accueil_sous"

    def construire(self):
        P, t = self.P, self.t
        zone = Defilable(self)
        zone.pack(fill="both", expand=True)
        c = zone.interieur
        if systeme.SOUS_WINE:
            Texte(c, P, t("alerte_proton"), fg=C["ambre"], gras=True).pack(fill="x", pady=(0, 12))
        etapes = tk.Frame(c, bg=C["fond"])
        etapes.pack(fill="x")
        etapes.columnconfigure(0, weight=1)
        self.cartes = {}
        for i, (cle, titre) in enumerate((("jeu", "etape_jeu"), ("dll", "etape_dll"), ("seed", "etape_seed"))):
            carte = tk.Frame(etapes, bg=C["panneau"], highlightthickness=1, highlightbackground=C["bord"])
            # les trois étapes l'une sous l'autre, sur toute la largeur : jeu, DLL, seed (Jojo, 12/12/2026)
            carte.grid(row=i, column=0, sticky="nsew", pady=(0 if i == 0 else 12, 0))   # resserré : tient sans défiler
            tete = tk.Frame(carte, bg=C["panneau"])
            tete.pack(fill="x", padx=20, pady=(14, 0))
            numero = tk.Label(tete, text=str(i + 1), font=P(10, "bold"), bg=C["panneau"], fg=C["doux"],
                              compound="center", borderwidth=0, padx=0, pady=0)
            numero.pack(side="left")
            tk.Label(tete, text=t(titre), font=P(12, "bold", titre=True), bg=C["panneau"], fg=C["texte"]).pack(
                side="left", padx=(12, 0))
            pastille = Pastille(carte, P, t("recherche_jeu"), "chargement")
            pastille.pack(anchor="w", padx=20, pady=(10, 0))
            corps = tk.Frame(carte, bg=C["panneau"])
            corps.pack(fill="both", expand=True, padx=20, pady=(8, 0))
            actions = tk.Frame(carte, bg=C["panneau"])
            actions.pack(fill="x", padx=20, pady=(10, 14))
            self.cartes[cle] = (carte, numero, pastille, corps, actions)

        # 1. Jeu : dossier
        _, _, _, corps, actions = self.cartes["jeu"]
        ttk.Entry(corps, textvariable=self.app.dossier_jeu, font=P(10)).pack(fill="x")
        self.alerte_version = Texte(corps, P, "", fg=C["ambre"])
        Bouton(actions, P, t("parcourir"), self.choisir_dossier, icone_="dossier").pack(side="left")
        # 2. DLL
        _, _, _, corps, actions = self.cartes["dll"]
        Texte(corps, P, t("note_desinstaller"), fg=C["discret"], taille=9).pack(fill="x")
        self.b_dll = Bouton(actions, P, t("installer_dll"), self.installer_dll, genre="primaire")
        self.b_dll.pack(side="left")
        self.b_retirer = Bouton(actions, P, "", self.retirer_dll, genre="fantome", icone_="supprimer")
        self.b_retirer.pack(side="left", padx=(8, 0))
        Infobulle(self.b_retirer, P, t("desinstaller_dll"))
        Bouton(actions, P, t("journal_du_jeu"), self.ouvrir_journal_jeu).pack(side="left", padx=(8, 0))
        if systeme.SOUS_LINUX:           # aussi ici, visible sans défiler (Jojo, 22/12/2026 : introuvable sur le Deck)
            Bouton(actions, P, t("copier_option"), self.copier_proton, icone_="copier").pack(side="left", padx=(8, 0))
        # 3. Seed
        _, _, _, corps, actions = self.cartes["seed"]
        self.texte_seed = Texte(corps, P, "", fg=C["discret"], taille=9)
        self.texte_seed.pack(fill="x")
        self.b_generer = Bouton(actions, P, t("aller_generer"), lambda: self.app.afficher("generer"),
                                genre="primaire", icone_="generer")
        self.b_generer.pack(side="left")
        # bouton rouge avec son texte (Nefer, 17/12/2026 : la petite corbeille seule ne se voyait pas)
        self.b_suppr = Bouton(actions, P, t("supprimer_seed"), self.retirer_seed, genre="danger", icone_="supprimer")
        self.b_suppr.pack(side="left", padx=(8, 0))

        # Proton (Linux / Steam Deck seulement) ; « Ajouter à Steam » est dans la barre latérale (Jojo, 12/12/2026)
        if systeme.SOUS_LINUX:
            steam = Carte(c, P, t("proton_titre"))
            steam.pack(fill="x", pady=(12, 0))
            ligne = tk.Frame(steam.corps, bg=C["panneau"])
            ligne.pack(fill="x")
            self.option_proton = tk.StringVar(self, systeme.OPTION_PROTON)
            e = ttk.Entry(ligne, textvariable=self.option_proton, font=(P.mono, 10))
            e.state(["readonly"])
            e.pack(side="left", fill="x", expand=True)
            Bouton(ligne, P, t("copier"), self.copier_proton, icone_="copier").pack(side="left", padx=(8, 0))
            Texte(steam.corps, P, t("proton_note"), fg=C["discret"], taille=9).pack(fill="x", pady=(6, 0))

    # ------------------------------------------------------------------ état
    def etat_change(self, e):
        t = self.t
        self._etape("jeu", e.trouve, Path(e.dossier).name if e.trouve else i18n.sans_pastille(
            t("badge_jeu_introuvable")).split(":")[0], "ok" if e.trouve else "danger")
        if e.trouve and not e.version_ok:
            self.alerte_version.configure(text=t("badge_version"))
            self.alerte_version.pack(fill="x", pady=(8, 0))
        else:
            self.alerte_version.pack_forget()
        textes_dll = {"ok": ("badge_installe", "ok"), "ancienne": ("badge_dll_ancienne", "alerte"),
                      "etrangere": ("badge_autre_dll", "danger"), "absente": ("badge_origine", "alerte")}
        cle, ton = textes_dll[e.dll]
        self._etape("dll", e.dll == "ok", i18n.sans_pastille(t(cle)), ton if e.trouve else "neutre")
        self.b_dll.texte(t("maj_dll" if e.dll in ("ok", "ancienne") else "installer_dll"))
        self.b_dll.actif(e.trouve and e.dll != "etrangere" and e.dll != "ok" and systeme.ressource("xinput1_4.dll"))
        self.b_retirer.actif(e.trouve and e.dll in ("ok", "ancienne"))
        if e.seed:
            self._etape("seed", True, i18n.sans_pastille(t("badge_seed", graine=e.seed[0],
                                                           armes=t("badge_armes") if e.seed[1] else "")), "ok")
        else:
            self._etape("seed", False, i18n.sans_pastille(t("badge_aucune_seed")), "neutre")
        if e.releve:                     # boutons grisés en mode relevé : dire pourquoi (Jojo, 18/12/2026)
            self.texte_seed.configure(text=t("generer_bloque_releve"), fg=C["ambre"])
        else:
            self.texte_seed.configure(text=t("pret") if e.pret else "", fg=C["discret"])
        self.b_generer.actif(e.pret and not e.releve)        # pas de seed en mode relevé (Nefer, 18/12/2026)
        self.b_suppr.actif(bool(e.seed))
        if hasattr(self, "option_proton"):
            self.option_proton.set(systeme.OPTION_PROTON_DINPUT8 if e.dinput8 else systeme.OPTION_PROTON)

    def _etape(self, cle, fait, texte, ton):
        carte, numero, pastille, _, _ = self.cartes[cle]
        pastille.regler(texte, ton)
        # badge dessiné et lissé (coche verte quand l'étape est faite, numéro sinon)
        numero.configure(text="" if fait else str(("jeu", "dll", "seed").index(cle) + 1),
                         image=badge(26, C["panneau"], C["ok_fond"] if fait else C["carte"], C["ok"] if fait else None))
        carte.configure(highlightbackground=C["ok_fond"] if fait else C["bord"])

    # ------------------------------------------------------------------ actions
    def choisir_dossier(self):
        d = filedialog.askdirectory(title=self.t("choisir_dossier"), initialdir=self.app.dossier_jeu.get() or None)
        if d:
            self.app.dossier_jeu.set(str(Path(d)))

    def _garde(self):
        """Jamais d'écriture dans le dossier du jeu pendant qu'il tourne."""
        if systeme.jeu_lance():
            self.app.toast(self.t("install_jeu_lance"), "danger")
            return False
        return True

    def installer_dll(self):
        e = self.app.etat
        if not self._garde():
            return
        if not e.version_ok and not dialogue(self.app, self.t("installer_dll"), self.t("version_confirmer"),
                                             self.t("installer_dll"), self.t("annuler")):
            return
        self.b_dll.actif(False)
        self.app.executer(systeme.installer_dll, self._fin_dll, e.dossier)

    def _fin_dll(self, r):
        if isinstance(r, systeme.JeuLance):
            self.app.toast(self.t("install_jeu_lance"), "danger")
        elif isinstance(r, Exception):
            self.app.toast(self.t("err_copier_dll", e=r), "danger")
        else:
            self.app.toast(self.t("dll_installee", chemin=r), "ok")
        self.app.actualiser_etat()

    def retirer_dll(self):
        if not self._garde() or not dialogue(self.app, self.t("desinstaller_dll"), self.t("confirmer_desinstaller"),
                                             self.t("desinstaller_dll"), self.t("annuler"), "danger"):
            return
        try:
            systeme.retirer_dll(self.app.etat.dossier)
            self.app.toast(self.t("sans_randomizer"), "ok")
        except PermissionError:
            self.app.toast(self.t("pas_notre_dll"), "danger")
        except (OSError, systeme.JeuLance) as e:
            self.app.toast(str(e) or self.t("install_jeu_lance"), "danger")
        self.app.actualiser_etat()

    def retirer_seed(self):
        seed = self.app.etat.seed
        if not seed or not self._garde():
            return
        if dialogue(self.app, self.t("supprimer_seed"), self.t("confirmer_supprimer_seed", graine=seed[0], armes=self.t(
                "avec_armes") if seed[1] else ""), self.t("supprimer_seed"), self.t("annuler"), "danger"):
            try:
                systeme.retirer_seed(self.app.etat.dossier)
            except (OSError, systeme.JeuLance) as e:
                self.app.toast(str(e) or self.t("install_jeu_lance"), "danger")
            self.app.actualiser_etat()

    def ouvrir_journal_jeu(self):
        journal = Path(self.app.etat.dossier or ".") / "randomizer_journal.txt"
        if journal.exists():
            systeme.montrer_fichier(journal)
        else:
            self.app.toast(self.t("pas_de_journal"), "alerte")

    def copier_proton(self):
        systeme.copier_texte(self.app, self.option_proton.get())
        self.app.toast(self.t("copie_ok"), "ok")


PAGE = Accueil
