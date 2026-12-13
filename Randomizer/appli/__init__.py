"""Appli du randomizer RE HD Remaster, refaite de zéro (0.9.10, 13/12/2026 ; remplace application.py).

Les modules métier (Randomizer/*.py : generateur_seed, textes, client_archipelago…) sont rendus importables ici."""
import sys
from pathlib import Path

_RANDOMIZER = str(Path(__file__).resolve().parent.parent.parent / "Randomizer")
if _RANDOMIZER not in sys.path:
    sys.path.insert(0, _RANDOMIZER)
