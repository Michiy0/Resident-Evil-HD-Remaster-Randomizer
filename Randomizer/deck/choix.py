"""Les choix du joueur pour la génération : le MÊME modèle que l'appli ordinateur (appli.modele : options,
dépendances, préréglages, passage au générateur), avec de simples valeurs Python à la place des variables Tk
(pas de fenêtre Tk sur le Deck : gamescope n'aime pas les fenêtres en plus)."""
import types

from appli import modele as _modele


class Var:
    """Remplace tk.BooleanVar / tk.StringVar : get, set, trace_add('write', fonction)."""

    def __init__(self, master=None, value=None):
        self._valeur, self._suivis = value, []

    def get(self):
        return self._valeur

    def set(self, valeur):
        self._valeur = valeur
        for f in list(self._suivis):
            f("", "", "write")

    def trace_add(self, mode, fonction):
        self._suivis.append(fonction)


# le module appli.modele crée ses variables avec tk.BooleanVar / tk.StringVar : on lui donne les nôtres
_modele.tk = types.SimpleNamespace(BooleanVar=Var, StringVar=Var)

Modele = _modele.Modele
SECTIONS, TOUTES, PRESETS = _modele.SECTIONS, _modele.TOUTES, _modele.PRESETS
DIFFICULTES, DIFFICULTES_DISPO, VIEILLES_CLES, DISQUES_MO = (_modele.DIFFICULTES, _modele.DIFFICULTES_DISPO,
                                                             _modele.VIEILLES_CLES, _modele.DISQUES_MO)
ModeleArchipelago, SECTIONS_AP, LISTES_AP, NOTES_AP, NOM_AP_MAX = (
    _modele.ModeleArchipelago, _modele.SECTIONS_AP, _modele.LISTES_AP, _modele.NOTES_AP, _modele.NOM_AP_MAX)
presets_perso = _modele.presets_perso
ALERTE_ALPHA, ALERTE_SECONDES = _modele.ALERTE_ALPHA, _modele.ALERTE_SECONDES
