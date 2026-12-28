"""Musiques aléatoires et musiques personnelles (27/12/2026, idée de Jojo). À part des seeds : ne change ni les objets ni la
logique, marche aussi avec Archipelago ou sans seed.

Les musiques du jeu sont des fichiers OGG Vorbis (.sngw) de nativePC/sound/bgm/wav ; chaque pièce a une fiche (STQR, dans ses
archives) qui dit laquelle jouer, sa taille, sa durée et sa boucle. Rien de cela n'est modifié : on écrit
randomizer_musiques.txt dans le dossier du jeu, et la DLL corrige la fiche en mémoire quand une pièce est chargée. Les musiques
du joueur sont converties au format du jeu et posées à côté des autres, sous un nom à nous (zr00, zr01...).

Aucun fichier du jeu n'est distribué : la table ci-dessous ne contient que des mesures (taille, durée, boucle)."""
import hashlib
import io
import json
import math
import os
import random
import re
import struct
from pathlib import Path

try:
    import numpy as np
    import soundfile
except (ImportError, OSError):                     # sans eux : musiques du jeu seulement
    np = soundfile = None

# nom : (famille, taille, échantillons, canaux, fréquence, début de boucle, fin de boucle, titre sur la bande originale)
# musique : en boucle ; scene : jouée une fois ; ambiance : pluie, vent, machines, jouée en même temps qu'une musique, avec la
# sirène (sg50) et les annonces (sg51) du laboratoire : le chrono reste affiché à l'écran (Jojo, 27/12/2026) ; fixe : jamais
# changée (bruits de quelques secondes). sg51_J, les annonces de la version japonaise, suit sg51 : c'est la DLL qui s'en charge
MUSIQUES = {
    "sg00": ("musique", 4740747, 4608000, 6, 48000, 0, 4088768, "Deathtrap"),
    "sg01": ("fixe", 105309, 197995, 6, 48000, 49520, 97491, ""),
    "sg02": ("musique", 1480824, 1536000, 6, 48000, 209248, 1421981, "Disappearance"),
    "sg04": ("musique", 2298155, 2352000, 6, 48000, 794402, 2312621, ""),
    "sg05": ("scene", 839925, 816000, 6, 48000, -1, -1, "Hunted!"),
    "sg06": ("scene", 1174805, 1152000, 6, 48000, -1, -1, "Hunted!"),
    "sg08": ("musique", 2362081, 2448000, 6, 48000, 470899, 2410841, "Attic"),
    "sg09": ("musique", 4756184, 4750972, 6, 48000, 78848, 4632188, ""),
    "sg0a": ("scene", 2294705, 2316401, 6, 48000, -1, -1, "A Casualty"),
    "sg0b": ("scene", 942557, 1005425, 6, 48000, -1, -1, "Terrace-1"),
    "sg0d": ("musique", 1932824, 1948529, 6, 48000, 704047, 1867418, "Shot in the Silence"),
    "sg0e": ("musique", 3942582, 3504000, 6, 48000, 942233, 3500775, "Vacant Room"),
    "sg0f": ("scene", 1332163, 1293232, 6, 48000, -1, -1, ""),
    "sg10": ("scene", 416377, 1185339, 2, 48000, -1, -1, ""),
    "sg11": ("musique", 313093, 882688, 2, 48000, 0, 878605, ""),
    "sg12": ("scene", 140894, 392736, 2, 48000, -1, -1, ""),
    "sg13": ("musique", 1237198, 1344000, 6, 48000, 0, 1330558, "Sigh of Relief (music box)"),
    "sg14": ("scene", 908259, 2645386, 2, 48000, -1, -1, ""),
    "sg15": ("scene", 296629, 851287, 2, 48000, -1, -1, "Restlessness-2"),
    "sg16": ("musique", 2846524, 2645376, 6, 48000, 499667, 2633031, "Gallery"),
    "sg17": ("musique", 2330460, 2352000, 6, 48000, 0, 2352000, "Cold Water"),
    "sg18": ("musique", 2484914, 2448000, 6, 48000, 0, 2446548, ""),
    "sg19": ("musique", 2496551, 2506240, 6, 48000, 31957, 2478603, ""),
    "sg1a": ("musique", 2159640, 2160000, 6, 48000, 43230, 2153542, ""),
    "sg1b": ("musique", 4320143, 4224000, 6, 48000, 106496, 4161560, ""),
    "sg1c": ("musique", 1721146, 1584000, 6, 48000, 345113, 1578690, "Underground passage"),
    "sg1d": ("musique", 1581918, 1584000, 6, 48000, 0, 1584000, "Cobweb"),
    "sg1e": ("musique", 2497634, 2447641, 6, 48000, 0, 2437020, "Passageway"),
    "sg1f": ("musique", 2359583, 2256000, 6, 48000, 246942, 2220657, ""),
    "sg20": ("musique", 2197016, 2293253, 6, 48000, 361702, 2280615, ""),
    "sg21": ("musique", 1608428, 1572053, 6, 48000, 24127, 1557458, ""),
    "sg22": ("musique", 1593376, 1550715, 6, 48000, 572188, 1544294, "Plant 42"),
    "sg23": ("musique", 1418001, 1430244, 6, 48000, 587596, 1395580, ""),
    "sg24": ("musique", 1211180, 1197845, 6, 48000, 378091, 1190804, "The Awakening"),
    "sg25": ("musique", 2677503, 2486250, 6, 48000, 919530, 2475408, "Tyrant-2"),
    "sg26": ("scene", 768216, 771823, 6, 48000, -1, -1, ""),
    "sg27": ("scene", 549523, 576000, 6, 48000, -1, -1, ""),
    "sg28": ("musique", 1167442, 1152000, 6, 48000, 96475, 1108636, "Vines of Wrath"),
    "sg29": ("musique", 1003111, 912000, 6, 48000, 247059, 861053, ""),
    "sg2a": ("scene", 353545, 336000, 6, 48000, -1, -1, ""),
    "sg2b": ("scene", 1224457, 1200513, 6, 48000, -1, -1, ""),
    "sg2c": ("musique", 1457638, 1296794, 6, 48000, 775299, 1287054, ""),
    "sg2d": ("musique", 2772164, 2846424, 6, 48000, 1293584, 2834350, "Reference room"),
    "sg2e": ("musique", 2200809, 2186241, 6, 48000, 1224312, 2174158, ""),
    "sg2f": ("musique", 1073791, 1042306, 6, 48000, 136274, 1010937, "Tyrant-1"),
    "sg30": ("musique", 1665549, 1455100, 6, 48000, 226353, 1445178, "Countdown"),
    "sg31": ("musique", 1976107, 1882806, 6, 48000, 373368, 1873597, "Save Theme"),
    "sg32": ("musique", 1743214, 1812736, 6, 48000, 81338, 1807660, "Deception"),
    "sg34": ("musique", 1924988, 2099628, 6, 48000, 412696, 2087369, ""),
    "sg35": ("scene", 1173929, 1071063, 6, 48000, -1, -1, "Restlessness-3"),
    "sg3c": ("scene", 190103, 561708, 2, 48000, -1, -1, "Terrace-2"),
    "sg3e": ("scene", 896767, 873339, 6, 48000, -1, -1, "Restlessness-1"),
    "sg40": ("scene", 612151, 624549, 6, 48000, -1, -1, ""),
    "sg41": ("scene", 1978450, 2008305, 6, 48000, -1, -1, "Bravo Captain"),
    "sg42": ("scene", 2280924, 2250609, 6, 48000, -1, -1, "Passage"),
    "sg43": ("scene", 2179225, 2170481, 6, 48000, -1, -1, "Common room"),
    "sg44": ("musique", 2867327, 2990656, 6, 48000, 629869, 2932583, ""),
    "sg46": ("musique", 3063877, 3479550, 6, 48000, 390622, 3460892, ""),
    "sg47": ("musique", 4583310, 4923101, 6, 48000, 154804, 4883448, ""),
    "sg49": ("musique", 3569641, 3404286, 6, 48000, 2419483, 3378910, "Talking to yourself?"),
    "sg4a": ("scene", 2442691, 2462674, 6, 48000, -1, -1, ""),
    "sg4c": ("musique", 503886, 455754, 6, 48000, 217290, 447555, "Neptune"),
    "sg4d": ("musique", 1589067, 1757027, 6, 48000, 92660, 1745776, ""),
    "sg4e": ("scene", 1052685, 1046614, 6, 48000, -1, -1, ""),
    "sg4f": ("musique", 1624308, 1604930, 6, 48000, 118988, 1592689, ""),
    "sg50": ("ambiance", 110225, 106310, 6, 48000, 0, 106310, ""),
    "sg51": ("ambiance", 774883, 767683, 6, 48000, 0, 767683, ""),
    "sg51_J": ("fixe", 690850, 767683, 6, 48000, 0, 767683, ""),
    "sg54": ("musique", 2247171, 2276934, 6, 48000, 635539, 2251477, ""),
    "sg56": ("scene", 752701, 745840, 6, 48000, -1, -1, "Detention room"),
    "sg58": ("musique", 2678548, 2679542, 6, 48000, 720557, 2660427, "Attic"),
    "sg5a": ("musique", 2071514, 2067356, 6, 48000, 407084, 2051834, ""),
    "sg5b": ("musique", 2772078, 2876414, 6, 48000, 702508, 2853789, "Altar"),
    "sg5e": ("musique", 2996948, 3178265, 6, 48000, 2046356, 3163516, ""),
    "sg60": ("fixe", 301412, 384262, 6, 48000, 103703, 378530, ""),
    "sg61": ("fixe", 275075, 351469, 6, 48000, 100092, 347656, ""),
    "sg62": ("ambiance", 832663, 912000, 6, 48000, 217754, 908494, ""),
    "sg63": ("ambiance", 1785770, 2121086, 6, 48000, 273743, 2102771, ""),
    "sg64": ("ambiance", 2912664, 3216000, 6, 48000, 713443, 3152699, ""),
    "sg65": ("ambiance", 2169800, 2125107, 6, 48000, 641396, 2103651, ""),
    "sg66": ("ambiance", 1294207, 1199225, 6, 48000, 144967, 1185577, ""),
    "sg67": ("ambiance", 4529815, 4487041, 6, 48000, 508791, 4466439, ""),
    "sg68": ("ambiance", 2342514, 2438016, 6, 48000, 650181, 2425726, ""),
    "sg69": ("ambiance", 752360, 912000, 6, 48000, 153176, 843061, ""),
    "sg6a": ("ambiance", 2879689, 3200769, 6, 48000, 111416, 3193638, ""),
    "sg6b": ("ambiance", 1845886, 2343936, 6, 48000, 0, 2321178, ""),
    "sg6c": ("ambiance", 3376110, 3456000, 6, 48000, 91424, 3412633, ""),
    "sg6e": ("ambiance", 967234, 1034966, 6, 48000, 281630, 1012492, ""),
    "sg6f": ("ambiance", 1648520, 1670517, 6, 48000, 151948, 1648669, ""),
    "sg70": ("ambiance", 587494, 768000, 6, 48000, 0, 733153, ""),
    "sg71": ("fixe", 325385, 361201, 6, 48000, 122840, 353593, ""),
    "sg72": ("fixe", 94918, 102104, 6, 48000, 49520, 97491, ""),
    "sg73": ("ambiance", 2173938, 2493431, 6, 48000, 131028, 2490609, ""),
    "sg74": ("ambiance", 845020, 1218935, 6, 48000, 300032, 1135616, ""),
    "sg75": ("ambiance", 1062221, 890985, 6, 48000, 113966, 882516, ""),
    "sg76": ("ambiance", 586507, 605944, 6, 48000, 218695, 602951, ""),
    "sg77": ("ambiance", 899431, 857696, 6, 48000, 85369, 853921, ""),
    "sg78": ("ambiance", 1622976, 1344000, 6, 48000, 107940, 1260742, ""),
    "sg79": ("ambiance", 1252056, 1488000, 6, 48000, 184161, 1419441, ""),
    "sg7a": ("fixe", 336082, 400444, 6, 48000, 71888, 297585, ""),
    "sg7b": ("ambiance", 1848326, 1970689, 6, 48000, 186143, 1963635, ""),
    "sg7c": ("ambiance", 1304150, 1436543, 6, 48000, 217898, 1431090, ""),
    "sg7d": ("ambiance", 849843, 986240, 6, 48000, 212953, 981512, ""),
}
# Où passe chaque musique : numéros des pièces, d'après leurs fiches (sg34 : écran de résultats, à la fin du jeu)
OU = {
    "sg00": "103 105 107 108 109",
    "sg02": "106",
    "sg04": "115 116",
    "sg08": "210",
    "sg09": "202 204 20d 214",
    "sg0d": "103 105 106",
    "sg0e": "208 209 20a 20c 215 306 401 402 406 407 40a 40b 50b",
    "sg11": "103 10f",
    "sg13": "100",
    "sg16": "400 404 408",
    "sg17": "40d",
    "sg18": "101 103 105 107 108 109",
    "sg19": "202 204 208 209 20a 20d 213 214",
    "sg1a": "21a 21b 21c",
    "sg1b": "309 30b 30f",
    "sg1c": "30b",
    "sg1d": "502 503",
    "sg1e": "505 506 507 508 509 50a 50c",
    "sg1f": "30c",
    "sg20": "513",
    "sg21": "103",
    "sg22": "40c",
    "sg23": "109",
    "sg24": "513",
    "sg25": "303",
    "sg28": "40c",
    "sg29": "206",
    "sg2c": "206",
    "sg2d": "504",
    "sg2e": "513",
    "sg2f": "513",
    "sg30": "500 501 502 503 504 505 506 507 508 509 50a 50b 50c 50d 50e 50f 510 511 512 513 514 515",
    "sg31": "100 118 403 50e",
    "sg32": "405",
    "sg44": "210 314 316",
    "sg46": "203 212",
    "sg47": "114 11a 300 301 302 304 305",
    "sg49": "405",
    "sg4c": "40e",
    "sg4d": "10c",
    "sg4f": "412",
    "sg54": "107 10b",
    "sg58": "216",
    "sg5a": "212",
    "sg5b": "315",
    "sg5e": "315",
    "sg05": "105",
    "sg06": "105",
    "sg0a": "212",
    "sg0b": "212",
    "sg0f": "20d",
    "sg10": "10f",
    "sg12": "10f",
    "sg14": "20d",
    "sg15": "20d",
    "sg26": "20e",
    "sg27": "10a",
    "sg2a": "10f",
    "sg2b": "10f",
    "sg35": "20e",
    "sg3c": "212",
    "sg3e": "206",
    "sg40": "119",
    "sg41": "30a",
    "sg42": "30a",
    "sg43": "20d",
    "sg4a": "406",
    "sg4e": "40e",
    "sg56": "512",
}
PIECES = {
    "100": "Mansion 1F - Medical Storage Room",
    "101": "Mansion - West Wing Inner Stairway",
    "102": "Mansion 1F - Small Storeroom",
    "103": "Mansion 1F - Northern Corridor & Tea Room",
    "105": "Mansion 1F - Dinning Room",
    "106": "Mansion - Main Hall",
    "107": "Mansion 1F - Art Room",
    "108": "Mansion 1F - 'L' Corridor",
    "109": "Mansion 1F - Winding Corridor",
    "10a": "Mansion 1F - Dark Corridor",
    "10b": "Mansion 1F - Graveyard",
    "10c": "Mansion 1F - Greenhouse",
    "10d": "Mansion 1F - Tiger Statue Room",
    "10e": "Mansion 1F - Researcher's Bedroom",
    "10f": "Mansion 1F - Bar",
    "111": "Mansion 1F - Large Art & Mirror Rooms",
    "112": "Mansion - West Wing Outer Stairway",
    "114": "Mansion 1F - Outside Boiler",
    "115": "Mansion 1F - Marble Room",
    "116": "Mansion 1F - Living Room",
    "117": "Mansion 1F - Large Gallery",
    "118": "Mansion 1F - East Wing Storeroom",
    "119": "Mansion 1F - Courtyard Study",
    "11a": "Mansion 1F - Roofed Passage",
    "11b": "Mansion 1F - Garden Shed",
    "11c": "Mansion 1F - Hidden Wardrobe",
    "202": "Mansion 2F - Dinning Room",
    "203": "Mansion 2F - Outside Balcony",
    "204": "Mansion 2F - 'C' Corridor",
    "205": "Mansion 2F - Armor Room",
    "206": "Mansion 2F - Small Library",
    "207": "Mansion - East Wing Stairway",
    "208": "Mansion 2F - Deer Room",
    "209": "Mansion 2F - Bedroom",
    "20a": "Mansion 2F - Fish Tank Room",
    "20b": "Mansion 2F - Resting Room",
    "20c": "Mansion 2F - Sliding Trap Room",
    "20d": "Mansion 2F - Pillar Room",
    "20e": "Mansion 2F - Attic Entry",
    "20f": "Mansion 2F - Small Dinning Room",
    "210": "Mansion 2F - Attic",
    "212": "Mansion 2F - Outside Patio",
    "213": "Mansion 2F - Elevator Corridor",
    "214": "Mansion 2F - Mirror Corridor",
    "215": "Mansion 2F - Trophy Room",
    "216": "Mansion 2F - Library",
    "217": "Mansion 2F - 'Death' Passage",
    "219": "Mansion 2F - Materials Room",
    "21a": "Mansion B1 - Concrete Passage 1",
    "21b": "Mansion B1 - Concrete Passage 2",
    "21c": "Mansion B1 - Kitchen",
    "300": "Courtyard 1F - Main Garden",
    "301": "Courtyard 1F - Water Pool",
    "302": "Courtyard - Falls Area",
    "303": "Heliport",
    "304": "Courtyard 1F - Zigzag Path",
    "305": "Courtyard 1F - Fountain",
    "306": "Courtyard B1 - Underground Statue Room",
    "307": "Courtyard B1 - Entrance Passage",
    "308": "Courtyard B1 - Forked Passage",
    "309": "Courtyard B1 - Generator Room",
    "30a": "Courtyard B1 - Enrico Room",
    "30b": "Courtyard B1 - Boulder Passage 1",
    "30c": "Courtyard B1 - Spider Room",
    "30d": "Courtyard B1 - Straight Passage",
    "30f": "Courtyard B1 - Boulder Passage 2",
    "311": "Courtyard 1F - Muddy Path",
    "312": "Courtyard 1F - Small Headstone Area",
    "313": "Courtyard 1F - Forest Pathway",
    "314": "Courtyard 1F - Cabin",
    "315": "Altar - Jessica's Tomb",
    "316": "Courtyard B2 - Garbage Compactor Room",
    "317": "Courtyard B2 - Winding Underground",
    "318": "Courtyard B2 - Underground Storage Room",
    "319": "Courtyard B2 - Lisa's Room",
    "31a": "Altar - Stairway Passage",
    "400": "Residence 1F - Entry Corridor",
    "401": "Residence 1F - Room 001",
    "402": "Residence 1F - Room 001 Bathroom",
    "403": "Residence 1F - Storeroom",
    "404": "Residence 1F - Rec Room",
    "405": "Residence 1F - Central Corridor",
    "406": "Residence 1F - Room 002",
    "407": "Residence 1F - Room 002 Bathroom",
    "408": "Residence 1F - Gallery",
    "409": "Residence 1F - Medical Room",
    "40a": "Residence 1F - Room 003",
    "40b": "Residence 1F - Room 003 Bathroom",
    "40c": "Residence 1F - Plant 42 Room",
    "40d": "Residence B1 - Aqua Ring Entry",
    "40e": "Residence B1 - Aqua Ring Walkway",
    "40f": "Residence B1 - Guard Room",
    "410": "Residence B2 - Aqua Ring Storage",
    "411": "Residence B2 - Control Room",
    "412": "Residence B2 - Aqua Ring Water Tank",
    "500": "Laboratory B1 - Entrance",
    "501": "Laboratory B1 - Passage to Heliport",
    "502": "Laboratory B2 - Item Box Room",
    "503": "Laboratory B2 - Stairway",
    "504": "Laboratory B2 - Visual Data Room",
    "505": "Laboratory B3 - 'O' Room",
    "506": "Laboratory B3 - Operating Room",
    "507": "Laboratory B3 - Morgue",
    "508": "Laboratory B3 - Pass Code Corridor",
    "509": "Laboratory B3 - X-Ray Room B",
    "50a": "Laboratory B3 - X-Ray Room A",
    "50b": "Laborartory B3 - Cell Entrance",
    "50c": "Laboratory B3 - Elevator Entry",
    "50d": "Heliport Elevator",
    "50e": "Laboratory B3 - Lounge Room",
    "50f": "Laboratory B3 - Power Maze A",
    "510": "Laboratory B3 - Power Maze B",
    "511": "Laboratory B3 - Power Control Room",
    "512": "Laboratory B3 - Cell",
    "513": "Laboratory B4 - Main Laboratory",
    "514": "Laboratory B4 - Main Laboratory Entrance",
    "515": "Laboratory - Elevator to Main Laboratory",
}
# Musiques réunies dans la fiche d'une même pièce : pas deux fois la même, si possible
ENSEMBLE = (('sg00', 'sg23'),
            ('sg00', 'sg54'),
            ('sg08', 'sg44'),
            ('sg0d', 'sg21'),
            ('sg18', 'sg54'),
            ('sg20', 'sg24', 'sg2e', 'sg2f'),
            ('sg22', 'sg28'),
            ('sg29', 'sg2c'),
            ('sg46', 'sg5a'),
            ('sg5b', 'sg5e'))

FICHIER_JEU = "randomizer_musiques.txt"            # lu par la DLL au lancement
ENTETE = "# Resident Evil HD Remaster Randomizer : musiques"
DOSSIER_JEU = Path("nativePC") / "sound" / "bgm" / "wav"
NOM_PERSO = re.compile(r"zr[0-9a-z]{2}")           # nos fichiers dans le dossier du jeu ; 4 lettres, comme ceux du jeu
FREQUENCE, CANAUX = 48000, 6                       # gauche, droite, centre, graves, arrière gauche, arrière droite
NIVEAU, CRETE = -23.0, 0.89                        # comme les musiques du jeu (dB), sans jamais saturer
DUREE_MIN, DUREE_MAX = 5, 15 * 60                  # secondes
PART_PERSO = 0.5                                   # avec celles du jeu : une musique sur deux au moins est au joueur
EXTENSIONS = (".mp3", ".ogg", ".wav", ".flac")


class MauvaisFichier(Exception):
    """raison : illisible, court, long, silence."""


def famille(nom):
    return MUSIQUES[nom][0]


def noms(voulue):
    return [n for n, m in MUSIQUES.items() if m[0] == voulue]


OU_CHOISIR = [n for f in ("musique", "scene") for n in sorted(noms(f), key=lambda n: OU.get(n, "zzz"))]   # par lieu


def lieux(nom):
    """Noms des pièces où passe une musique ; vide pour l'écran de résultats."""
    return [PIECES[p] for p in OU.get(nom, "").split()]


def pieces(nom):
    """« Mansion - Main Hall (106) » : les mêmes pièces, avec leur numéro."""
    return [f"{PIECES[p]} ({p.upper()})" for p in OU.get(nom, "").split()]


def fichier_du_jeu(dossier, nom):
    return Path(dossier) / DOSSIER_JEU / nom / f"{nom}.sngw"


# --------------------------------------------------------------------------------------------------------- tirage
def _melanger(liste, rng):
    """{musique: autre musique}, jamais elle-même."""
    ordre = list(liste)
    rng.shuffle(ordre)
    return dict(zip(ordre, ordre[1:] + ordre[:1]))


def _doublons(choix):
    return sum(len(p) - len(set(p)) for p in ([choix.get(n, n) for n in e] for e in ENSEMBLE))


def tirer(jeu=True, ambiances=False, perso=(), seules=False, rng=None, main=None):
    """{musique du jeu: musique jouée à la place} ; perso : identifiants des musiques du joueur.
    seules : toutes les musiques en boucle deviennent celles du joueur ; sinon elles se mêlent à celles du jeu.
    main : places choisies par le joueur (Bibliotheque.choix), sans hasard."""
    rng = rng or random.Random()
    choix = {}
    if jeu:
        choix.update(_melanger(noms("musique"), rng))
        choix.update(_melanger(noms("scene"), rng))
    if ambiances:
        choix.update(_melanger(noms("ambiance"), rng))
    perso = list(perso)
    if perso:
        places = noms("musique")
        combien = len(places) if seules else min(len(places), max(len(perso), round(len(places) * PART_PERSO)))
        meilleur = None
        for _ in range(200):
            rng.shuffle(places)
            suite = []
            while len(suite) < combien:                       # chacune autant de fois que les autres
                suite += rng.sample(perso, len(perso))
            essai = dict(choix)
            essai.update(zip(places, suite[:combien]))
            n = _doublons(essai)
            if meilleur is None or n < meilleur[0]:
                meilleur = n, essai
            if not n:
                break
        choix = meilleur[1]
    choix.update(main or {})
    return choix


# ---------------------------------------------------------------------------------------- musiques du joueur
def conversion_possible():
    return soundfile is not None


def _longueur_rapide(n):
    """Le plus petit nombre >= n qui n'a que 2, 3 et 5 pour facteurs : calcul bien plus rapide."""
    while True:
        m = n
        for p in (2, 3, 5):
            while m % p == 0:
                m //= p
        if m == 1:
            return n
        n += 1


def _reechantillonner(x, frequence):
    """Une voie, de sa fréquence à celle du jeu, sans rien ajouter dans les aigus (transformée de Fourier)."""
    if frequence == FREQUENCE:
        return x
    d = math.gcd(frequence, FREQUENCE)
    entree, sortie = frequence // d, FREQUENCE // d
    k = _longueur_rapide(-(-len(x) // entree) + 1)
    spectre = np.fft.rfft(x, entree * k)
    y = np.fft.irfft(spectre[:sortie * k // 2 + 1], sortie * k) * (sortie / entree)
    return y[:len(x) * FREQUENCE // frequence].astype(np.float32)


def lire_fichier(source, duree_min, duree_max):
    """Fichier du joueur : tableau (échantillons, 2 voies) à la fréquence du jeu ; MauvaisFichier sinon."""
    try:                                                      # lu nous-mêmes : noms accentués ou japonais sous Windows
        with soundfile.SoundFile(io.BytesIO(Path(source).read_bytes())) as f:
            frequence = f.samplerate
            if f.frames > duree_max * frequence:
                raise MauvaisFichier("long")
            x = f.read(dtype="float32", always_2d=True)
    except (soundfile.SoundFileError, OSError, RuntimeError) as e:
        raise MauvaisFichier("illisible") from e
    if len(x) < duree_min * frequence:
        raise MauvaisFichier("court")
    if not np.isfinite(x).all():
        raise MauvaisFichier("illisible")
    return np.stack([_reechantillonner(x[:, i], frequence) for i in (0, min(1, x.shape[1] - 1))], 1)    # mono : deux fois


def gain(x, niveau, pas):
    """Volume à appliquer : niveau moyen des passages joués (les silences ne comptent pas), sans jamais saturer."""
    blocs = np.array([float(np.mean(x[i:i + pas] ** 2)) for i in range(0, len(x), pas)])
    forts = blocs[blocs > max(blocs.max() * 0.01, 1e-8)]
    if not len(forts):
        raise MauvaisFichier("silence")
    return min(10 ** (niveau / 20) / float(np.sqrt(forts.mean())), CRETE / float(np.abs(x).max()))


def convertir(source, cible):
    """Convertit un fichier du joueur au format du jeu. Renvoie le nombre d'échantillons ; MauvaisFichier sinon."""
    x = lire_fichier(source, DUREE_MIN, DUREE_MAX)
    volume = gain(x, NIVEAU, FREQUENCE // 2)
    cible = Path(cible)
    temporaire = cible.with_suffix(".tmp")
    try:
        with open(temporaire, "wb") as f, soundfile.SoundFile(f, "w", FREQUENCE, CANAUX, format="OGG", subtype="VORBIS") as s:
            for i in range(0, len(x), 4096):                  # par petits blocs : libsndfile plante sur les gros
                bloc = np.zeros((len(x[i:i + 4096]), CANAUX), np.float32)
                bloc[:, :2] = x[i:i + 4096] * volume
                s.write(bloc)
        os.replace(temporaire, cible)
    finally:
        temporaire.unlink(missing_ok=True)
    return len(x)


class Bibliotheque:
    """Musiques du joueur, déjà converties, dans le dossier des préférences. L'original peut être déplacé ou supprimé.
    Les bruitages (sons_jeu.py) en font une à eux : autre extension, autre conversion."""
    extension = ".sngw"
    convertir = staticmethod(convertir)

    @staticmethod
    def se_choisit(nom):
        return nom in OU_CHOISIR

    def __init__(self, dossier):
        self.dossier = Path(dossier)
        self.index = self.dossier / "musiques.json"

    def fichier(self, ident):
        return self.dossier / f"{ident}{self.extension}"

    def liste(self):
        """[{id, nom, echantillons}], dans l'ordre d'ajout."""
        try:
            lues = json.loads(self.index.read_text(encoding="utf-8"))
            return [m for m in lues if self.fichier(m["id"]).is_file()]
        except (OSError, ValueError, KeyError, TypeError):
            return []

    def _ecrire(self, liste):
        temporaire = self.index.with_suffix(".tmp")
        temporaire.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(temporaire, self.index)

    def ajouter(self, source):
        """Convertit et ajoute ; None si elle y est déjà."""
        source = Path(source)
        try:
            ident = hashlib.sha1(source.read_bytes()).hexdigest()[:16]
        except OSError as e:
            raise MauvaisFichier("illisible") from e
        if any(m["id"] == ident for m in self.liste()):
            return None
        self.dossier.mkdir(parents=True, exist_ok=True)
        m = {"id": ident, "nom": source.stem, "echantillons": self.convertir(source, self.fichier(ident))}
        self._ecrire(self.liste() + [m])
        return m

    def ajouter_converti(self, ident, nom, echantillons, donnees):
        """Son d'un pack, déjà au bon format et vérifié (pack_sons.py)."""
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.fichier(ident).write_bytes(donnees)
        self._ecrire([m for m in self.liste() if m["id"] != ident]
                     + [{"id": ident, "nom": nom, "echantillons": echantillons}])

    def choix(self):
        """{musique du jeu: musique du joueur}, choisies une par une ; une musique retirée rend sa place."""
        try:
            lus = json.loads((self.dossier / "choix.json").read_text(encoding="utf-8"))
            connues = {m["id"] for m in self.liste()}
            return {n: i for n, i in lus.items() if self.se_choisit(n) and i in connues}
        except (OSError, ValueError, AttributeError, TypeError):
            return {}

    def choisir(self, noms_, ident=None):
        """Met une musique du joueur à la place de celles du jeu données ; None : celles du jeu reviennent."""
        self.choisir_places(dict.fromkeys(noms_, ident))

    def choisir_places(self, places):
        """{son du jeu: son du joueur, ou None} ; les autres places ne changent pas."""
        choix = {n: i for n, i in {**self.choix(), **places}.items() if i}
        temporaire = self.dossier / "choix.tmp"
        self.dossier.mkdir(parents=True, exist_ok=True)
        temporaire.write_text(json.dumps(choix, indent=1), encoding="utf-8")
        os.replace(temporaire, self.dossier / "choix.json")

    def retirer(self, ident):
        self._ecrire([m for m in self.liste() if m["id"] != ident])
        self.fichier(ident).unlink(missing_ok=True)


# --------------------------------------------------------------------------------------------- dossier du jeu
def _crc_ogg(page):
    """Somme de contrôle d'une page Ogg (champ de la somme à zéro)."""
    c = 0
    for o in page:
        c = (c << 8) & 0xFFFFFFFF ^ _CRC[c >> 24 ^ o]
    return c


def _table_crc():
    table = []
    for i in range(256):
        c = i << 24
        for _ in range(8):
            c = (c << 1) ^ (0x04C11DB7 if c & 0x80000000 else 0)
        table.append(c & 0xFFFFFFFF)
    return table


_CRC = _table_crc()


def etiqueter(donnees, echantillons, boucle):
    """Musique du joueur avec les commentaires de celles du jeu. « Ver=0001 » est obligatoire : sans lui, le jeu ouvre le
    fichier puis le referme (bhd.exe+61452D ; silence en jeu, Jojo, 27/12/2026). Le son lui-même ne change pas.
    Les en-têtes de libvorbis : une page pour le premier, une page pour les commentaires et les tables, puis le son."""
    a = 27 + donnees[26] + sum(donnees[27:27 + donnees[26]])          # fin de la première page
    n = donnees[a + 26]
    tailles = donnees[a + 27:a + 27 + n]
    corps = a + 27 + n
    fin = corps + sum(tailles)
    paquets, taille = [], 0
    for t in tailles:
        taille += t
        if t < 255:
            paquets.append(taille)
            taille = 0
    if donnees[a:a + 4] != b"OggS" or donnees[fin:fin + 4] != b"OggS" or len(paquets) != 2 or taille \
            or donnees[corps:corps + 7] != b"\x03vorbis":
        raise ValueError("en-têtes Ogg inattendus")
    nom = donnees[corps + 7:corps + 11 + struct.unpack_from("<I", donnees, corps + 7)[0]]     # l'encodeur, avec sa longueur
    lignes = [f"LoopStart={0 if boucle else -1}", f"LoopEnd={echantillons if boucle else -1}", "Ver=0001", "Time=20140924232810"]
    if boucle:
        lignes += ["MarkerNum=0001", "M=7F00000000"]
    commentaires = b"\x03vorbis" + nom + struct.pack("<I", len(lignes)) + b"".join(
        struct.pack("<I", len(x)) + x.encode("ascii") for x in lignes) + b"\x01"
    tables = donnees[corps + paquets[0]:fin]
    segments = b"".join(b"\xff" * (len(x) // 255) + bytes([len(x) % 255]) for x in (commentaires, tables))
    if len(segments) > 255:
        raise ValueError("en-têtes Ogg trop longs")
    page = bytearray(donnees[a:a + 22] + bytes(4) + bytes([len(segments)]) + segments + commentaires + tables)
    struct.pack_into("<I", page, 22, _crc_ogg(page))
    return donnees[:a] + bytes(page) + donnees[fin:]


def _nos_dossiers(dossier):
    base = Path(dossier) / DOSSIER_JEU
    return [d for d in base.glob("zr??") if NOM_PERSO.fullmatch(d.name)] if base.is_dir() else []


def retirer(dossier):
    """Musiques d'origine : la liste et nos copies s'en vont, les fichiers du jeu n'ont jamais bougé."""
    (Path(dossier) / FICHIER_JEU).unlink(missing_ok=True)
    for d in _nos_dossiers(dossier):
        (d / f"{d.name}.sngw").unlink(missing_ok=True)
        try:
            d.rmdir()
        except OSError:                                       # un autre fichier dedans : pas à nous
            pass


def installer(dossier, choix, bibliotheque=None):
    """Écrit le tirage pour la DLL et copie les musiques du joueur qui servent. Renvoie (changées, dont celles du joueur)."""
    dossier = Path(dossier)
    base = dossier / DOSSIER_JEU
    if not base.is_dir():
        raise FileNotFoundError(str(base))
    lues = {m["id"]: m for m in bibliotheque.liste()} if bibliotheque else {}
    retirer(dossier)
    lignes, posees = [ENTETE, "# musique remplace taille echantillons canaux frequence debut fin"], {}
    for nom, autre in sorted(choix.items()):
        if autre in MUSIQUES:
            _, *mesures, _ = MUSIQUES[autre]
            code = autre
        else:
            boucle = famille(nom) != "scene"                  # une musique de scène est jouée une fois
            if (autre, boucle) not in posees:
                n = len(posees)
                code = "zr" + "0123456789abcdefghijklmnopqrstuvwxyz"[n // 36] + "0123456789abcdefghijklmnopqrstuvwxyz"[n % 36]
                cible = base / code / f"{code}.sngw"
                cible.parent.mkdir(exist_ok=True)
                n = lues[autre]["echantillons"]
                cible.write_bytes(etiqueter(bibliotheque.fichier(autre).read_bytes(), n, boucle))
                posees[autre, boucle] = code, (cible.stat().st_size, n, CANAUX, FREQUENCE, *((0, n) if boucle else (-1, -1)))
            code, mesures = posees[autre, boucle]
        lignes.append(" ".join([nom, code, *map(str, mesures)]))
    (dossier / FICHIER_JEU).write_text("\r\n".join(lignes) + "\r\n", encoding="ascii", newline="")
    return etat(dossier)


def etat(dossier):
    """(musiques changées, dont celles du joueur) ; None si rien n'est installé."""
    try:
        lignes = (Path(dossier) / FICHIER_JEU).read_text(encoding="ascii", errors="replace").splitlines()
    except OSError:
        return None
    mots = [l.split() for l in lignes if l.strip() and not l.startswith("#")]
    return len(mots), sum(bool(NOM_PERSO.fullmatch(m[1])) for m in mots if len(m) > 1)
