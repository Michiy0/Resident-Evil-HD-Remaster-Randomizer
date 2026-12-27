"""Palette, polices, icônes et style ttk du prototype.

Choix : un noir bleuté profond, des surfaces en 3 niveaux (fond < panneau < carte), un seul rouge vif pour
l'action principale, l'ambre pour les mises en garde. Les icônes viennent de la police d'icônes de Windows 11
(Segoe Fluent Icons) : nettes à toutes les tailles et sans aucun dessin pixel par pixel au démarrage."""
from tkinter import font as tkfont
from tkinter import ttk

C = {
    "fond": "#0e1014",         # zone de contenu
    "rail": "#090a0d",         # barre latérale
    "panneau": "#14171d",      # cartes
    "carte": "#1a1e26",        # éléments posés sur une carte (champs, lignes d'options au survol)
    "survol": "#232835",
    "bord": "#262b36",
    "texte": "#eef0f4",
    "doux": "#a3abb9",
    "discret": "#6e7686",
    "grise": "#4a5160",
    "accent": "#e5484d",       # rouge Umbrella, plus lumineux que l'ancien bordeaux
    "accent_survol": "#f2555a",
    "accent_fond": "#2a1418",  # fond teinté de rouge (élément choisi)
    "ok": "#3dd68c",
    "ok_fond": "#10291d",
    "ambre": "#f5b544",
    "ambre_fond": "#2c2210",
    "danger": "#ff6369",
    "danger_fond": "#2d1215",
    "lien": "#7cb4ff",
    "or": "#e2b93b",
}
BASE = dict(C)                 # palette sans thème, pour revenir en arrière

# Thèmes de saison (Jojo, 16-17/12/2026) : surfaces franchement teintées (Halloween violet nuit, Noël vert sapin),
# accent et textes secondaires accordés ; les couleurs de sens (ok, ambre, danger, familles d'objets, difficultés)
# restent les mêmes pour garder leur lecture
PALETTES = {
    "halloween": {"fond": "#1a0e24", "rail": "#100718", "panneau": "#25132f", "carte": "#2f193b", "survol": "#3c2049",
                  "bord": "#4b2a5e", "doux": "#c3abd3", "discret": "#8c779c", "grise": "#5c4a6b",
                  "accent": "#ff7518", "accent_survol": "#ff9140", "accent_fond": "#3d1d0a"},
    "noel": {"fond": "#0a1d13", "rail": "#05130c", "panneau": "#0f2a1b", "carte": "#153523", "survol": "#1d442d",
             "bord": "#265a3c", "doux": "#a9c7b5", "discret": "#6f8f7c", "grise": "#4a6655",
             "accent": "#e5383b", "accent_survol": "#f25356", "accent_fond": "#3b1416"},
}


def saison(jour):
    """« halloween » du 10 octobre au 2 novembre, « noel » du 1er décembre au 6 janvier, sinon None."""
    if (jour.month == 10 and jour.day >= 10) or (jour.month == 11 and jour.day <= 2):
        return "halloween"
    if jour.month == 12 or (jour.month == 1 and jour.day <= 6):
        return "noel"
    return None


def id_saison(jour):
    """Identifiant de la période en cours (le choix du joueur vaut pour cette période-là)."""
    nom = saison(jour)
    if nom == "noel":
        return f"noel-{jour.year if jour.month == 12 else jour.year - 1}"
    if nom == "halloween":
        return f"halloween-{jour.year}"
    return f"avant-noel-{jour.year}" if jour.month == 11 else f"avant-halloween-{jour.year}"


def appliquer_palette(nom):
    """Change les couleurs EN PLACE (tous les modules partagent le même dictionnaire C) ; « aucun » : palette de base."""
    C.clear()
    C.update(BASE)
    C.update(PALETTES.get(nom, {}))


# Couleurs des familles d'objets (spoiler / indices), comme l'appli
FAMILLES = {"cle": C["or"], "enigme": "#c39bff", "arme": "#ff6b6b", "soin": C["ok"], "munitions": C["lien"],
            "ruban": "#36d6e7", "defense": "#ff8fc7", "ennemi": "#ff9f45", "porte": "#c9a27a", "meme": "#ffffff"}
# Une couleur par difficulté (Jojo, 13/12/2026) : du vert (très facile) au rouge (expert)
DIFFICULTE_COULEURS = {"Très facile": C["ok"], "Facile": C["lien"], "Normal": C["ambre"], "Difficile": C["danger"]}
TONS = {"note": C["discret"], "alerte": C["ambre"], "danger": C["danger"], "ok": C["ok"]}

# Icônes : (Segoe Fluent Icons, repli Unicode pour Linux / Steam Deck)
ICONES = {"accueil": ("", "⌂"), "generer": ("⚄", "⚄"), "seed": ("", "◉"),
          "qualite": ("", "⚙"), "archipelago": ("", "◎"), "projet": ("", "♥"), "credits": ("", "☺"), "clavier": ("", "⌨"),
          "jouer": ("", "▶"), "dossier": ("", "▤"), "de": ("⚄", "⚄"), "maj": ("", "↓"),
          "rafraichir": ("", "⟳"), "chercher": ("", "⌕"), "ok": ("", "✓"),
          "alerte": ("", "!"), "steam": ("", "▣"), "copier": ("", "⧉"),
          "cle": ("", "⚿"), "langue": ("", "A"), "supprimer": ("", "✕"), "lien": ("", "→"),
          "chevron": ("", "›"), "oeil": ("", "◉"), "manette": ("", "▣"), "cafe": ("\uEC32", "\u2615"),
          "sons": ("\uE8D6", "\u266B"), "son": ("\uE767", "\u266A"), "muet": ("\uE74F", "\u266A")}


class Polices:
    def __init__(self, langue):
        familles = set(tkfont.families())
        premiere = lambda *noms: next((n for n in noms if n in familles), noms[-1])   # noqa: E731
        if langue == "ja":
            texte = premiere("Yu Gothic UI", "Noto Sans CJK JP", "Noto Sans JP", "Droid Sans Fallback", "Helvetica")
            titre = texte
        elif langue == "zh":
            texte = premiere("Microsoft YaHei UI", "Noto Sans CJK SC", "WenQuanYi Micro Hei", "Helvetica")
            titre = texte
        else:
            texte = premiere("Segoe UI Variable Text", "Segoe UI", "Noto Sans", "Cantarell", "DejaVu Sans",
                             "Helvetica")
            titre = premiere("Segoe UI Variable Display", "Segoe UI Semibold", texte)
        self.icones = "Segoe Fluent Icons" in familles or "Segoe MDL2 Assets" in familles
        self.famille_icones = "Segoe Fluent Icons" if "Segoe Fluent Icons" in familles else "Segoe MDL2 Assets"
        self.texte, self.titre = texte, titre
        self.mono = premiere("Cascadia Mono", "Consolas", "DejaVu Sans Mono", "Courier")

    def __call__(self, taille=10, *styles, titre=False):
        return (self.titre if titre else self.texte, taille, *styles)

    def icone(self, taille=12):
        return (self.famille_icones, taille) if self.icones else (self.texte, taille)


# icônes dessinées par l'appli (widgets.EtiquetteIcone) au lieu d'une police : le dé (Segoe Fluent Icons n'en a pas,
# et la police d'emoji coûtait 0,3 s au démarrage)
DESSINS = {"generer", "de"}


def police_icone(polices, nom, taille):
    return polices.icone(taille)


def icone(polices, nom):
    fluent, repli = ICONES[nom]
    return fluent if polices.icones else repli


def appliquer(racine, P):
    """Style ttk (thème clam recoloré). Utilisé seulement pour ce que ttk fait bien : champs, listes, tableaux."""
    racine.configure(bg=C["fond"])
    s = ttk.Style(racine)
    s.theme_use("clam")
    s.configure(".", background=C["fond"], foreground=C["texte"], font=P(10), bordercolor=C["bord"],
                lightcolor=C["bord"], darkcolor=C["bord"], troughcolor=C["carte"], focuscolor=C["accent"],
                selectbackground=C["accent"], selectforeground="#ffffff", insertcolor=C["texte"])
    s.map(".", foreground=[("disabled", C["grise"])])
    s.configure("TEntry", fieldbackground=C["carte"], foreground=C["texte"], padding=(10, 7),
                bordercolor=C["bord"], lightcolor=C["carte"], darkcolor=C["carte"])
    s.map("TEntry", bordercolor=[("focus", C["accent"])], lightcolor=[("focus", C["accent"])],
          fieldbackground=[("disabled", C["panneau"]), ("readonly", C["carte"])])
    s.configure("TCombobox", fieldbackground=C["carte"], background=C["carte"], foreground=C["texte"],
                arrowcolor=C["doux"], bordercolor=C["bord"], lightcolor=C["carte"], darkcolor=C["carte"],
                padding=(10, 6))
    s.map("TCombobox", fieldbackground=[("disabled", C["panneau"]), ("readonly", C["carte"])],
          foreground=[("disabled", C["grise"]), ("readonly", C["texte"])],
          selectbackground=[("readonly", C["carte"])], selectforeground=[("readonly", C["texte"])],
          background=[("active", C["survol"])], bordercolor=[("focus", C["accent"])])
    for cle, valeur in (("background", C["carte"]), ("foreground", C["texte"]), ("selectBackground", C["accent"]),
                        ("selectForeground", "#ffffff"), ("font", P(10)), ("borderWidth", 0)):
        racine.option_add(f"*TCombobox*Listbox.{cle}", valeur)
    s.layout("Fin.Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
        ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
    s.configure("Fin.Vertical.TScrollbar", background=C["survol"], troughcolor=C["fond"], borderwidth=0,
                bordercolor=C["fond"], lightcolor=C["survol"], darkcolor=C["survol"], width=8, gripcount=0)
    s.map("Fin.Vertical.TScrollbar", background=[("active", C["grise"])])
    s.configure("Tableau.Treeview", background=C["panneau"], fieldbackground=C["panneau"], foreground=C["texte"],
                rowheight=30, font=P(10), borderwidth=0, relief="flat")
    s.map("Tableau.Treeview", background=[("selected", C["survol"])], foreground=[("selected", "#ffffff")])
    s.configure("Tableau.Treeview.Heading", background=C["panneau"], foreground=C["discret"], relief="flat",
                font=P(9, "bold"), padding=(10, 8), borderwidth=0)
    s.map("Tableau.Treeview.Heading", background=[("active", C["carte"])])
    s.layout("Tableau.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])


def barre_titre_sombre(fenetre):
    """Barre de titre sombre sous Windows 10/11 (sans effet ailleurs)."""
    try:
        import ctypes
        fenetre.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(fenetre.winfo_id())
        valeur = ctypes.c_int(1)
        for attribut in (20, 19):
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attribut, ctypes.byref(valeur), 4) == 0:
                break
        # légende de la fenêtre de la même couleur que la barre latérale (Windows 11 seulement)
        couleur = ctypes.c_int(int(C["rail"][5:7] + C["rail"][3:5] + C["rail"][1:3], 16))
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(couleur), 4)
    except Exception:
        pass


def melange(a, b, t):
    """Couleur entre a et b (t de 0 à 1)."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))

