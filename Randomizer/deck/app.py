"""Assemblage de l'appli Deck : les pages, dans l'ordre de la barre latérale."""
from .ecrans.accueil import Accueil
from .ecrans.archipelago import Archipelago
from .ecrans.generer import Generer
from .ecrans.qualite import Qualite
from .ecrans.seed import Seed
from .moteur import Appli


def main():
    Appli([Accueil, Generer, Seed, Qualite, Archipelago]).lancer()
