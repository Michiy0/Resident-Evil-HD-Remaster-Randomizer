"""Explorateur de dossiers à la manette (le Deck en mode Jeu n'a pas de fenêtre « Parcourir ») : plein écran,
un sous-dossier par ligne ; A entre, Y remonte, X choisit le dossier affiché, B annule."""
import sys
from pathlib import Path

from .. import style
from ..elements import Ligne
from ..moteur import MARGE, Page
from ..style import C, LARGEUR


def departs():
    """Endroits utiles pour commencer : bibliothèques Steam habituelles, cartes SD, dossier personnel."""
    if sys.platform == "win32":
        return [Path(f"{l}:\\") for l in "CDEFGH" if Path(f"{l}:\\").exists()]
    home = Path.home()
    lieux = [home / ".local/share/Steam/steamapps/common", home / ".steam/steam/steamapps/common", home,
             Path("/run/media")]
    return [p for p in lieux if p.exists()]


class Navigateur(Page):
    plein_ecran = True

    def __init__(self, appli, depart, fin):
        self.dossier = depart if depart and depart.exists() else None
        self.fin = fin
        super().__init__(appli)

    def construire(self):
        self.elements = []
        if self.dossier is None:
            entrees = departs()
        else:
            try:
                entrees = sorted((p for p in self.dossier.iterdir() if p.is_dir() and not p.name.startswith(".")),
                                 key=lambda p: p.name.lower())
            except OSError:
                entrees = []
        for p in entrees:
            ligne = Ligne(str(p) if self.dossier is None else p.name, "bhd.exe" if (p / "bhd.exe").exists() else "",
                          couleur_droite=C.ok)
            ligne.chemin = p
            self.elements.append(ligne)
        self.choix = 0
        self.defilement = self.defilement_vise = 0
        self.cadre = None

    def recevoir(self, nom):
        a = self.appli
        e = self.element_choisi()
        if nom == "a" and e is not None:
            self.dossier = e.chemin
            a.son("ok")
            self.construire()
            return True
        if nom == "y":
            if self.dossier is not None:
                parent = self.dossier.parent
                self.dossier = None if parent == self.dossier else parent
                a.son("retour")
                self.construire()
            return True
        if nom == "x" and self.dossier is not None:
            a.fermer_dialogue(self)
            self.fin(self.dossier)
            return True
        if nom == "b":
            a.son("retour")
            a.fermer_dialogue(self)
            return True
        return super().recevoir(nom)

    def aides_barre(self):
        t = self.appli.t
        aides = [("A", t("deck_valider")), ("Y", t("deck_dossier_parent")), ("B", t("annuler"))]
        if self.dossier is not None:
            aides.insert(1, ("X", t("deck_dossier_ici")))
        return aides

    def dessiner_en_tete(self, surface, dx):
        style.texte(surface, self.appli.t("deck_choisir_dossier"), (MARGE, 28), 40, C.texte, True)
        chemin = str(self.dossier) if self.dossier else "—"
        style.texte(surface, chemin, (MARGE, 82), 22, C.accent)
        if self.dossier and (self.dossier / "bhd.exe").exists():
            style.texte(surface, "bhd.exe", (LARGEUR - MARGE, 82), 22, C.ok, True, "topright")

    def dessiner(self, surface, dx=0):
        surface.fill(C.fond)
        super().dessiner(surface)
