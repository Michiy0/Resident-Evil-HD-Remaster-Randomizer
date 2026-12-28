"""Sons et musiques, en version légère (Jojo, 28/12/2026) : les mélanges seulement. Choisir un par un, ajouter ses fichiers,
écouter et les voix japonaises cachées restent sur l'appli ordinateur ; mêmes préférences qu'elle. À part des seeds."""
from appli import systeme

from ..elements import Action, Interrupteur, Section, Texte
from ..moteur import Page
from ..style import C

# (préférence, texte, note, valeur de départ) : les mêmes que dans l'appli ordinateur
MUSIQUES = (("sons_jeu", "sons_melanger", "sons_note_melanger", "1"),
            ("sons_ambiances", "sons_ambiances", "sons_note_ambiances", "0"))
BRUITS = (("sons_bruits_ennemis", "sons_ennemis", "sons_note_ennemis", "0"),
          ("sons_bruits_armes", "sons_armes", "sons_note_armes", "0"),
          ("sons_bruits_decors", "sons_decors", "sons_note_decors", "0"))


class Sons(Page):
    titre = "onglet_sons"
    icone = "sons"

    def titre_rail(self):
        return self.appli.t("deck_sons")

    def sous_titre(self):
        return self.appli.t("deck_sons_note")

    def construire(self):
        a, t = self.appli, self.appli.t
        self.sons_occupe, self.sons_etat = False, (None, None)       # (musiques, bruitages) installés
        self._lire_reglages()
        libre = lambda: a.etat.trouve and not self.sons_occupe       # noqa: E731
        self.elements = []
        for titre, reglages in (("sons_vue_musiques", MUSIQUES), ("sons_vue_bruits", BRUITS)):
            self.elements.append(Section(lambda c=titre: t(c)))
            for cle, texte, note, _ in reglages:
                self.elements.append(Interrupteur(lambda c=texte: t(c), lambda c=cle: self.sons[c],
                                                  lambda b, c=cle: self._regler_son(c, b), note=lambda n=note: t(n),
                                                  actif=libre))
        self.elements += [
            Texte(self._texte_sons, 22, self._couleur_sons),
            Action(lambda: t("sons_installer"), self.installer_sons, genre="primaire",
                   actif=lambda: libre() and any(self._voulus()), note=lambda: t("sons_note_bruits")),
            Action(lambda: t("deck_sons_origine"), self.remettre_sons,
                   actif=lambda: libre() and self.sons_etat != (None, None))]

    def _lire_reglages(self):
        self.sons = {cle: self.appli.prefs.get(cle, defaut) == "1" for cle, _, _, defaut in MUSIQUES + BRUITS}

    def montrer(self):
        self._lire_reglages()                                        # l'appli ordinateur a pu les changer
        if self.appli.etat.dossier:
            self.appli.executer(self._lire_sons, self._sons_lus, self.appli.etat.dossier)

    def _regler_son(self, cle, oui):
        self.sons[cle] = oui
        self.appli.prefs.set(cle, "1" if oui else "0")

    def _voulus(self):
        """(des musiques à mélanger ?, familles de bruitages à mélanger)"""
        return (self.sons["sons_jeu"] or self.sons["sons_ambiances"],
                [f for f in ("ennemis", "armes", "decors") if self.sons["sons_bruits_" + f]])

    def _texte_sons(self):
        t, e = self.appli.t, self.appli.etat
        if self.sons_occupe:
            return t("sons_en_cours")
        if not e.trouve:
            return t("qdv_pas_de_jeu")
        if self.sons_etat == (None, None):
            return t("deck_sons_aucun")
        if e.dll != "ok":
            return t("sons_etat_dll")
        musiques, bruits = self.sons_etat
        return t("deck_sons_etat", n=musiques[0] if musiques else 0, b=bruits[0] if bruits else 0)

    def _couleur_sons(self):
        e = self.appli.etat
        if self.sons_occupe or (e.trouve and self.sons_etat == (None, None)):
            return C.doux
        return C.ok if e.trouve and e.dll == "ok" else C.ambre

    def installer_sons(self):
        """Une partie sans rien de coché retrouve ses sons d'origine, sauf si elle contient ceux du joueur (posés par
        l'appli ordinateur) : ils restent."""
        (musiques, familles), choix = self._voulus(), dict(self.sons)

        def travail(dossier):
            import musiques_jeu
            import sons_jeu
            if familles:                                             # d'abord : la seule partie qui lit les archives du jeu
                sons_jeu.installer(dossier, familles, japonais=False)
            elif not (sons_jeu.etat(dossier) or (0, 0))[1]:
                sons_jeu.retirer(dossier)
            if musiques:
                musiques_jeu.installer(dossier, musiques_jeu.tirer(choix["sons_jeu"], choix["sons_ambiances"]))
            elif not (musiques_jeu.etat(dossier) or (0, 0))[1]:
                musiques_jeu.retirer(dossier)
        self._lancer_sons(travail, "deck_sons_installes")

    def remettre_sons(self):
        def travail(dossier):
            import musiques_jeu
            import sons_jeu
            musiques_jeu.retirer(dossier)
            sons_jeu.retirer(dossier)
        self._lancer_sons(travail, "deck_sons_remis")

    @staticmethod
    def _lire_sons(dossier):
        import musiques_jeu
        import sons_jeu
        return musiques_jeu.etat(dossier), sons_jeu.etat(dossier)

    def _lancer_sons(self, travail, message):
        a, t, dossier = self.appli, self.appli.t, self.appli.etat.dossier
        self.sons_occupe = True

        def fil():
            erreur = None
            try:
                if systeme.jeu_lance():
                    raise systeme.JeuLance()
                travail(dossier)
            except Exception as e:                                   # l'état est relu même après un échec à mi-chemin
                erreur = e
            return erreur, self._lire_sons(dossier)

        def fini(r):
            self.sons_occupe = False
            erreur = r
            if not isinstance(r, Exception):
                erreur, self.sons_etat = r
            if isinstance(erreur, systeme.JeuLance):
                a.toast(t("qdv_jeu_lance_option"), "alerte")
            elif erreur:
                a.toast(t("qdv_erreur", erreur=str(erreur)), "danger")
            else:
                a.toast(t(message))
        a.executer(fil, fini)

    def _sons_lus(self, r):
        if not isinstance(r, Exception) and not self.sons_occupe:
            self.sons_etat = r
