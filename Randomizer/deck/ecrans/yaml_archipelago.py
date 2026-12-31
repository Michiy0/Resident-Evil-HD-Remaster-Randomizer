"""« Mon fichier Archipelago » (Jojo, 31/12/2026), plein écran : tout ce que contient le .yaml du joueur se règle ici, à part
du solo, comme dans la fenêtre de l'appli ordinateur : nom, personnage, difficulté, options qui existent dans
Archipelago. Mêmes lignes que la page Générer, avec leurs propres valeurs (modele.ModeleArchipelago). X écrit le fichier."""
import textes as _textes

from appli import systeme

from .. import choix as ch
from .. import style
from ..elements import Action, Interrupteur, Section, Selecteur, Texte
from ..style import C
from .generer import ONGLETS, Generer


class FichierYaml(Generer):
    plein_ecran = True
    ONGLETS = (("ap2_v_fichier", "ap2_f_titre", ()),) + tuple(
        (nom, titre, tuple(s for s in sections if s in ch.SECTIONS_AP))
        for nom, titre, sections in ONGLETS if any(s in ch.SECTIONS_AP for s in sections))

    def __init__(self, appli, nom, cree):
        self.nom, self.cree = nom[:ch.NOM_AP_MAX], cree
        super().__init__(appli)
        appli.avec_generateur(self._pret)

    def _pret(self, gen):
        self.gen = gen
        self.m = ch.ModeleArchipelago(None, gen, self.appli.prefs)
        self._remplir()

    def options_de(self, section):
        return ch.SECTIONS_AP.get(section, ())

    def a_liste(self, o):
        return o.liste in ch.LISTES_AP

    def note_de(self, o):
        return ch.NOTES_AP.get(o.var, o.note)

    def _remplir(self):
        from .archipelago import Champ
        a, t, m = self.appli, self.appli.t, self.m
        el = [Texte(lambda: t("ap2_f_sous"), 22),
              Champ(lambda: t("ap2_nom"), lambda: self.nom, self._nommer, exemple=lambda: t("ap_ex_joueur"),
                    note=lambda: t("ap2_nom_note")),
              Selecteur(lambda: t("ap2_perso"), [("Chris", "Chris"), ("Jill", "Jill")], m.personnage.get, m.personnage.set),
              Selecteur(lambda: t("deck_partie"),
                        lambda: [(v, t("partie_" + v)) for v in ("nouvelle", "ufp") if self._difficultes(v)],
                        lambda: self._partie()[0], self._ecrire_type,
                        note=lambda: t("note_partie_ufp" if m.ufp else "deck_note_nouvelle")),
              Selecteur(lambda: t("ap2_diff"), lambda: [(d, t("diff_" + d)) for d in self._difficultes()],
                        lambda: m.difficulte, lambda d: m.choix_partie.set(f"{self._partie()[0]}:{d}"),
                        couleur=self._couleur_partie),
              Selecteur(lambda: t("ap2_rapide"), self._presets, m.preset, self._preset_ecrit,
                        note=lambda: t(m.preset().replace("preset_", "ap2_d_") if m.preset() else "ap2_rapide_note")),
              Action(lambda: t("ap2_copier"), self.copier_solo),
              Interrupteur(lambda: "DeathLink", lambda: a.ap["deathlink"], self._deathlink, note=lambda: t("ap_deathlink")),
              Action(lambda: t("ap2_generer"), self.generer, genre="primaire", note=self.resume),
              Section(lambda: ""),
              Texte(lambda: t("ap2_solo"), 20, lambda: C.discret)]
        self.contenus = [el] + [self.elements_onglet(i) for i in range(1, len(self.ONGLETS))]
        self.elements = self.contenus[self.ici]
        self._lire_ennemis()

    def _nommer(self, v):
        self.nom = v.strip()[:ch.NOM_AP_MAX]

    def _deathlink(self, oui):
        self.appli.ap["deathlink"] = oui
        self.appli.prefs.set("ap_deathlink", "1" if oui else "0")

    def _difficultes(self, type_=None):
        type_ = type_ or self._partie()[0]
        return [v.split(":", 1)[1] for v in self.m.parties() if v.startswith(type_ + ":")]

    def _presets(self):
        t = self.appli.t
        return ([] if self.m.preset() else [(None, t("aucun_prereglage"))]) + [(k, t(k)) for k in ch.PRESETS]

    def _preset_ecrit(self, valeur):
        if valeur:
            self.m.appliquer_preset(valeur)

    def copier_solo(self):
        solo = next(p for p in self.appli.pages if type(p) is Generer)
        if solo.m is None:
            solo._pret(self.gen)
        self.m.copier_solo(solo.m)
        self.appli.toast(self.appli.t("ap2_copie"), "ok")

    def resume(self):
        m, t = self.m, self.appli.t
        return "  ·  ".join((self.nom or "?", m.personnage.get(), t("diff_" + m.difficulte), self.texte_actives(len(m.actives()))))

    # --- plein écran : en-tête sur toute la largeur, X écrit, B ferme (choix gardés)
    def dessiner_titre(self, surface, x0, x1):
        style.texte(surface, self.appli.t("ap2_f_titre"), (x0, 24), 38, C.texte, True)
        if self.m is not None:
            style.texte(surface, self.resume(), (x1, 38), 22, C.accent, True, "topright")

    def dessiner(self, surface, dx=0):
        surface.fill(C.fond)
        super().dessiner(surface)

    def aides_barre(self):
        t, e = self.appli.t, self.element_choisi()
        return (e.aides(self.appli) if e else []) + [("X", t("ap2_generer")), ("B", t("deck_retour"))]

    def recevoir(self, nom):
        if nom == "b":
            if self.m is not None:
                self.m.garder()
            self.appli.son("retour")
            self.appli.fermer_dialogue(self)
            return True
        return super().recevoir(nom)

    def action(self, nom):
        if nom == "x" and self.m is not None:
            self.generer()
            return True
        return False

    def generer(self):
        a = self.appli
        if not self.nom:
            a.toast(_textes.rendre(_textes.Msg("ap_yaml_nom"), a.langue), "alerte")
            self.aller_onglet(0) if self.ici else None
            return
        try:
            chemin = self.m.ecrire(systeme.DOSSIER_YAML, self.nom, a.ap["deathlink"], systeme.VERSION)
        except OSError as e:
            a.toast(str(e), "danger")
            return
        a.fermer_dialogue(self)
        self.cree(chemin, self.nom)
