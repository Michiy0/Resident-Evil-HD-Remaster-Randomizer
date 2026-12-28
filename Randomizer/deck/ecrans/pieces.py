"""Choix d'une pièce à la manette (recherche de chemin de Ma seed) : plein écran, une zone à la fois. Gauche / droite
changent de zone, A choisit la pièce, B revient. Les pièces gardent leur nom BhdTool, avec leur numéro."""
from .. import style
from ..elements import Ligne
from ..moteur import MARGE, Page
from ..style import C, LARGEUR


# zones de la liste, dans l'ordre du jeu, et les débuts de noms qu'elles réunissent (peu de zones : moins de croix à faire)
ZONES = {"Mansion": ("Mansion", "Mansion B1"), "Mansion 1F": ("Mansion 1F",), "Mansion 2F": ("Mansion 2F",),
         "Courtyard": ("Courtyard", "Courtyard 1F", "Altar"), "Courtyard B1 / B2": ("Courtyard B1", "Courtyard B2"),
         "Residence 1F": ("Residence 1F",), "Residence B1 / B2": ("Residence B1", "Residence B2"),
         "Laboratory B1 / B2": ("Laboratory", "Laboratory B1", "Laboratory B2"),
         "Laboratory B3 / B4": ("Laboratory B3", "Laboratory B4"), "Heliport": ("Heliport", "Heliport Elevator")}


def zone(nom):
    """« Mansion 1F » pour « Mansion 1F - Dining Room (104) »."""
    debut = nom.split(" - ")[0].split(" (")[0].replace("Laborartory", "Laboratory")      # faute du nom BhdTool
    return next((z for z, debuts in ZONES.items() if debut in debuts), debut)


class ChoixPiece(Page):
    plein_ecran = True

    def __init__(self, appli, titre, pieces, actuelle, zone_debut, fin):
        """pieces : [(pièce, nom)] ; actuelle : la pièce déjà choisie (ou None) ; fin(pièce)."""
        self.titre_p, self.actuelle, self.fin = titre, actuelle, fin
        self.zones = {z: [] for z in ZONES}
        for p, nom in pieces:
            self.zones.setdefault(zone(nom), []).append((p, nom))
        self.zones = {z: l for z, l in self.zones.items() if l}
        noms = list(self.zones)
        ici = next((z for z, l in self.zones.items() if any(p == actuelle for p, _ in l)), zone_debut)
        self.i = noms.index(ici) if ici in noms else 0
        super().__init__(appli)

    def construire(self):
        self.elements = []
        self.choix = 0
        self.defilement = self.defilement_vise = 0
        self.cadre = None
        for k, (p, nom) in enumerate(list(self.zones.values())[self.i]):
            ligne = Ligne(nom, "✓" if p == self.actuelle else "", couleur_droite=C.accent)
            ligne.piece = p
            self.elements.append(ligne)
            if p == self.actuelle:
                self.choix = k

    def recevoir(self, nom):
        a = self.appli
        if nom in ("gauche", "droite"):
            self.i = (self.i + (1 if nom == "droite" else -1)) % len(self.zones)
            self.construire()
            a.son("onglet")
            return True
        if nom == "a":
            piece = self.element_choisi().piece
            a.son("ok")
            a.fermer_dialogue(self)
            self.fin(piece)
            return True
        if nom == "b":
            a.son("retour")
            a.fermer_dialogue(self)
            return True
        return super().recevoir(nom)

    def aides_barre(self):
        t = self.appli.t
        return [("GAUCHEDROITE", t("deck_zone")), ("A", t("deck_choisir")), ("B", t("deck_retour"))]

    def dessiner_en_tete(self, surface, dx):
        style.texte(surface, self.titre_p, (MARGE, 28), 40, C.texte, True)
        style.texte(surface, f"‹  {list(self.zones)[self.i]}  ›", (MARGE, 80), 27, C.accent, True)
        style.texte(surface, f"{self.i + 1} / {len(self.zones)}", (LARGEUR - MARGE, 40), 28, C.doux, True, "topright")

    def dessiner(self, surface, dx=0):
        surface.fill(C.fond)
        super().dessiner(surface)
