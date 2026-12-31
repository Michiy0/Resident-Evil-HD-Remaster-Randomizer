"""Les choix du joueur, décrits UNE fois : variables, dépendances, préréglages et passage au générateur.

Dans l'appli actuelle, chaque option est écrite à quatre endroits (variable, case + note, règles de grisage,
appel à generateur_seed.produire). Ici, une ligne de OPTIONS suffit : la page Générer, le résumé, les préréglages,
le .yaml Archipelago et l'appel au générateur la lisent toutes."""
import tkinter as tk
from dataclasses import dataclass, field

import logique_cles

# Difficultés relevées (comme DIFFICULTES_DISPO de l'appli, 12/12/2026)
# Chris Expert (« Une fois de plus » seulement : pas d'Expert en nouvelle partie) : relevé complet de Nico (16/12/2026)
# Jill Normal : relevé complet de Nefer (17/12/2026)
# Jill Expert (« Une fois de plus » seulement, comme Chris) : relevé complet de Nico (18/12/2026)
# Chris Normal : relevé complet de Nefer (19/12/2026)
# Jill Facile : relevé complet d'Arver (19/12/2026)
DIFFICULTES_DISPO = {"Chris": ("nouvelle:Très facile", "ufp:Très facile", "nouvelle:Facile", "ufp:Facile",
                               "nouvelle:Normal", "ufp:Normal", "ufp:Difficile"),
                     "Jill": ("nouvelle:Très facile", "ufp:Très facile", "nouvelle:Facile", "ufp:Facile", "nouvelle:Normal", "ufp:Normal",
                              "ufp:Difficile")}
DIFFICULTES = {"nouvelle": (("Très facile", "III. Casual"), ("Facile", "II. Gamer"), ("Normal", "I. Old school")),
               "ufp": (("Très facile", None), ("Facile", None), ("Normal", None), ("Difficile", None))}
VIEILLES_CLES = ("109", "10e", "118", "209", "21c")
DISQUES_MO = (93, 94, 95)


@dataclass
class Option:
    var: str                       # nom de la variable (et de l'argument du générateur, via ARGUMENTS)
    texte: str                     # clé de textes.py
    note: str = None
    ton: str = "note"              # note | alerte | danger : couleur de la note
    perso: str = None              # option d'un seul personnage
    requiert: tuple = ()           # variables qui doivent être cochées
    exclut: str = None             # cocher l'une décoche l'autre
    liste: str = None              # sous-liste dépliée quand l'option est cochée
    a_venir: bool = False
    defaut: bool = False
    yaml: str = None               # nom dans le .yaml Archipelago
    colle: bool = False            # pas de trait au-dessus : suite de l'option précédente (même objet)
    portes: bool = False           # portes aléatoires : grisée sans les données des portes
    fichiers_ennemis: bool = False # grisée tant que les fichiers des ennemis ne sont pas installés (Jojo, 17/12/2026)


# Jojo, 12/12/2026 : plus de section « Options » ; « Objets visibles par terre » rejoint Personnage et difficulté,
# « Malle de départ aléatoire » rejoint les armes (section « Arme/Objet/Malle »)
SECTIONS = {
    "carte_partie": [
        Option("visibles", "objets_visibles", "note_objets_visibles", defaut=True)],
    "carte_armes": [                                # la malle en premier (Jojo, 12/12/2026)
        Option("malle", "malle_aleatoire", "note_malle_aleatoire", yaml="random_item_box"),   # décochée (Jojo)
        Option("armes", "armes_aleatoires", "note_armes", liste="armes", yaml="random_weapons"),
        Option("arme_depart", "arme_depart", "note_arme_depart", requiert=("armes",), defaut=True,
               yaml="starting_weapon"),
        Option("couteau", "couteau_aleatoire", "note_couteau_aleatoire", "alerte", yaml="random_knife"),
        Option("gourde", "gourde_aleatoire", "note_gourde_aleatoire", yaml="random_canteen"),
        # même objet que la gourde aléatoire : sans trait entre les deux (Jojo, 13/12/2026)
        Option("gourde_remplie", "gourde_remplie", "note_gourde_remplie", colle=True, yaml="full_canteen")],
    "carte_cles": [
        Option("cles", "cles_aleatoires", "note_cles_aleatoires", liste="cles", yaml="shuffle_keys"),
        Option("enigmes", "enigmes_aleatoires", "note_enigmes_aleatoires", liste="enigmes",
               yaml="shuffle_puzzle_items"),
        Option("bouteilles", "bouteilles_aleatoires", "note_bouteilles_aleatoires", perso="Jill",
               exclut="bouteilles_avant", yaml="random_bottles"),
        Option("bouteilles_avant", "bouteilles_avant_plante", "note_bouteilles_avant_plante", perso="Jill",
               exclut="bouteilles", yaml="bottles_before_plant")],
    # Jojo, 24/12/2026 : une case par famille ; la dernière qui reste est grisée (il faut mettre quelque chose à la place)
    "carte_retirer": [
        Option("sans_soins", "sans_soins", "note_sans_soins", yaml="no_healing_items"),
        Option("sans_munitions", "sans_munitions", "note_sans_munitions", yaml="no_ammo"),
        Option("sans_rubans", "sans_rubans", "note_sans_rubans", "alerte", yaml="no_ink_ribbons"),
        Option("sans_defense", "sans_defense", "note_sans_defense", yaml="no_defense_items")],
    # onglet « Chaos » (Jojo, 22/12/2026) : « Dangereux » (carte_fous) puis « Fun » (carte_fun), voir pages/generer.py
    "carte_fous": [                                # options dangereuses, signalées en rouge (Jojo, 13/12/2026)
        Option("fin_garantie", "fin_garantie", "note_fin_garantie", "danger", requiert=("cles|enigmes",),
               exclut="sans_logique"),
        Option("sans_logique", "sans_logique", "note_sans_logique", "danger", requiert=("cles|enigmes",),
               exclut="fin_garantie"),
        Option("serre_dangereuse", "serre_dangereuse", "note_serre_dangereuse", "danger", yaml="dangerous_greenhouse"),
        Option("fusees", "fusees_aleatoires", "note_fusees_aleatoires", "danger", yaml="random_flares"),
        Option("embleme_dore", "embleme_dore", "note_embleme_dore", "danger", yaml="golden_emblem"),
        Option("lance_flammes", "lance_flammes_aleatoire", "note_lance_flammes_aleatoire", "danger", perso="Chris",
               yaml="random_flamethrower"),
        Option("autodefense", "autodefense_depart", "note_autodefense_depart", "danger",
               requiert=("armes", "arme_depart"), yaml="self_defense_start"),
        # Jojo, 24/12/2026 : la liste dit ce qui est remplacé (tout coché au départ)
        Option("autodefense_partout", "autodefense_partout", "note_autodefense_partout", "danger", liste="autodefense"),
        Option("forest", "forest_dangereux", "note_forest_dangereux", "danger", yaml="dangerous_zombie"),
        # explose : avec les options dangereuses
        Option("capsule", "capsule_pleine", "note_capsule_pleine", "danger", yaml="full_capsule")],
    "carte_fun": [
        Option("armes_bonus", "armes_bonus", "note_armes_bonus_fun", liste="bonus")],
    "carte_ennemis": [Option("ennemis", "ennemis_aleatoires", "note_ennemis_fichiers",
                             fichiers_ennemis=True, liste="ennemis")],
    # Jojo, 23/12/2026 : chaque nouveauté est une option à part
    "carte_portes": [
        Option("portes", "portes_aleatoires", "note_portes", portes=True, liste="niveau"),     # Facile / Normal / Difficile
        Option("portes_serrures", "portes_serrures", "note_portes_serrures", requiert=("portes",), portes=True),
        Option("portes_depart", "portes_depart", "note_portes_depart", requiert=("portes",), portes=True),
        Option("portes_placard", "portes_placard", "note_portes_placard", requiert=("portes",), portes=True),
        # Jojo, 29/12/2026 : cochée d'office, les pièces à malle peuvent être très loin
        Option("portes_malle", "portes_malle", "note_portes_malle", requiert=("portes",), portes=True, defaut=True),
        # Jojo, 25/12/2026 : jamais forcé, certains joueurs préfèrent chercher le code
        Option("portes_digicode", "portes_digicode", "note_portes_digicode", requiert=("portes",), portes=True, defaut=True),
        Option("portes_rebecca", "portes_rebecca", "note_portes_rebecca", requiert=("portes",), portes=True, perso="Chris")],
}
TOUTES = {o.var: o for options in SECTIONS.values() for o in options}
RETIRER = tuple(o.var for o in SECTIONS["carte_retirer"])

# Nom de l'argument de generateur_seed.produire pour chaque option (None : pas un simple booléen)
ARGUMENTS = {"visibles": "objets_visibles", "malle": "malle_aleatoire", "arme_depart": "arme_depart",
             "couteau": "couteau_aleatoire", "gourde": "gourde_aleatoire", "gourde_remplie": "gourde_remplie",
             "cles": "cles_aleatoires", "enigmes": "enigmes_aleatoires", "bouteilles": "bouteilles_aleatoires",
             "bouteilles_avant": "bouteilles_avant_plante", "fin_garantie": "fin_garantie",
             "sans_logique": "sans_logique", "serre_dangereuse": "serre_dangereuse", "fusees": "fusees_aleatoires",
             "embleme_dore": "embleme_dore", "lance_flammes": "lance_flammes_aleatoire",
             "autodefense": "autodefense_depart", "capsule": "capsule_pleine", "forest": "forest",
             "portes": "portes", "portes_serrures": "portes_serrures", "portes_depart": "portes_depart",
             "portes_placard": "portes_placard", "portes_digicode": "portes_digicode", "portes_rebecca": "portes_rebecca",
             "portes_malle": "portes_malle",
             **{nom: nom for nom in RETIRER}}

DANS_TOUS = {"portes_digicode", "portes_malle"}        # cochées dans chaque préréglage : sans effet tant que les portes ne sont pas mélangées
# Préréglages (nouveau) : un clic règle toutes les options d'un coup ; le joueur ajuste ensuite
PRESETS = {
    "preset_decouverte": {"visibles", "malle", "arme_depart"},
    "preset_classique": {"visibles", "malle", "armes", "arme_depart", "cles", "enigmes", "gourde"},
    "preset_chaos": {"visibles", "malle", "armes", "arme_depart", "couteau", "cles", "enigmes", "gourde",
                     "bouteilles", "serre_dangereuse", "fusees", "embleme_dore", "lance_flammes", "armes_bonus"},
}

PRESETS = {nom: options | DANS_TOUS for nom, options in PRESETS.items()}


# TEMPORAIRE (Jojo, 28/12/2026) : sections à accepter dans une fenêtre avant d'y entrer, une fois par lancement (appli
# ordinateur et Steam Deck). Une fois assez essayées, les retirer d'ici : () coupe l'alerte partout.
# « Continuer » attend ALERTE_SECONDES ; case « Ne plus afficher » gardée dans les préférences, pour chaque section à part.
ALERTE_ALPHA = ("carte_ennemis", "carte_portes")
ALERTE_SECONDES = 5

_SCENARIOS_AP = None


def scenarios_archipelago():
    """{(personnage, difficulté)} que le monde Archipelago livré (re_hd_remaster.apworld) accepte vraiment : une
    difficulté proposée par son option « difficulty » ET un scénario de données pour ce personnage. Lu dans
    l'apworld lui-même, pour ne jamais diverger de lui. Repli (apworld illisible) : les valeurs du 12/12/2026."""
    global _SCENARIOS_AP
    if _SCENARIOS_AP is None:
        try:
            import json
            import re
            import zipfile
            from . import systeme
            with zipfile.ZipFile(systeme.ressource("re_hd_remaster.apworld")) as z:
                code = z.read("re_hd_remaster/__init__.py").decode("utf-8")
                scenarios = json.loads(z.read("re_hd_remaster/data/scenarios.json").decode("utf-8"))
            bloc = code.split("class Difficulty", 1)[1].split("\nclass ", 1)[0]
            options = set(re.findall(r"option_(\w+)\s*=", bloc))
            # « disponible » (0.6.6) : scénarios relevés en entier ; absent dans les mondes plus anciens
            _SCENARIOS_AP = {(s["personnage"], s["difficulte"]) for s in scenarios
                             if s["option"] in options and s.get("disponible", True)}
        except Exception:
            _SCENARIOS_AP = {("Chris", "Très facile"), ("Chris", "Facile"), ("Jill", "Très facile")}
    return _SCENARIOS_AP


class Modele:
    """Toutes les variables Tk des choix (gardées quand on change de langue : seules les pages sont refaites)."""

    def __init__(self, racine, gen):
        self.gen = gen
        v = lambda valeur=False: tk.BooleanVar(racine, valeur)          # noqa: E731
        self.vars = {nom: v(o.defaut) for nom, o in TOUTES.items()}
        self.personnage = tk.StringVar(racine, "Chris")
        self.choix_partie = tk.StringVar(racine, "nouvelle:Facile")
        self.cle_placard = v()
        self.graine = tk.StringVar(racine, str(gen.tirer_graine()))
        self.installer = v(True)
        # sous-listes : une case par objet, cochées par défaut (armes pas encore relevées : décochées)
        self.armes_cochees = {cle: v(ident is not None) for cle, ident, _ in gen.ARMES}
        self.cles_cochees = {i: v(True) for i, _ in logique_cles.CLES_CHOIX}
        self.enigmes_cochees = {i: v(True) for i, _ in logique_cles.ENIGMES_CHOIX}
        self.vieilles_cochees = {p: v(True) for p in VIEILLES_CLES}
        self.disques_mo = v(True)
        self.autodefense_coches = {f: v(True) for f in gen.FAMILLES_RETIRABLES}
        self.portes_niveau = tk.StringVar(racine, "normal")       # Jojo, 25/12/2026
        self.bonus_coches = {ident: v(True) for _, ident, _ in gen.ARMES_BONUS}
        self.ennemis_coches = {ident: v(True) for _, ident, _ in gen.ENNEMIS_CHOIX}   # Jojo, 18/12/2026
        # Jojo, 23/12/2026 : fréquence de chaque ennemi (0 à 100, « hasard ») ; Lisa et Tyrant : nombre (1 à 5, « hasard »)
        texte = lambda n: tk.StringVar(racine, str(n))                  # noqa: E731
        self.ennemis_frequences = {f: texte(n) for f, n in gen.melange_ennemis.FREQUENCES.items()}
        self.ennemis_nombres = {f: texte(n) for f, n in gen.melange_ennemis.NOMBRES.items()}
        for variable in (self.personnage, self.choix_partie, self.cle_placard):
            variable.trace_add("write", lambda *_: self._regles())
        for nom in TOUTES:
            self.vars[nom].trace_add("write", lambda *_, n=nom: self._regles(n))
        self.ecouteurs = []                          # fonctions appelées après chaque changement
        for liste in list(self._listes().values()) + [{0: self.disques_mo}]:
            for v in liste.values():                 # les listes aussi (un préréglage personnel les retient)
                v.trace_add("write", lambda *_: [f() for f in list(self.ecouteurs)])
        self.preset_choisi = None                    # (« integre » | « perso », clé ou nom) choisi dans le menu

    @property
    def cle_placard_cachee(self):
        """Porte de la salle des costumes mélangée : sa clé est à trouver dans le jeu, jamais donnée au départ."""
        return self.vars["portes_placard"].get() and self.disponible("portes_placard")

    # --- règles entre options (exclusions, dépendances, personnage)
    def _regles(self, change=None):
        o = TOUTES.get(change)
        # portes aléatoires : clés et objets d'énigme aléatoires d'office (sinon la partie est rarement finissable)
        if change in ("portes", "cles", "enigmes", "sans_logique") and self.vars["portes"].get() and \
                self.disponible("portes") and not self.vars["sans_logique"].get():
            for nom in ("cles", "enigmes"):
                if not self.vars[nom].get():
                    self.vars[nom].set(True)
        if change in RETIRER and all(self.vars[n].get() for n in RETIRER):
            self.vars[change].set(False)             # au moins une famille d'objets reste dans le jeu
        if o and o.exclut and self.vars[change].get():
            self.vars[o.exclut].set(False)
        if self.cle_placard.get() and self.cle_placard_cachee:
            self.cle_placard.set(False)
        if self.choix_partie.get() not in DIFFICULTES_DISPO[self.personnage.get()]:
            self.choix_partie.set(DIFFICULTES_DISPO[self.personnage.get()][0])
        for f in list(self.ecouteurs):
            f()

    def a_venir(self, o):
        """Option affichée « à venir »."""
        return o.a_venir or (o.portes and not self.gen.melange_portes.PORTES)

    def disponible(self, nom):
        """Option utilisable maintenant (personnage, options requises, pas « à venir »)."""
        o = TOUTES[nom]
        if self.a_venir(o) or (o.perso and o.perso != self.personnage.get()):
            return False
        if nom in RETIRER and all(self.vars[n].get() for n in RETIRER if n != nom):
            return False                   # les trois autres familles sont déjà retirées
        if o.fichiers_ennemis and not getattr(self, "fichiers_ennemis_ok", False):
            return False                   # fichiers des ennemis absents du jeu : la pièce planterait
        return all(any(self.vars[x].get() for x in r.split("|")) for r in o.requiert)

    def actives(self):
        return [n for n in TOUTES if self.vars[n].get() and self.disponible(n)]

    # --- préréglages personnels (Jojo, 12/12/2026) : tout ce qui est coché, listes comprises (pas le personnage
    # ni la difficulté), enregistré sous un nom dans prereglages_perso.json (dossier du prototype)
    def _listes(self):
        return {"armes": self.armes_cochees, "cles": self.cles_cochees, "enigmes": self.enigmes_cochees,
                "vieilles": self.vieilles_cochees, "bonus": self.bonus_coches,
                "autodefense": self.autodefense_coches, "portes": {"niveau": self.portes_niveau},
                "ennemis": self.ennemis_coches, "ennemis_frequences": self.ennemis_frequences,
                "ennemis_nombres": self.ennemis_nombres}

    def ennemis_depart(self):
        """Fréquences et nombres de départ (bouton de l'onglet Ennemis)."""
        for variables, valeurs in ((self.ennemis_frequences, self.gen.melange_ennemis.FREQUENCES),
                                   (self.ennemis_nombres, self.gen.melange_ennemis.NOMBRES)):
            for f, n in valeurs.items():
                variables[f].set(str(n))

    def instantane(self):
        d = {"options": sorted(n for n in TOUTES if self.vars[n].get()), "connues": sorted(TOUTES), "disques_mo": self.disques_mo.get(),
             "cle_placard": self.cle_placard.get()}
        d.update({nom: {str(k): v.get() for k, v in liste.items()} for nom, liste in self._listes().items()})
        return d

    def appliquer_instantane(self, d):
        self.vars["portes"].set(False)               # d'abord : elles rallumeraient les clés
        for nom in TOUTES:
            self.vars[nom].set(nom in d.get("options", ()))
        self.disques_mo.set(d.get("disques_mo", True))
        self.cle_placard.set(d.get("cle_placard", False))
        for nom, liste in self._listes().items():
            for k, v in liste.items():
                v.set(d.get(nom, {}).get(str(k), v.get()))

    def appliquer_preset(self, cle):
        self.vars["portes"].set(False)
        for nom in TOUTES:
            self.vars[nom].set(nom in PRESETS[cle])

    @property
    def ufp(self):
        return self.choix_partie.get().startswith("ufp:")

    @property
    def difficulte(self):
        return self.choix_partie.get().split(":", 1)[1]

    # --- passage au générateur
    def armes_choisies(self):
        return {ident for cle, ident, perso in self.gen.ARMES
                if ident is not None and perso in (None, self.personnage.get()) and self.armes_cochees[cle].get()}

    def cles_choisies(self):
        ids = {i for i, b in self.cles_cochees.items() if b.get()}
        if not any(b.get() for b in self.vieilles_cochees.values()):
            ids.discard(44)
        return ids

    def enigmes_choisies(self):
        return {i for i, b in self.enigmes_cochees.items()
                if b.get() and (i not in DISQUES_MO or self.disques_mo.get())}

    def arguments(self):
        """Arguments nommés de generateur_seed.produire (mêmes valeurs que l'appli actuelle)."""
        a = {arg: self.vars[nom].get() and self.disponible(nom) for nom, arg in ARGUMENTS.items()}
        a["arme_depart"] = self.vars["arme_depart"].get()        # l'appli l'envoie tel quel
        a.update(personnage=self.personnage.get(), difficulte=self.difficulte, une_fois_de_plus=self.ufp,
                 cle_placard=self.cle_placard.get() and not self.ufp and not self.cle_placard_cachee,
                 armes_choisies=self.armes_choisies(), cles_choisies=self.cles_choisies(),
                 vieilles_choisies={p for p, b in self.vieilles_cochees.items() if b.get()},
                 enigmes_choisies=self.enigmes_choisies(),
                 autodefense_familles={f for f, b in self.autodefense_coches.items() if b.get()}
                 if self.vars["autodefense_partout"].get() else None,
                 portes_niveau=self.portes_niveau.get(),
                 armes_bonus={i for i, b in self.bonus_coches.items() if b.get()}
                 if self.vars["armes_bonus"].get() else set(),
                 ennemis={i for i, b in self.ennemis_coches.items() if b.get()}
                 if self.vars["ennemis"].get() and self.disponible("ennemis") else None,
                 ennemis_frequences={f: None if v.get() == "hasard" else int(v.get())
                                     for f, v in self.ennemis_frequences.items()},
                 ennemis_nombres={f: None if v.get() == "hasard" else int(v.get())
                                  for f, v in self.ennemis_nombres.items()})
        return a

    def probleme_archipelago(self):
        """None si Archipelago accepte le personnage et la difficulté choisis ; sinon (personnage, difficulté,
        combinaisons acceptées par personnage) pour l'expliquer au joueur."""
        acceptes = scenarios_archipelago()
        perso, diff = self.personnage.get(), self.difficulte
        if (perso, diff) in acceptes:
            return None
        par_perso = {}
        for p, d in sorted(acceptes, key=lambda x: (x[0], ("Très facile", "Facile", "Normal", "Difficile").index(x[1])
                                                   if x[1] in ("Très facile", "Facile", "Normal", "Difficile") else 9)):
            par_perso.setdefault(p, []).append(d)
        return perso, diff, par_perso

    def yaml(self, joueur, deathlink, version):
        """Fichier .yaml Archipelago du joueur (mêmes options que l'appli)."""
        import client_archipelago
        diff = {"Très facile": "very_easy", "Facile": "easy", "Normal": "normal", "Difficile": "hard"}
        nom = joueur.replace("\\", "\\\\").replace('"', '\\"')
        lignes = [f'name: "{nom}"', f'description: "Resident Evil HD Remaster Randomizer v{version}"',
                  f"game: {client_archipelago.JEU}", f"{client_archipelago.JEU}:",
                  f"  character: {self.personnage.get().lower()}",
                  f"  difficulty: {diff.get(self.difficulte, 'easy')}",
                  f"  once_again: {str(self.ufp).lower()}", f"  death_link: {str(bool(deathlink)).lower()}"]
        lignes += [f"  {o.yaml}: {str(self.vars[o.var].get()).lower()}" for o in TOUTES.values() if o.yaml]
        # ennemis aléatoires (monde 0.7.11) : mêmes familles, fréquences et nombres que l'onglet Ennemis
        me = self.gen.melange_ennemis
        lignes.append(f"  random_enemies: {str(bool(self.vars['ennemis'].get() and self.disponible('ennemis'))).lower()}")
        lignes.append("  enemy_types: [" + ", ".join(n for n, f in me.NOMS_AP.items() if self.ennemis_coches[f].get()) + "]")
        valeur = lambda v: "random" if v.get() == "hasard" else str(int(v.get()))
        lignes.append("  enemy_frequencies: {" + ", ".join(
            f"{n}: {valeur(self.ennemis_frequences[f])}" for n, f in me.NOMS_AP.items() if f in self.ennemis_frequences) + "}")
        lignes += [f"  {n}_count: {valeur(self.ennemis_nombres[f])}" for n, f in me.NOMS_AP.items() if f in self.ennemis_nombres]
        # armes bonus (Fun) : une ligne par arme cochée dans la sous-liste (monde 0.6.4)
        bonus = self.vars["armes_bonus"].get()
        for cle, ident in (("bonus_samurai_edge", 5), ("bonus_rocket_launcher", 14)):
            coche = bonus and ident in self.bonus_coches and self.bonus_coches[ident].get()
            lignes.append(f"  {cle}: {str(bool(coche)).lower()}")
        # pistolet d'autodéfense partout : les familles cochées (monde 0.7.7)
        noms = {"soins": "healing", "munitions": "ammo", "rubans": "ink_ribbons", "defense": "defense_items"}
        partout = [noms[f] for f, b in self.autodefense_coches.items() if b.get()] \
            if self.vars["autodefense_partout"].get() else []
        lignes.append(f"  self_defense_everywhere: [{', '.join(partout)}]")
        return "\n".join(lignes) + "\n"


# Fenêtre du .yaml Archipelago (Jojo, 31/12/2026) : ses options à elle, à part du solo. Options sans nom simple dans le
# .yaml mais écrites par yaml() :
AUTRES_YAML = ("autodefense_partout", "armes_bonus", "ennemis")
SECTIONS_AP = {cle: [o for o in options if o.yaml or o.var in AUTRES_YAML] for cle, options in SECTIONS.items()}
SECTIONS_AP = {cle: options for cle, options in SECTIONS_AP.items() if options}
VARS_AP = {o.var for options in SECTIONS_AP.values() for o in options}
LISTES_AP = ("bonus", "autodefense", "ennemis")    # sous-listes que le .yaml connaît ; les autres sont pour le solo
NOTES_AP = {"armes": "ap2_n_armes", "cles": "ap2_n_cles", "enigmes": "ap2_n_enigmes", "ennemis": "ap2_n_ennemis"}
# départs rapides du .yaml, à régler avec Jojo ; « Découverte » mélange aussi les armes : sans elles, presque rien à échanger
PRESETS_AP = {**{cle: noms & VARS_AP for cle, noms in PRESETS.items()}, "preset_decouverte": {"malle", "armes", "arme_depart"}}
NOM_AP_MAX = 16                                    # Archipelago coupe les noms plus longs


class ModeleArchipelago(Modele):
    """Choix du .yaml, gardés d'une fois sur l'autre (préférence ap_yaml_choix) sans jamais toucher à ceux du solo."""
    fichiers_ennemis_ok = property(lambda self: True, lambda self, valeur: None)     # à extraire avant de jouer, pas avant d'écrire

    def __init__(self, racine, gen, prefs):
        super().__init__(racine, gen)
        self.prefs = prefs
        self.appliquer_preset("preset_classique")
        import json
        try:
            self.reprendre(json.loads(prefs.get("ap_yaml_choix", "") or "{}"))
        except (ValueError, TypeError, AttributeError):    # préférence abîmée : départ « Classique »
            pass

    def reprendre(self, d):
        """d : instantané (de ce modèle ou du solo), avec « personnage » et « partie »."""
        if d.get("personnage") in DIFFICULTES_DISPO:
            self.personnage.set(d["personnage"])
            if d.get("partie") in self.parties():
                self.choix_partie.set(d["partie"])
        if "options" in d:
            self.appliquer_instantane({**d, "options": [n for n in d["options"] if n in VARS_AP]})

    def parties(self):
        """Difficultés qu'Archipelago accepte pour ce personnage (« type:difficulté »)."""
        perso, acceptes = self.personnage.get(), scenarios_archipelago()
        return [v for v in DIFFICULTES_DISPO[perso] if (perso, v.split(":", 1)[1]) in acceptes]

    def garder(self):
        import json
        d = {**self.instantane(), "personnage": self.personnage.get(), "partie": self.choix_partie.get()}
        self.prefs.set("ap_yaml_choix", json.dumps(d, ensure_ascii=False))

    def copier_solo(self, solo):
        self.reprendre({**solo.instantane(), "personnage": solo.personnage.get(), "partie": solo.choix_partie.get()})

    def appliquer_preset(self, cle):
        for nom in TOUTES:
            self.vars[nom].set(nom in PRESETS_AP[cle])

    def preset(self):
        """Départ rapide qui correspond aux options cochées, sinon None."""
        cochees = {n for n in VARS_AP if self.vars[n].get()}
        return next((cle for cle, noms in PRESETS_AP.items() if noms == cochees), None)

    def actives(self):
        return [n for n in super().actives() if n in VARS_AP]

    def ecrire(self, dossier, joueur, deathlink, version):
        """Écrit <dossier>/<joueur>.yaml et garde les choix ; renvoie son chemin."""
        import re
        dossier.mkdir(parents=True, exist_ok=True)
        chemin = dossier / (re.sub(r'[\\/:*?"<>|]', "_", joueur) + ".yaml")
        chemin.write_text(self.yaml(joueur, deathlink, version), encoding="utf-8")
        self.garder()
        self.prefs.set("ap_yaml", str(chemin))
        self.prefs.set("ap_yaml_nom", joueur)
        self.prefs.set("ap_yaml_envoye", "0")
        return chemin


def fichier_presets_perso():
    from . import systeme
    return systeme.dossier_preferences() / "prereglages_perso.json"


def presets_perso():
    """{nom: instantané} des préréglages personnels."""
    import json
    try:
        presets = json.loads(fichier_presets_perso().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    for d in presets.values():             # enregistré avant une option de DANS_TOUS : elle y est ajoutée, cochée
        nouvelles = DANS_TOUS - set(d.get("connues", ()))
        d["options"], d["connues"] = sorted(set(d.get("options", ())) | nouvelles), sorted(TOUTES)
    return presets


def enregistrer_presets_perso(presets):
    import json
    fichier_presets_perso().parent.mkdir(parents=True, exist_ok=True)
    fichier_presets_perso().write_text(json.dumps(presets, ensure_ascii=False, indent=1), encoding="utf-8")
