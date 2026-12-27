"""Version et nom de l'appli : une seule source, lue par l'appli et par creer_version_exe.py (construction)."""
VERSION = "0.9.14.6"
NOM_APPLI = "Resident Evil HD Remaster Randomizer"
# True : « — prototype » dans le titre de la fenêtre et badge PROTOTYPE dans la barre latérale (à passer à False
# quand cette appli remplace l'actuelle)
PROTOTYPE = False
# False : aucune recherche de mise à jour et rien à ce sujet dans l'appli (préparer_publication.py --nexus : Nexus Mods
# refuse les programmes qui se mettent à jour seuls)
MISES_A_JOUR = True
