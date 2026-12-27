"""Pages de l'appli : une classe par fichier, importée seulement à la première visite."""
import importlib
import tkinter as tk

from ..theme import C

MODULES = {"accueil": "accueil", "generer": "generer", "seed": "seed", "qualite": "qualite", "sons": "sons",
           "archipelago": "archipelago", "projet": "projet", "credits": "credits"}


class Page(tk.Frame):
    """Base des pages. construire() une fois ; a_l_affichage() à chaque visite ; etat_change() quand l'état du
    jeu change (dossier, DLL, seed)."""
    sous = None                                  # clé du sous-titre de l'en-tête

    def __init__(self, parent, app):
        super().__init__(parent, bg=C["fond"])
        self.app, self.P, self.t = app, app.P, app.t
        self.construire()

    def construire(self):
        pass

    def sous_titre(self):
        return self.t(self.sous) if self.sous else ""

    def a_l_affichage(self):
        pass

    def etat_change(self, etat):
        pass


def creer(nom, parent, app):
    module = importlib.import_module(f".{MODULES[nom]}", __name__)
    return module.PAGE(parent, app)
