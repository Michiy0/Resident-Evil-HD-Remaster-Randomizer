"""Appli Steam Deck (Jojo, 17/12/2026) : interface plein écran pensée UNIQUEMENT pour la manette et le mode Jeu
(gamescope), dessinée avec pygame (SDL : la manette passe par Steam Input, comme un jeu). Même cœur que l'appli
ordinateur (generateur_seed, logique_cles, appli.systeme, appli.modele, appli.i18n), interface réécrite de zéro.

Point d'entrée : Randomizer/lancer_deck.py.
  moteur.py   boucle, manette, écrans, fenêtres de dialogue, tâches de fond
  style.py    couleurs, polices, glyphes des boutons de la manette
  elements.py éléments navigables (bouton, interrupteur, sélecteur, carte d'état…)
  ecrans/     une page par onglet
"""
