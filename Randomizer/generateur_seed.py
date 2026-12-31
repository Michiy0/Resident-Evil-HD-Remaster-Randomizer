#!/usr/bin/env python3
"""
Générateur de seeds (version 0.2) pour le randomizer Resident Evil HD Remaster (Chris en Facile, Jill en Très facile).

Ce que fait cette version :
  - lit les emplacements relevés dans donnees_randomizer_RE1.xlsx (onglet « Emplacements »),
  - mélange entre eux les objets "libres" (chargeur, herbe verte, ruban encreur, trousse de premiers
    secours, poignard), en échangeant les paires (identifiant, quantité),
  - OPTION --armes-aleatoires : le pistolet entre aussi dans le mélange (Chris ne commence qu'avec son
    couteau, il devra trouver son arme à un emplacement quelconque) ; sans cette option il reste dans le hall,
  - laisse toutes les clés, objets inconnus et objets spéciaux à leur place d'origine,
  - écrit trois fichiers :
        seed_<graine>.json / .lua   (ce que lisent les programmes qui s'accrochent au jeu)
        seed_<graine>_spoiler.txt   (la liste lisible : pièce, objet d'origine, nouvel objet)
    Avec --armes-aleatoires, les noms de fichiers portent le suffixe "_armes".

Pourquoi les clés ne bougent pas : les cinq vieilles clés sont identiques entre elles, les mélanger
entre leurs propres emplacements ne changerait rien, et les déplacer ailleurs demande de savoir quelles
pièces sont accessibles avec quoi (la logique des verrous, pas encore écrite).

Utilisation :
    python generateur_seed.py                          (graine tirée au hasard)
    python generateur_seed.py 12345                    (graine choisie : même graine = même résultat)
    python generateur_seed.py 12345 --armes-aleatoires (le pistolet est aussi mélangé)
    python generateur_seed.py 12345 --fichier mon_fichier.xlsx
    python generateur_seed.py 12345 --installer        (copie aussi la seed dans le dossier du jeu,
                                                        sous le nom randomizer_seed.lua lu par la DLL)
    python generateur_seed.py 12345 --installer --dossier-jeu "D:\\Jeux\\RE HD"
                                                       (si le jeu n'est pas trouvé automatiquement)

Il faut Python 3 et la bibliothèque openpyxl (pip install openpyxl).
"""
import argparse
import json
import os
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))   # textes.py, même avec python -I
from textes import tr, Msg, rendre  # noqa: E402
from noms_objets import nom_officiel  # noqa: E402
import logique_cles  # noqa: E402
import melange_ennemis  # noqa: E402
import melange_portes  # noqa: E402
import logique_portes  # noqa: E402
import acces_tracker  # noqa: E402

FICHIER_PAR_DEFAUT = "donnees_randomizer_RE1.xlsx"

# Objets toujours mélangés sans risque
IDS_LIBRES_DE_BASE = {4, 17, 18, 25, 33, 34, 35, 36, 68, 101, 104, 112, 113, 131, 132}   # 18, 33, 35, 113 : 18/11/2026
# Jill (04/12/2026) : batterie au lithium (121, son objet de défense = grenade aveuglante de Chris) et grenades du
# lance-grenades (16 normales, 19 acides, 20 incendiaires) ; absents des relevés de Chris
IDS_LIBRES_DE_BASE |= {121, 16, 19, 20}
# 25 (munitions de Magnum), 36 (herbe bleue), 104 (trousse : 1 herbe verte) ajoutés le 20/11/2026, relevé terminé.
# 131 / 132 (trousses : verte + bleue, 2 vertes) : pas de fichier i131p / i132p, le jeu leur prête le modèle i104
# (table des objets du jeu, lue par la DLL depuis la v0.9.4.1).
# 4 = pistolet d'autodéfense (une seule balle) : un objet comme le poignard, pas une arme de la liste (joueur, 19/11/2026)
# Armes de base du jeu : mélangées seulement avec l'option --armes-aleatoires.
# (clé du nom dans textes.py, id dans le jeu ou None s'il n'est pas encore relevé, personnage ou None = les deux)
ARMES = [
    ("arme_pistolet", 3, None),
    ("arme_fusil_pompe", 6, None),          # salon (116), x6 : récompense de l'énigme du piège, pas un objet de quête
    ("arme_fusil_assaut", 13, None),        # réservoir de l'Aqua Ring (412), x10 : sans risque (joueur, 19/11/2026)
    ("arme_lance_grenades", 7, "Jill"),     # salle des armes (212), x6 (relevé de Nefer, 03/12/2026)
    # Magnum : une seule case pour les deux personnages. Chris a le revolver Magnum (11, en 312, x6 : ajouté le
    # 21/11/2026), Jill le .44 Magnum de Barry (15, à relever). Test du joueur (21/11/2026) : Chris peut équiper le
    # Magnum de Barry, identique à son revolver ; le mélange ne crée pas d'objet, il n'y a donc qu'un Magnum par partie.
    # Le lance-grenades, lui, ne s'équipe PAS avec Chris (même test) : il reste « Jill uniquement ».
    # Pas de lance-roquettes de fin de jeu (id 10, héliport 303) : test du 21/11/2026, donné tôt il ne blesse que le
    # Tyran final ; et sans lui à l'héliport la fin devient impossible. Il ne doit jamais être déplacé.
    ("arme_magnum", 11, None),
    # couteau de la salle de l'araignée (30C, joueur, 28/11/2026) : case à part ; placé par la logique (il faut un
    # couteau pour couper la toile de la porte vers 30D) ; jamais donné comme arme de départ
    ("arme_couteau_araignee", 66, None),
]
IDS_ARMES = {i for _, i, _ in ARMES if i is not None}
# Armes bonus (option « Fun ») : ids confirmés par une seed de test le 19/11/2026 (munitions illimitées gérées par
# le jeu). Pas de modèle au sol (i005p / i014p n'existent pas) : la DLL les remplace seulement au ramassage.
# (clé du nom dans textes.py, id, quantité) : Samurai Edge, lance-roquettes illimité
ARMES_BONUS = [("arme_bonus_samurai", 5, 15), ("arme_bonus_roquettes", 14, 4)]
IDS_ARMES_BONUS = {i for _, i, _ in ARMES_BONUS}
# Ennemis aléatoires (melange_ennemis.py) : familles que le joueur choisit de mélanger (Jojo, 18/12/2026). Types du jeu (table
# en 0xC2F17C, onglet « Types d'ennemis » du tableur). Les boss ne sont jamais mélangés ; Tyrant phase 1 (0x31) vérifié
# comme ennemi ordinaire le 17/12/2026 (meurt aux armes normales).
ENNEMIS_CHOIX = [("ennemi_zombies", "zombies", (0x14, 0x15, 0x16, 0x20)),
                 ("ennemi_crimson", "crimson", ()), ("ennemi_ancien", "ancien", (0x22,)),
                 ("ennemi_chiens", "chiens", (0x09,)),
                 ("ennemi_corbeaux", "corbeaux", (0x0A,)), ("ennemi_hunters", "hunters", (0x0F,)),
                 ("ennemi_chimeres", "chimeres", (0x10,)), ("ennemi_araignees", "araignees", (0x18,)),
                 ("ennemi_requins", "requins", (0x1B, 0x1C)), ("ennemi_tyrant", "tyrant", (0x31,)),
                 ("ennemi_serpents", "serpents", (0x0B,)), ("ennemi_abeilles", "abeilles", (0x0C,)),
                 ("ennemi_lisa", "lisa", (0x13,))]

# Emplacements « dans un mécanisme » : le jeu y place l'objet à un point caché dans le décor, seul le modèle d'origine
# dépasse. Le nouvel objet visible par terre est remonté de y (cm). (pièce, id d'origine) -> y. Réglé en jeu :
#   50F, capsule de carburant (111) dans sa machine : 45 (test du 20/11/2026 : 0 et 30 cachés, 100 en l'air).
#   21B (Mansion B1 - Concrete Passage 2), chargeur (17) par terre dans les débris : une clé y est invisible (Nico,
#   23/12/2026). 5 : choisie par Jojo en jeu (essai de 5 à 45).
#   20D (Mansion 2F - Pillar Room), les deux herbes vertes : une manivelle y était invisible (Nico, 23/12/2026) ; à 5, le
#   joyau jaune restait enfoncé dans le tapis (Nefer, 27/12/2026) : 10, pas encore vue en jeu.
#   208 (Mansion 2F - Deer Room), herbe rouge (et verte, difficultés faciles) dans le coin sombre : clé invisible (Nico).
#   403 (Residence 1F - Storeroom), ruban encreur (68) sur l'étagère : vieille clé invisible (Nico, 23/12/2026).
#   15 : choisie par Jojo en jeu (25 et plus : en l'air).
#   318 (Courtyard B2 - Underground Storage Room), chargeur et munitions au fond d'une caisse : joyau à peine visible,
#   poignard invisible (Nico, 28/12/2026). 10 : pas encore vue en jeu.
DECALAGES = {("50F", 111): 45, ("21B", 17): 5, ("20D", 34): 10,
             ("208", 35): 5, ("208", 34): 5, ("403", 68): 15,
             ("318", 17): 10, ("318", 25): 10}

MOTIF_EMPREINTE = re.compile(r"brut \+0x10\.\.\+0x2C = ((?:[0-9A-Fa-f]{8}\s*){8})")


# Difficulté -> valeur dans le jeu ([partie]+0x24, relevé le 22/11/2026). Dans le jeu : nouvelle partie « I. Old school »
# = Normal, « II. Gamer » = Facile (nos relevés), « III. Casual » = Débutant ; « Une fois de plus » : Débutant, Facile,
# Normal, Expert ; le mode Survie (Real Survival) vaut 2 comme Expert.
DIFFICULTE_JEU = {"Facile": 0, "Normal": 1, "Difficile": 2, "Très facile": 3, "Real Survival": 2}


# Difficultés provisoires (Chris Normal, 06/12/2026 : relevé Facile + table de Benn) : les emplacements « provisoire
# non confirmé » (objet ordinaire hors des données de Benn, peut-être un bonus du Facile) ne reçoivent jamais d'objet
# important (voir emplacement_risque). Rempli par lire_emplacements : (pièce, 1re valeur de l'empreinte).
ZONES_NON_SURES = set()


# Supports où le joueur REPOSE un objet clé : une fois l'objet posé, le jeu le traite comme un objet à ramasser, mais
# ce n'est pas un emplacement d'origine. Jamais mélangés, quels que soient le personnage, la difficulté et le tableur
# (bug de Nefer, Jill, 10/12/2026 : l'objet en métal et pierre reposé en 11A devenait une herbe verte, chemin de la
# résidence et du labo bloqué). (pièce, id de l'objet)
SUPPORTS_REPOSE = {("11a", 53)}


def lire_emplacements(chemin, personnage="Chris", difficulte="Facile"):
    wb = load_workbook(chemin, data_only=True)
    ZONES_NON_SURES.clear()
    # Noms des pièces lus directement dans l'onglet « Pièces » : la colonne « Pièce » d'Emplacements est
    # une formule, dont le résultat peut manquer si le fichier a été enregistré par un autre programme.
    noms_pieces = {}
    if "Pièces" in wb.sheetnames:
        for ident, _, _, nom, *_ in wb["Pièces"].iter_rows(min_row=2, values_only=True):
            if ident is not None and nom:
                noms_pieces[str(ident).lower()] = nom
    ws = wb["Emplacements"]
    emplacements, ignores, zones_vues = [], [], set()
    for ligne in ws.iter_rows(min_row=2, values_only=True):
        (_, piece, nom_piece, desc, ident, nom_obj, qte, chemin_ramassage,
         verrou, statut, empreinte, remarque, perso, diff) = (list(ligne) + [None] * 14)[:14]
        if ident is None or not piece:
            continue
        # seulement les relevés du scénario demandé (colonne vide = Chris / Facile, les premiers relevés)
        if (str(perso or "Chris"), str(diff or "Facile")) != (personnage, difficulte):
            continue
        m = MOTIF_EMPREINTE.search(empreinte or "")
        fiche = {
            "piece": str(piece).lower(),
            "nom_piece": nom_piece or noms_pieces.get(str(piece).lower(), ""),
            "description": desc or "",
            "id": int(ident),
            "quantite": int(qte) if qte is not None else 0,
            "chemin": chemin_ramassage or "",
            "empreinte": m.group(1).split() if m else None,
        }
        # même zone + même objet d'origine = doublon. Plusieurs objets d'origine DIFFÉRENTS dans une zone (les 3 symboles
        # de la tombe de droite, 312) : la DLL les distingue par l'objet d'origine (12/12/2026, voulu par Jojo)
        zone = (fiche["piece"], tuple(fiche["empreinte"] or ()), fiche["id"])
        if statut and "non confirmé" in str(statut) and fiche["empreinte"]:
            ZONES_NON_SURES.add((fiche["piece"], str(fiche["empreinte"][0]).upper()))
        # « événement (énigme) » : objet qui apparaît après une énigme puis se ramasse comme un objet posé (lance-flammes
        # cassé du compacteur, disque MO de la statue du tigre) ; la logique sait ce qu'il faut pour l'obtenir.
        # « événement (boss) » : pareil, lâché par un boss (dernier livre vol. 2 du serpent, 216 ; 07/12/2026) ; la DLL
        # le voit passer à sa création comme un objet posé (journal de Nefer : « Placement non reconnu piece=216 id=92 »)
        if (fiche["piece"], fiche["id"]) in SUPPORTS_REPOSE:
            ignores.append((fiche, "support où le joueur repose un objet clé (pas un emplacement d'origine)"))
        elif fiche["chemin"] not in ("posé", "événement (énigme)", "événement (boss)") or not fiche["empreinte"]:
            ignores.append((fiche, "pas de valeurs fixes complètes ou pas un objet posé"))
        elif zone in zones_vues:
            ignores.append((fiche, "zone partagée avec le même objet de la pièce (doublon)"))
        elif qte is None:
            # sans quantité, on placerait par exemple un chargeur vide ailleurs : on laisse l'objet en place
            fiche["description"] = (fiche["description"] or "") + " (quantité inconnue)"
            ignores.append((fiche, "quantité inconnue"))
        else:
            zones_vues.add(zone)
            emplacements.append(fiche)
    return emplacements, ignores


# Malle de départ (option « Malle de départ aléatoire », 21/11/2026) : ses objets deviennent des emplacements comme
# les autres. Pièce « malle », empreinte = numéro de case. La DLL (v0.9.5+) remplace la malle au début d'une nouvelle
# partie (lignes « malle = case, ancien, id, qte »), seulement si elle contient encore exactement son contenu d'origine.
PIECE_MALLE = "malle"
# Clé du placard (salle des costumes) : le jeu la met en tête de malle seulement dans une partie « Une fois de plus ».
# Option « Clé du placard dès le départ » : ajoutée dans la première case vide de la malle d'une nouvelle partie.
ID_CLE_PLACARD = 62
# Inventaire de départ (option « Couteau de départ aléatoire », v0.9.6) : le couteau de Chris (id 2, case 1) devient
# un emplacement comme les autres et le couteau part dans le mélange. Pièce « inventaire », empreinte = case.
PIECE_INVENTAIRE = "inventaire"
ID_COUTEAU = 2
# Jill (relevé de Nefer, TestMalle, 04/12/2026) : case 1 pistolet (3) x15, case 2 couteau (1), cases 3 à 8 vides,
# case 10 (cachée) = arme équipée (le pistolet) ; malle de départ identique à celle de Chris. Elle commence dans la
# salle à manger (105).
ID_COUTEAU_JILL = 1
ID_PISTOLET_JILL, QTE_PISTOLET_JILL = 3, 15
CASE_COUTEAU = {"Chris": 0, "Jill": 1}


def id_couteau(personnage):
    return ID_COUTEAU_JILL if personnage == "Jill" else ID_COUTEAU


# « Une fois de plus » avec Jill (relevé de Nefer, 05/12/2026, sans armes infinies débloquées) : comme Chris, clé du
# placard en case 1 de la malle, contenu de départ décalé d'une case ; inventaire inchangé.
OPTIONS_CHRIS_SEULEMENT = ()
PIECES_SPECIALES = (PIECE_MALLE, PIECE_INVENTAIRE)


# Objets « examinés » (donnés sans objet posé, DLL v0.9.3+ : point d'arrêt bhd.exe+151284) qu'on peut mélanger :
# (pièce, id, quantité). L'emplacement reçoit un autre objet (ligne « examen » de la seed), l'objet va ailleurs.
EXAMENS_SPECIAUX = [("105", 69, 1),         # emblème au-dessus de la cheminée de la salle à manger
                    # aquarium (20A, joueur, 27/11/2026) : l'hameçon seulement. Le leurre sans hameçon (116) et le
                    # spécimen d'abeille (115) sont sur les tableaux de l'énigme : remplacés, l'emplacement du leurre
                    # restait occupé (objet impossible à prendre) et on ne pouvait plus y poser le spécimen ni valider
                    # l'énigme (test du 27/11/2026, seed 271127). Ils restent à leur place.
                    ("20a", 117, 1),
                    # salle des trophées (215, joueur, 28/11/2026) : joyau rouge (72) et joyau jaune (74)
                    ("215", 72, 1), ("215", 74, 1)]
# Objets posés qu'on prend par une petite scène (« objet examiné » dans le journal) : le modèle posé est bien remplacé,
# mais la scène donne l'objet d'origine (test du 27/11/2026, seed 261126 : grenade posée à la machine du labyrinthe
# électrique A, capsule vide reçue). La ligne « examen » donne le même objet que l'emplacement posé. (pièce, id)
EXAMENS_LIES = [("50f", 111),                # capsule de carburant dans la machine du labyrinthe électrique A
                ("30a", 61),                 # manivelle hexagonale de la salle d'Enrico (test du 27/11/2026)
                # lance-grenades de Jill (212, journal de Nefer du 07/12/2026, seed 658302) : modèle remplacé au sol,
                # mais pris par une petite scène qui donnait le lance-grenades d'origine (« Objet examine id=7 »)
                ("212", 7)]
# Modèles décoratifs à ne jamais remplacer : ils montrent l'objet une fois installé (test du 27/11/2026 : l'unité de
# fusibles posée dans la machine du passage vers l'héliport avait le modèle des munitions de fusil de la seed).
# Symboles de la tombe de droite (312), reposés sur la tombe de gauche DANS LA MÊME PIÈCE : la tombe de gauche les
# montre en modèles décoratifs ; en Archipelago, la lune posée devenait le logo (Nefer, 13/12/2026)
DECORS_EXCLUS = {("501", 97), ("50f", 111), ("50f", 31), ("312", 59), ("312", 58), ("312", 56)}                # capsule de carburant dans la machine du labyrinthe électrique A


# Lance-flammes de Chris (option « Pour les fous », 05/12/2026, à tester en jeu) : arme ET clé (accroché au panneau du
# couloir droit, 30D -> 30F ; il y reste). Nefer : le ramasser dans le passage du rocher (30B) referme la porte derrière
# Chris, qui ne peut ressortir que par ce panneau. Mélangé, un autre objet est en 30B (le piège se déclenche sans doute
# pareil) : la logique le place ailleurs, atteignable sans l'objet de 30B (condition (30b, 12) -> 12) ; le joueur doit
# l'avoir sur lui avant de ramasser l'objet de 30B (avertissement dans l'appli).
ID_LANCE_FLAMMES = 12
PIECE_LANCE_FLAMMES = "30b"


# Emblème doré (option « Pour les fous », 28/11/2026, à tester en jeu) : dans la cachette du bar (10F), on prend
# l'emblème doré et on doit y poser l'emblème (69) pour ressortir. Mélangé, on reçoit l'objet de la seed à la place ;
# sans l'emblème sur soi, on reste enfermé (d'où l'option). Sinon : donné comme dans le jeu (logique_cles.DONS).
EXAMEN_EMBLEME_DORE = ("10f", 70, 1)


# Jill (relevé de Nefer, 03/12/2026) : mêmes objets examinés que Chris (105 emblème, 20A hameçon, 215 joyaux, 10F
# emblème doré), mêmes objets mobiles (collier 203, symboles 312).
def emplacements_examens(personnage, embleme_dore=False):
    return [{"piece": piece, "nom_piece": "", "description": "Objet examiné", "id": ident, "quantite": qte,
             "chemin": "examen", "empreinte": [f"examen{ident}"], "examen": True}
            for piece, ident, qte in EXAMENS_SPECIAUX + ([EXAMEN_EMBLEME_DORE] if embleme_dore else [])]


# Objets « mobiles » : leur position change (le collier du balcon suit un corps), la DLL (v0.9.8+) les repère par
# leur identifiant d'objet ([objet+0x30] >> 16, relevé 0xD7 deux fois pour le collier). (pièce, identifiant, id, qté)
MOBILES = [("203", 0xD7, 24, 1),
           # symboles de la tombe de droite (312) : même position, identifiants différents (relevés du 19/11/2026)
           ("312", 0x6F, 59, 1), ("312", 0x6E, 56, 1), ("312", 0x70, 58, 1)]


def emplacements_mobiles(personnage):
    return [{"piece": piece, "nom_piece": "", "description": "Objet mobile", "id": ident, "quantite": qte,
             "chemin": "mobile", "empreinte": [f"obj{obj:X}"], "mobile": obj}
            for piece, obj, ident, qte in MOBILES]


def emplacement_couteau(personnage):
    case = CASE_COUTEAU.get(personnage, 0)
    return [{"piece": PIECE_INVENTAIRE, "case": case, "nom_piece": "", "description": "Couteau de départ (inventaire)",
             "id": id_couteau(personnage), "quantite": 1, "chemin": "inventaire", "empreinte": [f"inv{case}"]}]


def lire_malle(chemin, personnage="Chris", difficulte="Facile"):
    """Contenu de départ de la malle (onglet « Coffre de départ »), dans l'ordre des cases."""
    wb = load_workbook(chemin, data_only=True)
    if "Coffre de départ" not in wb.sheetnames:
        return []
    cases = []
    for perso, diff, ident, _, qte, *_ in wb["Coffre de départ"].iter_rows(min_row=2, values_only=True):
        if ident is None or (str(perso or ""), str(diff or "")) != (personnage, difficulte):
            continue
        n = len(cases)
        cases.append({"piece": PIECE_MALLE, "case": n, "nom_piece": "", "description": f"Malle de départ, case {n + 1}",
                      "id": int(ident), "quantite": int(qte or 0), "chemin": "malle", "empreinte": [f"case{n}"]})
    return cases


def generer(emplacements, graine, ids_libres):
    rng = random.Random(graine)
    libres = [e for e in emplacements if e["id"] in ids_libres]
    contenus = [(e["id"], e["quantite"]) for e in libres]
    rng.shuffle(contenus)
    resultat = []
    for e, (nouvel_id, nouvelle_qte) in zip(libres, contenus):
        resultat.append({
            "piece": e["piece"],
            "empreinte": e["empreinte"],
            "ancien": {"id": e["id"], "quantite": e["quantite"]},
            "nouveau": {"id": nouvel_id, "quantite": nouvelle_qte},
            "description": e["description"],
            "nom_piece": e["nom_piece"],
        })
        if "case" in e:
            resultat[-1]["case"] = e["case"]
        if e.get("examen"):
            resultat[-1]["examen"] = True
        if e.get("mobile"):
            resultat[-1]["mobile"] = e["mobile"]
    return resultat


# Emplacement « de départ » : le pistolet du hall (106), atteint dans les premières minutes.
# Pistolet d'autodéfense : une vraie arme (à équiper, une seule balle), mélangée comme un objet ordinaire ; arme de
# départ possible avec l'option « Pour les fous »
ID_AUTODEFENSE = 4
PIECE_DEPART, ID_DEPART = "106", 3


def autodefense_hors_depart(resultat, graine):
    """Option « Pistolet d'autodéfense au départ possible » (Jojo, 12/12/2026) : il compte alors comme une arme de
    départ. Il ne doit donc arriver dans l'inventaire de départ QUE par le tirage de l'arme garantie : s'il est tombé
    à la place du couteau, il est échangé avec un objet ordinaire d'ailleurs (Nefer avait eu l'autodéfense à la place
    du couteau ET le Magnum en arme de départ). La malle de départ reste permise (Jojo : « complètement aléatoire »,
    dans la malle ou sur le terrain s'il n'est pas tiré). Renvoie le nombre d'échanges."""
    # seulement à la place du COUTEAU : avec Jill, l'arme garantie est elle aussi une ligne de l'inventaire (pistolet
    # de départ remplacé) ; si le tirage donnait l'autodéfense, elle était retirée et remplacée par un objet ordinaire
    # (Nefer, 19/12/2026, seed 903303 : poignard en case 1, plus d'arme au départ)
    a_sortir = [r for r in resultat if r["piece"] == PIECE_INVENTAIRE and r["nouveau"]["id"] == ID_AUTODEFENSE
                and r["ancien"]["id"] in (ID_COUTEAU, ID_COUTEAU_JILL)]
    if not a_sortir:
        return 0
    rng = random.Random(graine ^ 0xA07D)
    places = sorted((r for r in resultat if r["piece"] not in PIECES_SPECIALES
                     and r["nouveau"]["id"] in IDS_LIBRES_DE_BASE - {ID_AUTODEFENSE}
                     and not (r["piece"].lower() == PIECE_DEPART and r["ancien"]["id"] == ID_DEPART)),
                    key=lambda r: (r["piece"], r["empreinte"]))
    for r in a_sortir:
        if not places:
            break
        autre = places.pop(rng.randrange(len(places)))
        r["nouveau"], autre["nouveau"] = autre["nouveau"], r["nouveau"]
    return len(a_sortir)


def defense_hors_inventaire(resultat, graine):
    """Objets de défense (poignard, grenade aveuglante, impulsion électrique, batterie) jamais dans l'inventaire de
    départ : ils y sont inutilisables (Jojo, 19/12/2026 : poignard de Nefer à la place du couteau ; « couteau
    aléatoire » pouvait y mettre n'importe quel objet ordinaire, environ une seed sur dix). Chacun est échangé avec un
    objet ordinaire d'ailleurs (ni objet de défense, ni autodéfense, ni l'emplacement de départ du hall). La malle de
    départ reste permise : la DLL y range ces objets dans l'Arsenal tactique (defense_hors_malle). Renvoie le nombre
    d'échanges."""
    a_sortir = [r for r in resultat if r["piece"] == PIECE_INVENTAIRE and r["nouveau"]["id"] in IDS_DEFENSE]
    if not a_sortir:
        return 0
    rng = random.Random(graine ^ 0xDEF5)
    places = sorted((r for r in resultat if r["piece"] not in PIECES_SPECIALES
                     and r["nouveau"]["id"] in IDS_LIBRES_DE_BASE - IDS_DEFENSE - {ID_AUTODEFENSE}
                     and not (r["piece"].lower() == PIECE_DEPART and r["ancien"]["id"] == ID_DEPART)),
                    key=lambda r: (r["piece"], r["empreinte"]))
    for r in a_sortir:
        if not places:
            break
        autre = places.pop(rng.randrange(len(places)))
        r["nouveau"], autre["nouveau"] = autre["nouveau"], r["nouveau"]
    return len(a_sortir)


def garantir_arme_depart(resultat, graine, ids_armes):
    """Option « arme garantie au départ » (v0.9.6, choix du joueur le 21/11/2026) : une des armes mélangées, tirée
    au sort selon la graine (toutes ont la même chance, Magnum compris), est DONNÉE dans l'inventaire au début d'une
    nouvelle partie, avec ses munitions de base (celles de son emplacement d'origine). L'emplacement où le mélange
    l'avait placée reçoit à la place un objet de base tiré au sort (n'importe lequel des objets ordinaires du jeu,
    avec sa quantité habituelle ; choix du joueur, 21/11/2026). Le pistolet d'autodéfense n'est pas une arme de la
    liste : c'est un objet (IDS_LIBRES_DE_BASE). Renvoie {"id", "quantite"} de l'arme donnée, ou None."""
    armes = [r for r in resultat if r["nouveau"]["id"] in ids_armes]
    if not armes:
        return None
    choix = random.Random(graine ^ 0x5EED).choice(
        sorted(armes, key=lambda r: (r["piece"], r.get("case", 0), r["nouveau"]["id"])))
    arme = dict(choix["nouveau"])
    # objet de base tiré parmi ceux du mélange (sans les armes), avec leur quantité dans le jeu, AU PRORATA de leur
    # fréquence dans le jeu : herbes et munitions souvent, objets rares rarement (et les 4 sortes de trousses ne
    # comptent pas 4 fois)
    modeles = sorted((r["ancien"]["id"], r["ancien"]["quantite"]) for r in resultat
                     if r["ancien"]["id"] in IDS_LIBRES_DE_BASE)
    if modeles:
        oid, oqte = random.Random(graine ^ 0xBA5E).choice(modeles)
        choix["nouveau"] = {"id": oid, "quantite": oqte}
    else:
        choix["nouveau"] = {"id": 17, "quantite": 15}
    return arme


def remplacer_pistolet_jill(resultat, graine, ids_armes):
    """Arme garantie avec Jill (Jojo, 05/12/2026) : pas une arme en plus, le pistolet de départ (case 1) est remplacé
    par une des armes mélangées, tirée au sort comme pour Chris ; le pistolet x15 prend sa place dans le monde. La DLL
    met l'arme en case 1 et passe Jill à mains nues (le pistolet était en main). Le pistolet lui-même fait partie du
    tirage s'il est coché (même chance que les autres) : s'il sort, rien ne change. Renvoie l'arme, ou None."""
    armes = sorted((r for r in resultat if r["nouveau"]["id"] in ids_armes - {ID_PISTOLET_JILL}
                    and r["piece"] not in PIECES_SPECIALES),
                   key=lambda r: (r["piece"], r.get("case", 0), r["nouveau"]["id"]))
    if ID_PISTOLET_JILL in ids_armes:
        armes.append(None)                   # None : le pistolet tiré au sort, Jill le garde
    if not armes:
        return None
    choix = random.Random(graine ^ 0x5EED).choice(armes)
    if choix is None:
        return {"id": ID_PISTOLET_JILL, "quantite": QTE_PISTOLET_JILL}
    arme = dict(choix["nouveau"])
    choix["nouveau"] = {"id": ID_PISTOLET_JILL, "quantite": QTE_PISTOLET_JILL}
    resultat.append({"piece": PIECE_INVENTAIRE, "case": 0, "empreinte": ["inv0"],
                     "ancien": {"id": ID_PISTOLET_JILL, "quantite": QTE_PISTOLET_JILL}, "nouveau": arme,
                     "description": "Pistolet de départ (inventaire)", "nom_piece": ""})
    return arme


def placer_armes_bonus(resultat, graine, ids_bonus=None):
    """Option « Armes bonus » (Fun) : chaque arme bonus choisie (Samurai Edge, lance-roquettes illimité) remplace un
    objet ordinaire choisi selon la graine (jamais une arme, ni l'emplacement de départ du hall). ids_bonus : ids
    à placer (None = toutes). Chaque arme garde sa place, qu'on coche l'autre ou non. Renvoie les pièces."""
    # jamais dans l'inventaire ni la malle de départ (Nefer, 05/12/2026 : couteau de départ remplacé par le lance-
    # roquettes infini) : une arme bonus se trouve en jouant
    candidats = [r for r in resultat if r["nouveau"]["id"] not in IDS_ARMES and r["piece"] not in PIECES_SPECIALES
                 # jamais perdus : clés, objets d'énigme, gourde et fusées (placées par la logique)
                 and r["nouveau"]["id"] not in (logique_cles.IDS_CLES | logique_cles.IDS_ENIGMES
                                                | {ID_GOURDE, logique_cles.ID_FUSEES} | set(logique_cles.IDS_COUTEAUX))
                 and not (r["piece"].lower() == PIECE_DEPART and r["ancien"]["id"] == ID_DEPART)]
    candidats.sort(key=lambda r: (r["piece"], r["empreinte"]))
    choix = random.Random(graine ^ 0xB0B05).sample(candidats, min(len(ARMES_BONUS), len(candidats)))
    places = []
    for r, (_, ident, qte) in zip(choix, ARMES_BONUS):
        if ids_bonus is None or ident in ids_bonus:
            r["nouveau"] = {"id": ident, "quantite": qte}
            places.append(r["piece"])
    return places


# Serre (10C) : si on ouvre le mauvais tuyau (le vert au lieu du rouge), les plantes meurent, et les objets mélangés à
# la place des plantes (les 5 herbes vertes d'origine) peuvent être détruits ; le masque (126, jamais mélangé) ne
# risque rien (découvert en partie test, 22/11/2026). Par défaut, aucun objet important n'y est placé : armes, armes bonus (et plus tard les clés).
# Option « Pour les fous » serre_dangereuse : on laisse le hasard faire.
PIECE_SERRE = "10c"
IDS_SANS_RISQUE_SERRE = {126}


# Emplacements où l'objet peut ne jamais être obtenu (joueur, 26/11/2026) : le fusil d'assaut du bassin de l'Aqua
# Ring (412) dépend d'une quête déclenchée par des déplacements précis. Toujours protégés (pas d'option) : seul un
# objet ordinaire y va, jamais une arme, une clé ou un objet d'énigme.
# 408 / 100 : objet sur le cadavre de la galerie de la résidence (insecticide d'origine). Une fois les abeilles tuées,
# le jeu ne le crée plus (test du 28/11/2026, Nefer et Jojo) : s'il n'a pas été ramassé avant, il est perdu.
# 210 / 13 : fusil d'assaut de Jill au grenier (10/12/2026) : Nefer a eu une partie Jill où le premier serpent
# n'apparaît jamais (musique du combat seule, une autre cinématique l'a fait disparaître) ; l'arrivée de l'objet du
# grenier n'est donc pas garantie (la note du 04/12 « sans risque » était fausse).
EMPLACEMENTS_RISQUES = {("412", 13), ("408", 100), ("210", 13)}

# Chien du balcon (203, collier d'origine, appelé avec le sifflet) : une fois la Plante 42 tuée, les ennemis du manoir
# sont remplacés par des Hunters et le chien ne vient plus (Nefer, 28/11/2026 ; piège déjà noté par Benn). Il peut
# quand même porter un objet important : la seed le note en « secours » et la DLL (v0.9.8.4+) le met dans la malle si
# on ramasse l'objet de la salle de la Plante 42 (40C) sans avoir eu celui du chien. Version simple : un double est
# possible si le jeu a été relancé entre les deux (la DLL ne se souvient pas du chien).
PIECE_CHIEN, ID_CHIEN, PIECE_PLANTE_42 = "203", 24, "40c"


# Objets qui n'apparaissent que plus tard (pièces qui « se remplissent ») et qui ne peuvent recevoir que des objets
# ordinaires : repérés par leur zone (1re valeur de l'empreinte). Vide depuis le 12/12/2026 (voir ZONES_118_APRES).
ZONES_TARDIVES = set()
# Réserve de l'aile est (118) : 5 objets ajoutés plus tard. Déclencheur trouvé dans le code du jeu (12/12/2026) et
# confirmé par Nefer dans une partie sans randomizer : l'objet de la dalle du passage de la Mort (217) pris (échange
# avec la fausse clé). Pièce logique « 118+ » (logique_cles.PIECES_APRES / CONDITIONS_APRES) : tous les objets permis
# (Jojo), la logique n'y met jamais ce qu'il faut pour les faire apparaître (collier, fausse clé, clés d'avant…).
# Avant : protégés (Nefer, 29/11 : jamais apparus, la dalle n'avait pas été prise).
ZONES_118_APRES = {("118", "C257817D"), ("118", "C2C5F18F"), ("118", "C2C6F4FB"), ("118", "C22EA89F"),
                   ("118", "C23763B2")}
# Abri de jardin (11B) : 4 objets laissés par Wesker après la Plante 42 (relevé du 19/11 ; ceux de départ, relevé du
# 17/11 : spray, munitions de fusil, grenade). Wesker ne meurt qu'à la fin (Jojo) : pas protégés, mais pour la logique
# ils sont dans la pièce « 11b+ » (logique_cles.PIECES_APRES : salle de la Plante 42 atteinte).
ZONES_APRES = {("11b", "C257BBFA"), ("11b", "C3372AA6"), ("11b", "C300B57A"), ("11b", "C24C8103")} | ZONES_118_APRES
# Cimetière (10B) : objet posé dans la crypte, à côté du Crimson Head Elder (Jojo, partie AP du 31/12/2026, bloqué) :
# derrière la porte de la flèche dorée, et seulement une fois les quatre masques posés. L'autre munition de fusil de la
# pièce (C4967F2D) est dehors, libre. Pièce logique « 10b+ ».
ZONES_APRES |= {("10b", "422B3130")}


def piece_pour_logique(e):
    p = e["piece"].lower()
    return p + "+" if (p, str(e["empreinte"][0]).upper()) in ZONES_APRES else p


def emplacement_risque(piece, ancien, serre_dangereuse=False, empreinte=None):
    if (piece.lower(), ancien) in EMPLACEMENTS_RISQUES:
        return True
    if empreinte and (piece.lower(), str(empreinte[0]).upper()) in ZONES_TARDIVES | ZONES_NON_SURES:
        return True
    return not serre_dangereuse and piece.lower() == PIECE_SERRE and ancien not in IDS_SANS_RISQUE_SERRE


def proteger_serre(resultat, graine, importants, serre_dangereuse=False):
    """Échange chaque objet important tombé sur un emplacement risqué (plantes de la serre, sauf option « Pour les
    fous », et EMPLACEMENTS_RISQUES) avec un objet ordinaire d'ailleurs (tiré au sort selon la graine). Renvoie le
    nombre d'échanges."""
    def en_serre(r):
        return emplacement_risque(r["piece"], r["ancien"]["id"], serre_dangereuse, r.get("empreinte"))
    a_deplacer = [r for r in resultat if en_serre(r) and r["nouveau"]["id"] in importants]
    if not a_deplacer:
        return 0
    rng = random.Random(graine ^ 0x5E44E)
    places = sorted((r for r in resultat if not en_serre(r) and r["piece"] not in PIECES_SPECIALES
                     and r["nouveau"]["id"] not in importants
                     and not (r["piece"].lower() == PIECE_DEPART and r["ancien"]["id"] == ID_DEPART)),
                    key=lambda r: (r["piece"], r["empreinte"]))
    for r in sorted(a_deplacer, key=lambda r: (r["piece"], r["empreinte"])):
        if not places:
            break
        autre = places.pop(rng.randrange(len(places)))
        r["nouveau"], autre["nouveau"] = autre["nouveau"], r["nouveau"]
    return len(a_deplacer)


# Gourde (joueur, 26/11/2026) : catégorie à part. Vide au ramassage (quantité 0), 2 charges de kérosène une fois
# remplie. Mélangée, elle est placée par la logique à un endroit toujours atteignable ; option pour la recevoir pleine.
ID_GOURDE, GOURDE_PLEINE = 27, 2


def remplir_gourde(resultat, emplacements):
    """La gourde (où qu'elle soit) est donnée pleine. Si elle n'est pas mélangée, son emplacement d'origine est ajouté
    au résultat (gourde -> gourde pleine)."""
    trouvee = False
    for r in resultat:
        if r["nouveau"]["id"] == ID_GOURDE:
            r["nouveau"] = {"id": ID_GOURDE, "quantite": GOURDE_PLEINE}
            trouvee = True
    if not trouvee:
        for e in emplacements:
            if e["id"] == ID_GOURDE:
                resultat.append({"piece": e["piece"], "empreinte": e["empreinte"],
                                 "ancien": {"id": e["id"], "quantite": e["quantite"]},
                                 "nouveau": {"id": ID_GOURDE, "quantite": GOURDE_PLEINE},
                                 "description": e["description"], "nom_piece": e["nom_piece"]})
                break


# Capsule de carburant (joueur, 26/11/2026 ; ids d'après le trainer de Benn) : vide 111, pleine 31. Option « Fun » :
# elle est déjà pleine quand on la ramasse (comme l'option de Benn) : courir, être attaqué ou tirer la fait exploser.
CAPSULE_VIDE, CAPSULE_PLEINE = 111, 31


def remplir_capsule(resultat, emplacements):
    """La capsule (où qu'elle soit) est donnée pleine. Si elle n'est pas mélangée, son emplacement d'origine est
    ajouté au résultat (capsule vide -> capsule pleine)."""
    trouvee = False
    for r in resultat:
        if r["nouveau"]["id"] == CAPSULE_VIDE:
            r["nouveau"] = {"id": CAPSULE_PLEINE, "quantite": 1}
            trouvee = True
    if not trouvee:
        for e in emplacements:
            if e["id"] == CAPSULE_VIDE:
                resultat.append({"piece": e["piece"], "empreinte": e["empreinte"],
                                 "ancien": {"id": e["id"], "quantite": e["quantite"]},
                                 "nouveau": {"id": CAPSULE_PLEINE, "quantite": 1},
                                 "description": e["description"], "nom_piece": e["nom_piece"]})
                break


def melanger_cles(resultat, emplacements, graine, serre_dangereuse=False, ids=None, fin_garantie=False,
                  personnage="Chris", avant=(), essais=2000, sures=False, niveau="normal"):
    """Option « Clés aléatoires » (25/11/2026) : place les clés (logique_cles.IDS_CLES) pour que la partie reste
    finissable. emplacements : tous les emplacements relevés (ceux qui ne sont pas mélangés gardent leur objet et
    comptent pour la logique). Les clés ne vont que sur des emplacements mélangés, jamais sur les plantes de la serre
    (sauf option « Pour les fous »), ni dans les pièces de la fin (labo principal, cellule, héliport…). Renvoie True si réussi."""
    index = {(r["piece"].lower(), tuple(r["empreinte"])): r for r in resultat}
    emp, contenu, refs = [], [], []
    # couteau de départ non mélangé : la logique doit savoir qu'on l'a dès le début (toile de l'araignée)
    if not any(e["id"] == id_couteau(personnage) and e["piece"] == PIECE_INVENTAIRE for e in emplacements):
        couteau = id_couteau(personnage)
        emp.append((PIECE_INVENTAIRE, couteau))
        contenu.append((couteau, 1))
        refs.append(None)
    for e in emplacements:
        r = index.get((e["piece"].lower(), tuple(e["empreinte"])))
        emp.append((piece_pour_logique(e), e["id"]))
        contenu.append((r["nouveau"]["id"], r["nouveau"]["quantite"]) if r else (e["id"], e["quantite"]))
        refs.append(r)
    interdits = {i for i, r in enumerate(refs) if r is None}
    fixes = set(interdits)                   # pas mélangés : leur objet reste (vieille clé décochée…)
    interdits |= {i for i, ((p, o), r) in enumerate(zip(emp, refs))
                  if emplacement_risque(p, o, serre_dangereuse, r["empreinte"] if r else None)}
    if not logique_cles.placer_cles(emp, contenu, graine, interdits, essais, ids=ids, fixes=fixes, avant=avant):
        return False
    if sures and not logique_cles.vieilles_sures(emp, contenu):        # sures : pas de placement de secours
        return False
    if niveau in logique_portes.NIVEAUX:       # portes aléatoires : parcours plus court ou plus long
        logique_portes.ajuster(emp, contenu, graine, interdits, ids, avant, niveau)
    if fin_garantie:                     # « Pour les fous » : on ne garde que la fin atteignable
        logique_cles.liberer(emp, contenu, graine, interdits, ids, avant=avant)
    for r, (ident, qte) in zip(refs, contenu):
        if r is not None:
            r["nouveau"] = {"id": ident, "quantite": qte}
    return True


def cacher_cle_placard(resultat, graine):
    """Portes aléatoires : la clé du placard prend la place d'un objet ordinaire ; la logique la déplace ensuite."""
    candidats = [r for r in resultat if r["nouveau"]["id"] in IDS_LIBRES_DE_BASE - {68} and r["piece"] not in PIECES_SPECIALES]
    candidats.sort(key=lambda r: (r["piece"], r["empreinte"]))
    random.Random(graine ^ 0x11C).choice(candidats)["nouveau"] = {"id": ID_CLE_PLACARD, "quantite": 1}


def placer_avec_portes(resultat, emplacements, graine, serre_dangereuse, ids, fin_garantie, personnage, avant, fiches,
                       serrures, depart, essais=20, niveau="normal"):
    """Portes aléatoires : tire un mélange, puis place les clés dedans. Un mélange où les clés ne se placent pas bien est
    remplacé par un autre, toujours le même pour une graine. Renvoie le mélange (logique_portes.carte) ou None."""
    conditions = dict(logique_cles.CONDITIONS)
    copie = [dict(r["nouveau"]) for r in resultat]
    for k in range(essais):
        try:
            carte = logique_portes.carte(fiches, f"{graine}-{k}", personnage, serrures, depart, niveau)
        except ValueError:
            continue
        logique_portes.installer(carte["paires"], carte["serrures"], carte["depart"], personnage, niveau)
        cle = (PIECE_LANCE_FLAMMES, ID_LANCE_FLAMMES)
        if ID_LANCE_FLAMMES in ids and cle in conditions:       # option « lance-flammes aléatoire »
            logique_cles.CONDITIONS[cle] = conditions[cle]
        for r, nouveau in zip(resultat, copie):
            r["nouveau"] = dict(nouveau)
        if melanger_cles(resultat, emplacements, graine, serre_dangereuse, ids, fin_garantie, personnage, avant,
                         essais=30, sures=True, niveau=niveau):
            # couleurs du tracker en jeu (31/12/2026) : la logique de ces portes, tant qu'elle est réglée
            carte["acces"] = acces_tracker.lignes_portes(
                [(piece_pour_logique(e), acces_tracker.empreinte(e["empreinte"][0]), e["id"],
                  emplacement_risque(e["piece"], e["id"], empreinte=e["empreinte"]))
                 for e in emplacements if e["piece"] not in PIECES_SPECIALES])
            return carte
    return None


def trouver_tableur():
    """Le tableur de données livré avec le programme (à côté, puis dans l'exe), ou None. Pour le client Archipelago."""
    ici = Path(__file__).resolve().parent
    dossiers = [ici, ici.parent]
    if getattr(sys, "frozen", False):
        dossiers = [Path(sys.executable).resolve().parent] + dossiers
    if getattr(sys, "_MEIPASS", None):
        dossiers.append(Path(sys._MEIPASS))
    return next((str(d / FICHIER_PAR_DEFAUT) for d in dossiers if (d / FICHIER_PAR_DEFAUT).is_file()), None)


def nom_objet(ident, langue="fr"):
    """Nom officiel de l'objet dans le jeu (anglais si le jeu n'a pas la langue) ; armes bonus : textes.py."""
    if ident in IDS_ARMES_BONUS:
        return tr(f"objet_{ident}", langue)
    return nom_officiel(ident, langue) or f"#{ident}"


# Armes à munitions (Nefer, 08/12/2026 : « Fusil x6 » dans le spoiler prêtait à confusion) : la quantité est celle des
# munitions chargées, écrite « (6 munitions) ». Couteaux : rien. Pistolet, fusils, lance-grenades, Magnum (11 Chris,
# 15 Jill), lance-flammes (12), lance-roquettes de fin (10), pistolet d'autodéfense (4 : une vraie arme à
# équiper, avec une seule balle ; Jojo, 08/12/2026).
IDS_ARMES_A_MUNITIONS = (IDS_ARMES | {4, 10, 12, 15}) - {1, 2, 66}
IDS_SANS_QUANTITE = {1, 2, 66}
# Inventaire de départ visible (cases dans l'ordre ; DLL : preparer_inventaire_depart) : Chris couteau (2) ; Jill
# pistolet (3) x15 puis couteau (1). Le briquet de Chris est dans une case cachée : pas affiché.
INVENTAIRE_BASE = {"Chris": [(ID_COUTEAU, 1)], "Jill": [(ID_PISTOLET_JILL, QTE_PISTOLET_JILL), (ID_COUTEAU_JILL, 1)]}


def _fois(objet, langue="fr"):
    """Quantité affichée : « x3 » pour un objet, « (6 munitions) » pour une arme ; rien pour un couteau ni pour les
    armes bonus (munitions illimitées : le nom le dit déjà)."""
    if objet["id"] in IDS_ARMES_BONUS or objet["id"] in IDS_SANS_QUANTITE:
        return ""
    if objet["id"] in IDS_ARMES_A_MUNITIONS:
        return " " + tr("gen_munition" if objet["quantite"] == 1 else "gen_munitions", langue,
                        n=objet["quantite"])
    return f" x{objet['quantite']}"


# Familles d'objets pour les couleurs du spoiler (Jojo, 08/12/2026 : « les objets clés seraient dorés »)
IDS_SOINS = {33, 34, 35, 36, 101, 104, 131, 132}                  # spray, herbes, trousses
IDS_MUNITIONS = {16, 17, 18, 19, 20, 25}
IDS_DEFENSE = {112, 113, 114, 121}         # poignard, grenade aveuglante, impulsion électrique, batterie
# objets hors des listes de la logique (Jojo et Nefer, 08/12/2026 : emblème doré sans couleur) : classés à la main,
# d'après les noms du tableur (onglet Objets), pour qu'aucun objet connu ne reste sans couleur
IDS_CLES_AUTRES = {29, 45, 55, 63}         # imitation de clé, clé de l'épée, passe-partout, clé emblème
IDS_ENIGMES_AUTRES = {26, 28, 31, 51, 52, 64, 70, 71, 79, 81, 82, 83, 84, 85, 86, 87, 88, 98, 115, 116, 118, 119,
                      120, 124, 125, 130}  # emblème doré, médaillons, V-JOLT, radios, leurres, masque…
IDS_SOINS_AUTRES = {37, 78, 105}           # mélange d'herbes, sérum, trousse


# Objets qu'on peut retirer du jeu (Jojo, 24/12/2026), une option par famille ; au moins une doit rester
FAMILLES_RETIRABLES = {"soins": IDS_SOINS, "munitions": IDS_MUNITIONS, "rubans": {68}, "defense": IDS_DEFENSE}
FAMILLES_LEGENDE = {"soins": "soin", "munitions": "munitions", "rubans": "ruban", "defense": "defense"}   # noms (textes.py)


def retirer_objets(resultat, graine, familles):
    """Options « Retirer des objets » : chaque objet des familles choisies est remplacé par un objet ordinaire d'une
    autre famille, tiré au prorata de ce que contient le jeu, avec sa quantité habituelle. Clés, objets d'énigme, armes et
    pistolet d'autodéfense ne bougent pas : aucun effet sur la logique. Renvoie le nombre d'objets remplacés."""
    retires = set().union(*(FAMILLES_RETIRABLES[f] for f in familles))
    gardes = set().union(*FAMILLES_RETIRABLES.values()) - retires
    modeles = sorted((r["ancien"]["id"], r["ancien"]["quantite"]) for r in resultat if r["ancien"]["id"] in gardes)
    # inventaire de départ (couteau aléatoire) : jamais d'objet de défense, inutilisable là (defense_hors_inventaire). S'il ne
    # reste que cette famille, l'objet du mélange y est gardé.
    inventaire = [m for m in modeles if m[0] not in IDS_DEFENSE]
    rng = random.Random(graine ^ 0x8E71)
    n = 0
    for r in sorted(resultat, key=lambda r: (r["piece"], r["empreinte"], r["ancien"]["id"])):
        choix = inventaire if r["piece"] == PIECE_INVENTAIRE else modeles
        if r["nouveau"]["id"] in retires and choix:
            ident, qte = rng.choice(choix)
            r["nouveau"] = {"id": ident, "quantite": qte}
            n += 1
    return n


def autodefense_partout(resultat, graine, familles, sauf_couteau=False):
    """Option « Pistolet d'autodéfense partout » (Jojo, 24/12/2026) : chaque objet des familles choisies devient un
    pistolet d'autodéfense (une seule balle). Clés, objets d'énigme et armes ne bougent pas. sauf_couteau : pas à la place
    du couteau de départ (voir autodefense_hors_depart) ; il y a alors un autre objet. Renvoie le nombre de remplacements."""
    ids = set().union(*(FAMILLES_RETIRABLES[f] for f in familles))
    n = 0
    for r in resultat:
        if r["nouveau"]["id"] in ids and not (sauf_couteau and r["piece"] == PIECE_INVENTAIRE):
            r["nouveau"] = {"id": ID_AUTODEFENSE, "quantite": 1}
            n += 1
    return n


def categorie_objet(ident):
    """« cle », « enigme », « arme » (armes bonus comprises), « soin », « munitions », « ruban », « defense » (poignard,
    grenade aveuglante, pistolet d'autodéfense, batterie) ou "" (objet sans famille)."""
    if ident in IDS_ARMES_BONUS:
        return "arme"                       # armes bonus : même couleur que les armes (Jojo, 08/12/2026)
    if ident in logique_cles.IDS_CLES or ident in (ID_CLE_PLACARD, 43) or ident in IDS_CLES_AUTRES:
        return "cle"
    if ident in logique_cles.IDS_ENIGMES or ident in (ID_GOURDE, logique_cles.ID_FUSEES, 80) or ident in IDS_ENIGMES_AUTRES:
        return "enigme"
    if ident in IDS_ARMES_A_MUNITIONS or ident in IDS_SANS_QUANTITE:
        return "arme"
    if ident in IDS_SOINS or ident in IDS_SOINS_AUTRES:
        return "soin"
    if ident in IDS_MUNITIONS:
        return "munitions"
    if ident == 68:                          # ruban encreur : sa propre couleur (Jojo, 08/12/2026)
        return "ruban"
    if ident in IDS_DEFENSE:                 # objets de défense : leur couleur (Jojo et Nefer, 08/12/2026)
        return "defense"
    return ""


def resume_portes(carte, classeur):
    """Portes d'une seed pour le fichier .json : {"depart": pièce ou "", "noms": {pièce: nom}, "liste": [[pièce, où
    menait la porte, où elle mène, clé demandée ou 0]], "faces": [où menait la porte derrière laquelle on arrive]}."""
    noms = {str(r[0]).upper(): r[3] or "" for r in classeur["Pièces"].iter_rows(min_row=2, values_only=True) if r[0]}
    liste = []
    for i, (c, d) in enumerate(carte["paires"]):
        cle = melange_portes.CLE_DE_SERRURE.get(carte["serrures"].get(i), 0)
        for x, y in ((c, d), (d, c)):
            liste.append([x[0][0].piece, x[0][0].vers, y[0][0].piece, cle, y[0][0].vers])
    liste.sort()
    pieces = {p for l in liste for p in l[:3]} | {"303"}         # l'héliport : pas de porte mélangée, mais on y va
    return {"depart": carte["arrivee"].vers if carte["arrivee"] else "", "noms": {p: noms.get(p, "") for p in sorted(pieces)},
            "liste": [l[:4] for l in liste], "faces": [l[4] for l in liste]}


def lignes_lua_portes(carte):
    """Lignes de la seed lues par la DLL. Toute porte sans clé est ouverte (0) : verrous et portes d'événement du jeu
    n'ont plus de sens une fois mélangés."""
    a = carte["arrivee"]
    lignes = [f"  commencer = {{ 0x{a.vers}, {a.camera}, {a.pos[0]:.2f}, {a.pos[1]:.2f}, {a.pos[2]:.2f}, {a.angle:.4f} }},"
              ] if a else []
    return lignes + ["  portes = {"] + melange_portes.lignes_seed(carte["paires"], 0, carte["internes"], carte["serrures"]) + [
        "  },", "  acces_tracker = {"] + [f'    "acces = {l}",' for l in carte.get("acces", ())] + ["  },"]


def inventaire_depart(sortie):
    """Objets de l'inventaire au début de la partie, dans l'ordre des cases : inventaire du personnage, cases changées
    par la seed (couteau aléatoire, arme garantie de Jill), puis l'arme garantie donnée à Chris."""
    perso = sortie.get("personnage", "Chris")
    cases = [{"id": i, "quantite": q} for i, q in INVENTAIRE_BASE.get(perso, INVENTAIRE_BASE["Chris"])]
    for r in sortie.get("remplacements", ()):
        if r["piece"] == PIECE_INVENTAIRE and 0 <= r.get("case", 0) < len(cases):
            cases[r.get("case", 0)] = r["nouveau"]
    if sortie.get("depart") and perso != "Jill":
        cases.append(sortie["depart"])
    return cases


def resume_spoiler(sortie, langue="fr", parties=("objets", "portes", "ennemis")):
    """Lignes de résumé du spoiler (graine, nombre d'objets mélangés), à partir du contenu du fichier .json."""
    return [l for partie in parties for l in {"objets": _resume_objets, "portes": _resume_portes,
                                              "ennemis": _resume_ennemis}[partie](sortie, langue)]


def _resume_objets(sortie, langue):
    armes = sortie.get("options", {}).get("armes_aleatoires", False)
    lignes = [tr("gen_resume", langue, graine=sortie["graine"], armes=tr("gen_oui" if armes else "gen_non", langue))]
    # inventaire de départ complet (Nefer, 08/12/2026), arme garantie comprise
    lignes.append(tr("gen_inventaire_depart", langue, objets=", ".join(
        nom_objet(o["id"], langue) + _fois(o, langue) for o in inventaire_depart(sortie))))
    if "laisses" in sortie:                  # absent des seeds d'avant la v0.9.3
        lignes.append(tr("gen_compte", langue, n=len(sortie["remplacements"]), m=sortie["laisses"],
                         pistolet="" if armes else tr("gen_pistolet", langue)))
    retires = sortie.get("options", {}).get("objets_retires")
    if retires:
        lignes.append(tr("gen_retires", langue, liste=", ".join(tr(f"legende_{FAMILLES_LEGENDE[f]}", langue) for f in retires)))
    partout = sortie.get("options", {}).get("autodefense_partout")
    if partout:
        lignes.append(tr("gen_autodefense_partout", langue,
                         liste=", ".join(tr(f"legende_{FAMILLES_LEGENDE[f]}", langue) for f in partout)))
    return lignes


def _resume_portes(sortie, langue):
    lignes, portes = [], sortie.get("portes")
    if portes:
        lignes.append(tr("gen_portes", langue, n=len(portes["liste"])))
        lignes.append(tr("gen_portes_niveau", langue, niveau=tr(
            "niveau_" + sortie["options"].get("portes_niveau", "normal"), langue)))
        if "portes_digicode" in sortie["options"]:
            lignes.append(tr("gen_digicode_ouvert" if sortie["options"]["portes_digicode"] else "gen_digicode_ferme", langue))
        if sortie["options"].get("portes_rebecca"):
            lignes.append(tr("gen_rebecca", langue))
        if sortie["options"].get("portes_malle"):
            lignes.append(tr("gen_portes_malle", langue))
        if portes["depart"]:
            lignes.append(tr("gen_depart_piece", langue, piece=f"{portes['noms'][portes['depart']]} ({portes['depart']})"))
    return lignes


def _resume_ennemis(sortie, langue):
    lignes, tirage = [], sortie.get("ennemis") or {}
    if "frequences" in tirage:               # réglages du joueur, utiles pour refaire la même seed
        noms, caches = {f: tr(cle, langue) for cle, f, _ in ENNEMIS_CHOIX}, tirage.get("caches", ())   # surprise : « ? »
        lignes.append(tr("gen_ennemis_reglages", langue, liste=", ".join(
            [f"{noms[f]} " + ("?" if f in caches else f"{n} %") for f, n in tirage["frequences"].items()]
            + [f"{noms[f]} " + ("?" if f in caches else f"{place}/{voulu}")
               for f, (voulu, place) in tirage["nombres"].items()])))
    return lignes


def lignes_spoiler(sortie, langue="fr"):
    """Lignes du tableau du spoiler, triées par pièce :
    (pièce, nom de la pièce, objet d'origine, nouvel objet, famille du nouvel objet : categorie_objet)."""
    def lieu(r):
        if r["piece"] == PIECE_MALLE:
            return tr("malle_depart", langue), tr("malle_case", langue, n=r.get("case", 0) + 1)
        if r["piece"] == PIECE_INVENTAIRE:
            return tr("inventaire_depart", langue), tr("malle_case", langue, n=r.get("case", 0) + 1)
        return r["piece"].upper(), r.get("nom_piece") or ""
    return [(*lieu(r),
             nom_objet(r["ancien"]["id"], langue) + _fois(r["ancien"], langue),
             nom_objet(r["nouveau"]["id"], langue) + _fois(r["nouveau"], langue),
             categorie_objet(r["nouveau"]["id"]))
            for r in sorted(sortie["remplacements"], key=lambda x: (x["piece"], x.get("case", 0)))] + [
        (piece, nom, ", ".join(tr(f"ennemi_{f}", langue) + (f" x{n}" if n > 1 else "") for f, n in avant.items()),
         " + ".join(tr(f"ennemi_{f}", langue) for f in apres.split("+")), "ennemi")
        for piece, nom, avant, apres in melange_ennemis.resume_pieces(sortie.get("ennemis"))] + [
        (piece, portes["noms"][piece], tr("spoiler_porte", langue, piece=f"{portes['noms'][avant]} ({avant})"),
         f"{portes['noms'][apres]} ({apres})" + (f" [{nom_objet(cle, langue)}]" if cle else ""), "porte")
        for portes in [sortie.get("portes")] if portes for piece, avant, apres, cle in portes["liste"]]


def _piece(portes, code):
    code = logique_portes.MOITIES.get(code, code).upper()
    return f"{portes['noms'].get(code) or '?'} ({code})"


def pieces_chemin(sortie):
    """[(pièce, « nom (pièce) »)] pour la recherche de chemin, par nom. [] si les portes ne sont pas mélangées."""
    portes = sortie.get("portes")
    return sorted(((p, _piece(portes, p)) for p, nom in portes["noms"].items() if nom), key=lambda x: x[1]) if portes else []


def chemin(sortie, depart, arrivee, court=False, langue="fr"):
    """Chemin entre deux pièces avec les portes de la seed : [(pièce où l'on est, porte à prendre, pièce où l'on arrive,
    ce qu'il faut)], None s'il n'y en a pas."""
    portes, personnage = sortie["portes"], sortie.get("personnage", "Chris")
    pas = logique_portes.chemin(portes, depart, arrivee, court, personnage)
    if pas is None:
        return None

    def besoins(conditions):
        dits, objets = [], [c for c in conditions if isinstance(c, int)]
        apres = [c[3:] for c in conditions if isinstance(c, str) and c.startswith("vu_")]
        if "codes_mo" in conditions:
            dits, apres = [f"{nom_objet(93, langue)} x3"], ["507", "50a", "510"]
        if "capsule_pleine" in conditions:
            objets, apres = objets + [111], apres + ["50a"]
        if "coupe_toile" in conditions:
            dits.append(f"{nom_objet(1, langue)} / {nom_objet(12, langue)}")
        apres += {"eau_videe": ["411"], "courant_cuisine": ["21b"]}.get(conditions[0] if conditions else "", [])
        dits = [nom_objet(o, langue) + (" x2" if o == 53 and "objet_mp_2" in conditions else "") for o in objets] + dits
        if any(x in logique_portes.MOITIES for x in apres):
            return tr("chemin_autre_cote", langue)
        if apres:
            dits.append(tr("chemin_apres", langue, piece=", ".join(_piece(portes, x) for x in dict.fromkeys(apres))))
        return ", ".join(dits)
    return [(_piece(portes, a), _piece(portes, porte) if porte else
             tr("chemin_meme_piece" if _piece(portes, a) == _piece(portes, b) else "chemin_sans_retour", langue),
             _piece(portes, b), besoins(c)) for a, b, c, porte in pas]


# Indices (onglet « Indices », 27/11/2026, idée du joueur) : zones d'après le début du nom de la pièce
# (« Mansion 1F - … » -> manoir 1F)
ZONES = {"Mansion": "zone_manoir", "Courtyard": "zone_cour", "Altar": "zone_cour", "Residence": "zone_residence",
         "Laboratory": "zone_labo", "Laborartory": "zone_labo", "Heliport": "zone_heliport"}


def zone_lieu(r, langue="fr"):
    """Zone d'un emplacement (« Manoir 1F », « Labo B3 », malle de départ…), sans la pièce exacte."""
    if r["piece"] == PIECE_MALLE:
        return tr("malle_depart", langue)
    if r["piece"] == PIECE_INVENTAIRE:
        return tr("inventaire_depart", langue)
    debut = (r.get("nom_piece") or "").split(" - ")[0].split()
    if not debut or debut[0] not in ZONES:
        return "?"
    etage = next((m for m in debut[1:] if m[:1] in "B12345" and len(m) <= 3), "")
    return f"{tr(ZONES[debut[0]], langue)} {etage}".strip()


def objets_importants(sortie):
    """Ids des objets « importants » d'une seed : clés et objets d'énigme mélangés (logique), et armes si elles
    sont mélangées."""
    options = sortie.get("options", {})
    ids = set(options.get("objets_logique", ()))
    if options.get("armes_aleatoires"):
        ids |= IDS_ARMES
    return ids


def indices(sortie, langue="fr"):
    """Indices d'une seed : (objets, pieces).
    objets : [(nom de l'objet, zone, lieu exact, famille)] pour chaque objet important, triés par nom ;
    pieces : [(lieu, zone, famille)] pour chaque pièce où la seed change quelque chose ; famille = celle de l'objet
    important le plus fort de la pièce (clé, puis énigme, puis arme), "" s'il n'y en a pas.
    famille : categorie_objet (couleurs de l'appli, comme dans le spoiler)."""
    importants = objets_importants(sortie)
    priorite = {"cle": 3, "enigme": 2, "arme": 1}

    def lieu(r):
        piece, nom = next((p, n) for p, n, *_ in lignes_spoiler({"remplacements": [r]}, langue))
        return f"{piece} · {nom}" if nom else piece

    objets, pieces = [], {}
    for r in sortie["remplacements"]:
        important = r["nouveau"]["id"] in importants
        famille = (categorie_objet(r["nouveau"]["id"]) or "cle") if important else ""
        if important:
            objets.append((nom_objet(r["nouveau"]["id"], langue), zone_lieu(r, langue), lieu(r), famille))
        if r["piece"] not in PIECES_SPECIALES:
            cle = r["piece"].lower()
            ancien = pieces.get(cle)
            if ancien and priorite.get(ancien[2], 0) >= priorite.get(famille, 0):
                famille = ancien[2]
            pieces[cle] = (lieu(r) if not ancien else ancien[0], zone_lieu(r, langue), famille)
    def ordre(o):                            # sans guillemets ni accents (« "Dernier livre…" », « Désherbant »)
        return unicodedata.normalize("NFD", o[0].strip('"«» ')).encode("ascii", "ignore").decode().lower()
    return sorted(objets, key=ordre), [pieces[k] for k in sorted(pieces)]


def texte_spoiler(sortie, langue="fr"):
    """Spoiler complet en texte (fichier *_spoiler.txt et ligne de commande)."""
    lignes = resume_spoiler(sortie, langue) + [""]
    lignes += [f"[{piece:>3}] {nom}: {avant}  ->  {apres}" for piece, nom, avant, apres, _ in lignes_spoiler(sortie, langue)]
    if sortie.get("non_utilises"):
        lignes += ["", tr("gen_non_utilises", langue)]
        lignes += [f"  - [{piece}] {description}" for piece, description in sortie["non_utilises"]]
    return "\n".join(lignes)


def verifier(resultat):
    """Contrôles simples : on ne perd ni ne crée aucun objet."""
    avant = Counter((r["ancien"]["id"], r["ancien"]["quantite"]) for r in resultat)
    apres = Counter((r["nouveau"]["id"], r["nouveau"]["quantite"]) for r in resultat)
    assert avant == apres, "Les objets avant et après ne correspondent pas"
    cles = {(r["piece"], tuple(r["empreinte"])) for r in resultat}
    assert len(cles) == len(resultat), "Deux emplacements ont la même clé d'identification"


NOM_DOSSIER_JEU = "Resident Evil Biohazard HD REMASTER"
NOM_SEED_JEU = "randomizer_seed.lua"


def sous_wine():
    """L'appli Windows tourne sous Wine / Proton (Steam Deck : exe ajouté à Steam avec Proton) ?"""
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Wine"):
            return True
    except OSError:
        return False


def trouver_dossier_jeu():
    """Cherche le dossier du jeu dans les bibliothèques Steam (registre + libraryfolders.vdf)."""
    racines = []
    try:
        import winreg
        for ruche, cle, valeur in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                                   (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath")):
            try:
                with winreg.OpenKey(ruche, cle) as k:
                    racines.append(Path(winreg.QueryValueEx(k, valeur)[0]))
            except OSError:
                pass
    except ImportError:
        pass
    if sys.platform == "win32":
        racines.append(Path(r"C:\Program Files (x86)\Steam"))
        if sous_wine():                     # Proton / Wine : le Linux de la machine est vu comme le lecteur Z:
            for maison in [Path(r"Z:\home\deck")] + sorted(Path(r"Z:\home").glob("*")):
                racines += [maison / ".steam" / "steam", maison / ".local" / "share" / "Steam",
                            maison / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam"]
    else:                                   # Linux, Steam Deck (Steam natif ou Flatpak)
        # En mode Jeu (Steam Deck), l'appli lancée par Steam ne trouvait pas le jeu (joueur, 28/11/2026) : on
        # essaie aussi le vrai dossier personnel (HOME peut être changé par Steam), celui de « deck », et les
        # dossiers que Steam indique dans l'environnement
        maisons = [Path.home()]
        try:
            import pwd
            maisons.append(Path(pwd.getpwuid(os.getuid()).pw_dir))
        except (ImportError, KeyError, OSError):
            pass
        maisons.append(Path("/home/deck"))
        for maison in dict.fromkeys(maisons):
            racines += [maison / ".steam" / "steam", maison / ".steam" / "root", maison / ".local" / "share" / "Steam",
                        maison / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam"]
        for variable in ("STEAM_COMPAT_CLIENT_INSTALL_PATH", "STEAM_BASE_FOLDER", "STEAMSCRIPT_DIR"):
            if os.environ.get(variable):
                racines.append(Path(os.environ[variable]))

    bibliotheques = []
    for r in racines:
        bibliotheques.append(r)
        for vdf in (r / "steamapps" / "libraryfolders.vdf", r / "config" / "libraryfolders.vdf"):
            try:
                texte = vdf.read_text(encoding="utf-8", errors="replace") if vdf.exists() else ""
            except OSError:
                texte = ""
            for m in re.finditer(r'"path"\s+"([^"]+)"', texte):
                chemin = m.group(1).replace("\\\\", "\\")
                if sys.platform == "win32" and chemin.startswith("/"):      # chemin Linux vu depuis Wine
                    chemin = "Z:" + chemin.replace("/", "\\")
                bibliotheques.append(Path(chemin))
    if sys.platform != "win32" or sous_wine():   # cartes SD et disques montés (Steam Deck : /run/media/…)
        prefixe = "Z:" if sys.platform == "win32" else ""
        for base in (Path(prefixe + "/run/media"), Path(prefixe + "/media"), Path(prefixe + "/mnt")):
            try:
                bibliotheques += [d for d in base.glob("*") if d.is_dir()] + [d for d in base.glob("*/*") if d.is_dir()]
                bibliotheques += [d / "SteamLibrary" for d in base.glob("*")] + [d / "SteamLibrary" for d in base.glob("*/*")]
            except OSError:
                pass
    for b in bibliotheques:
        d = b / "steamapps" / "common" / NOM_DOSSIER_JEU
        try:
            if (d / "bhd.exe").exists():
                return d
        except OSError:
            pass
    return None


def seed_installee(dossier):
    """Renvoie (graine, armes) de la seed présente dans le dossier du jeu, ou None."""
    cible = Path(dossier) / NOM_SEED_JEU
    if not cible.exists():
        return None
    texte = cible.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"graine\s*=\s*(\d+)", texte)
    a = re.search(r"armes_aleatoires\s*=\s*(true|false)", texte)
    return (m.group(1) if m else "?", bool(a and a.group(1) == "true"))


def installer_seed(fichier_lua, dossier_jeu, graine, armes, dire=print, langue="fr", messages_differes=False):
    """messages_differes : dire reçoit des textes.Msg (traduits à l'affichage) au lieu de textes."""
    if not messages_differes:
        dire_texte = dire
        dire = lambda m: dire_texte(rendre(m, langue))   # noqa: E731
    dossier = Path(dossier_jeu) if dossier_jeu else trouver_dossier_jeu()
    if dossier is None or not (dossier / "bhd.exe").exists():
        dire(Msg("gen_install_impossible"))
        return False
    ancienne = seed_installee(dossier)
    cible = dossier / NOM_SEED_JEU
    cible.write_bytes(Path(fichier_lua).read_bytes())
    suffixe = Msg("gen_armes")
    remplace = Msg("gen_remplace", ancienne=Msg(None, ancienne[0], suffixe if ancienne[1] else "")) if ancienne else ""
    dire(Msg("gen_installee", remplace, graine=graine, armes=suffixe if armes else "", chemin=cible))

    ini = dossier / "randomizer.ini"
    if ini.exists():
        texte = ini.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"(?im)^\s*Seed\s*=\s*(.+?)\s*$", texte)
        if m and m.group(1).lower() != NOM_SEED_JEU:
            dire(Msg("gen_ini_autre", seed=m.group(1), nom=NOM_SEED_JEU))
        if re.search(r"(?im)^\s*Actif\s*=\s*0", texte):
            dire(Msg("gen_ini_inactif"))
    if not (dossier / "xinput1_4.dll").exists():
        dire(Msg("gen_dll_absente"))
    dire(Msg("gen_relance"))
    return True


def tirer_graine():
    return random.SystemRandom().randrange(10**6)


def produire(graine, armes_aleatoires, fichier, dossier_sortie=".", installer=False, dossier_jeu=None,
             dire=print, personnage="Chris", difficulte="Facile", langue="fr", dire_spoiler=None,
             armes_choisies=None, objets_visibles=True, arme_depart=False, armes_bonus=False,
             messages_differes=False, malle_aleatoire=False, couteau_aleatoire=False, cle_placard=False, une_fois_de_plus=False,
             serre_dangereuse=False, cles_aleatoires=False, cles_choisies=None,
             enigmes_aleatoires=False, enigmes_choisies=None, gourde_aleatoire=False,
             gourde_remplie=False, fusees_aleatoires=False, capsule_pleine=False, sans_logique=False, embleme_dore=False,
             fin_garantie=False, vieilles_choisies=None, bouteilles_aleatoires=False, bouteilles_avant_plante=False,
             lance_flammes_aleatoire=False, autodefense_depart=False, forest=False, passer_intro=False,
             avancer=None, ennemis=None, ennemis_frequences=None, ennemis_nombres=None,
             portes=False, portes_serrures=False, portes_depart=False, portes_placard=False, portes_digicode=True,
             portes_rebecca=False, portes_malle=False,
             sans_soins=False, sans_munitions=False, sans_rubans=False, sans_defense=False, autodefense_familles=None,
             portes_niveau="normal"):
    """Génère une seed et écrit ses fichiers. Partagé par la ligne de commande et l'application.
    Renvoie True si tout s'est bien passé. langue : langue des messages et du spoiler (textes.py).
    dire_spoiler : si donné, reçoit le contenu de la seed (dictionnaire du fichier .json, à afficher avec
    resume_spoiler / lignes_spoiler dans n'importe quelle langue) ; sinon le spoiler texte passe par dire.
    messages_differes : dire reçoit des textes.Msg (traduits à l'affichage, voir textes.rendre).
    armes_choisies : ids des armes à mélanger avec armes_aleatoires (None = toutes celles connues).
    objets_visibles : la DLL remplace aussi les objets posés (modèle par terre et aperçu) avant ramassage.
    arme_depart : avec armes_aleatoires, une arme est toujours placée au pistolet du hall (106).
    armes_bonus : ids des armes bonus à placer (option « Fun ») ; True = toutes, False / None / vide = aucune.
    malle_aleatoire : les objets de la malle de départ sont mélangés avec les autres (nouvelle partie seulement).
    couteau_aleatoire : le couteau de départ (Chris) est mélangé avec les autres objets (nouvelle partie seulement).
    cle_placard : la clé du placard (salle des costumes) est ajoutée à la malle de départ (nouvelle partie seulement).
    cles_aleatoires / enigmes_aleatoires : les clés / objets d'énigme cochés (cles_choisies / enigmes_choisies,
    None = tous) sont mélangés, la partie reste finissable (logique_cles).
    gourde_aleatoire / gourde_remplie : gourde mélangée avec les objets ; gourde reçue déjà pleine.
    sans_logique : option « Pour les fous » : les clés et objets d'énigme choisis sont mélangés au hasard, sans logique
    (la partie peut devenir impossible à finir) ; ils restent seulement écartés des emplacements risqués.
    vieilles_choisies : pièces des vieilles clés à mélanger (None = toutes) ; les autres restent à leur place.
    fin_garantie : option « Pour les fous » : la logique ne garantit que la fin du jeu (clés et objets d'énigme
    peuvent rester introuvables). Ignorée avec sans_logique.
    capsule_pleine : option « Fun » : la capsule de carburant est déjà pleine au ramassage (dangereuse).
    forest : option « Pour les fous » : le zombie Forest (bonus One Dangerous Zombie) peut apparaître ; sans elle, la
    DLL le retire même si le bonus est débloqué dans le jeu.
    fusees_aleatoires : option « Pour les fous » (à tester en jeu) : les fusées de signalisation sont placées par la
    logique, n'importe où avant l'héliport.
    embleme_dore : option « Pour les fous » (à tester en jeu) : l'emblème doré de la cachette du bar est mélangé et
    placé par la logique ; il faut avoir l'emblème sur soi en le prenant (sinon on reste enfermé).
    serre_dangereuse : option « Pour les fous » : des objets importants peuvent tomber sur les plantes de la serre
    (détruits si on ouvre le mauvais tuyau) ; sinon ils en sont écartés.
    lance_flammes_aleatoire : option « Pour les fous » (Chris, à tester en jeu) : le lance-flammes est placé par la
    logique ailleurs que dans le passage du rocher (30B) ; il faut l'avoir sur soi avant d'y ramasser l'objet.
    autodefense_depart : option « Pour les fous » (Jojo et Nefer, 08/12/2026, à tester en jeu) : avec l'arme
    garantie, le pistolet d'autodéfense (une seule balle) fait partie du tirage, avec la même chance que chaque
    arme ; s'il sort, c'est lui qu'on a au départ (avec Jill, à la place du pistolet).
    bouteilles_aleatoires / bouteilles_avant_plante (Jill, 04/12/2026) : les 4 bouteilles vides du V-JOLT (409) sont
    mélangées comme des objets ordinaires / placées par la logique sur des emplacements qu'on ramasse avant d'entrer
    dans la salle de la Plante 42 (40C). La seconde suffit (elle mélange aussi).
    ennemis : familles d'ennemis à mélanger (ENNEMIS_CHOIX ; None ou vide = ennemis d'origine), en ALPHA.
    ennemis_frequences : {famille: 0 à 100, None = au hasard} ; ennemis_nombres : {"lisa", "tyrant": 1 à 5, None = au hasard}.
    portes (23/12/2026) : toutes les portes du jeu mélangées ensemble. Active aussi les clés et objets d'énigme aléatoires
    (à leur place d'origine, presque aucun mélange n'est finissable), sauf avec sans_logique ; introduction passée.
    portes_digicode : la porte à digicode de la Gallery (408) est déjà ouverte ; sinon, la logique attend la Rec Room (404).
    portes_rebecca : Chris, le temps ne compte plus pour sauver Rebecca (Small Library, 206).
    portes_malle (29/12/2026) : la malle s'ouvre n'importe où, comme dans Archipelago, jusqu'à la première vraie malle.
    portes_serrures / portes_depart / portes_placard : avec portes seulement, chacune à part : serrures à clé posées
    n'importe où ; pièce de départ au hasard ; porte de la salle des costumes mélangée, sa clé toujours cachée dans le
    jeu (Jojo, 25/12/2026) : cle_placard ne compte plus, et la DLL retire celle de la malle en « Une fois de plus ».
    portes_niveau (25/12/2026) : « facile », « normal » (tout au hasard) ou « difficile » : voir logique_portes.NIVEAUX.
    sans_soins / sans_munitions / sans_rubans / sans_defense (24/12/2026) : ces objets sont retirés du jeu et remplacés par
    d'autres objets ordinaires (retirer_objets) ; pas les quatre à la fois. La malle de départ garde les siens, sauf avec
    malle_aleatoire.
    autodefense_familles : option « Chaos » : familles (clés de FAMILLES_RETIRABLES) dont chaque objet devient un pistolet
    d'autodéfense ; None ou vide = option éteinte.
    une_fois_de_plus : partie « Une fois de plus » (jeu déjà terminé) : le jeu met la clé du placard en case 1 de la
    malle, le contenu de départ est donc décalé d'une case (hypothèse du 22/11/2026, à confirmer en jeu)."""
    retires = [f for f, oui in (("soins", sans_soins), ("munitions", sans_munitions), ("rubans", sans_rubans),
                                ("defense", sans_defense)) if oui]
    if len(retires) == len(FAMILLES_RETIRABLES):
        raise ValueError("au moins une famille d'objets ordinaires doit rester")
    avancer = avancer or (lambda etape, fraction: None)   # suivi : (« lecture » | « melange » | « fin », 0 à 1)
    avancer("lecture", 0)
    dire_brut = dire
    if not messages_differes:
        dire = lambda m: dire_brut(rendre(m, langue))   # noqa: E731
    logique_cles.choisir_personnage(personnage)
    if not Path(fichier).exists():
        dire(Msg("gen_donnees", fichier=fichier))
        return False
    portes_serrures, portes_depart, portes_placard = (bool(portes and x) for x in (portes_serrures, portes_depart,
                                                                                    portes_placard))
    portes_digicode = bool(portes and portes_digicode)
    portes_rebecca = bool(portes and portes_rebecca and personnage == "Chris")
    portes_malle = bool(portes and portes_malle)
    logique_portes.regler_digicode(portes_digicode)
    fiches = []
    if portes:
        classeur = load_workbook(fichier, read_only=True, data_only=True)
        if not melange_portes.PORTES:
            dire(Msg("gen_donnees", fichier="portes_jeu.py"))
            return False
        fiches = melange_portes.fiches_du_jeu(portes_placard)
        passer_intro = True
        if not sans_logique:
            cles_aleatoires = enigmes_aleatoires = True
            cles_choisies = enigmes_choisies = vieilles_choisies = None
    cle_placard = bool(cle_placard and not portes_placard)      # porte mélangée : sa clé est cachée dans le jeu
    ids_armes = set(IDS_ARMES) if armes_choisies is None else set(armes_choisies) & IDS_ARMES
    armes_aleatoires = bool(armes_aleatoires and ids_armes)   # aucune arme cochée = option sans effet
    ids_libres = set(IDS_LIBRES_DE_BASE) | (ids_armes if armes_aleatoires else set())
    if couteau_aleatoire:
        ids_libres.add(id_couteau(personnage))
    ids_logique = set()                      # clés et objets d'énigme placés par la logique
    # couteaux (28/11/2026) : celui de la salle de l'araignée est mélangé avec les armes ; placé par la logique,
    # comme le couteau de départ mélangé : il en faut un pour couper la toile de la salle de l'araignée
    if armes_aleatoires and logique_cles.ID_COUTEAU_ARAIGNEE in ids_armes:
        ids_logique.add(logique_cles.ID_COUTEAU_ARAIGNEE)
    if couteau_aleatoire:
        ids_logique.add(id_couteau(personnage))
    if cles_aleatoires:
        ids_logique |= logique_cles.IDS_CLES if cles_choisies is None else set(cles_choisies) & logique_cles.IDS_CLES
    if enigmes_aleatoires:
        ids_logique |= (logique_cles.IDS_ENIGMES if enigmes_choisies is None
                        else set(enigmes_choisies) & logique_cles.IDS_ENIGMES)
    if gourde_aleatoire:                     # placée par la logique : toujours atteignable (joueur, 26/11/2026)
        ids_logique.add(ID_GOURDE)
    if fusees_aleatoires:
        ids_logique.add(logique_cles.ID_FUSEES)
    if embleme_dore:
        ids_logique.add(EXAMEN_EMBLEME_DORE[1])
    if lance_flammes_aleatoire and personnage == "Chris":
        ids_logique.add(ID_LANCE_FLAMMES)
        # l'objet du passage du rocher ne compte qu'une fois le lance-flammes en main (piège de la porte)
        logique_cles.CONDITIONS[(PIECE_LANCE_FLAMMES, ID_LANCE_FLAMMES)] = (ID_LANCE_FLAMMES, "couteau")
    avant = set()
    if bouteilles_avant_plante:              # bouteilles vides : avant la Plante 42 (logique)
        ids_logique.add(logique_cles.ID_BOUTEILLE)
        avant.add(logique_cles.ID_BOUTEILLE)
    elif bouteilles_aleatoires:              # bouteilles vides : objets ordinaires
        ids_libres.add(logique_cles.ID_BOUTEILLE)
    ids_libres |= ids_logique
    if portes_placard:
        ids_logique.add(ID_CLE_PLACARD)
    if armes_bonus is True:
        armes_bonus = set(IDS_ARMES_BONUS)
    armes_bonus = set(armes_bonus or ()) & IDS_ARMES_BONUS
    nom = f"seed_{graine}{'_armes' if armes_aleatoires else ''}{'_bonus' if armes_bonus else ''}"
    sortie_dir = Path(dossier_sortie)
    sortie_dir.mkdir(parents=True, exist_ok=True)

    emplacements, ignores = lire_emplacements(fichier, personnage, difficulte)
    if not emplacements:
        dire(Msg("gen_aucun", personnage=personnage, difficulte=Msg(f"diff_{difficulte}")))
        return False
    if malle_aleatoire:
        avancer("lecture", .45)              # la malle relit le tableur : autant de temps que les emplacements
        emplacements = emplacements + lire_malle(fichier, personnage, difficulte)
    avancer("melange", .9)
    if couteau_aleatoire:
        emplacements = emplacements + emplacement_couteau(personnage)
    mobiles = emplacements_mobiles(personnage)
    # un objet repéré par son identifiant ne l'est plus par sa position (symboles : même zone pour les trois)
    deja = {(m["piece"], m["id"]) for m in mobiles}
    emplacements = [x for x in emplacements if (x["piece"], x["id"]) not in deja]
    emplacements = emplacements + emplacements_examens(personnage, embleme_dore) + mobiles
    # vieilles clés décochées (28/11/2026) : leur emplacement n'est pas mélangé, la clé reste où elle est
    if vieilles_choisies is not None:
        vieilles_choisies = {p.lower() for p in vieilles_choisies}
    a_melanger = [e for e in emplacements if not (vieilles_choisies is not None and e["id"] == logique_cles.VIEILLE_CLE
                                                    and e["piece"].lower() not in vieilles_choisies)]
    resultat = generer(a_melanger, graine, ids_libres)
    # objets examinés et mobiles : pas de nom de pièce dans leur ligne, on reprend celui d'un autre emplacement de la
    # pièce (le spoiler affichait « 105 » tout seul)
    noms = {e["piece"].lower(): e["nom_piece"] for e in emplacements if e.get("nom_piece")}
    for r in resultat:
        if not r.get("nom_piece"):
            r["nom_piece"] = noms.get(r["piece"].lower(), "")
    verifier(resultat)       # avant l'arme de départ et les armes bonus : elles changent des objets (voulu)
    depart = None
    if arme_depart and armes_aleatoires:
        armes_depart = ids_armes - {logique_cles.ID_COUTEAU_ARAIGNEE}
        if autodefense_depart:               # « Pour les fous » : il peut sortir comme une arme
            armes_depart = armes_depart | {ID_AUTODEFENSE}
            autodefense_hors_depart(resultat, graine)   # jamais à la place du couteau (la malle reste permise)
        depart = (remplacer_pistolet_jill(resultat, graine, armes_depart) if personnage == "Jill"
                  else garantir_arme_depart(resultat, graine, armes_depart))
    # plantes de la serre (sauf option) et emplacements risqués (armes bonus : au dernier passage, plus bas)
    proteger_serre(resultat, graine, IDS_ARMES | IDS_ARMES_BONUS, serre_dangereuse)
    if portes_placard:
        cacher_cle_placard(resultat, graine)
    tirage_portes = None
    if (ids_logique or portes) and sans_logique:         # « Pour les fous » : au hasard, seulement hors des emplacements risqués
        proteger_serre(resultat, graine, ids_logique, serre_dangereuse)
        if portes:
            tirage_portes = logique_portes.carte(fiches, graine, personnage, portes_serrures, portes_depart, portes_niveau)
    elif portes:
        tirage_portes = placer_avec_portes(resultat, emplacements, graine, serre_dangereuse, ids_logique, fin_garantie,
                                           personnage, avant, fiches, portes_serrures, portes_depart,
                                           niveau=portes_niveau)
        if tirage_portes is None:
            dire(Msg("gen_cles_echec"))
            return False
    elif ids_logique and not melanger_cles(resultat, emplacements, graine, serre_dangereuse, ids_logique,
                                           fin_garantie, personnage, avant):
        dire(Msg("gen_cles_echec"))          # en dernier : les clés gardent la place que la logique leur donne
        return False
    # armes bonus après la logique (05/12/2026) : elle déplace les objets ordinaires et pouvait en remettre une dans la
    # malle de départ ; elles remplacent un objet ordinaire, sans effet sur la logique
    if armes_bonus:
        placer_armes_bonus(resultat, graine, armes_bonus)
    # la logique déplace les objets ordinaires (dont les armes) pour placer les clés : une arme a pu retomber sur un
    # emplacement risqué. On la rééchange avec un objet ordinaire (jamais avec un objet placé par la logique).
    proteger_serre(resultat, graine, IDS_ARMES | IDS_ARMES_BONUS | ids_logique, serre_dangereuse)
    if autodefense_depart and arme_depart and armes_aleatoires:
        autodefense_hors_depart(resultat, graine)   # la logique a pu la remettre à la place du couteau
    if retires:                              # après la logique et les armes bonus : elles ont fini de déplacer les objets
        defense_hors_inventaire(resultat, graine)   # avant : il reste sûrement un autre objet ordinaire pour l'échange
        retirer_objets(resultat, graine, retires)
    defense_hors_inventaire(resultat, graine)       # en dernier : rien ne déplace plus les objets ordinaires ensuite
    partout = [f for f in FAMILLES_RETIRABLES if f in (autodefense_familles or ())]
    if partout:                              # vraiment en dernier : les échanges d'au-dessus ont besoin d'objets ordinaires
        autodefense_partout(resultat, graine, partout, autodefense_depart and arme_depart and armes_aleatoires)
    if gourde_remplie:
        remplir_gourde(resultat, emplacements)
    if capsule_pleine:
        remplir_capsule(resultat, emplacements)

    tirage = melange_ennemis.tirer(fichier, personnage, difficulte, graine, ennemis, ennemis_frequences,
                                   ennemis_nombres, bool(forest)) if ennemis else None
    sortie = {
        "version_jeu": {"taille_bhd_exe": 9640360,
                        "sha256": "39B840663E4B1A6835C60CBD176E4EE6C21B9197FC2C2DD733F2A7C36A0B429A"},
        "personnage": personnage, "difficulte": difficulte,
        "graine": graine, "options": {"armes_aleatoires": armes_aleatoires, "objets_visibles": bool(objets_visibles),
                                      "arme_depart": bool(arme_depart and armes_aleatoires),
                                      "armes_bonus": sorted(armes_bonus),
                                      "malle_aleatoire": bool(malle_aleatoire),
                                      "couteau_aleatoire": bool(couteau_aleatoire),
                                      "cle_placard": bool(cle_placard and not une_fois_de_plus),
                                      "une_fois_de_plus": bool(une_fois_de_plus),
                                      "serre_dangereuse": bool(serre_dangereuse),
                                      "fusees_aleatoires": bool(fusees_aleatoires),
                                      "embleme_dore": bool(embleme_dore),
                                      "lance_flammes_aleatoire": bool(lance_flammes_aleatoire and personnage == "Chris"),
                                      "autodefense_depart": bool(autodefense_depart and arme_depart
                                                                 and armes_aleatoires),
                                      "bouteilles_aleatoires": bool(bouteilles_aleatoires or bouteilles_avant_plante),
                                      "bouteilles_avant_plante": bool(bouteilles_avant_plante),
                                      "capsule_pleine": bool(capsule_pleine),
                                      "forest": bool(forest),
                                      "sans_logique": bool(sans_logique and ids_logique),
                                      "fin_garantie": bool(fin_garantie and ids_logique and not sans_logique),
                                      "vieilles_choisies": sorted(vieilles_choisies) if vieilles_choisies is not None
                                      else None,
                                      "cles_aleatoires": bool(cles_aleatoires),
                                      "enigmes_aleatoires": bool(enigmes_aleatoires),
                                      "gourde_aleatoire": bool(gourde_aleatoire),
                                      "gourde_remplie": bool(gourde_remplie),
                                      "objets_logique": sorted(ids_logique),
                                      **({"portes": True, "portes_serrures": portes_serrures,
                                          "portes_depart": portes_depart, "portes_placard": portes_placard,
                                          "portes_digicode": portes_digicode,
                                          "portes_rebecca": portes_rebecca,
                                          **({"portes_malle": True} if portes_malle else {}),
                                          **({"portes_niveau": portes_niveau} if portes_niveau != "normal" else {})}
                                         if portes else {}),
                                      **({"objets_retires": retires} if retires else {}),
                                      **({"autodefense_partout": partout} if partout else {})},
        **({"ennemis": tirage} if tirage else {}),
        **({"portes": {**resume_portes(tirage_portes, classeur), "digicode": portes_digicode}} if portes else {}),
        "depart": depart,
        "remplacements": resultat,
        "laisses": len(emplacements) - len(resultat),
        "non_utilises": [[f["piece"].upper(), f["description"]] for f, _ in ignores],
        # objets examinés (joyaux des trophées…) : [pièce, id d'origine, nouvel id, quantité]. Lus par la DLL v0.9.3+
        # (point d'arrêt en bhd.exe+151284). Vide tant que ces objets (surtout des objets de quête) ne sont pas mélangés.
        "examens": [[r["piece"], r["ancien"]["id"], r["nouveau"]["id"], r["nouveau"]["quantite"]]
                    for r in resultat if (r.get("examen") or (r["piece"].lower(), r["ancien"]["id"]) in EXAMENS_LIES)
                    and r["nouveau"]["id"] != r["ancien"]["id"]],
    }
    avancer("fin", .97)
    (sortie_dir / f"{nom}.json").write_text(json.dumps(sortie, indent=1, ensure_ascii=False), encoding="utf-8")

    # Version Lua : lue par la DLL (randomizer_seed.lua) et par appliquer_seed.lua dans Cheat Engine
    lua = ["-- seed générée par generateur_seed.py : ne pas modifier à la main",
           "return {", f"  graine = {graine},",
           f"  armes_aleatoires = {'true' if armes_aleatoires else 'false'},",
           f"  objets_visibles = {'true' if objets_visibles else 'false'},",
           # valeur de la difficulté dans le jeu ([partie]+0x24) : la DLL n'applique la seed que dans celle-ci
           f"  difficulte = {DIFFICULTE_JEU[difficulte]},",
           # personnage ([partie]+0x5110 : 0 Chris, 1 Jill) : la DLL (v0.9.8.5+) n'applique la seed qu'avec lui
           f"  perso = {1 if personnage == 'Jill' else 0},",
           # clé du placard dès le départ : la DLL (v0.9.7.3+) active aussi la porte de la salle des costumes
           f"  placard = {1 if portes_placard or cle_placard and not une_fois_de_plus else 0},",
           # clé que le jeu met dans la malle en « Une fois de plus » : retirée par la DLL (25/12/2026)
           *(["  malle_sans_cle = 1,"] if portes_placard and une_fois_de_plus else []),
           # porte à digicode de la Gallery (408) : déjà ouverte (25/12/2026)
           *(["  digicode = 1,"] if portes_digicode else []),
           # sauvetage de Rebecca sans compte à rebours (25/12/2026)
           *(["  rebecca = 1,"] if portes_rebecca else []),
           # malle à distance, comme dans Archipelago, jusqu'à la première vraie malle (29/12/2026)
           *(["  malle_partout = 1,"] if portes_malle else []),
           # « Une fois de plus » : la DLL (v0.9.7.3+) retire les armes infinies et remet un départ normal
           f"  ufp = {1 if une_fois_de_plus else 0},",
           # zombie Forest (bonus One Dangerous Zombie) : retiré par la DLL sauf « forest = 1 » (18/12/2026)
           f"  forest = {1 if forest else 0},",
           # introduction passée (scènes marquées comme vues) : imposé par les portes aléatoires (18/12/2026)
           *(["  passer_intro = 1,"] if passer_intro else []),
           *(lignes_lua_portes(tirage_portes) if portes else []),
           # ennemis aléatoires (22/12/2026) : lignes ignorées par les DLL plus anciennes
           *melange_ennemis.lignes_lua(tirage), "  remplacements = {"]
    posees = [r for r in resultat if r["piece"] not in PIECES_SPECIALES and not r.get("examen")
              and not r.get("mobile")]
    inventaire = sorted((r for r in resultat if r["piece"] == PIECE_INVENTAIRE), key=lambda r: r["case"])
    malle = sorted((r for r in resultat if r["piece"] == PIECE_MALLE), key=lambda r: r["case"])
    for r in posees:
        emp = ", ".join("0x" + v.upper() for v in r["empreinte"])
        lua.append(f"    {{ piece = 0x{r['piece'].upper()}, empreinte = {{ {emp} }}, "
                   f"id = {r['nouveau']['id']}, qte = {r['nouveau']['quantite']}, "
                   f"ancien = {r['ancien']['id']} }},")   # DLL v0.9.8+ : ne remplace que l'objet d'origine
    lua.append("  },")
    # Modèles décoratifs (ex. fusil accroché au mur du salon) : le jeu les crée à part, à partir de l'id d'origine.
    # La DLL (v0.8.7+) remplace le modèle « ancien » de la pièce par le « nouveau ». Clé « salle » (et non
    # « piece ») : les DLL plus anciennes ignorent ces lignes. Une pièce où le même objet d'origine devient deux
    # objets différents est laissée de côté (on ne saurait pas quel modèle remplacer).
    decors = {}
    # objets examinés aussi (aquarium, 27/11/2026) : le leurre, l'hameçon et le spécimen montrés dans la pièce sont
    # peut-être des modèles décoratifs (à vérifier en jeu)
    for r in posees + [r for r in resultat if r.get("examen")]:
        cle = (r["piece"].upper(), r["ancien"]["id"])
        if r["ancien"]["id"] != r["nouveau"]["id"] and (r["piece"].lower(), r["ancien"]["id"]) not in DECORS_EXCLUS:
            decors.setdefault(cle, set()).add(r["nouveau"]["id"])
    lua.append("  decors = {")
    for (piece, ancien), nouveaux in sorted(decors.items()):
        if len(nouveaux) == 1:
            lua.append(f"    {{ salle = 0x{piece}, ancien = {ancien}, nouveau = {next(iter(nouveaux))} }},")
    lua += ["  },", "  mobiles = {"]
    for r in resultat:
        if r.get("mobile"):
            lua.append(f"    {{ mobile = 0x{r['piece'].upper()}, obj = 0x{r['mobile']:X}, ancien = {r['ancien']['id']}, "
                       f"id = {r['nouveau']['id']}, qte = {r['nouveau']['quantite']} }},")
    # secours du chien (voir PIECE_CHIEN) : seulement pour un objet important
    importants = ids_logique | IDS_ARMES | IDS_ARMES_BONUS
    for r in resultat:
        if (r["piece"].lower(), r["ancien"]["id"]) == (PIECE_CHIEN, ID_CHIEN) and r["nouveau"]["id"] in importants:
            lua.append(f"    {{ secours = 0x{PIECE_PLANTE_42.upper()}, id = {r['nouveau']['id']}, "
                       f"qte = {r['nouveau']['quantite']} }},")
    lua += ["  },", "  examens = {"]
    for piece, ancien, nouvel_id, qte in sortie["examens"]:
        lua.append(f"    {{ examen = 0x{piece.upper()}, ancien = {ancien}, id = {nouvel_id}, qte = {qte} }},")
    lua += ["  },", "  decalages = {"]
    for piece, ancien in sorted({(r["piece"].upper(), r["ancien"]["id"]) for r in posees
                                 if r["ancien"]["id"] != r["nouveau"]["id"]}):
        if (piece, ancien) in DECALAGES:
            lua.append(f"    {{ decalage = 0x{piece}, ancien = {ancien}, y = {DECALAGES[(piece, ancien)]} }},")
    # Malle de départ : toutes les cases (même inchangées), la DLL vérifie le contenu d'origine case par case.
    lua += ["  },", "  coffre = {"]
    coffre = {r["case"]: (r["ancien"]["id"], r["nouveau"]["id"], r["nouveau"]["quantite"]) for r in malle}
    if une_fois_de_plus and coffre:
        # « Une fois de plus » : la clé du placard est en case 1, le contenu de départ commence en case 2
        coffre = {case + 1: v for case, v in coffre.items()}
        coffre[0] = (ID_CLE_PLACARD, ID_CLE_PLACARD, 1)
    elif cle_placard:
        # La DLL ne touche à la malle que si chaque case listée a son contenu d'origine (nouvelle partie) : on liste
        # aussi les cases inchangées, puis la clé dans la première case vide (« ancien = 0 »). Dans une partie
        # « Une fois de plus », la clé est déjà en tête de malle : le contenu ne correspond pas, rien n'est ajouté.
        origine = lire_malle(fichier, personnage, difficulte)
        for c in origine:
            coffre.setdefault(c["case"], (c["id"], c["id"], c["quantite"]))
        if origine:
            coffre[len(origine)] = (0, ID_CLE_PLACARD, 1)
    for case, (ancien, nouvel_id, qte) in sorted(coffre.items()):
        lua.append(f"    {{ malle = {case}, ancien = {ancien}, id = {nouvel_id}, qte = {qte} }},")
    # Inventaire de départ (DLL v0.9.6+) : couteau remplacé, arme donnée ; nouvelle partie seulement.
    lua += ["  },", "  inventaire = {"]
    for r in inventaire:
        lua.append(f"    {{ inv = {r['case']}, ancien = {r['ancien']['id']}, id = {r['nouveau']['id']}, "
                   f"qte = {r['nouveau']['quantite']} }},")
    lua += ["  },", "  donner = {"]
    if depart and personnage != "Jill":      # Jill : l'arme remplace le pistolet (ligne « inv » ci-dessus)
        lua.append(f"    {{ depart = {depart['id']}, qte = {depart['quantite']} }},")
    lua += ["  },", "}"]
    fichier_lua = sortie_dir / f"{nom}.lua"
    fichier_lua.write_text("\n".join(lua) + "\n", encoding="utf-8")

    texte = texte_spoiler(sortie, langue)
    (sortie_dir / f"{nom}_spoiler.txt").write_text(texte, encoding="utf-8")
    if dire_spoiler:
        dire_spoiler(sortie)
    else:
        dire(texte)
    dire(Msg("gen_fichiers", dossier=sortie_dir.resolve(), a=f"{nom}.json", b=f"{nom}.lua", c=f"{nom}_spoiler.txt"))
    if installer:
        return installer_seed(fichier_lua, dossier_jeu, graine, armes_aleatoires, dire, langue, messages_differes=True)
    return True


def main():
    parser = argparse.ArgumentParser(description="Générateur de seeds du randomizer Resident Evil HD Remaster")
    parser.add_argument("graine", nargs="?", type=int, help="numéro de graine (au hasard si absent)")
    parser.add_argument("--armes-aleatoires", action="store_true",
                        help="mélange aussi le pistolet (Chris doit alors trouver son arme)")
    parser.add_argument("--objets-invisibles", action="store_true",
                        help="ne remplace les objets qu'au ramassage (par terre, on voit l'objet d'origine)")
    parser.add_argument("--armes-bonus", action="store_true",
                        help="Samurai Edge et lance-roquettes illimité à la place de deux objets (option Fun)")
    parser.add_argument("--fichier", default=FICHIER_PAR_DEFAUT, help="tableur de données")
    parser.add_argument("--personnage", default="Chris", choices=("Chris", "Jill"))
    parser.add_argument("--difficulte", default="Facile",
                        choices=("Très facile", "Facile", "Normal", "Difficile", "Real Survival"))
    parser.add_argument("--installer", action="store_true",
                        help=f"copie la seed dans le dossier du jeu sous le nom {NOM_SEED_JEU}")
    parser.add_argument("--dossier-jeu", help="dossier du jeu (sinon cherché dans les bibliothèques Steam)")
    args = parser.parse_args()

    graine = args.graine if args.graine is not None else tirer_graine()
    if not produire(graine, args.armes_aleatoires, args.fichier, ".", args.installer, args.dossier_jeu,
                    personnage=args.personnage, difficulte=args.difficulte,
                    objets_visibles=not args.objets_invisibles, armes_bonus=args.armes_bonus):
        sys.exit(1)


if __name__ == "__main__":
    main()

