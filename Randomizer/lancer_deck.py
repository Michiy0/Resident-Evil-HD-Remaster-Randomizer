"""Point d'entrée de l'appli Steam Deck (pygame, manette, plein écran). L'appli ordinateur reste lancer.pyw."""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
if str(ICI) not in sys.path:
    sys.path.insert(0, str(ICI))

if __name__ == "__main__":
    if "--archipelago" in sys.argv:                  # client invisible lancé avec le jeu (option de lancement Steam)
        from appli.fenetre import client_invisible
        sys.exit(client_invisible())
    from deck.app import main
    main()
