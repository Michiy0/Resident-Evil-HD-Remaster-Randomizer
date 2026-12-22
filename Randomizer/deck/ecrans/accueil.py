"""Accueil : trois tuiles d'état (jeu, DLL, seed), un grand bouton pour l'étape à faire maintenant (choisir le
dossier, installer la DLL, créer une seed ou lancer le jeu), puis les autres actions en lignes."""
from pathlib import Path

from appli import systeme

from ..elements import Action, Heros, Section, Tuiles
from ..moteur import Page
from ..style import C


class Accueil(Page):
    titre = "nav_accueil"
    icone = "accueil"

    def construire(self):
        a, t = self.appli, self.appli.t
        e = lambda: a.etat                                       # noqa: E731
        self.elements = [
            Tuiles(self._tuiles),
            Heros(self._heros_texte, self._heros_sous, self._heros_action, actif=lambda: not e().tourne),
            Section(lambda: t("deck_actions")),
            Action(lambda: t("lancer_jeu"), a.lancer_jeu, actif=lambda: not e().tourne,
                   si=lambda: e().trouve and self._etape() != "jouer"),
            Action(lambda: t("aller_generer"), lambda: a.aller(1), si=lambda: e().pret),
            Action(lambda: t("maj_dll" if e().dll == "ancienne" else "installer_dll"), self.installer_dll,
                   actif=lambda: not e().tourne, si=lambda: e().trouve and e().dll in ("absente", "ancienne")
                   and self._etape() != "dll"),
            Action(lambda: t("supprimer_seed"), self.supprimer_seed, note=lambda: t("sans_randomizer"),
                   genre="danger", actif=lambda: not e().tourne, si=lambda: bool(e().seed)),
            Action(lambda: t("desinstaller_dll"), self.retirer_dll, note=lambda: t("note_desinstaller"),
                   genre="danger", actif=lambda: not e().tourne, si=lambda: e().dll in ("ok", "ancienne")),
            Section(lambda: t("etape_jeu")),
            Action(lambda: t("deck_option_lancement"), self.option_lancement, note=lambda: t("deck_option_note"),
                   si=lambda: e().trouve),
            Action(lambda: t("deck_choisir_dossier"), self.choisir_dossier,
                   valeur=lambda: Path(e().dossier).name if e().trouve else "", note=lambda: e().dossier or None),
            Action(lambda: t("deck_chercher_jeu"), self.chercher),
        ]

    # ------------------------------------------------------------------ état
    def _etape(self):
        e = self.appli.etat
        if not e.trouve:
            return "dossier"
        if e.dll in ("absente", "ancienne"):
            return "dll"
        if not e.seed:
            return "seed"
        return "jouer"

    def sous_titre(self):
        e, t = self.appli.etat, self.appli.t
        if e.tourne:
            return t("deck_sous_tourne")
        return t({"dossier": "deck_sous_absent", "dll": "deck_sous_dll", "seed": "deck_sous_seed",
                  "jouer": "deck_sous_pret"}[self._etape()])

    def couleur_sous_titre(self):
        e = self.appli.etat
        if e.tourne:
            return C.ambre
        return {"dossier": C.danger, "dll": C.ambre, "seed": C.doux, "jouer": C.ok}[self._etape()]

    def _tuiles(self):
        e, t = self.appli.etat, self.appli.t
        jeu = (t("deck_tuile_jeu"), t("deck_trouve") if e.trouve else t("deck_introuvable"),
               C.ok if e.trouve else C.danger, "Resident Evil HD Remaster" if e.trouve else "—")
        etat_dll = {"ok": ("deck_a_jour", C.ok), "ancienne": ("deck_a_mettre_a_jour", C.ambre),
                    "absente": ("deck_absente", C.ambre), "etrangere": ("deck_autre_dll", C.danger)}[e.dll]
        dll = (t("deck_tuile_dll"), t(etat_dll[0]), etat_dll[1] if e.trouve else C.grise,
               t("deck_version_dll", version=systeme.VERSION))
        seed = (t("deck_tuile_seed"), t("deck_installee") if e.seed else t("deck_aucune"),
                C.ok if e.seed else C.grise,
                t("deck_graine_n", graine=e.seed[0]) if e.seed else t("deck_partie_normale"))
        return [jeu, dll, seed]

    def _heros_texte(self):
        t, e = self.appli.t, self.appli.etat
        return {"dossier": t("deck_choisir_dossier"), "dll": t("maj_dll" if e.dll == "ancienne" else "installer_dll"),
                "seed": t("aller_generer"), "jouer": t("lancer_jeu")}[self._etape()]

    def _heros_sous(self):
        t = self.appli.t
        return t({"dossier": "deck_heros_dossier", "dll": "deck_heros_dll", "seed": "deck_heros_seed",
                  "jouer": "deck_heros_jouer"}[self._etape()])

    def _heros_action(self):
        {"dossier": self.choisir_dossier, "dll": self.installer_dll, "seed": lambda: self.appli.aller(1),
         "jouer": self.appli.lancer_jeu}[self._etape()]()

    def montrer(self):
        self.appli.rafraichir_etat()

    # ------------------------------------------------------------------ actions
    def installer_dll(self):
        a = self.appli
        a.executer(systeme.installer_dll, self._fin, a.etat.dossier)

    def _fin(self, r):
        a = self.appli
        if isinstance(r, systeme.JeuLance):
            a.toast(a.t("install_jeu_lance"), "alerte")
        elif isinstance(r, Exception):
            a.toast(a.t("deck_err_dll", e=r), "danger")
        else:
            a.toast(a.t("dll_installee"))
        a.rafraichir_etat()

    def retirer_dll(self):
        a = self.appli
        a.dialogue(a.t("desinstaller_dll"), a.t("confirmer_desinstaller"),
                   [(a.t("desinstaller_dll"), lambda: self._faire(systeme.retirer_dll), "danger"),
                    (a.t("annuler"), None, "annuler")])

    def supprimer_seed(self):
        a = self.appli
        a.dialogue(a.t("supprimer_seed"), a.t("confirmer_supprimer_seed"),
                   [(a.t("supprimer_seed"), lambda: self._faire(systeme.retirer_seed), "danger"),
                    (a.t("annuler"), None, "annuler")])

    def _faire(self, fonction):
        a = self.appli
        try:
            fonction(a.etat.dossier)
            a.son("ok")
        except systeme.JeuLance:
            a.toast(a.t("install_jeu_lance"), "alerte")
        except Exception as erreur:
            a.toast(str(erreur), "danger")
        a.rafraichir_etat()

    def option_lancement(self):
        a = self.appli
        option = systeme.OPTION_PROTON_DINPUT8 if a.etat.dinput8 else systeme.OPTION_PROTON
        a.dialogue(a.t("deck_option_lancement"), a.t("deck_proton_note") + "\n\n" + option,
                   [(a.t("copier"), lambda: a.copier(option), "primaire"), (a.t("deck_fermer"), None, "normal")])

    def choisir_dossier(self):
        from .dossier import Navigateur
        a = self.appli
        a.ouvrir(Navigateur(a, Path(a.etat.dossier) if a.etat.dossier else None, self._dossier_choisi))

    def _dossier_choisi(self, chemin):
        a = self.appli
        if not (Path(chemin) / "bhd.exe").exists():
            a.toast(a.t("deck_pas_bhd"), "danger")
            return
        a.prefs.set("dossier_jeu", str(chemin))
        a.rafraichir_etat()

    def chercher(self):
        a = self.appli
        a.prefs.set("dossier_jeu", "")
        a.rafraichir_etat(chercher=True)
