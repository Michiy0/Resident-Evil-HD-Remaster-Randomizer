"""Archipelago, en trois étapes comme l'appli ordinateur (Jojo, 31/12/2026) : créer son .yaml (yaml_archipelago.py, à part
de l'onglet Générer), l'envoyer à l'hôte (installer le monde .apworld si l'hôte, c'est toi), rejoindre la partie (serveur,
joueur, mot de passe au clavier à l'écran, option de lancement Steam) ; puis les derniers messages. Même client et mêmes préférences que
l'appli ordinateur (client_archipelago, ap_*)."""
import json
import time
from pathlib import Path

import textes as _textes

from appli import systeme

from .. import style
from ..elements import H_LIGNE, Action, Element, Interrupteur, Section, Texte, val
from ..moteur import Page
from ..style import C


class Champ(Element):
    """Champ de texte : libellé à gauche, valeur (ou exemple grisé) dans une case à droite ; A ouvre le clavier."""
    navigable = True

    def __init__(self, libelle, lire, ecrire, cache=False, exemple="", actif=None, note=None):
        super().__init__()
        self.libelle, self.lire, self.ecrire, self.cache, self.exemple, self.actif, self._note = \
            libelle, lire, ecrire, cache, exemple, actif, note

    def est_actif(self):
        return self.actif is None or bool(self.actif())

    def hauteur(self, largeur):
        return H_LIGNE

    def note(self):
        return val(self._note)

    def dessiner(self, surface, rect, choisi):
        import pygame
        actif = self.est_actif()
        style.texte(surface, val(self.libelle), (rect.x + 28, rect.centery), 27, C.texte if actif else C.grise, True,
                    "midleft")
        case = pygame.Rect(0, 0, 400, 48)
        case.midright = (rect.right - 22, rect.centery)
        style.boite(surface, case, C.fond if actif else C.carte, 12, C.accent if choisi and actif else C.bord, 2)
        valeur = self.lire()
        if valeur:
            texte, couleur = ("•" * len(valeur) if self.cache else valeur), (C.texte if actif else C.grise)
        else:
            texte, couleur = val(self.exemple), C.grise
        ancien = surface.get_clip()
        surface.set_clip(case.inflate(-24, 0).clip(ancien))
        style.texte(surface, texte, (case.x + 16, case.centery), 23, couleur, False, "midleft")
        surface.set_clip(ancien)

    def action(self, nom, appli):
        if nom == "a":
            if not self.est_actif():
                appli.son("refus")
                return True
            from .clavier import Clavier
            appli.ouvrir(Clavier(appli, val(self.libelle), self.lire(), self.ecrire, self.cache))
            return True
        return False

    def aides(self, appli):
        return [("A", appli.t("deck_taper"))] if self.est_actif() else []


class Archipelago(Page):
    titre = "deck_archipelago"
    icone = "ap"

    def sous_titre(self):
        ap, t = self.appli.ap, self.appli.t
        if ap["client"] is not None:
            return t("ap_etat_connexion")
        if self.actif():
            return f"{t('ap_etat_active')}  ·  {ap['joueur']}"
        return t("deck_ap_sous")

    def couleur_sous_titre(self):
        if self.appli.ap["client"] is not None:
            return getattr(C, "or")
        return C.ok if self.actif() else C.doux

    def construire(self):
        a, t, prefs = self.appli, self.appli.t, self.appli.prefs
        if not hasattr(a, "ap"):
            a.ap = {"serveur": prefs.get("ap_serveur", ""), "joueur": prefs.get("ap_joueur", ""),
                    "mdp": prefs.get("ap_mdp", ""), "deathlink": prefs.get("ap_deathlink") == "1",
                    "client": None, "messages": []}
        ap = a.ap
        libre = lambda: ap["client"] is None and not self.actif()            # noqa: E731
        verrou = lambda: t("ap_nom_verrouille") if self.actif() else None    # noqa: E731
        yaml = lambda: self._lu()[1]                                         # noqa: E731
        etape = lambda n, faite: Section(lambda: f"{n}. {t(f'ap2_e{n}')}", faite=faite)      # noqa: E731
        hote = lambda: self._lu()[0].get("ap_hote") == "1"                    # noqa: E731
        self.elements = [
            etape(1, lambda: yaml() or self.actif()),
            Action(lambda: t("ap2_modifier" if yaml() else "ap_yaml"), self.ouvrir_yaml,
                   genre=lambda: "normal" if yaml() or self.actif() else "primaire",
                   note=lambda: t("ap2_e1_note") + ("\n" + t("ap2_e1_fait", fichier=yaml().name) if yaml() else "")),
            etape(2, lambda: self.actif() or (yaml() and self._lu()[0].get("ap_yaml_envoye") == "1")),
            Action(lambda: t("ap2_montrer"), self.montrer_yaml, actif=yaml, note=lambda: t("ap2_e2_note")),
            Interrupteur(lambda: t("ap2_hote"), hote, lambda v: prefs.set("ap_hote", "1" if v else "0")),
            Texte(lambda: t("ap2_hote_note"), 21, si=hote),
            Action(lambda: t("ap_apworld"), self.installer_apworld, note=lambda: t("ap_prep_monde"), si=hote),
            etape(3, self.actif),
            Champ(lambda: t("deck_ap_serveur"), lambda: ap["serveur"], lambda v: ap.update(serveur=v.strip()),
                  exemple="archipelago.gg:38281", actif=libre, note=lambda: verrou() or t("ap_serveur")),
            Champ(lambda: t("deck_ap_joueur"), lambda: ap["joueur"], lambda v: ap.update(joueur=v.strip()),
                  exemple=lambda: t("ap_ex_joueur"), actif=libre, note=lambda: verrou() or t("ap_joueur")),
            Champ(lambda: t("deck_ap_mdp"), lambda: ap["mdp"], lambda v: ap.update(mdp=v), cache=True,
                  exemple=lambda: t("ap_ex_mdp"), actif=libre, note=lambda: verrou() or t("ap_mot_de_passe")),
            Interrupteur(lambda: "DeathLink", lambda: ap["deathlink"], self._deathlink, actif=libre,
                         note=lambda: t("ap_deathlink")),
            Action(lambda: t("ap_desactiver" if self.actif() else "ap_activer"), self.basculer,
                   genre=lambda: "normal" if self.actif() else "primaire", actif=lambda: ap["client"] is None,
                   note=lambda: t("ap2_e3_fait" if self.actif() else "ap2_e3_note")),
            Action(lambda: t("deck_option_lancement"), self.montrer_option, note=lambda: t("deck_ap_option_note")),
            Section(lambda: t("deck_ap_messages"), si=lambda: bool(ap["messages"])),
            Texte(self._messages, 21, lambda: C.doux, si=lambda: bool(ap["messages"])),
        ]

    def _lu(self):
        """(préférences, dernier .yaml), lus sur le disque une seule fois par image."""
        if getattr(self, "lu", (None,))[0] != self.appli.temps:
            prefs = self.appli.prefs.tout()
            self.lu = (self.appli.temps, prefs, systeme.dernier_yaml(prefs))
        return self.lu[1:]

    def montrer(self):
        """Réglages peut-être changés dans le menu en jeu depuis la dernière visite."""
        ap, prefs = self.appli.ap, self.appli.prefs
        if self.actif() and ap["client"] is None:
            ap.update({cle: prefs.get("ap_" + cle, "") for cle in ("serveur", "joueur", "mdp")})

    def montrer_option(self):
        a, option = self.appli, self.option_lancement()
        a.dialogue(a.t("deck_option_lancement"), a.t("deck_ap_option_note") + "\n\n" + option,
                   [(a.t("copier"), lambda: a.copier(option), "primaire"), (a.t("deck_fermer"), None, "normal")])

    # ------------------------------------------------------------------ état
    def actif(self):
        return self.appli.prefs.get("ap_auto") == "1"

    def _messages(self):
        a = self.appli
        return "\n".join(f"{h}  {_textes.rendre(m, a.langue)}" for h, m, _ in a.ap["messages"][-6:])

    def message(self, msg, genre="info"):
        self.appli.ap["messages"].append((time.strftime("%H:%M"), msg, genre))
        del self.appli.ap["messages"][:-50]
        if genre in ("ok", "alerte"):
            self.appli.toast(_textes.rendre(msg, self.appli.langue)[:90], "ok" if genre == "ok" else "alerte")

    def _deathlink(self, oui):
        self.appli.ap["deathlink"] = oui
        self.appli.prefs.set("ap_deathlink", "1" if oui else "0")

    def option_lancement(self):
        """Ligne à coller dans les options de lancement du jeu : le client (cette appli, --archipelago), puis le jeu
        avec notre DLL."""
        import steam_raccourci
        exe, _d, options = steam_raccourci.commande_appli(systeme.ICI / "lancer_deck.py")
        commande = " ".join(x for x in (f'"{exe}"', options, "--archipelago") if x)
        return f"{commande} & {systeme.OPTION_PROTON}"

    # ------------------------------------------------------------------ activer / désactiver (comme l'appli)
    def basculer(self):
        a, ap, prefs = self.appli, self.appli.ap, self.appli.prefs
        if ap["client"] is not None:
            return
        dossier = Path(a.etat.dossier or ".")
        if self.actif():
            prefs.set("ap_auto", "0")
            ap["joueur"] = prefs.get("ap_yaml_nom") or ap["joueur"]          # .yaml créé pendant que c'était activé
            self.message(_textes.Msg("ap_desactive"), "ok")
            return
        if not ap["serveur"] or not ap["joueur"]:
            return self.message(_textes.Msg("ap_champs_vides"), "alerte")
        if not (dossier / "bhd.exe").exists():
            return self.message(_textes.Msg("ap_jeu_introuvable"), "alerte")
        if systeme.jeu_lance():
            return self.message(_textes.Msg("ap_fermer_jeu"), "alerte")
        import client_archipelago
        try:
            donnees = json.loads(systeme.ressource(client_archipelago.FICHIER_DONNEES).read_text(encoding="utf-8"))
        except (OSError, AttributeError, ValueError):
            return self.message(_textes.Msg("ap_donnees_absentes"), "alerte")
        prefs.set("ap_serveur", ap["serveur"])
        prefs.set("ap_joueur", ap["joueur"])
        langue = a.langue
        ap["client"] = client_archipelago.Client(
            ap["serveur"], ap["joueur"], ap["mdp"], dossier, donnees, lambda: langue,
            lambda msg, genre: a.file.put((self._recu, (msg, genre))), une_fois=True, deathlink=ap["deathlink"])
        ap["client"].start()

    def _recu(self, r):
        msg, genre = r
        ap = self.appli.ap
        if genre != "etat":
            return self.message(msg, genre)
        client = ap["client"]
        if msg == "active":
            self.activation_reussie()
        if msg in ("active", "deconnecte") and client and (msg == "active" or not client.is_alive()):
            client.arreter()
            ap["client"] = None

    def activation_reussie(self):
        a, ap, prefs = self.appli, self.appli.ap, self.appli.prefs
        dossier = Path(a.etat.dossier)
        prefs.set("ap_mdp", ap["mdp"])
        prefs.set("ap_dossier", str(dossier))
        prefs.set("ap_auto", "1")
        try:
            systeme.finir_activation_archipelago(dossier)
        except Exception:
            pass
        self.message(_textes.Msg("ap_active_linux"), "ok")
        a.rafraichir_etat()

    # ------------------------------------------------------------------ préparer
    def ouvrir_yaml(self):
        from .yaml_archipelago import FichierYaml
        a = self.appli
        a.ouvrir(FichierYaml(a, a.prefs.get("ap_yaml_nom") or a.ap["joueur"], self.yaml_cree))

    def yaml_cree(self, chemin, joueur):
        """Fichier écrit : son nom de joueur est repris pour l'étape 3 (sauf si c'est déjà activé)."""
        a = self.appli
        if not self.actif() and a.ap["client"] is None:
            a.ap["joueur"] = joueur
            a.prefs.set("ap_joueur", joueur)
        self.message(_textes.Msg("ap_yaml_cree", chemin=str(chemin)))
        a.toast(a.t("ap2_e1_fait", fichier=chemin.name), "ok")

    def montrer_yaml(self):
        """Pas d'explorateur de fichiers en mode Jeu : le chemin, à retrouver en mode Bureau."""
        a = self.appli
        yaml = systeme.dernier_yaml(a.prefs)
        a.prefs.set("ap_yaml_envoye", "1")
        a.dialogue(yaml.name, f"{a.t('ap2_e2_note')}\n\n{yaml}",
                   [(a.t("copier"), lambda: a.copier(str(yaml)), "primaire"), (a.t("deck_fermer"), None, "normal")])

    def installer_apworld(self):
        import client_archipelago
        source = systeme.ressource(client_archipelago.FICHIER_APWORLD)
        if not source:
            return self.message(_textes.Msg("ap_apworld_absent"), "alerte")
        ecrits = client_archipelago.installer_apworld(source)
        for chemin in ecrits:
            self.message(_textes.Msg("ap_apworld_installe", chemin=chemin), "ok")
        if not ecrits:
            self.message(_textes.Msg("ap_apworld_absent"), "alerte")
