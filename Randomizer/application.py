"""
Application du randomizer Resident Evil HD Remaster : génère et installe une seed en quelques clics.

Toute la logique est dans generateur_seed.py (partagée avec la ligne de commande) ; ce fichier ne fait
que l'interface. Les options pas encore prises en charge sont visibles mais grisées (« à venir »).

Lancer sans compiler :  python application.py
Construire le .exe   :  construire_exe.bat
"""
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
import tkinter as tk
import unicodedata
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from tkinter import font as tkfont

import client_archipelago
import generateur_seed as gen
import icones_jeu
import mise_a_jour
import progression
import textes
import modele_archipelago
import modeles_sol
import navigation_manette
import qualite_vie
import steam_raccourci

VERSION = "0.9.9.3.9"
TAILLE_BHD_EXE = 9640360
URL_DEPOT = "https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer"
# Crédits (onglet Info) : (pseudo, nom complet, profil GitHub)
AUTEURS = [("Jojo / Michiyo", "Delage Jordan", "https://github.com/Michiy0")]
# (pseudo, nom complet, petit mot à côté du pseudo — non traduit)
# (pseudo, nom, petit mot, rôle : clé de textes.py ou None)
TESTEURS = [("Nico", "De Oliveira Gomes Nicolas", "Number One Chris Fan", "role_releves"),
            ("Arver", "Arnaud L.", None, "role_releves")]   # relevé complet Chris / Très facile (09/12/2026)
# Très gros bêta-testeurs (tuile dorée, au-dessus des testeurs ; Jojo, 05/12/2026)
GRANDS_TESTEURS = [("Nefer", "Quentin B", None, "role_beta_releves")]   # bêta-test et beaucoup de relevés
SHA256_BHD_EXE = "39B840663E4B1A6835C60CBD176E4EE6C21B9197FC2C2DD733F2A7C36A0B429A"
NOM_APPLI = "Resident Evil HD Remaster Randomizer"
TITRE = f"{NOM_APPLI} v{VERSION}"
# vérification des mises à jour pendant que l'appli est ouverte (10 min depuis le 06/12/2026, 30 avant : trop long
# pour Nefer ; GitHub accepte 60 demandes par heure et par adresse sans compte)
VERIF_MAJ_MS = 10 * 60 * 1000
# Difficultés relevées par personnage (« type:difficulté » de l'onglet Personnage et difficulté) : Chris en Facile
# (nouvelle partie et « Une fois de plus »), Jill en Très facile (« III. Casual », relevé de Nefer, 04/12/2026)
# Chris Très facile (10/12/2026) : relevé d'Arver + malle vérifiée ; « Une fois de plus » comme en Facile (clé du
# placard en case 1, même contenu décalé), à confirmer à la première partie
# Normal et Difficile (Expert) RETIRÉS le 12/12/2026 (Jojo) : leurs données provisoires (tables de Benn, qui ne savent
# pas quels objets le jeu ne crée pas en Expert : 2 emplacements fantômes dans la West Wing Outer Stairway, partie de
# Jojo) attendent un vrai relevé. Les lignes restent dans le tableur ; à remettre ici une fois relevées.
DIFFICULTES_DISPO = {"Chris": ("nouvelle:Très facile", "ufp:Très facile", "nouvelle:Facile", "ufp:Facile"),
                     "Jill": ("nouvelle:Très facile", "ufp:Très facile")}
# Difficultés « provisoires » (06/12/2026) : objets repris des données du randomizer de Benn (et de notre relevé dans
# une autre difficulté), pas encore entièrement relevées
DIFFICULTES_PROVISOIRES = {"Chris": ("Normal", "Difficile"), "Jill": ("Normal", "Difficile")}
SOUS_WINDOWS = sys.platform == "win32"
# Appli Windows lancée par Proton / Wine (Steam Deck en mode Jeu, 28/11/2026) : pas de barre de titre non plus
SOUS_WINE = SOUS_WINDOWS and bool(os.environ.get("STEAM_COMPAT_DATA_PATH") or os.environ.get("WINEPREFIX")
                                  or gen.sous_wine())
# Le jeu tourne sous Proton sur Linux / Steam Deck : la DLL doit être préférée à celle de Proton.
OPTION_PROTON = 'WINEDLLOVERRIDES="xinput1_4=n,b" %command%'
# avec BhdTool (ou un autre mod en dinput8.dll), Proton doit charger aussi ce dinput8.dll
OPTION_PROTON_DINPUT8 = 'WINEDLLOVERRIDES="xinput1_4=n,b;dinput8=n,b" %command%'


def dossier_programme():
    """Dossier de l'exe (version compilée) ou du script."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent


def trouver_ressource(nom, sous_dossiers=("", "..", "../DLL", "DLL")):
    """Cherche d'abord à côté du programme (pour pouvoir mettre à jour les données sans recompiler),
    puis dans la copie embarquée dans l'exe."""
    base = dossier_programme()
    for s in sous_dossiers:
        p = (base / s / nom).resolve()
        if p.exists():
            return p
    embarque = getattr(sys, "_MEIPASS", None)
    if embarque and (Path(embarque) / nom).exists():
        return Path(embarque) / nom
    return None


_versions_verifiees = {}


def dll_a_jour(installee, fournie):
    """Vrai si la DLL du jeu est identique à celle livrée avec l'application (ou si on ne peut pas comparer)."""
    try:
        return fournie is None or Path(installee).read_bytes() == Path(fournie).read_bytes()
    except OSError:
        return True


def version_jeu_ok(dossier):
    """Vrai si bhd.exe est exactement la version prise en charge (taille puis SHA-256, mis en cache)."""
    import hashlib
    exe = Path(dossier) / "bhd.exe"
    try:
        etat = exe.stat()
    except OSError:
        return False
    cle = (str(exe), etat.st_size, etat.st_mtime)
    if cle not in _versions_verifiees:
        ok = etat.st_size == TAILLE_BHD_EXE
        if ok:
            h = hashlib.sha256()
            with open(exe, "rb") as f:
                for morceau in iter(lambda: f.read(1 << 20), b""):
                    h.update(morceau)
            ok = h.hexdigest().upper() == SHA256_BHD_EXE
        _versions_verifiees[cle] = ok
    return _versions_verifiees[cle]


# Boutons de la manette (masques XInput, comme la DLL : BoutonsMalle) et touches du clavier (codes Windows :
# ToucheMalle). Les touches sont lues par leur nom Tk (keysym), le même sous Windows et sous Linux.
BOUTONS_MANETTE = (("A", 0x1000), ("B", 0x2000), ("X", 0x4000), ("Y", 0x8000), ("LB", 0x100), ("RB", 0x200),
                   ("L3", 0x40), ("R3", 0x80), ("Select", 0x20), ("Start", 0x10), ("↑", 0x1), ("↓", 0x2),
                   ("←", 0x4), ("→", 0x8))
TOUCHES_SPECIALES = {"space": (0x20, "Espace / Space"), "Tab": (0x09, "Tab"), "Return": (0x0D, "Entrée / Enter"),
                     "BackSpace": (0x08, "⌫"), "Insert": (0x2D, "Insert"), "Delete": (0x2E, "Delete"),
                     "Home": (0x24, "Home"), "End": (0x23, "End"), "Prior": (0x21, "Page ↑"),
                     "Next": (0x22, "Page ↓"), "Left": (0x25, "←"), "Up": (0x26, "↑"), "Right": (0x27, "→"),
                     "Down": (0x28, "↓")}


def vk_depuis_keysym(keysym):
    """Code de touche Windows d'une touche Tk (None si elle n'est pas prise en charge)."""
    if len(keysym) == 1 and keysym.isascii() and keysym.isalnum():
        return ord(keysym.upper())
    if keysym.startswith("KP_") and keysym[3:].isdigit():
        return 0x60 + int(keysym[3:])
    if keysym[:1] == "F" and keysym[1:].isdigit() and 1 <= int(keysym[1:]) <= 24:
        return 0x6F + int(keysym[1:])
    return TOUCHES_SPECIALES.get(keysym, (None,))[0]


def nom_touche(vk):
    """Nom affiché d'un code de touche Windows."""
    if 0x30 <= vk <= 0x39 or 0x41 <= vk <= 0x5A:
        return chr(vk)
    if 0x60 <= vk <= 0x69:
        return f"Num {vk - 0x60}"
    if 0x70 <= vk <= 0x87:
        return f"F{vk - 0x6F}"
    for code, nom in TOUCHES_SPECIALES.values():
        if code == vk:
            return nom
    return f"0x{vk:02X}"


def lire_option_ini(dossier, cle):
    """Valeur d'une option de la section [Randomizer] de randomizer.ini (None si absente)."""
    ini = Path(dossier) / "randomizer.ini"
    if not ini.exists():
        return None
    section = False
    for ligne in ini.read_text(encoding="utf-8", errors="replace").splitlines():
        l = ligne.strip()
        if l.startswith("["):
            section = l.lower() == "[randomizer]"
        elif section and not l.startswith(";") and "=" in l and l.split("=", 1)[0].strip().lower() == cle.lower():
            return l.split("=", 1)[1].strip()
    return None


def ecrire_option_ini(dossier, cle, valeur):
    """Règle (ou retire si valeur est None) une option de [Randomizer] en gardant le reste du fichier."""
    ini = Path(dossier) / "randomizer.ini"
    lignes = ini.read_text(encoding="utf-8", errors="replace").splitlines() if ini.exists() else []
    if not any(l.strip().lower() == "[randomizer]" for l in lignes):
        lignes = ["[Randomizer]"] + lignes
    resultat, section, fait = [], False, False
    for ligne in lignes:
        l = ligne.strip()
        if l.startswith("["):
            if section and not fait and valeur is not None:
                resultat.append(f"{cle}={valeur}")
                fait = True
            section = l.lower() == "[randomizer]"
        elif section and not l.startswith(";") and "=" in l and l.split("=", 1)[0].strip().lower() == cle.lower():
            if valeur is not None and not fait:
                resultat.append(f"{cle}={valeur}")
                fait = True
            continue
        resultat.append(ligne)
    if section and not fait and valeur is not None:
        resultat.append(f"{cle}={valeur}")
    ini.write_text("\r\n".join(resultat) + "\r\n", encoding="utf-8", newline="")


def est_notre_dll(chemin):
    """Vrai si ce xinput1_4.dll est celui du randomizer (il contient le texte de son journal : nouveau nom depuis
    la v0.9.0, ancien nom avant)."""
    try:
        contenu = Path(chemin).read_bytes()
        return b"Resident Evil HD Remaster Randomizer" in contenu or b"Randomizer RE HD" in contenu
    except OSError:
        return False


# ---------------------------------------------------------------------- style
COULEURS = {
    "fond": "#15171c",        # fond de la fenêtre
    "carte": "#1e2128",       # fond des sections
    "bord": "#2c313b",
    "champ": "#262a33",       # champs de saisie, boutons secondaires
    "survol": "#313643",
    "texte": "#e7e9ee",
    "discret": "#8a909c",
    "lien": "#7fb2ff",        # liens cliquables (onglet Info)
    "grise": "#555b66",
    "accent": "#b3262e",      # rouge sombre
    "accent_survol": "#cf3540",
    "accent_presse": "#8f1d24",
    "ok": "#3fb97a",
    "alerte": "#ff5a5f",      # rouge vif (était orange #e0a43a ; joueur, 27/11/2026 : toutes les alertes en rouge)
    "danger": "#ff5a5f",      # rouge vif, lisible sur fond sombre (messages à ne pas manquer)
    "or": "#d4af37",          # cadre doré des très gros bêta-testeurs (onglet Info)
    "test": "#e0a43a",        # bouton des versions de test (pré-versions)
    "test_survol": "#f0b752",
    "journal": "#101216",
}
# Couleurs des objets dans le spoiler (generateur_seed.categorie_objet ; Jojo, 08/12/2026 : clés en doré)
COULEURS_OBJETS = {
    "cle": COULEURS["or"],
    "enigme": "#c39bff",
    "arme": "#ff6b6b",           # rouge, armes bonus comprises (Jojo, 08/12/2026)
    "soin": COULEURS["ok"],
    "munitions": COULEURS["lien"],
    "ruban": "#36d6e7",          # cyan (Jojo, 08/12/2026 : rubans à part)
    "defense": "#ff8fc7",        # rose : poignard, grenade aveuglante, batterie (autodéfense : une arme)
    "meme": "#ffffff",           # objet resté à sa place : blanc (Jojo, 08/12/2026)
}
POLICE = "Segoe UI"
# Les 5 vieilles clés de Chris (pièce de leur emplacement d'origine), dans l'ordre de la liste de l'appli
VIEILLES_CLES = ("109", "10e", "118", "209", "21c")


def _png(largeur, hauteur, pixels):
    """Encode une liste de pixels RGBA (0..255) en PNG, sans bibliothèque externe."""
    import base64
    import struct
    import zlib
    brut = b"".join(b"\x00" + bytes(v for p in pixels[y * largeur:(y + 1) * largeur] for v in p)
                    for y in range(hauteur))

    def bloc(type_, donnees):
        return struct.pack(">I", len(donnees)) + type_ + donnees + struct.pack(">I", zlib.crc32(type_ + donnees))
    png = (b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", largeur, hauteur, 8, 6, 0, 0, 0))
           + bloc(b"IDAT", zlib.compress(brut)) + bloc(b"IEND", b""))
    return base64.b64encode(png)


def _hex(couleur):
    return tuple(int(couleur[i:i + 2], 16) for i in (1, 3, 5))


def dessiner_indicateur(forme, remplissage, bord, coche=None, taille=18, marge=9):
    """Case (forme 'case') ou bouton radio (forme 'rond') lissés, avec coche ou point blanc."""
    def dist_rect(x, y, r=4.5):
        cx, cy, demi = taille / 2, taille / 2, taille / 2 - 1
        qx, qy = abs(x - cx) - (demi - r), abs(y - cy) - (demi - r)
        return (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** 0.5 + min(max(qx, qy), 0) - r

    def dist_rond(x, y, rayon=None):
        return ((x - taille / 2) ** 2 + (y - taille / 2) ** 2) ** 0.5 - (rayon or taille / 2 - 1)

    def dist_segment(x, y, a, b):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        return ((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2) ** 0.5

    forme_dist = dist_rect if forme == "case" else dist_rond
    rf, rb, blanc = _hex(remplissage), _hex(bord), (255, 255, 255)
    pixels = []
    for y in range(taille):
        for x in range(taille):
            px, py = x + 0.5, y + 0.5
            d = forme_dist(px, py)
            couverture = max(0.0, min(1.0, 0.5 - d))
            dans_bord = max(0.0, min(1.0, 0.5 - abs(d + 0.5)))      # anneau de 1 px sur le pourtour
            couleur = tuple(round(f * (1 - dans_bord) + b * dans_bord) for f, b in zip(rf, rb))
            if coche == "coche":
                s = taille / 18
                dc = min(dist_segment(px, py, (4.6 * s, 9.4 * s), (7.6 * s, 12.4 * s)),
                         dist_segment(px, py, (7.6 * s, 12.4 * s), (13.4 * s, 5.8 * s))) - 1.05 * s
                k = max(0.0, min(1.0, 0.5 - dc))
                couleur = tuple(round(c_ * (1 - k) + w * k) for c_, w in zip(couleur, blanc))
            elif coche == "point":
                k = max(0.0, min(1.0, 0.5 - dist_rond(px, py, taille / 2 - 5.5)))
                couleur = tuple(round(c_ * (1 - k) + w * k) for c_, w in zip(couleur, blanc))
            pixels.append(couleur + (round(255 * couverture),))
        pixels.extend([(0, 0, 0, 0)] * marge)          # espace transparent avant le texte
    return _png(taille + marge, taille, pixels)


def creer_indicateurs(racine, style):
    """Remplace les indicateurs « à l'ancienne » de clam par des cases et ronds lissés."""
    c = COULEURS
    if getattr(racine, "_images_style", None):        # déjà créés : le thème est simplement réappliqué
        return
    racine._images_style = images = {}
    for forme, nom_ttk, marque in (("case", "TCheckbutton", "coche"), ("rond", "TRadiobutton", "point")):
        variantes = {
            "vide": (c["champ"], "#4a505c", None),
            "survol": (c["survol"], "#5d6472", None),
            "plein": (c["accent"], c["accent"], marque),
            "plein_survol": (c["accent_survol"], c["accent_survol"], marque),
            "grise": (c["carte"], "#3a3f49", None),
            "grise_plein": ("#3a3f49", "#3a3f49", marque),
        }
        for cle, (remp, bord, m) in variantes.items():
            images[f"{forme}_{cle}"] = tk.PhotoImage(master=racine, data=dessiner_indicateur(forme, remp, bord, m))
        element = f"Moderne.{forme}.indicator"
        style.element_create(element, "image", images[f"{forme}_vide"],
                             ("disabled", "selected", images[f"{forme}_grise_plein"]),
                             ("disabled", images[f"{forme}_grise"]),
                             ("selected", "active", images[f"{forme}_plein_survol"]),
                             ("selected", images[f"{forme}_plein"]),
                             ("active", images[f"{forme}_survol"]),
                             border=0, sticky="w")
        disposition = [("Checkbutton.padding", {"sticky": "nswe", "children": [
            (element, {"side": "left", "sticky": ""}),
            ("Checkbutton.label", {"side": "left", "sticky": "w", "expand": "1"})]})]
        for nom in (nom_ttk, f"Fond.{nom_ttk}"):
            style.layout(nom, disposition)
        style.configure(nom_ttk, padding=(0, 4))


def dessiner_onglet(remplissage, barre=None, largeur=64, hauteur=48, rayon=7, ecart=3, epaisseur=3):
    """Onglet « carte » : coins du haut arrondis, bas droit, une bande transparente à droite (espace entre
    onglets) et, pour l'onglet actif, une barre de couleur en haut."""
    rf = _hex(remplissage)
    rb = _hex(barre) if barre else rf
    corps = largeur - ecart
    pixels = []
    for y in range(hauteur):
        for x in range(largeur):
            if x >= corps:
                pixels.append((0, 0, 0, 0))
                continue
            px, py = x + 0.5, y + 0.5
            # distance au rectangle à coins du haut arrondis
            cx = min(max(px, rayon), corps - rayon)
            d = ((px - cx) ** 2 + (py - rayon) ** 2) ** 0.5 - rayon if py < rayon else -1
            couverture = max(0.0, min(1.0, 0.5 - d))
            couleur = rb if py < epaisseur else rf
            pixels.append(couleur + (round(255 * couverture),))
    return _png(largeur, hauteur, pixels)


def dessiner_icone(nom, couleur, taille=16):
    """Petite icône au trait (style « outline ») dessinée en distances signées, sans bibliothèque :
    telechargement, de, oeil, coeur, info."""
    def seg(x, y, a, b):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        return ((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2) ** 0.5

    def cercle(x, y, cx, cy, r):
        return ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 - r

    def rrect(x, y, x0, y0, x1, y1, r):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
        qx, qy = abs(x - cx) - hx, abs(y - cy) - hy
        return (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** 0.5 + min(max(qx, qy), 0) - r

    def triangle(x, y, a, b, c_):
        d = min(seg(x, y, a, b), seg(x, y, b, c_), seg(x, y, c_, a))
        def cote(p, q):
            return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
        s1, s2, s3 = cote(a, b), cote(b, c_), cote(c_, a)
        dedans = (s1 >= 0 and s2 >= 0 and s3 >= 0) or (s1 <= 0 and s2 <= 0 and s3 <= 0)
        return -d if dedans else d

    trait = 0.75                                     # demi-épaisseur du trait (1,5 px)

    def distance(x, y):
        if nom == "telechargement":
            return min(seg(x, y, (8, 2.5), (8, 10.5)), seg(x, y, (4.5, 7.5), (8, 11)), seg(x, y, (11.5, 7.5), (8, 11)),
                       seg(x, y, (2.5, 13.5), (13.5, 13.5))) - trait
        if nom == "de":
            return min(abs(rrect(x, y, 2, 2, 14, 14, 3)) - trait, cercle(x, y, 5.5, 5.5, 1.25),
                       cercle(x, y, 8, 8, 1.25), cercle(x, y, 10.5, 10.5, 1.25))
        if nom == "oeil":
            # amande : intersection de deux grands cercles, plus la pupille
            amande = max(cercle(x, y, 8, 13.5, 9), cercle(x, y, 8, 2.5, 9))
            return min(abs(amande) - trait, cercle(x, y, 8, 8, 2.1))
        if nom == "coeur":
            coeur = min(cercle(x, y, 5.4, 6.2, 3.1), cercle(x, y, 10.6, 6.2, 3.1),
                        triangle(x, y, (2.45, 7.2), (13.55, 7.2), (8, 13.6)))
            return abs(coeur) - trait
        if nom == "reseau":
            return min(seg(x, y, (4, 11.5), (8, 4.5)) - trait * 0.8, seg(x, y, (8, 4.5), (12, 11.5)) - trait * 0.8,
                       seg(x, y, (4, 11.5), (12, 11.5)) - trait * 0.8,
                       cercle(x, y, 8, 4.5, 2.4), cercle(x, y, 4, 11.5, 2.4), cercle(x, y, 12, 11.5, 2.4))
        if nom == "info":
            return min(abs(cercle(x, y, 8, 8, 6.3)) - trait, cercle(x, y, 8, 5.2, 1.0),
                       seg(x, y, (8, 7.6), (8, 11.3)) - trait)
        if nom == "reglages":                        # onglet « Qualité de vie » : trois curseurs
            rails = min(seg(x, y, (2.5, 4), (13.5, 4)), seg(x, y, (2.5, 8), (13.5, 8)),
                        seg(x, y, (2.5, 12), (13.5, 12))) - trait * 0.7
            boutons = min(cercle(x, y, 5.5, 4, 1.9), cercle(x, y, 10.5, 8, 1.9), cercle(x, y, 7, 12, 1.9))
            return min(rails, boutons)
        if nom == "ampoule":                         # onglet « Indices »
            return min(abs(cercle(x, y, 8, 6.2, 4.3)) - trait, seg(x, y, (6.2, 11.6), (9.8, 11.6)) - trait,
                       seg(x, y, (6.8, 13.9), (9.2, 13.9)) - trait)
        return 99

    r, g, b = _hex(couleur)
    pixels = []
    for y in range(taille):
        for x in range(taille):
            # 4 échantillons par pixel pour un bord lisse
            cov = sum(max(0.0, min(1.0, 0.5 - distance(x + dx, y + dy) * 1.0))
                      for dx in (0.25, 0.75) for dy in (0.25, 0.75)) / 4
            pixels.append((r, g, b, round(255 * cov)))
    return _png(taille, taille, pixels)


def creer_icones_onglets(racine):
    """Icônes des onglets, une image par état : gris (normal), blanc (actif / survol), gris foncé (grisé).
    Renvoie {nom: spécification d'image ttk}."""
    c = COULEURS
    if getattr(racine, "_icones_onglets", None):
        return racine._icones_onglets
    garde, specs = [], {}
    for nom in ("telechargement", "de", "oeil", "ampoule", "reglages", "reseau", "coeur", "info"):
        normal, blanc, grise = (tk.PhotoImage(master=racine, data=dessiner_icone(nom, coul))
                                for coul in (c["discret"], "#ffffff", c["grise"]))
        garde += [normal, blanc, grise]
        specs[nom] = (normal, "disabled", grise, "selected", blanc, "active", blanc)
    racine._icones_garde = garde
    racine._icones_onglets = specs
    return specs


def creer_onglets(racine, style):
    """Onglets façon intercalaires (style « G ») : l'actif est rouge, posé sur un trait rouge."""
    c = COULEURS
    if getattr(racine, "_images_onglets", None):       # déjà créés : le thème est simplement réappliqué
        return
    racine._images_onglets = im = {
        "normal": tk.PhotoImage(master=racine, data=dessiner_onglet(c["carte"])),
        "survol": tk.PhotoImage(master=racine, data=dessiner_onglet(c["survol"])),
        "actif": tk.PhotoImage(master=racine, data=dessiner_onglet(c["accent"])),
        "actif_survol": tk.PhotoImage(master=racine, data=dessiner_onglet(c["accent_survol"])),
        "grise": tk.PhotoImage(master=racine, data=dessiner_onglet("#191b20")),
    }
    # bas de la rangée d'onglets : un trait rouge, sur lequel l'onglet actif se pose
    # (image assez grande : Tk recopie le centre en mosaïque sur toute la page, une petite image = des milliers
    # de copies à chaque affichage et des onglets qui rament)
    cote = 256
    haut, bas = _hex(c["accent"]) + (255,), _hex(c["fond"]) + (255,)
    ligne = [haut if y < 3 else bas for y in range(cote) for _ in range(cote)]
    im["ligne"] = tk.PhotoImage(master=racine, data=_png(cote, cote, ligne))
    style.element_create("Intercalaire.tab", "image", im["normal"],
                         ("disabled", im["grise"]), ("selected", "active", im["actif_survol"]),
                         ("selected", im["actif"]), ("active", im["survol"]),
                         border=(10, 8, 13, 2), sticky="nsew")
    style.element_create("Intercalaire.client", "image", im["ligne"], border=(0, 3, 0, 0), sticky="nsew")
    # sous-onglets (« Générer une seed ») : même dessin, image plus basse (ttk ne rétrécit pas une image sous sa
    # taille : avec l'image de 48 px, les sous-onglets avaient du vide sous le texte)
    for cle, couleur in (("normal", c["carte"]), ("survol", c["survol"]), ("actif", c["accent"]),
                         ("actif_survol", c["accent_survol"]), ("grise", "#191b20")):
        im["sous_" + cle] = tk.PhotoImage(master=racine, data=dessiner_onglet(couleur, hauteur=24, rayon=6))
    style.element_create("SousIntercalaire.tab", "image", im["sous_normal"],
                         ("disabled", im["sous_grise"]), ("selected", "active", im["sous_actif_survol"]),
                         ("selected", im["sous_actif"]), ("active", im["sous_survol"]),
                         border=(10, 6, 13, 2), sticky="nsew")


def appliquer_style(racine):
    c = COULEURS
    racine.configure(bg=c["fond"])
    s = ttk.Style(racine)
    s.theme_use("clam")
    s.configure(".", background=c["fond"], foreground=c["texte"], font=(POLICE, 10),
                bordercolor=c["bord"], lightcolor=c["bord"], darkcolor=c["bord"],
                troughcolor=c["champ"], focuscolor=c["accent"], selectbackground=c["accent"],
                selectforeground="#ffffff", insertcolor=c["texte"])
    s.map(".", foreground=[("disabled", c["grise"])])

    s.configure("TFrame", background=c["fond"])
    s.configure("Carte.TFrame", background=c["carte"], relief="solid", borderwidth=1)
    s.configure("Or.TFrame", background=c["carte"], relief="solid", borderwidth=2,
                bordercolor=c["or"], lightcolor=c["or"], darkcolor=c["or"])
    s.configure("SectionOr.TLabel", background=c["carte"], font=(POLICE, 9, "bold"), foreground=c["or"])
    s.configure("TLabel", background=c["fond"])
    s.configure("Carte.TLabel", background=c["carte"])
    s.configure("Titre.TLabel", font=(POLICE, 20, "bold"), foreground="#ffffff")
    s.configure("SousTitre.TLabel", font=(POLICE, 10), foreground=c["discret"])
    s.configure("Section.TLabel", background=c["carte"], font=(POLICE, 9, "bold"), foreground=c["discret"])
    s.configure("SectionRouge.TLabel", background=c["carte"], font=(POLICE, 10, "bold"), foreground=c["alerte"])
    s.configure("Note.TLabel", background=c["carte"], font=(POLICE, 9), foreground=c["discret"])
    s.configure("NotePage.TLabel", background=c["fond"], font=(POLICE, 10), foreground=c["discret"])
    s.configure("AlertePage.TLabel", background=c["fond"], font=(POLICE, 10, "bold"), foreground=c["alerte"])
    s.configure("Nom.TLabel", background=c["carte"], font=(POLICE, 11, "bold"), foreground=c["texte"])
    s.configure("Point.TLabel", background=c["carte"], font=(POLICE, 10, "bold"), foreground=c["texte"])
    s.configure("ToucheOr.TLabel", background=c["carte"], font=(POLICE, 13, "bold"), foreground=c["or"])
    s.configure("OkGras.TLabel", background=c["carte"], font=(POLICE, 10, "bold"), foreground=c["ok"])
    s.configure("Mot.TLabel", background=c["carte"], font=(POLICE, 10), foreground=c["discret"])
    s.configure("Emoji.TLabel", background=c["carte"], font=("Segoe UI Emoji", 13), foreground=c["texte"])
    s.configure("Lien.TLabel", background=c["carte"], font=(POLICE, 10, "underline"), foreground=c["lien"])
    for nom, couleur in (("Ok", c["ok"]), ("Neutre", c["discret"]), ("Alerte", c["alerte"]), ("Danger", c["danger"])):
        s.configure(f"{nom}.TLabel", background=c["carte"], foreground=couleur, font=(POLICE, 10))

    for nom in ("TCheckbutton", "TRadiobutton"):
        s.configure(nom, background=c["carte"], indicatorbackground=c["champ"],
                    indicatorforeground="#ffffff", indicatorrelief="flat", indicatormargin=(0, 0, 8, 0),
                    upperbordercolor=c["bord"], lowerbordercolor=c["bord"], padding=(0, 3))
        s.map(nom, background=[("active", c["carte"])],
              indicatorbackground=[("disabled", c["carte"]), ("selected", c["accent"]),
                                   ("active", c["survol"])],
              foreground=[("disabled", c["grise"])])
    creer_indicateurs(racine, s)
    s.configure("Fond.TCheckbutton", background=c["fond"])
    s.map("Fond.TCheckbutton", background=[("active", c["fond"])])
    for nom in ("TCheckbutton", "TRadiobutton", "Fond.TCheckbutton"):
        s.configure(nom, padding=(0, 4))

    s.configure("TEntry", fieldbackground=c["champ"], foreground=c["texte"], padding=(8, 6),
                bordercolor=c["bord"], lightcolor=c["champ"], darkcolor=c["champ"])
    s.map("TEntry", bordercolor=[("focus", c["accent"])], lightcolor=[("focus", c["accent"])])

    s.configure("TButton", background=c["champ"], foreground=c["texte"], padding=(14, 7),
                borderwidth=1, bordercolor=c["bord"], lightcolor=c["champ"], darkcolor=c["champ"],
                focusthickness=0, relief="flat")
    s.map("TButton", background=[("disabled", c["carte"]), ("pressed", c["fond"]), ("active", c["survol"])],
          lightcolor=[("active", c["survol"])], darkcolor=[("active", c["survol"])],
          foreground=[("disabled", c["grise"])])
    s.configure("Accent.TButton", background=c["accent"], foreground="#ffffff", bordercolor=c["accent"],
                lightcolor=c["accent"], darkcolor=c["accent"], font=(POLICE, 11, "bold"), padding=(26, 10))
    # boutons de l'en-tête (Jojo, 06/12/2026) : plus petits, tous de la même hauteur (voir aussi fill="y")
    s.configure("Maj.Accent.TButton", font=(POLICE, 9, "bold"), padding=(10, 2))   # bouton de mise à jour (en-tête)
    # bouton rouge compact (Enregistrer de l'onglet Qualité de vie ; Jojo, 07/12/2026 : le grand était trop gros)
    s.configure("Petit.Accent.TButton", font=(POLICE, 10, "bold"), padding=(16, 5))
    # boutons de la tuile du bas (Lancer le jeu, Ajouter à Steam) : un peu plus grands que le compact
    s.configure("Pied.Accent.TButton", font=(POLICE, 10, "bold"), padding=(20, 8))
    s.configure("Pied.TButton", font=(POLICE, 10, "bold"), padding=(18, 8))
    s.configure("Pied.Danger.TButton", font=(POLICE, 10, "bold"), padding=(18, 8), foreground="#f08a8f")
    # version de test (pré-version) : bouton orange, pour ne pas la confondre avec une version stable
    s.configure("MajTest.TButton", background=c["test"], foreground="#15171c", bordercolor=c["test"],
                lightcolor=c["test"], darkcolor=c["test"], font=(POLICE, 9, "bold"), padding=(10, 2))
    s.map("MajTest.TButton", background=[("disabled", c["champ"]), ("active", c["test_survol"])],
          lightcolor=[("active", c["test_survol"])], darkcolor=[("active", c["test_survol"])],
          bordercolor=[("active", c["test_survol"])])
    s.configure("Actualiser.TButton", font=(POLICE, 10), padding=(6, 2))
    # sélecteur « Stable | Test » de l'en-tête (Jojo, 06/12/2026) : même hauteur que ⟳ ; choix actif éclairé
    # (gris clair pour Stable, orange comme le bouton des versions de test pour Test)
    for nom, fond, texte, survol in (("Segment", c["champ"], c["discret"], c["survol"]),
                                     ("SegmentStable", "#4a505c", "#ffffff", "#565d6a"),
                                     ("SegmentTest", c["test"], "#15171c", c["test_survol"])):
        s.configure(f"{nom}.TButton", background=fond, foreground=texte, bordercolor=fond, lightcolor=fond,
                    darkcolor=fond, font=(POLICE, 9, "bold"), padding=(10, 2))
        s.map(f"{nom}.TButton", background=[("active", survol)], lightcolor=[("active", survol)],
              darkcolor=[("active", survol)], bordercolor=[("active", survol)], foreground=[("active", texte)])
    # boutons des fenêtres d'alerte : même police et même marge pour le bouton rouge et le bouton gris
    s.configure("Dialogue.Accent.TButton", font=(POLICE, 10, "bold"), padding=(16, 8))
    s.configure("Dialogue.TButton", font=(POLICE, 10, "bold"), padding=(16, 8))
    s.map("Accent.TButton",
          background=[("disabled", c["champ"]), ("pressed", c["accent_presse"]), ("active", c["accent_survol"])],
          lightcolor=[("active", c["accent_survol"])], darkcolor=[("active", c["accent_survol"])],
          bordercolor=[("active", c["accent_survol"])])
    s.configure("Danger.TButton", foreground="#f08a8f")
    # barre de défilement fine, sans flèches
    s.layout("Mince.Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
        ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
    s.configure("Mince.Vertical.TScrollbar", background=c["survol"], troughcolor=c["journal"], borderwidth=0,
                bordercolor=c["journal"], lightcolor=c["survol"], darkcolor=c["survol"], arrowsize=8,
                gripcount=0, width=8 if SOUS_WINDOWS else 14)
    s.map("Mince.Vertical.TScrollbar", background=[("active", "#4a505c")],
          lightcolor=[("active", "#4a505c")], darkcolor=[("active", "#4a505c")])
    # onglets façon intercalaires : coins du haut arrondis, l'actif rouge posé sur un trait rouge, icônes
    creer_onglets(racine, s)
    s.configure("TNotebook", background=c["fond"], borderwidth=0, tabmargins=(0, 0, 0, 0))
    s.layout("TNotebook", [("Intercalaire.client", {"sticky": "nswe"})])
    s.layout("TNotebook.Tab", [("Intercalaire.tab", {"sticky": "nswe", "children": [
        ("Notebook.padding", {"side": "top", "sticky": "nswe", "children": [
            ("Notebook.label", {"side": "top", "sticky": ""})]})]})])
    s.configure("TNotebook.Tab", compound="left")
    s.configure("TNotebook.Tab", background=c["fond"], foreground=c["discret"], padding=(10, 8, 7, 6),
                font=(POLICE, 10, "bold"))
    s.map("TNotebook.Tab", foreground=[("disabled", c["grise"]), ("selected", "#ffffff"), ("active", c["texte"])],
          expand=[("selected", (0, 0, 0, 0))], padding=[("selected", (10, 8, 7, 6))])
    # sous-onglets de « Générer une seed » : mêmes intercalaires, plus petits
    s.configure("Sous.TNotebook", background=c["fond"], borderwidth=0, tabmargins=(0, 0, 0, 0))
    s.layout("Sous.TNotebook", [("Intercalaire.client", {"sticky": "nswe"})])
    s.layout("Sous.TNotebook.Tab", [("SousIntercalaire.tab", {"sticky": "nswe", "children": [
        ("Notebook.padding", {"side": "top", "sticky": "nswe", "children": [
            ("Notebook.label", {"side": "top", "sticky": ""})]})]})])
    s.configure("Sous.TNotebook.Tab", background=c["fond"], foreground=c["discret"], padding=(12, 4, 10, 3),
                font=(POLICE, 9, "bold"))
    s.map("Sous.TNotebook.Tab", foreground=[("disabled", c["grise"]), ("selected", "#ffffff"), ("active", c["texte"])],
          expand=[("selected", (0, 0, 0, 0))], padding=[("selected", (12, 4, 10, 3))])
    # liste déroulante (sélecteur de langue)
    s.configure("TCombobox", fieldbackground=c["champ"], background=c["champ"], foreground=c["texte"],
                arrowcolor=c["texte"], bordercolor=c["bord"], lightcolor=c["champ"], darkcolor=c["champ"],
                padding=(8, 4))
    # grisée : fond de la carte, texte et flèche gris foncé (Jojo, 07/12/2026 : on ne voyait pas qu'elle l'était)
    s.map("TCombobox", fieldbackground=[("disabled", c["carte"]), ("readonly", c["champ"])],
          foreground=[("disabled", c["grise"]), ("readonly", c["texte"])],
          selectbackground=[("disabled", c["carte"]), ("readonly", c["champ"])],
          selectforeground=[("disabled", c["grise"]), ("readonly", c["texte"])],
          background=[("disabled", c["carte"]), ("active", c["survol"])],
          arrowcolor=[("disabled", c["grise"])],
          bordercolor=[("disabled", c["bord"]), ("focus", c["accent"])])
    racine.option_add("*TCombobox*Listbox.background", c["champ"])
    racine.option_add("*TCombobox*Listbox.foreground", c["texte"])
    racine.option_add("*TCombobox*Listbox.selectBackground", c["accent"])
    racine.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
    racine.option_add("*TCombobox*Listbox.font", (POLICE, 10))


# Polices candidates, de la préférée à la plus courante (Windows puis Linux / Steam Deck)
CANDIDATES_POLICES = {
    "base": ("Segoe UI", "Noto Sans", "Cantarell", "DejaVu Sans", "Helvetica"),
    "ja": ("Yu Gothic UI", "Noto Sans CJK JP", "Noto Sans JP", "IPAGothic", "Droid Sans Fallback", "Helvetica"),
    "zh": ("Microsoft YaHei UI", "Noto Sans CJK SC", "Noto Sans SC", "WenQuanYi Micro Hei", "Droid Sans Fallback",
           "Helvetica"),
    "mono": ("Consolas", "DejaVu Sans Mono", "Noto Sans Mono", "Liberation Mono", "Courier"),
}
POLICE_MONO = "Consolas"


def premiere_police(candidates):
    """Première police installée de la liste (la dernière, générique, sinon)."""
    try:
        installees = set(tkfont.families())
    except tk.TclError:
        installees = set()
    return next((p for p in candidates if p in installees), candidates[-1])


def choisir_police(langue):
    """Polices de l'interface : une police avec idéogrammes pour le japonais et le chinois."""
    global POLICE, POLICE_MONO
    POLICE = premiere_police(CANDIDATES_POLICES.get(langue if langue in ("ja", "zh") else "base"))
    POLICE_MONO = premiere_police(CANDIDATES_POLICES["mono"])


def ouvrir(chemin):
    """Ouvre un fichier ou un dossier avec le programme du système."""
    if SOUS_WINDOWS:
        os.startfile(chemin)
    else:
        subprocess.Popen(["xdg-open", str(chemin)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def fichier_preferences():
    """Préférences de l'appli. Dossier renommé en v0.9.0 : l'ancien fichier (RandomizerREHD) est recopié
    une fois dans le nouveau dossier, pour garder la langue choisie."""
    if os.environ.get("APPDATA"):
        base = Path(os.environ["APPDATA"])
    else:                                       # Linux : ~/.config
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    fichier = base / "ResidentEvilHDRemasterRandomizer" / "preferences.ini"
    ancien = base / "RandomizerREHD" / "preferences.ini"
    if not fichier.exists() and ancien.exists():
        try:
            fichier.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ancien, fichier)
        except OSError:
            return ancien
    return fichier


def lire_preferences():
    """Préférences enregistrées (« clé=valeur » par ligne) : langue, versions_test…"""
    prefs = {}
    try:
        for ligne in fichier_preferences().read_text(encoding="utf-8").splitlines():
            if "=" in ligne:
                cle, valeur = ligne.split("=", 1)
                prefs[cle.strip()] = valeur.strip()
    except OSError:
        pass
    return prefs


def enregistrer_preference(cle, valeur):
    """Enregistre une préférence en gardant les autres."""
    prefs = lire_preferences()
    prefs[cle] = str(valeur)
    try:
        f = fichier_preferences()
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("".join(f"{k}={v}\n" for k, v in prefs.items()), encoding="utf-8")
    except OSError:
        pass                        # préférence perdue, sans gravité


def lire_langue():
    """Préférence enregistrée : « auto » (langue de Windows) ou un code de langue. « auto » par défaut."""
    code = lire_preferences().get("langue", "auto")
    return code if code == "auto" or code in textes.LANGUES else "auto"


def langue_effective(preference):
    """Langue réellement utilisée : la langue de Windows si « auto » (anglais si elle n'est pas proposée)."""
    return textes.langue_systeme() if preference == "auto" else preference


def enregistrer_langue(code):
    enregistrer_preference("langue", code)


class Infobulle:
    """Petite bulle d'aide qui apparaît au survol d'un widget."""

    def __init__(self, widget, texte):
        self.widget, self.texte, self.bulle = widget, texte, None
        widget.bind("<Enter>", self.montrer, add="+")
        widget.bind("<Leave>", self.cacher, add="+")

    def montrer(self, _=None):
        """Bulle dessinée DANS la fenêtre de l'appli (étiquette posée par-dessus), pas dans une fenêtre à part :
        sur Steam Deck en mode Jeu, gamescope prenait la petite fenêtre de la bulle pour une nouvelle fenêtre et
        recadrait tout l'affichage (Jojo, 08/12/2026 : appli décalée, bande noire). La bulle reste toujours entière
        dans la fenêtre (les longs textes passent à la ligne)."""
        if self.bulle or not self.texte:
            return
        fenetre = self.widget.winfo_toplevel()
        largeur_fenetre = fenetre.winfo_width()
        self.bulle = tk.Label(fenetre, text=self.texte, bg=COULEURS["carte"], fg=COULEURS["texte"], padx=8, pady=4,
                              relief="solid", borderwidth=1, font=(POLICE, 9), justify="left",
                              wraplength=max(200, min(520, largeur_fenetre - 40)))
        self.bulle.update_idletasks()
        l, h = self.bulle.winfo_reqwidth(), self.bulle.winfo_reqheight()
        x = self.widget.winfo_rootx() - fenetre.winfo_rootx()
        y = self.widget.winfo_rooty() - fenetre.winfo_rooty()
        x = max(4, min(x, largeur_fenetre - l - 4))                     # jamais hors de la fenêtre
        y = y - h - 6 if y - h - 6 >= 4 else y + self.widget.winfo_height() + 6   # au-dessus, sinon en dessous
        self.bulle.place(x=x, y=y)
        self.bulle.lift()

    def cacher(self, _=None):
        if self.bulle:
            self.bulle.destroy()
            self.bulle = None


class Defilable(ttk.Frame):
    """Zone qui défile verticalement quand son contenu dépasse (petits écrans, Steam Deck 1280×800).
    Le contenu se place dans .interieur ; la barre n'apparaît que si elle sert."""

    def __init__(self, parent):
        super().__init__(parent)
        self.toile = tk.Canvas(self, bg=COULEURS["fond"], highlightthickness=0, borderwidth=0,
                               yscrollincrement=24)
        self.barre = ttk.Scrollbar(self, orient="vertical", style="Mince.Vertical.TScrollbar",
                                   command=self.toile.yview)
        self.interieur = ttk.Frame(self.toile)
        self._fenetre = self.toile.create_window(0, 0, window=self.interieur, anchor="nw")
        self.toile.configure(yscrollcommand=self._regler_barre)
        self.toile.pack(side="left", fill="both", expand=True)
        self.interieur.bind("<Configure>", lambda _: self.toile.configure(scrollregion=self.toile.bbox("all")))
        self.toile.bind("<Configure>", lambda e: self.toile.itemconfigure(self._fenetre, width=e.width))

    def _regler_barre(self, debut, fin):
        self.barre.set(debut, fin)
        utile = float(debut) > 0 or float(fin) < 1
        if utile and not self.barre.winfo_ismapped():
            self.barre.pack(side="right", fill="y", padx=(6, 0), before=self.toile)
        elif not utile and self.barre.winfo_ismapped():
            self.barre.pack_forget()

    def defiler(self, pas):
        if self.toile.yview() != (0.0, 1.0):
            self.toile.yview_scroll(pas, "units")


def barre_titre_sombre(fenetre):
    """Barre de titre sombre sous Windows 10/11 (sans effet ailleurs)."""
    try:
        import ctypes
        fenetre.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(fenetre.winfo_id())
        valeur = ctypes.c_int(1)
        for attribut in (20, 19):          # DWMWA_USE_IMMERSIVE_DARK_MODE (récent, puis ancien)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attribut, ctypes.byref(valeur), 4) == 0:
                break
    except Exception:
        pass


class Application(tk.Tk):
    def __init__(self):
        if SOUS_WINDOWS:
            # Identité propre dans la barre des tâches (Jojo, 07/12/2026 : lancée par pythonw, l'appli y montrait
            # l'icône de Python) ; à faire AVANT de créer la fenêtre.
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Michiy0.ResidentEvilHDRandomizer")
            except (OSError, AttributeError):
                pass
        super().__init__()
        # cachée pendant sa construction, montrée d'un coup à la fin (Jojo, 08/12/2026 : à l'ouverture, les textes
        # s'affichaient par morceaux, avec des rectangles noirs)
        self.withdraw()
        self.title(TITRE)
        # taille adaptée à l'écran : le Steam Deck (1280×800, barre des tâches comprise) laisse ~720 px
        largeur_ecran, hauteur_ecran = self.winfo_screenwidth(), self.winfo_screenheight()
        self.minsize(640, 480)
        self.geometry(f"{min(1140, largeur_ecran - 40)}x{min(950, hauteur_ecran - 80)}")
        icone = trouver_ressource("icone.ico" if SOUS_WINDOWS else "icone.png", ("",))
        if icone:
            try:
                if SOUS_WINDOWS:
                    self.iconbitmap(default=str(icone))   # barre de titre et barre des tâches
                    self.icones_nettes(icone)
                else:
                    self._icone = tk.PhotoImage(file=str(icone))
                    self.iconphoto(True, self._icone)
            except tk.TclError:
                pass
        self.preference_langue = lire_langue()                 # « auto » ou un code de langue
        self.langue = tk.StringVar(value=langue_effective(self.preference_langue))
        choisir_police(self.langue.get())
        appliquer_style(self)
        self.donnees = trouver_ressource(gen.FICHIER_PAR_DEFAUT)
        self.dll = trouver_ressource("xinput1_4.dll")

        self.personnage = tk.StringVar(value="Chris")
        self.difficulte = tk.StringVar(value="Facile")
        # type de partie : nouvelle partie (questionnaire) ou « Une fois de plus » (jeu déjà terminé) ; un seul
        # choix pour les deux colonnes de l'onglet (valeur « type:difficulté »), qui donne difficulte et ufp
        self.choix_partie = tk.StringVar(value="nouvelle:Facile")
        self.ufp = tk.BooleanVar(value=False)
        self.armes = tk.BooleanVar(value=False)
        self.visibles = tk.BooleanVar(value=True)              # objets visibles par terre et dans l'aperçu
        self.malle = tk.BooleanVar(value=True)                 # malle de départ mélangée avec les autres objets
        self.bouteilles = tk.BooleanVar(value=False)           # Jill : bouteilles vides (V-JOLT) mélangées
        self.bouteilles_avant = tk.BooleanVar(value=False)     # Jill : bouteilles vides avant la Plante 42 (logique)
        self.couteau = tk.BooleanVar(value=False)              # couteau de départ mélangé (risque : partir sans arme)
        self.cle_placard = tk.BooleanVar(value=False)          # clé du placard (costumes) dans la malle de départ
        # une case par arme de base (cochées par défaut, sauf celles pas encore relevées) ; visibles seulement avec « Armes aléatoires »
        self.arme_depart = tk.BooleanVar(value=True)           # une arme toujours au pistolet du hall
        self.armes_cochees = {cle: tk.BooleanVar(value=id_arme is not None) for cle, id_arme, _ in gen.ARMES}
        self.cles = tk.BooleanVar(value=False)
        self.enigmes = tk.BooleanVar(value=False)              # objets d'énigme mélangés (logique)
        self.gourde = tk.BooleanVar(value=False)               # gourde mélangée (catégorie à part)
        self.gourde_remplie = tk.BooleanVar(value=False)       # gourde reçue déjà pleine (2 charges)
        # une case par clé / objet d'énigme (cochés par défaut) ; visibles seulement quand l'option est cochée
        self.cles_cochees = {i: tk.BooleanVar(value=True) for i, _ in gen.logique_cles.CLES_CHOIX}
        self.enigmes_cochees = {i: tk.BooleanVar(value=True) for i, _ in gen.logique_cles.ENIGMES_CHOIX}
        # disques MO (joueur, 26/11/2026) : une case « Disque MO » qui déplie le choix des 3 disques
        self.disques_mo = tk.BooleanVar(value=True)
        # vieilles clés (joueur, 28/11/2026) : une case « Vieille clé » qui déplie le choix des 5 vieilles clés
        self.vieilles_cochees = {p: tk.BooleanVar(value=True) for p in VIEILLES_CLES}
        self.sans_logique = tk.BooleanVar(value=False)         # « Pour les fous » : clés et objets d'énigme sans logique
        self.fin_garantie = tk.BooleanVar(value=False)         # « Pour les fous » : seule la fin est garantie
        self.serre_dangereuse = tk.BooleanVar(value=False)     # « Pour les fous » : objets importants dans la serre
        self.fusees = tk.BooleanVar(value=False)               # « Pour les fous » : fusées de signalisation mélangées
        self.embleme_dore = tk.BooleanVar(value=False)         # « Pour les fous » : emblème doré mélangé
        self.lance_flammes = tk.BooleanVar(value=False)        # « Pour les fous » : lance-flammes mélangé (Chris)
        self.autodefense = tk.BooleanVar(value=False)          # « Pour les fous » : autodéfense au départ possible
        self.capsule = tk.BooleanVar(value=False)              # « Fun » : capsule de carburant pleine au ramassage
        self.ennemis = tk.BooleanVar(value=False)              # option à venir (grisée)
        self.portes = tk.BooleanVar(value=False)               # option à venir (grisée)
        self.armes_bonus = tk.BooleanVar(value=False)          # option « Fun » : Samurai Edge + lance-roquettes
        self.bonus_coches = {ident: tk.BooleanVar(value=True) for _, ident, _ in gen.ARMES_BONUS}
        self.graine = tk.StringVar(value=str(gen.tirer_graine()))
        jeu = gen.trouver_dossier_jeu()
        self.dossier_jeu = tk.StringVar(value=str(jeu) if jeu else "")
        self.installer = tk.BooleanVar(value=True)
        self.afficher_spoiler = tk.BooleanVar(value=False)
        self.recherche_spoiler = tk.StringVar()              # filtre du spoiler (vide = tout afficher)
        self.recherche_spoiler.trace_add("write", lambda *_: self.afficher_resultat())
        self.recherche_indices = tk.StringVar()               # filtre de l'onglet Indices (objet ou pièce)
        self.recherche_indices.trace_add("write", lambda *_: self.afficher_indices())
        self.releve = tk.BooleanVar(value=False)
        self.proton_dinput8 = tk.BooleanVar(value=False)      # option de lancement : charger aussi dinput8.dll
        self.option_proton = tk.StringVar(value=OPTION_PROTON)
        self._dossier_dinput8 = None                          # dossier pour lequel la case a été réglée
        self.etat_jeu = tk.StringVar()             # résumé texte de l'état (utilisé par les tests)
        self.dossier_seeds = dossier_programme() / "seeds"
        self.dernier_resultat = None               # (messages, spoiler, ok) de la dernière génération

        self.maj = None                            # mise à jour disponible (infos GitHub) ou None
        self.resultat_maj = None                   # dernière réponse de GitHub (mise_a_jour.chercher_tout)
        # versions de test (pré-versions) proposées ? Choix enregistré ; sinon, coché d'office si la version
        # installée est elle-même une version de test (testeurs)
        pref_test = lire_preferences().get("versions_test")
        self.test_choisi = pref_test in ("0", "1")
        self.versions_test = tk.BooleanVar(value=pref_test == "1")
        self.dll_prete = False                     # DLL du randomizer installée et à jour
        self.construire()
        threading.Thread(target=self.verifier_mise_a_jour, daemon=True).start()
        # l'appli peut rester ouverte longtemps (Nefer, 06/12/2026) : nouvelle vérification toutes les 10 min
        self.after(VERIF_MAJ_MS, self.verification_reguliere)
        self.dossier_jeu.trace_add("write", lambda *_: self.actualiser_etat())
        self.personnage.trace_add("write", lambda *_: self.maj_personnage())
        self.maj_personnage()
        self.actualiser_etat()
        self.afficher_resultat()
        if self.dll_prete:                         # sinon on reste sur « Installation »
            self.onglets.select(self.page_generer)
        barre_titre_sombre(self)
        # molette (Windows) et molette / pavé tactile (Linux) : fait défiler la zone sous le pointeur
        self.bind_all("<MouseWheel>", lambda e: self.molette(e, -1 if e.delta > 0 else 1))
        self.bind_all("<Button-4>", lambda e: self.molette(e, -1))
        self.bind_all("<Button-5>", lambda e: self.molette(e, 1))
        # mode manette (navigation_manette.py) : s'active au premier bouton touché
        try:
            self.navigation = navigation_manette.NavigationManette(self, self.onglets, COULEURS["accent_survol"],
                                                                   Defilable)
        except Exception:                                    # pas de manette lisible : l'appli marche sans
            self.navigation = None
        # tout est construit et mis en page (fenêtre encore cachée) : on la montre d'un coup
        self.update_idletasks()
        self.deiconify()

    def molette(self, evenement, sens):
        w = self.winfo_containing(evenement.x_root, evenement.y_root)
        while w is not None:
            if isinstance(w, (tk.Text, ttk.Combobox)):   # ils défilent déjà tout seuls
                return
            if isinstance(w, Defilable):
                w.defiler(3 * sens)
                return
            w = w.master

    def icones_nettes(self, ico):
        """Icône nette dans la barre des tâches (Jojo, 07/12/2026 : floue). La barre des tâches de Windows 11 affiche
        les icônes en 24 px (à 100 %) et réduisait notre 32 px (ou 64 px) : flou. On donne à la fenêtre les versions
        exactes du .ico (16 à 256 px) : 24 px × échelle pour la barre des tâches, 16 px × échelle pour le titre."""
        try:
            import ctypes
            user32 = ctypes.windll.user32
            user32.LoadImageW.restype = ctypes.c_void_p
            user32.SendMessageW.argtypes = (ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_void_p)
            self.update_idletasks()                          # la fenêtre doit exister
            fenetre = int(self.wm_frame(), 16)
            try:
                echelle = user32.GetDpiForWindow(ctypes.c_void_p(fenetre)) / 96 or 1
            except AttributeError:                           # Windows trop ancien
                echelle = 1
            self._hicones = []
            for genre, taille in ((1, round(24 * echelle)), (0, round(16 * echelle))):   # ICON_BIG, ICON_SMALL
                hicone = user32.LoadImageW(None, str(ico), 1, taille, taille, 0x10)   # IMAGE_ICON, LR_LOADFROMFILE
                if hicone:
                    self._hicones.append(hicone)              # gardées tant que la fenêtre vit
                    user32.SendMessageW(fenetre, 0x80, genre, hicone)               # WM_SETICON
        except (OSError, AttributeError, ValueError, tk.TclError):
            pass

    def t(self, cle, **valeurs):
        """Texte dans la langue choisie."""
        return textes.tr(cle, self.langue.get(), **valeurs)

    # ------------------------------------------------------------------ interface
    def carte(self, parent, titre, doree=False, rouge=False):
        """Section à fond légèrement plus clair, avec un petit titre en capitales (doree : cadre et titre dorés ;
        rouge : titre rouge, un peu plus grand, pour les étapes d'Archipelago)."""
        cadre = ttk.Frame(parent, style="Or.TFrame" if doree else "Carte.TFrame", padding=(16, 12, 16, 14))
        style = "SectionOr.TLabel" if doree else "SectionRouge.TLabel" if rouge else "Section.TLabel"
        ttk.Label(cadre, text=titre.upper(), style=style).pack(anchor="w", pady=(0, 8))
        interieur = ttk.Frame(cadre, style="Carte.TFrame", borderwidth=0)
        interieur.pack(fill="both", expand=True)
        return cadre, interieur

    def police_texte(self):
        """Police des zones de texte : Consolas (latin, cyrillique) ou la police de la langue."""
        return (POLICE_MONO, 10) if self.langue.get() not in ("ja", "zh") else (POLICE, 10)

    def construire(self):
        self.racine = racine = ttk.Frame(self, padding=(20, 16, 20, 20))
        racine.pack(fill="both", expand=True)

        # En-tête (Jojo, 06/12/2026), en grille : à gauche le logo et le nom ; à droite [☐ Versions de test] [⟳]
        # [Mise à jour] (toujours visible, grisé s'il n'y a rien), et en dessous [info] [🌐 langue]
        entete = ttk.Frame(racine)
        entete.pack(fill="x", pady=(0, 10))
        entete.columnconfigure(0, weight=1)
        titre = ttk.Frame(entete)
        titre.grid(row=0, column=0, sticky="w")
        if not getattr(self, "_logo_entete", None):
            self._logo_entete = None
            logo = trouver_ressource("logo_entete.png", ("",))
            try:
                if logo:
                    self._logo_entete = tk.PhotoImage(master=self, file=str(logo))
            except tk.TclError:
                pass
        if self._logo_entete:
            ttk.Label(titre, image=self._logo_entete).pack(side="left", padx=(0, 10), pady=(3, 0))
        ttk.Label(titre, text=NOM_APPLI, style="Titre.TLabel").pack(side="left")
        # mises à jour : ⟳, la case et le bouton
        maj_haut = ttk.Frame(entete)
        maj_haut.grid(row=0, column=1, sticky="e", padx=(12, 0))
        self.bouton_actualiser = ttk.Button(maj_haut, text="⟳", style="Actualiser.TButton", width=3,
                                            command=lambda: self.lancer_verification(manuelle=True))
        Infobulle(self.bouton_actualiser, self.t("maj_verifier"))
        # sélecteur [ Stable | Test ] (remplace la case « Versions de test », Jojo, 06/12/2026)
        self.case_test = ttk.Frame(maj_haut)
        self.segment_stable = ttk.Button(self.case_test, text=self.t("seg_stable"),
                                         command=lambda: self.choisir_versions_test(False))
        self.segment_test = ttk.Button(self.case_test, text=self.t("seg_test"),
                                       command=lambda: self.choisir_versions_test(True))
        self.segment_stable.pack(side="left", fill="y")
        self.segment_test.pack(side="left", fill="y", padx=(1, 0))
        for segment in (self.segment_stable, self.segment_test):
            Infobulle(segment, self.t("info_versions_test"))
        # ordre (Jojo, 06/12/2026) : [☐ Versions de test] [⟳] [Mise à jour]
        self.case_test.pack(side="left", fill="y")
        self.bouton_actualiser.pack(side="left", fill="y", padx=(10, 0))
        self.bouton_maj = ttk.Button(maj_haut, style="Maj.Accent.TButton", command=self.mettre_a_jour)
        self.bouton_maj.pack(side="left", fill="y", padx=(10, 0))
        # en dessous, à droite : l'info (version de test disponible, À jour…) puis les langues (et Quitter sous Linux)
        langues = ttk.Frame(entete)
        langues.grid(row=1, column=0, columnspan=2, sticky="e", pady=(6, 0))
        self.zone_bouton_maj = langues
        self.info_maj = ttk.Label(langues, style="SousTitre.TLabel")
        self.info_maj_place = ttk.Frame(langues, width=1)        # repère : l'info se place juste avant
        self.info_maj_place.pack(side="left")
        if SOUS_WINDOWS:                            # sous Linux, pas toujours de police d'emoji
            ttk.Label(langues, text="🌐", style="SousTitre.TLabel").pack(side="left", padx=(16, 6))
        auto = f"{self.t('langue_auto')} ({textes.LANGUES[textes.langue_systeme()]})"
        noms = [auto] + list(textes.LANGUES.values())
        self.choix_langue = ttk.Combobox(langues, values=noms, state="readonly", font=(POLICE, 10),
                                         width=max(12, len(auto) + 2))
        self.choix_langue.set(auto if self.preference_langue == "auto" else textes.LANGUES[self.langue.get()])
        self.choix_langue.pack(side="left")
        self.choix_langue.bind("<<ComboboxSelected>>", lambda _: self.changer_langue())
        if not SOUS_WINDOWS or SOUS_WINE or os.environ.get("RANDOMIZER_LINUX"):
            # Steam Deck en mode Jeu : la fenêtre n'a pas de barre de titre, donc pas de croix pour fermer
            ttk.Button(langues, text=self.t("quitter"), style="Danger.TButton",
                       command=self.destroy).pack(side="left", padx=(12, 0))
        self.actualiser_bouton_maj()
        # numéro de version en bas à gauche de la fenêtre (Jojo, 06/12/2026 : plus de place dans l'en-tête)
        # bas de la fenêtre : la version à gauche ; à droite, lancer le jeu et l'ajouter à Steam (Jojo, 07/12/2026)
        pied = ttk.Frame(racine)
        pied.pack(side="bottom", fill="x", pady=(8, 0))
        self.sous_titre = ttk.Label(pied, text=f"v{VERSION}", style="SousTitre.TLabel")
        self.sous_titre.pack(side="left", anchor="s")
        # les deux boutons dans une tuile (Jojo, 07/12/2026), comme les cartes des onglets
        tuile = ttk.Frame(pied, style="Carte.TFrame", padding=(10, 8))
        tuile.pack(side="right")
        ttk.Button(tuile, text=self.t("ajouter_steam"), style="Pied.TButton",
                   command=self.ajouter_a_steam).pack(side="left")
        # petite ligne de séparation entre les deux boutons (Jojo, 07/12/2026)
        tk.Frame(tuile, width=1, bg=COULEURS["bord"]).pack(side="left", fill="y", padx=12, pady=4)
        ttk.Button(tuile, text="▶  " + self.t("lancer_jeu"), style="Pied.Accent.TButton",
                   command=self.lancer_jeu).pack(side="left", fill="y")

        self.onglets = ttk.Notebook(racine)
        self.onglets.pack(fill="both", expand=True)
        # Installation d'abord ; « Générer une seed » et « Spoiler » restent grisés tant que la DLL
        # n'est pas installée et à jour (voir verrouiller_onglets)
        self.page_install = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        self.page_generer = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        self.page_spoiler = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        self.page_indices = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        page_aide = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        icones = creer_icones_onglets(self)
        page_info = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        page_archipelago = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        page_qualite = ttk.Frame(self.onglets, padding=(0, 14, 0, 0))
        for page, cle, icone in ((self.page_install, "onglet_installation", "telechargement"),
                                 (self.page_generer, "onglet_generer", "de"),
                                 (self.page_spoiler, "onglet_spoiler", "oeil"),
                                 (self.page_indices, "onglet_indices", "ampoule"),
                                 (page_qualite, "onglet_qualite", "reglages"),
                                 (page_archipelago, "onglet_archipelago", "reseau"),
                                 (page_aide, "onglet_aide", "coeur"),
                                 (page_info, "onglet_info", "info")):
            self.onglets.add(page, text=" " + self.t(cle), image=icones[icone], compound="left")
        self.construire_installation(self.page_install)
        self.construire_generation(self.page_generer)
        self.construire_spoiler(self.page_spoiler)
        self.construire_indices(self.page_indices)
        self.construire_qualite_vie(page_qualite)
        self.page_qualite = page_qualite
        self.onglets.bind("<<NotebookTabChanged>>", self.onglet_change, add="+")
        self.construire_archipelago(page_archipelago)
        self.construire_aide(page_aide)
        self.construire_info(page_info)

        if not self.donnees:
            self.ecrire(self.t("donnees_absentes", fichier=gen.FICHIER_PAR_DEFAUT))
            self.bouton_generer.state(["disabled"])
        else:
            self.ecrire(self.t("pret"))

    def changer_langue(self):
        i = self.choix_langue.current()            # 0 = automatique, puis les langues dans l'ordre
        preference = "auto" if i <= 0 else textes.ORDRE[i - 1]
        code = langue_effective(preference)
        if preference == self.preference_langue and code == self.langue.get():
            return
        onglet = self.onglets.index("current")
        self.preference_langue = preference
        self.langue.set(code)
        enregistrer_langue(preference)
        choisir_police(code)
        appliquer_style(self)                       # polices du thème dans la nouvelle langue
        self.racine.destroy()                       # on reconstruit la fenêtre : les choix sont gardés
        self.oublier_widgets()
        self.construire()
        self.onglets.select(onglet)
        self.actualiser_etat()
        self.afficher_resultat()

    def oublier_widgets(self):
        """Après la destruction de la fenêtre (changement de langue), oublie les références aux anciens widgets :
        sinon les fonctions qui vérifient « hasattr(self, …) » touchaient des widgets détruits et la reconstruction
        s'arrêtait en route (bug signalé par Nefer, 28/11/2026 : onglets vides après un changement de langue)."""
        def contient_widget(v):
            if isinstance(v, tk.Misc):
                return True
            if isinstance(v, dict):
                return any(contient_widget(x) for x in v.values())
            if isinstance(v, (list, tuple)):
                return any(contient_widget(x) for x in v)
            return False
        for nom, valeur in list(vars(self).items()):
            if nom.startswith("_") or nom in ("tk", "master", "children", "widgetName"):
                continue
            if contient_widget(valeur):
                delattr(self, nom)

    # --- onglet « Installation » : dossier du jeu et DLL (obligatoire avant de générer une seed)
    def construire_installation(self, page):
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        defile = Defilable(page)
        defile.grid(row=0, column=0, sticky="nsew")
        cadre = defile.interieur
        cadre.columnconfigure(0, weight=1)
        etapes = self.t("install_etapes")
        if not SOUS_WINDOWS or SOUS_WINE or os.environ.get("RANDOMIZER_LINUX"):
            etapes += "\n" + self.t("install_etape_proton")
        haut = ttk.Frame(cadre)
        haut.grid(row=0, column=0, sticky="w", pady=(0, 14))
        if SOUS_WINE:                               # .exe Windows lancé avec Proton (joueur, 28/11/2026)
            ttk.Label(haut, text=self.t("alerte_proton"), style="AlertePage.TLabel", wraplength=680,
                      justify="left").pack(anchor="w", pady=(0, 10))
        ttk.Label(haut, text=etapes, wraplength=680, justify="left").pack(anchor="w")

        jeu, j = self.carte(cadre, self.t("carte_jeu"))
        jeu.grid(row=1, column=0, sticky="nsew")
        j.columnconfigure(0, weight=1)
        ttk.Entry(j, textvariable=self.dossier_jeu).grid(row=0, column=0, sticky="ew")
        ttk.Button(j, text=self.t("parcourir"), command=self.choisir_dossier).grid(row=0, column=1, padx=(8, 0))
        etats = ttk.Frame(j, style="Carte.TFrame", borderwidth=0)
        etats.grid(row=1, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.badge_dll = ttk.Label(etats, style="Neutre.TLabel")
        self.badge_dll.pack(side="left")
        self.badge_seed = ttk.Label(etats, style="Neutre.TLabel")
        self.badge_seed.pack(side="left", padx=(24, 0))
        self.badge_version = ttk.Label(j, style="Alerte.TLabel", wraplength=640, justify="left")
        self.badge_version.grid(row=2, column=0, columnspan=2, sticky="w")
        gestion = ttk.Frame(j, style="Carte.TFrame", borderwidth=0)
        gestion.grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.bouton_dll = ttk.Button(gestion, text=self.t("installer_dll"), command=self.installer_dll)
        self.bouton_dll.pack(side="left")
        self.bouton_retirer_dll = ttk.Button(gestion, text=self.t("desinstaller_dll"), style="Danger.TButton",
                                             command=self.retirer_dll)
        self.bouton_retirer_dll.pack(side="left", padx=8)
        ttk.Label(j, text=self.t("note_desinstaller"),
                  style="Note.TLabel").grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))
        if not SOUS_WINDOWS or SOUS_WINE or os.environ.get("RANDOMIZER_LINUX"):
            # Sous Linux / Steam Deck, le jeu passe par Proton : l'option de lancement fait charger notre DLL
            ttk.Label(j, text=self.t("proton_titre"), style="Carte.TLabel").grid(
                row=5, column=0, columnspan=2, sticky="w", pady=(12, 2))
            option = ttk.Entry(j, font=(POLICE_MONO, 10), textvariable=self.option_proton)
            option.state(["readonly"])
            option.grid(row=6, column=0, sticky="ew")
            ttk.Button(j, text=self.t("copier"), command=self.copier_option_proton).grid(
                row=6, column=1, padx=(8, 0))
            self.case_dinput8 = ttk.Checkbutton(j, variable=self.proton_dinput8,
                                                command=self.regler_option_proton)
            self.case_dinput8.grid(row=7, column=0, columnspan=2, sticky="w", pady=(6, 0))
            ttk.Label(j, text=self.t("proton_note"), style="Note.TLabel", wraplength=640,
                      justify="left").grid(row=8, column=0, columnspan=2, sticky="w", pady=(4, 0))
            self.regler_option_proton()

        bas = ttk.Frame(page)
        bas.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        self.bouton_suivant = ttk.Button(bas, text=self.t("suivant_generer"), style="Accent.TButton",
                                         command=lambda: self.onglets.select(self.page_generer))
        self.bouton_suivant.pack(side="right")

    # --- onglet « Générer une seed » : partie, options, puis génération
    def construire_generation(self, page):
        # Sous-onglets, dans cet ordre (demande du joueur, 21/11/2026) : Personnage et difficulté, Options
        # (+ « Pour les fous » dans sa propre tuile, sous les clés aléatoires), Ennemis, Fun. Les sous-onglets restent
        # toujours visibles : seul le contenu de chacun défile (petits écrans). Le bouton Générer et le journal, en
        # bas, gardent la même taille quel que soit le sous-onglet.
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        self.sous_onglets = ttk.Notebook(page, style="Sous.TNotebook")
        self.sous_onglets.grid(row=0, column=0, sticky="nsew")
        pages = {}
        # sous-onglets (26/11/2026, demande du joueur : armes et clés à part pour alléger « Options »)
        # « Pour les fous » : son propre sous-onglet, juste après « Clés et objets d'énigme » (joueur, 28/11/2026)
        for cle in ("carte_partie", "carte_options", "carte_armes", "carte_cles", "carte_fous", "carte_ennemis",
                    "carte_portes", "carte_fun"):
            conteneur = ttk.Frame(self.sous_onglets, padding=(0, 12, 0, 0))
            self.sous_onglets.add(conteneur, text=self.t(cle))
            defile = Defilable(conteneur)
            defile.pack(fill="both", expand=True)
            pages[cle] = defile.interieur
        gauche = pages["carte_partie"]

        # --- Personnage et difficulté
        partie, p = self.carte(gauche, self.t("carte_partie"))
        partie.pack(fill="x")
        p.columnconfigure(3, weight=1)       # colonnes serrées à gauche
        a_venir = f"  · {self.t('a_venir')}"
        ttk.Label(p, text=self.t("personnage"), style="Carte.TLabel").grid(row=0, column=0, sticky="w")
        for i, nom in enumerate(("Chris", "Jill")):
            ttk.Radiobutton(p, text=nom, value=nom, variable=self.personnage).grid(row=1 + i, column=0, sticky="w")
        # Difficultés en deux colonnes, comme dans le jeu (22/11/2026) : nouvelle partie = réponse au questionnaire
        # (I. Old school = Normal, II. Gamer = Facile, III. Casual = Débutant) ; « Une fois de plus » (jeu déjà
        # terminé) = difficulté choisie par son nom. Nos relevés sont en Facile.
        colonnes = (
            ("nouvelle", "partie_nouvelle", "note_partie_nouvelle",
             (("Très facile", "III. Casual"), ("Facile", "II. Gamer"), ("Normal", "I. Old school"))),
            ("ufp", "partie_ufp", "note_partie_ufp",
             # Real Survival : reporté en fin de projet (Jojo, 06/12/2026 : peu de joueurs), retiré de la liste
             tuple((nom, None) for nom in ("Très facile", "Facile", "Normal", "Difficile"))),
        )
        self.radios_partie = {}
        self.libelles_partie = {}
        toutes = {v for dispos in DIFFICULTES_DISPO.values() for v in dispos}
        for col, (cle, titre, note, choix) in enumerate(colonnes, start=1):
            ttk.Label(p, text=self.t(titre), style="Carte.TLabel").grid(row=0, column=col, sticky="w", padx=(24, 0))
            ttk.Label(p, text=self.t(note), style="Note.TLabel", wraplength=190, justify="left").grid(
                row=1, column=col, sticky="w", padx=(24, 0), pady=(0, 4))
            for i, (nom, reponse) in enumerate(choix):
                dispo = f"{cle}:{nom}" in DIFFICULTES_DISPO[self.personnage.get()]
                libelle = self.t(f"diff_{nom}") if reponse is None else f"{reponse}  ({self.t(f'diff_{nom}')})"
                radio = ttk.Radiobutton(p, text=libelle, value=f"{cle}:{nom}", variable=self.choix_partie,
                                        command=self.choisir_partie, state="normal" if dispo else "disabled")
                radio.grid(row=2 + i, column=col, sticky="w", padx=(24, 0))
                self.radios_partie[f"{cle}:{nom}"] = radio
                self.libelles_partie[f"{cle}:{nom}"] = libelle
        # comment choisir la bonne difficulté dans le jeu (la DLL n'applique pas la seed sinon)
        ttk.Label(p, text=self.t("note_difficulte"), style="Alerte.TLabel", wraplength=300,
                  justify="left").grid(row=8, column=0, columnspan=4, sticky="w", pady=(10, 0))
        # difficulté provisoire choisie : petite note (affichée par choisir_partie)
        self.note_provisoire = ttk.Label(p, text=self.t("note_provisoire"), style="Note.TLabel", wraplength=300,
                                         justify="left")
        self.note_provisoire.grid(row=7, column=0, columnspan=4, sticky="w", pady=(8, 0))
        # clé du placard (salle des costumes) dès le départ, sans avoir fini le jeu (nouvelle partie seulement)
        self.case_cle_placard = ttk.Checkbutton(p, text=self.t("cle_placard"), variable=self.cle_placard)
        self.case_cle_placard.grid(row=9, column=0, columnspan=4, sticky="w", pady=(12, 0))
        self.note_cle = ttk.Label(p, style="Note.TLabel", wraplength=300, justify="left")
        self.note_cle.grid(row=10, column=0, columnspan=4, sticky="w", padx=(27, 0))
        self.choisir_partie()

        # --- Fun : options qui rendent la partie plus facile
        fun, f = self.carte(pages["carte_fun"], self.t("carte_fun"))
        fun.pack(fill="x")
        ttk.Label(f, text=self.t("note_fun"), style="Note.TLabel", wraplength=300,
                  justify="left").pack(anchor="w", pady=(0, 6))
        ttk.Checkbutton(f, text=self.t("armes_bonus"), variable=self.armes_bonus,
                        command=self.afficher_liste_bonus).pack(anchor="w")
        self.note_bonus = ttk.Label(f, text=self.t("note_armes_bonus_fun"), style="Note.TLabel", wraplength=300,
                                    justify="left")
        self.note_bonus.pack(anchor="w", padx=(27, 0))
        # une case par arme bonus, visible seulement quand « Armes bonus » est cochée
        self.liste_bonus = ttk.Frame(f, style="Carte.TFrame", borderwidth=0)
        for cle, ident, _ in gen.ARMES_BONUS:
            ttk.Checkbutton(self.liste_bonus, text=self.t(cle), variable=self.bonus_coches[ident]).pack(anchor="w")
        self.afficher_liste_bonus()
        ttk.Label(f, text=self.t("note_armes_bonus"), style="Note.TLabel", wraplength=300,
                  justify="left").pack(anchor="w", padx=(27, 0), pady=(4, 0))
        # capsule de carburant pleine dès le ramassage (joueur, 26/11/2026, comme l'option de Benn)
        ttk.Checkbutton(f, text=self.t("capsule_pleine"), variable=self.capsule).pack(anchor="w", pady=(10, 0))
        ttk.Label(f, text=self.t("note_capsule_pleine"), style="Alerte.TLabel", wraplength=300,
                  justify="left").pack(anchor="w", padx=(27, 0))

        # --- Options
        options, o = self.carte(pages["carte_options"], self.t("carte_options"))
        options.pack(fill="x")
        ttk.Checkbutton(o, text=self.t("objets_visibles"), variable=self.visibles).pack(anchor="w")
        ttk.Label(o, text=self.t("note_objets_visibles"), style="Note.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        self.case_malle = ttk.Checkbutton(o, text=self.t("malle_aleatoire"), variable=self.malle)
        self.case_malle.pack(anchor="w", pady=(6, 0))
        ttk.Label(o, text=self.t("note_malle_aleatoire"), style="Note.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))

        # --- Armes (sous-onglet à part) : armes aléatoires, arme garantie, couteau de départ, puis la gourde
        armes, o = self.carte(pages["carte_armes"], self.t("carte_armes"))
        armes.pack(fill="x")
        ttk.Checkbutton(o, text=self.t("armes_aleatoires"), variable=self.armes,
                        command=self.afficher_liste_armes).pack(anchor="w")
        self.note_armes = ttk.Label(o, text=self.t("note_armes"), style="Note.TLabel", wraplength=280,
                                    justify="left")
        self.note_armes.pack(anchor="w", padx=(27, 0))
        self.liste_armes = ttk.Frame(o, style="Carte.TFrame", borderwidth=0)
        self.cases_armes = {}
        for cle, id_arme, perso in gen.ARMES:
            texte = self.t(cle)            # armes d'un seul personnage : cachées pour l'autre (afficher_liste_armes)
            if id_arme is None:
                texte += a_venir
            case = ttk.Checkbutton(self.liste_armes, text=texte, variable=self.armes_cochees[cle])
            self.cases_armes[cle] = (case, id_arme, perso)
        # « Arme garantie au départ » : juste sous les armes aléatoires (grisée sans elles)
        self.case_arme_depart = ttk.Checkbutton(o, text=self.t("arme_depart"), variable=self.arme_depart,
                                                command=self.maj_autodefense)
        self.case_arme_depart.pack(anchor="w", pady=(6, 0))
        self.note_arme_depart = ttk.Label(o, text=self.t("note_arme_depart"), style="Note.TLabel", wraplength=280,
                                          justify="left")
        self.note_arme_depart.pack(anchor="w", padx=(27, 0))
        # « Couteau de départ aléatoire » : sans arme garantie, on peut commencer sans arme (avertissement en orange)
        self.case_couteau = ttk.Checkbutton(o, text=self.t("couteau_aleatoire"), variable=self.couteau)
        self.case_couteau.pack(anchor="w", pady=(6, 0))
        ttk.Label(o, text=self.t("note_couteau_aleatoire"), style="Alerte.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        self.afficher_liste_armes()

        # --- Gourde : catégorie à part (facultative, pour brûler les corps), sous les armes
        gourde, go = self.carte(pages["carte_armes"], self.t("carte_gourde"))
        gourde.pack(fill="x", pady=(16, 0))
        ttk.Checkbutton(go, text=self.t("gourde_aleatoire"), variable=self.gourde).pack(anchor="w")
        ttk.Label(go, text=self.t("note_gourde_aleatoire"), style="Note.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        ttk.Checkbutton(go, text=self.t("gourde_remplie"), variable=self.gourde_remplie).pack(anchor="w", pady=(6, 0))
        ttk.Label(go, text=self.t("note_gourde_remplie"), style="Note.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))

        # --- Clés et objets d'énigme (sous-onglet à part) : chacun son option, avec la liste des objets
        # (décocher = reste à sa place)
        # une tuile chacun : clés, objets d'énigme, bouteilles vides (Jojo, 04/12/2026)
        self.listes_logique = {}
        self.blocs_personnage = []           # (cadre, personnage) : objets d'un seul personnage
        for n, (var, cle_texte, cle_note, choix, cochees, titre) in enumerate((
                (self.cles, "cles_aleatoires", "note_cles_aleatoires", gen.logique_cles.CLES_CHOIX, self.cles_cochees,
                 "carte_cles_seules"),
                (self.enigmes, "enigmes_aleatoires", "note_enigmes_aleatoires", gen.logique_cles.ENIGMES_CHOIX,
                 self.enigmes_cochees, "carte_enigmes"))):
            tuile, o = self.carte(pages["carte_cles"], self.t(titre))
            tuile.pack(fill="x", pady=(16 if n else 0, 0))
            ttk.Checkbutton(o, text=self.t(cle_texte), variable=var,
                            command=self.afficher_listes_logique).pack(anchor="w")
            note = ttk.Label(o, text=self.t(cle_note), style="Note.TLabel", wraplength=280, justify="left")
            note.pack(anchor="w", padx=(27, 0))
            liste = ttk.Frame(o, style="Carte.TFrame", borderwidth=0)
            sous_mo = None
            for ident, suffixe in choix:
                # objet d'un seul personnage : dans son propre cadre, montré seulement avec lui (maj_personnage)
                if ident in gen.logique_cles.OBJETS_PERSONNAGE:
                    place = ttk.Frame(liste, style="Carte.TFrame", borderwidth=0, height=1)
                    place.pack(anchor="w", fill="x")
                    bloc = ttk.Frame(place, style="Carte.TFrame", borderwidth=0)
                    self.blocs_personnage.append((bloc, gen.logique_cles.OBJETS_PERSONNAGE[ident], place))
                else:
                    bloc = liste
                if suffixe == "vieilles":          # vieilles clés : une case qui déplie les 5 emplacements
                    ttk.Checkbutton(bloc, text=gen.nom_objet(44, self.langue.get()), variable=cochees[ident],
                                    command=self.afficher_vieilles).pack(anchor="w")
                    self.place_vieilles = ttk.Frame(bloc, style="Carte.TFrame", borderwidth=0, height=1)
                    self.place_vieilles.pack(anchor="w")
                    self.liste_vieilles = ttk.Frame(bloc, style="Carte.TFrame", borderwidth=0)
                    for piece in VIEILLES_CLES:
                        ttk.Checkbutton(self.liste_vieilles, text=self.t(f"vieille_{piece}"),
                                        variable=self.vieilles_cochees[piece]).pack(anchor="w")
                    continue
                if suffixe == "mo":                # disques MO : regroupés sous une case qui se déplie
                    if sous_mo is None:
                        ttk.Checkbutton(liste, text=gen.nom_objet(93, self.langue.get()), variable=self.disques_mo,
                                        command=self.afficher_disques_mo).pack(anchor="w")
                        sous_mo = self.liste_disques_mo = ttk.Frame(liste, style="Carte.TFrame", borderwidth=0)
                        self.place_disques_mo = ttk.Frame(liste, style="Carte.TFrame", borderwidth=0, height=1)
                        self.place_disques_mo.pack(anchor="w")
                    ttk.Checkbutton(sous_mo, text=self.t(f"disque_mo_{ident}"), variable=cochees[ident]).pack(anchor="w")
                    continue
                nom = gen.nom_objet(ident, self.langue.get())
                if suffixe == "epee":              # le Grimoire mélangé : c'est lui qui donne la clé de l'épée
                    nom, suffixe = f"{gen.nom_objet(45, self.langue.get())} ({nom})", None
                if ident == 44:
                    nom += " ×5"
                if suffixe:
                    nom += f" {suffixe}"
                ttk.Checkbutton(bloc, text=nom, variable=cochees[ident]).pack(anchor="w")
            self.listes_logique[cle_texte] = (var, note, liste)
        # bouteilles vides du V-JOLT (Jill seulement, 04/12/2026) : mélangées, ou mélangées avant la Plante 42 ; les
        # deux s'excluent (Jojo) : cocher l'une décoche l'autre
        tuile, o = self.carte(pages["carte_cles"], self.t("carte_bouteilles"))
        tuile.pack(fill="x", pady=(16, 0))
        self.tuile_bouteilles = tuile         # Jill seulement (maj_personnage)
        self.case_bouteilles = ttk.Checkbutton(
            o, text=self.t("bouteilles_aleatoires"), variable=self.bouteilles,
            command=lambda: self.bouteilles.get() and self.bouteilles_avant.set(False))
        self.case_bouteilles.pack(anchor="w")
        ttk.Label(o, text=self.t("note_bouteilles_aleatoires"), style="Note.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        self.case_bouteilles_avant = ttk.Checkbutton(
            o, text=self.t("bouteilles_avant_plante"), variable=self.bouteilles_avant,
            command=lambda: self.bouteilles_avant.get() and self.bouteilles.set(False))
        self.case_bouteilles_avant.pack(anchor="w", pady=(6, 0))
        ttk.Label(o, text=self.t("note_bouteilles_avant_plante"), style="Note.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        self.afficher_listes_logique()
        self.afficher_disques_mo()
        self.afficher_vieilles()

        # --- Pour les fous : options qui peuvent rendre la partie impossible à finir (sous « Options »)
        fous, fo = self.carte(pages["carte_fous"], self.t("carte_fous"))
        fous.pack(fill="x")
        # les deux options de logique s'excluent : cocher l'une décoche l'autre
        self.case_fin_garantie = ttk.Checkbutton(
            fo, text=self.t("fin_garantie"), variable=self.fin_garantie,
            command=lambda: self.fin_garantie.get() and self.sans_logique.set(False))
        self.case_fin_garantie.pack(anchor="w")
        ttk.Label(fo, text=self.t("note_fin_garantie"), style="Alerte.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        self.case_sans_logique = ttk.Checkbutton(
            fo, text=self.t("sans_logique"), variable=self.sans_logique,
            command=lambda: self.sans_logique.get() and self.fin_garantie.set(False))
        self.case_sans_logique.pack(anchor="w", pady=(8, 0))
        ttk.Label(fo, text=self.t("note_sans_logique"), style="Alerte.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        self.maj_cases_logique()
        # serre (10C) : le mauvais tuyau détruit les objets posés sur les plantes
        ttk.Checkbutton(fo, text=self.t("serre_dangereuse"), variable=self.serre_dangereuse).pack(
            anchor="w", pady=(8, 0))
        ttk.Label(fo, text=self.t("note_serre_dangereuse"), style="Alerte.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        # fusées de signalisation (joueur, 26/11/2026) : à tester en jeu
        ttk.Checkbutton(fo, text=self.t("fusees_aleatoires"), variable=self.fusees).pack(anchor="w", pady=(8, 0))
        ttk.Label(fo, text=self.t("note_fusees_aleatoires"), style="Danger.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        # emblème doré (cachette du bar) : à tester en jeu
        ttk.Checkbutton(fo, text=self.t("embleme_dore"), variable=self.embleme_dore).pack(anchor="w", pady=(8, 0))
        ttk.Label(fo, text=self.t("note_embleme_dore"), style="Danger.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        # lance-flammes (Chris seulement, 05/12/2026) : à tester en jeu ; caché avec Jill (maj_personnage)
        self.bloc_lance_flammes = ttk.Frame(fo, style="Carte.TFrame", borderwidth=0)
        self.bloc_lance_flammes.pack(anchor="w", fill="x")
        ttk.Checkbutton(self.bloc_lance_flammes, text=self.t("lance_flammes_aleatoire"),
                        variable=self.lance_flammes).pack(anchor="w", pady=(8, 0))
        ttk.Label(self.bloc_lance_flammes, text=self.t("note_lance_flammes_aleatoire"), style="Danger.TLabel",
                  wraplength=280, justify="left").pack(anchor="w", padx=(27, 0))
        # pistolet d'autodéfense comme arme de départ (Jojo et Nefer, 08/12/2026) : à tester en jeu ; seulement
        # avec « Armes aléatoires » et « Arme garantie au départ » (maj_autodefense)
        self.case_autodefense = ttk.Checkbutton(fo, text=self.t("autodefense_depart"), variable=self.autodefense)
        self.case_autodefense.pack(anchor="w", pady=(8, 0))
        ttk.Label(fo, text=self.t("note_autodefense_depart"), style="Danger.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))
        self.maj_autodefense()

        # --- Ennemis
        ennemis, en = self.carte(pages["carte_ennemis"], self.t("carte_ennemis"))
        ennemis.pack(fill="x")
        ttk.Checkbutton(en, text=self.t("ennemis_aleatoires") + a_venir, variable=self.ennemis,
                        state="disabled").pack(anchor="w")

        # --- Portes (projet : chaque porte mène vers une autre pièce)
        portes, po = self.carte(pages["carte_portes"], self.t("carte_portes"))
        portes.pack(fill="x")
        ttk.Checkbutton(po, text=self.t("portes_aleatoires") + a_venir, variable=self.portes,
                        state="disabled").pack(anchor="w")
        ttk.Label(po, text=self.t("note_portes"), style="Note.TLabel", wraplength=280,
                  justify="left").pack(anchor="w", padx=(27, 0))

        for interieur in pages.values():
            self.notes_pleine_largeur(interieur)

        # --- Actions
        # (Jojo, 07/12/2026 : zone mal alignée, boutons de tailles différentes) : tout dans une tuile, mêmes
        # police et hauteur pour tous les boutons, champ de la graine à la même hauteur, écarts réguliers
        boutons = ttk.Frame(page, style="Carte.TFrame", padding=(12, 10))
        boutons.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        self.bouton_generer = ttk.Button(boutons, text=self.t("generer"), style="Pied.Accent.TButton",
                                         command=self.generer)
        self.bouton_generer.pack(side="left", fill="y")
        # graine juste à côté du bouton Générer (même graine + mêmes options = même résultat)
        ttk.Label(boutons, text=self.t("graine"), style="Carte.TLabel").pack(side="left", padx=(20, 8))
        champ_graine = ttk.Entry(boutons, textvariable=self.graine, width=10, font=(POLICE, 11))
        champ_graine.pack(side="left", fill="y")
        ttk.Button(boutons, text=self.t("au_hasard"), style="Pied.TButton",
                   command=lambda: self.graine.set(str(gen.tirer_graine()))).pack(side="left", fill="y",
                                                                                   padx=(8, 0))
        Infobulle(champ_graine, self.t("note_graine"))
        ttk.Checkbutton(boutons, text=self.t("installer_seed_case"),
                        variable=self.installer).pack(side="left", padx=(20, 0))
        ttk.Button(boutons, text=self.t("dossier_seeds"), style="Pied.TButton",
                   command=self.ouvrir_seeds).pack(side="right", fill="y")
        # supprimer la seed installée : juste à gauche de « Dossier des seeds »
        self.bouton_retirer_seed = ttk.Button(boutons, text=self.t("supprimer_seed"),
                                              style="Pied.Danger.TButton", command=self.retirer_seed)
        self.bouton_retirer_seed.pack(side="right", fill="y", padx=(0, 8))

        # --- Journal de l'application
        zone = tk.Frame(page, bg=COULEURS["bord"], padx=1, pady=1)
        zone.grid(row=2, column=0, sticky="nsew", pady=(12, 0))
        self.journal = tk.Text(zone, width=1, height=5, wrap="word", state="disabled", font=self.police_texte(),
                               bg=COULEURS["journal"], fg=COULEURS["texte"], insertbackground=COULEURS["texte"],
                               selectbackground=COULEURS["accent"], relief="flat", borderwidth=0,
                               padx=12, pady=10, highlightthickness=0)
        defil = ttk.Scrollbar(zone, orient="vertical", style="Mince.Vertical.TScrollbar",
                              command=self.journal.yview)
        self.journal.configure(yscrollcommand=defil.set)
        defil.pack(side="right", fill="y")
        self.journal.pack(side="left", fill="both", expand=True)
        page.rowconfigure(2, weight=0)                # journal : hauteur fixe (5 lignes), le reste aux sous-onglets

    # --- onglet « Spoiler » : la liste complète des changements, cachée tant qu'on ne coche pas
    def construire_spoiler(self, cadre):
        cadre.columnconfigure(0, weight=1)
        cadre.rowconfigure(0, weight=1)
        carte, s = self.carte(cadre, self.t("carte_spoiler"))
        carte.grid(row=0, column=0, sticky="nsew")
        ttk.Checkbutton(s, text=self.t("afficher_spoiler"), variable=self.afficher_spoiler,
                        command=self.afficher_resultat).pack(anchor="w")
        self.note_spoiler = ttk.Label(s, style="Note.TLabel", wraplength=660, justify="left")
        self.note_spoiler.pack(anchor="w", padx=(27, 0), pady=(2, 10))
        # barre de recherche : ne garde que les lignes qui contiennent le texte (sans tenir compte des accents)
        barre = ttk.Frame(s, style="Carte.TFrame", borderwidth=0)
        barre.pack(anchor="w", fill="x", pady=(0, 8))
        ttk.Label(barre, text=self.t("rechercher"), style="Carte.TLabel").pack(side="left")
        self.champ_recherche = ttk.Entry(barre, textvariable=self.recherche_spoiler, width=32,
                                         font=(POLICE, 11))
        self.champ_recherche.pack(side="left", padx=(8, 0))
        ttk.Button(barre, text=self.t("effacer_recherche"),
                   command=lambda: self.recherche_spoiler.set("")).pack(side="left", padx=(8, 0))
        self.compte_recherche = ttk.Label(barre, style="Note.TLabel")
        self.compte_recherche.pack(side="left", padx=(12, 0))
        legende = ttk.Frame(s, style="Carte.TFrame", borderwidth=0)
        legende.pack(anchor="w", fill="x", pady=(0, 8))
        # le Treeview ne colore que des lignes entières : la couleur est celle de l'objet de « Remplacé par »
        ttk.Label(legende, text=self.t("legende_titre"), style="Note.TLabel").pack(side="left", padx=(0, 10))
        for famille, couleur in COULEURS_OBJETS.items():
            tk.Label(legende, text="■", fg=couleur, bg=COULEURS["carte"], font=(POLICE, 11)).pack(side="left")
            ttk.Label(legende, text=self.t(f"legende_{famille}"), style="Carte.TLabel").pack(side="left",
                                                                                            padx=(3, 14))
        # tableau en 3 colonnes : lieu | objet d'origine | objet qui le remplace (clic sur un titre = tri)
        zone = tk.Frame(s, bg=COULEURS["bord"], padx=1, pady=1)
        zone.pack(fill="both", expand=True)
        st = ttk.Style(self)
        st.configure("Spoiler.Treeview", background=COULEURS["journal"], fieldbackground=COULEURS["journal"],
                     foreground=COULEURS["texte"], rowheight=28, font=(POLICE, 10), borderwidth=0)
        st.map("Spoiler.Treeview", background=[("selected", COULEURS["survol"])],
               foreground=[("selected", "#ffffff")])
        st.configure("Spoiler.Treeview.Heading", background=COULEURS["carte"], foreground=COULEURS["discret"],
                     font=(POLICE, 10, "bold"), relief="flat", padding=(8, 6))
        st.map("Spoiler.Treeview.Heading", background=[("active", COULEURS["survol"])])
        st.layout("Spoiler.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        colonnes = ("lieu", "origine", "nouveau")
        self.zone_spoiler = ttk.Treeview(zone, columns=colonnes, show="headings", style="Spoiler.Treeview",
                                         selectmode="browse")
        self.tri_spoiler = ("lieu", False)          # (colonne, ordre inverse)
        for col, largeur in zip(colonnes, (420, 260, 300)):
            self.zone_spoiler.heading(col, text=self.t(f"col_{col}"), anchor="w",
                                      command=lambda c=col: self.trier_spoiler(c))
            self.zone_spoiler.column(col, width=largeur, minwidth=120, anchor="w", stretch=True)
        self.zone_spoiler.tag_configure("impair", background=COULEURS["carte"])
        # couleur de la ligne d'après le nouvel objet (Jojo, 08/12/2026) ; légende au-dessus du tableau
        for famille, couleur in COULEURS_OBJETS.items():
            self.zone_spoiler.tag_configure(famille, foreground=couleur,
                                            font=(POLICE, 10))
        defil = ttk.Scrollbar(zone, orient="vertical", style="Mince.Vertical.TScrollbar",
                              command=self.zone_spoiler.yview)
        self.zone_spoiler.configure(yscrollcommand=defil.set)
        defil.pack(side="right", fill="y")
        self.zone_spoiler.pack(side="left", fill="both", expand=True)
        # lignes verticales entre les colonnes (le Treeview n'en dessine pas) : posées par-dessus, recalées
        # quand la fenêtre ou une colonne change de taille
        self.separateurs_spoiler = [tk.Frame(self.zone_spoiler, bg=COULEURS["bord"], width=1,
                                             cursor="sb_h_double_arrow") for _ in colonnes[1:]]
        self.glisse_colonne = None                  # (n° de la limite, x de départ, largeurs de départ)
        t = self.zone_spoiler
        t.bind("<Configure>", lambda _: self.after_idle(self.placer_separateurs), add="+")
        t.bind("<Motion>", self.survol_colonnes, add="+")
        t.bind("<ButtonPress-1>", self.saisir_colonne, add="+")
        t.bind("<B1-Motion>", self.glisser_colonne, add="+")
        t.bind("<ButtonRelease-1>", self.lacher_colonne, add="+")
        for ligne in self.separateurs_spoiler:     # la ligne elle-même s'attrape aussi
            ligne.bind("<ButtonPress-1>", lambda e, l=ligne: self.saisir_colonne(e, l.winfo_x() + e.x))
            ligne.bind("<B1-Motion>", lambda e, l=ligne: self.glisser_colonne(e, l.winfo_x() + e.x))
            ligne.bind("<ButtonRelease-1>", self.lacher_colonne)
        self.after_idle(self.placer_separateurs)

    # --- onglet « Indices » (27/11/2026) : chaque case reste cachée jusqu'au clic
    def construire_indices(self, cadre):
        self.indices_reveles = set()                # (graine, tableau, ligne, colonne) déjà révélés
        self.indices_graine = None
        cadre.columnconfigure(0, weight=1)
        cadre.columnconfigure(1, weight=1)
        cadre.rowconfigure(2, weight=1)
        self.note_indices = ttk.Label(cadre, style="NotePage.TLabel", wraplength=1000, justify="left")
        self.note_indices.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        # recherche : ne cherche que dans ce qui est déjà visible (nom de l'objet, nom de la pièce), jamais dans les
        # cases encore cachées
        barre = ttk.Frame(cadre)
        barre.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 10))
        ttk.Label(barre, text=self.t("rechercher")).pack(side="left")
        ttk.Entry(barre, textvariable=self.recherche_indices, width=32, font=(POLICE, 11)).pack(side="left",
                                                                                                padx=(8, 0))
        ttk.Button(barre, text=self.t("effacer_recherche"),
                   command=lambda: self.recherche_indices.set("")).pack(side="left", padx=(8, 0))
        self.compte_indices = ttk.Label(barre, style="NotePage.TLabel")
        self.compte_indices.pack(side="left", padx=(12, 0))
        # mêmes couleurs que le spoiler (Jojo, 08/12/2026) ; seuls les objets importants apparaissent ici
        legende = ttk.Frame(cadre)
        legende.grid(row=1, column=0, columnspan=2, sticky="e", pady=(0, 10))
        for famille in ("cle", "enigme", "arme"):
            tk.Label(legende, text="■", fg=COULEURS_OBJETS[famille], bg=COULEURS["fond"],
                     font=(POLICE, 11)).pack(side="left")
            ttk.Label(legende, text=self.t(f"legende_{famille}")).pack(side="left", padx=(3, 14))
        self.tables_indices = {}
        for col, (cle, colonnes, largeurs) in enumerate((
                ("carte_indices_objets", ("objet", "zone", "piece"), (200, 150, 260)),
                ("carte_indices_pieces", ("piece", "indice"), (250, 200)))):
            carte, c = self.carte(cadre, self.t(cle))
            carte.grid(row=2, column=col, sticky="nsew", padx=(0, 8) if col == 0 else (8, 0))
            zone = tk.Frame(c, bg=COULEURS["bord"], padx=1, pady=1)
            zone.pack(fill="both", expand=True)
            t = ttk.Treeview(zone, columns=colonnes, show="headings", style="Spoiler.Treeview", selectmode="none")
            for nom, largeur in zip(colonnes, largeurs):
                t.heading(nom, text=self.t(f"col_indice_{nom}"), anchor="w")
                t.column(nom, width=largeur, minwidth=80, anchor="w", stretch=True)
            t.tag_configure("impair", background=COULEURS["carte"])
            for famille, couleur in COULEURS_OBJETS.items():
                t.tag_configure(famille, foreground=couleur)
            t.tag_configure("important", foreground="#ff6b6b")     # pièces : objet important, sans sa famille
            defil = ttk.Scrollbar(zone, orient="vertical", style="Mince.Vertical.TScrollbar", command=t.yview)
            t.configure(yscrollcommand=defil.set)
            defil.pack(side="right", fill="y")
            t.pack(side="left", fill="both", expand=True)
            t.bind("<ButtonRelease-1>", lambda e, nom=cle: self.reveler_indice(nom, e))
            self.tables_indices[cle] = t
        self.afficher_indices()

    def reveler_indice(self, table, e):
        t = self.tables_indices[table]
        ligne, colonne = t.identify_row(e.y), t.identify_column(e.x)
        if not ligne or colonne == "#1":
            return
        self.indices_reveles.add((self.indices_graine, table, ligne, colonne))
        self.afficher_indices()

    def afficher_indices(self):
        """Remplit l'onglet Indices pour la seed du spoiler (générée ou installée)."""
        if not hasattr(self, "tables_indices"):
            return
        langue = self.langue.get()
        _, seed = self.spoiler_actuel()
        graine = seed["graine"] if seed else None
        if graine != self.indices_graine:          # nouvelle seed : tout redevient caché
            self.indices_graine, self.indices_reveles = graine, set()
        cache = self.t("indice_cache")
        objets, pieces = gen.indices(seed, langue) if seed else ([], [])
        if not seed:
            note = self.t("spoiler_aucun")
        elif not gen.objets_importants(seed):
            note = self.t("indices_aucun")
        else:
            note = self.t("note_indices", graine=graine)
        self.note_indices.configure(text=note)
        if seed and not gen.objets_importants(seed):
            objets, pieces = [], []
        cherche = sans_accents(self.recherche_indices.get().strip())
        trouves = 0
        for table, lignes in (("carte_indices_objets", [(o, z, l, f) for o, z, l, f in objets]),
                              ("carte_indices_pieces", [(l, self.t("indice_important" if f else "indice_rien"), f)
                                                        for l, _, f in pieces])):
            t = self.tables_indices[table]
            t.delete(*t.get_children())
            # numéro d'origine gardé (l0, l1…) : une case révélée le reste quand on filtre
            lignes = [(f"l{k}", v) for k, v in enumerate(lignes) if not cherche or cherche in sans_accents(v[0])]
            trouves += len(lignes)
            for n, (iid, valeurs) in enumerate(lignes):
                vu = lambda c: (graine, table, iid, c) in self.indices_reveles      # noqa: E731
                tags = ["impair"] if n % 2 else []
                if table == "carte_indices_objets":
                    affiche = (valeurs[0], valeurs[1] if vu("#2") else cache, valeurs[2] if vu("#3") else cache)
                    if valeurs[3]:                    # le nom de l'objet est visible : sa couleur aussi
                        tags.append(valeurs[3])
                else:
                    affiche = (valeurs[0], valeurs[1] if vu("#2") else cache)
                    # pièce révélée : rouge si elle cache un objet important, sans dire lequel (une couleur par
                    # famille donnerait trop d'indices, Jojo, 08/12/2026)
                    if vu("#2") and valeurs[2]:
                        tags.append("important")
                t.insert("", "end", iid=iid, values=affiche, tags=tags)
        self.compte_indices.configure(text=self.t("resultats_recherche", n=trouves) if cherche and seed else "")

    # --- largeur des colonnes du spoiler : on attrape une limite (dans les titres ou les lignes) et on glisse
    def limite_proche(self, x, marge=5):
        """N° de la limite de colonne à moins de « marge » pixels de x, ou None."""
        bord = 0
        for i, col in enumerate(self.zone_spoiler["columns"][:-1]):
            bord += self.zone_spoiler.column(col, "width")
            if abs(x - bord) <= marge:
                return i
        return None

    def survol_colonnes(self, e):
        if self.glisse_colonne is None:
            self.zone_spoiler.configure(cursor="sb_h_double_arrow" if self.limite_proche(e.x) is not None else "")

    def saisir_colonne(self, e, x=None):
        x = e.x if x is None else x
        i = self.limite_proche(x)
        if i is None:
            return None
        cols = self.zone_spoiler["columns"]
        self.glisse_colonne = (i, x, self.zone_spoiler.column(cols[i], "width"),
                               self.zone_spoiler.column(cols[i + 1], "width"))
        return "break"

    def glisser_colonne(self, e, x=None):
        if self.glisse_colonne is None:
            return None
        x = e.x if x is None else x
        i, x0, gauche, droite = self.glisse_colonne
        dx = max(80 - gauche, min(x - x0, droite - 80))     # chaque colonne garde au moins 80 px
        cols = self.zone_spoiler["columns"]
        self.zone_spoiler.column(cols[i], width=gauche + dx)
        self.zone_spoiler.column(cols[i + 1], width=droite - dx)
        self.placer_separateurs()
        return "break"

    def lacher_colonne(self, _=None):
        if self.glisse_colonne is None:
            return None
        self.glisse_colonne = None
        self.placer_separateurs()
        return "break"

    def placer_separateurs(self):
        """Place les lignes de séparation à la limite droite de chaque colonne (sauf la dernière)."""
        x = 0
        for col, ligne in zip(self.zone_spoiler["columns"], self.separateurs_spoiler):
            x += self.zone_spoiler.column(col, "width")
            ligne.place(x=x - 1, y=0, width=1, relheight=1)

    def trier_spoiler(self, colonne):
        """Clic sur un titre de colonne : trie le tableau du spoiler (un 2e clic inverse l'ordre)."""
        actuelle, inverse = self.tri_spoiler
        self.tri_spoiler = (colonne, not inverse if colonne == actuelle else False)
        self.afficher_resultat()

    def notes_pleine_largeur(self, racine_widget):
        """Les petites notes grises suivent la largeur de leur carte (au lieu d'une largeur fixe qui laisse la
        moitié droite des cartes vide) : chaque note se recalcule quand sa carte change de taille."""
        def parcourir(w):
            for enfant in w.winfo_children():
                if isinstance(enfant, ttk.Label) and str(enfant.cget("style")) in ("Note.TLabel", "Alerte.TLabel",
                                                                                    "Danger.TLabel"):
                    try:
                        retrait = enfant.pack_info().get("padx", 0)
                    except tk.TclError:
                        retrait = 0
                    if isinstance(retrait, (tuple, list)):
                        retrait = retrait[0]
                    elif isinstance(retrait, str):
                        retrait = int(str(retrait).split()[0])
                    enfant.master.bind("<Configure>", lambda e, l=enfant, r=int(retrait):
                                       l.configure(wraplength=max(160, e.width - r - 12)), add="+")
                parcourir(enfant)
        parcourir(racine_widget)

    def afficher_liste_bonus(self):
        """Cases des armes bonus sous « Armes bonus » (seulement quand la case est cochée)."""
        if self.armes_bonus.get():
            self.liste_bonus.pack(anchor="w", padx=(27, 0), pady=(4, 0), after=self.note_bonus)
        else:
            self.liste_bonus.pack_forget()

    def armes_bonus_choisies(self):
        """Ids des armes bonus cochées (vide si l'option est décochée)."""
        if not self.armes_bonus.get():
            return set()
        return {ident for ident, v in self.bonus_coches.items() if v.get()}

    def afficher_liste_armes(self):
        """Liste des armes sous « Armes aléatoires » (seulement quand la case est cochée).
        Une arme dont l'id n'est pas encore connu reste grisée ; celle de l'autre personnage est cachée."""
        if self.armes.get():
            self.liste_armes.pack(anchor="w", padx=(27, 0), pady=(4, 0), after=self.note_armes)
        else:
            self.liste_armes.pack_forget()
        # seulement les armes du personnage choisi (lance-grenades : Jill, lance-flammes : Chris ; tests en jeu du
        # 21/11/2026 : l'autre personnage ne peut pas s'en servir), dans l'ordre de gen.ARMES
        for case, id_arme, perso in self.cases_armes.values():
            case.pack_forget()
            if perso in (None, self.personnage.get()):
                case.pack(anchor="w")
                case.state(["!disabled"] if id_arme is not None else ["disabled"])
        if hasattr(self, "case_arme_depart"):
            self.case_arme_depart.state(["!disabled"] if self.armes.get() else ["disabled"])
        self.maj_autodefense()

    def maj_autodefense(self):
        """« Pistolet d'autodéfense au départ possible » : seulement avec les armes aléatoires et l'arme garantie."""
        if hasattr(self, "case_autodefense"):
            dispo = self.armes.get() and self.arme_depart.get()
            self.case_autodefense.state(["!disabled"] if dispo else ["disabled"])

    def maj_personnage(self):
        """Personnage choisi (Jill depuis le 04/12/2026) : difficultés relevées pour lui (DIFFICULTES_DISPO) ; avec
        Jill, « Une fois de plus » n'est pas encore proposée (gen.OPTIONS_CHRIS_SEULEMENT)."""
        if not hasattr(self, "radios_partie"):
            return
        jill = self.personnage.get() == "Jill"
        dispos = DIFFICULTES_DISPO[self.personnage.get()]
        for valeur, radio in self.radios_partie.items():
            radio.state(["!disabled"] if valeur in dispos else ["disabled"])
            # libellé selon le personnage : « à venir » si pas relevée, « provisoire » si reprise des données de Benn
            suffixe = ("" if valeur not in dispos else
                       f"  · {self.t('provisoire')}" if valeur.split(":", 1)[1] in DIFFICULTES_PROVISOIRES[self.personnage.get()]
                       else "")
            if valeur not in dispos:
                suffixe = f"  · {self.t('a_venir')}"
            radio.configure(text=self.libelles_partie[valeur] + suffixe)
        if self.choix_partie.get() not in dispos:
            self.choix_partie.set(dispos[0])
        self.choisir_partie()
        # arme garantie : avec Jill, elle remplace le pistolet de départ (generateur_seed.remplacer_pistolet_jill)
        self.note_arme_depart.configure(text=self.t("note_arme_depart_jill" if jill else "note_arme_depart"))
        # ce qui n'existe que dans le jeu d'un personnage n'est montré qu'avec lui (Jojo, 04/12/2026) : tuile des
        # bouteilles vides et briquet (Jill), vieilles clés (Chris)
        if jill:
            self.tuile_bouteilles.pack(fill="x", pady=(16, 0))
        else:
            self.tuile_bouteilles.pack_forget()
        if jill:                             # lance-flammes : Chris seulement
            self.bloc_lance_flammes.pack_forget()
        else:
            self.bloc_lance_flammes.pack(anchor="w", fill="x")
        for bloc, perso, place in self.blocs_personnage:
            if perso == self.personnage.get():
                bloc.pack(anchor="w", fill="x")
            else:
                bloc.pack_forget()
                # sans enfant, Tk garde l'ancienne taille du cadre (grand vide à la place des vieilles clés, Jojo
                # 05/12/2026) : on la remet à 1 pixel
                place.configure(height=1)
        self.afficher_liste_armes()

    def maj_cases_logique(self):
        """« Fin garantie seulement » et « Sans logique » n'ont d'effet qu'avec les clés ou les objets d'énigme
        aléatoires : grisées (et décochées) sinon (remarque du joueur, 27/11/2026)."""
        if not hasattr(self, "case_sans_logique"):
            return
        actif = self.cles.get() or self.enigmes.get()
        for case, var in ((self.case_fin_garantie, self.fin_garantie), (self.case_sans_logique, self.sans_logique)):
            case.state(["!disabled"] if actif else ["disabled"])
            if not actif:
                var.set(False)

    def afficher_listes_logique(self):
        """Listes des clés / objets d'énigme, seulement quand leur option est cochée."""
        self.maj_cases_logique()
        for var, note, liste in self.listes_logique.values():
            if var.get():
                liste.pack(anchor="w", padx=(27, 0), pady=(4, 0), after=note)
            else:
                liste.pack_forget()

    def afficher_disques_mo(self):
        """Choix des 3 disques MO, seulement quand « Disque MO » est coché."""
        if not hasattr(self, "liste_disques_mo"):
            return
        if self.disques_mo.get():
            self.liste_disques_mo.pack(anchor="w", padx=(27, 0), after=self.place_disques_mo)
        else:
            self.liste_disques_mo.pack_forget()

    def afficher_vieilles(self):
        """Choix des 5 vieilles clés, seulement quand « Vieille clé » est cochée."""
        if not hasattr(self, "liste_vieilles"):
            return
        if self.cles_cochees[44].get():
            self.liste_vieilles.pack(anchor="w", padx=(27, 0), after=self.place_vieilles)
        else:
            self.liste_vieilles.pack_forget()

    def cles_choisies(self):
        """Ids des clés cochées (vieille clé : seulement si au moins une des 5 est cochée)."""
        ids = {i for i, v in self.cles_cochees.items() if v.get()}
        if not any(v.get() for v in self.vieilles_cochees.values()):
            ids.discard(44)
        return ids

    def enigmes_choisies(self):
        """Ids des objets d'énigme cochés (les disques MO seulement si « Disque MO » est coché)."""
        return {i for i, v in self.enigmes_cochees.items()
                if v.get() and (i not in (93, 94, 95) or self.disques_mo.get())}

    def armes_choisies(self):
        """Ids des armes cochées et utilisables (envoyés au générateur)."""
        return {id_arme for cle, (case, id_arme, perso) in self.cases_armes.items()
                if id_arme is not None and perso in (None, self.personnage.get()) and self.armes_cochees[cle].get()}

    def spoiler_actuel(self):
        """(titre, contenu de la seed .json) du spoiler : dernière seed générée, sinon celle installée dans le jeu."""
        if self.dernier_resultat and self.dernier_resultat[1]:
            return self.t("spoiler_genere"), self.dernier_resultat[1]
        dossier = self.dossier_jeu.get()
        seed = gen.seed_installee(dossier) if dossier and Path(dossier).exists() else None
        if seed:
            base = f"seed_{seed[0]}{'_armes' if seed[1] else ''}"
            # avec ou sans armes bonus : on prend le spoiler le plus récent de cette graine
            fichiers = [f for f in (self.dossier_seeds / f"{base}.json",
                                    self.dossier_seeds / f"{base}_bonus.json") if f.exists()]
            if fichiers:
                fichier = max(fichiers, key=lambda f: f.stat().st_mtime)
                try:
                    return self.t("spoiler_installe"), json.loads(fichier.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    pass
        return None, None

    # --- onglet « Info » : crédits et liens
    def lien(self, parent, texte, url):
        """Texte cliquable qui ouvre une page dans le navigateur."""
        l = ttk.Label(parent, text=texte, style="Lien.TLabel", cursor="hand2")
        l.bind("<Button-1>", lambda _: webbrowser.open(url))
        return l

    def construire_info(self, page):
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        defile = Defilable(page)
        defile.grid(row=0, column=0, sticky="nsew")
        cadre = defile.interieur
        # Jojo, 09/12/2026 : tout voir sans défiler, sans grands vides. À gauche le projet (avec l'auteur), à droite
        # les gros bêta-testeurs au-dessus des testeurs ; les remerciements sur toute la largeur en dessous
        cadre.columnconfigure((0, 1), weight=1, uniform="info")
        largeur = 470

        projet, p = self.carte(cadre, self.t("carte_projet"))
        projet.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        ttk.Label(p, text=f"{NOM_APPLI}  ·  v{VERSION}", style="Nom.TLabel"
                  ).pack(anchor="w")
        ttk.Label(p, text=self.t("info_description"), style="Carte.TLabel", wraplength=largeur,
                  justify="left").pack(anchor="w", pady=(4, 6))
        self.lien(p, "→  " + self.t("lien_projet"), URL_DEPOT).pack(anchor="w")

        for nom, nom_complet, url in AUTEURS:                # auteur : une seule ligne dans la carte Projet
            ligne = ttk.Frame(p, style="Carte.TFrame", borderwidth=0)
            ligne.pack(anchor="w", pady=(10, 0))
            ttk.Label(ligne, text=self.t("carte_auteur"), style="Mot.TLabel").pack(side="left", padx=(0, 10))
            ttk.Label(ligne, text=nom, style="Nom.TLabel").pack(side="left")
            ttk.Label(ligne, text=nom_complet, style="Mot.TLabel").pack(side="left", padx=(10, 0), pady=(1, 0))
            if url:
                self.lien(p, "→  " + self.t("lien_profil"), url).pack(anchor="w", pady=(2, 0))
        ttk.Label(p, text=self.t("info_licence"), style="Note.TLabel", wraplength=largeur, justify="left"
                  ).pack(anchor="w", pady=(8, 0))
        ttk.Label(p, text=self.t("info_fan"), style="Note.TLabel", wraplength=largeur, justify="left"
                  ).pack(anchor="w")

        # très gros bêta-testeurs (cadre doré), puis les testeurs
        droite = ttk.Frame(cadre)
        droite.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        droite.columnconfigure(0, weight=1)
        droite.rowconfigure(1, weight=1)
        grands, gt = self.carte(droite, self.t("carte_grands_testeurs"), doree=True)
        grands.grid(row=0, column=0, sticky="nsew")
        tests, te = self.carte(droite, self.t("carte_tests"))
        tests.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        for te, nom, nom_complet, mot, role in ([(gt, *x) for x in GRANDS_TESTEURS] + [(te, *x) for x in TESTEURS]):
            ligne = ttk.Frame(te, style="Carte.TFrame", borderwidth=0)
            ligne.pack(anchor="w")
            ttk.Label(ligne, text=nom, style="Nom.TLabel").pack(side="left")
            if role:
                ttk.Label(ligne, text=self.t(role), style="Mot.TLabel").pack(side="left", padx=(10, 0), pady=(1, 0))
            if mot:
                ttk.Label(ligne, text=f"« {mot} »", style="Mot.TLabel").pack(side="left", padx=(10, 0), pady=(1, 0))
                if SOUS_WINDOWS:                      # sous Linux, pas toujours de police d'emoji
                    ttk.Label(ligne, text="👊", style="Emoji.TLabel").pack(side="left", padx=(6, 0))
            if nom_complet:
                ttk.Label(te, text=nom_complet, style="Carte.TLabel").pack(anchor="w", pady=(0, 6))
            else:
                ligne.pack_configure(pady=(0, 6))

        merci, m = self.carte(cadre, self.t("carte_remerciements"))
        merci.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(12, 0))
        for cle, lien in (("info_bhdtool", ("github.com/eleval/BhdTool", "https://github.com/eleval/BhdTool")),
                          ("info_fluffyquack", None),
                          ("info_archipelago", ("archipelago.gg", "https://archipelago.gg")),
                          ("info_inspiration", None)):
            ligne = ttk.Frame(m, style="Carte.TFrame", borderwidth=0)
            ligne.pack(anchor="w", fill="x", pady=(0, 4))
            ttk.Label(ligne, text="•", style="Carte.TLabel").pack(side="left", anchor="n", padx=(0, 8))
            ttk.Label(ligne, text=self.t(cle), style="Carte.TLabel", wraplength=1000, justify="left"
                      ).pack(side="left", anchor="n")
            if lien:
                self.lien(ligne, "→  " + lien[0], lien[1]).pack(side="left", anchor="n", padx=(12, 0))

    # --- onglet « Archipelago » (version de test, 09/12/2026) : connexion à une partie, journal
    def construire_archipelago(self, page):
        """Onglet Archipelago (refait le 10/12/2026, Jojo et ses amis : l'ancien était trop tassé) : un bandeau
        d'état toujours visible (état, joueur, serveur, bouton Activer / Désactiver, dernier message) puis quatre
        sous-onglets : Jouer (connexion + rappel de la malle), Préparer apworld / yaml, En jeu (malle à distance et
        ses touches, ce qui change, limites) et Journal (sur toute la hauteur)."""
        page.columnconfigure(0, weight=1)
        page.rowconfigure(1, weight=1)

        # variables gardées d'une construction à l'autre (changement de langue) ; serveur et nom mémorisés
        if not hasattr(self, "ap_serveur"):
            prefs = lire_preferences()
            self.ap_serveur = tk.StringVar(value=prefs.get("ap_serveur", "archipelago.gg:38281"))
            self.ap_joueur = tk.StringVar(value=prefs.get("ap_joueur", ""))
            self.ap_mot_de_passe = tk.StringVar()
            self.ap_deathlink = tk.BooleanVar(value=prefs.get("ap_deathlink") == "1")
            self.ap_client = None
            self.ap_etat_actuel = "deconnecte"
            self.ap_messages = []                   # (heure, Msg, genre) : réaffichés après un changement de langue
            self.ap_file = queue.Queue()
            self.ap_langue = self.langue.get()
            self.ap_sous_index = 0
            self.after(200, self.ap_lire_file)
        if getattr(self, "ap_capture", None) is not None:
            self.unbind_all("<KeyPress>")
        self.ap_capture = None                      # capture d'une touche du clavier en cours (bind_all)
        DEMI, PLEIN = 470, 1000

        def texte(parent, cle, style="Carte.TLabel", largeur=DEMI, **valeurs):
            etiquette = ttk.Label(parent, text=self.t(cle, **valeurs) if valeurs else self.t(cle), style=style,
                                  wraplength=largeur, justify="left")
            etiquette.pack(anchor="w", fill="x")
            return etiquette

        def champ(parent, ligne, cle, variable, cache=False):
            ttk.Label(parent, text=self.t(cle), style="Carte.TLabel").grid(row=ligne, column=0, sticky="w",
                                                                        pady=4, padx=(0, 12))
            entree = ttk.Entry(parent, textvariable=variable, width=28, font=(POLICE, 11), show="•" if cache else "")
            entree.grid(row=ligne, column=1, sticky="w", pady=4)
            self.ap_champs.append(entree)

        def carte(parent, cle, doree=False, rouge=False, **grille):
            cadre, interieur = self.carte(parent, self.t(cle), doree=doree, rouge=rouge)
            cadre.grid(sticky="nsew", **grille)
            return interieur

        # --- bandeau d'état (toujours visible) : ● état · joueur · serveur  [Activer / Désactiver]
        bandeau = ttk.Frame(page, style="Carte.TFrame", padding=(16, 10, 16, 10))
        bandeau.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        bandeau.columnconfigure(0, weight=1)
        # à gauche : la ligne d'état (et le dernier message dessous), centrée en hauteur avec le bouton à droite
        gauche = ttk.Frame(bandeau, style="Carte.TFrame", borderwidth=0)
        gauche.grid(row=0, column=0, sticky="w", padx=(8, 0))     # rond moins collé au bord (Jojo)
        gauche.columnconfigure(2, weight=1)
        # point dessiné (un caractère « ● » se pose plus bas que le texte) : centré avec l'état et le détail
        # (Jojo, 10/12/2026 : point, état, joueur et serveur mal alignés ; détail trop petit et trop collé)
        # image lissée (Jojo : le rond du Canvas, sans anticrénelage, avait l'air déformé)
        self.ap_point = tk.Label(gauche, image=self.rond(COULEURS["discret"]), bg=COULEURS["carte"], borderwidth=0)
        self.ap_point.grid(row=0, column=0, sticky="", padx=(0, 16), pady=(4, 0))   # centré sur les lettres
        self.ap_etiquette = tk.Label(gauche, font=(POLICE, 12, "bold"), bg=COULEURS["carte"], fg=COULEURS["texte"],
                                     borderwidth=0, padx=0, pady=0)
        self.ap_etiquette.grid(row=0, column=1, sticky="")
        self.ap_detail = tk.Label(gauche, font=(POLICE, 11), bg=COULEURS["carte"], fg=COULEURS["discret"],
                                  borderwidth=0, padx=0, pady=0)
        self.ap_detail.grid(row=0, column=2, sticky="w", padx=(28, 0))
        self.ap_bouton = ttk.Button(bandeau, style="Accent.TButton", command=self.ap_basculer)
        self.ap_bouton.grid(row=0, column=1, sticky="e", padx=(12, 0))
        # dernier message du journal : visible quel que soit le sous-onglet (erreurs de connexion, seed installée…)
        self.ap_dernier = ttk.Label(gauche, style="Note.TLabel", wraplength=PLEIN - 220, justify="left")
        self.ap_dernier.grid(row=1, column=1, columnspan=2, sticky="w", pady=(2, 0))
        self.ap_dernier.grid_remove()               # montré au premier message

        # --- sous-onglets
        self.ap_sous = ttk.Notebook(page, style="Sous.TNotebook")
        self.ap_sous.grid(row=1, column=0, sticky="nsew")
        pages = {}
        for cle in ("ap_onglet_jouer", "ap_onglet_preparer", "ap_onglet_en_jeu", "carte_ap_journal"):
            conteneur = ttk.Frame(self.ap_sous, padding=(0, 12, 0, 0))
            self.ap_sous.add(conteneur, text=self.t(cle))
            if cle == "carte_ap_journal":           # le journal prend toute la hauteur : pas de défilement
                pages[cle] = conteneur
                continue
            defile = Defilable(conteneur)
            defile.pack(fill="both", expand=True)
            pages[cle] = defile.interieur
            pages[cle].columnconfigure((0, 1), weight=1, uniform="ap")
        self.ap_sous.select(min(self.ap_sous_index, 3))
        self.ap_sous.bind("<<NotebookTabChanged>>",
                          lambda _: setattr(self, "ap_sous_index", self.ap_sous.index("current")))

        self.ap_champs = []
        # === Jouer : la connexion, puis un rappel de la malle (pour que personne ne la rate)
        jouer = pages["ap_onglet_jouer"]
        c = carte(jouer, "carte_ap_connexion", row=0, column=0, columnspan=2)
        c.columnconfigure(2, weight=1)
        champ(c, 0, "ap_serveur", self.ap_serveur)
        champ(c, 1, "ap_joueur", self.ap_joueur)
        champ(c, 2, "ap_mot_de_passe", self.ap_mot_de_passe, cache=True)
        # DeathLink (11/12/2026) : mémorisé tout de suite (le client invisible le lit au lancement du jeu)
        ttk.Checkbutton(c, text=self.t("ap_deathlink"), variable=self.ap_deathlink,
                        command=lambda: enregistrer_preference("ap_deathlink", "1" if self.ap_deathlink.get() else "0")
                        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))
        self.ap_note_nom = ttk.Label(c, text=self.t("ap_nom_verrouille"), style="Note.TLabel", wraplength=DEMI,
                                     justify="left")
        self.ap_note_nom.grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))
        droite = ttk.Frame(c, style="Carte.TFrame", borderwidth=0)
        droite.grid(row=0, column=2, rowspan=5, sticky="nw", padx=(28, 0))
        texte(droite, "ap_fermer_appli", style="OkGras.TLabel", largeur=420)
        texte(droite, "ap_note_activer_court", style="Note.TLabel", largeur=420).pack_configure(pady=(8, 0))
        # Linux / Steam Deck : le client démarre avec le jeu par l'option de lancement Steam (à coller)
        self.ap_cadre_linux = ttk.Frame(c, style="Carte.TFrame", borderwidth=0)
        self.ap_cadre_linux.grid(row=5, column=0, columnspan=3, sticky="we", pady=(12, 0))
        ttk.Label(self.ap_cadre_linux, text=self.t("ap_option_linux"), style="Carte.TLabel", wraplength=PLEIN,
                  justify="left").pack(anchor="w")
        ligne_option = ttk.Frame(self.ap_cadre_linux, style="Carte.TFrame", borderwidth=0)
        ligne_option.pack(anchor="w", fill="x", pady=(4, 0))
        self.ap_option_linux = tk.StringVar()
        ttk.Entry(ligne_option, textvariable=self.ap_option_linux, width=40, font=(POLICE, 10), state="readonly"
                  ).pack(side="left", fill="x", expand=True)
        ttk.Button(ligne_option, text=self.t("copier"), command=self.ap_copier_option_linux
                   ).pack(side="left", padx=(8, 0))

        m = carte(jouer, "carte_ap_malle", doree=True, row=1, column=0, columnspan=2, pady=(12, 0))
        self.ap_malle_rappel = texte(m, "ap_malle_rappel", largeur=PLEIN, **self.ap_noms_touches())
        plus = ttk.Label(m, text=self.t("ap_malle_plus"), style="Lien.TLabel", cursor="hand2")
        plus.pack(anchor="w", pady=(6, 0))
        plus.bind("<Button-1>", lambda _: self.ap_sous.select(2))

        # === Préparer apworld / yaml : présentation, puis les deux fichiers côte à côte
        prep = pages["ap_onglet_preparer"]
        i = carte(prep, "carte_archipelago", row=0, column=0, columnspan=2)
        texte(i, "ap_resume", largeur=PLEIN)
        self.lien(i, "→  archipelago.gg", "https://archipelago.gg").pack(anchor="w", pady=(6, 0))

        e1 = carte(prep, "ap_carte_monde", rouge=True, row=1, column=0, pady=(12, 0), padx=(0, 6))
        texte(e1, "ap_prep_monde")
        ttk.Button(e1, text=self.t("ap_apworld"), command=self.ap_installer_apworld).pack(anchor="w", pady=(12, 0))

        e2 = carte(prep, "ap_carte_yaml", rouge=True, row=1, column=1, pady=(12, 0), padx=(6, 0))
        texte(e2, "ap_prep_yaml")
        nom = ttk.Frame(e2, style="Carte.TFrame", borderwidth=0)
        nom.pack(anchor="w", pady=(8, 0))
        champ(nom, 0, "ap_joueur", self.ap_joueur)  # même nom que dans « Jouer » (le .yaml et la connexion)
        boutons = ttk.Frame(e2, style="Carte.TFrame", borderwidth=0)
        boutons.pack(anchor="w", pady=(8, 0))
        ttk.Button(boutons, text=self.t("ap_yaml"), command=self.ap_creer_yaml).pack(side="left")
        # cliquable seulement s'il existe déjà un .yaml ; grisé, il garde un contour (Jojo, 10/12/2026)
        self.ap_cadre_yaml = tk.Frame(boutons, bg=COULEURS["grise"], padx=1, pady=1)
        self.ap_cadre_yaml.pack(side="left", padx=(8, 0))
        self.ap_bouton_yaml = ttk.Button(self.ap_cadre_yaml, text=self.t("ap_yaml_emplacement"),
                                         command=self.ap_montrer_yaml)
        self.ap_bouton_yaml.pack()

        # === En jeu : la malle à distance (fonctionnement + touches réglables), ce qui change, limites
        jeu = pages["ap_onglet_en_jeu"]
        m = carte(jeu, "carte_ap_malle", doree=True, row=0, column=0, columnspan=2)
        self.ap_malle_touches = texte(m, "ap_malle_touches2", style="ToucheOr.TLabel", largeur=PLEIN,
                                      **self.ap_noms_touches())
        self.ap_malle_comment = texte(m, "ap_malle_comment", largeur=PLEIN, **self.ap_noms_touches())
        self.ap_malle_comment.pack_configure(pady=(8, 0))
        ttk.Label(m, text=self.t("ap_touches_titre").upper(), style="SectionOr.TLabel").pack(anchor="w",
                                                                                           pady=(14, 6))
        reglage = ttk.Frame(m, style="Carte.TFrame", borderwidth=0)
        reglage.pack(anchor="w")
        ttk.Label(reglage, text=self.t("ap_touche_clavier"), style="Carte.TLabel").grid(row=0, column=0, sticky="w",
                                                                                     padx=(0, 12), pady=4)
        self.ap_bouton_touche = ttk.Button(reglage, command=self.ap_capturer_touche, width=14)
        self.ap_bouton_touche.grid(row=0, column=1, sticky="w", pady=4)
        ttk.Label(reglage, text=self.t("ap_touche_manette"), style="Carte.TLabel").grid(row=1, column=0, sticky="w",
                                                                                     padx=(0, 12), pady=4)
        noms = [n for n, _ in BOUTONS_MANETTE]
        self.ap_bouton1 = tk.StringVar()
        self.ap_bouton2 = tk.StringVar()
        manette = ttk.Frame(reglage, style="Carte.TFrame", borderwidth=0)
        manette.grid(row=1, column=1, sticky="w", pady=4)
        for n, variable in enumerate((self.ap_bouton1, self.ap_bouton2)):
            if n:
                ttk.Label(manette, text="+", style="Carte.TLabel").pack(side="left", padx=6)
            choix = ttk.Combobox(manette, values=noms if n == 0 else ["—"] + noms, textvariable=variable,
                                 state="readonly", width=8, font=(POLICE, 10))
            choix.pack(side="left")
            choix.bind("<<ComboboxSelected>>", lambda _: self.ap_enregistrer_manette())
        self.ap_etat_touches = ttk.Label(m, text=self.t("ap_touches_note"), style="Note.TLabel", wraplength=PLEIN,
                                         justify="left")
        self.ap_etat_touches.pack(anchor="w", fill="x", pady=(8, 0))
        self.ap_afficher_touches()

        j = carte(jeu, "carte_ap_en_jeu", row=1, column=0, columnspan=2, pady=(12, 0))
        j.columnconfigure((0, 1), weight=1, uniform="points")
        for n, cle in enumerate(("ap_point_objets", "ap_point_messages", "ap_point_recus", "ap_point_defense",
                                 "ap_point_cles", "ap_point_fin", "ap_point_deathlink")):
            # « Titre : explication » -> titre en gras sur sa ligne, explication dessous
            titre, suite = (re.split(r"\s?:\s|：", self.t(cle), maxsplit=1) + [""])[:2]
            point = ttk.Frame(j, style="Carte.TFrame", borderwidth=0)
            point.grid(row=n // 2, column=n % 2, sticky="nw", pady=(0, 8), padx=(0, 16) if n % 2 == 0 else 0)
            ttk.Label(point, text=titre if suite else "", style="Point.TLabel").pack(anchor="w")
            ttk.Label(point, text=suite[:1].upper() + suite[1:] if suite else titre, style="Carte.TLabel",
                      wraplength=DEMI - 20, justify="left").pack(anchor="w", fill="x")

        lim = carte(jeu, "ap_carte_limites", row=2, column=0, columnspan=2, pady=(12, 0))
        texte(lim, "ap_limites", style="Alerte.TLabel", largeur=PLEIN)

        # === Journal : toute la hauteur
        jour = pages["carte_ap_journal"]
        zone = tk.Frame(jour, bg=COULEURS["bord"], padx=1, pady=1)
        zone.pack(fill="both", expand=True)
        self.ap_journal = tk.Text(zone, width=1, height=6, wrap="word", state="disabled", font=self.police_texte(),
                                  bg=COULEURS["journal"], fg=COULEURS["texte"], insertbackground=COULEURS["texte"],
                                  selectbackground=COULEURS["accent"], relief="flat", borderwidth=0,
                                  padx=12, pady=10, highlightthickness=0)
        for genre, couleur in (("ok", "#7bd88f"), ("alerte", "#ffb454")):
            self.ap_journal.tag_configure(genre, foreground=couleur)
        defil = ttk.Scrollbar(zone, orient="vertical", style="Mince.Vertical.TScrollbar",
                              command=self.ap_journal.yview)
        self.ap_journal.configure(yscrollcommand=defil.set)
        defil.pack(side="right", fill="y")
        self.ap_journal.pack(side="left", fill="both", expand=True)
        for heure, message, genre in self.ap_messages:
            self.ap_ecrire(message, genre, heure=heure)
        for interieur in pages.values():
            self.notes_pleine_largeur(interieur)
        self.ap_afficher_etat()

    def rond(self, couleur, taille=14, fond=None):
        """Petit rond lissé (Tk ne lisse pas les ovales) : chaque pixel prend la part du disque qui le couvre
        (8 × 8 points), mélangée avec le fond. Images gardées en cache (sinon Tk les oublie)."""
        fond = fond or COULEURS["carte"]
        cache = self.__dict__.setdefault("_ronds", {})
        cle = (couleur, taille, fond)
        if cle not in cache:
            c1 = [int(couleur[i:i + 2], 16) for i in (1, 3, 5)]
            c0 = [int(fond[i:i + 2], 16) for i in (1, 3, 5)]
            image = tk.PhotoImage(width=taille, height=taille)
            r, n = taille / 2, 8
            lignes = []
            for y in range(taille):
                ligne = []
                for x in range(taille):
                    dedans = sum((x + (i + .5) / n - r) ** 2 + (y + (j + .5) / n - r) ** 2 <= (r - .5) ** 2
                                 for i in range(n) for j in range(n)) / (n * n)
                    ligne.append("#%02x%02x%02x" % tuple(round(a + (b - a) * dedans) for a, b in zip(c0, c1)))
                lignes.append("{" + " ".join(ligne) + "}")
            image.put(" ".join(lignes))
            cache[cle] = image
        return cache[cle]

    # --- touches de la malle à distance (ToucheMalle / BoutonsMalle de randomizer.ini, lues par la DLL au lancement)
    def ap_touches_actuelles(self):
        """(code de touche Windows, masque XInput) écrits dans randomizer.ini, sinon ceux par défaut de la DLL."""
        dossier = self.dossier_jeu.get()
        valeurs = []
        for cle, defaut in (("ToucheMalle", 0x42), ("BoutonsMalle", 0xC0)):
            brut = lire_option_ini(dossier, cle) if dossier and Path(dossier).is_dir() else None
            try:
                valeurs.append(int(brut, 0) if brut else defaut)
            except ValueError:
                valeurs.append(defaut)
        return tuple(valeurs)

    def ap_noms_touches(self):
        touche, masque = self.ap_touches_actuelles()
        boutons = [n for n, b in BOUTONS_MANETTE if masque & b]
        return {"clavier": nom_touche(touche), "manette": " + ".join(boutons) or "—"}

    def ap_afficher_touches(self):
        """Touches à jour partout : textes de la malle (Jouer et En jeu), bouton du clavier, listes de la manette."""
        noms = self.ap_noms_touches()
        for etiquette, cle in ((self.ap_malle_rappel, "ap_malle_rappel"), (self.ap_malle_touches, "ap_malle_touches2"),
                               (self.ap_malle_comment, "ap_malle_comment")):
            etiquette.configure(text=self.t(cle, **noms))
        if self.ap_capture is None:
            self.ap_bouton_touche.configure(text=noms["clavier"])
        _touche, masque = self.ap_touches_actuelles()
        boutons = [n for n, b in BOUTONS_MANETTE if masque & b]
        self.ap_bouton1.set(boutons[0] if boutons else BOUTONS_MANETTE[0][0])
        self.ap_bouton2.set(boutons[1] if len(boutons) > 1 else "—")

    def ap_ecrire_touche(self, cle, valeur):
        """Écrit ToucheMalle / BoutonsMalle dans randomizer.ini (jamais pendant que le jeu tourne). Vrai si fait."""
        dossier = self.dossier_jeu.get()
        if not dossier or not Path(dossier).is_dir():
            self.ap_etat_touches.configure(text=self.t("qdv_pas_de_jeu"), style="Alerte.TLabel")
            return False
        if qualite_vie.jeu_lance():
            self.ap_etat_touches.configure(text=self.t("qdv_jeu_lance_option"), style="Alerte.TLabel")
            return False
        try:
            ecrire_option_ini(dossier, cle, str(valeur))
        except OSError as e:
            self.ap_etat_touches.configure(text=str(e), style="Alerte.TLabel")
            return False
        self.ap_etat_touches.configure(text=self.t("ap_touches_enregistrees"), style="Ok.TLabel")
        return True

    def ap_capturer_touche(self):
        """Clic sur le bouton du clavier : la prochaine touche appuyée devient la touche de la malle (Échap annule)."""
        if self.ap_capture is not None:
            return
        self.ap_bouton_touche.configure(text="…")
        self.ap_etat_touches.configure(text=self.t("ap_touche_attente"), style="Alerte.TLabel")

        def touche(evenement):
            self.unbind_all("<KeyPress>")
            self.ap_capture = None
            if evenement.keysym != "Escape":
                vk = vk_depuis_keysym(evenement.keysym)
                if vk is None:
                    self.ap_afficher_touches()
                    self.ap_etat_touches.configure(text=self.t("ap_touche_invalide"), style="Alerte.TLabel")
                    return "break"
                self.ap_ecrire_touche("ToucheMalle", vk)
            else:
                self.ap_etat_touches.configure(text=self.t("ap_touches_note"), style="Note.TLabel")
            self.ap_afficher_touches()
            return "break"

        self.ap_capture = self.bind_all("<KeyPress>", touche)

    def ap_enregistrer_manette(self):
        b1, b2 = self.ap_bouton1.get(), self.ap_bouton2.get()
        if b1 == b2:
            self.ap_afficher_touches()
            self.ap_etat_touches.configure(text=self.t("ap_touches_identiques"), style="Alerte.TLabel")
            return
        masque = sum(b for n, b in BOUTONS_MANETTE if n in (b1, b2))
        self.ap_ecrire_touche("BoutonsMalle", masque)
        etat = (self.ap_etat_touches.cget("text"), self.ap_etat_touches.cget("style"))
        self.ap_afficher_touches()
        self.ap_etat_touches.configure(text=etat[0], style=etat[1])

    def ap_ecrire(self, message, genre="info", heure=None):
        """heure : déjà noté (réaffichage après un changement de langue) ; sinon nouveau message, gardé."""
        if heure is None:
            heure = time.strftime("%H:%M:%S")
            self.ap_messages.append((heure, message, genre))
            del self.ap_messages[:-300]
        if not hasattr(self, "ap_journal"):
            return
        texte = heure + "  " + textes.rendre(message, self.langue.get())
        try:
            self.ap_dernier.configure(text=texte, style={"ok": "Ok.TLabel", "alerte": "Alerte.TLabel"}.get(
                genre, "Note.TLabel"))
            self.ap_dernier.grid()
        except (AttributeError, tk.TclError):
            pass
        self.ap_journal.configure(state="normal")
        self.ap_journal.insert("end", texte + "\n", (genre,) if genre in ("ok", "alerte") else ())
        self.ap_journal.see("end")
        self.ap_journal.configure(state="disabled")

    def ap_lire_file(self):
        """Événements du fil du client (jamais d'appel à l'interface depuis le fil)."""
        self.ap_langue = self.langue.get()          # lue par le fil (une variable Tk ne se lit pas hors du fil)
        try:
            while True:
                message, genre = self.ap_file.get_nowait()
                if genre == "etat":
                    self.ap_etat_actuel = message
                    if message == "active":
                        self.ap_activation_reussie()
                    if message in ("active", "deconnecte") and self.ap_client and (
                            message == "active" or not self.ap_client.is_alive()):
                        self.ap_client.arreter()
                        self.ap_client = None
                    self.ap_afficher_etat()
                else:
                    self.ap_ecrire(message, genre)
        except queue.Empty:
            pass
        self.after(200, self.ap_lire_file)

    def ap_actif(self):
        """Archipelago activé : le client invisible se lancera avec le jeu."""
        return lire_preferences().get("ap_auto") == "1"

    def ap_commande_client(self):
        """Ligne de commande du client invisible (l'exe, ou Python avec le script en développement)."""
        exe, _dossier, options = steam_raccourci.commande_appli(Path(__file__))
        return " ".join(x for x in (f'"{exe}"', options, "--archipelago") if x)

    def ap_afficher_etat(self):
        if not hasattr(self, "ap_bouton"):
            return
        en_cours, actif = self.ap_client is not None, self.ap_actif()
        self.ap_bouton.configure(text=self.t("ap_desactiver" if actif and not en_cours else "ap_activer"))
        self.ap_bouton.state(["disabled"] if en_cours else ["!disabled"])
        if en_cours:
            cle, style = "ap_etat_connexion", "Alerte.TLabel"
        elif actif:
            cle, style = "ap_etat_active", "Ok.TLabel"
        else:
            cle, style = "ap_etat_inactif", "Note.TLabel"
        couleur = COULEURS["or" if en_cours else "ok" if actif else "discret"]
        self.ap_etiquette.configure(text=self.t(cle), fg=couleur if en_cours or actif else COULEURS["texte"])
        self.ap_point.configure(image=self.rond(couleur))
        self.ap_detail.configure(text=f"{self.ap_joueur.get()}   ·   {self.ap_serveur.get()}" if actif or en_cours
                                 else "")
        for champ in self.ap_champs:
            champ.state(["disabled"] if en_cours or actif else ["!disabled"])
        if actif and not en_cours:
            self.ap_note_nom.grid()
        else:
            self.ap_note_nom.grid_remove()
        dossier = self.ap_dossier_yaml()
        existe = dossier.is_dir() and any(dossier.glob("*.yaml"))
        self.ap_bouton_yaml.state(["!disabled"] if existe else ["disabled"])
        self.ap_cadre_yaml.configure(bg=COULEURS["carte"] if existe else COULEURS["grise"])
        if SOUS_WINDOWS or not actif:
            self.ap_cadre_linux.grid_remove()
        else:
            # le client démarre avant le jeu (en arrière-plan) ; l'option Proton de l'onglet Installation suit
            self.ap_option_linux.set(f"{self.ap_commande_client()} & {self.option_proton.get()}")
            self.ap_cadre_linux.grid()

    def ap_copier_option_linux(self):
        self.clipboard_clear()
        self.clipboard_append(self.ap_option_linux.get())
        self.ap_ecrire(textes.Msg("ap_option_copiee"), "ok")

    def ap_basculer(self):
        if self.ap_client is not None:
            return
        dossier = Path(self.dossier_jeu.get())
        if self.ap_actif():                                  # Désactiver
            enregistrer_preference("ap_auto", "0")
            if SOUS_WINDOWS and (dossier / "randomizer.ini").exists() and not qualite_vie.jeu_lance():
                ecrire_option_ini(dossier, "ClientArchipelago", None)
            self.ap_ecrire(textes.Msg("ap_desactive"), "ok")
            self.ap_afficher_etat()
            return
        serveur, joueur = self.ap_serveur.get().strip(), self.ap_joueur.get().strip()
        if not serveur or not joueur:
            self.ap_ecrire(textes.Msg("ap_champs_vides"), "alerte")
            return
        if not (dossier / "bhd.exe").exists():
            self.ap_ecrire(textes.Msg("ap_jeu_introuvable"), "alerte")
            return
        if qualite_vie.jeu_lance():                          # seed à installer, et pas deux clients en même temps
            self.ap_ecrire(textes.Msg("ap_fermer_jeu"), "alerte")
            return
        chemin = trouver_ressource(client_archipelago.FICHIER_DONNEES)
        try:
            donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
        except (OSError, TypeError, ValueError):
            self.ap_ecrire(textes.Msg("ap_donnees_absentes"), "alerte")
            return
        enregistrer_preference("ap_serveur", serveur)
        enregistrer_preference("ap_joueur", joueur)
        self.ap_client = client_archipelago.Client(
            serveur, joueur, self.ap_mot_de_passe.get(), dossier, donnees, lambda: self.ap_langue,
            lambda message, genre: self.ap_file.put((message, genre)), une_fois=True,
            deathlink=self.ap_deathlink.get())
        self.ap_afficher_etat()
        self.ap_client.start()

    def ap_activation_reussie(self):
        """Seed en place : connexion enregistrée, le client invisible prendra le relais au lancement du jeu."""
        dossier = Path(self.dossier_jeu.get())
        enregistrer_preference("ap_mdp", self.ap_mot_de_passe.get())
        enregistrer_preference("ap_dossier", str(dossier))
        enregistrer_preference("ap_auto", "1")
        # messages en jeu (11/12/2026, partie de Nefer : aucun message, MessagesJeu n'était jamais écrit) et leurs icônes
        ecrire_option_ini(dossier, "MessagesJeu", "1")
        try:
            icones_jeu.fabriquer(dossier)
        except Exception:
            pass
        if SOUS_WINDOWS:
            ecrire_option_ini(dossier, "ClientArchipelago", self.ap_commande_client())
            self.ap_ecrire(textes.Msg("ap_active_windows"), "ok")
        else:
            self.ap_ecrire(textes.Msg("ap_active_linux"), "ok")

    def ap_installer_apworld(self):
        """Monde Archipelago (re_hd_remaster.apworld) : copié dans custom_worlds d'Archipelago s'il est trouvé, sinon
        enregistré où le joueur veut (un double-clic l'installe avec l'Archipelago Launcher)."""
        source = trouver_ressource(client_archipelago.FICHIER_APWORLD)
        if not source:
            self.ap_ecrire(textes.Msg("ap_apworld_absent"), "alerte")
            return
        ecrits = client_archipelago.installer_apworld(source)
        if ecrits:
            for chemin in ecrits:
                self.ap_ecrire(textes.Msg("ap_apworld_installe", chemin=chemin), "ok")
            return
        chemin = filedialog.asksaveasfilename(title=self.t("ap_apworld"), initialfile=client_archipelago.FICHIER_APWORLD,
                                              defaultextension=".apworld", filetypes=[("Archipelago", "*.apworld")])
        if not chemin:
            return
        try:
            shutil.copyfile(source, chemin)
        except OSError as e:
            self.ap_ecrire(textes.Msg("ap_seed_erreur", e=e), "alerte")
            return
        self.ap_ecrire(textes.Msg("ap_apworld_enregistre", chemin=chemin), "ok")

    def ap_creer_yaml(self):
        """Fichier .yaml du joueur, à donner à celui qui crée la partie Archipelago."""
        joueur = self.ap_joueur.get().strip()
        if not joueur:
            self.ap_ecrire(textes.Msg("ap_yaml_nom"), "alerte")
            return
        nom = re.sub(r'[\\/:*?"<>|]', "_", joueur)
        # rangé automatiquement dans un dossier fixe (Jojo, 10/12/2026), à côté du dossier des seeds : le bouton
        # « Ouvrir l'emplacement » retrouve ainsi tous les .yaml créés, pas seulement le dernier
        chemin = self.ap_dossier_yaml() / f"{nom}.yaml"
        echappe = joueur.replace("\\", "\\\\").replace('"', '\\"')
        # difficulté et « Une fois de plus » de l'onglet Générer (Personnage et difficulté), comme les autres options
        difficulte = {"Très facile": "very_easy", "Facile": "easy", "Normal": "normal",
                      "Difficile": "hard"}.get(self.difficulte.get(), "easy")
        texte = (f'name: "{echappe}"\n'
                 f'description: "{NOM_APPLI} v{VERSION}"\n'
                 f'game: {client_archipelago.JEU}\n'
                 f'{client_archipelago.JEU}:\n'
                 f'  character: {"jill" if self.personnage.get() == "Jill" else "chris"}\n'
                 f'  difficulty: {difficulte}\n'
                 f'  once_again: {"true" if self.ufp.get() else "false"}\n'
                 f'  death_link: {"true" if self.ap_deathlink.get() else "false"}\n'
                 f'  random_weapons: {"true" if self.armes.get() else "false"}\n'
                 f'  starting_weapon: {"true" if self.arme_depart.get() else "false"}\n'
                 + "".join(f"  {cle}: {'true' if var.get() else 'false'}\n" for cle, var in (
                     ("shuffle_keys", self.cles), ("shuffle_puzzle_items", self.enigmes),
                     ("random_flamethrower", self.lance_flammes), ("random_flares", self.fusees),
                     ("dangerous_greenhouse", self.serre_dangereuse), ("self_defense_start", self.autodefense),
                     ("random_knife", self.couteau), ("random_item_box", self.malle))))
        try:
            chemin.parent.mkdir(parents=True, exist_ok=True)
            chemin.write_text(texte, encoding="utf-8")
        except OSError as e:
            self.ap_ecrire(textes.Msg("ap_seed_erreur", e=e), "alerte")
            return
        enregistrer_preference("ap_yaml", str(chemin))
        self.ap_ecrire(textes.Msg("ap_yaml_cree", chemin=str(chemin)), "ok")
        self.ap_afficher_etat()                     # le bouton « Ouvrir l'emplacement » devient cliquable

    def ap_dossier_yaml(self):
        """Dossier fixe des .yaml Archipelago (à côté du dossier des seeds)."""
        return self.dossier_seeds.parent / "yaml_archipelago"

    def ap_montrer_yaml(self):
        """Ouvre le dossier des .yaml, le dernier créé sélectionné (pour l'envoyer à l'hôte)."""
        dossier = self.ap_dossier_yaml()
        fichiers = sorted(dossier.glob("*.yaml"), key=lambda f: f.stat().st_mtime) if dossier.is_dir() else []
        if not fichiers:
            self.ap_ecrire(textes.Msg("ap_yaml_absent"), "alerte")
            return
        dernier = Path(lire_preferences().get("ap_yaml", "") or ".")
        chemin = dernier if dernier.is_file() and dernier.parent == dossier else fichiers[-1]
        try:
            if SOUS_WINDOWS and not SOUS_WINE:
                subprocess.Popen(["explorer", "/select,", str(chemin)])
            else:
                ouvrir(chemin.parent)
        except OSError:
            ouvrir(chemin.parent)

    # --- onglet « Qualité de vie » (07/12/2026) : réglages d'affichage du jeu (config.ini), puis le confort en jeu
    # (DLL, à venir)
    def construire_qualite_vie(self, page):
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        defile = Defilable(page)
        defile.grid(row=0, column=0, sticky="nsew")
        cadre = defile.interieur
        cadre.columnconfigure(0, weight=1)

        affichage, a = self.carte(cadre, self.t("carte_qdv_affichage"))
        affichage.grid(row=0, column=0, sticky="nsew")
        ttk.Label(a, text=self.t("qdv_intro"), style="Carte.TLabel", wraplength=640, justify="left"
                  ).pack(anchor="w", fill="x")
        grille = ttk.Frame(a, style="Carte.TFrame", borderwidth=0)
        grille.pack(anchor="w", pady=(12, 0))
        self.qdv_modes = qualite_vie.modes_ecran()
        self.qdv_resolution = tk.StringVar()
        self.qdv_frequence = tk.StringVar()
        self.qdv_mode = tk.StringVar(value="ON")
        self.qdv_images = tk.StringVar()
        self.qdv_vsync = tk.BooleanVar(value=True)
        self.qdv_libelles_images = {"30FPS": self.t("qdv_30"), "60FPS": self.t("qdv_60"),
                                    "VARIABLE": self.t("qdv_variable")}
        self.qdv_widgets = []

        def ligne(n, cle):
            ttk.Label(grille, text=self.t(cle), style="Carte.TLabel").grid(row=n, column=0, sticky="w", pady=4,
                                                                         padx=(0, 16))

        ligne(0, "qdv_resolution")
        choix_res = ttk.Combobox(grille, textvariable=self.qdv_resolution, values=list(self.qdv_modes),
                                 state="readonly", width=14, font=(POLICE, 10))
        choix_res.grid(row=0, column=1, sticky="w", pady=4)
        choix_res.bind("<<ComboboxSelected>>", lambda e: self.qdv_frequences())
        ligne(1, "qdv_frequence")
        # liste et mention dans la même case : la mention reste collée à la liste (Jojo, 07/12/2026)
        case_frequence = ttk.Frame(grille, style="Carte.TFrame", borderwidth=0)
        case_frequence.grid(row=1, column=1, sticky="w", pady=4)
        self.qdv_choix_frequence = ttk.Combobox(case_frequence, textvariable=self.qdv_frequence, state="readonly",
                                                width=14, font=(POLICE, 10))
        self.qdv_choix_frequence.pack(side="left")
        # mentions affichées seulement quand l'option est grisée (Jojo, 07/12/2026)
        self.qdv_mention_frequence = ttk.Label(case_frequence, text="", style="Note.TLabel")
        self.qdv_mention_frequence.pack(side="left", padx=(10, 0))
        ligne(2, "qdv_mode")
        modes = ttk.Frame(grille, style="Carte.TFrame", borderwidth=0)
        modes.grid(row=2, column=1, sticky="w", pady=4)
        # fenêtre sans bordure : le jeu ne la propose pas, c'est la DLL qui la fait (SansBordure=1, jeu en fenêtré)
        radios = [ttk.Radiobutton(modes, text=self.t("qdv_plein_ecran"), value="ON", variable=self.qdv_mode,
                                  command=self.qdv_maj_disponibles),
                  ttk.Radiobutton(modes, text=self.t("qdv_fenetre"), value="OFF", variable=self.qdv_mode,
                                  command=self.qdv_maj_disponibles),
                  ttk.Radiobutton(modes, text=self.t("qdv_sans_bordure"), value="SANS", variable=self.qdv_mode,
                                  command=self.qdv_choisir_sans_bordure)]
        for r in radios:
            r.pack(side="left", padx=(0, 14))
        # images par seconde : des boutons (et non une liste) pour pouvoir griser 120 en plein écran (Jojo, 07/12/2026)
        ligne(3, "qdv_images")
        images = ttk.Frame(grille, style="Carte.TFrame", borderwidth=0)
        images.grid(row=3, column=1, sticky="w", pady=4)
        self.qdv_radios_images = {}
        for valeur, libelle in self.qdv_libelles_images.items():
            radio = ttk.Radiobutton(images, text=libelle, value=valeur, variable=self.qdv_images)
            radio.pack(side="left", padx=(0, 14))
            self.qdv_radios_images[valeur] = radio
        self.qdv_mention_120 = ttk.Label(images, text="", style="Note.TLabel")
        self.qdv_mention_120.pack(side="left")
        case_vsync = ttk.Checkbutton(grille, text=self.t("qdv_vsync"), variable=self.qdv_vsync)
        case_vsync.grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.qdv_widgets = ([choix_res, self.qdv_choix_frequence, case_vsync] + radios
                            + list(self.qdv_radios_images.values()))
        ttk.Label(a, text=self.t("qdv_note_sans_bordure"), style="Note.TLabel", wraplength=640, justify="left"
                  ).pack(anchor="w", fill="x", pady=(8, 0))
        ttk.Label(a, text=self.t("qdv_note_images"), style="Note.TLabel", wraplength=640, justify="left"
                  ).pack(anchor="w", fill="x", pady=(4, 0))

        bas = ttk.Frame(a, style="Carte.TFrame", borderwidth=0)
        bas.pack(anchor="w", fill="x", pady=(14, 0))
        self.qdv_bouton = ttk.Button(bas, text=self.t("qdv_appliquer"), style="Petit.Accent.TButton",
                                     command=self.qdv_appliquer)
        self.qdv_bouton.pack(side="left")
        # plus de bouton « Relire » (Jojo, 07/12/2026 : pas clair) : l'onglet relit config.ini à chaque ouverture
        # (le jeu réécrit ses réglages en quittant, ex. 60 Hz en plein écran)
        self.qdv_etat = ttk.Label(a, style="Note.TLabel", wraplength=640, justify="left")
        self.qdv_etat.pack(anchor="w", fill="x", pady=(8, 0))
        self.qdv_charger()

        # confort en jeu : options de la DLL (randomizer.ini, lues au lancement du jeu)
        confort, c = self.carte(cadre, self.t("carte_qdv_confort"))
        confort.grid(row=1, column=0, sticky="nsew", pady=(16, 0))
        dossier = self.dossier_jeu.get()
        self.qdv_options = {}
        for option, cle, note in (("DoorSkip", "qdv_door_skip", "qdv_note_door_skip"),
                                  ("CurseurCache", "qdv_curseur", "qdv_note_curseur")):
            variable = tk.BooleanVar(value=bool(dossier) and lire_option_ini(dossier, option) == "1")
            self.qdv_options[option] = variable
            ttk.Checkbutton(c, text=self.t(cle), variable=variable,
                            command=lambda o=option: self.qdv_basculer_option(o)).pack(anchor="w")
            ttk.Label(c, text=self.t(note), style="Note.TLabel", wraplength=610, justify="left"
                      ).pack(anchor="w", padx=(27, 0), pady=(0, 6))
        self.qdv_etat_confort = ttk.Label(c, style="Note.TLabel", wraplength=610, justify="left")
        self.qdv_etat_confort.pack(anchor="w", padx=(27, 0), pady=(0, 8))
        ttk.Label(c, text=self.t("qdv_note_confort"), style="Note.TLabel", wraplength=640, justify="left"
                  ).pack(anchor="w", fill="x", pady=(4, 0))

    def onglet_change(self, _evenement=None):
        """Onglet Qualité de vie ouvert : relit les réglages du jeu (il a pu les changer en quittant)."""
        try:
            if self.onglets.select() == str(self.page_qualite):
                self.qdv_charger()
        except (tk.TclError, AttributeError):
            pass

    def qdv_basculer_option(self, option):
        """DoorSkip / CurseurCache = 1 (ou retirée) dans randomizer.ini : la DLL les lit au lancement du jeu."""
        variable = self.qdv_options[option]
        voulu = variable.get()
        dossier = self.dossier_jeu.get()
        if not dossier or not Path(dossier).is_dir():
            variable.set(not voulu)
            self.qdv_etat_confort.configure(text=self.t("qdv_pas_de_jeu"), style="Alerte.TLabel")
            return
        if qualite_vie.jeu_lance():                         # jamais toucher au dossier du jeu pendant qu'il tourne
            variable.set(not voulu)
            self.qdv_etat_confort.configure(text=self.t("qdv_jeu_lance_option"), style="Alerte.TLabel")
            return
        try:
            ecrire_option_ini(dossier, option, "1" if voulu else None)
        except OSError as e:
            variable.set(not voulu)
            self.qdv_etat_confort.configure(text=self.t("qdv_erreur", erreur=str(e)), style="Alerte.TLabel")
            return
        self.qdv_etat_confort.configure(text=self.t("qdv_enregistre"), style="Ok.TLabel")

    def qdv_choisir_sans_bordure(self):
        """Sans bordure : la fenêtre prend tout l'écran, donc la résolution de l'écran donne l'image la plus nette."""
        bureau = qualite_vie.resolution_bureau()
        if bureau and bureau in self.qdv_modes:
            self.qdv_resolution.set(bureau)
            self.qdv_frequences()
        self.qdv_maj_disponibles()

    def qdv_maj_disponibles(self):
        """Grise ce qui ne sert pas dans le mode choisi (mesures du 07/12/2026, écran 120 Hz) :
        plein écran -> le jeu reste à 60 images/s (120 grisé, ramené à 60) ;
        fenêtré / sans bordure -> la fréquence de l'écran est celle de Windows (liste grisée)."""
        if not getattr(self, "qdv_chemin", None):
            return                                          # pas de fichier de réglages : tout est déjà grisé
        plein = self.qdv_mode.get() == "ON"
        self.qdv_radios_images["VARIABLE"].state(["disabled"] if plein else ["!disabled"])
        if plein and self.qdv_images.get() == "VARIABLE":
            self.qdv_images.set("60FPS")
        self.qdv_choix_frequence.state(["!disabled", "readonly"] if plein else ["disabled"])
        self.qdv_mention_frequence.configure(text="" if plein else self.t("qdv_seulement_plein_ecran"))
        self.qdv_mention_120.configure(text=self.t("qdv_pas_plein_ecran") if plein else "")

    def qdv_frequences(self):
        """Fréquences proposées pour la résolution choisie (la plus haute par défaut si l'actuelle n'existe pas)."""
        frequences = self.qdv_modes.get(self.qdv_resolution.get(), ["60.00Hz"])
        self.qdv_choix_frequence.configure(values=frequences)
        if self.qdv_frequence.get() not in frequences:
            self.qdv_frequence.set("60.00Hz" if "60.00Hz" in frequences else frequences[0])

    def qdv_charger(self):
        """Lit config.ini du jeu et remplit l'onglet ; tout est grisé si le fichier n'existe pas encore."""
        chemin = qualite_vie.chemin_config(self.dossier_jeu.get() if hasattr(self, "dossier_jeu") else None)
        self.qdv_chemin = chemin
        actif = chemin is not None
        for w in self.qdv_widgets + [self.qdv_bouton]:
            w.state(["!disabled"] if actif else ["disabled"])
            if actif and isinstance(w, ttk.Combobox):
                w.state(["readonly"])
        if not actif:
            texte = self.t("qdv_pas_de_config")
            if qualite_vie.PREFIXES_VUS:                      # Linux / Steam Deck : où l'appli a cherché
                texte += "\n" + self.t("qdv_pfx_vu", chemin=str(qualite_vie.PREFIXES_VUS[0]))
            elif sys.platform != "win32":
                texte += "\n" + self.t("qdv_pas_de_pfx")
            self.qdv_etat.configure(text=texte, style="Alerte.TLabel")
            return
        try:
            valeurs = qualite_vie.lire(chemin)
        except OSError:
            valeurs = {}
        resolution = valeurs.get("Resolution", "1920x1080")
        if resolution not in self.qdv_modes:                 # résolution inconnue de l'écran : on la garde quand même
            self.qdv_modes = {resolution: [valeurs.get("RefreshRate", "60.00Hz")], **self.qdv_modes}
        self.qdv_resolution.set(resolution)
        self.qdv_frequence.set(valeurs.get("RefreshRate", "60.00Hz"))
        self.qdv_frequences()
        fenetre = valeurs.get("FullScreen", "ON").upper() == "OFF"
        dossier = self.dossier_jeu.get()
        sans_bordure = bool(dossier) and lire_option_ini(dossier, "SansBordure") == "1"
        self.qdv_mode.set(("SANS" if sans_bordure else "OFF") if fenetre else "ON")
        self.qdv_vsync.set(valeurs.get("VSYNC", "ON").upper() != "OFF")
        images = valeurs.get("FrameRate", "60FPS").upper()
        self.qdv_images.set(images if images in self.qdv_libelles_images else "60FPS")
        self.qdv_maj_disponibles()
        self.qdv_etat.configure(text=self.t("qdv_fichier", chemin=str(chemin)), style="Note.TLabel")

    def qdv_appliquer(self):
        if not self.qdv_chemin:
            return
        if qualite_vie.jeu_lance():                         # le jeu réécrit ses réglages en quittant
            self.qdv_etat.configure(text=self.t("qdv_jeu_lance"), style="Alerte.TLabel")
            return
        mode = self.qdv_mode.get()
        dossier = self.dossier_jeu.get()
        try:
            qualite_vie.ecrire(self.qdv_chemin, {
                "Resolution": self.qdv_resolution.get(), "RefreshRate": self.qdv_frequence.get(),
                "FullScreen": "ON" if mode == "ON" else "OFF", "VSYNC": "ON" if self.qdv_vsync.get() else "OFF",
                "FrameRate": self.qdv_images.get()})
            # sans bordure : le jeu reste en fenêtré, la DLL retire le cadre (SansBordure=1 dans randomizer.ini)
            if dossier and Path(dossier).is_dir():
                ecrire_option_ini(dossier, "SansBordure", "1" if mode == "SANS" else None)
            elif mode == "SANS":
                self.qdv_etat.configure(text=self.t("qdv_pas_de_jeu"), style="Alerte.TLabel")
                return
        except OSError as e:
            self.qdv_etat.configure(text=self.t("qdv_erreur", erreur=str(e)), style="Alerte.TLabel")
            return
        if mode == "ON" and self.qdv_images.get() == "VARIABLE":
            # mesuré le 07/12/2026 (écran 120 Hz) : en plein écran, le jeu se remet à 60 Hz et reste à 60 images/s,
            # avec ou sans synchro verticale ; 120 seulement en fenêtré ou sans bordure
            self.qdv_etat.configure(text=self.t("qdv_alerte_120"), style="Alerte.TLabel")
        else:
            self.qdv_etat.configure(text=self.t("qdv_enregistre"), style="Ok.TLabel")

    # --- onglet « Aider le projet » : mode relevé et avancement des relevés
    def construire_aide(self, page):
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        defile = Defilable(page)
        defile.grid(row=0, column=0, sticky="nsew")
        cadre = defile.interieur
        cadre.columnconfigure(0, weight=1)

        releve, r = self.carte(cadre, self.t("carte_releve"))
        releve.grid(row=0, column=0, sticky="nsew")
        ttk.Label(r, text=self.t("releve_intro"), style="Carte.TLabel", wraplength=640, justify="left"
                  ).pack(anchor="w", fill="x")
        self.case_releve = ttk.Checkbutton(r, text=self.t("releve_case"),
                                           variable=self.releve, command=self.basculer_releve)
        self.case_releve.pack(anchor="w", pady=(10, 2))
        ttk.Label(r, text=self.t("releve_prevention"), style="Alerte.TLabel", wraplength=610,
                  justify="left").pack(anchor="w", padx=(27, 0), pady=(0, 6))
        for etape in ("etape1", "etape2", "etape3", "etape4"):
            ttk.Label(r, text=self.t(etape), style="Note.TLabel", wraplength=610,
                      justify="left").pack(anchor="w", padx=(27, 0), pady=1)
        ttk.Label(r, text=self.t("releve_saccade"), style="Note.TLabel", wraplength=610,
                  justify="left").pack(anchor="w", padx=(27, 0), pady=(6, 0))
        liens = ttk.Frame(r, style="Carte.TFrame", borderwidth=0)
        liens.pack(anchor="w", pady=(12, 0))
        ttk.Button(liens, text=self.t("journal_du_jeu"), command=self.ouvrir_journal).pack(side="left")
        # idée d'Arver (09/12/2026) : ouvrir le dossier avec le journal sélectionné, pour l'envoyer facilement
        ttk.Button(liens, text=self.t("journal_emplacement"), command=self.montrer_journal
                   ).pack(side="left", padx=(8, 0))
        ttk.Button(liens, text=self.t("signaler_github"),
                   command=lambda: webbrowser.open(URL_DEPOT + "/issues")).pack(side="left", padx=(8, 0))

        avancement, a = self.carte(cadre, self.t("carte_avancement"))
        avancement.grid(row=1, column=0, sticky="nsew", pady=(16, 0))
        cadre.rowconfigure(1, weight=1)
        self.toile = tk.Canvas(a, bg=COULEURS["carte"], highlightthickness=0, height=330)
        self.toile.pack(fill="both", expand=True)
        self.note_avancement = ttk.Label(a, style="Note.TLabel", wraplength=660, justify="left")
        self.note_avancement.pack(anchor="w", pady=(6, 0))
        # barres d'avancement : le calcul relit tout le tableur (~0,3 s). Fait une seule fois, juste APRÈS l'ouverture
        # (Jojo, 08/12/2026 : ouverture lente), puis gardé (changement de langue : rien à recalculer)
        self.avancement = getattr(self, "_avancement_calcule", None)
        if self.donnees and self.avancement is None:
            self.after(150, self.calculer_avancement)
        self.toile.bind("<Configure>", lambda _: self.dessiner_avancement())

    def calculer_avancement(self):
        try:
            self.avancement = self._avancement_calcule = progression.calculer(self.donnees)
        except Exception as e:  # données illisibles : on l'affiche sans bloquer l'application
            self.note_avancement.configure(text=self.t("avancement_indispo", e=e))
            return
        self.dessiner_avancement()

    def dessiner_avancement(self):
        """Mêmes barres que sur la page GitHub (calculées par progression.py)."""
        c, t = COULEURS, self.toile
        t.delete("all")
        res = self.avancement
        if not res:
            return
        largeur = max(t.winfo_width(), 400)
        x_perso, x_diff, x_barre = 0, 56, 196
        x_pct = largeur - 210
        l_barre = max(x_pct - x_barre - 18, 60)
        total = res["total_pieces"] or 1
        y = 12

        def barre(y, plein, pale):
            t.create_rectangle(x_barre, y - 5, x_barre + l_barre, y + 5, fill=c["champ"], outline="")
            if pale > 0:
                t.create_rectangle(x_barre, y - 5, x_barre + max(round(l_barre * (plein + pale)), 4), y + 5,
                                   fill="#5a2a2e", outline="")
            if plein > 0:
                t.create_rectangle(x_barre, y - 5, x_barre + max(round(l_barre * plein), 4), y + 5,
                                   fill=c["accent"], outline="")

        precedent = None
        for (perso, diff), s in res["scenarios"].items():
            if precedent and perso != precedent:
                t.create_line(0, y - 13, largeur, y - 13, fill=c["bord"])
            if perso != precedent:
                t.create_text(x_perso, y, text=perso, anchor="w", fill=c["texte"], font=(POLICE, 10, "bold"))
            precedent = perso
            t.create_text(x_diff, y, text=self.t(f"diff_{diff}"), anchor="w", fill=c["texte"], font=(POLICE, 10))
            barre(y, s["completes"] / total, s["visitees"] / total)
            t.create_text(x_pct, y, text=f"{round(100 * s['completes'] / total)} %", anchor="w",
                          fill=c["texte"], font=(POLICE, 10, "bold"))
            detail = f"{s['completes']}/{res['total_pieces']}"
            if s["visitees"]:
                detail += self.t("visitees", n=s["visitees"])
            t.create_text(x_pct + 44, y, text=detail, anchor="w", fill=c["discret"], font=(POLICE, 9))
            y += 26
        t.create_line(0, y - 13, largeur, y - 13, fill=c["bord"])
        y += 6
        t.create_text(x_perso, y, text=self.t("armes_bonus"), anchor="w", fill=c["texte"],
                      font=(POLICE, 10, "bold"))
        if res["bonus_total"]:
            barre(y, res["bonus_connus"] / res["bonus_total"], 0)
            t.create_text(x_pct, y, text=self.t("bonus_identifiees", a=res["bonus_connus"], b=res["bonus_total"]),
                          anchor="w", fill=c["texte"], font=(POLICE, 10, "bold"))
        else:
            barre(y, 0, 0)
            t.create_text(x_pct, y, text=self.t("liste_a_completer"), anchor="w", fill=c["discret"],
                          font=(POLICE, 9))
        self.note_avancement.configure(text=self.t("note_avancement", total=res["total_pieces"], version=VERSION))

    # ------------------------------------------------------------------ actions
    def ecrire(self, texte, effacer=False):
        self.journal.configure(state="normal")
        if effacer:
            self.journal.delete("1.0", "end")
        self.journal.insert("end", texte + "\n")
        self.journal.see("end")
        self.journal.configure(state="disabled")

    def choisir_dossier(self):
        d = filedialog.askdirectory(title=self.t("choisir_dossier"), initialdir=self.dossier_jeu.get() or None)
        if d:
            self.dossier_jeu.set(str(Path(d)))

    # ------------------------------------------------------------------ mise à jour de l'application
    def verifier_mise_a_jour(self, manuelle=False):
        """(fil secondaire) Demande à GitHub s'il existe une version plus récente (stable et de test)."""
        mise_a_jour.nettoyer()                 # restes d'une mise à jour précédente
        resultat = mise_a_jour.chercher_tout(VERSION)
        try:
            self.after(0, lambda: self.recevoir_mise_a_jour(resultat, manuelle))
        except (RuntimeError, tk.TclError):    # fenêtre déjà fermée
            pass

    def lancer_verification(self, manuelle=False):
        if manuelle:
            self.bouton_actualiser.state(["disabled"])
        threading.Thread(target=self.verifier_mise_a_jour, args=(manuelle,), daemon=True).start()

    def verification_reguliere(self):
        if not getattr(self, "telechargement", False):      # pas pendant un téléchargement
            self.lancer_verification()
        self.after(VERIF_MAJ_MS, self.verification_reguliere)

    def recevoir_mise_a_jour(self, resultat, manuelle=False):
        self.bouton_actualiser.state(["!disabled"])
        if getattr(self, "telechargement", False):
            return                             # téléchargement en cours : on ne touche pas au bouton
        if resultat is None:                   # hors ligne : on garde ce qu'on savait
            if manuelle:
                self.message_maj(self.t("maj_hors_ligne"))
            return
        self.resultat_maj = resultat
        if not self.test_choisi and resultat["locale_test"]:
            self.versions_test.set(True)       # testeur : déjà sur une version de test
        self.actualiser_bouton_maj()
        if manuelle and not self.maj:
            self.message_maj(self.t("maj_a_jour"))

    def message_maj(self, texte):
        """Petit message sous le bouton ⟳ (À jour, hors ligne), effacé après quelques secondes."""
        self.info_maj.configure(text=texte)
        self.info_maj.pack(side="left", before=self.info_maj_place)
        self.after(4000, self.actualiser_bouton_maj)

    def choisir_versions_test(self, test=None):
        if test is not None:
            self.versions_test.set(test)
        self.test_choisi = True
        enregistrer_preference("versions_test", "1" if self.versions_test.get() else "0")
        self.actualiser_bouton_maj()

    def actualiser_bouton_maj(self):
        """Bouton rouge (version stable) ou orange (version de test) selon la case « Versions de test » ; case
        décochée : une version de test plus récente est seulement signalée par une ligne discrète."""
        r = self.resultat_maj
        if r is not None:
            self.maj = r["test"] if self.versions_test.get() else r["stable"]
        test = self.versions_test.get()                 # sélecteur Stable | Test : le choix actif est éclairé
        self.segment_stable.configure(style="Segment.TButton" if test else "SegmentStable.TButton")
        self.segment_test.configure(style="SegmentTest.TButton" if test else "Segment.TButton")
        self.info_maj.pack_forget()
        if self.maj:
            self.afficher_bouton_maj()
        else:                                  # toujours visible (Jojo, 06/12/2026) : grisé s'il n'y a rien
            self.bouton_maj.configure(text=self.t("maj_aucune"), style="Maj.Accent.TButton")
            self.bouton_maj.state(["disabled"])
        if r and not self.versions_test.get() and r["test"] and r["test"]["test"]:
            self.info_maj.configure(text=self.t("maj_test_info", version=r["test"]["version"]))
            self.info_maj.pack(side="left", before=self.info_maj_place)

    def afficher_bouton_maj(self):
        test = self.maj.get("test")
        self.bouton_maj.configure(text=self.t("maj_test_disponible" if test else "maj_disponible",
                                              version=self.maj["version"]),
                                  style="MajTest.TButton" if test else "Maj.Accent.TButton")
        self.bouton_maj.state(["!disabled"])

    def mettre_a_jour(self):
        info, cible = self.maj, mise_a_jour.programme_actuel()
        if not cible:                          # script Python : pas de remplacement automatique
            if messagebox.askyesno(TITRE, self.t("maj_page", version=info["version"], actuelle=VERSION)):
                webbrowser.open(info["page"] or URL_DEPOT + "/releases/latest")
            return
        if not messagebox.askyesno(TITRE, self.t("maj_confirmer", version=info["version"], actuelle=VERSION)):
            return
        self.telechargement = True
        self.bouton_maj.state(["disabled"])
        self.bouton_maj.configure(text=self.t("maj_telechargement", pct=0))

        def progres(fraction):
            self.after(0, lambda: self.bouton_maj.configure(
                text=self.t("maj_telechargement", pct=int(fraction * 100))))

        def travail():
            try:
                nouveau = mise_a_jour.telecharger(info, cible, progres)
                self.after(0, lambda: self.installer_mise_a_jour(nouveau, cible))
            except Exception as e:
                self.after(0, lambda e=e: self.echec_mise_a_jour(e))
        threading.Thread(target=travail, daemon=True).start()

    def installer_mise_a_jour(self, nouveau, cible):
        try:
            mise_a_jour.remplacer_et_relancer(nouveau, cible)
        except Exception as e:
            self.echec_mise_a_jour(e)
            return
        self.destroy()

    def echec_mise_a_jour(self, erreur):
        self.telechargement = False
        self.afficher_bouton_maj()
        if messagebox.askyesno(TITRE, self.t("maj_erreur", e=erreur)):
            webbrowser.open(self.maj.get("page") or URL_DEPOT + "/releases/latest")

    def choisir_partie(self):
        """Type de partie et difficulté choisis dans l'onglet « Personnage et difficulté »."""
        type_partie, difficulte = self.choix_partie.get().split(":", 1)
        self.difficulte.set(difficulte)
        self.ufp.set(type_partie == "ufp")
        if hasattr(self, "note_provisoire"):
            if difficulte in DIFFICULTES_PROVISOIRES[self.personnage.get()]:
                self.note_provisoire.grid()
            else:
                self.note_provisoire.grid_remove()
        # en « Une fois de plus », le jeu donne déjà la clé du placard : l'option n'a pas de sens (Jill : pas encore)
        self.case_cle_placard.state(["disabled"] if self.ufp.get() else ["!disabled"])
        self.note_cle.configure(text=self.t("note_cle_placard_ufp" if self.ufp.get() else "note_cle_placard"))

    def actualiser_etat(self):
        d = Path(self.dossier_jeu.get()) if self.dossier_jeu.get() else None
        if not d or not (d / "bhd.exe").exists():
            self.etat_jeu.set("Jeu introuvable : indique le dossier qui contient bhd.exe.")
            self.badge_dll.configure(text=self.t("badge_jeu_introuvable"), style="Alerte.TLabel")
            self.badge_seed.configure(text="")
            self.badge_version.configure(text="")
            for b in (self.bouton_dll, self.bouton_retirer_dll, self.bouton_retirer_seed, self.case_releve):
                b.state(["disabled"])
            self.verrouiller_onglets(False)
            return
        self.case_releve.state(["!disabled"])
        if self._dossier_dinput8 != str(d):
            self._dossier_dinput8 = str(d)
            self.proton_dinput8.set((d / "dinput8.dll").exists())
        self.regler_option_proton()
        self.releve.set(lire_option_ini(d, "Releve") == "1")
        dll = d / "xinput1_4.dll"
        dll_ok = dll.exists()
        etranger = dll_ok and not est_notre_dll(dll)
        seed = gen.seed_installee(d)
        if etranger:
            self.badge_dll.configure(text=self.t("badge_autre_dll"), style="Alerte.TLabel")
        elif dll_ok and not dll_a_jour(dll, self.dll):
            self.badge_dll.configure(text=self.t("badge_dll_ancienne"), style="Alerte.TLabel")
        elif dll_ok:
            self.badge_dll.configure(text=self.t("badge_installe"), style="Ok.TLabel")
            if (not modeles_sol.presents(d) or not modele_archipelago.present(d)) and not qualite_vie.jeu_lance():
                # DLL déjà à jour mais modèles au sol pas encore fabriqués
                self.fabriquer_modeles(d, silencieux=True)
        else:
            self.badge_dll.configure(text=self.t("badge_origine"), style="Neutre.TLabel")
        self.badge_version.configure(text="" if version_jeu_ok(d) else self.t("badge_version"))
        if seed:
            self.badge_seed.configure(text=self.t("badge_seed", graine=seed[0],
                                                  armes=self.t("badge_armes") if seed[1] else ""),
                                      style="Ok.TLabel")
        else:
            self.badge_seed.configure(text=self.t("badge_aucune_seed"), style="Neutre.TLabel")
        # résumé texte (non affiché, gardé en français pour les tests)
        self.etat_jeu.set(
            "DLL du randomizer : " + ("installée" if dll_ok and not etranger else
                                      "un AUTRE xinput1_4.dll est présent (pas celui du randomizer)"
                                      if etranger else "NON installée (jeu d'origine)") + "\n"
            f"Seed installée : {f'{seed[0]}' + (' (armes)' if seed[1] else '') if seed else 'aucune'}")
        self.bouton_dll.configure(text=self.t("maj_dll") if dll_ok and not etranger else self.t("installer_dll"))
        self.bouton_dll.state(["!disabled"] if self.dll and not etranger else ["disabled"])
        self.bouton_retirer_dll.state(["!disabled"] if dll_ok and not etranger else ["disabled"])
        self.bouton_retirer_seed.state(["!disabled"] if seed else ["disabled"])
        self.verrouiller_onglets(dll_ok and not etranger and dll_a_jour(dll, self.dll))

    def verrouiller_onglets(self, dll_prete):
        """« Générer une seed » : seulement avec notre DLL installée et à jour.
        « Spoiler » : en plus, seulement s'il y a une seed (générée ou installée) dont on a la liste."""
        self.dll_prete = dll_prete
        spoiler = dll_prete and self.spoiler_actuel()[1] is not None
        courant = self.onglets.select()            # avant de griser : Tk changerait d'onglet tout seul
        if not dll_prete and courant in (str(self.page_generer), str(self.page_spoiler), str(self.page_indices)):
            self.onglets.select(self.page_install)
        elif not spoiler and courant in (str(self.page_spoiler), str(self.page_indices)):
            self.onglets.select(self.page_generer)
        self.onglets.tab(self.page_generer, state="normal" if dll_prete else "disabled")
        self.onglets.tab(self.page_spoiler, state="normal" if spoiler else "disabled")
        self.onglets.tab(self.page_indices, state="normal" if spoiler else "disabled")
        self.bouton_suivant.state(["!disabled"] if dll_prete else ["disabled"])

    def alerte_releve(self):
        """Fenêtre d'alerte : objets visibles désactivés par le mode relevé. Renvoie « desactiver » ou « garder »."""
        c = COULEURS
        choix = {"valeur": "garder"}
        f = tk.Toplevel(self)
        f.title(self.t("alerte_releve_titre"))
        f.configure(bg=c["carte"])
        f.resizable(False, False)
        f.transient(self)
        if getattr(self, "_logo_entete", None):
            try:
                f.iconphoto(False, self._logo_entete)
            except tk.TclError:
                pass
        cadre = tk.Frame(f, bg=c["carte"], padx=24, pady=20)
        cadre.pack(fill="both", expand=True)
        tk.Label(cadre, text="⚠", bg=c["carte"], fg="#e8a33a", font=(POLICE, 26)).grid(row=0, column=0, rowspan=2,
                                                                                    sticky="n", padx=(0, 16))
        tk.Label(cadre, text=self.t("alerte_releve_titre"), bg=c["carte"], fg=c["texte"],
                 font=(POLICE, 12, "bold")).grid(row=0, column=1, sticky="w")
        tk.Label(cadre, text=self.t("alerte_releve"), bg=c["carte"], fg=c["texte"], font=(POLICE, 10),
                 wraplength=420, justify="left").grid(row=1, column=1, sticky="w", pady=(6, 16))
        boutons = tk.Frame(cadre, bg=c["carte"])
        boutons.grid(row=2, column=0, columnspan=2, sticky="e")

        def fermer(valeur):
            choix["valeur"] = valeur
            f.destroy()
        # deux boutons de même taille (colonnes « uniform »)
        boutons.columnconfigure((0, 1), uniform="bouton")
        ttk.Button(boutons, text=self.t("alerte_releve_desactiver"), style="Dialogue.Accent.TButton",
                   command=lambda: fermer("desactiver")).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(boutons, text=self.t("alerte_releve_garder"), style="Dialogue.TButton",
                   command=lambda: fermer("garder")).grid(row=0, column=1, sticky="ew")
        f.protocol("WM_DELETE_WINDOW", lambda: fermer("garder"))
        f.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - f.winfo_reqwidth()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - f.winfo_reqheight()) // 3
        f.geometry(f"+{max(0, x)}+{max(0, y)}")
        if SOUS_WINDOWS:
            barre_titre_sombre(f)
        f.grab_set()
        f.focus_set()
        self.wait_window(f)
        return choix["valeur"]

    def basculer_releve(self):
        d = Path(self.dossier_jeu.get())
        actif = self.releve.get()
        try:
            ecrire_option_ini(d, "Releve", "1" if actif else None)
        except OSError as e:
            messagebox.showerror(TITRE, self.t("err_ini", e=e))
            self.releve.set(not actif)
            return
        if actif:
            self.ecrire(self.t("releve_active")
                        + ("" if (d / "xinput1_4.dll").exists() else self.t("releve_dll_absente")), effacer=True)
        else:
            self.ecrire(self.t("releve_desactive"), effacer=True)

    def supprimer(self, fichier, cle_message):
        try:
            fichier.unlink()
            self.ecrire(self.t(cle_message, chemin=fichier), effacer=True)
        except FileNotFoundError:
            pass
        except OSError as e:
            messagebox.showerror(TITRE, self.t("err_supprimer", nom=fichier.name, e=e))
        self.actualiser_etat()

    def retirer_dll(self):
        dll = Path(self.dossier_jeu.get()) / "xinput1_4.dll"
        if not est_notre_dll(dll):        # sécurité : ne jamais supprimer la DLL d'un autre mod
            messagebox.showwarning(TITRE, self.t("pas_notre_dll"))
            self.actualiser_etat()
            return
        if messagebox.askyesno(TITRE, self.t("confirmer_desinstaller")):
            self.supprimer(dll, "dll_supprimee")
            if not dll.exists():
                try:
                    modeles_sol.retirer(dll.parent)
                    modele_archipelago.retirer(dll.parent)
                except OSError:
                    pass
                self.ecrire(self.t("sans_randomizer"))

    def retirer_seed(self):
        cible = Path(self.dossier_jeu.get()) / gen.NOM_SEED_JEU
        seed = gen.seed_installee(cible.parent)
        if seed and messagebox.askyesno(TITRE, self.t("confirmer_supprimer_seed", graine=seed[0],
                                                      armes=self.t("avec_armes") if seed[1] else "")):
            self.supprimer(cible, "seed_supprimee")

    def installer_dll(self):
        cible = Path(self.dossier_jeu.get()) / "xinput1_4.dll"
        if not version_jeu_ok(cible.parent) and not messagebox.askyesno(TITRE, self.t("version_confirmer")):
            return
        try:
            shutil.copyfile(self.dll, cible)
            self.ecrire(self.t("dll_installee", chemin=cible))
        except OSError as e:
            messagebox.showerror(TITRE, self.t("err_copier_dll", e=e))
        self.fabriquer_modeles(cible.parent)
        self.actualiser_etat()

    def fabriquer_modeles(self, dossier, silencieux=False):
        """Modèles au sol faits maison (couteau, armes infinies), fabriqués à partir des fichiers du jeu du joueur."""
        try:
            if modeles_sol.fabriquer(dossier) and not silencieux:
                self.ecrire(self.t("modeles_sol_ok"))
        except Exception as e:                 # sans eux, le jeu marche : la DLL garde les modèles du jeu
            if not silencieux:
                self.ecrire(self.t("modeles_sol_err", e=e))
        try:                                   # objet Archipelago (pièce au logo) : sans lui, l'objet garde son modèle
            modele_archipelago.fabriquer(dossier)
        except Exception:
            pass
        try:                                   # icônes des messages en jeu (11/12/2026 : jamais fabriquées avant)
            icones_jeu.fabriquer(dossier)
        except Exception:
            pass

    def regler_option_proton(self):
        """Ligne à copier selon la case dinput8, et mention « détecté » si le fichier est là."""
        self.option_proton.set(OPTION_PROTON_DINPUT8 if self.proton_dinput8.get() else OPTION_PROTON)
        if hasattr(self, "case_dinput8"):
            d = Path(self.dossier_jeu.get()) if self.dossier_jeu.get() else None
            detecte = d is not None and (d / "dinput8.dll").exists()
            self.case_dinput8.configure(text=self.t("proton_dinput8")
                                        + (self.t("proton_detecte") if detecte else ""))

    def copier_option_proton(self):
        self.clipboard_clear()
        self.clipboard_append(self.option_proton.get())
        self.ecrire(self.t("copie_ok"), effacer=True)

    def ouvrir_journal(self):
        journal = Path(self.dossier_jeu.get()) / "randomizer_journal.txt"
        if journal.exists():
            ouvrir(journal)
        else:
            messagebox.showinfo(TITRE, self.t("pas_de_journal"))

    def montrer_journal(self):
        """Ouvre le dossier du jeu avec randomizer_journal.txt sélectionné (Explorateur), pour le joindre à un message."""
        dossier = Path(self.dossier_jeu.get())
        journal = dossier / "randomizer_journal.txt"
        if not journal.exists():
            messagebox.showinfo(TITRE, self.t("pas_de_journal"))
            return
        try:
            if SOUS_WINDOWS and not SOUS_WINE:
                subprocess.Popen(["explorer", "/select,", str(journal)])
            else:
                ouvrir(dossier)
        except OSError:
            ouvrir(dossier)

    def lancer_jeu(self):
        """Lance le jeu par Steam (comme son bouton Jouer : options de lancement et Proton compris)."""
        if qualite_vie.jeu_lance():
            messagebox.showinfo(TITRE, self.t("jeu_deja_lance"))
            return
        try:
            ouvrir("steam://rungameid/" + qualite_vie.ID_STEAM)
        except OSError as e:
            messagebox.showerror(TITRE, self.t("lancer_jeu_erreur", e=e))

    def ajouter_a_steam(self):
        """Ajoute l'appli à Steam comme jeu hors Steam, avec ses images (steam_raccourci.py)."""
        if SOUS_WINE:                                       # exe Windows sous Proton : Steam est celui de Linux
            messagebox.showinfo(TITRE, self.t("steam_version_linux"))
            return
        try:
            steam_raccourci.ajouter(__file__, lambda nom: trouver_ressource(nom, ("",)))
        except RuntimeError as e:
            messagebox.showwarning(TITRE, self.t(str(e)))
            return
        except (OSError, ValueError) as e:
            messagebox.showerror(TITRE, self.t("steam_erreur", e=e))
            return
        messagebox.showinfo(TITRE, self.t("steam_ajoute"))

    def ouvrir_seeds(self):
        self.dossier_seeds.mkdir(parents=True, exist_ok=True)
        ouvrir(self.dossier_seeds)

    def generer(self):
        try:
            graine = int(self.graine.get().strip())
            if graine < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(TITRE, self.t("graine_invalide"))
            return
        installer = self.installer.get()
        if installer and not (Path(self.dossier_jeu.get()) / "bhd.exe").exists():
            messagebox.showwarning(TITRE, self.t("dossier_introuvable"))
            return

        if installer and self.visibles.get() and self.releve.get():
            if self.alerte_releve() == "desactiver":
                self.releve.set(False)
                self.basculer_releve()
                self.after(50, lambda: self.ecrire(self.t("alerte_releve_fait")))

        self.bouton_generer.state(["disabled"])
        self.ecrire(self.t("generation"), effacer=True)
        # messages : textes.Msg traduits à l'affichage (changer de langue réaffiche le journal dans la nouvelle)
        messages, spoiler = [], []
        langue = self.langue.get()
        armes = self.armes_choisies()
        if self.armes.get() and not armes:         # « Armes aléatoires » sans aucune arme cochée
            messages.append(textes.Msg("aucune_arme"))

        def travail():
            try:
                ok = gen.produire(graine, self.armes.get(), self.donnees, self.dossier_seeds,
                                  installer, self.dossier_jeu.get() or None, messages.append,
                                  personnage=self.personnage.get(), difficulte=self.difficulte.get(),
                                  langue=langue, dire_spoiler=spoiler.append, armes_choisies=armes,
                                  objets_visibles=self.visibles.get(), arme_depart=self.arme_depart.get(),
                                  malle_aleatoire=self.malle.get(), couteau_aleatoire=self.couteau.get(), cle_placard=self.cle_placard.get() and not self.ufp.get(),
                                  une_fois_de_plus=self.ufp.get(), serre_dangereuse=self.serre_dangereuse.get(),
                                  fusees_aleatoires=self.fusees.get(), capsule_pleine=self.capsule.get(),
                                  embleme_dore=self.embleme_dore.get(),
                                  lance_flammes_aleatoire=self.lance_flammes.get(),
                                  autodefense_depart=self.autodefense.get(),
                                  bouteilles_aleatoires=self.bouteilles.get(),
                                  bouteilles_avant_plante=self.bouteilles_avant.get(),
                                  sans_logique=self.sans_logique.get(), fin_garantie=self.fin_garantie.get(),
                                  cles_aleatoires=self.cles.get(),
                                  cles_choisies=self.cles_choisies(),
                                  vieilles_choisies={p for p, v in self.vieilles_cochees.items() if v.get()},
                                  enigmes_aleatoires=self.enigmes.get(),
                                  gourde_aleatoire=self.gourde.get(), gourde_remplie=self.gourde_remplie.get(),
                                  enigmes_choisies=self.enigmes_choisies(),
                                  armes_bonus=self.armes_bonus_choisies(), messages_differes=True)
            except Exception as e:  # on affiche l'erreur plutôt que de fermer l'application
                messages.append(textes.Msg("erreur", e=e))
                ok = False
            self.after(0, lambda: self.fin_generation(messages, spoiler[0] if spoiler else None, ok))

        threading.Thread(target=travail, daemon=True).start()

    def fin_generation(self, messages, spoiler, ok):
        self.dernier_resultat = (messages, spoiler, ok)
        self.afficher_resultat()
        self.bouton_generer.state(["!disabled"])
        self.actualiser_etat()

    def afficher_resultat(self):
        """Journal de l'onglet Générer : résumé seulement. Onglet Spoiler : liste complète, si la case est cochée.
        Tout est rendu dans la langue actuelle (la seed est gardée sous forme de données, pas de texte)."""
        langue = self.langue.get()
        if self.dernier_resultat:
            messages, spoiler, ok = self.dernier_resultat
            lignes = []
            if spoiler:
                lignes.append("\n".join(gen.resume_spoiler(spoiler, langue)) + "\n" + self.t("renvoi_spoiler"))
            lignes += [textes.rendre(m, langue) for m in messages]
            self.ecrire("\n".join(lignes), effacer=True)
            if not ok:
                self.ecrire("\n" + self.t("echec_generation"))
        titre, seed = self.spoiler_actuel()
        if seed is None:
            note, contenu = self.t("spoiler_aucun"), None
        elif self.afficher_spoiler.get():
            note, contenu = titre, seed
        else:
            note, contenu = self.t("spoiler_masque", titre=titre), None
        self.afficher_indices()
        if not hasattr(self, "zone_spoiler"):
            return                                  # appelé pendant la construction de la fenêtre
        lignes = []
        if contenu:
            note += "\n" + "  ·  ".join(gen.resume_spoiler(contenu, langue))
            lignes = [(f"{piece} · {nom}" if nom else piece, avant, apres, famille)
                      for piece, nom, avant, apres, famille in gen.lignes_spoiler(contenu, langue)]
        self.note_spoiler.configure(text=note)
        cherche = sans_accents(self.recherche_spoiler.get().strip())
        if cherche:
            lignes = [l for l in lignes if cherche in sans_accents(" ".join(l[:3]))]
        self.compte_recherche.configure(text=self.t("resultats_recherche", n=len(lignes)) if cherche and contenu else "")
        colonne, inverse = self.tri_spoiler
        i_col = ("lieu", "origine", "nouveau").index(colonne)
        lignes.sort(key=lambda l: sans_accents(l[i_col]), reverse=inverse)
        self.zone_spoiler.delete(*self.zone_spoiler.get_children())
        for n, (lieu, origine, nouveau, famille) in enumerate(lignes):
            tags = ["impair"] if n % 2 else []
            if origine == nouveau:
                tags.append("meme")                  # objet resté à sa place : gris
            elif famille:
                tags.append(famille)
            self.zone_spoiler.insert("", "end", values=(lieu, origine, nouveau), tags=tags)


def sans_accents(texte):
    """Minuscules sans accents, même longueur que le texte (pour la recherche dans le spoiler)."""
    return "".join(unicodedata.normalize("NFD", c)[0] for c in texte).lower()


def client_invisible():
    """Lancé avec --archipelago (par la DLL ou l'option de lancement Steam) : client Archipelago sans fenêtre."""
    chemin = trouver_ressource(client_archipelago.FICHIER_DONNEES)
    try:
        donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
    except (OSError, TypeError, ValueError):
        return 1
    return client_archipelago.mode_automatique(lire_preferences(), donnees, langue_effective(lire_langue()))


if __name__ == "__main__":
    if "--archipelago" in sys.argv:
        sys.exit(client_invisible())
    Application().mainloop()
