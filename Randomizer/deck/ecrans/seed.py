"""Ma seed : résumé, puis trois ou quatre vues (gauche / droite pour changer) :
  Indices  où est tel objet important ? cette pièce cache-t-elle quelque chose ? (A révèle une ligne à la fois)
  Objets, Ennemis, et Pièces et portes si la seed les mélange : tous les changements, lieu par lieu (masqués tant qu'on ne
  les a pas demandés), couleur par famille.
  Pièces et portes : recherche de chemin d'une pièce à une autre, comme dans l'appli ordinateur."""
import json

from appli import systeme, theme

from .. import style
from ..elements import Action, Element, Section, Selecteur, Texte
from ..moteur import Page
from ..style import C
from .pieces import ChoixPiece, zone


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


class LigneEtape(Element):
    """Une porte du chemin : où l'on est, la porte à prendre, où l'on arrive, et ce qu'il faut s'il faut quelque chose."""
    navigable = True

    def __init__(self, n, lignes):
        super().__init__()
        self.n, self.lignes = n, lignes                       # [(libellé, valeur, couleur, gras)]

    def _calculer(self, largeur):
        """(début des valeurs, [(libellé, lignes de la valeur, taille, couleur, gras)]) : une valeur trop longue est
        écrite un peu plus petit, puis coupée."""
        debut = max(style.largeur_texte(l[0], 21) for l in self.lignes) + 20
        place, lignes = largeur - 118 - debut, []
        for l, v, c, g in self.lignes:
            taille = next((n for n in range(24, 18, -1) if style.largeur_texte(v, n, g) <= place), 22)
            lignes.append((l, [v] if style.largeur_texte(v, taille, g) <= place else style.couper(v, taille, place, g),
                           taille, c, g))
        return debut, lignes

    def hauteur(self, largeur):
        return 24 + 34 * sum(len(l[1]) for l in self._calculer(largeur)[1])

    def dessiner(self, surface, rect, choisi):
        style.texte(surface, str(self.n), (rect.x + 45, rect.centery), 32, C.accent, True, "center")
        debut, lignes = self._calculer(rect.width)
        x, y = rect.x + 90, rect.y + 12
        for libelle, valeurs, taille, couleur, gras in lignes:
            style.texte(surface, libelle, (x, y + 17), 21, C.discret, False, "midleft")
            for v in valeurs:
                style.texte(surface, v, (x + debut, y + 17), taille, couleur, gras, "midleft")
                y += 34


class Seed(Page):
    titre = "nav_seed"
    icone = "seed"

    def sous_titre(self):
        return self.appli.t("deck_seed_sous")

    def construire(self):
        self.vue = "indices"
        self.devoilees = set()
        self.cle = None
        self.de = self.vers = self.graine_chemin = None      # recherche de chemin
        self.court = "simple"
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
        cle = (id(seed), seed and seed.get("graine"), self.vue, self.vue in self.devoilees, a.langue,
               self.de, self.vers, self.court)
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
            if self.vue == "portes" and self._chemin(gen, seed, el):
                pass                                         # un chemin est affiché : il remplace la liste des portes
            elif self.vue not in self.devoilees:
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

    # ------------------------------------------------------------------ recherche de chemin
    def _chemin(self, gen, seed, el):
        """Ajoute la recherche de chemin à la page ; True si un chemin est affiché."""
        a, t = self.appli, self.appli.t
        pieces = gen.pieces_chemin(seed)
        noms = dict(pieces)
        if self.graine_chemin != (seed["graine"], id(seed)):  # autre seed : sa pièce de départ, si elle est au hasard
            self.graine_chemin = seed["graine"], id(seed)
            self.de, self.vers = seed["portes"].get("depart"), None
            self.de = self.de if self.de in noms else None
            self.cle = self.cle[:-3] + (self.de, self.vers, self.court)

        def choisie(attribut, piece):
            setattr(self, attribut, piece)
            if self.de and self.vers and self.de != self.vers:
                self.choix = 4                               # le chemin est prêt : on se place sur sa première porte
            self._remplir(gen)

        def ligne(cle, attribut):
            def choisir():
                autre = noms.get(self.vers if attribut == "de" else self.de)
                a.ouvrir(ChoixPiece(a, t(cle), pieces, getattr(self, attribut), autre and zone(autre),
                                    lambda p: choisie(attribut, p)))
            return Action(t(cle), choisir, t("deck_note_chemin"), valeur=noms.get(getattr(self, attribut)) or "—",
                          aide=t("deck_choisir"))
        el += [Section(t("carte_chemin")), ligne("chemin_de", "de"), ligne("chemin_vers", "vers"),
               Selecteur(t("deck_chemin"), [("simple", t("chemin_simple")), ("court", t("chemin_court"))],
                         lambda: self.court, lambda v: setattr(self, "court", v), t("deck_note_chemin"))]
        if not (self.de and self.vers):
            el.append(Section(t("chemin_toutes")))
            return False
        etapes = gen.chemin(seed, self.de, self.vers, self.court == "court", a.langue)
        el.append(Texte(t("chemin_deja") if self.de == self.vers else t("chemin_aucun") if etapes is None else
                        t("chemin_resume", n=len(etapes), m=sum(bool(x[3]) for x in etapes)), 23, C.texte, True))
        if not etapes:
            el.append(Section(t("chemin_toutes")))
            return False
        for i, (de, porte, arrivee, besoin) in enumerate(etapes):
            el.append(LigneEtape(i + 1, [(t("col_chemin_de"), de, C.doux, False),
                                         (t("col_chemin_porte"), porte, C.texte, True),
                                         (t("col_chemin_arrivee"), arrivee, C.texte, False)] + (
                [(t("col_chemin_besoin"), besoin, style.rgb(theme.FAMILLES["cle"]), True)] if besoin else [])))
        el.append(Action(t("chemin_toutes"), self._effacer_chemin))
        return True

    def _effacer_chemin(self):
        self.vers = None
        self.choix = 2                                        # sur « Je vais à »

    def _changer_vue(self, vue):
        self.vue = vue

    def _montrer_spoiler(self):
        self.devoilees.add(self.vue)
        self.choix = 0

    def aides(self):
        return [("LT", ""), ("RT", self.appli.t("deck_defiler"))] if len(self.navigables()) > 6 else []
