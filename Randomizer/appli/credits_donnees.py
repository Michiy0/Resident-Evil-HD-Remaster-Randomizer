"""Crédits de l'appli (page Crédits). Avant : lus dans application.py, qui va disparaître.

Chaque personne : (pseudo, nom complet, petit mot à côté du pseudo — non traduit — ou None, rôle : clé de texte ou None).
"""
# (pseudo, nom complet, profil GitHub)
AUTEURS = [("Jojo / Michiyo", "Delage Jordan", "https://github.com/Michiy0")]
# très gros bêta-testeurs (tuile dorée, au-dessus des testeurs ; Jojo, 05/12/2026) : bêta-test et beaucoup de relevés
GRANDS_TESTEURS = [("Nefer", "Quentin B", "FAIBLE", "role_nefer"),
                   # Nico (Jojo, 23/12/2026) : + relevés complets de Chris et Jill en Expert
                   ("Nico", "De Oliveira Gomes Nicolas", "Number One Chris Fan", "role_nico")]
TESTEURS = [("Arver", "Arnaud L.", "« J'ai pas la Ref » - StanX25", "role_arver")]   # test, relevés de Chris Très facile et Jill Facile
# création du logo (Jojo, 22/12/2026) : (pseudo, rôle)
LOGO = ("Bana Tarbiflette", "role_bana")
# remerciements : (clé du texte, lien ou None)
REMERCIEMENTS = [("info_bhdtool", "https://github.com/eleval/BhdTool"), ("info_fluffyquack", None),
                 ("info_archipelago", "https://archipelago.gg"),
                 # lien vers le jeu de Benn Powell, pour le remercier (Jojo, 16/12/2026)
                 ("info_inspiration", "https://store.steampowered.com/app/1590850/DeadOS/")]
# un clic sur l'avatar joue un de ces sons : [(fichier, chances)]
SONS = {"Nico": [("nico_1.wav", 90), ("nico_2.wav", 10)], "Bana Tarbiflette": [("bana_noel.mp3", 100)]}
# … et ce son fait traverser toute la fenêtre à un personnage (decor.Traversee) : {fichier du son: [(images, chances)]}
TRAVERSEES = {"bana_noel.mp3": [("bana_noel.png", 99), ("bana_noel_2.png", 1)]}
# petit poing dessiné après la citation (PNG 18 px) : pareil sous Windows et Linux, sans police d'emojis
POINGS = {"Nico"}
POING = (
    "iVBORw0KGgoAAAANSUhEUgAAABIAAAASCAYAAABWzo5XAAADdUlEQVR42n2UXYiUZRTHf+d533dmdmfdD2131FU3hqzUjSQNKbIU"
    "DCS8iC4KDBYkyO6L7mKYiyDEi+6iJSgroauuhCKoDLQtk4paQ/Mj13V33Q933J1xdt6P5zldvG+zEtGBBx4envM///M/HwKgIKcr"
    "eGS2v0rC/1ilgr8vu++rYgVU/uvj+6/uCuTu5KEcFI3IV96afBzVW8/FqmHgd546cmKi9W8fUZBPXi91utvyRs5oObQy5ufMs8MP"
    "r30hKPiMX7h906kmj+xYd7+LHeMXF7+MWu7zwHNPWeVGR1A8/uLotWVfQD9aNMef3FN6rXuwhz9/nR25vbjCzr1Dlr6C1pajTXFo"
    "GT7wQEIzkhtTjYPFUnBw++4N3J2tc/bHW2XgZQPgefL4lm39SWlnKdxY7rNxrM469bSV+Ig4J+I0tL4m6kWxuvVDvbb0aCnasn0g"
    "8TzZDYifJihRHDk/34jEWvXIlBMRVDEoiADpMdYqNCKJw8RgiAB8AEFF2s6pgyqoaltMVU3LK4LcE8hoGtYAqFMnIlDMpywc+DkP"
    "6QhWq1LwkZwhimwK2pXDGCFRdW1GiJHz30+Sv7DA5NUajXrIN6cuUygGTFyroQ7OfXGFVjMhn/f46/IiS/WIcKkFNmXvZ2LL/Oxd"
    "eixs2NTNpi09RJElDi3lB9chRrj8xwKDm7s5dHiY2kyD6allBvoKzM03jUgG1AoTHto2wGPPb4MwTkWSTDDroDNg/ZlJJq/fwS94"
    "9G/son9rL7rY4qdzU7RTywUmnp9uuIvfXsfPGWRVY1QB33Dptzk2D/WgVnGRxUNZWUnUOeI2kHX6XWeHt3dxvhmGYWKyQqfyAdYq"
    "Q+VehndtgNjh+UYp5uP58bl8uBKfAdRXRT4ekXdnFlovPbOjf2upvBY8k1GRdKQz3CRMZ9mpyvzPU/mxsembfmfuHQWRSgVTreLe"
    "G1k72CHBse6e/AETeOtgdRu02Ykg4JLELTfr4dehs2++8uHctUoFI/+sEUlD88Hh3qE1vV0Xnn7ivkLgCy5rOFXI501y9UojOP/7"
    "0ltHT956O3sXETTrbLRSwewDs796Z+LTo13jzXqyp1D0Uaftlo+jJFdbisn53lmtYEZn8ETuERugWsVRSdl9Zt3ID7/UjqnqRptN"
    "hhFc4IltRXryyInp09crmOpoCgLwNyOEnz/OKi//AAAAAElFTkSuQmCC"
)
