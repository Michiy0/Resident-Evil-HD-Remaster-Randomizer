"""Accueil : trois tuiles d'état (jeu, DLL, seed), un grand bouton pour l'étape à faire maintenant (choisir le
dossier, installer la DLL, créer une seed ou lancer le jeu), puis les autres actions en lignes."""
from pathlib import Path

from appli import systeme
from appli.version import MISES_A_JOUR

from .. import TEST, VERSION, VERSION_AFFICHEE
from ..elements import Action, Heros, Section, Selecteur, Tuiles
from ..moteur import Page
from ..style import C

# même nom que le fichier de l'appli : si le joueur l'avait déjà ajoutée à la main, l'entrée est mise à jour
NOM_STEAM = "Resident Evil HD Remaster Randomizer Deck"


class Accueil(Page):
    titre = "nav_accueil"
    icone = "accueil"

    def construire(self):
        a, t = self.appli, self.appli.t
        self.steam_en_cours = False
        self.maj, self.maj_etat, self.maj_pct = None, "attente", 0       # attente, cherche, ok, rate, charge
        self.maj_cherchee, self.canal = False, None
        e = lambda: a.etat                                       # noqa: E731
        self.elements = [
            Tuiles(self._tuiles),
            Heros(self._heros_texte, self._heros_sous, self._heros_action, actif=lambda: not e().tourne),
            Action(self._maj_titre, self.mettre_a_jour, genre="primaire", si=lambda: bool(self._maj_info()),
                   actif=lambda: self.maj_etat != "charge", note=self._maj_note, aide=lambda: t("maj_installer")),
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
            Section("Steam"),
            Action(lambda: t("ajouter_steam"), self.ajouter_steam, note=lambda: t("deck_steam_note"),
                   actif=lambda: not self.steam_en_cours),
            Action(lambda: t("deck_option_lancement"), self.option_lancement, note=lambda: t("deck_option_note"),
                   si=lambda: e().trouve),
            Section(lambda: t("etape_jeu")),
            Action(lambda: t("deck_choisir_dossier"), self.choisir_dossier,
                   valeur=lambda: Path(e().dossier).name if e().trouve else "", note=lambda: e().dossier or None),
            Action(lambda: t("deck_chercher_jeu"), self.chercher),
            Section(lambda: t("deck_maj_section"), si=lambda: MISES_A_JOUR),
            Action(lambda: t("maj_verifier"), lambda: self.chercher_maj(True), valeur=self._maj_valeur,
                   actif=lambda: self.maj_etat not in ("cherche", "charge"), note=self._maj_note,
                   si=lambda: MISES_A_JOUR),
            Selecteur(lambda: t("deck_maj_canal"), lambda: [(False, t("deck_maj_stables")), (True, t("deck_maj_tests"))],
                      self._canal, self._changer_canal,
                      note=lambda: t("info_versions_test") if self._canal() else None, si=lambda: MISES_A_JOUR),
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
        if MISES_A_JOUR and not self.maj_cherchee:                      # une fois, au démarrage
            self.maj_cherchee = True
            self.chercher_maj()

    # ------------------------------------------------------------------ mises à jour de l'appli (mise_a_jour.py)
    def _canal(self):
        """Versions de test proposées ? Par défaut : oui si l'appli installée en est une."""
        if self.canal is None:                         # lu une fois : demandé à chaque image
            pref = self.appli.prefs.get("versions_test_deck")
            self.canal = bool(TEST) if pref in (None, "") else pref == "1"
        return self.canal

    def _changer_canal(self, tests):
        self.canal = tests
        self.appli.prefs.set("versions_test_deck", "1" if tests else "0")

    def _maj_info(self):
        return self.maj and self.maj["test" if self._canal() else "stable"]

    def _maj_titre(self):
        t, info = self.appli.t, self._maj_info()
        if self.maj_etat == "charge":
            return t("maj_telechargement", pct=self.maj_pct)
        return f"{t('maj_installer')} : v{info['version']}" if info else ""

    def _maj_note(self):
        return self.appli.t("deck_maj_note", version=VERSION_AFFICHEE)

    def _maj_valeur(self):
        t, info = self.appli.t, self._maj_info()
        if self.maj_etat in ("cherche", "attente"):
            return t("deck_maj_recherche")
        if info:
            return f"v{info['version']}"
        return t("maj_a_jour") if self.maj_etat == "ok" else t("maj_hors_ligne" if not self._attente() else "maj_limite")

    @staticmethod
    def _attente():
        """Minutes à attendre quand GitHub a refusé (trop de demandes dans l'heure), 0 sinon."""
        import time
        import mise_a_jour
        reste = mise_a_jour.limite_jusqu_a - time.time()
        return int(reste // 60) + 1 if reste > 0 else 0

    def chercher_maj(self, manuelle=False):
        a, t = self.appli, self.appli.t
        self.maj_etat = "cherche"

        def travail():
            import mise_a_jour
            mise_a_jour.nettoyer()                     # restes d'une mise à jour interrompue
            return mise_a_jour.chercher_deck(VERSION)

        def fin(r):
            rate = r is None or isinstance(r, Exception)
            self.maj_etat = "rate" if rate else "ok"
            if not rate:
                self.maj = r
            if not manuelle:
                return
            minutes = self._attente()
            if rate:
                a.toast(t("maj_limite_note", n=minutes) if minutes else t("maj_hors_ligne"), "alerte")
            elif not self._maj_info():
                a.toast(t("maj_a_jour"))
            else:
                self.mettre_a_jour()
        a.executer(travail, fin)

    def mettre_a_jour(self):
        """Télécharge la nouvelle version, la met à la place de ce fichier (même nom : le raccourci Steam reste bon)
        et la lance. Lancée depuis Python : ouvre seulement la page."""
        import mise_a_jour
        a, t, info = self.appli, self.appli.t, self._maj_info()
        if not info or self.maj_etat == "charge":
            return
        versions = {"version": info["version"], "actuelle": VERSION}
        if mise_a_jour.programme_actuel():
            a.dialogue(t("maj_installer"), t("maj_confirmer", **versions),
                       [(t("maj_installer"), lambda: self._telecharger(info), "primaire"),
                        (t("annuler"), None, "annuler")])
        else:
            a.dialogue(t("maj_installer"), t("maj_page", **versions),
                       [(t("deck_maj_page"), lambda: self._page(info), "primaire"), (t("annuler"), None, "annuler")])

    def _page(self, info):
        try:
            systeme.ouvrir(info["page"])
        except OSError as erreur:
            self.appli.toast(str(erreur), "danger")

    def _telecharger(self, info):
        import mise_a_jour
        a, t = self.appli, self.appli.t
        self.maj_etat, self.maj_pct = "charge", 0
        self.choix = next((i for i, e in enumerate(self.navigables()) if getattr(e, "texte", None) == self._maj_titre), 0)

        def progres(fraction):                         # (fil) simple nombre, relu à chaque image
            self.maj_pct = int(fraction * 100)

        def fin(r):
            erreur = r if isinstance(r, Exception) else None
            if erreur is None:
                try:
                    mise_a_jour.remplacer_et_relancer(r, mise_a_jour.programme_actuel())
                    a.quitter()                        # la nouvelle version vient d'être lancée
                    return
                except Exception as e:
                    erreur = e
            self.maj_etat = "ok"
            a.dialogue(t("maj_installer"), t("maj_erreur", e=erreur),
                       [(t("deck_maj_page"), lambda: self._page(info), "primaire"), (t("annuler"), None, "annuler")])
        a.executer(mise_a_jour.telecharger, fin, info, mise_a_jour.programme_actuel(), progres)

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

    def ajouter_steam(self):
        """Raccourci hors Steam avec ses images (steam_raccourci.py). Steam doit être fermé : l'appli propose de le
        fermer, sauf si c'est lui qui l'a lancée (mode Jeu)."""
        import steam_raccourci
        a, t = self.appli, self.appli.t
        if steam_raccourci.depuis_steam():
            a.dialogue(t("ajouter_steam"), t("deck_steam_deja"), [(t("deck_fermer"), None, "normal")])
        elif steam_raccourci.steam_lance():
            a.dialogue(t("ajouter_steam"), t("deck_steam_ouvert"),
                       [(t("deck_steam_fermer"), self._ajouter_steam, "primaire"), (t("annuler"), None, "annuler")])
        else:
            self._ajouter_steam()

    def _ajouter_steam(self):
        import steam_raccourci
        a = self.appli
        if systeme.jeu_lance():
            a.toast(a.t("install_jeu_lance"), "alerte")
            return
        self.steam_en_cours = True
        if steam_raccourci.steam_lance():
            a.toast(a.t("deck_steam_attente"), "alerte", 40)

        def travail():
            if not steam_raccourci.fermer_steam():
                raise RuntimeError("deck_steam_rate")
            return steam_raccourci.ajouter(str(systeme.ICI / "lancer_deck.py"), systeme.ressource, NOM_STEAM)
        a.executer(travail, self._steam_fini)

    def _steam_fini(self, r):
        import steam_raccourci
        a, t = self.appli, self.appli.t
        self.steam_en_cours = False
        a.toasts.clear()                               # « Fermeture de Steam… »
        if isinstance(r, RuntimeError):
            a.dialogue(t("ajouter_steam"), t("deck_steam_rate" if str(r) == "steam_ouvert" else str(r)),
                       [(t("deck_fermer"), None, "normal")])
        elif isinstance(r, Exception):
            a.dialogue(t("ajouter_steam"), t("steam_erreur", e=r), [(t("deck_fermer"), None, "normal")])
        else:
            a.dialogue(t("deck_steam_fait_titre"), t("deck_steam_fait"),
                       [(t("deck_steam_ouvrir"), steam_raccourci.lancer_steam, "primaire"),
                        (t("deck_fermer"), None, "normal")])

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
