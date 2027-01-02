"""Version et nom de l'appli : une seule source, lue par l'appli et par creer_version_exe.py (construction)."""
VERSION = "0.9.15.4"
NOM_APPLI = "Resident Evil HD Remaster Randomizer"
# True : « — prototype » dans le titre de la fenêtre et badge PROTOTYPE dans la barre latérale (à passer à False
# quand cette appli remplace l'actuelle)
PROTOTYPE = False
# False : aucune recherche de mise à jour et rien à ce sujet dans l'appli (préparer_publication.py --nexus : Nexus Mods
# refuse les programmes qui se mettent à jour seuls)
MISES_A_JOUR = True
# True : version simplifiée (Jojo, 28/12/2026), l'appli sans ses thèmes de saison, sa musique de fond ni ses à-côtés ; le
# randomizer est exactement le même (preparer_publication.py --simple). Archives « …-simple », mises à jour entre elles.
SIMPLE = False
