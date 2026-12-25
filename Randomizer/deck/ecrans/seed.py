"""Ma seed : résumé, puis trois ou quatre vues (gauche / droite pour changer) :
  Indices  où est tel objet important ? cette pièce cache-t-elle quelque chose ? (A révèle une ligne à la fois)
  Objets, Ennemis, et Pièces et portes si la seed les mélange : tous les changements, lieu par lieu (masqués tant qu'on ne
  les a pas demandés), couleur par famille."""
import json

from appli import systeme, theme

from .. import style
from ..elements import Action, Element, Section, Selecteur, Texte
from ..moteur import Page
from ..style import C


class LigneRevelable(Element):
    """Ligne d'indice : texte à gauche, réponse cachée à droite ; A la révèle."""
    navigable = True

    def __init__(self, gauche, reponse, couleur_gauche=None, couleur_reponse=None):
        super().__init__()
        self.gauche, self.reponse, self.cg, self.cr = gauche, reponse, couleur_gauche, couleur_reponse
        self.vue = False

    def hauteur(self, largeur):
        return 62

    def dessiner(self, surface, rect, choisi):
        style.texte(surface, self.gauche, (rect.x + 28, rect.centery), 25, self.cg or C.texte, True, "midleft")
        if self.vue:
            style.texte(surface, self.reponse, (rect.right - 28, rect.centery), 23, self.cr or C.accent, True,
                        "midright")
        else:
            style.texte(surface, "• • •", (rect.right - 28, rect.centery), 25, C.grise, True, "midright")

    def action(self, nom, appli):
        if nom == "a" and not self.vue:
            self.vue = True
            appli.son("bascule")
            return True
        return False

    def aides(self, appli):
        return [] if self.vue else [("A", appli.t("deck_reveler"))]


class LigneSpoiler(Element):
    """Lieu (salle par son nom BhdTool) à gauche ; « avant → après » à droite, après en couleur de sa famille."""
    navigable = True

    def __init__(self, lieu, avant, apres, couleur):
        super().__init__()
        self.lieu, self.avant, self.apres, self.couleur = lieu, avant, apres, couleur

    def hauteur(self, largeur):
        return 80 if self._une_ligne(largeur) else 116

    def _une_ligne(self, largeur):
        return style.largeur_texte(self.avant, 25) + style.largeur_texte(self.apres, 25, True) + 120 <= largeur

    def dessiner(self, surface, rect, choisi):
        style.texte(surface, self.lieu, (rect.x + 28, rect.y + 10), 20, C.discret)
        y = rect.y + (38 if self._une_ligne(rect.width) else 74)               # trop long : l'arrivée sur sa propre ligne
        r = style.texte(surface, self.apres, (rect.right - 28, y), 25, self.couleur, True, "topright")
        style.texte(surface, "→", (r.x - 16, y), 25, C.grise, False, "topright")
        style.texte(surface, self.avant, (rect.x + 28, rect.y + 38), 25, C.doux)


class Seed(Page):
    titre = "nav_seed"
    icone = "seed"

    def sous_titre(self):
        return self.appli.t("deck_seed_sous")

    def construire(self):
        self.vue = "indices"
        self.devoilees = set()
        self.cle = None
        self.elements = [Texte(lambda: self.appli.t("recherche_jeu"), 24)]

    def montrer(self):
        self.appli.avec_generateur(lambda gen: self._remplir(gen, force=True))

    def tic(self, dt):
        gen = getattr(self.appli, "gen", None)
        if gen and self.appli.page() is self:
            self._remplir(gen)

    def _seed(self):
        """(titre, seed) : dernière seed générée, sinon celle installée dans le jeu."""
        a = self.appli
        if getattr(a, "derniere_seed", None):
            return a.t("spoiler_genere"), a.derniere_seed
        s = a.etat.seed
        cache = getattr(self, "_seed_cache", None)
        if cache is not None and cache[0] == s:                # relu seulement quand la seed installée change
            return cache[1]
        self._seed_cache = (s, self._lire_installee(s))
        return self._seed_cache[1]

    def _lire_installee(self, s):
        a = self.appli
        if not s:
            return None, None
        base = f"seed_{s[0]}{'_armes' if s[1] else ''}"
        fichiers = [d / f"{base}{suffixe}.json" for d in (systeme.DOSSIER_SEEDS, systeme.RANDOMIZER / "seeds")
                    for suffixe in ("", "_bonus")]
        fichiers = [f for f in fichiers if f.exists()]
        if fichiers:
            try:
                return a.t("spoiler_installe"), json.loads(max(fichiers, key=lambda f: f.stat().st_mtime)
                                                           .read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
        return None, None

    def _remplir(self, gen, force=False):
        a, t = self.appli, self.appli.t
        titre, seed = self._seed()
        cle = (id(seed), seed and seed.get("graine"), self.vue, self.vue in self.devoilees, a.langue)
        if cle == self.cle and not force:
            return
        nav_avant = self.choix
        self.cle = cle
        el = []
        if not seed:
            el.append(Texte(t("spoiler_aucun"), 24, C.doux))
            self.elements = el
            return
        el.append(Section(titre))
        vues = [("indices", t("onglet_indices")), ("spoiler", t("onglet_objets")), ("ennemis", t("carte_ennemis"))] + (
            [("portes", t("onglet_pieces"))] if seed.get("portes") else [])
        if self.vue not in [v for v, _ in vues]:
            self.vue = "indices"
        for ligne in gen.resume_spoiler(seed, a.langue, ("objets",) if self.vue in ("indices", "spoiler") else (self.vue,)):
            el.append(Texte(ligne, 23, C.texte))
        el.append(Selecteur(lambda: t("deck_vue"), vues,
                            lambda: self.vue, self._changer_vue))
        if self.vue == "indices":
            importants = gen.objets_importants(seed)
            if not importants:
                el.append(Texte(t("indices_aucun"), 22, C.discret))
            else:
                objets, pieces = gen.indices(seed, a.langue)
                if objets:
                    el.append(Section(t("carte_indices_objets")))
                    for v in objets:
                        famille = theme.FAMILLES.get(v[3]) if len(v) > 3 and v[3] else None
                        el.append(LigneRevelable(v[0], f"{v[1]}  ·  {v[2]}",
                                                 style.rgb(famille) if famille else None))
                el.append(Section(t("carte_indices_pieces")))
                for lieu, _, important in pieces:
                    el.append(LigneRevelable(lieu, t("indice_important" if important else "indice_rien"),
                                             couleur_reponse=C.ambre if important else C.discret))
        elif self.vue == "ennemis" and not seed.get("ennemis"):
            el.append(Texte(t("seed_sans_ennemis"), 22, C.discret))
        else:
            if self.vue not in self.devoilees:
                el.append(Texte(t("spoiler_masque_vue", titre=titre), 22, C.discret))
                el.append(Action(t("afficher_spoiler"), self._montrer_spoiler, genre="primaire"))
            else:
                for p, n, avant, apres, famille in gen.lignes_spoiler(seed, a.langue):
                    if {"ennemi": "ennemis", "porte": "portes"}.get(famille, "spoiler") != self.vue:
                        continue
                    couleur = style.rgb(theme.FAMILLES["meme"]) if avant == apres else \
                        style.rgb(theme.FAMILLES.get(famille, "#eef0f4"))
                    el.append(LigneSpoiler(f"{p} · {n}" if n else p, avant, apres, couleur))
        self.elements = el
        self.choix = min(nav_avant, max(0, len(self.navigables()) - 1))

    def _changer_vue(self, vue):
        self.vue = vue

    def _montrer_spoiler(self):
        self.devoilees.add(self.vue)
        self.choix = 0

    def aides(self):
        return [("LT", ""), ("RT", self.appli.t("deck_defiler"))] if len(self.navigables()) > 6 else []
