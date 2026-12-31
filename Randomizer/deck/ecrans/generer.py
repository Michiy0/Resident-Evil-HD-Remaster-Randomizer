"""Générer une seed, en onglets (Jojo, 22/12/2026) : LT / RT passent d'un onglet à l'autre. « Partie » : personnage,
partie, préréglage, graine ; puis les options rangées comme dans l'appli ordinateur. X génère et installe depuis
n'importe quel onglet. Les sous-listes (armes, clés, objets d'énigme, armes bonus, ennemis) s'ouvrent en plein écran."""
import math

import pygame

import textes as _textes

from appli import systeme

from .. import choix as ch
from ..elements import BLANC, Action, Element, Interrupteur, Section, Selecteur, Texte
from ..moteur import HAUT_BARRE, Page
from ..style import C, HAUTEUR, LARGEUR
from .. import style

# (nom court de l'onglet, titre, sections de appli.modele) ; « Chaos » en réunit deux, comme l'appli ordinateur
ONGLETS = (("deck_onglet_partie", "carte_partie", ()), ("carte_armes_malle", "carte_armes_malle", ("carte_armes", "carte_retirer")),
           ("deck_onglet_cles", "carte_cles", ("carte_cles",)),
           ("carte_chaos", "carte_chaos", ("carte_fous", "carte_fun")),
           ("carte_ennemis", "carte_ennemis", ("carte_ennemis",)), ("carte_portes", "carte_portes", ("carte_portes",)))
Y_ONGLETS, H_ONGLETS = 94, 50
ALPHA = ("carte_ennemis", "carte_portes")
COULEURS_DIFF = {"Très facile": "ok", "Facile": "lien", "Normal": "ambre", "Difficile": "danger"}


class Resume(Element):
    """Carte « votre seed » : initiale du personnage, personnage, partie, nombre d'options, graine."""

    def __init__(self, page):
        super().__init__()
        self.page = page

    def hauteur(self, largeur):
        return 100

    def dessiner(self, surface, rect, choisi):
        a, m = self.page.appli, self.page.m
        t = a.t
        style.boite(surface, rect, C.panneau, 20, C.bord)
        perso = m.personnage.get()
        style.pastille(surface, (rect.x + 52, rect.centery), 31, C.accent_fond)
        style.texte(surface, perso[0], (rect.x + 52, rect.centery), 32, C.accent, True, "center")
        style.texte(surface, perso.upper(), (rect.x + 100, rect.y + 16), 32, C.texte, True)
        type_, diff = m.choix_partie.get().split(":", 1)
        couleur = getattr(C, COULEURS_DIFF.get(diff, "texte"))
        style.texte(surface, f"{t('diff_' + diff)}  ·  {t('partie_ufp' if type_ == 'ufp' else 'partie_nouvelle')}",
                    (rect.x + 100, rect.y + 58), 22, couleur, True)
        style.texte(surface, self.page.texte_actives(len(m.actives())),
                    (rect.right - 28, rect.y + 18), 22, C.doux, False, "topright")
        style.texte(surface, f"{t('graine')} {m.graine.get()}", (rect.right - 28, rect.y + 54), 25, C.accent, True,
                    "topright")


class Progression(Page):
    """Fenêtre pendant la création de la seed (Jojo, 22/12/2026 : sans elle, on croyait que rien ne se passait et on
    appuyait encore) : étape en cours et barre. Prend tous les boutons et le tactile sans rien en faire ; fermée par
    fermer_apres, qui la laisse au moins le temps d'être vue."""
    plein_ecran = True
    VISIBLE = .8                                       # secondes, au moins

    def construire(self):
        self.etape, self.fraction, self.barre = "lecture", 0.0, 0.0
        self.zones, self.debut = [], self.appli.temps

    def avancer(self, etape, fraction):
        """(fil de la génération) simples valeurs, relues à chaque image."""
        self.etape, self.fraction = etape, fraction

    def recevoir(self, nom):
        return True

    def aides_barre(self):
        return []

    def finie(self):
        return self.appli.temps - self.debut >= self.VISIBLE and self.barre > .985

    def dessiner(self, surface, dx=0):
        t = self.appli.t
        # la barre va vers l'étape atteinte, puis avance doucement pendant une étape longue (jamais jusqu'à la suivante)
        plafond = {"lecture": self.fraction + .38, "melange": .96, "fin": 1.0}[self.etape]
        vise = max(self.fraction, self.barre + (plafond - self.barre) * min(1, self.appli.dt * .8))
        self.barre += (max(vise, self.barre) - self.barre) * min(1, self.appli.dt * 12)
        if self.etape == "fin":
            self.barre = min(1, self.barre + self.appli.dt * 2)
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 185))
        surface.blit(voile, (0, 0))
        cadre = pygame.Rect(0, 0, 760, 220)
        cadre.center = (LARGEUR // 2, (HAUTEUR - HAUT_BARRE) // 2)
        style.boite(surface, cadre, C.panneau, 24, C.bord)
        style.texte(surface, t("generation"), (cadre.x + 44, cadre.y + 34), 34, C.texte, True)
        style.texte(surface, t("deck_etape_" + self.etape), (cadre.x + 44, cadre.y + 94), 23, C.doux)
        style.texte(surface, f"{round(self.barre * 100)} %", (cadre.right - 44, cadre.y + 94), 23, C.doux, True,
                    "topright")
        piste = pygame.Rect(cadre.x + 44, cadre.y + 146, cadre.width - 88, 18)
        style.boite(surface, piste, C.carte, 9)
        style.boite(surface, pygame.Rect(piste.x, piste.y, max(18, round(piste.width * self.barre)), 18), C.accent, 9)


class Generer(Page):
    titre = "deck_generer"
    icone = "generer"
    ONGLETS = ONGLETS                              # redéfinis par la page du .yaml Archipelago (yaml_archipelago.py)

    def titre_affiche(self):
        return self.appli.t("deck_generer")

    sans_repetition = ("lt", "rt")                 # gâchette tenue : un seul onglet à la fois

    def dessiner_en_tete(self, surface, dx):
        t = self.appli.t
        x0, largeur = self.colonne()
        x0, x1 = x0 + dx, x0 + dx + largeur
        self.dessiner_titre(surface, x0, x1)
        self.zones_onglets = []
        if self.m is None:
            return
        cy = Y_ONGLETS + H_ONGLETS // 2
        gauche = x0 + style.glyphe(surface, "LT", (x0 + 29, cy), 40) + 14
        droite = x1 - 58 - 14
        style.glyphe(surface, "RT", (x1 - 29, cy), 40)
        noms, ecart = [t(o[0]) for o in self.ONGLETS], 6
        taille = next((k for k in (23, 21, 19, 17) if sum(style.largeur_texte(n, k, True) for n in noms)
                       + 24 * len(noms) + ecart * (len(noms) - 1) <= droite - gauche), 16)
        larges = [style.largeur_texte(n, taille, True) for n in noms]
        marge = (droite - gauche - ecart * (len(noms) - 1) - sum(larges)) / len(noms)     # la place en trop, partagée
        x = gauche
        for i, nom in enumerate(noms):
            r = pygame.Rect(round(x), Y_ONGLETS, round(larges[i] + marge), H_ONGLETS)
            choisi = i == self.ici
            style.boite(surface, r, C.accent if choisi else C.carte, 14)
            style.texte(surface, nom, r.center, taille, BLANC if choisi else C.doux, True, "center")
            if not choisi and self.nombre_actives(i):                    # des options sont actives dans cet onglet
                style.pastille(surface, (r.right - 11, r.y + 11), 4, C.accent)
            self.zones_onglets.append(r)
            x += larges[i] + marge + ecart

    def dessiner_titre(self, surface, x0, x1):
        style.texte(surface, self.appli.t("deck_generer_titre"), (x0, 24), 42, C.texte, True)
        if self.m is not None and self.ici:            # déjà écrit dans la carte de l'onglet « Partie »
            style.texte(surface, self.texte_actives(len(self.m.actives())), (x1, 40), 23, C.doux, False, "topright")

    def haut_liste(self):
        return Y_ONGLETS + H_ONGLETS + 12

    def toucher(self, pos):
        i = next((i for i, r in enumerate(self.zones_onglets) if r.collidepoint(pos)), None)
        if i is None and abs(pos[1] - Y_ONGLETS - H_ONGLETS // 2) <= H_ONGLETS // 2 and self.zones_onglets:
            i = self.ici + (-1 if pos[0] < self.zones_onglets[0].x else 1)                # LT ou RT touché
        if i is None:
            return False
        self.aller_onglet(i)
        return True

    def aller_onglet(self, i):
        if i == self.ici or not 0 <= i < len(self.ONGLETS):
            self.appli.son("bord")
            return
        cle, a = self.ONGLETS[i][1], self.appli
        acceptees = a.__dict__.setdefault("alpha_acceptees", set())
        if cle in ch.ALERTE_ALPHA and cle not in acceptees and a.prefs.get("alerte_alpha_" + cle) != "1":
            plus, fin = [False], a.temps + ch.ALERTE_SECONDES       # en alpha : accord demandé, une fois par lancement

            def accepter():
                acceptees.add(cle)
                if plus[0]:
                    a.prefs.set("alerte_alpha_" + cle, "1")
                self.aller_onglet(i)

            def continuer():                           # secondes restantes comptées sur le bouton
                reste = math.ceil(fin - a.temps)
                return a.t("alerte_alpha_oui") + (f" ({reste})" if reste > 0 else "")
            d = a.dialogue(a.t("alerte_alpha_titre", nom=a.t(cle)), a.t("alerte_alpha"),
                           [(continuer, accepter, "danger"), (a.t("alerte_alpha_non"), None, "annuler")])
            d.elements[0].actif = lambda: a.temps >= fin
            d.elements.insert(1, Interrupteur(a.t("alerte_alpha_plus"), lambda: plus[0], lambda v: plus.__setitem__(0, v)))
            d.garder(0.4)
            return
        self.places[self.ici] = self.choix
        self.ici = i
        self.elements = self.contenus[i]
        self.choix, self.defilement, self.defilement_vise, self.cadre = self.places.get(i, 0), 0.0, 0.0, None
        self.appli.son("onglet")

    def recevoir(self, nom):
        if nom in ("lt", "rt") and self.m is not None:
            self.aller_onglet(self.ici + (1 if nom == "rt" else -1))
            return True
        return super().recevoir(nom)

    def construire(self):
        self.m = None
        self.en_cours = False
        self.ici, self.places, self.zones_onglets = 0, {}, []          # onglet, ligne choisie de chacun
        self.elements = [Texte(lambda: self.appli.t("recherche_jeu"), 24)]

    def montrer(self):
        if self.m is None:
            self.appli.avec_generateur(self._pret)
        elif not self.ennemis_occupe and self.appli.etat.trouve:
            self._lire_ennemis()

    def _pret(self, gen):
        self.gen = gen
        self.m = ch.Modele(None, gen)
        self.m.fichiers_ennemis_ok = False
        self._remplir()

    # ------------------------------------------------------------------ éléments
    def _remplir(self):
        a, t, m = self.appli, self.appli.t, self.m
        el = [Resume(self),
              Action(lambda: t("generation") if self.en_cours else t("generer"), self.generer, genre="primaire",
                     actif=lambda: not self.en_cours, aide=lambda: t("deck_generer")),
              Interrupteur(lambda: t("installer_seed_case"), m.installer.get, m.installer.set),
              Section(lambda: t("carte_partie")),
              Selecteur(lambda: t("deck_personnage"), [("Chris", "Chris"), ("Jill", "Jill")], m.personnage.get,
                        m.personnage.set),
              Selecteur(lambda: t("deck_partie"),
                        lambda: [(v, t("partie_" + v)) for v in ("nouvelle", "ufp") if self._difficultes(v)],
                        lambda: self._partie()[0], self._ecrire_type,
                        note=lambda: t("note_partie_ufp" if m.ufp else "deck_note_nouvelle")),
              Selecteur(lambda: t("difficulte"), lambda: [(d, t("diff_" + d)) for d in self._difficultes()],
                        lambda: m.difficulte, lambda d: m.choix_partie.set(f"{self._partie()[0]}:{d}"),
                        note=lambda: t("note_difficulte"), couleur=self._couleur_partie),
              Selecteur(lambda: t("prereglages"), self._presets, self._preset_lu, self._preset_ecrit)]
        for o in ch.SECTIONS["carte_partie"]:
            el.append(self._option(o))
        el.append(Interrupteur(lambda: t("cle_placard"), m.cle_placard.get, m.cle_placard.set,
                               note=lambda: t("note_cle_placard_portes" if m.cle_placard_cachee else "note_cle_placard_ufp" if m.ufp
                                                else "note_cle_placard"),
                               actif=lambda: not m.ufp and not m.cle_placard_cachee))
        el.append(Section(lambda: t("graine")))
        el.append(Action(lambda: t("deck_nouvelle_graine"), self.nouvelle_graine, valeur=lambda: m.graine.get(),
                         note=lambda: t("deck_graine_note"), aide=lambda: t("au_hasard")))
        self.contenus = [el] + [self.elements_onglet(i) for i in range(1, len(self.ONGLETS))]
        self.elements = self.contenus[self.ici]

    # --- onglets d'options
    def options_de(self, section):
        return ch.SECTIONS[section]

    def a_liste(self, o):
        return bool(o.liste)

    def note_de(self, o):
        return o.note

    def texte_actives(self, n):
        t = self.appli.t
        return t("deck_aucune_option") if n == 0 else t("option_active" if n == 1 else "options_actives", n=n)

    def nombre_actives(self, i):
        actives = self.m.actives()
        return sum(1 for s in self.ONGLETS[i][2] for o in self.options_de(s) if o.var in actives)

    def elements_onglet(self, i):
        m, t = self.m, self.appli.t
        _, titre, sections = self.ONGLETS[i]
        el = []
        for section in sections:
            cle = section if len(sections) > 1 and section != "carte_armes" else titre
            el.append(Section(lambda c=cle: t(c) + ("  · ALPHA" if c in ALPHA else "")))
            if section == "carte_retirer":
                el.append(Texte(lambda: t("note_retirer")))
            for o in self.options_de(section):
                el.append(self._option(o))
                if o.liste == "niveau":                  # niveau des portes : un choix, expliqué en dessous
                    el.append(Selecteur(lambda: t("portes_niveau"), lambda: [(n, t(f"niveau_{n}")) for n in (
                        "facile", "normal", "difficile")], m.portes_niveau.get, m.portes_niveau.set,
                        note=lambda: t("note_niveau_" + m.portes_niveau.get()),
                        si=lambda: m.vars["portes"].get() and m.disponible("portes")))
                elif self.a_liste(o):
                    el.append(Action(lambda o=o: "      " + t(o.texte), lambda o=o: self.ouvrir_liste(o),
                                     valeur=lambda o=o: self._compte_liste(o), aide=lambda: t("deck_ouvrir"),
                                     si=lambda o=o: m.vars[o.var].get() and m.disponible(o.var)))
            if section == "carte_ennemis":
                el += self._fichiers_ennemis()
        return el

    def _option(self, o):
        m, t = self.m, self.appli.t
        a_venir = m.a_venir(o)
        note = (lambda: t("note_arme_depart_jill" if m.personnage.get() == "Jill" else "note_arme_depart")) \
            if o.var == "arme_depart" else ((lambda: t(self.note_de(o))) if o.note and not a_venir else None)
        texte = (lambda: t(o.texte) + (f"  · {t('a_venir')}" if a_venir else ""))
        return Interrupteur(texte, m.vars[o.var].get, lambda v, n=o.var: self._regler(n, v), note=note,
                            actif=lambda: m.disponible(o.var), ton=o.ton,
                            si=lambda: not o.perso or o.perso == m.personnage.get())

    def _regler(self, nom, valeur):
        self.m.vars[nom].set(valeur)
        self.m.preset_choisi = None

    # Type de partie et difficulté : deux lignes (Jojo, 22/12/2026), une seule valeur « type:difficulté » dans le modèle
    def _partie(self):
        return self.m.choix_partie.get().split(":", 1)

    def _difficultes(self, type_=None):
        """Difficultés proposées pour ce type de partie (celui choisi par défaut) et ce personnage."""
        type_ = type_ or self._partie()[0]
        return [nom for nom, _ in ch.DIFFICULTES[type_]
                if f"{type_}:{nom}" in ch.DIFFICULTES_DISPO[self.m.personnage.get()]]

    def _ecrire_type(self, type_):
        """Garde la difficulté si elle existe aussi dans ce type de partie ; sinon la plus haute (Difficile n'existe
        qu'avec « Une fois de plus »)."""
        noms = self._difficultes(type_)
        self.m.choix_partie.set(f"{type_}:{self.m.difficulte if self.m.difficulte in noms else noms[-1]}")

    def _presets(self):
        t = self.appli.t
        return [(None, t("aucun_prereglage"))] + [(("integre", k), t(k)) for k in ch.PRESETS] + \
            [(("perso", n), n) for n in ch.presets_perso()]

    def _preset_lu(self):
        return self.m.preset_choisi

    def _preset_ecrit(self, valeur):
        m = self.m
        if valeur is None:
            pass
        elif valeur[0] == "integre":
            m.appliquer_preset(valeur[1])
        else:
            d = ch.presets_perso().get(valeur[1])
            if d:
                m.appliquer_instantane(d)
        m.preset_choisi = valeur

    def _compte_liste(self, o):
        cases = self._cases(o.liste)
        n = sum(1 for _, v, actif in cases if actif and v.get())
        return self.appli.t("deck_lignes_cochees", n=n, total=sum(1 for c in cases if c[2]))

    def _couleur_partie(self):
        diff = self.m.choix_partie.get().split(":", 1)[1]
        return getattr(C, COULEURS_DIFF.get(diff, "texte"))

    def nouvelle_graine(self):
        self.m.graine.set(str(self.gen.tirer_graine()))

    def aides(self):
        if self.m is None:
            return []
        return [("X", self.appli.t("deck_generer")), ("Y", self.appli.t("au_hasard"))]

    def action(self, nom):
        if self.m is None:
            return False
        if nom == "x":
            self.generer()
            return True
        if nom == "y":
            self.nouvelle_graine()
            self.appli.son("bascule")
            return True
        return False

    # ------------------------------------------------------------------ sous-listes
    def _cases(self, nom):
        """[(texte, variable, actif)] de la sous-liste, selon le personnage (comme l'appli ordinateur)."""
        import logique_cles
        t, m, gen = self.appli.t, self.m, self.gen
        langue, perso = self.appli.langue, m.personnage.get()
        if nom == "armes":
            return [(t(cle) + ("" if ident else f" · {t('a_venir')}"), m.armes_cochees[cle], ident is not None)
                    for cle, ident, p in gen.ARMES if p in (None, perso)]
        if nom == "bonus":
            return [(t(cle), m.bonus_coches[ident], True) for cle, ident, _ in gen.ARMES_BONUS]
        if nom == "autodefense":
            return [(t(f"legende_{gen.FAMILLES_LEGENDE[f]}"), v, True) for f, v in m.autodefense_coches.items()]
        if nom == "ennemis":
            return [(t(cle), m.ennemis_coches[ident], True) for cle, ident, _ in gen.ENNEMIS_CHOIX]
        choix = logique_cles.CLES_CHOIX if nom == "cles" else logique_cles.ENIGMES_CHOIX
        cochees = m.cles_cochees if nom == "cles" else m.enigmes_cochees
        cases, mo = [], False
        for ident, suffixe in choix:
            if logique_cles.OBJETS_PERSONNAGE.get(ident, perso) != perso:
                continue
            if suffixe == "vieilles":
                cases.append((gen.nom_objet(44, langue) + " ×5", cochees[ident], True))
                cases += [("      " + t(f"vieille_{p}"), m.vieilles_cochees[p], True) for p in ch.VIEILLES_CLES]
            elif suffixe == "mo":
                if not mo:
                    mo = True
                    cases.append((gen.nom_objet(93, langue), m.disques_mo, True))
                    cases += [("      " + t(f"disque_mo_{i}"), cochees[i], True) for i in ch.DISQUES_MO]
            else:
                texte = gen.nom_objet(ident, langue)
                if suffixe == "epee":
                    texte = f"{gen.nom_objet(45, langue)} ({texte})"
                elif suffixe:
                    texte += f" {suffixe}"
                cases.append((texte, cochees[ident], True))
        return cases

    def ouvrir_liste(self, o):
        from .liste import ListeCases
        if o.liste == "ennemis":
            self.appli.ouvrir(ListeCases(self.appli, self.appli.t(o.texte), self._reglages_ennemis()))
            return
        self.appli.ouvrir(ListeCases(self.appli, self.appli.t(o.texte),
                                     [Interrupteur(texte, v.get, v.set, actif=lambda a=actif: a)
                                      for texte, v, actif in self._cases(o.liste)]))

    def _reglages_ennemis(self):
        """Chaque ennemi : sa case, puis sa fréquence (0 à 100 %) ou, pour Lisa et Tyrant, leur nombre dans la seed."""
        t, m, gen = self.appli.t, self.m, self.gen
        hasard = [("hasard", t("ennemis_hasard"))]
        frequences = [(str(n), f"{n} %") for n in range(0, 101, 5)] + hasard
        nombres = [(str(n), str(n)) for n in range(1, gen.melange_ennemis.NOMBRE_MAX + 1)] + hasard
        lignes = []
        for cle, ident, _ in gen.ENNEMIS_CHOIX:
            coche = m.ennemis_coches[ident]
            lignes.append(Interrupteur(t(cle), coche.get, coche.set, note=t("note_ennemis_types")))
            for variables, choix, nom, note in ((m.ennemis_frequences, frequences, "deck_frequence", "note_ennemis_types"),
                                                (m.ennemis_nombres, nombres, "deck_nombre", "note_ennemis_nombres")):
                if ident in variables:
                    lignes.append(Selecteur("      " + t(nom), choix, variables[ident].get, variables[ident].set,
                                            note=t(note), si=coche.get))
        lignes.append(Action(t("ennemis_depart"), m.ennemis_depart))
        return lignes

    # ------------------------------------------------------------------ fichiers des ennemis
    def _fichiers_ennemis(self):
        """Extraits du jeu du joueur, comme l'appli ordinateur (fichiers_ennemis.py) ; sans eux, l'option est grisée."""
        a, t, m = self.appli, self.appli.t, self.m
        self.ennemis_lus, self.ennemis_etat, self.ennemis_occupe = None, None, False     # dossier lu, (présents, total)
        self.ennemis_fait = (0, 0)
        libre = lambda: a.etat.trouve and not self.ennemis_occupe and bool(self.ennemis_etat)      # noqa: E731

        def texte():
            if self.ennemis_occupe:
                return t("ennemis_en_cours", n=self.ennemis_fait[0], total=self.ennemis_fait[1] or "…")
            if not a.etat.trouve:
                return t("dossier_introuvable")
            n, total = self.ennemis_etat or (0, 0)
            return t("ennemis_etat_absent") if not n else t("ennemis_etat_ok", n=n) if n >= total else \
                t("ennemis_etat_partiel", n=n, total=total)

        def couleur():
            n, total = self.ennemis_etat or (0, 0)
            return C.doux if self.ennemis_occupe or not n else C.ok if n >= total else C.ambre
        return [Texte(lambda: t("note_ennemis_provisoire"), 21, lambda: C.ambre,
                      si=lambda: m.vars["ennemis"].get() and m.disponible("ennemis")),
                Section(lambda: t("ennemis_fichiers_titre")),
                Texte(texte, 24, couleur, gras=True),
                Action(lambda: t("ennemis_extraire"), self.extraire_ennemis, note=lambda: t("ennemis_fichiers_note"),
                       genre=lambda: "normal" if m.fichiers_ennemis_ok else "primaire",
                       actif=lambda: libre() and self.ennemis_etat[0] < self.ennemis_etat[1]),
                Action(lambda: t("ennemis_retirer"), self.retirer_ennemis, genre="danger",
                       actif=lambda: libre() and self.ennemis_etat[0] > 0)]

    def _lire_ennemis(self):
        """Des milliers de fichiers à vérifier : dans un fil."""
        dossier = self.ennemis_lus = self.appli.etat.dossier

        def fin(r):
            if dossier == self.appli.etat.dossier and not self.ennemis_occupe:
                self.ennemis_etat = None if isinstance(r, Exception) else r
                n, total = self.ennemis_etat or (0, 1)
                self.m.fichiers_ennemis_ok = n >= total
        self.appli.executer(systeme.etat_fichiers_ennemis, fin, dossier)

    def _sur_ennemis(self, travail, message):
        """travail(dossier) dans un fil, option grisée pendant ce temps ; message(résultat) à la fin."""
        a, t = self.appli, self.appli.t
        if systeme.jeu_lance():
            a.toast(t("install_jeu_lance"), "danger")
            return
        self.ennemis_occupe, self.ennemis_fait, self.m.fichiers_ennemis_ok = True, (0, 0), False

        def fin(r):
            self.ennemis_occupe = False
            if isinstance(r, systeme.JeuLance):
                a.toast(t("install_jeu_lance"), "danger")
            elif isinstance(r, Exception):
                a.toast(str(r), "danger")
            else:
                a.toast(*message(r))
            self._lire_ennemis()
        a.executer(travail, fin, a.etat.dossier)

    def extraire_ennemis(self):
        t = self.appli.t

        def progres(n, total):                         # (fil) simples valeurs, relues à chaque image
            self.ennemis_fait = (n, total)
        self._sur_ennemis(lambda d: systeme.installer_fichiers_ennemis(d, progres),
                          lambda r: (t("ennemis_erreurs", n=len(r["erreurs"])), "alerte") if r["erreurs"] else
                          (t("ennemis_extraits", n=r["crees"]), "ok"))

    def retirer_ennemis(self):
        a, t = self.appli, self.appli.t
        a.dialogue(t("ennemis_retirer"), t("ennemis_confirmer_retirer"),
                   [(t("ennemis_retirer"), lambda: self._sur_ennemis(systeme.retirer_fichiers_ennemis,
                                                                     lambda n: (t("ennemis_retires", n=n), "ok")), "danger"),
                    (t("annuler"), None, "annuler")])

    # ------------------------------------------------------------------ génération
    def tic(self, dt):
        if self.m is not None and not self.ennemis_occupe and self.appli.etat.trouve and \
                self.ennemis_lus != self.appli.etat.dossier:       # jeu trouvé après coup, ou autre dossier choisi
            self._lire_ennemis()
        if getattr(self, "suite", None) and self.fenetre.finie():
            suite, self.suite = self.suite, None
            suite()

    def generer(self):
        a, t, m = self.appli, self.appli.t, self.m
        if self.en_cours:
            return
        try:
            graine = int(str(m.graine.get()).strip())
            assert graine >= 0
        except (ValueError, AssertionError):
            a.toast(t("graine_invalide"), "alerte")
            return
        if m.installer.get():
            if not a.etat.trouve:
                a.toast(t("dossier_introuvable"), "alerte")
                return
            if systeme.jeu_lance():
                a.toast(t("install_jeu_lance"), "danger")
                return
            if m.vars["visibles"].get() and a.etat.releve:
                def desactiver():
                    systeme.ecrire_ini(a.etat.dossier, "Releve", None)
                    self._lancer(graine)
                a.dialogue(t("alerte_releve_titre"), t("alerte_releve"),
                           [(t("alerte_releve_desactiver"), desactiver, "primaire"),
                            (t("alerte_releve_garder"), lambda: self._lancer(graine), "normal")])
                return
        self._lancer(graine)

    def _lancer(self, graine):
        a, t, m, gen = self.appli, self.appli.t, self.m, self.gen
        donnees = systeme.ressource(gen.FICHIER_PAR_DEFAUT)
        if not donnees:
            a.toast(t("donnees_absentes", fichier=gen.FICHIER_PAR_DEFAUT), "danger")
            return
        self.en_cours = True
        self.fenetre, self.suite = Progression(a), None
        a.dialogues.append(self.fenetre)               # bloque tout, dès maintenant
        messages, spoiler = [], []
        if m.vars["armes"].get() and not m.armes_choisies():
            messages.append(_textes.Msg("aucune_arme"))
        systeme.DOSSIER_SEEDS.mkdir(parents=True, exist_ok=True)
        arguments, installer = m.arguments(), m.installer.get()
        a.son("ok")

        def travail():
            return gen.produire(graine, m.vars["armes"].get(), donnees, systeme.DOSSIER_SEEDS, installer,
                                a.etat.dossier or None, messages.append, langue=a.langue,
                                dire_spoiler=spoiler.append, messages_differes=True, avancer=self.fenetre.avancer,
                                **arguments)

        def fin(ok):
            self.fenetre.avancer("fin", 1.0)
            self.suite = lambda: conclure(ok)          # la barre finit d'abord (tic)

        def conclure(ok):
            a.fermer_dialogue(self.fenetre)
            self.en_cours = False
            if isinstance(ok, Exception):
                messages.append(_textes.Msg("erreur", e=ok))
                ok = False
            seed = spoiler[0] if spoiler else None
            a.derniere_seed = seed
            lignes = gen.resume_spoiler(seed, a.langue) if seed and ok else []
            texte = "\n".join(lignes) if ok else "\n".join([t("echec_generation")] +
                                                          [_textes.rendre(x, a.langue) for x in messages[-3:]])
            boutons = [(t("nav_seed"), lambda: a.aller(2), "primaire"), ("OK", None, "normal")] if ok else \
                [("OK", None, "normal")]
            a.dialogue(t("deck_seed_prete") if ok else t("echec_generation"), texte, boutons).garder(.6)
            a.son("ok" if ok else "refus")
            a.rafraichir_etat()
        a.executer(travail, fin)
