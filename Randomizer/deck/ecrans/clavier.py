"""Clavier à l'écran pour la manette (adresse du serveur, nom du joueur, mot de passe Archipelago).

  Croix / stick : choisir une touche     A : taper      X : effacer      Y : espace
  LB : majuscules / minuscules           Start : valider              B : annuler
Un vrai clavier (ou celui de Steam : Steam + X) tape aussi directement."""
import pygame

from .. import style
from ..moteur import MARGE, Page
from ..style import C, LARGEUR

LIGNES = ("1234567890", "qwertyuiop", "asdfghjkl:", "zxcvbnm.-_", "@/!?#&()+=")
SPECIALES = ("MAJ", "ESPACE", "EFFACER", "OK")


class Clavier(Page):
    plein_ecran = True

    def __init__(self, appli, titre, valeur, fin, cache=False):
        self.titre_c, self.valeur, self.fin, self.cache = titre, str(valeur or ""), fin, cache
        self.ligne, self.col, self.majuscules = 1, 0, False
        super().__init__(appli)
        pygame.key.start_text_input()

    def _touches(self, i):
        if i < len(LIGNES):
            return [c.upper() if self.majuscules else c for c in LIGNES[i]]
        return list(SPECIALES)

    def _fermer(self, valider):
        pygame.key.stop_text_input()
        self.appli.fermer_dialogue(self)
        if valider:
            self.fin(self.valeur)

    def evenement_brut(self, e):
        """Clavier physique ou clavier de Steam : texte tapé directement."""
        if e.type == pygame.TEXTINPUT:
            self.valeur += e.text
            return True
        if e.type == pygame.KEYDOWN and e.key == pygame.K_BACKSPACE:
            self.valeur = self.valeur[:-1]
            return True
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._fermer(True)
            return True
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            self._fermer(False)
            return True
        return e.type in (pygame.KEYDOWN, pygame.KEYUP)     # les autres touches ne naviguent pas ici

    def recevoir(self, nom):
        a = self.appli
        if nom in ("haut", "bas"):
            self.ligne = (self.ligne + (-1 if nom == "haut" else 1)) % (len(LIGNES) + 1)
            self.col = min(self.col, len(self._touches(self.ligne)) - 1)
            a.son("deplacer")
        elif nom in ("gauche", "droite"):
            n = len(self._touches(self.ligne))
            self.col = (self.col + (-1 if nom == "gauche" else 1)) % n
            a.son("deplacer")
        elif nom == "a":
            touche = self._touches(self.ligne)[self.col]
            if touche == "MAJ":
                self.majuscules = not self.majuscules
            elif touche == "ESPACE":
                self.valeur += " "
            elif touche == "EFFACER":
                self.valeur = self.valeur[:-1]
            elif touche == "OK":
                a.son("ok")
                self._fermer(True)
                return True
            else:
                self.valeur += touche
            a.son("bascule")
        elif nom == "x":
            self.valeur = self.valeur[:-1]
            a.son("retour")
        elif nom == "y":
            self.valeur += " "
        elif nom == "lb":
            self.majuscules = not self.majuscules
            a.son("bascule")
        elif nom == "start":
            a.son("ok")
            self._fermer(True)
        elif nom == "b":
            a.son("retour")
            self._fermer(False)
        return True

    def dessiner(self, surface, decalage_x=0):
        t = self.appli.t
        surface.fill(C.fond)
        style.texte(surface, self.titre_c, (MARGE, 26), 38, C.texte, True)
        champ = pygame.Rect(MARGE, 88, LARGEUR - 2 * MARGE, 70)
        style.boite(surface, champ, C.carte, 14, C.accent, 2)
        affiche = "•" * len(self.valeur) if self.cache else self.valeur
        r = style.texte(surface, affiche, (champ.x + 22, champ.centery), 30, C.texte, False, "midleft")
        if int(self.appli.temps * 2) % 2 == 0:                  # curseur qui clignote
            pygame.draw.line(surface, C.accent, (r.right + 4, champ.y + 16), (r.right + 4, champ.bottom - 16), 2)
        y = 186
        for i in range(len(LIGNES) + 1):
            touches = self._touches(i)
            speciale = i == len(LIGNES)
            larg = 180 if speciale else 100
            total = len(touches) * (larg + 10) - 10
            x = (LARGEUR - total) // 2
            for j, touche in enumerate(touches):
                rect = pygame.Rect(x, y, larg, 74)
                choisi = (i, j) == (self.ligne, self.col)
                actif = touche == "MAJ" and self.majuscules
                style.boite(surface, rect, C.accent if choisi else (C.survol if actif else C.carte), 12)
                libelle = {"MAJ": t("deck_maj"), "ESPACE": t("deck_espace"), "EFFACER": t("deck_effacer"),
                           "OK": "OK"}.get(touche, touche)
                style.texte(surface, libelle, rect.center, 28 if not speciale else 22,
                            style.rgb("#ffffff") if choisi else C.texte, True, "center")
                x += larg + 10
            y += 84

    def aides_barre(self):
        t = self.appli.t
        return [("A", t("deck_taper")), ("X", t("deck_effacer")), ("Y", t("deck_espace")), ("LB", t("deck_maj")),
                ("START", "OK"), ("B", t("annuler"))]
