"""Boucle de l'appli Deck (direction A, façon Steam Big Picture) : barre latérale des pages, page de contenu,
encadré « détails », barre des boutons, fenêtres de dialogue, tâches de fond, dessin à 60 images / s.

Commandes (manette de Steam Input, type Xbox ; clavier en secours pour le développement sur PC) :
  Croix / stick gauche   se déplacer (maintenu : répété)        A        valider, cocher
  LB / RB                page précédente / suivante             B        retour (fenêtre), menu (page)
  LT / RT                onglet voisin (Générer) ou grand saut Start    menu (lancer le jeu, langue, quitter)
  Clavier : flèches, Entrée = A, Échap = B, Q / E = LB / RB, Page préc. / suiv. = LT / RT, Tab = Start.
L'écran tactile marche aussi : toucher un élément le choisit et l'active."""
import os
import queue
import threading
import time

import pygame

from appli import i18n, systeme

from . import VERSION_AFFICHEE, style, textes
from .elements import BLANC, Action
from .style import C, HAUTEUR, LARGEUR

RAIL = 292                                     # barre latérale des pages
X0, X1 = RAIL + 48, LARGEUR - 48               # colonne du contenu
MARGE = 56                                     # marges des pages plein écran
HAUT_BARRE = 72                                # barre des boutons, en bas
REPETITION = (.38, .075)                       # délai avant répétition, puis intervalle (s)
DOUBLON = .25                                  # deux sources en moins de 0,25 s : le même appui, vu deux fois


# ------------------------------------------------------------------ manette et clavier → actions
class Entree:
    """Transforme les événements SDL en actions : haut, bas, gauche, droite, a, b, x, y, lb, rb, lt, rt, start,
    select. Directions répétées tant qu'elles sont tenues (croix, stick, flèches)."""
    BOUTONS = {}
    TOUCHES = {pygame.K_UP: "haut", pygame.K_DOWN: "bas", pygame.K_LEFT: "gauche", pygame.K_RIGHT: "droite",
               pygame.K_RETURN: "a", pygame.K_SPACE: "a", pygame.K_ESCAPE: "b", pygame.K_BACKSPACE: "b",
               pygame.K_x: "x", pygame.K_y: "y", pygame.K_q: "lb", pygame.K_e: "rb", pygame.K_PAGEUP: "lt",
               pygame.K_PAGEDOWN: "rt", pygame.K_TAB: "start", pygame.K_F1: "select"}

    def __init__(self):
        from pygame._sdl2 import controller
        self.controller = controller
        controller.init()
        self.manettes = {}
        self.BOUTONS = {pygame.CONTROLLER_BUTTON_A: "a", pygame.CONTROLLER_BUTTON_B: "b",
                        pygame.CONTROLLER_BUTTON_X: "x", pygame.CONTROLLER_BUTTON_Y: "y",
                        pygame.CONTROLLER_BUTTON_LEFTSHOULDER: "lb", pygame.CONTROLLER_BUTTON_RIGHTSHOULDER: "rb",
                        pygame.CONTROLLER_BUTTON_START: "start", pygame.CONTROLLER_BUTTON_BACK: "select",
                        pygame.CONTROLLER_BUTTON_DPAD_UP: "haut", pygame.CONTROLLER_BUTTON_DPAD_DOWN: "bas",
                        pygame.CONTROLLER_BUTTON_DPAD_LEFT: "gauche", pygame.CONTROLLER_BUTTON_DPAD_RIGHT: "droite"}
        self.tenues = {}                           # (source, direction) -> prochaine répétition
        self.sticks, self.gachettes = {}, {}       # par manette
        self.source, self.vue = None, 0.0          # manette active, et heure de sa dernière action
        self.clavier_vu = -9.0
        self.clavier_double = False                # Steam envoie aussi les boutons comme des touches (mode Bureau)
        self.attente = []                          # touches retenues : (heure, événement)
        for i in range(controller.get_count()):
            self._brancher(i)

    def _brancher(self, i):
        try:
            if self.controller.is_controller(i):
                m = self.controller.Controller(i)
                self.manettes[m.id] = m
        except Exception:
            pass

    # Un appui = une action (Jojo, 22/12/2026, Steam Deck : la croix sautait une case sur deux). En mode Bureau, Steam
    # traduit les boutons en touches (croix = flèches, A = Entrée…) pendant que SDL lit aussi la manette ; une manette
    # peut également être vue deux fois (la vraie et celle de Steam). Une seule source compte à la fois.
    def _manette(self, source):
        """Vrai si l'action de cette manette compte ; faux si c'est le double d'une autre source."""
        maintenant = time.monotonic()
        if source != self.source and (maintenant - self.vue < DOUBLON or any(c[0] == self.source for c in self.tenues)):
            return False
        self.source, self.vue = source, maintenant
        self.attente.clear()                       # touches retenues : c'étaient bien des doubles
        if maintenant - self.clavier_vu < DOUBLON:  # la touche est passée juste avant : le double est l'appui manette
            self.clavier_double, self.clavier_vu = True, -9.0
            for c in [c for c in self.tenues if c[0] == "clavier"]:
                del self.tenues[c]
            return None
        return True

    def retenir(self, e):
        """Vrai si cet événement du clavier (ou de la souris) ne doit pas être traité maintenant."""
        maintenant = time.monotonic()
        recent = maintenant - self.vue < DOUBLON or any(c[0] != "clavier" for c in self.tenues)
        if e.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):         # gâchette = clic en mode Bureau
            return any(v for g in self.gachettes.values() for v in g.values()) or \
                maintenant - getattr(self, "gachette_vue", -9.0) < DOUBLON
        if e.type != pygame.KEYDOWN:
            return False
        if recent:
            self.clavier_double = True
            return True
        if self.clavier_double:                    # attend de voir si la manette dit la même chose
            self.attente.append((maintenant, e))
            return True
        self.clavier_vu = maintenant
        return False

    def touches_liberees(self):
        """Touches retenues que la manette n'a pas doublées : un vrai clavier, qui compte de nouveau."""
        maintenant = time.monotonic()
        libres = [e for quand, e in self.attente if maintenant - quand >= DOUBLON]
        if libres:
            self.attente = [x for x in self.attente if maintenant - x[0] < DOUBLON]
            self.clavier_double = False
        return libres

    def evenement(self, e):
        """Renvoie la liste des actions produites par l'événement."""
        actions = []
        source = getattr(e, "instance_id", 0)

        def agir(nom, repete, cle=None):
            compte = self._manette(source)
            if compte:
                actions.append(nom)
            if compte is not False and repete:
                self.tenues[(source, cle or nom)] = time.monotonic() + REPETITION[0]
        if e.type == pygame.CONTROLLERDEVICEADDED:
            self._brancher(e.device_index)
        elif e.type == pygame.CONTROLLERDEVICEREMOVED:      # débranchée en plein appui : rien ne reste tenu
            for c in [c for c in self.tenues if c[0] == source]:
                del self.tenues[c]
            self.sticks.pop(source, None)
            self.gachettes.pop(source, None)
        elif e.type == pygame.CONTROLLERBUTTONDOWN:
            nom = self.BOUTONS.get(e.button)
            if nom:
                agir(nom, nom in ("haut", "bas", "gauche", "droite"))
        elif e.type == pygame.CONTROLLERBUTTONUP:
            self.tenues.pop((source, self.BOUTONS.get(e.button)), None)
        elif e.type == pygame.CONTROLLERAXISMOTION:
            v = e.value / 32767
            if e.axis in (pygame.CONTROLLER_AXIS_TRIGGERLEFT, pygame.CONTROLLER_AXIS_TRIGGERRIGHT):
                gachettes = self.gachettes.setdefault(source, {"lt": False, "rt": False})
                nom = "lt" if e.axis == pygame.CONTROLLER_AXIS_TRIGGERLEFT else "rt"
                if v > .6 and not gachettes[nom]:
                    gachettes[nom] = True
                    self.gachette_vue = time.monotonic()
                    agir(nom, True)
                elif v < .3 and gachettes[nom]:
                    gachettes[nom] = False
                    self.gachette_vue = time.monotonic()
                    self.tenues.pop((source, nom), None)
            elif e.axis in (pygame.CONTROLLER_AXIS_LEFTX, pygame.CONTROLLER_AXIS_LEFTY):
                stick = self.sticks.setdefault(source, {"x": 0.0, "y": 0.0})
                axe = "x" if e.axis == pygame.CONTROLLER_AXIS_LEFTX else "y"
                avant = stick[axe]
                stick[axe] = v
                for signe, nom in ((-1, "gauche" if axe == "x" else "haut"), (1, "droite" if axe == "x" else "bas")):
                    if v * signe > .55 and not avant * signe > .55:
                        agir(nom, True, "stick_" + nom)
                    elif v * signe < .35:
                        self.tenues.pop((source, "stick_" + nom), None)
        elif e.type == pygame.KEYDOWN:
            nom = self.TOUCHES.get(e.key)
            if nom:
                actions.append(nom)
                if nom in ("haut", "bas", "gauche", "droite", "lt", "rt") and pygame.key.get_pressed()[e.key]:
                    self.tenues[("clavier", nom)] = time.monotonic() + REPETITION[0]
        elif e.type == pygame.KEYUP:
            self.tenues.pop(("clavier", self.TOUCHES.get(e.key)), None)
        return actions

    def repetitions(self):
        """Actions répétées (direction tenue)."""
        maintenant, actions = time.monotonic(), []
        for cle, quand in list(self.tenues.items()):
            if maintenant >= quand:
                actions.append(cle[1].replace("stick_", ""))
                self.tenues[cle] = maintenant + REPETITION[1]
        return actions


# ------------------------------------------------------------------ page, fenêtres de dialogue
class Page:
    """Page de contenu (à droite de la barre latérale) : titre, sous-titre, colonne d'éléments qui défile, et
    l'encadré « détails » en bas qui explique l'élément choisi. Un seul élément choisi à la fois (cadre animé)."""
    titre = ""
    icone = None
    plein_ecran = False                            # page posée par-dessus tout (listes, dossiers, clavier)

    def __init__(self, appli):
        self.appli = appli
        self.elements = []
        self.choix = 0
        self.defilement = self.defilement_vise = 0.0
        self.cadre = None
        self.construire()

    # --- à redéfinir
    def construire(self):
        pass

    def titre_affiche(self):
        return self.appli.t(self.titre)

    def titre_rail(self):
        """Nom dans la barre de gauche, si le titre est trop long pour elle."""
        return self.titre_affiche()

    def sous_titre(self):
        return None

    def couleur_sous_titre(self):
        return C.doux

    def montrer(self):
        """L'onglet devient visible."""

    def tic(self, dt):
        """À chaque image."""

    def aides(self):
        """Aides propres à la page, ajoutées à celles de l'élément choisi."""
        return []

    def action(self, nom):
        """Action non prise par l'élément choisi ; True si la page s'en sert."""
        return False

    # --- géométrie
    def colonne(self):
        """(x, largeur) de la colonne d'éléments."""
        return (MARGE, LARGEUR - 2 * MARGE) if self.plein_ecran else (X0, X1 - X0)

    def haut_liste(self):
        return 128 if self.plein_ecran else (142 if self.sous_titre() else 118)

    # --- éléments
    def visibles(self):
        return [e for e in self.elements if e.visible()]

    def navigables(self):
        return [e for e in self.visibles() if e.navigable]

    def element_choisi(self):
        nav = self.navigables()
        if not nav:
            return None
        # une ligne apparue ou disparue au-dessus (état du jeu, mise à jour) ne change pas l'élément choisi
        garde, place = getattr(self, "_garde", (None, -1))
        if place == self.choix and garde in nav:
            self.choix = nav.index(garde)
        self.choix = max(0, min(self.choix, len(nav) - 1))
        self._garde = nav[self.choix], self.choix
        return nav[self.choix]

    def _disposition(self, largeur):
        y, rects = 0, []
        for e in self.visibles():
            h = e.hauteur(largeur)
            rects.append((e, pygame.Rect(0, y, largeur, h)))
            y += h + (10 if e.navigable else 6)
        return rects, y

    def deplacer(self, sens):
        self.element_choisi()
        nav = self.navigables()
        avant = self.choix
        self.choix = max(0, min(len(nav) - 1, self.choix + sens)) if nav else 0
        return self.choix != avant

    def recevoir(self, nom):
        e = self.element_choisi()
        if nom in ("haut", "bas"):
            self.appli.son("deplacer" if self.deplacer(-1 if nom == "haut" else 1) else "bord")
            return True
        if nom in ("lt", "rt"):                        # saut d'une page d'écran
            rects, _ = self._disposition(self.colonne()[1])
            nav = [r for el, r in rects if el.navigable]
            if nav:
                cible = nav[self.choix].y + (1 if nom == "rt" else -1) * 420
                proche = min(range(len(nav)), key=lambda i: abs(nav[i].y - cible))
                if proche != self.choix:
                    self.choix = proche
                    self.appli.son("deplacer")
            return True
        if e and e.action(nom, self.appli):
            return True
        return self.action(nom)

    # --- dessin
    def dessiner_en_tete(self, surface, dx):
        x = self.colonne()[0] + dx
        style.texte(surface, self.titre_affiche(), (x, 30), 44, C.texte, True)
        sous = self.sous_titre()
        if sous:
            style.texte(surface, sous, (x, 90), 23, self.couleur_sous_titre())

    def dessiner(self, surface, dx=0):
        x0, largeur = self.colonne()
        self.dessiner_en_tete(surface, dx)
        choisi = self.element_choisi()
        # encadré « détails » (explication de l'élément choisi), au-dessus de la barre du bas
        note = choisi.note() if choisi else None
        bas = HAUTEUR - HAUT_BARRE - 14
        if note:
            h = style.hauteur_paragraphe(note, largeur - 48, 21) + 26
            detail = pygame.Rect(x0 + dx, bas - h, largeur, h)
            bas = detail.y - 12
        zone = pygame.Rect(x0 - 12, self.haut_liste(), largeur + 24, bas - self.haut_liste())
        rects, total = self._disposition(largeur)
        rect_choisi = next((r for e, r in rects if e is choisi), None)
        if rect_choisi:                                 # l'élément choisi toujours entier à l'écran
            haut, bas_vise = rect_choisi.y - 30, rect_choisi.bottom + 30 - zone.height
            if choisi is self.navigables()[0]:
                haut = 0
            if self.defilement_vise > haut:
                self.defilement_vise = max(0, haut)
            elif self.defilement_vise < bas_vise:
                self.defilement_vise = bas_vise
        self.defilement_vise = max(0, min(self.defilement_vise, max(0, total - zone.height + 20)))
        self.defilement += (self.defilement_vise - self.defilement) * min(1, self.appli.dt * 14)
        if abs(self.defilement - self.defilement_vise) < .5:
            self.defilement = self.defilement_vise
        ancien = surface.get_clip()
        surface.set_clip(zone)
        ox, oy = x0 + dx, zone.y + 6 - round(self.defilement)
        cadre = None
        if rect_choisi:
            vise = rect_choisi.move(ox, oy)
            if self.cadre is None:
                self.cadre = [float(v) for v in vise]
            k = min(1, self.appli.dt * 18)
            self.cadre = [a + (b - a) * k for a, b in zip(self.cadre, vise)]
            cadre = pygame.Rect(*[round(v) for v in self.cadre])
            if not choisi.cadre_heros():
                style.boite(surface, cadre, C.survol, 16)
        for e, r in rects:
            rr = r.move(ox, oy)
            if rr.bottom < zone.y - 20 or rr.y > zone.bottom + 20:
                continue
            e.dessiner(surface, rr, e is choisi)
        if cadre is not None:
            if choisi.cadre_heros():
                style.boite(surface, cadre.inflate(10, 10), None, 26, BLANC, 3)
            else:
                style.boite(surface, cadre, None, 16, C.accent, 3)
        surface.set_clip(ancien)
        if self.defilement > 2:
            _degrade(surface, pygame.Rect(zone.x, zone.y, zone.width, 22), C.fond, True)
        if self.defilement < total - zone.height - 2:
            _degrade(surface, pygame.Rect(zone.x, zone.bottom - 22, zone.width, 22), C.fond, False)
        if note:
            ton = getattr(choisi, "ton", "note")
            bord = {"alerte": C.ambre, "danger": C.danger}.get(ton, C.bord)
            style.boite(surface, detail, C.panneau, 16, bord, 2 if ton in ("alerte", "danger") else 1)
            style.paragraphe(surface, note, (detail.x + 24, detail.y + 13), largeur - 48, 21,
                             {"alerte": C.ambre, "danger": C.danger}.get(ton, C.doux))
        return rects, (ox, oy)


def _degrade(surface, rect, couleur, vers_bas):
    img = pygame.Surface(rect.size, pygame.SRCALPHA)
    for i in range(rect.height):
        a = round(235 * (1 - i / rect.height)) if vers_bas else round(235 * i / rect.height)
        pygame.draw.line(img, (*couleur, a), (0, i), (rect.width, i))
    surface.blit(img, rect)


def barre_aides(surface, aides, appli):
    """Barre du bas : boutons de la manette et ce qu'ils font, de droite à gauche."""
    y0 = HAUTEUR - HAUT_BARRE
    pygame.draw.rect(surface, C.rail, (0, y0, LARGEUR, HAUT_BARRE))
    pygame.draw.line(surface, C.bord, (0, y0), (LARGEUR, y0), 1)
    cy, x = y0 + HAUT_BARRE // 2, LARGEUR - 48
    appli.zones_aides = []                             # touchables : (zone, action)
    for bouton, texte in reversed(aides):
        droite = x
        if texte:
            r = style.texte(surface, texte, (x, cy), 23, C.doux, False, "midright")
            x = r.x - 14
        x -= style.glyphe(surface, bouton, (x - 20, cy), 40)
        if bouton in ("A", "B", "X", "Y", "START", "LB", "RB"):
            appli.zones_aides.append((pygame.Rect(x - 12, y0, droite - x + 24, HAUT_BARRE), bouton.lower()))
        x -= 30 if texte else 10


class Dialogue(Page):
    """Fenêtre au centre : titre, texte, boutons empilés (le premier choisi). B = fermer (le dernier bouton, s'il
    est « annuler », est appelé)."""
    plein_ecran = True

    def __init__(self, appli, titre, texte, boutons, fermer_par_b=True):
        self.titre_d, self.texte_d, self.boutons_d, self.fermer_par_b = titre, texte, boutons, fermer_par_b
        super().__init__(appli)

    def construire(self):
        for texte, fonction, genre in self.boutons_d:
            self.elements.append(Action(texte, self._fermer_puis(fonction),
                                        genre={"primaire": "primaire", "danger": "danger"}.get(genre, "normal")))

    def garder(self, secondes):
        """Ignore les boutons pendant ce délai : un appui répété avant l'ouverture ne choisit rien par erreur."""
        self.garde_jusqu_a = self.appli.temps + secondes

    def recevoir(self, nom):
        if self.appli.temps < getattr(self, "garde_jusqu_a", 0):
            return True
        return super().recevoir(nom)

    def _fermer_puis(self, fonction):
        def f():
            self.appli.fermer_dialogue(self)
            if fonction:
                fonction()
        return f

    def action(self, nom):
        if nom == "b" and self.fermer_par_b:
            self.appli.son("retour")
            self.appli.fermer_dialogue(self)
            texte, fonction, genre = self.boutons_d[-1]
            if fonction and genre == "annuler":
                fonction()
            return True
        return False

    def aides_barre(self):
        return [("A", self.appli.t("deck_valider"))] + ([("B", self.appli.t("annuler"))] if self.fermer_par_b else [])

    def dessiner(self, surface, dx=0):
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 185))
        surface.blit(voile, (0, 0))
        largeur = 860
        texte = val(self.texte_d)
        h_texte = style.hauteur_paragraphe(texte, largeur - 88, 23) + 14 if texte else 0
        h = 104 + h_texte + 82 * len(self.elements) + 20
        cadre = pygame.Rect(0, 0, largeur, min(h, HAUTEUR - HAUT_BARRE - 40))
        cadre.center = (LARGEUR // 2, (HAUTEUR - HAUT_BARRE) // 2)
        style.boite(surface, cadre, C.panneau, 24, C.bord)
        style.texte(surface, val(self.titre_d), (cadre.x + 44, cadre.y + 32), 34, C.texte, True)
        if texte:
            style.paragraphe(surface, texte, (cadre.x + 44, cadre.y + 90), largeur - 88, 23, C.doux)
        y = cadre.y + 96 + h_texte
        self.zones = []                                # pour l'écran tactile
        for i, e in enumerate(self.elements):
            r = pygame.Rect(cadre.x + 40, y, largeur - 80, 70)
            self.zones.append(r)
            if i == self.choix:
                style.boite(surface, r, C.survol, 16)
            e.dessiner(surface, r, i == self.choix)
            if i == self.choix:
                style.boite(surface, r, None, 16, C.accent if val(getattr(e, "genre", "")) != "primaire" else BLANC, 3)
            y += 82


class Grille(Page):
    """Choix en grille (langues…) : croix dans les 4 directions, A choisit, B ferme."""
    plein_ecran = True

    def __init__(self, appli, titre, choix, colonnes=3, choisi=0):
        self.titre_g, self.liste, self.colonnes = titre, choix, colonnes
        super().__init__(appli)
        self.choix = choisi

    def recevoir(self, nom):
        n, c = len(self.liste), self.colonnes
        a = self.appli
        pas = {"gauche": -1, "droite": 1, "haut": -c, "bas": c}.get(nom)
        if pas is not None:
            nouveau = self.choix + pas
            if 0 <= nouveau < n and not (nom in ("gauche", "droite") and nouveau // c != self.choix // c):
                self.choix = nouveau
                a.son("deplacer")
            else:
                a.son("bord")
            return True
        if nom == "a":
            libelle, fonction = self.liste[self.choix]
            a.son("ok")
            a.fermer_dialogue(self)
            fonction()
            return True
        if nom == "b":
            a.son("retour")
            a.fermer_dialogue(self)
            return True
        return True

    def aides_barre(self):
        return [("CROIX", self.appli.t("deck_choisir")), ("A", self.appli.t("deck_valider")),
                ("B", self.appli.t("annuler"))]

    def dessiner(self, surface, dx=0):
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 185))
        surface.blit(voile, (0, 0))
        c = self.colonnes
        lignes = -(-len(self.liste) // c)
        w, h, g = 260, 86, 20
        cadre = pygame.Rect(0, 0, c * w + (c - 1) * g + 80, 110 + lignes * (h + 18) + 24)
        cadre.center = (LARGEUR // 2, (HAUTEUR - HAUT_BARRE) // 2)
        style.boite(surface, cadre, C.panneau, 24, C.bord)
        style.texte(surface, val(self.titre_g), (cadre.x + 40, cadre.y + 30), 34, C.texte, True)
        self.zones = []
        for i, (libelle, _) in enumerate(self.liste):
            r = pygame.Rect(cadre.x + 40 + (i % c) * (w + g), cadre.y + 100 + (i // c) * (h + 18), w, h)
            self.zones.append(r)
            choisi = i == self.choix
            style.boite(surface, r, C.accent if choisi else C.carte, 16, BLANC if choisi else None, 3)
            style.texte(surface, val(libelle), r.center, 27, BLANC if choisi else C.texte, True, "center")


def val(x):
    return x() if callable(x) else x


# ------------------------------------------------------------------ l'appli
class Appli:
    def __init__(self, pages, plein_ecran=None):
        os.environ.setdefault("SDL_VIDEO_X11_WMCLASS", "re-hd-randomizer-deck")
        os.environ.setdefault("SDL_GAMECONTROLLER_USE_BUTTON_LABELS", "0")    # A = bouton du bas (Deck)
        pygame.init()
        pygame.display.set_caption(f"{systeme.NOM_APPLI} — Steam Deck")
        if plein_ecran is None:
            plein_ecran = not systeme.SOUS_WINDOWS or bool(os.environ.get("DECK_PLEIN_ECRAN"))
        drapeaux = pygame.SCALED | (pygame.FULLSCREEN if plein_ecran else 0)
        self.ecran = pygame.display.set_mode((LARGEUR, HAUTEUR), drapeaux, vsync=1)
        pygame.mouse.set_visible(not plein_ecran)
        try:                                           # logo, en haut de la barre
            image = pygame.image.load(str(systeme.ressource("icone.png"))).convert_alpha()
            self.logo = pygame.transform.smoothscale(image, (62, 62))
            pygame.display.set_icon(image)
        except (pygame.error, OSError, TypeError):
            self.logo = None
        self.horloge = pygame.time.Clock()
        self.entree = Entree()
        self.prefs = systeme.Preferences()
        pref = self.prefs.get("langue", "auto")
        self.langue = textes.langue_systeme() if pref == "auto" else pref
        style.langue_courante = self.langue
        self.file = queue.Queue()
        self.dialogues, self.toasts = [], []
        self.dt, self.temps = 1 / 60, 0.0
        self.sons = _Sons()
        self.etat = systeme.EtatJeu()
        self.pages = [classe(self) for classe in pages]
        self.onglet, self.glisse = 0, 0.0
        self.repere_rail = None
        self.en_marche = True

    # --- outils pour les pages
    def t(self, cle, **valeurs):
        return textes.tr(cle, self.langue, **valeurs)

    def son(self, nom):
        self.sons.jouer(nom)

    def executer(self, travail, fin=None, *args):
        """travail(*args) dans un fil ; fin(résultat ou exception) ensuite, dans la boucle."""
        def fil():
            try:
                r = travail(*args)
            except Exception as e:
                r = e
            if fin:
                self.file.put((fin, r))
        threading.Thread(target=fil, daemon=True).start()

    def toast(self, texte, ton="ok", duree=3.2):
        self.toasts.append([texte, ton, duree])

    def copier(self, texte):
        """Presse-papiers (SDL). Le texte appartient à cette appli : elle doit rester ouverte jusqu'au collage."""
        try:
            pygame.scrap.put_text(texte)
            reussi = pygame.scrap.get_text() == texte
        except (pygame.error, AttributeError):
            reussi = False
        self.toast(self.t("deck_copie_ok" if reussi else "deck_copie_rate"), "ok" if reussi else "danger")

    def dialogue(self, titre, texte, boutons, fermer_par_b=True):
        d = Dialogue(self, titre, texte, boutons, fermer_par_b)
        self.dialogues.append(d)
        self.son("ouvrir")
        return d

    def ouvrir(self, page):
        """Pose une page plein écran (liste, dossiers, clavier, grille) par-dessus tout."""
        self.dialogues.append(page)
        self.son("ouvrir")

    def fermer_dialogue(self, d):
        if d in self.dialogues:
            self.dialogues.remove(d)

    def page(self):
        return self.pages[self.onglet]

    def aller(self, i):
        if i != self.onglet:
            self.glisse = 1 if i > self.onglet else -1
            self.onglet = i
            self.son("onglet")
            self.page().montrer()

    def avec_generateur(self, fonction):
        """fonction(generateur_seed) dès que le générateur est chargé (≈ 0,5 s, dans un fil : openpyxl)."""
        if getattr(self, "gen", None):
            fonction(self.gen)
            return
        self.attente_gen = getattr(self, "attente_gen", []) + [fonction]
        if len(self.attente_gen) > 1:
            return

        def charger():
            import generateur_seed
            return generateur_seed

        def fin(gen):
            if isinstance(gen, Exception):
                self.toast(str(gen), "danger")
                self.attente_gen = []
                return
            self.gen = gen
            for f in self.attente_gen:
                f(gen)
            self.attente_gen = []
        self.executer(charger, fin)

    def lancer_jeu(self):
        import qualite_vie
        if systeme.jeu_lance():
            self.toast(self.t("jeu_deja_lance"), "alerte")
            return
        try:
            systeme.ouvrir("steam://rungameid/" + qualite_vie.ID_STEAM)
        except OSError as e:
            self.toast(str(e), "danger")
            return
        self.toast(self.t("lancer_jeu") + "…")

    def rafraichir_etat(self, chercher=False):
        """État du jeu relu dans un fil (dossier choisi, sinon recherche automatique)."""
        if getattr(self, "_etat_en_cours", False):
            return
        self._etat_en_cours = True

        def travail():
            dossier = self.prefs.get("dossier_jeu") or ""
            if chercher or not dossier:
                dossier = systeme.trouver_jeu()
            return systeme.etat_jeu(dossier)

        def fin(r):
            self._etat_en_cours = False
            if not isinstance(r, Exception):
                self.etat = r
                if r.trouve and r.dll == "ok":          # textes et icônes de l'interface en jeu
                    self.executer(systeme.ecrire_interface, None, r.dossier, self.langue)
        self.executer(travail, fin)

    # --- boucle
    def lancer(self):
        self.page().montrer()
        prochain_etat = 0.0
        while self.en_marche:
            self.dt = min(.05, self.horloge.tick(60) / 1000)
            self.temps += self.dt
            if self.temps >= prochain_etat:            # le jeu peut être lancé / fermé à tout moment
                prochain_etat = self.temps + 4
                self.rafraichir_etat()
            tardives = self.entree.touches_liberees()
            for e in tardives + pygame.event.get():
                if e not in tardives and self.entree.retenir(e):
                    continue
                if e.type == pygame.QUIT:
                    self.en_marche = False
                elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                    self._toucher(e.pos)
                elif e.type == pygame.MOUSEWHEEL:
                    (self.dialogues[-1] if self.dialogues else self.page()).defilement_vise -= e.y * 60
                haut = self.dialogues[-1] if self.dialogues else None
                if haut is not None and hasattr(haut, "evenement_brut") and haut.evenement_brut(e):
                    continue                           # clavier à l'écran : texte tapé au vrai clavier
                for nom in self.entree.evenement(e):
                    self.recevoir(nom)
            for nom in self.entree.repetitions():
                if nom not in getattr(self.dialogues[-1] if self.dialogues else self.page(), "sans_repetition", ()):
                    self.recevoir(nom)
            while not self.file.empty():
                fin, r = self.file.get()
                fin(r)
            for p in self.pages + self.dialogues:
                p.tic(self.dt)
            self.dessiner()
            pygame.display.flip()
        pygame.quit()

    def quitter(self):
        self.en_marche = False

    def recevoir(self, nom):
        if self.dialogues:
            self.dialogues[-1].recevoir(nom)
            return
        if nom in ("lb", "rb"):
            i = self.onglet + (-1 if nom == "lb" else 1)
            if 0 <= i < len(self.pages):
                self.aller(i)
            else:
                self.son("bord")
            return
        if nom == "start":
            self.menu()
            return
        if not self.page().recevoir(nom) and nom == "b":
            self.son("bord")                           # B sur une page : rien (Start ouvre le menu)

    def menu(self):
        """Menu Start : lancer le jeu, langue, quitter."""
        self.dialogue(self.t("deck_menu"), f"{systeme.NOM_APPLI}  {VERSION_AFFICHEE}\n{self.t('info_licence')}",
                      [(self.t("lancer_jeu"), self.lancer_jeu, "primaire"),
                       (lambda: f"{self.t('deck_langue')} : {i18n.LANGUES.get(self.langue, self.langue)}",
                        self.choisir_langue, "normal"),
                       (self.t("quitter"), self.quitter, "danger"),
                       (self.t("annuler"), None, "annuler")])

    def choisir_langue(self):
        codes = list(i18n.LANGUES)
        self.ouvrir(Grille(self, self.t("deck_langue"),
                           [(i18n.LANGUES[c], (lambda c=c: self.changer_langue(c))) for c in codes],
                           3, codes.index(self.langue) if self.langue in codes else 0))

    def changer_langue(self, code):
        self.langue = code
        style.langue_courante = code
        self.prefs.set("langue", code)

    # --- dessin
    def dessiner(self):
        s = self.ecran
        s.fill(C.fond)
        self.glisse += (0 - self.glisse) * min(1, self.dt * 12)
        if abs(self.glisse) < .002:
            self.glisse = 0
        self.page().dessiner(s, round(self.glisse * 70))
        self._dessiner_rail(s)
        haut = self.dialogues[-1] if self.dialogues else None
        for d in self.dialogues:
            d.dessiner(s)
        if haut is not None:
            aides = haut.aides_barre() if hasattr(haut, "aides_barre") else []
        else:
            e = self.page().element_choisi()
            aides = (e.aides(self) if e else []) + self.page().aides() + [("START", self.t("deck_menu"))]
        barre_aides(s, aides, self)
        self._dessiner_toasts(s)

    def _dessiner_rail(self, s):
        pygame.draw.rect(s, C.rail, (0, 0, RAIL, HAUTEUR))
        pygame.draw.line(s, C.bord, (RAIL, 0), (RAIL, HAUTEUR), 1)
        if self.logo:
            s.blit(self.logo, (26, 34))
        x = 100 if self.logo else 36
        style.texte(s, "RE HD REMASTER", (x, 40), 17, C.discret, True)
        style.texte(s, "Randomizer", (x, 60), 28, C.texte, True)
        y0 = 148
        vise = y0 + self.onglet * 80
        if self.repere_rail is None:
            self.repere_rail = float(vise)
        self.repere_rail += (vise - self.repere_rail) * min(1, self.dt * 16)
        r = pygame.Rect(18, round(self.repere_rail), RAIL - 36, 72)
        style.boite(s, r, C.accent_fond, 16)
        pygame.draw.rect(s, C.accent, (18, r.y + 14, 6, 44), border_radius=3)
        for i, p in enumerate(self.pages):
            y = y0 + i * 80
            choisi = i == self.onglet
            if p.icone:
                style.icone(s, p.icone, (66, y + 36), 30, C.accent if choisi else C.doux)
            nom = p.titre_rail()
            taille = next((n for n in (27, 23, 22, 21) if style.largeur_texte(nom, n, True) <= RAIL - 130), 20)
            style.texte(s, nom, (106, y + 36), taille, BLANC if choisi else C.doux, True, "midleft")
        y = HAUTEUR - HAUT_BARRE - 70
        x = 34 + style.glyphe(s, "LB", (34 + 29, y), 40)
        style.glyphe(s, "RB", (x + 46, y), 40)
        style.texte(s, VERSION_AFFICHEE, (36, y + 34), 17, C.discret)

    def _dessiner_toasts(self, s):
        y = HAUTEUR - HAUT_BARRE - 24
        for t in list(self.toasts):
            t[2] -= self.dt
            if t[2] <= 0:
                self.toasts.remove(t)
                continue
            lignes = style.couper(t[0], 23, 760, True)[:3]
            h = 26 + 32 * len(lignes)
            w = max(style.largeur_texte(l, 23, True) for l in lignes) + 60
            r = pygame.Rect(0, 0, w, h)
            r.midbottom = ((X0 + X1) // 2, y)
            couleur = {"ok": C.ok, "alerte": C.ambre, "danger": C.danger}.get(t[1], C.accent)
            style.boite(s, r, C.carte, 18, couleur, 3)
            for i, l in enumerate(lignes):
                style.texte(s, l, (r.centerx, r.y + 13 + 32 * i), 23, C.texte, True, "midtop")
            y = r.y - 12

    def _toucher(self, pos):
        """Écran tactile / souris : boutons de la barre du bas, barre latérale (pages), ou élément touché (choisi et
        activé), aussi dans les fenêtres et les pages plein écran."""
        for zone, nom in getattr(self, "zones_aides", []):
            if zone.collidepoint(pos):
                self.recevoir(nom)
                return
        if pos[1] >= HAUTEUR - HAUT_BARRE:
            return
        haut = self.dialogues[-1] if self.dialogues else None
        if haut is not None and hasattr(haut, "zones"):               # fenêtre ou grille
            i = next((i for i, r in enumerate(haut.zones) if r.collidepoint(pos)), None)
            if i is not None:
                haut.choix = i
                haut.recevoir("a")
            return
        if haut is None and pos[0] < RAIL:
            i = (pos[1] - 148) // 80
            if 0 <= i < len(self.pages) and pos[1] >= 148:
                self.aller(i)
            return
        page = haut or self.page()
        if hasattr(page, "toucher") and page.toucher(pos):              # onglets de la page Générer
            return
        x0, largeur = page.colonne()
        if pos[1] < page.haut_liste():
            return
        rects, _ = page._disposition(largeur)
        ox, oy = x0, page.haut_liste() + 6 - round(page.defilement)
        nav = page.navigables()
        for e, r in rects:
            if e.navigable and r.move(ox, oy).collidepoint(pos):
                page.choix = nav.index(e)
                page.recevoir("a")
                return


class _Sons:
    """Petits sons d'interface, synthétisés (pas de fichier) ; muets si le son ne démarre pas."""

    def __init__(self):
        self.sons = {}
        try:
            pygame.mixer.init(44100, -16, 1, 512)
            import array
            import math

            def bip(freq, duree, volume=.18, glisse=0.0):
                n = int(44100 * duree)
                a = array.array("h", (int(32767 * volume * math.sin(2 * math.pi * (freq + glisse * i / n) * i / 44100)
                                          * (1 - i / n) ** 2) for i in range(n)))
                return pygame.mixer.Sound(buffer=a.tobytes())
            self.sons = {"deplacer": bip(880, .03, .06), "ok": bip(660, .09, .14, 330), "bascule": bip(990, .05, .1),
                         "refus": bip(180, .12, .14), "onglet": bip(520, .06, .1, 200), "bord": bip(220, .03, .05),
                         "retour": bip(500, .07, .1, -200), "ouvrir": bip(700, .07, .1, 150)}
        except Exception:
            self.sons = {}

    def jouer(self, nom):
        s = self.sons.get(nom)
        if s:
            try:
                s.play()
            except Exception:
                pass
