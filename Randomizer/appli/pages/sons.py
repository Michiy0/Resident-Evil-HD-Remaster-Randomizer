"""Sons et musiques (27/12/2026, idée de Jojo) : deux vues séparées, Musiques (musiques_jeu.py) et Bruitages
(sons_jeu.py), faites pareil : mélanger ceux du jeu, mettre les siens au hasard, ou choisir un par un. Chaque vue s'installe
et se remet d'origine sans toucher à l'autre. À part des seeds : rien ne change tant qu'on ne clique pas sur « Installer »."""
import atexit
import io
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import musiques_jeu
import pack_sons
import sons_jeu
from .. import systeme
from noms_objets import nom_officiel

from ..theme import C, barre_titre_sombre
from ..widgets import Bouton, Carte, Defilable, Infobulle, Interrupteur, Segment, Texte, dialogue
from . import Page
from .seed import sans_accents

try:
    import miniaudio
except ImportError:
    miniaudio = None


class Ecoute:
    """Lecture d'un son, au fil du fichier. fin() est appelée dans le fil Tk quand elle s'arrête seule."""

    def __init__(self, app):
        self.app, self.appareil, self.ident = app, None, None
        app.musique.ecoute = self              # la barre de son règle aussi les aperçus
        atexit.register(self.fermer)           # une carte son ouverte empêcherait le programme de se terminer

    def lancer(self, ident, fichier, fin):
        self.arreter()
        self.ident = ident
        self.app.executer(lambda: self._ouvrir(fichier, lambda: self.app.file.put((lambda _: self._finie(ident, fin), None))),
                          lambda r: self._ouvert(ident, r, fin))

    def _ouvrir(self, fichier, au_bout):
        import soundfile
        if callable(fichier):                              # son à prendre dans une archive du jeu
            fichier = io.BytesIO(fichier())
        son = soundfile.SoundFile(fichier if isinstance(fichier, io.BytesIO) else str(fichier))
        appareil = miniaudio.PlaybackDevice(output_format=miniaudio.SampleFormat.FLOAT32, nchannels=2,
                                            sample_rate=son.samplerate, buffersize_msec=200, app_name=systeme.NOM_APPLI)

        def lire():
            demande = yield b""
            while True:
                x = son.read(demande, dtype="float32", always_2d=True)
                if not len(x):
                    break
                if x.shape[1] == 6:                        # musique du jeu : centre et arrière ramenés sur deux voies
                    x = x[:, :2] + .7 * (x[:, 2:3] + x[:, 4:6])
                x = x[:, [0, min(1, x.shape[1] - 1)]]      # une voie : la même des deux côtés
                demande = yield (x * 1.6).clip(-1, 1).tobytes()            # le niveau du jeu est bas pour une écoute seule
            son.close()
            reste = son.samplerate // 2                    # fermer coupe ce qui attend encore : un silence laisse finir
            while reste > 0:
                reste -= demande
                demande = yield bytes(demande * 8)
            au_bout()
        lecture = lire()
        next(lecture)
        appareil.set_master_volume(self.app.musique.volume_apercus())
        appareil.start(lecture)
        return appareil

    def regler_volume(self):
        if self.appareil:
            try:
                self.appareil.set_master_volume(self.app.musique.volume_apercus())
            except miniaudio.MiniaudioError:
                pass

    def _ouvert(self, ident, r, fin):
        if isinstance(r, Exception):                       # pas de carte son
            self._finie(ident, fin)
        elif ident != self.ident or self.appareil:         # arrêtée ou changée pendant l'ouverture
            self.app.executer(r.close)
        else:
            self.appareil = r
            self.regler_volume()                           # la barre a pu bouger pendant l'ouverture

    def _finie(self, ident, fin):
        if ident == self.ident:
            self.arreter()
            fin()

    def arreter(self):
        appareil, self.appareil, self.ident = self.appareil, None, None
        if appareil:
            self.app.executer(appareil.close)

    def fermer(self):
        appareil, self.appareil = self.appareil, None
        if appareil:
            appareil.close()


# banque de sons -> nom : clé de textes, ou nom propre ; puis numéro s'il y en a plusieurs
ENNEMIS = {"em00": "ennemi_chiens", "em01": "ennemi_corbeaux", "em02": "ennemi_serpents", "em03": "ennemi_abeilles",
           "em05": "bruits_plantes", "em06": "ennemi_hunters", "em07": "ennemi_chimeres", "em08": "bruits_plante42",
           "em09": "bruits_tyrant2", "em0a": "ennemi_lisa", "em0b": "=Yawn", "em0c": "ennemi_tyrant", "em0d": "ennemi_requins",
           "em10": "ennemi_zombies 1", "em11": "ennemi_zombies 2", "em15": "ennemi_ancien", "em16": "ennemi_zombies 3",
           "em17": "=Forest 1", "em18": "=Forest 2", "em20": "ennemi_araignees", "em21": "=Black Tiger"}
# banque -> objets du jeu (d'après les modèles des armes) : arme, puis munitions pour le lance-grenades
ARMES = {"wep01": (1,), "wep02": (3,), "wep03": (11,), "wep04": (6,), "wep05": (12,), "wep06": (10, "1"), "wep07": (10, "2"),
         "wep09": (7, 16), "wep0a": (7, 20), "wep0b": (7, 19)}


class Vue(tk.Frame):
    """Une vue de l'onglet : ce qui se mélange à gauche, les fichiers du joueur à droite, la liste un par un en dessous.
    cle : début des clés de textes et des préférences propres à la vue."""
    cle = ""

    def __init__(self, page, parent):
        super().__init__(parent, bg=parent["bg"])
        self.page, self.app, self.P, self.t = page, page.app, page.P, page.t
        self.lignes, self.lignes_jeu, self.places, self.grilles, self.colonnes = {}, {}, {}, [], None
        self.gauche = Carte(self, self.P, self.t(self.cle + "carte_jeu"))
        self.melanges = self.regler(self.gauche.corps)      # interrupteurs coupés par « Je choisis »
        self._mes_fichiers()
        self.carte_choix = Carte(self, self.P, self.t(self.cle + "carte_choix"))
        Texte(self.carte_choix.corps, self.P, self.t(self.cle + "note_choix"), taille=9).pack(fill="x", pady=(0, 8))
        for var in self.melanges:
            var.trace_add("write", lambda *_: self._melange_change())
        self.perso.trace_add("write", lambda *_: self._montrer_choix())
        self.bind("<Configure>", lambda e: self.disposer(e.width))
        self.disposer(1200)
        self.remplir()
        self._melange_change()

    def _mes_fichiers(self):
        P, t = self.P, self.t
        self.droite = Carte(self, P, t(self.cle + "carte_perso"))
        c = self.droite.corps
        self.perso = self.reglage(c, self.cle + "utiliser", self.cle + "note_utiliser", self.cle + "perso", "1")
        self.mode = tk.StringVar(self, self.app.prefs.get(self.cle + "mode", "avec"))
        Segment(c, P, (("avec", t(self.cle + "avec")), ("seules", t(self.cle + "seules")), ("choix", t("sons_choisies"))),
                self.mode, self._mode_change).pack(anchor="w", pady=(4, 12))
        haut = tk.Frame(c, bg=C["panneau"])
        haut.pack(fill="x")
        self.b_ajouter = Bouton(haut, P, t(self.cle + "ajouter"), self.ajouter)
        self.b_ajouter.pack(side="left")
        self.b_ajouter.actif(musiques_jeu.conversion_possible())
        self.compte = Texte(haut, P, "", fg=C["discret"], taille=9)
        self.compte.pack(side="left", fill="x", expand=True, padx=(12, 0))
        self.liste = tk.Frame(c, bg=C["panneau"])
        self.liste.pack(fill="x", pady=(8, 0))
        Texte(c, P, t("sons_note_prive"), fg=C["discret"], taille=9).pack(fill="x", pady=(8, 0))

    def reglage(self, parent, titre, note, pref, defaut):
        """Libellé et note à gauche, interrupteur à droite ; gardé dans les préférences."""
        l = tk.Frame(parent, bg=C["panneau"])
        l.pack(fill="x", pady=7)
        var = tk.BooleanVar(self, self.app.prefs.get(pref, defaut) == "1")
        Interrupteur(l, var).pack(side="right", anchor="n", padx=(16, 0))
        txt = tk.Frame(l, bg=C["panneau"])
        txt.pack(side="left", fill="x", expand=True)
        tk.Label(txt, text=self.t(titre), font=self.P(10, "bold"), fg=C["texte"], bg=C["panneau"], anchor="w").pack(fill="x")
        Texte(txt, self.P, self.t(note), taille=9).pack(fill="x")
        var.trace_add("write", lambda *_: self.app.prefs.set(pref, "1" if var.get() else "0"))
        return var

    def disposer(self, largeur):
        """Cartes et liste sur deux colonnes, une seule si la fenêtre est étroite (les trois choix ne tiendraient pas)."""
        colonnes = 2 if largeur >= 960 * float(self.tk.call("tk", "scaling")) / 1.333 else 1
        if colonnes == self.colonnes:
            return
        self.colonnes = colonnes
        self.columnconfigure(0, weight=1, uniform="sons" if colonnes == 2 else "")
        self.columnconfigure(1, weight=colonnes - 1, uniform="sons" if colonnes == 2 else "")
        self.gauche.grid(row=0, column=0, sticky="nsew", padx=(0, 6) if colonnes == 2 else 0)
        self.droite.grid(row=2 - colonnes, column=colonnes - 1, sticky="nsew", padx=(6, 0) if colonnes == 2 else 0,
                         pady=0 if colonnes == 2 else (12, 0))
        self._ranger()

    def _ranger(self):
        colonnes = self.colonnes or 2
        for g, lignes in self.grilles:
            g.columnconfigure(0, weight=1, uniform="places" if colonnes == 2 else "")
            g.columnconfigure(1, weight=colonnes - 1, uniform="places" if colonnes == 2 else "")
            for i, l in enumerate(self._montrees(lignes)):
                l.grid(row=i // colonnes, column=i % colonnes, sticky="new", pady=4,
                       padx=((0, 14) if i % 2 == 0 else (14, 0)) if colonnes == 2 else 0)

    def _montrees(self, lignes):
        return lignes

    # ------------------------------------------------------------------ un par un
    def _mode_change(self, defiler=True):
        """« Je choisis » et les mélanges ne vont pas ensemble : l'un coupe l'autre."""
        self.app.prefs.set(self.cle + "mode", self.mode.get())
        choix = self.mode.get() == "choix"
        if choix:
            self.perso.set(True)
            for var in self.melanges:
                var.set(False)
        self._montrer_choix()
        self.page.montrer_etat()                            # le message du bas parlait peut-être de l'autre bouton
        if choix and defiler:
            self.page.zone.montrer(self.b_ajouter, self.repere())

    def _melange_change(self):
        if any(var.get() for var in self.melanges) and self.mode.get() == "choix":
            self.mode.set("avec")
            self.app.prefs.set(self.cle + "mode", "avec")
        self._montrer_choix()

    def a_la_main(self):
        return self.perso.get() and self.mode.get() == "choix"

    def _montrer_choix(self):
        if self.a_la_main():
            if not self.grilles:
                self.remplir_choix()
            self.carte_choix.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        else:
            self.carte_choix.grid_forget()
        self.page.nommer_bouton()

    def ligne(self, parent, son, titre, detail, reste="", bulle="", entier=""):
        """Un son du jeu : écoute, titre, détail, celui du joueur à la place, « Modifier » (entier : titre de sa fenêtre)."""
        P = self.P
        l = tk.Frame(parent, bg=C["panneau"])
        if miniaudio and musiques_jeu.conversion_possible():
            b = Bouton(l, P, "", lambda: self.ecouter(son, self.source_du_jeu(son)), genre="fantome", icone_="jouer")
            b.pack(side="left", anchor="n")
            self.lignes_jeu[son] = b
        Bouton(l, P, self.t("sons_modifier"), lambda: self.modifier([son], entier or titre)).pack(side="right", anchor="n", padx=(10, 0))
        txt = tk.Frame(l, bg=C["panneau"])
        txt.pack(side="left", fill="x", expand=True, padx=(4, 0))
        haut = tk.Frame(txt, bg=C["panneau"])
        haut.pack(fill="x")
        if reste:
            autres = tk.Label(haut, text=reste, font=P(9, "bold"), fg=C["discret"], bg=C["panneau"])
            autres.pack(side="right")
            Infobulle(autres, P, bulle)
        lib = tk.Label(haut, text=titre, font=P(10, "bold"), fg=C["texte"], bg=C["panneau"], anchor="w", width=1)
        lib.pack(side="left", fill="x", expand=True)
        if bulle:
            Infobulle(lib, P, bulle)
        tk.Label(txt, text=detail, font=P(9), fg=C["discret"], bg=C["panneau"], anchor="w", width=1).pack(fill="x")
        l.titre, l.textes = lib, txt
        self.places[son] = tk.Label(txt, font=P(9, "bold"), fg=C["ok"], bg=C["panneau"], anchor="w", width=1)
        return l

    def peindre_places(self):
        noms, choix = {m["id"]: m["nom"] for m in self.biblio.liste()}, self.biblio.choix()
        for son, lib in self.places.items():
            if son in choix:
                lib.configure(text=f"→  {noms[choix[son]]}")
                lib.pack(fill="x")
            else:
                lib.pack_forget()

    def modifier(self, sons, titre):
        """Petite fenêtre : le son du jeu, ou un de ceux du joueur."""
        if self.page.occupe:
            return
        miens = self.biblio.liste()
        if not miens:
            self.ajouter(lambda: self.biblio.liste() and self.modifier(sons, titre))
            return
        P, app, choix = self.P, self.app, self.biblio.choix()
        actuels = {choix.get(s) for s in sons}
        f = tk.Toplevel(app, bg=C["panneau"])
        f.withdraw()
        f.title(self.t(self.cle + "choisir_titre"))
        f.resizable(False, False)
        f.transient(app)
        cadre = tk.Frame(f, bg=C["panneau"], padx=26, pady=22)
        cadre.pack(fill="both", expand=True)
        tk.Label(cadre, text=self.t(self.cle + "choisir_titre"), font=P(13, "bold", titre=True), fg=C["texte"],
                 bg=C["panneau"], anchor="w").pack(fill="x")
        tk.Label(cadre, text=titre, font=P(10), fg=C["doux"], bg=C["panneau"], anchor="w").pack(fill="x", pady=(4, 12))

        def choisir(ident):
            self.biblio.choisir(sons, ident)
            f.destroy()
            self.peindre_places()
            self.page.dire(self.t("sons_choix_garde"))

        zone = Defilable(cadre)
        zone.pack(fill="x", padx=(0, 14))
        for ident, texte in [(None, self.t(self.cle + "du_jeu"))] + [(m["id"], m["nom"]) for m in miens]:
            texte = texte if len(texte) <= 60 else texte[:59] + "…"
            Bouton(zone.interieur, P, texte, lambda i=ident: choisir(i),
                   genre="primaire" if actuels == {ident} else "secondaire").pack(fill="x", pady=2)
        boutons = tk.Frame(cadre, bg=C["panneau"])
        boutons.pack(fill="x", pady=(18, 0))
        Bouton(boutons, P, self.t("annuler"), f.destroy).pack(side="right")

        def en_ajouter():
            f.destroy()
            self.ajouter(lambda: self.modifier(sons, titre))
        b = Bouton(boutons, P, self.t(self.cle + "ajouter"), en_ajouter)
        b.pack(side="left", padx=(0, 40))
        b.actif(musiques_jeu.conversion_possible())
        f.bind("<Escape>", lambda _: f.destroy())
        f.update_idletasks()
        zone.toile.configure(width=max(400, zone.interieur.winfo_reqwidth()),
                             height=min(zone.interieur.winfo_reqheight(), app.winfo_height() // 2))
        f.update_idletasks()
        x = app.winfo_rootx() + (app.winfo_width() - f.winfo_reqwidth()) // 2
        y = app.winfo_rooty() + (app.winfo_height() - f.winfo_reqheight()) // 3
        f.geometry(f"+{max(0, x)}+{max(0, y)}")
        f.deiconify()
        barre_titre_sombre(f)
        f.grab_set()
        f.focus_set()
        self.fenetre_choix = f

    # ------------------------------------------------------------------ fichiers du joueur
    def remplir(self):
        for w in self.liste.winfo_children():
            w.destroy()
        self.lignes = {}
        miens = self.biblio.liste()
        for m in miens:
            l = tk.Frame(self.liste, bg=C["panneau"])
            l.pack(fill="x", pady=1)
            if miniaudio:
                b = Bouton(l, self.P, "", lambda m=m: self.ecouter(m["id"], self.biblio.fichier(m["id"])), genre="fantome",
                           icone_="jouer")
                b.pack(side="left")
                self.lignes[m["id"]] = b
            Bouton(l, self.P, "", lambda m=m: self.retirer(m["id"]), genre="fantome", icone_="supprimer").pack(side="right")
            tk.Label(l, text=self.duree(m["echantillons"] / musiques_jeu.FREQUENCE), font=self.P(9), fg=C["discret"],
                     bg=C["panneau"]).pack(side="right", padx=8)
            tk.Label(l, text=m["nom"], font=self.P(10), fg=C["texte"], bg=C["panneau"], anchor="w", width=1).pack(
                side="left", fill="x", expand=True)
        self.compte.configure(text=self.t("sons_module_absent") if not musiques_jeu.conversion_possible() else
                              self.t(self.cle + "compte", n=len(miens)) if miens else self.t(self.cle + "aucune"))
        self.peindre_places()
        self.peindre_ecoute()

    def peindre_ecoute(self):
        for ident, b in (*self.lignes.items(), *self.lignes_jeu.items()):
            b.genre_("primaire" if ident == self.page.ecoute.ident else "fantome")

    def ecouter(self, ident, source):
        ecoute = self.page.ecoute
        if ecoute.ident == ident:
            ecoute.arreter()
        else:
            ecoute.lancer(ident, source, self.page.peindre_ecoute)
        self.page.peindre_ecoute()

    def retirer(self, ident):
        if self.page.occupe:
            return
        if self.page.ecoute.ident == ident:
            self.page.ecoute.arreter()

        def travail():
            import time
            for _ in range(20):                            # l'écoute vient de se fermer : Windows garde le fichier un instant
                try:
                    return self.biblio.retirer(ident)
                except PermissionError:
                    time.sleep(.1)
        self.app.executer(travail, lambda r: self.remplir())

    def ajouter(self, apres=None):
        if self.page.occupe:
            return
        fichiers = filedialog.askopenfilenames(parent=self, title=self.t(self.cle + "ajouter"), filetypes=[
            (self.t(self.cle + "type"), " ".join("*" + e for e in musiques_jeu.EXTENSIONS)
             + ("" if systeme.SOUS_WINDOWS else " " + " ".join("*" + e.upper() for e in musiques_jeu.EXTENSIONS)))])
        if fichiers:
            self.importer(list(fichiers), apres)

    def importer(self, fichiers, apres=None):
        """Un par un, dans un fil ; la liste se remplit au fur et à mesure. apres() : une fois tout ajouté."""
        self.page.occuper(True)
        total, refus = len(fichiers), []

        def suivant(_=None):
            if not fichiers:
                self.page.occuper(False)
                self.remplir()
                self.page.dire(self.t("sons_refusees", noms=", ".join(refus)) if refus else
                               self.t(self.cle + ("ajoutees_choix" if self.a_la_main() else "ajoutees")),
                               "ambre" if refus else "ok")
                if apres:
                    apres()
                return
            f = fichiers.pop(0)
            self.page.dire(self.t("sons_conversion", n=total - len(fichiers), total=total))

            def fini(r):
                if isinstance(r, Exception):
                    raison = str(r) if isinstance(r, musiques_jeu.MauvaisFichier) else "illisible"
                    debut = self.cle if raison in ("court", "long") else "sons_"
                    refus.append(f"{Path(f).name} ({self.t(debut + 'refus_' + raison)})")
                self.remplir()
                suivant()
            self.app.executer(lambda: self.biblio.ajouter(f), fini)
        suivant()


class Musiques(Vue):
    cle = "sons_"

    def __init__(self, page, parent):
        self.biblio = musiques_jeu.Bibliotheque(systeme.dossier_preferences() / "musiques")
        super().__init__(page, parent)

    def regler(self, c):
        self.jeu = self.reglage(c, "sons_melanger", "sons_note_melanger", "sons_jeu", "1")
        tk.Frame(c, bg=C["bord"], height=1).pack(fill="x")
        self.ambiances = self.reglage(c, "sons_ambiances", "sons_note_ambiances", "sons_ambiances", "0")
        return [self.jeu]

    @staticmethod
    def duree(s):
        return f"{int(s) // 60}:{int(s) % 60:02}"

    def source_du_jeu(self, nom):
        return musiques_jeu.fichier_du_jeu(self.app.dossier_jeu.get(), nom)

    def repere(self):
        return self.grilles[0][1][6]

    def remplir_choix(self):
        """Où passe chaque musique (toutes ses pièces : Nico ne trouvait pas la sienne, 23/12/2026), son titre et sa durée."""
        barre = tk.Frame(self.carte_choix.corps, bg=C["panneau"])
        barre.pack(fill="x", pady=(0, 4))
        tk.Label(barre, text=self.t("sons_chercher_piece"), font=self.P(10, "bold"), fg=C["texte"], bg=C["panneau"]).pack(side="left")
        champ = tk.Frame(barre, bg=C["carte"], padx=10)
        champ.pack(side="left", padx=(12, 0))
        tk.Label(champ, text="\uE721" if self.P.icones else "⌕", font=self.P.icone(10), fg=C["discret"], bg=C["carte"]).pack(side="left")
        self.cherche = tk.StringVar(self)
        tk.Entry(champ, textvariable=self.cherche, font=self.P(10), bg=C["carte"], fg=C["texte"], relief="flat",
                 insertbackground=C["texte"], width=28, highlightthickness=0).pack(side="left", ipady=6, padx=(8, 0))
        self.trouvees = tk.Label(barre, font=self.P(9), fg=C["discret"], bg=C["panneau"])
        self.trouvees.pack(side="left", padx=12)
        for famille in ("musique", "scene"):
            if self.grilles:
                tk.Frame(self.carte_choix.corps, bg=C["bord"], height=1).pack(fill="x", pady=(10, 0))
            tk.Label(self.carte_choix.corps, text=self.t(f"sons_titre_{famille}"), font=self.P(10, "bold"), fg=C["accent"],
                     bg=C["panneau"], anchor="w").pack(fill="x", pady=(8, 4))
            g = tk.Frame(self.carte_choix.corps, bg=C["panneau"])
            g.pack(fill="x")
            lignes = []
            for nom in musiques_jeu.OU_CHOISIR:
                if musiques_jeu.famille(nom) == famille:
                    lieux = musiques_jeu.pieces(nom) or [self.t("sons_ecran_fin")]
                    titre, m = musiques_jeu.MUSIQUES[nom][7], musiques_jeu.MUSIQUES[nom]
                    l = self.ligne(g, nom, lieux[0], (f"{titre}  ·  " if titre else "") + self.duree(m[2] / m[4]))
                    l.lieux, l.cles = lieux, sans_accents(f"{titre} " + " ".join(lieux))
                    l.autres = Texte(l.textes, self.P, "  ·  ".join(lieux[1:]), taille=9)
                    if lieux[1:]:
                        l.autres.pack(fill="x")
                    lignes.append(l)
            self.grilles.append((g, lignes))
        self._ranger()
        self.peindre_places()
        self.cherche.trace_add("write", lambda *_: self._chercher())

    def _montrees(self, lignes):
        """Lignes qui répondent à la recherche ; la pièce cherchée passe en titre."""
        mots, vues = sans_accents(self.cherche.get()).split(), []
        for l in lignes:
            if all(m in l.cles for m in mots):
                lieux = sorted(l.lieux, key=lambda x: not all(m in sans_accents(x) for m in mots))
                l.titre.configure(text=lieux[0])
                l.autres.configure(text="  ·  ".join(lieux[1:]))
                vues.append(l)
            else:
                l.grid_forget()
        return vues

    def _chercher(self):
        self._ranger()
        n = sum(bool(l.winfo_manager()) for _, lignes in self.grilles for l in lignes)
        self.trouvees.configure(text=self.t("resultats_recherche", n=n) if self.cherche.get().strip() else "")

    def preparer(self):
        """Ce qu'il faut installer, ou None : travail(dossier)."""
        jeu, amb, seules, main = self.jeu.get(), self.ambiances.get(), self.mode.get() == "seules", {}
        perso = []
        if self.a_la_main():
            main = self.biblio.choix()
        elif self.perso.get():
            perso = [m["id"] for m in self.biblio.liste()]
        if jeu or amb or perso or main:
            return lambda dossier: musiques_jeu.installer(
                dossier, musiques_jeu.tirer(jeu, amb, perso, seules, main=main), self.biblio)

    def melange(self):
        return self.jeu.get() or self.ambiances.get() or not self.a_la_main()

    enlever, etat = staticmethod(musiques_jeu.retirer), staticmethod(musiques_jeu.etat)


class Bruits(Vue):
    cle = "bruits_"

    def __init__(self, page, parent):
        self.biblio = sons_jeu.Bibliotheque(systeme.dossier_preferences() / "bruitages")
        self.catalogue = self.groupes = None
        self.lecture = False                                # sons du jeu en train d'être lus
        super().__init__(page, parent)

    def regler(self, c):
        self.familles = {}
        for i, famille in enumerate(sons_jeu.FAMILLES):
            if i:
                tk.Frame(c, bg=C["bord"], height=1).pack(fill="x")
            self.familles[famille] = self.reglage(c, f"sons_{famille}", f"sons_note_{famille}", f"sons_bruits_{famille}", "0")
        tk.Frame(c, bg=C["bord"], height=1).pack(fill="x")
        self.japonais = self.reglage(c, "sons_japonais", "sons_note_japonais", "sons_bruits_japonais", "1")
        Texte(c, self.P, self.t("sons_note_bruits"), fg=C["discret"], taille=9).pack(fill="x", pady=(8, 0))
        return list(self.familles.values())

    @staticmethod
    def duree(s):
        return f"{s:.1f} s"

    def source_du_jeu(self, son):
        dossier = self.app.dossier_jeu.get()
        return lambda: sons_jeu.lire_un(dossier, son)

    def repere(self):
        return self.tous

    def nom_groupe(self, g):
        if g in ENNEMIS:
            nom, _, numero = ENNEMIS[g].rpartition(" ") if ENNEMIS[g][-2:-1] == " " else (ENNEMIS[g], "", "")
            nom = nom[1:] if nom[0] == "=" else self.t(nom)
            return f"{nom} ({numero})" if numero else nom
        if g in ARMES:
            nom, *suite = [x if isinstance(x, str) else nom_officiel(x, self.app.langue) for x in ARMES[g]]
            return f"{nom} ({suite[0]})" if suite else nom
        return musiques_jeu.PIECES.get(g[1:], g[1:].upper())

    def remplir_choix(self):
        """Trop de sons pour une seule liste : une famille, puis un ennemi, une arme ou une pièce."""
        c, P = self.carte_choix.corps, self.P
        self.famille = tk.StringVar(self, "ennemis")
        haut = tk.Frame(c, bg=C["panneau"])
        haut.pack(fill="x")
        Segment(haut, P, [(f, self.t(f"bruits_fam_{f}")) for f in sons_jeu.FAMILLES], self.famille,
                self._famille_change).pack(side="left")
        self.choix_groupe = ttk.Combobox(haut, state="readonly", font=P(10), height=18)
        self.choix_groupe.pack(side="left", fill="x", expand=True, padx=(12, 0))
        self.choix_groupe.bind("<<ComboboxSelected>>", lambda _: self._groupe_change())
        self.tous = tk.Frame(c, bg=C["panneau"])
        self.tous.pack(fill="x", pady=(12, 4))
        self.b_tous = Bouton(self.tous, P, self.t("sons_modifier"), lambda: self.modifier(
            [s for s, _ in self._sons()], self.nom_groupe(self._groupe())))
        self.b_tous.pack(side="right")
        self.lib_tous = tk.Label(self.tous, text=self.t("bruits_chargement"), font=P(10, "bold"), fg=C["accent"],
                                 bg=C["panneau"], anchor="w", width=1)
        self.lib_tous.pack(side="left", fill="x", expand=True)
        g = tk.Frame(c, bg=C["panneau"])
        g.pack(fill="x")
        self.grilles = [(g, [])]
        self.b_tous.actif(False)
        self.charger()

    def charger(self):
        """Lit les sons du jeu une seule fois, dans un fil."""
        dossier = self.app.dossier_jeu.get()
        if self.catalogue or self.lecture or not self.grilles:
            return
        if not dossier:
            self.lib_tous.configure(text=self.t("qdv_pas_de_jeu"))
            return

        def fini(r):
            if not self.winfo_exists():
                return
            self.lecture = False
            if isinstance(r, Exception):
                self.lib_tous.configure(text=self.t("qdv_erreur", erreur=str(r)))
                return
            self.catalogue = r
            self._famille_change()
        self.lecture = True
        self.app.executer(lambda: sons_jeu.catalogue(dossier), fini)

    def _famille_change(self):
        if self.catalogue:
            self.groupes = sorted(self.catalogue[self.famille.get()],
                                  key=lambda g: self.nom_groupe(g) if self.famille.get() == "ennemis" else g)
            self._noms_groupes()
            self.choix_groupe.current(0)
            self._groupe_change()

    def _noms_groupes(self):
        """Noms de la liste déroulante ; « (3) » : sons changés dans ce groupe."""
        choix, ici = self.biblio.choix(), self.choix_groupe.current()
        noms = []
        for g in self.groupes:
            n = sum(s in choix for s, _ in self.catalogue[self.famille.get()][g])
            noms.append(self.nom_groupe(g) + (f"   →  {n}" if n else ""))
        self.choix_groupe.configure(values=noms)
        if 0 <= ici < len(noms):
            self.choix_groupe.current(ici)

    def _groupe(self):
        return self.groupes[max(0, self.choix_groupe.current())]

    def _sons(self):
        return self.catalogue[self.famille.get()][self._groupe()]

    def _groupe_change(self):
        g = self.grilles[0][0]
        for w in g.winfo_children():
            w.destroy()
        self.places, self.lignes_jeu = {}, {}
        sons, nom = self._sons(), self.nom_groupe(self._groupe())
        self.lib_tous.configure(text=self.t("bruits_tous", n=len(sons)))
        self.b_tous.actif(True)
        self.grilles = [(g, [self.ligne(g, s, self.t("bruits_son", n=i + 1), self.duree(d),
                                        entier=f"{nom}  ·  {self.t('bruits_son', n=i + 1)}")
                             for i, (s, d) in enumerate(sons)])]
        self._ranger()
        self.peindre_places()
        self.peindre_ecoute()
        self.choix_groupe.selection_clear()

    def peindre_places(self):
        super().peindre_places()
        if self.groupes:
            self._noms_groupes()

    def preparer(self):
        familles, main, perso = [f for f, var in self.familles.items() if var.get()], {}, []
        if self.a_la_main():
            main = self.biblio.choix()
        elif self.perso.get():
            perso = [m["id"] for m in self.biblio.liste()]
        seules = self.mode.get() == "seules"
        japonais = self.japonais.get()
        if familles or main:
            return lambda dossier: sons_jeu.installer(dossier, familles, None, perso, seules, main, self.biblio, japonais)

    def melange(self):
        return not self.a_la_main()

    enlever, etat = staticmethod(sons_jeu.retirer), staticmethod(sons_jeu.etat)


class Sons(Page):
    sous = "sons_intro"

    def construire(self):
        P, t = self.P, self.t
        self.ecoute, self.occupe, self.vues = Ecoute(self.app), False, {}
        # installation : toujours visible sous la zone qui défile (la liste des musiques est longue)
        bas = Carte(self, P)
        bas.pack(side="bottom", fill="x", pady=(12, 0))
        l = tk.Frame(bas.corps, bg=C["panneau"])
        l.pack(fill="x")
        self.b_installer = Bouton(l, P, "", self.installer, genre="primaire", icone_="de")
        self.b_installer.pack(side="left")
        self.b_origine = Bouton(l, P, "", self.origine)
        self.b_origine.pack(side="left", padx=(10, 0))
        self.etat = Texte(l, P, "", taille=9)
        self.etat.pack(side="left", fill="x", expand=True, padx=(16, 0))
        self.choix_vue = tk.StringVar(self, self.app.prefs.get("sons_vue", "musiques"))
        if self.choix_vue.get() not in ("musiques", "bruits"):
            self.choix_vue.set("musiques")
        haut = tk.Frame(self, bg=self["bg"])
        haut.pack(fill="x", pady=(0, 12))
        Segment(haut, P, (("musiques", t("sons_vue_musiques")), ("bruits", t("sons_vue_bruits"))), self.choix_vue,
                self._vue_change).pack(side="left")
        self.b_exporter = Bouton(haut, P, t("pack_exporter"), self.exporter_pack)
        self.b_exporter.pack(side="right", padx=(8, 0))
        self.b_importer = Bouton(haut, P, t("pack_importer"), self.importer_pack)
        self.b_importer.pack(side="right")
        self.b_importer.actif(musiques_jeu.conversion_possible())
        self.zone = Defilable(self)
        self.zone.pack(fill="both", expand=True)
        for nom, classe in (("musiques", Musiques), ("bruits", Bruits)):
            self.vues[nom] = classe(self, self.zone.interieur)
        self._vue_change()

    @property
    def vue(self):
        return self.vues.get(self.choix_vue.get())

    def _vue_change(self):
        self.app.prefs.set("sons_vue", self.choix_vue.get())
        for v in self.vues.values():
            v.pack_forget()
        self.vue.pack(fill="x")
        self.zone.toile.yview_moveto(0)
        self.b_origine.texte(self.t(self.vue.cle + "origine"))
        self.nommer_bouton()
        self.a_l_affichage()

    def nommer_bouton(self):
        if self.vue:
            self.b_installer.texte(self.t("sons_installer" if self.vue.melange() else "sons_installer_choix"))

    def peindre_ecoute(self):
        for v in self.vues.values():
            v.peindre_ecoute()
        tourne = bool(self.app.etat and self.app.etat.tourne)
        self.app.musique.en_pause(tourne or self.ecoute.ident is not None)       # pas deux musiques à la fois

    def occuper(self, oui):
        self.occupe = oui
        for b in (self.b_installer, self.b_origine, self.b_exporter):
            b.actif(not oui)
        self.b_importer.actif(not oui and musiques_jeu.conversion_possible())
        for v in self.vues.values():
            v.b_ajouter.actif(not oui and musiques_jeu.conversion_possible())

    # ------------------------------------------------------------------ pack de sons (les deux vues ensemble)
    def exporter_pack(self):
        if self.occupe:
            return
        biblios = {n: v.biblio for n, v in self.vues.items()}
        if not any(b.liste() for b in biblios.values()):
            self.dire(self.t("pack_vide"), "ambre")
            return
        if not dialogue(self.app, self.t("pack_exporter"), self.t("pack_droits"), self.t("pack_continuer"), self.t("annuler")):
            return
        fichier = filedialog.asksaveasfilename(parent=self, title=self.t("pack_exporter"), defaultextension=".zip",
                                               initialfile="RE_HD_Remaster_sons.zip", filetypes=[(self.t("pack_type"), "*.zip")])
        if fichier:
            self.ecrire_pack(fichier)

    def ecrire_pack(self, fichier):
        biblios = {n: v.biblio for n, v in self.vues.items()}
        main = [n for n, v in self.vues.items() if v.a_la_main()]
        self._pack(lambda: pack_sons.exporter(fichier, biblios, main),
                   lambda n: self.dire(self.t("pack_exporte", n=n, nom=Path(fichier).name), "ok"))

    def importer_pack(self):
        if self.occupe:
            return
        fichier = filedialog.askopenfilename(parent=self, title=self.t("pack_importer"),
                                             filetypes=[(self.t("pack_type"), "*.zip")])
        if fichier:
            self.lire_pack(fichier)

    def lire_pack(self, fichier):
        biblios = {n: v.biblio for n, v in self.vues.items()}

        def fini(r):
            for nom, v in self.vues.items():
                if r[nom]["a_la_main"]:                    # réglé comme chez la personne qui a fait le pack
                    v.mode.set("choix")
                    v._mode_change(defiler=False)
                v.remplir()
            refus = sum(p["refuses"] for p in r.values())
            texte = self.t("pack_importe", m=r["musiques"]["ajoutes"], b=r["bruits"]["ajoutes"],
                           p=sum(p["places"] for p in r.values()))
            self.dire(texte + (" " + self.t("pack_refuses", n=refus) if refus else ""), "ambre" if refus else "ok")
        self._pack(lambda: pack_sons.importer(fichier, biblios), fini)

    def _pack(self, travail, bien):
        self.occuper(True)
        self.dire(self.t("pack_en_cours"))

        def fini(r):
            self.occuper(False)
            if isinstance(r, pack_sons.MauvaisPack):
                self.dire(self.t("pack_mauvais"), "danger")
            elif isinstance(r, Exception):
                self.dire(self.t("qdv_erreur", erreur=str(r)), "danger")
            else:
                bien(r)
        self.app.executer(travail, fini)

    # ------------------------------------------------------------------ jeu
    def dire(self, texte, couleur="doux"):
        self.etat.configure(text=texte, fg=C[couleur])

    def installer(self):
        """La vue affichée seulement ; une partie décochée retrouve ses sons d'origine."""
        travail = self.vue.preparer()
        if travail is None:
            self.dire(self.t(self.vue.cle + "rien"), "ambre")
            return
        self._lancer(travail, self.vue.cle + "installees", True)

    def origine(self):
        self._lancer(self.vue.enlever, self.vue.cle + "remises", False)

    def _lancer(self, travail, message, jeu_voulu):
        dossier = self.app.dossier_jeu.get()

        def fil():
            if systeme.jeu_lance():
                raise systeme.JeuLance()
            if dossier:
                travail(dossier)
            elif jeu_voulu:
                raise FileNotFoundError(self.t("qdv_pas_de_jeu"))

        def fini(r):
            self.occuper(False)
            if isinstance(r, systeme.JeuLance):
                self.dire(self.t("qdv_jeu_lance_option"), "ambre")
            elif isinstance(r, Exception):
                self.dire(self.t("qdv_erreur", erreur=str(r)), "danger")
            else:
                self.app.toast(self.t(message), "ok")
                self.montrer_etat()
        self.occuper(True)
        self.dire(self.t("sons_en_cours"))
        self.app.executer(fil, fini)

    def montrer_etat(self):
        if self.occupe:
            return
        dossier = self.app.dossier_jeu.get()
        e = self.vue.etat(dossier) if dossier else None
        if e is None:
            self.dire(self.t(self.vue.cle + "etat_origine"), "discret")
        elif self.app.etat and self.app.etat.trouve and self.app.etat.dll != "ok":
            self.dire(self.t("sons_etat_dll"), "ambre")
        else:
            self.dire(self.t(self.vue.cle + "etat", n=e[0], m=e[1]), "ok")

    def a_l_affichage(self):
        self.montrer_etat()

    def etat_change(self, etat):
        self.montrer_etat()
        self.vues["bruits"].charger()                      # le jeu vient peut-être d'être trouvé

    def destroy(self):                                     # changement de langue ou de thème
        self.ecoute.arreter()
        super().destroy()


PAGE = Sons
