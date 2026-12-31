"""
Logique des clés (Chris et Jill, nouvelle partie) : carte des portes du jeu et placement des clés mélangées pour que la partie
reste toujours finissable.

Carte des portes : pages des pièces d'evilresource.com (« This place is linked to the following locations », avec la
condition de chaque porte), relevées le 25/11/2026, reportées sur nos numéros de pièce (onglet « Pièces »), complétées
par l'onglet « Verrous » (conditions confirmées en jeu par le joueur) et par les énigmes connues. Règle de prudence :
dans le doute, la condition la plus stricte (une seed un peu moins variée, mais jamais impossible).

Une pièce = un numéro (les étages d'une même pièce, ex. le hall 106, partagent le numéro). « crypte » et
« chirurgien » : pièces sans numéro chez nous (aucun objet relevé).
"""
from collections import Counter
import random

DEPART = "106"                     # Chris et Jill commencent dans le hall
# Personnage de la logique (choisir_personnage) : Chris par défaut
PERSONNAGE = "Chris"

# (pièce de départ, pièce d'arrivée, condition) : None = libre ; voir CONDITIONS
ARETES_SITE = [
    ("100", "101", None), ("101", "100", None), ("101", "102", "vieille"), ("101", "103", "armure"),
    ("101", "202", None), ("101", "203", "vieille"), ("101", "214", None), ("101", "215", "casque"),
    ("102", "101", None), ("103", "101", None), ("103", "105", None), ("103", "10c", None),
    ("103", "10d", None), ("103", "10e", None), ("103", "10f", "armure"), ("103", "112", None),
    ("103", "21c", "epee"), ("105", "103", None), ("105", "106", None), ("106", "105", None),
    ("106", "107", None), ("106", "10b", None), ("106", "111", "casque"), ("106", "202", None),
    ("106", "203", "autre_cote"), ("106", "204", "epee"), ("106", "212", None), ("106", "31a", "deux_objets_mp"),
    ("107", "106", None), ("107", "108", "epee"), ("107", "11c", "placard"), ("108", "107", "epee"),
    ("108", "109", None), ("109", "108", None), ("109", "10a", None), ("109", "114", "vieille"),
    ("109", "115", None), ("10a", "109", None), ("10a", "117", "armure"), ("10a", "119", "embleme"),
    ("10a", "11a", None), ("10a", "207", None), ("10b", "106", None), ("10b", "117", None),
    ("10b", "crypte", None), ("10c", "103", None), ("10d", "103", None), ("10e", "103", None),
    ("10f", "103", None), ("111", "106", None), ("112", "103", None), ("112", "214", None),
    ("114", "109", None), ("115", "109", None), ("115", "116", None), ("116", "115", None),
    ("117", "10a", None), ("117", "10b", "vieille"), ("118", "207", None), ("119", "10a", None),
    ("11a", "10a", None), ("11a", "11b", "objet_mp"), ("11b", "11a", None), ("11b", "300", None),
    ("11b", "311", None), ("11c", "107", None), ("202", "101", "epee"), ("202", "106", None),
    ("202", "214", "autre_cote"), ("203", "101", None), ("203", "106", None), ("204", "106", "epee"),
    ("204", "205", "armure"), ("204", "206", None), ("204", "207", "autre_cote"), ("204", "20d", "armure"),
    ("205", "204", None), ("206", "204", None), ("206", "207", None), ("207", "10a", None),
    ("207", "118", None), ("207", "204", None), ("207", "206", "impossible"), ("207", "208", "armure"),
    ("207", "20b", None), ("208", "207", None), ("208", "209", None), ("208", "20a", "vieille"),
    ("209", "208", None), ("20a", "208", None), ("20b", "207", None), ("20b", "20c", "casque"),
    ("20c", "20b", None), ("20c", "21a", None), ("20d", "204", None), ("20d", "20e", None),
    ("20e", "20d", None), ("20e", "20f", None), ("20e", "210", "bouclier"), ("20f", "20e", None),
    ("210", "20e", None), ("212", "106", None), ("213", "214", None), ("213", "219", None),
    ("214", "101", "autre_cote"), ("214", "112", None), ("214", "202", None), ("214", "213", "autre_cote"),
    ("214", "217", None), ("215", "101", None), ("216", "217", None), ("217", "214", None),
    ("217", "216", "casque"), ("219", "213", None), ("21a", "20c", "impossible"), ("21a", "21b", None),
    ("21b", "21a", None), ("21b", "21c", None), ("21c", "103", None), ("21c", "21b", "autre_cote"),
    ("300", "11b", None), ("300", "301", None), ("300", "302", None), ("301", "300", None),
    ("301", "302", None), ("302", "300", "batterie"), ("302", "301", None), ("302", "304", None),
    ("302", "307", None), ("303", "501", None), ("304", "302", None), ("304", "400", None),
    ("305", "315", None), ("305", "500", "medailles"), ("306", "30f", None), ("307", "302", None),
    ("307", "308", None), ("307", "30b", None), ("308", "307", None), ("308", "309", None),
    ("309", "308", None), ("309", "30a", None), ("309", "316", None), ("30a", "309", None),
    ("30b", "307", None), ("30b", "30c", None), ("30c", "30b", None), ("30c", "30d", None),
    ("30d", "30c", None), ("30d", "30f", None), ("30f", "306", None), ("30f", "30d", None),
    ("311", "11b", None), ("311", "312", None), ("312", "311", None), ("312", "313", None),
    ("313", "312", None), ("313", "314", None), ("314", "313", None), ("314", "319", None),
    ("315", "305", None), ("316", "309", None), ("316", "317", None), ("317", "316", None),
    ("317", "318", None), ("317", "319", None), ("318", "317", None), ("319", "314", None),
    ("319", "317", None), ("31a", "106", None), ("400", "304", None), ("400", "401", "cle_001"),
    ("400", "403", None), ("400", "404", None), ("400", "405", None), ("401", "400", None),
    ("401", "402", None), ("402", "401", None), ("403", "400", None), ("404", "400", None),
    ("405", "400", None), ("405", "408", "cle_galerie"), ("406", "407", None), ("406", "40d", None),
    ("407", "406", None), ("408", "405", None), ("408", "409", None), ("408", "40a", "cle_003"),
    ("408", "40c", None), ("409", "408", None), ("40a", "408", None), ("40a", "40b", None),
    ("40a", "40c", None), ("40b", "40a", None), ("40c", "408", None), ("40c", "40a", None),
    ("40d", "406", None), ("40d", "40e", None), ("40d", "410", None), ("40e", "40d", None),
    ("40e", "40f", None), ("40e", "411", "cle_controle"), ("40f", "40e", None), ("410", "40d", None),
    ("410", "411", None), ("410", "412", None), ("411", "40e", None), ("411", "410", None),
    ("412", "410", None), ("500", "305", None), ("500", "501", None), ("500", "502", None),
    ("501", "303", None), ("501", "500", None), ("502", "500", None), ("502", "503", None),
    ("503", "502", None), ("503", "504", None), ("503", "505", None), ("504", "503", None),
    ("505", "503", None), ("505", "506", None), ("505", "507", "cle_puissance"), ("505", "508", None),
    ("505", "50c", "cle_puissance"), ("506", "505", None), ("507", "505", None), ("507", "chirurgien", None),
    ("508", "505", None), ("508", "509", None), ("508", "50a", None), ("508", "50b", None),
    ("509", "508", None), ("50a", "508", None), ("50b", "508", None), ("50b", "512", None),
    ("50c", "505", None), ("50c", "50e", None), ("50c", "50f", None), ("50c", "514", None),
    ("50e", "50c", None), ("50f", "50c", None), ("50f", "510", None), ("510", "50f", None),
    ("510", "511", None), ("511", "510", None), ("512", "50b", None), ("513", "514", None),
    ("514", "50c", None), ("514", "513", None), ("chirurgien", "507", None), ("crypte", "10b", None),
]

# Conditions de l'onglet « Verrous » et des énigmes (prudence : on ajoute, on n'enlève jamais une condition du site)
ARETES_EN_PLUS = [
    ("307", "30b", "manivelle_hex"), ("30b", "307", "manivelle_hex"),       # mur hexagonal (Verrous n°40)
    ("30d", "30f", "lance_flammes"),                                         # panneau à crochets (Verrous n°41)
    ("309", "316", "arbre_cylindre"), ("316", "309", "arbre_cylindre"),     # ascenseur du générateur (Verrous n°42)
    ("317", "319", "lance_flammes_casse"),                                   # panneau du souterrain (Verrous n°43)
    # portes absentes des pages du site (onglet « Pièces ») : chambre 002 sur le couloir central ; monte-plats de la
    # cuisine (200) vers le couloir de l'ascenseur au 1er étage
    ("405", "406", None), ("406", "405", None),
    # monte-plats / ascenseur de la cuisine : hors service tant que le courant n'est pas remis par le disjoncteur des
    # couloirs en béton (21A / 21B), atteints seulement par le trou de 20C (Jojo et Nefer, 19/12/2026, seed 449464)
    ("21c", "213", "courant_cuisine"), ("213", "21c", "courant_cuisine"),
    ("31a", "315", None), ("315", "31a", None),                             # passage de l'autel -> tombe de Jessica
    # livre rouge (joueur, 26/11/2026) : posé dans la bibliothèque de la chambre 003, il ouvre une porte vers la salle
    # de la Plante 42 ; on en ressort par une autre double porte (vers la galerie)
    ("40a", "40c", "livre_rouge"),
]
# Prudence (à confirmer en jeu) : ascenseur jardin <-> chutes = batterie dans les deux sens ; passage des chutes vers la
# grotte (307) = bassin vidé avec la manivelle carrée ; trappe de la cabane vers la chambre de Lisa : seulement depuis
# la chambre de Lisa.
REMPLACEMENTS = {
    # Nefer (Jill, 10/12/2026) : la batterie se pose sur l'ascenseur DEPUIS LES CHUTES ; il faut donc y être allé une
    # fois par le bassin (manivelle carrée) : jardin -> chutes par l'ascenseur = batterie ET manivelle (« grotte »)
    ("300", "302"): "grotte",
    # Cour (joueur, 26/11/2026) : la première fois, on passe du jardin aux chutes par le bassin, vidé avec la manivelle
    # carrée (ascenseur jardin <-> chutes : seulement avec la batterie, dans les deux sens). Pour entrer dans la grotte,
    # il faut arrêter la cascade : remonter par l'ascenseur (batterie), remettre l'eau du bassin (manivelle carrée) ;
    # le chemin du bassin est alors fermé pour de bon, mais on a l'ascenseur.
    ("301", "302"): "manivelle_carree", ("302", "301"): "manivelle_carree",
    ("302", "307"): "grotte", ("307", "302"): "grotte",
    ("314", "319"): "autre_cote",
    ("408", "40c"): "autre_cote",
    # Aqua Ring (joueur, 26/11/2026) : la réserve (410) n'est accessible, dans les deux sens, qu'une fois l'eau vidée
    # depuis la salle de contrôle (411), où l'on entre avec la clé de la salle de contrôle
    ("40d", "410"): "cle_controle", ("410", "40d"): "cle_controle",
    ("411", "410"): "cle_controle", ("410", "411"): "cle_controle",       # double porte galerie -> Plante 42 : on n'y entre pas par là (prudence)
    # Poignée cassable (joueur, 25/11/2026) : porte escalier de l'aile est (207) <-> couloir sombre (10A). Elle casse
    # après deux passages ; ensuite on ne passe plus que du couloir sombre vers l'escalier. On la considère cassée
    # dès le départ (jamais 207 -> 10A) ; et on n'entre par là dans l'aile est qu'avec de quoi en ressortir :
    # clé de l'épée (couloir en C -> hall) ou clé du casque (salle de repos -> passage secret -> sous-sol -> monte-plats).
    ("207", "10a"): "impossible",
    ("10a", "207"): "poignee",
    # Cellule (joueur, 26/11/2026) : les 3 disques MO passés dans les 3 terminaux (morgue 507, radiographie A 50a,
    # labyrinthe électrique B 510) donnent les codes qui ouvrent l'entrée de la cellule (50b)
    ("508", "50b"): "codes_mo",
    # passage vers l'héliport (joueur, 26/11/2026) : l'unité de fusibles (97), utilisée dans la pièce où on la trouve
    # (501), rallume l'ascenseur de l'héliport (50d ; la carte du site relie directement 501 et l'héliport 303)
    ("501", "303"): "fusibles",
    # salle de l'araignée (joueur, 28/11/2026) : une toile bloque la porte vers le couloir droit (30D) ; il faut un
    # couteau pour la couper (couteau de départ 2, ou celui de la salle, 66)
    ("30c", "30d"): "couteau",
    # capsule de carburant (joueur, 26/11/2026) : vide (111), remplie en radiographie A (50a), rapportée au
    # labyrinthe électrique A (50f) -> générateur -> ascenseur vers l'entrée du labo principal (514). Pleine : id 31.
    ("50c", "514"): "carburant",
}

# Clés de porte (id -> condition) et conditions spéciales
CLE = {"casque": 48, "armure": 46, "bouclier": 47, "epee": 45, "embleme": 63, "placard": 62, "batterie": 67,
       "cle_001": 49, "cle_003": 50, "cle_galerie": 30, "cle_controle": 110, "cle_puissance": 54, "fusibles": 97,
       "manivelle_hex": 61, "livre_rouge": 90, "manivelle_carree": 60, "lance_flammes": 12, "lance_flammes_casse": 107}
VIEILLE_CLE = 44
IDS_COUTEAUX = (1, 2, 66)              # couteau (1 : Jill), couteau de départ de Chris (2), couteau de l'araignée (66)
ID_COUTEAU_ARAIGNEE = 66

# Objets obtenus en atteignant une pièce, hors emplacements relevés (récompenses d'énigmes, combinaisons…) :
# (pièce, objet donné, objets nécessaires) ; pièce None : n'importe où (objet qu'on examine ou qu'on combine)
DONS = [
    # (l'emblème de la cheminée de 105 est un emplacement « examiné » : voir generateur_seed.EXAMENS_SPECIAUX)
    # emblème doré (joueur, 26/11/2026) : notes manquantes (32) + pages du milieu (129) -> partition jouée au piano du
    # bar -> la cachette s'ouvre ; on y échange l'emblème (69) contre l'emblème doré (sinon on reste enfermé)
    ("10f", 70, (69, 32, 129)),
    # collier (24) examiné -> bijou -> fausse clé (pour la dalle du passage de la Mort)
    (None, "fausse_cle", (24,)),
    # joyaux de la salle des trophées (72 rouge, 74 jaune) : objets examinés, mélangés depuis le 28/11/2026
    # (generateur_seed.EXAMENS_SPECIAUX) ; ils ne sont plus donnés ici
    (None, 63, (102, 72)),              # boîte à bijoux 2 ouverte avec le joyau rouge -> broche -> clé emblème
    (None, 125, (103,)),                # boîte à bijoux 1 (salle des armures) -> masque sans visage
    (None, 45, (22,)),                  # Grimoire (Livre maudit) examiné -> clé de l'épée (joueur, 25/11/2026)
    (None, 51, (91,)),                  # dernier livre vol. 1 -> médaillon de l'aigle
    # dernier livre vol. 2 -> médaillon du loup. Le livre est lâché par le serpent vaincu en 216 ; mélangeable depuis
    # le 07/12/2026 (Jojo) là où cet emplacement est relevé : on a alors la médaille en ayant le livre, où qu'il soit.
    # Sinon (emplacement pas relevé, ex. Chris Normal), on l'a en atteignant 216 (voir parcourir).
    (None, 52, (92,)),
    ("216", 52, ()),
    (None, "anneau", (99,)),            # boîte à bijoux 3 (chambre de Lisa) -> anneau de pierre
    (None, "objet_mp_2", (65, "anneau")),  # objet métallique + anneau de pierre -> 2e objet en métal et pierre
    # caisse de la réserve souterraine (318) mise sur la plateforme, amenée au compacteur (316) et écrasée : lance-
    # flammes cassé (joueur, 26/11/2026). 318 n'est atteignable que par 316 et 317 (libres) : atteindre 318 suffit.
    ("318", "caisse", ()),
    ("21b", "courant_cuisine", ()),     # disjoncteur des couloirs en béton : ascenseur de la cuisine (voir ARETES_EN_PLUS)
    # terminaux MO (un disque chacun, n'importe lequel) : voir REMPLACEMENTS, condition « codes_mo »
    ("50a", "capsule_pleine", (111,)),
    ("20a", 115, ()), ("20a", 116, ()),  # spécimen d'abeille et leurre sans hameçon : sur les tableaux (non mélangés)
    (None, 118, (116, 117)),            # leurre d'abeille : leurre sans hameçon + hameçon (combinés n'importe où)
    ("507", "terminal_mo", ()), ("50a", "terminal_mo", ()), ("510", "terminal_mo", ()),
    # (disque MO de la statue du tigre : emplacement relevé, voir CONDITIONS_EMPLACEMENT)
]
# Conditions propres à un emplacement relevé : (pièce, objet d'origine) -> objets nécessaires
CONDITIONS_EMPLACEMENT = {
    ("105", 47): (70,),                 # clé du bouclier : derrière l'horloge (emblème doré dans la cheminée)
    # emblème doré mélangé (option « Pour les fous », generateur_seed.EXAMEN_EMBLEME_DORE) : remplace le don de 10F
    ("10f", 70): (69, 32, 129),
    ("217", 46): ("fausse_cle",),       # clé de l'armure : sur la dalle (échange avec la fausse clé)
    # Aqua Ring, entrée (Nefer, 22/12/2026, seed 553174 bloquée) : 40D contient aussi la SORTIE, derrière une porte qui ne
    # s'ouvre que de l'autre côté ; son objet (munitions de Magnum, 25) se prend en revenant de la réserve (410), donc après la
    # salle de contrôle. L'autre objet (herbe, 34) est du côté de l'entrée : libre.
    ("40d", 25): (110,),
    ("307", 34): (61,),                 # herbe derrière le mur à tourner (manivelle hexagonale ; Nico, 27/12/2026)
    ("412", 30): (110,),                # clé de la galerie : bassin du requin (prudence : salle de contrôle)
    # Crypte (enregistrée comme le cimetière, 10B ; joueur, 18 et 25/11/2026) : ouverte avec la pointe de la flèche
    # dorée (flèche 21 examinée) ; le Grimoire y est posé dès la première visite ; les 4 masques libèrent un boss qui
    # donne l'objet en métal et pierre (53). (Le masque sans bouche relevé en 10B était un fantôme : il n'est que dans
    # la grande galerie, 117.)
    ("10b", 22): (21,),
    # joueur, 19/11/2026 : joyau bleu (73) dans un oeil de la statue du tigre -> munitions de fusil ; double plaque en
    # bois (108) sur la cheminée de la salle de repos -> carte du manoir 2F
    ("10d", 18): (73,),
    ("203", 24): (96,),                 # collier du balcon : il faut le sifflet (le chien)
    ("316", 107): ("caisse",),          # lance-flammes cassé : caisse de la réserve écrasée dans le compacteur
    ("10d", 93): (74,),                 # disque MO : joyau jaune dans l'oeil de la statue du tigre
    ("116", 6): (75,),
    # serre (joueur, 26/11/2026) : le désherbant (76, extérieur de la chaufferie 114) tue la plante qui cache le
    # masque sans yeux ; le mauvais tuyau tue les herbes (emplacements protégés, generateur_seed.EMPLACEMENTS_RISQUES)
    ("10c", 126): (76,),
    # Nefer (Jill, 10/12/2026) : on n'atteint AUCUN objet de la serre sans tuer la plante d'abord (désherbant) ; les
    # herbes (34) de la serre demandent donc aussi le désherbant (seuls objets relevés en 10C avec le masque 126)
    ("10c", 34): (76,),
    # résidence (joueur, 26/11/2026) : l'insecticide (100) versé dans le trou derrière la carte de la résidence (couloir
    # central 405) tue les abeilles de la galerie : la clé de la salle 003, sous la ruche, devient accessible
    ("408", 50): (100,),
    # salle des données visuelles (joueur, 26/11/2026) : le filtre à diapos (109) dans le projecteur montre le code
    # (8462) du passage secret de la même pièce (équipement de montage, clé zone haute tension). Un joueur qui connaît
    # le code s'en passe, mais on garde le filtre accessible avant.
    ("504", 54): (109,),
    # aquarium (joueur, 27/11/2026) : le leurre d'abeille (118 = 116 + 117) et le spécimen d'abeille (115) sur les bons
    # tableaux de la même pièce : un tableau bouge et donne le symbole du vent. Rater ne coûte rien ; réussir fait
    # apparaître une abeille.
    ("20a", 57): (115, 118),
    # symboles (joueur, 26/11/2026) : le symbole du vent (57, bureau 20A) posé sur la tombe de droite (312) donne la
    # lune, le soleil et l'étoile (même position, repérés par leur identifiant d'objet) ; examinés puis mis dans la
    # tombe de gauche : Magnum
    ("312", 59): (57,), ("312", 56): (57,), ("312", 58): (57,),
    ("312", 11): (56, 58, 59),                  # fusil du salon : l'échanger contre le fusil cassé (sinon le plafond tombe)
    ("20b", 302): (108,),
    ("10b", 53): (21, 125, 126, 127, 128),
}
# Jill (relevé de Nefer, Très facile, 03-04/12/2026). Différences avec Chris :
# - crochet de serrurier (43) donné par Barry dans le hall au tout début (objet examiné en 106) : les portes à vieille
#   clé sont libres, sans limite ; il n'y a pas de vieilles clés dans son jeu ;
# - panneau à crochets de la grotte (30D -> 30F) : libre pour Jill (Jojo, 04/12/2026 ; Chris y accroche le
#   lance-flammes, que Jill n'a pas) ;
# - briquet (77) : Chris l'a dès le départ, Jill le trouve (206) ; il faut l'allumer dans la cheminée de la salle de
#   repos (20B) pour la double plaque en bois -> carte du manoir 2F.
# - petite salle à manger (20F, Small Dining Room ; Nefer, 04/12/2026) : il faut le briquet pour ce qui s'y trouve
#   (prudence : les 3 emplacements, pages du milieu 129, munitions 17 et 18).
CONDITIONS_EMPLACEMENT_JILL = {("20b", 302): (108, 77),
                               ("20f", 129): (77,), ("20f", 17): (77,), ("20f", 18): (77,)}
ID_BRIQUET = 77
# But : sortir par l'héliport avec le partenaire (cellule, 3 disques MO ; fusibles)
BUT = (("512", (93, 94, 95)), ("514", ()), ("303", (97, 106)))   # 106 : fusées de signalisation (appel de l'hélicoptère)

# Clés et objets d'énigme qu'on peut mélanger (25/11/2026) : seulement ceux dont la logique connaît l'usage. Chaque
# entrée : (id, libellé si le nom du jeu ne suffit pas). Les vieilles clés (5) se cochent ensemble.
CLES_CHOIX = [(22, "epee"), (46, None), (47, None), (48, None), (44, "vieilles"), (49, None), (50, None), (30, None),
              (110, None), (54, None)]                     # 22 : le Grimoire, qui donne la clé de l'épée
ENIGMES_CHOIX = [(77, None), (93, "mo"), (94, "mo"), (95, "mo"), (109, None), (97, None), (111, None), (117, None), (72, None), (74, None), (100, None), (76, None), (57, None), (59, None), (58, None), (56, None), (32, None), (129, None), (75, None), (96, None), (24, None), (90, None), (107, None), (69, None), (73, None), (108, None), (21, None), (53, None), (67, None), (60, None), (61, None), (65, None), (122, None), (123, None),
                 (126, None), (127, None), (128, None), (91, None), (92, None), (103, "1"), (102, "2"), (99, "3")]
IDS_CLES = {i for i, _ in CLES_CHOIX}
# Objets d'un seul personnage (l'appli ne les montre qu'avec lui) : vieilles clés (Chris ; Jill a le crochet),
# briquet (Jill ; Chris l'a dès le départ)
OBJETS_PERSONNAGE = {VIEILLE_CLE: "Chris", ID_BRIQUET: "Jill"}
IDS_ENIGMES = {i for i, _ in ENIGMES_CHOIX}
# Jamais de clé ni d'objet d'énigme ici : pièces de la fin (joueur, 26/11/2026). On peut remonter du labo au manoir
# autant qu'on veut, sauf une fois le Tyran tué dans le labo principal : la porte de l'ascenseur vers la fontaine est
# bloquée, l'autodestruction démarre et on file à l'héliport. Exclues : entrée du labo principal (514), labo principal
# (513), entrée de la cellule (50b), cellule (512), passage vers l'héliport (501), ascenseur de l'héliport (50d),
# héliport (303). Le reste du labo est permis.
PIECES_FIN = {"514", "513", "50b", "512", "501", "50d", "303"}
PIECES_SANS_CLE_PREFIXES = ()
PIECES_SANS_CLE = PIECES_FIN
# Objets qui peuvent aller au labo, sauf dans certaines pièces (joueur, 26/11/2026). Disques MO : ils ne servent qu'à
# la bonne fin (libérer le partenaire de la cellule), mais la logique les garde accessibles avant les terminaux. Pièces
# exclues : entrée du labo principal (514), labo principal (513), entrée de la cellule (50b), cellule (512), passage
# vers l'héliport (501), ascenseur de l'héliport (50d), héliport (303).
# Clé zone haute tension (54, validée par le joueur le 26/11/2026) : mêmes pièces exclues ; la logique l'empêche déjà
# d'aller derrière ses propres portes (morgue 507, couloir de l'ascenseur 50c).
PIECES_INTERDITES_OBJET = {i: set(PIECES_FIN) for i in (93, 94, 95, 54, 109, 111)}
# fusées de signalisation (option « Pour les fous », 26/11/2026, à tester en jeu) : n'importe où avant l'héliport, ou
# sur l'héliport même (leur place d'origine)
ID_FUSEES = 106
PIECES_INTERDITES_OBJET[ID_FUSEES] = PIECES_INTERDITES_OBJET[93] - {"501", "303"}
# unité de fusibles : peut rester dans le passage vers l'héliport (501), où elle sert
PIECES_INTERDITES_OBJET[97] = PIECES_INTERDITES_OBJET[93] - {"501"}
# Bouteilles vides (80, Jill, x4 en 409 : V-JOLT contre la Plante 42 ; option « avant la Plante 42 », 04/12/2026) :
# placées par la logique sur des emplacements déjà à portée quand la salle de la Plante 42 (40C) s'ouvre
ID_BOUTEILLE = 80
PIECE_PLANTE_42 = "40c"
PIECES_INTERDITES_OBJET[ID_BOUTEILLE] = set(PIECES_FIN) | {PIECE_PLANTE_42}
# Clé du placard (porte de la salle des costumes mélangée, Jojo, 25/12/2026) : toujours à trouver dans le jeu, jamais donnée au
# départ (la DLL retire de la malle celle que le jeu y met en « Une fois de plus »)
ID_CLE_PLACARD = 62
PIECES_INTERDITES_OBJET[ID_CLE_PLACARD] = set(PIECES_SANS_CLE) | {"malle", "inventaire"}
# Malle et inventaire de départ : disponibles dès le début
PIECES_DE_DEPART = {"inventaire"}
# Malle de départ (joueur, 27/11/2026) : ses objets ne sont accessibles qu'en atteignant une salle avec une malle. Dans
# le manoir, il n'y en a que deux : Medical Storage Room (100) et East Wing Storeroom (118) ; les autres viennent plus
# tard dans le jeu.
PIECES_MALLE = ("100", "118")


def _id(x):
    """Objet d'un emplacement : un id, ou un tuple (id, quantité)."""
    return x[0] if isinstance(x, tuple) else x


def piece_sans_cle(piece, objet=None):
    """Pièce où l'objet (clé ou objet d'énigme) ne doit pas aller."""
    if objet in PIECES_INTERDITES_OBJET:
        return piece in PIECES_INTERDITES_OBJET[objet]
    return piece in PIECES_SANS_CLE


# Portes à clé d'après les pages des CLÉS d'evilresource (chaque page liste toutes ses portes) : elles priment sur
# les pages des pièces, qui oublient parfois la condition d'un côté (partie test du 25/11/2026, seed 982599 : la grille
# cimetière -> grande galerie, la porte couloir nord -> escalier ouest et le patio étaient crus libres). Verrouillées
# dans les deux sens.
PORTES_A_CLE = {
    "armure": [("101", "103"), ("103", "10f"), ("106", "212"), ("10a", "117"), ("207", "208"), ("204", "205"),
               ("204", "20d")],
    "epee": [("202", "101"), ("103", "21c"), ("107", "108"), ("106", "204")],
    "bouclier": [("20e", "210")],
    "casque": [("106", "111"), ("101", "215"), ("20b", "20c"), ("217", "216")],
    "vieille": [("101", "203"), ("208", "20a"), ("101", "102"), ("117", "10b"), ("109", "114")],
}


def _aretes():
    """Arêtes avec conditions : celles du site (sens par sens), plus les conditions de l'onglet Verrous et les remplacements prudents."""
    sens = {}
    for a, b, c in ARETES_SITE:
        sens[(a, b)] = c
    # Pas de symétrie automatique : le site donne la condition vue depuis chaque pièce (une porte « libre » d'un côté
    # est souvent une pièce sans issue où l'on n'entre qu'avec la clé). Les portes douteuses sont dans PORTES_A_VERIFIER.
    for cle, portes in PORTES_A_CLE.items():
        for a, b in portes:
            sens[(a, b)] = cle
            sens[(b, a)] = cle
    # Grille du fond de la grande galerie vers le cimetière (joueur, 26/11/2026) : elle ne s'ouvre que depuis la
    # grande galerie (vieille clé) ; du cimetière, on ne peut pas passer.
    sens[("10b", "117")] = "impossible"
    # Sous-sol sous la salle au piège coulissant (Jojo et Nefer, 19/12/2026, seed 903303 bloquée) : on y arrive la
    # première fois en sautant dans le trou de 20C (20C -> 21A -> 21B -> 21C). La porte cuisine (21C) -> 21B ne s'ouvre
    # que depuis 21B (« autre_cote ») ; l'échelle de 21A remonte au niveau du trou, pas dans le haut de 20C (statue).
    for (a, b), c in REMPLACEMENTS.items():
        sens[(a, b)] = c
    liste = [(a, b, c) for (a, b), c in sens.items() if c not in ("autre_cote", "impossible")]
    for a, b, c in ARETES_EN_PLUS:
        liste = [x for x in liste if (x[0], x[1]) != (a, b)] + [(a, b, c)]
    if PERSONNAGE == "Jill":               # crochet de serrurier dès le départ ; panneau de la grotte libre
        liste = [(a, b, None if c == "vieille" or (a, b) == ("30d", "30f") else c) for a, b, c in liste]
    # Couloir nord 103 (joueur, 27/11/2026, seed 551645 bloquée) : deux couloirs séparés par une fausse porte de
    # chargement, qui ne s'ouvre que depuis le côté nord (« verrouillée depuis l'autre côté » vu de la salle à manger),
    # puis reste ouverte. Côté salle à manger (103) : bar, escalier extérieur ouest, cuisine. Côté nord (103b) :
    # chambre du chercheur, statue du tigre, serre, escalier intérieur ouest.
    liste = [(COTE_103B.get(a, a) if b in COTE_103B_PIECES else a,
              COTE_103B.get(b, b) if a in COTE_103B_PIECES else b, c) for a, b, c in liste]
    liste.append(("103b", "103", None))       # la fausse porte : seulement de 103b vers 103
    liste += [(p, "malle", None) for p in PIECES_MALLE]
    return liste


COTE_103B_PIECES = {"10e", "10d", "10c", "101"}
COTE_103B = {"103": "103b"}
# emplacements de la pièce 103 situés côté nord (103b) : (pièce, objet d'origine) -> pièce logique
EMPLACEMENTS_103B = {("103", 113), ("103", 112),  # grenade aveuglante et poignard (joueur, 27/11/2026)
                     ("103", 121)}                  # Jill : batterie au lithium à la place de la grenade aveuglante


# Objets qui n'apparaissent qu'après un événement ailleurs : les 4 objets que Wesker laisse dans l'abri de jardin après
# la Plante 42 (40C). Le générateur les nomme « 11b+ » (generateur_seed.ZONES_APRES) : comptés comme l'abri, mais
# seulement une fois la salle de la Plante 42 atteinte. Les 3 objets de départ de l'abri (Jojo : spray, munitions de
# fusil, grenade) restent « 11b ».
# Objets ajoutés plus tard dans la réserve de l'aile est (118) : le code de la pièce (bhd.exe+4ACA11) ne les pose que
# si le drapeau (3, 0x155) est allumé ; c'est le drapeau de ramassage de l'objet de la dalle du passage de la Mort
# (217, clé de l'armure d'origine) : allumé quand on le prend, éteint si on y repose la clé de l'armure
# (bhd.exe+628FB1). Trouvé le 12/12/2026 (journal de Nefer : objets apparus juste après la dalle). « 118+ » :
# seulement une fois l'objet de la dalle pris (217 atteinte + la fausse clé pour l'échange).
# Abri de jardin (11B) : même mécanisme (12/12/2026, recherche de Jojo et Nefer confirmée dans le code) : le code de
# l'abri (bhd.exe+4AD75C) teste le drapeau (3, 0x45), drapeau de ramassage de la clé du casque de la salle de la
# Plante 42 (bhd.exe+4C358B / 6505AD, x4, événement 0). « 11b+ » = 40C atteinte = condition de cet emplacement.
# Cimetière (10B) : l'objet de la crypte demande la flèche dorée (21) et les quatre masques (125 à 128), comme l'objet en
# métal et pierre (53) (Jojo, 31/12/2026). « 10b+ » : même pièce, conditions en plus.
PIECES_APRES = {"11b+": "40c", "118+": "217", "10b+": "10b"}
CONDITIONS_APRES = {"118+": ("fausse_cle",), "10b+": (21, 125, 126, 127, 128)}


# Portes mélangées (logique_portes) : autres emplacements situés d'un côté fermé de leur pièce
EMPLACEMENTS_COTES = {}


def piece_logique(piece, origine):
    if (piece, origine) in EMPLACEMENTS_COTES:
        return EMPLACEMENTS_COTES[(piece, origine)]
    if piece in PIECES_APRES:
        return piece[:-1]
    return "103b" if (piece, origine) in EMPLACEMENTS_103B else piece


ARETES = _aretes()
CONDITIONS = dict(CONDITIONS_EMPLACEMENT)
# Passage du rocher (30B, Chris ; Nefer, 05/12/2026) : ramasser l'objet du lance-flammes referme la porte derrière
# Chris ; il ne ressort que par la toile de l'araignée (couteau) puis le panneau du lance-flammes. Cet objet ne compte
# donc qu'avec un couteau (« couteau » : n'importe lequel, voir _possede).
CONDITIONS_EMPLACEMENT_CHRIS = {("30b", 12): ("couteau",)}
CONDITIONS.update(CONDITIONS_EMPLACEMENT_CHRIS)


def _possede(possede, x):
    """Objet x possédé ; « couteau » : n'importe quel couteau."""
    if x == "couteau":
        return any(possede[k] >= 1 for k in IDS_COUTEAUX)
    return possede[x] >= 1


DEPART_JEU, DONS_JEU = DEPART, DONS
# Niveau des portes aléatoires (logique_portes.preference) : (id de l'objet, emplacements possibles) -> emplacements gardés
PREFERER = None


def choisir_personnage(personnage="Chris"):
    """Règle la logique pour Chris ou Jill (portes et conditions des emplacements)."""
    global PERSONNAGE, ARETES, CONDITIONS, DEPART, DONS, EMPLACEMENTS_COTES, PREFERER
    PERSONNAGE = personnage
    DEPART, DONS, EMPLACEMENTS_COTES = DEPART_JEU, DONS_JEU, {}      # sans les portes mélangées (logique_portes)
    PREFERER = None
    ARETES = _aretes()
    CONDITIONS = dict(CONDITIONS_EMPLACEMENT)
    if personnage == "Jill":
        CONDITIONS.update(CONDITIONS_EMPLACEMENT_JILL)
    else:
        CONDITIONS.update(CONDITIONS_EMPLACEMENT_CHRIS)


def _ouvre(cond, possede, vieilles_utilisees):
    if cond is None:
        return True
    if isinstance(cond, tuple):                # portes mélangées (logique_portes) : tous ces objets
        return all(_possede(possede, x) for x in cond)
    if cond == "vieille":
        return possede[VIEILLE_CLE] > vieilles_utilisees
    if cond == "objet_mp":
        return possede[53] >= 1
    if cond == "deux_objets_mp":
        return possede[53] >= 1 and possede["objet_mp_2"] >= 1
    if cond == "couteau":
        return any(possede[x] >= 1 for x in IDS_COUTEAUX)
    if cond == "grotte":
        return possede[67] >= 1 and possede[60] >= 1
    if cond == "poignee":
        return possede[45] >= 1 or possede[48] >= 1
    if cond == "carburant":
        return possede["capsule_pleine"] >= 1 or possede[31] >= 1
    if cond == "codes_mo":
        return all(possede[x] >= 1 for x in (93, 94, 95)) and possede["terminal_mo"] >= 3
    if cond == "medailles":
        return possede[51] >= 1 and possede[52] >= 1
    if cond == "courant_cuisine":
        return possede["courant_cuisine"] >= 1
    if cond == "arbre_cylindre":
        return possede[122] >= 1 and possede[123] >= 1
    return possede[CLE[cond]] >= 1


def parcourir(emplacements, contenu, depart_possede=(), sans_vieilles=False, bloquees=()):
    """Joue la partie : depuis le hall, ouvre tout ce qui peut l'être, ramasse tout ce qui est atteignable, et
    recommence tant que ça avance. emplacements : liste des emplacements (piece, id d'origine) ; contenu : index ->
    objet posé (id). bloquees : pièces où l'on n'entre pas (ex. la salle de la Plante 42, pour savoir ce qu'on a
    avant de la tuer). Renvoie (pièces atteintes, index des emplacements ramassés, objets possédés)."""
    possede = Counter(depart_possede)
    ramasses, pieces = set(), {DEPART} | PIECES_DE_DEPART
    vieilles_portes = set()            # portes à vieille clé déjà ouvertes (une clé chacune, deux sens)
    dons_faits = set()
    # emblème doré mélangé : son emplacement remplace le don (sinon il serait compté deux fois)
    if ("10f", 70) in emplacements:
        dons_faits |= {k for k, (p, o, _) in enumerate(DONS) if (p, o) == ("10f", 70)}
    # dernier livre vol. 2 : relevé (216, 92) -> la médaille vient du livre (mélangé ou non) ; sinon de la pièce 216
    don_inutile = ("216", 52) if ("216", 92) in emplacements else (None, 52)
    dons_faits |= {k for k, (p, o, _) in enumerate(DONS) if (p, o) == don_inutile}
    while True:
        avance = False
        # pièces : on ouvre d'abord tout ce qui ne coûte pas de vieille clé
        for _ in range(200):
            nouvelles = False
            for a, b, c in ARETES:
                if a in pieces and b not in pieces and b not in bloquees:
                    if c == "vieille":
                        porte = frozenset((a, b))
                        if porte in vieilles_portes:
                            pieces.add(b); nouvelles = True
                        continue
                    if _ouvre(c, possede, 0):
                        pieces.add(b); nouvelles = True
            if not nouvelles:
                break
        # emplacements
        for i, (piece, origine) in enumerate(emplacements):
            if i in ramasses or piece_logique(piece, origine) not in pieces:
                continue
            if piece in PIECES_APRES and PIECES_APRES[piece] not in pieces:
                continue
            besoin = CONDITIONS.get((piece, origine), ()) + CONDITIONS_APRES.get(piece, ())
            if all(_possede(possede, x) for x in besoin):
                ramasses.add(i); possede[_id(contenu[i])] += 1; avance = True
        for k, (piece, objet, besoin) in enumerate(DONS):
            if k not in dons_faits and (piece is None or piece in pieces) and all(possede[x] >= 1 for x in besoin):
                dons_faits.add(k); possede[objet] += 1; avance = True
        if avance:
            continue
        if sans_vieilles:
            return pieces, ramasses, possede
        # plus rien : on dépense une vieille clé sur une porte qui mène à une pièce nouvelle
        for a, b, c in ARETES:
            if (c == "vieille" and a in pieces and b not in pieces and b not in bloquees
                    and possede[VIEILLE_CLE] > len(vieilles_portes)):
                vieilles_portes.add(frozenset((a, b))); avance = True
                break
        if not avance or sans_vieilles:
            return pieces, ramasses, possede


def ramassables_avant_plante(emplacements, contenu):
    """Index des emplacements déjà à portée au moment où la salle de la Plante 42 s'ouvre, en jouant par étapes (à
    chaque étape, on prend tout ce que les objets de l'étape d'avant permettent d'atteindre). Le laboratoire compte
    s'il se fait avant sur la route (Jojo et Nefer, 22/12/2026, seed 553174 : la salle s'ouvrait alors que 2 bouteilles
    demandaient encore tout le laboratoire). Si elle ne s'ouvre jamais, tout ce qu'on peut atteindre."""
    _, total, _ = parcourir(emplacements, contenu, bloquees={PIECE_PLANTE_42})
    possede, pris, dons = Counter(), set(), set()
    if ("10f", 70) in emplacements:                     # mêmes dons remplacés que dans parcourir
        dons |= {k for k, (p, o, _) in enumerate(DONS) if (p, o) == ("10f", 70)}
    inutile = ("216", 52) if ("216", 92) in emplacements else (None, 52)
    dons |= {k for k, (p, o, _) in enumerate(DONS) if (p, o) == inutile}
    while True:
        pieces, avance = {DEPART} | PIECES_DE_DEPART, True
        while avance:                                   # toutes les portes que les objets actuels ouvrent
            avance = False
            for a, b, c in ARETES:
                if a in pieces and b not in pieces and c != "vieille" and _ouvre(c, possede, 0):
                    pieces.add(b); avance = True
        ouverte = PIECE_PLANTE_42 in pieces
        # dans la salle : ni ses objets, ni ceux qu'elle fait apparaître ailleurs
        nouveaux = [i for i, (p, o) in enumerate(emplacements)
                    if i in total and i not in pris and piece_logique(p, o) in pieces
                    and (p not in PIECES_APRES or PIECES_APRES[p] in pieces - {PIECE_PLANTE_42})
                    and all(_possede(possede, x) for x in CONDITIONS.get((p, o), ()) + CONDITIONS_APRES.get(p, ()))]
        pris.update(nouveaux)
        if ouverte:
            return pris
        for i in nouveaux:
            possede[_id(contenu[i])] += 1
        gagnes = 0
        encore = True
        while encore:                                   # examiner et combiner ne demande aucun trajet
            encore = False
            for k, (p, objet, besoin) in enumerate(DONS):
                if k not in dons and (p is None or p in pieces) and all(possede[x] >= 1 for x in besoin):
                    dons.add(k); possede[objet] += 1; gagnes += 1; encore = True
        if not nouveaux and not gagnes:
            return total


def avant_plante_ok(emplacements, contenu, avant):
    """Les objets « avant » (ids, ex. bouteilles vides) sont tous à portée quand la salle de la Plante 42 s'ouvre."""
    if not avant:
        return True
    ramasses = ramassables_avant_plante(emplacements, contenu)
    return all(i in ramasses for i, objet in enumerate(contenu) if _id(objet) in avant)


def vieilles_sures(emplacements, contenu):
    """Une vieille clé ouvre n'importe quelle porte à vieille clé, puis disparaît. Vrai si la partie reste finissable
    quel que soit l'ordre où le joueur les ouvre (23/12/2026 : sinon il peut dépenser sa dernière clé sur une porte
    inutile). On essaie tous les ordres."""
    global ARETES
    base = ARETES
    portes = {frozenset((a, b)) for a, b, c in base if c == "vieille"}
    if not portes:                     # Jill : crochet de serrurier
        return True
    vus, pile = set(), [frozenset()]
    try:
        while pile:
            ouvertes = pile.pop()
            if ouvertes in vus:
                continue
            vus.add(ouvertes)
            ARETES = [(a, b, None if c == "vieille" and frozenset((a, b)) in ouvertes else c) for a, b, c in base]
            pieces, _, possede = parcourir(emplacements, contenu, sans_vieilles=True)
            if possede[VIEILLE_CLE] >= len(portes):     # assez de clés pour toutes : plus rien à craindre
                continue
            if possede[VIEILLE_CLE] > len(ouvertes):
                pile += [ouvertes | {p} for p in portes - ouvertes if p & pieces]
            elif not all(p in pieces and all(possede[x] >= 1 for x in besoin) for p, besoin in BUT):
                return False
        return True
    finally:
        ARETES = base


def finissable(emplacements, contenu, ids=None, but_seulement=False, avant=()):
    """La partie est finissable : but atteint et tous les objets mélangés (ids) ramassables (but_seulement : le but
    suffit, option « Fin garantie seulement ») ; les objets « avant » se ramassent avant la Plante 42."""
    ids = IDS_CLES if ids is None else ids
    pieces, ramasses, possede = parcourir(emplacements, contenu)
    for piece, besoin in BUT:
        if piece not in pieces or not all(possede[x] >= 1 for x in besoin):
            return False
    if not avant_plante_ok(emplacements, contenu, avant):
        return False
    return but_seulement or all(i in ramasses for i, objet in enumerate(contenu) if _id(objet) in ids)


def liberer(emplacements, contenu, graine, interdits=(), ids=None, avant=()):
    """Option « Fin garantie seulement » (27/11/2026, idée du joueur) : après un placement avec logique, chaque clé /
    objet d'énigme (ordre tiré au sort) est échangé avec un emplacement pris au hasard, n'importe où (même derrière
    une porte qu'on n'ouvrira jamais) ; l'échange est gardé si l'on peut encore finir le jeu. contenu est modifié
    sur place. Renvoie le nombre d'échanges gardés."""
    rng = random.Random(graine ^ 0xF1A1)
    ids = IDS_CLES if ids is None else set(ids)
    interdits = set(interdits)
    libres = [i for i in range(len(contenu)) if i not in interdits]
    sures = vieilles_sures(emplacements, contenu)
    gardes = 0
    for _ in range(PASSES_LIBERER):          # plusieurs passes : plus de désordre (une seule en laisse peu)
        cles = [i for i in libres if _id(contenu[i]) in ids]
        rng.shuffle(cles)
        gardes += _liberer_passe(emplacements, contenu, rng, libres, cles, ids, avant, sures)
    return gardes


PASSES_LIBERER = 3


def _liberer_passe(emplacements, contenu, rng, libres, cles, ids, avant=(), sures=True):
    gardes = 0
    for i in cles:
        j = rng.choice(libres)
        if j == i or ID_CLE_PLACARD in ids and any(_id(contenu[x]) == ID_CLE_PLACARD and piece_sans_cle(
                emplacements[y][0], ID_CLE_PLACARD) for x, y in ((i, j), (j, i))):
            continue
        contenu[i], contenu[j] = contenu[j], contenu[i]
        if (finissable(emplacements, contenu, ids, but_seulement=True, avant=avant)
                and (not sures or vieilles_sures(emplacements, contenu))):
            gardes += 1
        else:
            contenu[i], contenu[j] = contenu[j], contenu[i]
    return gardes


# Placements refusés pour l'ordre des vieilles clés avant d'accepter le premier. Quand presque rien n'est mélangé, aucun
# ne convient : avec tous les objets à leur place d'origine, le mauvais ordre existe déjà.
REFUS_VIEILLES = 60


def placer_cles(emplacements, contenu, graine, interdits=(), essais=2000, ids=None, fixes=(), avant=()):
    """Mélange les clés (IDS_CLES) parmi les emplacements, en gardant la partie finissable. emplacements : liste
    (piece, id d'origine) ; contenu : objets posés (même ordre), modifié sur place. interdits : index où une clé ne
    doit pas aller (ex. plantes de la serre). Méthode : on retire les clés, puis on les replace une à une sur un
    emplacement atteignable en supposant qu'on a toutes celles pas encore placées (« remplissage supposé »).
    avant : objets qui doivent se ramasser avant la Plante 42 (bouteilles vides). Renvoie True si réussi."""
    rng = random.Random(graine ^ 0xC1E5)
    avant = set(avant)
    ids = IDS_CLES if ids is None else set(ids)
    interdits = set(interdits)
    # pièces interdites selon l'objet (labo et héliport pour presque tous)
    hors_piece = {o: {i for i, (p, _) in enumerate(emplacements) if piece_sans_cle(p, o)}
                  for o in {_id(x) for x in contenu if _id(x) in ids} | {None}}
    # fixes : emplacements non mélangés ; une clé qui y est reste à sa place (ex. vieille clé décochée, 28/11/2026)
    fixes = set(fixes)
    cles_idx = [i for i, o in enumerate(contenu) if _id(o) in ids and i not in fixes]
    cles = [contenu[i] for i in cles_idx]
    secours, refus = None, 0
    for _ in range(essais):
        essai = list(contenu)
        a_placer = list(cles)
        rng.shuffle(a_placer)
        # objets « avant la Plante 42 » placés en dernier (pop prend la fin) : on sait alors exactement ce qui se
        # ramasse sans entrer chez la Plante 42
        a_placer.sort(key=lambda x: _id(x) not in avant)
        # les clés libèrent leur emplacement : un objet ordinaire tiré au hasard parmi ceux mélangés prendra la place
        libres = {i for i, o in enumerate(essai) if _id(o) not in ids and i not in interdits}
        for i in cles_idx:
            essai[i] = None
        # un trou laissé par une clé interdite (ex. clé d'origine au labo) : jamais (les clés relevées n'y sont pas)
        ok = True
        while a_placer:
            cle = a_placer.pop()
            hypo = list(essai)
            # emplacements vides : objets ordinaires neutres pour le parcours
            hypo = [x if x is not None else 0 for x in hypo]
            vieille = _id(cle) == VIEILLE_CLE
            # une vieille clé ne va jamais derrière une porte à vieille clé : le joueur pourrait avoir dépensé les
            # siennes ailleurs et rester enfermé (5 clés pour 5 portes)
            pieces, ramasses, _ = parcourir(emplacements, hypo, depart_possede=[_id(x) for x in a_placer],
                                            sans_vieilles=vieille)
            exclus = hors_piece.get(_id(cle), hors_piece[None])
            if _id(cle) in avant:           # placés en dernier : seulement ce qui est à portée quand 40C s'ouvre
                ramasses = ramassables_avant_plante(emplacements, hypo)
            candidats = [i for i in ramasses if i not in interdits and i not in exclus
                         and (essai[i] is None or i in libres)
                         and (essai[i] is None or _id(essai[i]) not in ids)]
            if not candidats:
                ok = False
                break
            i = rng.choice(PREFERER(_id(cle), sorted((j, piece_logique(*emplacements[j])) for j in candidats)) if PREFERER
                           else sorted(candidats))
            if essai[i] is not None:            # on prend la place d'un objet ordinaire : il va dans un trou laissé par une clé
                trou = next(j for j in cles_idx if essai[j] is None)
                essai[trou] = essai[i]
            essai[i] = cle
        if ok and None not in essai and finissable(emplacements, essai, ids, avant=avant):
            if vieilles_sures(emplacements, essai):
                contenu[:] = essai
                return True
            secours = secours or essai
            refus += 1
            if refus >= REFUS_VIEILLES:
                break
    if secours:
        contenu[:] = secours
    return bool(secours)
