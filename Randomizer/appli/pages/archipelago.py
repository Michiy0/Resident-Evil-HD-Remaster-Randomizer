"""Archipelago : bandeau d'état toujours visible, puis Jouer / Préparer / En jeu / Journal (sélecteur).
Le client est celui de l'appli (client_archipelago.Client), dans un fil ; ses messages passent par la file de
l'appli (jamais d'appel à Tk depuis le fil). Le client invisible est cette appli lancée avec --archipelago
(fenetre.lancer), avec les mêmes réglages (fichier de préférences commun)."""
import json
import re
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import textes

from .. import systeme
from ..theme import C, TONS, icone
from ..widgets import Bouton, Carte, Defilable, Interrupteur, Segment, Texte, ecrire, journal
from . import Page

BOUTONS_MANETTE = (("A", 0x1000), ("B", 0x2000), ("X", 0x4000), ("Y", 0x8000), ("LB", 0x100), ("RB", 0x200),
                   ("L3", 0x40), ("R3", 0x80), ("Select", 0x20), ("Start", 0x10), ("↑", 0x1), ("↓", 0x2),
                   ("←", 0x4), ("→", 0x8))
SPECIALES = {"space": (0x20, "Espace / Space"), "Tab": (0x09, "Tab"), "Return": (0x0D, "Entrée / Enter"),
             "BackSpace": (0x08, "⌫"), "Insert": (0x2D, "Insert"), "Delete": (0x2E, "Delete"), "Home": (0x24, "Home"),
             "End": (0x23, "End"), "Prior": (0x21, "Page ↑"), "Next": (0x22, "Page ↓"), "Left": (0x25, "←"),
             "Up": (0x26, "↑"), "Right": (0x27, "→"), "Down": (0x28, "↓")}


def vk(keysym):
    if len(keysym) == 1 and keysym.isascii() and keysym.isalnum():
        return ord(keysym.upper())
    if keysym.startswith("KP_") and keysym[3:].isdigit():
        return 0x60 + int(keysym[3:])
    if keysym[:1] == "F" and keysym[1:].isdigit() and 1 <= int(keysym[1:]) <= 24:
        return 0x6F + int(keysym[1:])
    return SPECIALES.get(keysym, (None,))[0]


def nom_touche(code):
    if 0x30 <= code <= 0x39 or 0x41 <= code <= 0x5A:
        return chr(code)
    if 0x60 <= code <= 0x69:
        return f"Num {code - 0x60}"
    if 0x6A <= code <= 0x6F:
        return "Num " + "*+,-./"[code - 0x6A]
    if 0x70 <= code <= 0x87:
        return f"F{code - 0x6F}"
    if (0xBA <= code <= 0xC0 or 0xDB <= code <= 0xDF or code == 0xE2) and systeme.SOUS_WINDOWS:     # choisie en jeu
        import ctypes
        signe = ctypes.windll.user32.MapVirtualKeyW(code, 2) & 0xFFFF
        if signe > 32:
            return chr(signe)
    return next((n for c, n in SPECIALES.values() if c == code), f"0x{code:02X}")


# touches qui servent dans le menu en jeu : refusées pour l'ouvrir (les mêmes que touche_permise dans menu_jeu.h)
DU_MENU = (0x08, 0x09, 0x0D, 0x1B, 0x20, 0x21, 0x22, 0x25, 0x26, 0x27, 0x28)


def touches_interface(dossier):
    """Touches du menu en jeu et du tracker, choisies en jeu ou ici ; mêmes valeurs de départ que la DLL."""
    def lire(cle, defaut, ou=systeme.INTERFACE):
        try:
            return int(systeme.lire_ini(dossier, cle, ou) or "", 0) if dossier else defaut
        except ValueError:
            return defaut
    anciennes, n = (0x70, 0x71, 0x72, 0x73, 0x75), lire("ouvrir", 0)
    malle = ("randomizer.ini", "Randomizer")
    return {"touche_menu": lire("touche_menu", anciennes[n] if 0 <= n < 5 else 0x70),
            "touche_tracker": lire("touche_tracker", lire("ToucheTracker", 0x54, malle)),
            "malle": lire("ToucheMalle", 0x42, malle)}


class Archipelago(Page):
    sous = "carte_archipelago"

    def construire(self):
        P, t, prefs = self.P, self.t, self.app.prefs
        app = self.app
        if not hasattr(app, "ap"):                         # survit au changement de langue
            # serveur vide par défaut : l'exemple grisé le montre (le vrai port change à chaque partie)
            app.ap = {"serveur": tk.StringVar(app, prefs.get("ap_serveur", "")),
                      "joueur": tk.StringVar(app, prefs.get("ap_joueur", "")), "mdp": tk.StringVar(app),
                      "deathlink": tk.BooleanVar(app, prefs.get("ap_deathlink") == "1"),
                      "client": None, "messages": [], "vue": tk.StringVar(app, "jouer")}
            app.ap["deathlink"].trace_add("write", lambda *_: prefs.set(
                "ap_deathlink", "1" if app.ap["deathlink"].get() else "0"))
        self.ap = app.ap
        self.capture = None

        # bandeau d'état, sur une seule ligne et à la hauteur du bouton (Jojo, 12/12/2026 : tuile trop grande) :
        # ● état · joueur · serveur · dernier message ............................ [Activer / Désactiver]
        b = tk.Frame(self, bg=C["panneau"], highlightthickness=1, highlightbackground=C["bord"])
        b.pack(fill="x", pady=(0, 12))
        self.bouton = Bouton(b, P, "", self.basculer, genre="primaire")
        self.bouton.pack(side="right", padx=(12, 10), pady=8)
        ligne = tk.Frame(b, bg=C["panneau"])
        ligne.pack(side="left", fill="x", expand=True, padx=(18, 0))
        self.point = tk.Label(ligne, text="●", font=P(11), bg=C["panneau"])
        self.point.pack(side="left")
        self.etiquette = tk.Label(ligne, font=P(11, "bold"), bg=C["panneau"], fg=C["texte"])
        self.etiquette.pack(side="left", padx=(8, 0))
        self.detail = tk.Label(ligne, font=P(10), bg=C["panneau"], fg=C["discret"])
        self.detail.pack(side="left", padx=(16, 0))
        # dernier message du journal, à la suite (coupé s'il est trop long : il est en entier dans Journal)
        self.dernier = tk.Label(ligne, font=P(9), bg=C["panneau"], fg=C["discret"], anchor="w")
        self.dernier.pack(side="left", fill="x", expand=True, padx=(16, 0))

        Segment(self, P, (("jouer", t("ap_onglet_jouer")), ("preparer", t("ap_onglet_preparer")),
                          ("en_jeu", t("ap_onglet_en_jeu")), ("journal", t("carte_ap_journal"))),
                self.ap["vue"], self.changer_vue).pack(anchor="w", pady=(0, 12))
        self.vues = {}
        for nom in ("jouer", "preparer", "en_jeu"):
            z = Defilable(self)
            self.vues[nom] = z
        self.champs = []
        self.vue_jouer(self.vues["jouer"].interieur)
        self.vue_preparer(self.vues["preparer"].interieur)
        self.vue_en_jeu(self.vues["en_jeu"].interieur)
        j = journal(self, P, hauteur=10)
        self.journal = j.texte
        self.vues["journal"] = j
        for heure, msg, genre in self.ap["messages"]:
            self._afficher_message(heure, msg, genre)
        self.changer_vue()
        self.afficher_etat()

    # ------------------------------------------------------------------ vues
    def _champ(self, parent, ligne, cle, var, cache=False, exemple=""):
        tk.Label(parent, text=self.t(cle), font=self.P(10, "bold"), fg=C["texte"], bg=C["panneau"]).grid(
            row=ligne, column=0, sticky="w", pady=5, padx=(0, 16))
        e = ttk.Entry(parent, textvariable=var, width=30, font=self.P(10), show="•" if cache else "")
        e.grid(row=ligne, column=1, sticky="w", pady=5)
        self.champs.append(e)
        if exemple:
            # exemple grisé dans la case vide, effacé dès qu'on tape (Jojo, 16/12/2026)
            ex = tk.Label(e, text=exemple, font=self.P(10), fg=C["grise"], bg=C["carte"], cursor="xterm")
            ex.bind("<Button-1>", lambda _: e.focus_set())

            def montrer(*_):
                if var.get():
                    ex.place_forget()
                else:
                    ex.place(x=10, rely=0.5, anchor="w")
            var.trace_add("write", montrer)
            montrer()

    def vue_jouer(self, c):
        P, t = self.P, self.t
        cx = Carte(c, P, t("carte_ap_connexion"))
        cx.pack(fill="x")
        grille = tk.Frame(cx.corps, bg=C["panneau"])
        grille.pack(side="left", anchor="n")
        for i, (cle, nom, cache, exemple) in enumerate((
                ("ap_serveur", "serveur", False, "archipelago.gg:38281"),
                ("ap_joueur", "joueur", False, t("ap_ex_joueur")),
                ("ap_mot_de_passe", "mdp", True, t("ap_ex_mdp")))):
            self._champ(grille, i, cle, self.ap[nom], cache, exemple)
        dl = tk.Frame(grille, bg=C["panneau"])
        dl.grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))
        Interrupteur(dl, self.ap["deathlink"]).pack(side="left")
        tk.Label(dl, text=t("ap_deathlink"), font=P(10), fg=C["texte"], bg=C["panneau"]).pack(side="left", padx=10)
        self.note_nom = Texte(grille, P, t("ap_nom_verrouille"), fg=C["discret"], taille=9)
        self.note_nom.grid(row=4, column=0, columnspan=2, sticky="we", pady=(8, 0))
        droite = tk.Frame(cx.corps, bg=C["panneau"])
        droite.pack(side="left", fill="both", expand=True, padx=(32, 0))
        Texte(droite, P, t("ap_fermer_appli"), fg=C["ok"], gras=True).pack(fill="x")
        Texte(droite, P, t("ap_note_activer_court"), fg=C["discret"], taille=9).pack(fill="x", pady=(8, 0))
        self.cadre_linux = tk.Frame(c, bg=C["fond"])
        self.option_linux = tk.StringVar(self)
        if systeme.SOUS_LINUX:
            lin = Carte(self.cadre_linux, P, t("ap_option_linux"))
            lin.pack(fill="x", pady=(14, 0))
            ttk.Entry(lin.corps, textvariable=self.option_linux, font=(P.mono, 9), state="readonly").pack(fill="x")
            Bouton(lin.corps, P, t("copier"), self.copier_linux, icone_="copier").pack(anchor="w", pady=(8, 0))
        m = Carte(c, P, t("carte_ap_malle"))
        m.pack(fill="x", pady=(14, 0))
        m.configure(highlightbackground=C["or"])
        self.rappel = Texte(m.corps, P, "", fg=C["texte"])
        self.rappel.pack(fill="x")
        plus = tk.Label(m.corps, text=t("ap_malle_plus"), font=P(10, "underline"), fg=C["lien"], bg=C["panneau"],
                        cursor="hand2")
        plus.pack(anchor="w", pady=(6, 0))
        plus.bind("<ButtonRelease-1>", lambda _: (self.ap["vue"].set("en_jeu"), self.changer_vue()))

    def vue_preparer(self, c):
        P, t = self.P, self.t
        i = Carte(c, P, t("carte_archipelago"))
        i.pack(fill="x")
        Texte(i.corps, P, t("ap_resume"), fg=C["doux"]).pack(fill="x")
        lien = tk.Label(i.corps, text="archipelago.gg  ↗", font=P(10, "bold"), fg=C["lien"], bg=C["panneau"],
                        cursor="hand2")
        lien.pack(anchor="w", pady=(8, 0))
        lien.bind("<ButtonRelease-1>", lambda _: __import__("webbrowser").open("https://archipelago.gg"))
        deux = tk.Frame(c, bg=C["fond"])
        deux.pack(fill="x", pady=(14, 0))
        deux.columnconfigure((0, 1), weight=1, uniform="ap")
        e1 = Carte(deux, P, t("ap_carte_monde"))
        e1.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        Texte(e1.corps, P, t("ap_prep_monde"), fg=C["doux"]).pack(fill="x")
        self.b_apworld = Bouton(e1.corps, P, t("ap_apworld"), self.installer_apworld, genre="primaire")
        self.b_apworld.pack(anchor="w", pady=(14, 0))
        # version installée dans Archipelago comparée à celle de l'appli (16/12/2026, demande de Jojo)
        self.etat_monde = Texte(e1.corps, P, "", fg=C["discret"], taille=9)
        self.etat_monde.pack(fill="x", pady=(8, 0))
        self.afficher_etat_apworld()
        e2 = Carte(deux, P, t("ap_carte_yaml"))
        e2.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        Texte(e2.corps, P, t("ap_prep_yaml"), fg=C["doux"]).pack(fill="x")
        # ce que le .yaml va reprendre (et, si Archipelago ne l'accepte pas, pourquoi le bouton est bloqué)
        self.yaml_choix = Texte(e2.corps, P, "", fg=C["discret"], taille=9)
        self.yaml_choix.pack(fill="x", pady=(8, 0))
        g = tk.Frame(e2.corps, bg=C["panneau"])
        g.pack(anchor="w", pady=(10, 0))
        self._champ(g, 0, "ap_joueur", self.ap["joueur"])
        bs = tk.Frame(e2.corps, bg=C["panneau"])
        bs.pack(anchor="w", pady=(10, 0))
        self.b_creer_yaml = Bouton(bs, P, t("ap_yaml"), self.creer_yaml, genre="primaire")
        self.b_creer_yaml.pack(side="left")
        self.b_yaml = Bouton(bs, P, t("ap_yaml_emplacement"), self.montrer_yaml, icone_="dossier")
        self.b_yaml.pack(side="left", padx=(8, 0))

    def vue_en_jeu(self, c):
        P, t = self.P, self.t
        m = Carte(c, P, t("carte_ap_malle"))
        m.pack(fill="x")
        m.configure(highlightbackground=C["or"])
        self.touches_txt = tk.Label(m.corps, font=P(13, "bold"), fg=C["or"], bg=C["panneau"], anchor="w",
                                    justify="left")
        self.touches_txt.pack(fill="x")
        self.comment = Texte(m.corps, P, "", fg=C["doux"])
        self.comment.pack(fill="x", pady=(8, 0))
        tk.Label(m.corps, text=t("ap_touches_titre").upper(), font=P(8, "bold"), fg=C["or"], bg=C["panneau"]).pack(
            anchor="w", pady=(16, 6))
        r = tk.Frame(m.corps, bg=C["panneau"])
        r.pack(anchor="w")
        tk.Label(r, text=t("ap_touche_clavier"), font=P(10), fg=C["texte"], bg=C["panneau"]).grid(
            row=0, column=0, sticky="w", padx=(0, 14), pady=4)
        self.b_touche = Bouton(r, P, "", self.capturer, icone_="clavier")      # touche de clavier
        self.b_touche.grid(row=0, column=1, sticky="w", pady=4)
        tk.Label(r, text=t("ap_touche_manette"), font=P(10), fg=C["texte"], bg=C["panneau"]).grid(
            row=1, column=0, sticky="w", padx=(0, 14), pady=4)
        mf = tk.Frame(r, bg=C["panneau"])
        mf.grid(row=1, column=1, sticky="w", pady=4)
        # icône de manette, dans une case comme celle du clavier au-dessus (Jojo, 12/12/2026)
        tk.Label(mf, text=icone(P, "manette"), font=P.icone(10), fg=C["texte"], bg=C["carte"], padx=13,
                 pady=6).pack(side="left", fill="y", padx=(0, 8))
        noms = [n for n, _ in BOUTONS_MANETTE]
        self.b1, self.b2 = tk.StringVar(self), tk.StringVar(self)
        for i, v in enumerate((self.b1, self.b2)):
            if i:
                tk.Label(mf, text="+", font=P(11, "bold"), fg=C["doux"], bg=C["panneau"]).pack(side="left", padx=8)
            cb = ttk.Combobox(mf, values=noms if i == 0 else ["—"] + noms, textvariable=v, state="readonly", width=8,
                              font=P(10))
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>", lambda _: self.enregistrer_manette())
        self.etat_touches = Texte(m.corps, P, t("ap_touches_note"), fg=C["discret"], taille=9)
        self.etat_touches.pack(fill="x", pady=(10, 0))
        self.afficher_touches()

        j = Carte(c, P, t("carte_ap_en_jeu"))
        j.pack(fill="x", pady=(14, 0))
        j.corps.columnconfigure((0, 1), weight=1, uniform="pts")
        for n, cle in enumerate(("ap_point_objets", "ap_point_messages", "ap_point_recus", "ap_point_defense",
                                 "ap_point_cles", "ap_point_fin", "ap_point_deathlink")):
            titre, suite = (re.split(r"\s?:\s|：", t(cle), maxsplit=1) + [""])[:2]
            f = tk.Frame(j.corps, bg=C["panneau"])
            f.grid(row=n // 2, column=n % 2, sticky="nwe", pady=(0, 12), padx=(0, 20) if n % 2 == 0 else 0)
            tk.Label(f, text=titre if suite else "", font=P(10, "bold"), fg=C["texte"], bg=C["panneau"],
                     anchor="w").pack(fill="x")
            Texte(f, P, (suite[:1].upper() + suite[1:]) if suite else titre, fg=C["doux"], taille=9).pack(fill="x")

    def changer_vue(self):
        for v in self.vues.values():
            v.pack_forget()
        self.vues[self.ap["vue"].get()].pack(fill="both", expand=True)

    # ------------------------------------------------------------------ état
    def actif(self):
        return self.app.prefs.get("ap_auto") == "1"

    def afficher_etat(self):
        en_cours, actif = self.ap["client"] is not None, self.actif()
        cle, couleur = (("ap_etat_connexion", C["or"]) if en_cours else ("ap_etat_active", C["ok"]) if actif
                        else ("ap_etat_inactif", C["discret"]))
        self.point.configure(fg=couleur)
        self.etiquette.configure(text=self.t(cle), fg=couleur if en_cours or actif else C["texte"])
        self.detail.configure(text=f"{self.ap['joueur'].get()}  ·  {self.ap['serveur'].get()}" if actif or en_cours
                              else "")
        self.bouton.texte(self.t("ap_desactiver" if actif and not en_cours else "ap_activer"))
        self.bouton.genre_("secondaire" if actif else "primaire")
        self.bouton.actif(not en_cours)
        for e in self.champs:
            e.state(["disabled"] if en_cours or actif else ["!disabled"])
        if actif and not en_cours:
            self.note_nom.grid()
        else:
            self.note_nom.grid_remove()
        self.app.peindre_archipelago()                         # tuile de l'en-tête
        dossier = self.dossier_yaml()
        self.b_yaml.actif(dossier.is_dir() and any(dossier.glob("*.yaml")))
        self.afficher_choix_yaml()
        if systeme.SOUS_LINUX and actif:
            self.option_linux.set(f"{self.commande_client()} & {systeme.OPTION_PROTON}")
            self.cadre_linux.pack(fill="x", after=self.vues["jouer"].interieur.winfo_children()[0])
        else:
            self.cadre_linux.pack_forget()

    def message(self, msg, genre="info"):
        heure = time.strftime("%H:%M:%S")
        self.ap["messages"].append((heure, msg, genre))
        del self.ap["messages"][:-300]
        self._afficher_message(heure, msg, genre)

    def _afficher_message(self, heure, msg, genre):
        texte = f"{heure}  {textes.rendre(msg, self.app.langue)}"
        ton = {"ok": "ok", "alerte": "alerte"}.get(genre)
        ecrire(self.journal, texte, ton)
        self.dernier.configure(text=texte, fg=TONS.get(ton, C["discret"]))

    def commande_client(self):
        import steam_raccourci
        exe, _d, options = steam_raccourci.commande_appli(systeme.POINT_ENTREE)   # cette appli (exe ou script)
        return " ".join(x for x in (f'"{exe}"', options, "--archipelago") if x)

    # ------------------------------------------------------------------ activer / désactiver
    def basculer(self):
        app, prefs = self.app, self.app.prefs
        if self.ap["client"] is not None:
            return
        dossier = Path(app.dossier_jeu.get() or ".")
        if self.actif():
            prefs.set("ap_auto", "0")
            if systeme.SOUS_WINDOWS and (dossier / "randomizer.ini").exists() and not systeme.jeu_lance():
                systeme.ecrire_ini(dossier, "ClientArchipelago", None)
            self.message(textes.Msg("ap_desactive"), "ok")
            self.afficher_etat()
            return
        serveur, joueur = self.ap["serveur"].get().strip(), self.ap["joueur"].get().strip()
        if not serveur or not joueur:
            return self.message(textes.Msg("ap_champs_vides"), "alerte")
        if not (dossier / "bhd.exe").exists():
            return self.message(textes.Msg("ap_jeu_introuvable"), "alerte")
        if systeme.jeu_lance():
            return self.message(textes.Msg("ap_fermer_jeu"), "alerte")
        import client_archipelago
        try:
            donnees = json.loads(systeme.ressource(client_archipelago.FICHIER_DONNEES).read_text(encoding="utf-8"))
        except (OSError, AttributeError, ValueError):
            return self.message(textes.Msg("ap_donnees_absentes"), "alerte")
        prefs.set("ap_serveur", serveur)
        prefs.set("ap_joueur", joueur)
        langue = app.langue
        self.ap["client"] = client_archipelago.Client(
            serveur, joueur, self.ap["mdp"].get(), dossier, donnees, lambda: langue,
            lambda msg, genre: app.file.put((self._recu, (msg, genre))), une_fois=True,
            deathlink=self.ap["deathlink"].get())
        self.afficher_etat()
        self.ap["client"].start()

    def _recu(self, r):
        msg, genre = r
        page = self.app.pages.get("archipelago", self)         # la page a pu être refaite (langue)
        if genre != "etat":
            return page.message(msg, genre)
        client = self.ap["client"]
        if msg == "active":
            page.activation_reussie()
        if msg in ("active", "deconnecte") and client and (msg == "active" or not client.is_alive()):
            client.arreter()
            self.ap["client"] = None
        page.afficher_etat()

    def activation_reussie(self):
        dossier, prefs = Path(self.app.dossier_jeu.get()), self.app.prefs
        prefs.set("ap_mdp", self.ap["mdp"].get())
        prefs.set("ap_dossier", str(dossier))
        prefs.set("ap_auto", "1")
        try:
            systeme.ecrire_ini(dossier, "MessagesJeu", "1")
            import icones_jeu
            icones_jeu.fabriquer(dossier)
            if systeme.SOUS_WINDOWS:
                systeme.ecrire_ini(dossier, "ClientArchipelago", self.commande_client())
        except Exception:
            pass
        self.message(textes.Msg("ap_active_windows" if systeme.SOUS_WINDOWS else "ap_active_linux"), "ok")

    def copier_linux(self):
        systeme.copier_texte(self.app, self.option_linux.get())
        self.message(textes.Msg("ap_option_copiee"), "ok")

    # ------------------------------------------------------------------ préparer
    def installer_apworld(self):
        import client_archipelago
        source = systeme.ressource(client_archipelago.FICHIER_APWORLD)
        if not source:
            return self.message(textes.Msg("ap_apworld_absent"), "alerte")
        ecrits = client_archipelago.installer_apworld(source)
        for chemin in ecrits:
            self.message(textes.Msg("ap_apworld_installe", chemin=chemin), "ok")
        self.afficher_etat_apworld()
        if ecrits:
            return
        chemin = filedialog.asksaveasfilename(title=self.t("ap_apworld"), initialfile=client_archipelago.FICHIER_APWORLD,
                                              defaultextension=".apworld", filetypes=[("Archipelago", "*.apworld")])
        if chemin:
            import shutil
            shutil.copyfile(source, chemin)
            self.message(textes.Msg("ap_apworld_enregistre", chemin=chemin), "ok")

    def afficher_etat_apworld(self):
        """Ligne sous le bouton : monde à jour, ancien, absent, ou Archipelago introuvable ; libellé du bouton."""
        import client_archipelago as ca
        if not hasattr(self, "etat_monde"):
            return
        livre, installes = ca.etat_apworld(systeme.ressource(ca.FICHIER_APWORLD))
        v = livre or "?"
        cle, couleur, bouton = "ap_monde_introuvable", C["discret"], "ap_apworld"
        if installes:
            versions = [i for _, i in installes]
            plus_vieille = min(versions, key=lambda x: ca.cle_version(x) if x else ())
            if plus_vieille is None:
                cle = "ap_monde_absent"
            elif ca.cle_version(plus_vieille) < ca.cle_version(livre):
                cle, couleur, bouton = "ap_monde_ancien", C["ambre"], "ap_apworld_maj"
            elif ca.cle_version(plus_vieille) > ca.cle_version(livre):
                cle, couleur = "ap_monde_recent", C["ambre"]
            else:
                cle, couleur = "ap_monde_a_jour", C["ok"]
            installe = plus_vieille or "?"
        else:
            installe = "?"
        self.etat_monde.configure(text=self.t(cle, v=v, installe=installe), fg=couleur)
        self.b_apworld.texte(self.t(bouton))

    def dossier_yaml(self):
        return systeme.DOSSIER_YAML

    def _probleme_texte(self):
        """Explication si Archipelago n'accepte pas le personnage / la difficulté choisis, sinon None."""
        modele = self.app.modele
        probleme = modele and modele.probleme_archipelago()
        if not probleme:
            return None
        perso, diff, acceptes = probleme
        liste = " · ".join(f"{p} : {', '.join(self.t('diff_' + d) for d in ds)}" for p, ds in acceptes.items())
        return self.t("ap_yaml_difficulte", perso=perso, diff=self.t("diff_" + diff), acceptes=liste)

    def afficher_choix_yaml(self):
        modele = self.app.modele
        if modele is None:
            return self.app.quand_metier_pret(self.afficher_choix_yaml)
        probleme = self._probleme_texte()
        if probleme:
            self.yaml_choix.configure(text=probleme, fg=C["ambre"])
        else:
            choix = (f"{modele.personnage.get()} · {self.t('diff_' + modele.difficulte)} · "
                     f"{self.t('partie_ufp' if modele.ufp else 'partie_nouvelle')}")
            self.yaml_choix.configure(text=self.t("ap_yaml_reprend", choix=choix), fg=C["discret"])
        self.b_creer_yaml.actif(probleme is None)

    def a_l_affichage(self):
        self.afficher_choix_yaml()                       # le joueur a pu changer de difficulté entre-temps
        self.afficher_etat_apworld()                     # monde peut-être installé / changé entre-temps

    def creer_yaml(self):
        joueur = self.ap["joueur"].get().strip()
        if not joueur:
            return self.message(textes.Msg("ap_yaml_nom"), "alerte")
        modele = self.app.modele
        if modele is None:
            return
        probleme = self._probleme_texte()
        if probleme:                                     # sécurité : jamais de .yaml qu'Archipelago refuserait
            self.afficher_choix_yaml()
            return self.message(probleme, "alerte")
        chemin = self.dossier_yaml() / (re.sub(r'[\\/:*?"<>|]', "_", joueur) + ".yaml")
        try:
            chemin.parent.mkdir(parents=True, exist_ok=True)
            chemin.write_text(modele.yaml(joueur, self.ap["deathlink"].get(), systeme.VERSION), encoding="utf-8")
        except OSError as e:
            return self.message(textes.Msg("ap_seed_erreur", e=e), "alerte")
        self.app.prefs.set("ap_yaml", str(chemin))
        self.message(textes.Msg("ap_yaml_cree", chemin=str(chemin)), "ok")
        self.afficher_etat()

    def montrer_yaml(self):
        dossier = self.dossier_yaml()
        fichiers = sorted(dossier.glob("*.yaml"), key=lambda f: f.stat().st_mtime) if dossier.is_dir() else []
        if not fichiers:
            return self.message(textes.Msg("ap_yaml_absent"), "alerte")
        dernier = Path(self.app.prefs.get("ap_yaml", "") or ".")
        systeme.montrer_fichier(dernier if dernier.is_file() and dernier.parent == dossier else fichiers[-1])

    # ------------------------------------------------------------------ touches de la malle
    def touches(self):
        dossier, valeurs = self.app.dossier_jeu.get(), []
        for cle, defaut in (("ToucheMalle", 0x42), ("BoutonsMalle", 0xC0)):
            brut = systeme.lire_ini(dossier, cle) if dossier else None
            try:
                valeurs.append(int(brut, 0) if brut else defaut)
            except ValueError:
                valeurs.append(defaut)
        return valeurs

    def afficher_touches(self):
        touche, masque = self.touches()
        boutons = [n for n, b in BOUTONS_MANETTE if masque & b]
        noms = {"clavier": nom_touche(touche), "manette": " + ".join(boutons) or "—"}
        self.rappel.configure(text=self.t("ap_malle_rappel", **noms))
        self.touches_txt.configure(text=self.t("ap_malle_touches2", **noms))
        self.comment.configure(text=self.t("ap_malle_comment", **noms))
        if self.capture is None:
            self.b_touche.texte(noms["clavier"])
        self.b1.set(boutons[0] if boutons else "A")
        self.b2.set(boutons[1] if len(boutons) > 1 else "—")

    def _ecrire_touche(self, cle, valeur):
        try:
            systeme.ecrire_ini(self.app.dossier_jeu.get(), cle, str(valeur))
        except systeme.JeuLance:
            self.etat_touches.configure(text=self.t("qdv_jeu_lance_option"), fg=C["ambre"])
            return
        except OSError as e:
            self.etat_touches.configure(text=str(e), fg=C["ambre"])
            return
        self.etat_touches.configure(text=self.t("ap_touches_enregistrees"), fg=C["ok"])

    def capturer(self):
        if self.capture is not None or getattr(self.app, "capture_touche", False):
            return
        self.app.capture_touche = True
        self.b_touche.texte("…")
        self.etat_touches.configure(text=self.t("ap_touche_attente"), fg=C["ambre"])

        def touche(e):
            self.app.unbind_all("<KeyPress>")
            self.capture, self.app.capture_touche = None, False
            if e.keysym != "Escape":
                code = vk(e.keysym)
                if code is None:
                    self.etat_touches.configure(text=self.t("ap_touche_invalide"), fg=C["ambre"])
                elif code in [v for k, v in touches_interface(self.app.dossier_jeu.get()).items() if k != "malle"]:
                    self.etat_touches.configure(text=self.t("touche_prise"), fg=C["ambre"])
                else:
                    self._ecrire_touche("ToucheMalle", code)
            self.afficher_touches()
            return "break"
        self.capture = self.app.bind_all("<KeyPress>", touche)

    def enregistrer_manette(self):
        b1, b2 = self.b1.get(), self.b2.get()
        if b1 == b2:
            self.etat_touches.configure(text=self.t("ap_touches_identiques"), fg=C["ambre"])
        else:
            self._ecrire_touche("BoutonsMalle", sum(b for n, b in BOUTONS_MANETTE if n in (b1, b2)))
        self.afficher_touches()


PAGE = Archipelago
