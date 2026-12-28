"""Qualité de vie : affichage du jeu (config.ini du jeu, dans le préfixe Proton sur le Deck) et confort en jeu
(randomizer.ini, lu par la DLL). Mêmes réglages et mêmes fichiers que l'appli ordinateur ; config.ini est relu à
chaque visite (le jeu réécrit ses réglages en quittant). Sur le Deck : 1280 × 800 conseillé."""
from appli import systeme

from ..elements import Action, Interrupteur, Section, Selecteur, Texte
from ..moteur import Page
from ..style import C

OPTIONS_CONFORT = (("DoorSkip", "qdv_door_skip", "qdv_note_door_skip"),
                   ("PasserOuverture", "qdv_passer_ouverture", "qdv_note_passer_ouverture"),
                   ("PasserIntro", "qdv_passer_intro", "qdv_note_passer_intro"),
                   ("CurseurCache", "qdv_curseur", "qdv_note_curseur"),
                   ("MenuJeu", "interface_activer", "interface_note"))
ACTIVES = ("MenuJeu",)                    # active sans rien dans randomizer.ini : on n'écrit que le refus


class Qualite(Page):
    titre = "deck_qualite"
    icone = "qualite"

    def titre_rail(self):
        return self.appli.t("deck_qualite_rail")

    def sous_titre(self):
        return self.appli.t("deck_qdv_sous")

    def construire(self):
        a, t = self.appli, self.appli.t
        self.chemin, self.modes, self.bureau = None, {}, None
        self.v = {"res": "1280x800", "freq": "60.00Hz", "mode": "ON", "images": "60FPS", "vsync": True}
        self.confort = {o: False for o, _, _ in OPTIONS_CONFORT}
        self.message = ("", None)
        charge = lambda: self.chemin is not None                     # noqa: E731
        affichage = [
            Section(lambda: t("carte_qdv_affichage")),
            Texte(lambda: t("qdv_pas_de_config"), 22, lambda: C.ambre, si=lambda: not charge()),
            Selecteur(lambda: t("qdv_resolution"), lambda: [(r, r) for r in self.modes], lambda: self.v["res"],
                      self._resolution, note=lambda: t("deck_res_deck") if self.v["res"] != "1280x800" else None,
                      si=charge),
            Selecteur(lambda: t("qdv_frequence"), lambda: [(f, f) for f in self.modes.get(self.v["res"], ["60.00Hz"])],
                      lambda: self.v["freq"], lambda f: self.v.update(freq=f),
                      note=lambda: None if self.v["mode"] == "ON" else t("qdv_seulement_plein_ecran"), si=charge),
            Selecteur(lambda: t("qdv_mode"), lambda: [("ON", t("qdv_plein_ecran")), ("OFF", t("qdv_fenetre")),
                                                      ("SANS", t("qdv_sans_bordure"))],
                      lambda: self.v["mode"], self._mode, si=charge),
            Selecteur(lambda: t("qdv_images"), lambda: [("30FPS", t("qdv_30")), ("60FPS", t("qdv_60"))] +
                      ([] if self.v["mode"] == "ON" else [("90FPS", t("qdv_90")), ("VARIABLE", t("qdv_variable"))]),
                      lambda: self.v["images"], lambda i: self.v.update(images=i),
                      note=lambda: t("qdv_note_images"), si=charge),
            Interrupteur(lambda: t("qdv_vsync"), lambda: self.v["vsync"], lambda b: self.v.update(vsync=b), si=charge),
            Action(lambda: t("qdv_appliquer"), self.appliquer, genre="primaire", si=charge),
            Texte(lambda: self.message[0], 22, lambda: self.message[1] or C.discret, si=lambda: bool(self.message[0])),
        ]
        # le confort d'abord : sous les réglages d'affichage, personne ne le voyait (Jojo, 22/12/2026)
        self.elements = [Section(lambda: t("carte_qdv_confort"))]
        for option, cle, note in OPTIONS_CONFORT:
            self.elements.append(Interrupteur(lambda c=cle: t(c), lambda o=option: self.confort[o],
                                              lambda b, o=option: self.basculer(o, b), note=lambda n=note: t(n),
                                              actif=lambda: a.etat.trouve))
        self.elements.append(Texte(lambda: t("qdv_note_confort"), 21, lambda: C.discret))
        self.elements += affichage

    def montrer(self):
        import qualite_vie
        dossier = self.appli.etat.dossier
        self.appli.executer(lambda: (qualite_vie.chemin_config(dossier or None), qualite_vie.modes_ecran(),
                                     qualite_vie.resolution_bureau()), self.charger)

    def charger(self, r):
        if isinstance(r, Exception):
            return
        import qualite_vie
        self.chemin, modes, self.bureau = r
        modes = dict(modes)
        if "1280x800" not in modes:                         # l'écran du Deck, toujours proposé
            modes = {"1280x800": ["90.00Hz", "60.00Hz"], **modes}   # 90 Hz : Deck OLED
        dossier = self.appli.etat.dossier
        for option in self.confort:
            valeur = systeme.lire_ini(dossier, option) if dossier else None
            self.confort[option] = bool(dossier) and (valeur != "0" if option in ACTIVES else valeur == "1")
        if self.chemin is None:
            self.modes = modes
            return
        try:
            v = qualite_vie.lire(self.chemin)
        except OSError:
            v = {}
        res = v.get("Resolution", "1280x800")
        if res not in modes:
            modes = {res: [v.get("RefreshRate", "60.00Hz")], **modes}
        self.modes = modes
        sans_bordure = bool(dossier) and systeme.lire_ini(dossier, "SansBordure") == "1"
        self.v = {"res": res, "freq": v.get("RefreshRate", "60.00Hz"),
                  "mode": ("SANS" if sans_bordure else "OFF") if v.get("FullScreen", "ON").upper() == "OFF" else "ON",
                  "images": qualite_vie.images_lues(v.get("FrameRate"),
                                                    systeme.lire_ini(dossier, "LimiteImages") if dossier else None),
                  "vsync": v.get("VSYNC", "ON").upper() != "OFF"}

    def _resolution(self, r):
        self.v["res"] = r
        f = self.modes.get(r, ["60.00Hz"])
        if self.v["freq"] not in f:
            self.v["freq"] = "60.00Hz" if "60.00Hz" in f else f[0]

    def _mode(self, m):
        self.v["mode"] = m
        if m == "SANS" and self.bureau in self.modes:
            self._resolution(self.bureau)
        if m == "ON" and self.v["images"] in ("90FPS", "VARIABLE"):
            self.v["images"] = "60FPS"

    def appliquer(self):
        import qualite_vie
        a, t = self.appli, self.appli.t
        if systeme.jeu_lance():
            self.message = (t("qdv_jeu_lance"), C.ambre)
            return
        mode, dossier = self.v["mode"], a.etat.dossier
        images, limite = qualite_vie.images_a_ecrire(self.v["images"])
        try:
            qualite_vie.ecrire(self.chemin, {"Resolution": self.v["res"], "RefreshRate": self.v["freq"],
                                             "FullScreen": "ON" if mode == "ON" else "OFF",
                                             "VSYNC": "ON" if self.v["vsync"] else "OFF",
                                             "FrameRate": images})
            if dossier:
                systeme.ecrire_ini(dossier, "SansBordure", "1" if mode == "SANS" else None)
                systeme.ecrire_ini(dossier, "LimiteImages", limite)
        except (OSError, systeme.JeuLance) as e:
            self.message = (t("qdv_erreur", erreur=str(e)), C.danger)
            return
        self.message = (t("qdv_enregistre"), C.ok)
        a.toast(t("qdv_enregistre"))

    def basculer(self, option, voulu):
        a, t = self.appli, self.appli.t
        try:
            if not a.etat.dossier:
                raise FileNotFoundError(t("qdv_pas_de_jeu"))
            if option in ACTIVES:
                systeme.ecrire_ini(a.etat.dossier, option, None if voulu else "0")
                if voulu:
                    a.executer(systeme.ecrire_interface, None, a.etat.dossier, a.langue)
            else:
                systeme.ecrire_ini(a.etat.dossier, option, "1" if voulu else None)
        except systeme.JeuLance:
            a.toast(t("qdv_jeu_lance_option"), "alerte")
            return
        except OSError as e:
            a.toast(str(e), "danger")
            return
        self.confort[option] = voulu
        a.toast(t("qdv_enregistre"))
