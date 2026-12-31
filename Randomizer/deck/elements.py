"""Éléments d'une page (direction A choisie par Jojo, 17/12/2026 : façon Steam Big Picture, grand et aéré).

Une option = une ligne de 68 px (libellé 27 px à gauche, valeur à droite). Les explications ne sont plus collées
sous les options : l'encadré « détails » en bas de l'écran montre celle de l'élément choisi (note()).
Chaque texte peut être une chaîne ou une fonction sans argument (relue à chaque image)."""
import pygame

from . import style
from .style import C

BLANC = (255, 255, 255)
H_LIGNE = 68


def val(x):
    return x() if callable(x) else x


class Element:
    navigable = False

    def __init__(self, si=None):
        self.si = si

    def visible(self):
        return self.si is None or bool(self.si())

    def hauteur(self, largeur):
        return 0

    def dessiner(self, surface, rect, choisi):
        pass

    def action(self, nom, appli):
        """nom : a, gauche, droite, x, y… ; True si l'élément s'en est servi."""
        return False

    def aides(self, appli):
        """[(bouton, texte)] pour la barre du bas quand l'élément est choisi."""
        return []

    def note(self):
        """Explication montrée dans l'encadré du bas quand l'élément est choisi (ou None)."""
        return None

    def cadre_heros(self):
        """Cadre de sélection blanc autour (grand bouton) au lieu du fond gris."""
        return False


class Espace(Element):
    def __init__(self, h=16, si=None):
        super().__init__(si)
        self.h = h

    def hauteur(self, largeur):
        return self.h


class Section(Element):
    """Titre de section, en capitales discrètes."""

    def __init__(self, titre, si=None, faite=None):
        """faite : étape à cocher (rouge à faire, verte avec sa coche une fois faite)."""
        super().__init__(si)
        self.titre, self.faite = titre, faite

    def hauteur(self, largeur):
        return 54

    def dessiner(self, surface, rect, choisi):
        titre = str(val(self.titre)).upper()
        faite = self.faite and self.faite()
        couleur = C.discret if self.faite is None else C.ok if faite else C.accent
        style.texte(surface, titre, (rect.x + 4, rect.y + 24), 20, couleur, True)
        if faite:                                      # dessinée : les polices du Deck n'ont pas toutes « ✓ »
            import pygame
            x, y = rect.x + 4 + style.largeur_texte(titre, 20, True) + 16, rect.y + 35
            pygame.draw.lines(surface, couleur, False, [(x, y), (x + 5, y + 6), (x + 16, y - 7)], 4)


class Texte(Element):
    def __init__(self, chaine, taille=23, couleur=None, gras=False, si=None):
        super().__init__(si)
        self.chaine, self.taille, self.couleur, self.gras = chaine, taille, couleur, gras

    def hauteur(self, largeur):
        return style.hauteur_paragraphe(val(self.chaine), largeur - 8, self.taille, gras=self.gras) + 6

    def dessiner(self, surface, rect, choisi):
        style.paragraphe(surface, val(self.chaine), (rect.x + 4, rect.y + 2), rect.width - 8, self.taille,
                         val(self.couleur) or C.doux, gras=self.gras)


class Tuiles(Element):
    """Tuiles d'état côte à côte : [(titre, état, couleur de la pastille, détail)]."""

    def __init__(self, tuiles, si=None):
        super().__init__(si)
        self.tuiles = tuiles

    def hauteur(self, largeur):
        return 150

    def dessiner(self, surface, rect, choisi):
        tuiles = val(self.tuiles)
        n = len(tuiles)
        w = (rect.width - 20 * (n - 1)) // n
        for i, (titre, etat, couleur, detail) in enumerate(tuiles):
            r = pygame.Rect(rect.x + i * (w + 20), rect.y, w, 140)
            style.boite(surface, r, C.panneau, 20, C.bord)
            style.texte(surface, str(titre).upper(), (r.x + 24, r.y + 20), 19, C.discret, True)
            style.pastille(surface, (r.x + 34, r.y + 74), 9, couleur)
            taille = next((n for n in range(29, 20, -1) if style.largeur_texte(etat, n, True) <= w - 70), 20)
            style.texte(surface, etat, (r.x + 54, r.y + 74), taille, C.texte, True, "midleft")
            lignes = style.couper(detail, 19, w - 44)
            style.texte(surface, lignes[0] if lignes else "", (r.x + 24, r.y + 102), 19, C.doux)


class Heros(Element):
    """Grand bouton principal (110 px), avec un sous-titre : l'action à faire maintenant."""
    navigable = True

    def __init__(self, texte, sous_texte, fonction, actif=None, si=None, aide=None):
        super().__init__(si)
        self.texte, self.sous_texte, self.fonction, self.actif, self.aide = texte, sous_texte, fonction, actif, aide

    def est_actif(self):
        return self.actif is None or bool(self.actif())

    def cadre_heros(self):
        return True

    def hauteur(self, largeur):
        return 112

    def dessiner(self, surface, rect, choisi):
        actif = self.est_actif()
        style.boite(surface, rect, C.accent if actif else C.carte, 22)
        sous = val(self.sous_texte)
        cy = rect.centery - (13 if sous else 0)
        style.texte(surface, val(self.texte), (rect.centerx, cy), 36, BLANC if actif else C.grise, True, "center")
        if sous:
            style.texte(surface, sous, (rect.centerx, rect.centery + 27), 21,
                        style.melange(C.accent, BLANC, .78) if actif else C.grise, False, "center")

    def action(self, nom, appli):
        if nom == "a":
            if self.est_actif():
                appli.son("ok")
                self.fonction()
            else:
                appli.son("refus")
            return True
        return False

    def aides(self, appli):
        return [("A", val(self.aide) or appli.t("deck_valider"))] if self.est_actif() else []


class Action(Element):
    """Ligne d'action : libellé à gauche, valeur éventuelle puis › à droite ; A l'active. genre : normal, danger,
    primaire (fond rouge)."""
    navigable = True

    def __init__(self, texte, fonction, note=None, genre="normal", actif=None, valeur=None, si=None, aide=None):
        super().__init__(si)
        self.texte, self.fonction, self._note, self.genre, self.actif, self.valeur, self.aide = \
            texte, fonction, note, genre, actif, valeur, aide

    def est_actif(self):
        return self.actif is None or bool(self.actif())

    def hauteur(self, largeur):
        return H_LIGNE

    def note(self):
        return val(self._note)

    def dessiner(self, surface, rect, choisi):
        actif, genre = self.est_actif(), val(self.genre)
        fond = C.accent if genre == "primaire" and actif else C.carte
        if not choisi or genre == "primaire":
            style.boite(surface, rect, fond, 16)
        couleur = (BLANC if genre == "primaire" else C.danger if genre == "danger" else C.texte) if actif else C.grise
        style.texte(surface, val(self.texte), (rect.x + 28, rect.centery), 27, couleur, True, "midleft")
        x = rect.right - 28
        if genre != "primaire":
            r = style.texte(surface, "›", (x, rect.centery - 3), 36, C.doux if actif else C.grise, True, "midright")
            x = r.x - 18
        v = val(self.valeur)
        if v:
            style.texte(surface, v, (x, rect.centery), 23, C.doux if actif else C.grise, False, "midright")

    def action(self, nom, appli):
        if nom == "a":
            if self.est_actif():
                appli.son("ok")
                self.fonction()
            else:
                appli.son("refus")
            return True
        return False

    def aides(self, appli):
        return [("A", val(self.aide) or appli.t("deck_valider"))] if self.est_actif() else []


class Interrupteur(Element):
    """Option oui / non : A, ou gauche / droite. ton de la note : note | alerte | danger (couleur de l'encadré)."""
    navigable = True

    def __init__(self, texte, lire, ecrire, note=None, actif=None, ton="note", si=None):
        super().__init__(si)
        self.texte, self.lire, self.ecrire, self._note, self.actif, self.ton = texte, lire, ecrire, note, actif, ton

    def est_actif(self):
        return self.actif is None or bool(self.actif())

    def hauteur(self, largeur):
        return H_LIGNE

    def note(self):
        return val(self._note)

    def dessiner(self, surface, rect, choisi):
        actif, oui = self.est_actif(), bool(self.lire())
        style.texte(surface, val(self.texte), (rect.x + 28, rect.centery), 27, C.texte if actif else C.grise, True,
                    "midleft")
        piste = pygame.Rect(0, 0, 78, 42)
        piste.midright = (rect.right - 26, rect.centery)
        style.boite(surface, piste, (C.accent if oui else C.survol if choisi else C.carte) if actif else C.carte, 21)
        style.pastille(surface, (piste.right - 21 if oui else piste.x + 21, piste.centery), 16,
                       BLANC if actif else C.grise)

    def action(self, nom, appli):
        if nom in ("a", "gauche", "droite"):
            if not self.est_actif():
                appli.son("refus")
                return True
            nouveau = {"a": not self.lire(), "gauche": False, "droite": True}[nom]
            if nouveau != bool(self.lire()):
                self.ecrire(nouveau)
                appli.son("bascule")
            return True
        return False

    def aides(self, appli):
        return [("A", appli.t("deck_changer"))] if self.est_actif() else []


class Selecteur(Element):
    """Choix parmi plusieurs valeurs, dans une pastille « ‹ valeur › » : gauche / droite (ou A)."""
    navigable = True

    def __init__(self, texte, choix, lire, ecrire, note=None, couleur=None, si=None, actif=None):
        super().__init__(si)
        self.texte, self.choix, self.lire, self.ecrire, self._note, self.couleur, self.actif = \
            texte, choix, lire, ecrire, note, couleur, actif

    def est_actif(self):
        return self.actif is None or bool(self.actif())

    def hauteur(self, largeur):
        return H_LIGNE

    def note(self):
        return val(self._note)

    def dessiner(self, surface, rect, choisi):
        actif = self.est_actif()
        style.texte(surface, val(self.texte), (rect.x + 28, rect.centery), 27, C.texte if actif else C.grise, True,
                    "midleft")
        actuel = self.lire()
        libelle = next((l for v, l in val(self.choix) if v == actuel), str(actuel))
        w = min(style.largeur_texte(libelle, 25, True) + 92, rect.width // 2 + 120)
        pastille = pygame.Rect(0, 0, w, 48)
        pastille.midright = (rect.right - 22, rect.centery)
        style.boite(surface, pastille, C.accent_fond if choisi and actif else C.carte, 24,
                    C.accent if choisi and actif else C.bord, 2)
        fleche = BLANC if choisi and actif else C.doux
        style.texte(surface, "‹", (pastille.x + 24, pastille.centery - 3), 32, fleche, True, "center")
        style.texte(surface, "›", (pastille.right - 24, pastille.centery - 3), 32, fleche, True, "center")
        couleur = val(self.couleur) or C.texte
        style.texte(surface, libelle, pastille.center, 25, couleur if actif else C.grise, True, "center")

    def action(self, nom, appli):
        if nom in ("a", "gauche", "droite"):
            if not self.est_actif():
                appli.son("refus")
                return True
            choix = [v for v, _ in val(self.choix)]
            if choix:
                i = choix.index(self.lire()) if self.lire() in choix else 0
                self.ecrire(choix[(i + (-1 if nom == "gauche" else 1)) % len(choix)])
                appli.son("bascule")
            return True
        return False

    def aides(self, appli):
        return [("GAUCHEDROITE", appli.t("deck_choisir"))] if self.est_actif() else []


class Ligne(Element):
    """Ligne de liste (dossiers…) : texte à gauche, texte à droite ; navigable."""
    navigable = True

    def __init__(self, gauche, droite="", couleur=None, couleur_droite=None, h=62, si=None):
        super().__init__(si)
        self.gauche, self.droite, self.couleur, self.couleur_droite, self.h = gauche, droite, couleur, couleur_droite, h

    def hauteur(self, largeur):
        return self.h

    def dessiner(self, surface, rect, choisi):
        style.texte(surface, val(self.gauche), (rect.x + 28, rect.centery), 25, val(self.couleur) or C.texte,
                    False, "midleft")
        if self.droite:
            style.texte(surface, val(self.droite), (rect.right - 28, rect.centery), 23,
                        val(self.couleur_droite) or C.doux, True, "midright")
