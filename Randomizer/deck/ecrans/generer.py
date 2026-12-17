"""Générer une seed : personnage, partie, préréglage, options (comme l'appli ordinateur), graine, puis X pour
générer et installer. Les sous-listes (armes, clés, objets d'énigme, armes bonus) s'ouvrent en plein écran."""
import textes as _textes

from appli import systeme

from .. import choix as ch
from ..elements import Action, Element, Interrupteur, Section, Selecteur, Texte
from ..moteur import Page
from ..style import C
from .. import style

ORDRE_SECTIONS = ("carte_armes", "carte_cles", "carte_fous", "carte_fun", "carte_ennemis", "carte_portes")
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
        n = len(m.actives())
        style.texte(surface, t("option_active" if n == 1 or (n == 0 and a.langue == "fr") else "options_actives", n=n),
                    (rect.right - 28, rect.y + 18), 22, C.doux, False, "topright")
        style.texte(surface, f"{t('graine')} {m.graine.get()}", (rect.right - 28, rect.y + 54), 25, C.accent, True,
                    "topright")


class Generer(Page):
    titre = "deck_generer"
    icone = "generer"

    def titre_affiche(self):
        return self.appli.t("deck_generer")

    def dessiner_en_tete(self, surface, dx):
        from ..moteur import X0
        style.texte(surface, self.appli.t("deck_generer_titre"), (X0 + dx, 30), 44, C.texte, True)
        style.texte(surface, self.appli.t("deck_generer_sous"), (X0 + dx, 90), 23, C.doux)

    def sous_titre(self):
        return self.appli.t("deck_generer_sous")

    def construire(self):
        self.m = None
        self.en_cours = False
        self.elements = [Texte(lambda: self.appli.t("recherche_jeu"), 24)]

    def montrer(self):
        if self.m is None:
            self.appli.avec_generateur(self._pret)

    def _pret(self, gen):
        self.gen = gen
        self.m = ch.Modele(None, gen)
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
              Selecteur(lambda: t("deck_partie"), self._parties, m.choix_partie.get, m.choix_partie.set,
                        note=lambda: t("note_difficulte"), couleur=self._couleur_partie),
              Selecteur(lambda: t("prereglages"), self._presets, self._preset_lu, self._preset_ecrit)]
        for o in ch.SECTIONS["carte_partie"]:
            el.append(self._option(o))
        el.append(Interrupteur(lambda: t("cle_placard"), m.cle_placard.get, m.cle_placard.set,
                               note=lambda: t("note_cle_placard_ufp" if m.ufp else "note_cle_placard"),
                               actif=lambda: not m.ufp))
        for section in ORDRE_SECTIONS:
            el.append(Section(lambda s=section: t(s)))
            for o in ch.SECTIONS[section]:
                el.append(self._option(o))
                if o.liste:
                    el.append(Action(lambda o=o: "      " + t(o.texte), lambda o=o: self.ouvrir_liste(o),
                                     valeur=lambda o=o: self._compte_liste(o),
                                     si=lambda o=o: m.vars[o.var].get() and m.disponible(o.var)))
        el.append(Section(lambda: t("graine")))
        el.append(Action(lambda: t("deck_nouvelle_graine"), self.nouvelle_graine, valeur=lambda: m.graine.get(),
                         note=lambda: t("deck_graine_note"), aide=lambda: t("au_hasard")))
        self.elements = el

    def _option(self, o):
        m, t = self.m, self.appli.t
        note = (lambda: t("note_arme_depart_jill" if m.personnage.get() == "Jill" else "note_arme_depart")) \
            if o.var == "arme_depart" else ((lambda: t(o.note)) if o.note else None)
        texte = (lambda: t(o.texte) + (f"  · {t('a_venir')}" if o.a_venir else ""))
        return Interrupteur(texte, m.vars[o.var].get, lambda v, n=o.var: self._regler(n, v), note=note,
                            actif=lambda: m.disponible(o.var), ton=o.ton,
                            si=lambda: not o.perso or o.perso == m.personnage.get())

    def _regler(self, nom, valeur):
        self.m.vars[nom].set(valeur)
        self.m.preset_choisi = None

    def _parties(self):
        t, m = self.appli.t, self.m
        valeurs = []
        for type_ in ("nouvelle", "ufp"):
            for nom, _ in ch.DIFFICULTES[type_]:
                v = f"{type_}:{nom}"
                if v in ch.DIFFICULTES_DISPO[m.personnage.get()]:
                    valeurs.append((v, f"{t('diff_' + nom)} · {t('partie_ufp' if type_ == 'ufp' else 'partie_nouvelle')}"))
        return valeurs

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
        self.appli.ouvrir(ListeCases(self.appli, self.appli.t(o.texte),
                                     [Interrupteur(texte, v.get, v.set, actif=lambda a=actif: a)
                                      for texte, v, actif in self._cases(o.liste)]))

    # ------------------------------------------------------------------ génération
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
        messages, spoiler = [], []
        if m.vars["armes"].get() and not m.armes_choisies():
            messages.append(_textes.Msg("aucune_arme"))
        systeme.DOSSIER_SEEDS.mkdir(parents=True, exist_ok=True)
        arguments, installer = m.arguments(), m.installer.get()
        a.son("ok")

        def travail():
            return gen.produire(graine, m.vars["armes"].get(), donnees, systeme.DOSSIER_SEEDS, installer,
                                a.etat.dossier or None, messages.append, langue=a.langue,
                                dire_spoiler=spoiler.append, messages_differes=True, **arguments)

        def fin(ok):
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
            a.dialogue(t("deck_seed_prete") if ok else t("echec_generation"), texte, boutons)
            a.son("ok" if ok else "refus")
            a.rafraichir_etat()
        a.executer(travail, fin)
