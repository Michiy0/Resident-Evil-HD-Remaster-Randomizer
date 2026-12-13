"""Point d'entrée de l'appli du randomizer (refaite de zéro, 0.9.10 ; remplace application.py). Lancer : pythonw lancer.pyw
Avec --archipelago : client Archipelago invisible (lancé par la DLL avec le jeu)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from appli.fenetre import lancer  # noqa: E402

if __name__ == "__main__":
    lancer()
