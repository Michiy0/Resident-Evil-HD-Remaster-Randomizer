"""Sous-liste plein écran (armes, clés, objets d'énigme, armes bonus) : une case par objet. A coche / décoche,
X coche tout, Y décoche tout, B revient à la page Générer. D'autres lignes (fréquence d'un ennemi…) peuvent s'y mêler."""
from .. import style
from ..elements import Interrupteur
from ..moteur import MARGE, Page
from ..style import C, LARGEUR


class ListeCases(Page):
    plein_ecran = True

    def __init__(self, appli, titre, cases):
        self.titre_l, self.lignes = titre, cases
        self.cases = [c for c in cases if isinstance(c, Interrupteur)]
        super().__init__(appli)

    def construire(self):
        self.elements = self.lignes

    def recevoir(self, nom):
        a = self.appli
        if nom == "b":
            a.son("retour")
            a.fermer_dialogue(self)
            return True
        if nom in ("x", "y"):
            for c in self.cases:
                if c.est_actif():
                    c.ecrire(nom == "x")
            a.son("bascule")
            return True
        return super().recevoir(nom)

    def aides_barre(self):
        t = self.appli.t
        return [("A", t("deck_changer")), ("X", t("deck_tout_cocher")), ("Y", t("deck_tout_decocher")),
                ("B", t("deck_retour"))]

    def dessiner_en_tete(self, surface, dx):
        style.texte(surface, self.titre_l, (MARGE, 28), 40, C.texte, True)
        n = sum(1 for c in self.cases if c.est_actif() and c.lire())
        total = sum(1 for c in self.cases if c.est_actif())
        style.texte(surface, self.appli.t("deck_lignes_cochees", n=n, total=total), (LARGEUR - MARGE, 40), 28,
                    C.accent, True, "topright")

    def dessiner(self, surface, dx=0):
        surface.fill(C.fond)
        super().dessiner(surface)
