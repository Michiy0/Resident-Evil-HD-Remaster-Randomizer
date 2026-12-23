"""Crédits de l'appli (page Crédits). Avant : lus dans application.py, qui va disparaître.

Chaque personne : (pseudo, nom complet, petit mot à côté du pseudo — non traduit — ou None, rôle : clé de texte ou None).
"""
# (pseudo, nom complet, profil GitHub)
AUTEURS = [("Jojo / Michiyo", "Delage Jordan", "https://github.com/Michiy0")]
# très gros bêta-testeurs (tuile dorée, au-dessus des testeurs ; Jojo, 05/12/2026) : bêta-test et beaucoup de relevés
GRANDS_TESTEURS = [("Nefer", "Quentin B", None, "role_nefer"),
                   # Nico (Jojo, 23/12/2026) : + relevés complets de Chris et Jill en Expert
                   ("Nico", "De Oliveira Gomes Nicolas", "Number One Chris Fan", "role_nico")]
TESTEURS = [("Arver", "Arnaud L.", None, "role_arver")]   # test, relevés de Chris Très facile et Jill Facile
# création du logo (Jojo, 22/12/2026) : (pseudo, rôle)
LOGO = ("Bana Tarbiflette", "role_bana")
# remerciements : (clé du texte, lien ou None)
REMERCIEMENTS = [("info_bhdtool", "https://github.com/eleval/BhdTool"), ("info_fluffyquack", None),
                 ("info_archipelago", "https://archipelago.gg"),
                 # lien vers le jeu de Benn Powell, pour le remercier (Jojo, 16/12/2026)
                 ("info_inspiration", "https://store.steampowered.com/app/1590850/DeadOS/")]
# un clic sur l'avatar joue un de ces sons : [(fichier, chances)]
SONS = {"Nico": [("nico_1.wav", 75), ("nico_2.wav", 25)]}
