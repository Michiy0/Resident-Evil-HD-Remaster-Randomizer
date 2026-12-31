"""
Prépare une version publiable du projet dans le dossier publication/ :

  publication/depot/                  les fichiers à mettre sur GitHub (et seulement eux)
  publication/ResidentEvilHDRemasterRandomizer-v<x>-windows.zip à joindre à une « Release » GitHub ou à envoyer aux testeurs
                                      (Resident Evil HD Remaster Randomizer.exe + LISEZ-MOI.txt + README.txt)

Seuls les fichiers de la liste FICHIERS sont copiés : sauvegardes, fichiers du jeu, outils de tiers et
seeds générées ne peuvent pas partir par erreur. Le tableur publié n'a pas l'onglet « Vocabulaire Benn ».
L'exe du zip est construit à partir de ces fichiers publiés (donc avec le tableur publié).

    python preparer_publication.py             tout : le dépôt, les archives normales, « …-simple » et « …-nexus »
    python preparer_publication.py --normal    le dépôt et les archives normales seulement
    python preparer_publication.py --simple    archives « …-simple… » : l'appli sans thèmes de saison ni
                                               musique de fond, le même randomizer ; ne touche pas à publication/depot
    python preparer_publication.py --nexus     archives « …-nexus… » sans aucune mise à jour automatique (Nexus Mods la
                                               refuse) ; ne touche pas à publication/depot
"""
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "Randomizer"))
from appli.version import VERSION  # noqa: E402  (nouvelle appli, 0.9.10 : lancer.pyw + paquet appli/)

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "publication"
DEPOT = SORTIE / "depot"

LEGAL = ("LICENSE", "NOTICE")          # licence et mention d'auteur, jointes à chaque archive

# source (dans ce dossier)  ->  destination (dans le dépôt)
FICHIERS = {
    "README.md": "README.md",
    "LICENSE": "LICENSE",
    "NOTICE": "NOTICE",                                  # mention d'auteur à garder (GPLv3, article 7(b))
    ".gitignore": ".gitignore",
    # le README dans les autres langues (en et fr tirés de README.md par readmes_separes()) et les lisez-moi
    # mis dans les archives
    "docs/README.en.md": "docs/README.en.md",
    "docs/README.fr.md": "docs/README.fr.md",
    "docs/README.de.md": "docs/README.de.md",
    "docs/README.es.md": "docs/README.es.md",
    "docs/README.it.md": "docs/README.it.md",
    "docs/README.pt.md": "docs/README.pt.md",
    "docs/README.ru.md": "docs/README.ru.md",
    "docs/README.ja.md": "docs/README.ja.md",
    "docs/README.zh.md": "docs/README.zh.md",
    "docs/LISEZ-MOI_windows.txt": "docs/LISEZ-MOI_windows.txt",
    "docs/LISEZ-MOI_linux.txt": "docs/LISEZ-MOI_linux.txt",
    "docs/README_windows.txt": "docs/README_windows.txt",
    "docs/README_linux.txt": "docs/README_linux.txt",
    "docs/LISEZ-MOI_deck.txt": "docs/LISEZ-MOI_deck.txt",
    "docs/README_deck.txt": "docs/README_deck.txt",
    "preparer_publication.py": "preparer_publication.py",
    "donnees_randomizer_RE1.xlsx": "donnees_randomizer_RE1.xlsx",
    "DLL/randomizer.c": "DLL/randomizer.c",
    "DLL/messages_jeu.c": "DLL/messages_jeu.c",          # messages en jeu (Archipelago), compilé avec randomizer.c
    "DLL/discord.c": "DLL/discord.c",
    "DLL/noms_pieces.h": "DLL/noms_pieces.h",
    "DLL/interface_jeu.h": "DLL/interface_jeu.h",
    "DLL/archipelago_jeu.h": "DLL/archipelago_jeu.h",    # page Archipelago du menu en jeu
    "DLL/menu_jeu.h": "DLL/menu_jeu.h",                  # menu de réglages en jeu
    "DLL/lieux_carte.h": "DLL/lieux_carte.h",            # tracker : points des objets sur la carte
    "DLL/acces_carte.h": "DLL/acces_carte.h",            # tracker : accès aux lieux
    "DLL/acces_tracker.h": "DLL/acces_tracker.h",
    "DLL/xinput1_4.def": "DLL/xinput1_4.def",
    "DLL/compiler.bat": "DLL/compiler.bat",
    "DLL/compiler.sh": "DLL/compiler.sh",
    "DLL/LISEZMOI.md": "DLL/LISEZMOI.md",
    # nouvelle appli (0.9.10, 13/12/2026) : point d'entrée lancer.pyw + paquet appli/ ; application.py (ancienne
    # appli) n'est plus publiée
    "Randomizer/lancer.pyw": "Randomizer/lancer.pyw",
    "Randomizer/appli/__init__.py": "Randomizer/appli/__init__.py",
    "Randomizer/appli/credits_donnees.py": "Randomizer/appli/credits_donnees.py",
    "Randomizer/appli/musique.py": "Randomizer/appli/musique.py",
    "Randomizer/appli/discord_linux.py": "Randomizer/appli/discord_linux.py",
    "Randomizer/appli/decor.py": "Randomizer/appli/decor.py",   # thèmes (oubli de la 0.9.11 : l'appli plantait)
    "Randomizer/appli/fenetre.py": "Randomizer/appli/fenetre.py",
    "Randomizer/appli/i18n.py": "Randomizer/appli/i18n.py",
    "Randomizer/appli/manette_nav.py": "Randomizer/appli/manette_nav.py",
    "Randomizer/appli/modele.py": "Randomizer/appli/modele.py",
    "Randomizer/appli/portraits.py": "Randomizer/appli/portraits.py",
    "Randomizer/appli/systeme.py": "Randomizer/appli/systeme.py",
    "Randomizer/appli/theme.py": "Randomizer/appli/theme.py",
    "Randomizer/appli/version.py": "Randomizer/appli/version.py",
    "Randomizer/appli/widgets.py": "Randomizer/appli/widgets.py",
    "Randomizer/appli/pages/__init__.py": "Randomizer/appli/pages/__init__.py",
    "Randomizer/appli/pages/accueil.py": "Randomizer/appli/pages/accueil.py",
    "Randomizer/appli/pages/archipelago.py": "Randomizer/appli/pages/archipelago.py",
    "Randomizer/appli/pages/yaml_archipelago.py": "Randomizer/appli/pages/yaml_archipelago.py",
    "Randomizer/appli/pages/credits.py": "Randomizer/appli/pages/credits.py",
    "Randomizer/appli/pages/generer.py": "Randomizer/appli/pages/generer.py",
    "Randomizer/appli/pages/projet.py": "Randomizer/appli/pages/projet.py",
    "Randomizer/appli/pages/qualite.py": "Randomizer/appli/pages/qualite.py",
    "Randomizer/appli/pages/seed.py": "Randomizer/appli/pages/seed.py",
    "Randomizer/appli/pages/sons.py": "Randomizer/appli/pages/sons.py",
    "Randomizer/pack_sons.py": "Randomizer/pack_sons.py",  # partager ses sons
    "Randomizer/sons_jeu.py": "Randomizer/sons_jeu.py",  # bruitages aléatoires (pris dans le jeu du joueur)
    "Randomizer/musiques_jeu.py": "Randomizer/musiques_jeu.py",  # musiques aléatoires et personnelles (mesures seulement)
    "Randomizer/generateur_seed.py": "Randomizer/generateur_seed.py",
    "Randomizer/importer_journal.py": "Randomizer/importer_journal.py",
    "Randomizer/textes.py": "Randomizer/textes.py",
    "Randomizer/noms_objets.py": "Randomizer/noms_objets.py",
    "Randomizer/logique_cles.py": "Randomizer/logique_cles.py",
    "Randomizer/modeles_sol.py": "Randomizer/modeles_sol.py",
    "Randomizer/textes_interface.py": "Randomizer/textes_interface.py",   # textes de l'interface en jeu
    "Randomizer/icones_jeu.py": "Randomizer/icones_jeu.py",  # planche d'icônes fabriquée depuis le jeu du joueur
    "Randomizer/qualite_vie.py": "Randomizer/qualite_vie.py",  # onglet Qualité de vie (réglages config.ini du jeu)
    "Randomizer/steam_raccourci.py": "Randomizer/steam_raccourci.py",  # bouton « Ajouter à Steam »
    "Randomizer/creer_art_steam.py": "Randomizer/creer_art_steam.py",  # images Steam (faites depuis notre logo)
    "Randomizer/creer_version_exe.py": "Randomizer/creer_version_exe.py",  # informations de version de l'exe
    "Randomizer/steam_jaquette.png": "Randomizer/steam_jaquette.png",
    "Randomizer/steam_banniere.png": "Randomizer/steam_banniere.png",
    "Randomizer/steam_fond.png": "Randomizer/steam_fond.png",
    "Randomizer/steam_logo.png": "Randomizer/steam_logo.png",
    "Randomizer/manette_steam_deck.vdf": "Randomizer/manette_steam_deck.vdf",
    "Randomizer/manette.py": "Randomizer/manette.py",
    "Randomizer/mise_a_jour.py": "Randomizer/mise_a_jour.py",
    "Randomizer/ws_mini.py": "Randomizer/ws_mini.py",                    # WebSocket minimal (Archipelago)
    "Randomizer/client_archipelago.py": "Randomizer/client_archipelago.py",  # client Archipelago (onglet)
    "Randomizer/modele_archipelago.py": "Randomizer/modele_archipelago.py",  # pièce au logo (objets Archipelago)
    "Randomizer/archipelago_donnees.json": "Randomizer/archipelago_donnees.json",  # lieux / objets (construire_apworld)
    "Randomizer/melange_ennemis.py": "Randomizer/melange_ennemis.py",      # ennemis aléatoires (tirage)
    "Randomizer/melange_portes.py": "Randomizer/melange_portes.py",
    "Randomizer/logique_portes.py": "Randomizer/logique_portes.py",
    "Randomizer/acces_tracker.py": "Randomizer/acces_tracker.py",      # couleurs du tracker selon l'accès
    # mesures relevées dans le jeu, sans les textes ni les colonnes de la table de Benn (accord de Jojo, 23/12/2026)
    "Randomizer/portes_jeu.py": "Randomizer/portes_jeu.py",
    "Randomizer/fichiers_ennemis.py": "Randomizer/fichiers_ennemis.py",  # extraction des fichiers des ennemis
    "Randomizer/fichiers_ennemis.json": "Randomizer/fichiers_ennemis.json",  # liste (noms + MD5, aucun fichier Capcom)
    "Randomizer/re_hd_remaster.apworld": "Randomizer/re_hd_remaster.apworld",  # monde Archipelago (bouton d'installation)
    "Randomizer/noms_jeu.py": "Randomizer/noms_jeu.py",
    "images/appli_generer_fr.png": "images/appli_generer_fr.png",
    "images/appli_accueil_fr.png": "images/appli_accueil_fr.png",
    "images/appli_accueil_en.png": "images/appli_accueil_en.png",
    "images/appli_cles_fr.png": "images/appli_cles_fr.png",
    "images/appli_cles_en.png": "images/appli_cles_en.png",
    "images/appli_chaos_fr.png": "images/appli_chaos_fr.png",
    "images/appli_chaos_en.png": "images/appli_chaos_en.png",
    "images/appli_portes_fr.png": "images/appli_portes_fr.png",
    "images/appli_portes_en.png": "images/appli_portes_en.png",
    "images/appli_spoiler_fr.png": "images/appli_spoiler_fr.png",
    "images/appli_generer_en.png": "images/appli_generer_en.png",
    "images/appli_spoiler_en.png": "images/appli_spoiler_en.png",
    "images/appli_indices_fr.png": "images/appli_indices_fr.png",
    "images/appli_indices_en.png": "images/appli_indices_en.png",
    "images/appli_sons_fr.png": "images/appli_sons_fr.png",
    "images/appli_sons_en.png": "images/appli_sons_en.png",
    "images/appli_qualite_fr.png": "images/appli_qualite_fr.png",
    "images/appli_qualite_en.png": "images/appli_qualite_en.png",
    "images/appli_archipelago_fr.png": "images/appli_archipelago_fr.png",
    "images/appli_archipelago_en.png": "images/appli_archipelago_en.png",
    "images/appli_archipelago_jeu_fr.png": "images/appli_archipelago_jeu_fr.png",
    "images/appli_archipelago_jeu_en.png": "images/appli_archipelago_jeu_en.png",
    "images/avant_apres.gif": "images/avant_apres.gif",
    "images/messages_archipelago.gif": "images/messages_archipelago.gif",
    "images/logo_archipelago_tourne.gif": "images/logo_archipelago_tourne.gif",   # logo Archipelago qui tourne (README)
    "Randomizer/creer_icone.py": "Randomizer/creer_icone.py",
    "Randomizer/construire_exe.bat": "Randomizer/construire_exe.bat",
    "Randomizer/construire_linux.sh": "Randomizer/construire_linux.sh",
    "Randomizer/linux/install.sh": "Randomizer/linux/install.sh",
    "Randomizer/linux/uninstall.sh": "Randomizer/linux/uninstall.sh",
    # appli Steam Deck (0.9.11, 17/12/2026) : pygame, manette, plein écran ; même cœur que l'appli ordinateur
    "Randomizer/lancer_deck.py": "Randomizer/lancer_deck.py",
    "Randomizer/construire_deck_linux.sh": "Randomizer/construire_deck_linux.sh",
    "Randomizer/deck/__init__.py": "Randomizer/deck/__init__.py",
    "Randomizer/deck/app.py": "Randomizer/deck/app.py",
    "Randomizer/deck/choix.py": "Randomizer/deck/choix.py",
    "Randomizer/deck/elements.py": "Randomizer/deck/elements.py",
    "Randomizer/deck/moteur.py": "Randomizer/deck/moteur.py",
    "Randomizer/deck/style.py": "Randomizer/deck/style.py",
    "Randomizer/deck/textes.py": "Randomizer/deck/textes.py",
    "Randomizer/deck/ecrans/__init__.py": "Randomizer/deck/ecrans/__init__.py",
    "Randomizer/deck/ecrans/accueil.py": "Randomizer/deck/ecrans/accueil.py",
    "Randomizer/deck/ecrans/archipelago.py": "Randomizer/deck/ecrans/archipelago.py",
    "Randomizer/deck/ecrans/yaml_archipelago.py": "Randomizer/deck/ecrans/yaml_archipelago.py",
    "Randomizer/deck/ecrans/clavier.py": "Randomizer/deck/ecrans/clavier.py",
    "Randomizer/deck/ecrans/dossier.py": "Randomizer/deck/ecrans/dossier.py",
    "Randomizer/deck/ecrans/generer.py": "Randomizer/deck/ecrans/generer.py",
    "Randomizer/deck/ecrans/liste.py": "Randomizer/deck/ecrans/liste.py",
    "Randomizer/deck/ecrans/pieces.py": "Randomizer/deck/ecrans/pieces.py",
    "Randomizer/deck/ecrans/qualite.py": "Randomizer/deck/ecrans/qualite.py",
    "Randomizer/deck/ecrans/sons.py": "Randomizer/deck/ecrans/sons.py",
    "Randomizer/deck/ecrans/seed.py": "Randomizer/deck/ecrans/seed.py",
    "Randomizer/icone.ico": "Randomizer/icone.ico",
    "Randomizer/icone.png": "Randomizer/icone.png",
    "Randomizer/creer_logo.py": "Randomizer/creer_logo.py",
    "Randomizer/logo.png": "Randomizer/logo.png",
    "Randomizer/logo_entete.png": "Randomizer/logo_entete.png",
    "Randomizer/logo_bana.png": "Randomizer/logo_bana.png",
    "Randomizer/logo_credits.png": "Randomizer/logo_credits.png",
    "Randomizer/logo_entete_2.png": "Randomizer/logo_entete_2.png",
    "Randomizer/logo_credits_2.png": "Randomizer/logo_credits_2.png",
    "Randomizer/icone_2.png": "Randomizer/icone_2.png",
    "Randomizer/icone_2.ico": "Randomizer/icone_2.ico",
    "Randomizer/avatar_nico.png": "Randomizer/avatar_nico.png",
    "Randomizer/avatar_nefer.png": "Randomizer/avatar_nefer.png",
    "Randomizer/avatar_arver.png": "Randomizer/avatar_arver.png",
    "Randomizer/avatar_bana.png": "Randomizer/avatar_bana.png",
    "Randomizer/avatar_jojo.png": "Randomizer/avatar_jojo.png",
    "Randomizer/avatar_jojo_anime.png": "Randomizer/avatar_jojo_anime.png",
    "Randomizer/nico_1.wav": "Randomizer/nico_1.wav",
    "Randomizer/nico_2.wav": "Randomizer/nico_2.wav",
    "Randomizer/bana_noel.mp3": "Randomizer/bana_noel.mp3",
    "Randomizer/bana_noel.png": "Randomizer/bana_noel.png",
    "Randomizer/bana_noel_2.png": "Randomizer/bana_noel_2.png",
    "Randomizer/musique_aucun.ogg": "Randomizer/musique_aucun.ogg",
    "Randomizer/musique_halloween.ogg": "Randomizer/musique_halloween.ogg",
    "Randomizer/musique_noel.ogg": "Randomizer/musique_noel.ogg",
}
ONGLETS_RETIRES = ["Vocabulaire Benn", "Portes"]   # Portes : reprend la table du trainer de Benn (18/12/2026)


def nettoyer_tableur(chemin):
    from openpyxl import load_workbook
    wb = load_workbook(chemin)          # formules conservées
    for nom in ONGLETS_RETIRES:
        if nom in wb.sheetnames:
            del wb[nom]
    ws = wb["Lisez-moi"]
    for ligne in range(ws.max_row, 0, -1):
        v = ws.cell(ligne, 1).value
        if isinstance(v, str) and any(v.startswith(n) for n in ONGLETS_RETIRES):
            ws.delete_rows(ligne)
    wb.save(chemin)


def construire_exe(depot):
    """Compile la DLL puis l'exe dans une copie temporaire du dépôt (le dépôt reste propre)."""
    with tempfile.TemporaryDirectory(prefix="randomizer_publication_") as tmp:
        copie = Path(tmp) / "depot"
        shutil.copytree(depot, copie)
        for script in ("DLL/compiler.bat", "Randomizer/construire_exe.bat"):
            r = subprocess.run(["cmd", "/c", str(copie / script)], capture_output=True, text=True,
                               encoding="cp850", errors="replace")
            if r.returncode != 0:
                sys.exit(f"Échec de {script} :\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        exe = SORTIE / "Resident Evil HD Remaster Randomizer.exe"
        shutil.copyfile(copie / "Randomizer" / "dist" / "Resident Evil HD Remaster Randomizer.exe", exe)
        return exe


DISTRIBUTION_LINUX = "Ubuntu-22.04"   # glibc 2.35 : le binaire démarre aussi sur Steam Deck (SteamOS 3.5+)


def chemin_wsl(chemin):
    """C:\\Users\\… -> /mnt/c/Users/…"""
    chemin = str(Path(chemin).resolve())
    return "/mnt/" + chemin[0].lower() + chemin[2:].replace("\\", "/")


def wsl_disponible():
    try:
        r = subprocess.run(["wsl", "-l", "-q"], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return False
    noms = r.stdout.decode("utf-16-le", errors="ignore").replace("\0", "").split()
    return DISTRIBUTION_LINUX in noms


def construire_linux(depot, deck=True):
    """Construit Resident Evil HD Remaster Randomizer dans WSL (Ubuntu 22.04), à partir d'une copie du dépôt.
    Renvoie le chemin du binaire, ou None si WSL n'est pas disponible."""
    if not wsl_disponible():
        print(f"WSL « {DISTRIBUTION_LINUX} » absent : pas de version Linux cette fois.")
        return None
    with tempfile.TemporaryDirectory(prefix="rehdr_randomizer_linux_") as tmp:
        shutil.copytree(depot, Path(tmp) / "depot", ignore=shutil.ignore_patterns(".git"))
        script = Path(tmp) / "construire.sh"
        script.write_bytes((
            "set -e\n"
            f"SRC='{chemin_wsl(Path(tmp) / 'depot')}'\n"
            "rm -rf /root/build && cp -r \"$SRC\" /root/build\n"
            "sh /root/build/DLL/compiler.sh\n"
            "sh /root/build/Randomizer/construire_linux.sh\n"
            "cp \"/root/build/Randomizer/dist/Resident Evil HD Remaster Randomizer\" \"$SRC/../programme-linux\"\n"
            + ("sh /root/build/Randomizer/construire_deck_linux.sh\n"
               "cp \"/root/build/Randomizer/dist/Resident Evil HD Remaster Randomizer Deck\" \"$SRC/../programme-deck\"\n"
               if deck else "")
        ).encode("utf-8"))
        r = subprocess.run(["wsl", "-d", DISTRIBUTION_LINUX, "-u", "root", "--", "sh", chemin_wsl(script)],
                           capture_output=True)
        if r.returncode != 0:
            sortie = (r.stdout + r.stderr).decode("utf-8", errors="replace")
            sys.exit(f"Échec de la construction Linux :\n{sortie[-3000:]}")
        binaire = SORTIE / "Resident Evil HD Remaster Randomizer"
        shutil.copyfile(Path(tmp) / "programme-linux", binaire)
        if deck:
            shutil.copyfile(Path(tmp) / "programme-deck", SORTIE / "Resident Evil HD Remaster Randomizer Deck")
        return binaire


def ajouter_tar(tar, nom, donnees, mode):
    info = tarfile.TarInfo(nom)
    info.size, info.mode, info.mtime = len(donnees), mode, int(time.time())
    tar.addfile(info, io.BytesIO(donnees))


def readmes_separes():
    """docs/README.en.md : copie du README principal (anglais) vue depuis docs/, refaite à chaque publication.
    Depuis le 22/11/2026, le README principal est en anglais seulement et docs/README.fr.md est la source française
    (modifiée à la main)."""
    anglais = (ICI / "README.md").read_text(encoding="utf-8")
    anglais = anglais.replace("](docs/", "](").replace('src="images/', 'src="../images/')
    anglais = anglais.replace("](LICENSE)", "](../LICENSE)").replace("](NOTICE)", "](../NOTICE)").replace("](images/", "](../images/")
    (ICI / "docs").mkdir(exist_ok=True)
    (ICI / "docs" / "README.en.md").write_text(anglais, encoding="utf-8", newline="\n")


def verifier_liste():
    """Garde-fou (0.9.11.1, 17/12/2026 : appli/decor.py oublié, l'exe publié plantait au démarrage) : tout fichier
    .py des paquets appli/ et deck/ doit être dans la liste blanche."""
    manquants = [f.relative_to(ICI).as_posix() for d in ("Randomizer/appli", "Randomizer/deck")
                 for f in (ICI / d).rglob("*.py")
                 if "__pycache__" not in f.parts and f.relative_to(ICI).as_posix() not in FICHIERS]
    if manquants:
        sys.exit("Fichiers absents de la liste FICHIERS (l'appli publiée planterait) :\n  " + "\n  ".join(manquants))


def main():
    verifier_liste()
    readmes_separes()

    # On vide le dépôt sauf son historique git (.git), pour que les fichiers retirés de la liste
    # disparaissent aussi du dépôt.
    if DEPOT.exists():
        for element in DEPOT.iterdir():
            if element.name == ".git":
                continue
            shutil.rmtree(element) if element.is_dir() else element.unlink()
    for src, dst in FICHIERS.items():
        cible = DEPOT / dst
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ICI / src, cible)
    nettoyer_tableur(DEPOT / "donnees_randomizer_RE1.xlsx")
    print(f"Dépôt prêt : {DEPOT} ({len(FICHIERS)} fichiers)")

    archiver(DEPOT)


def sans_mise_a_jour(depot):
    """Version pour Nexus Mods : réglage coupé et module de mise à jour retiré, l'appli ne peut rien télécharger."""
    version = depot / "Randomizer" / "appli" / "version.py"
    texte = version.read_bytes()
    if texte.count(b"MISES_A_JOUR = True") != 1:
        sys.exit("Réglage MISES_A_JOUR introuvable dans appli/version.py")
    version.write_bytes(texte.replace(b"MISES_A_JOUR = True", b"MISES_A_JOUR = False"))
    (depot / "Randomizer" / "mise_a_jour.py").unlink()
    # les lisez-moi des archives ne promettent pas de mise à jour automatique
    for fichier in (*(depot / "docs").glob("LISEZ-MOI_*.txt"), *(depot / "docs").glob("README_*.txt")):
        titre, texte = (("MISES À JOUR", "Les nouvelles versions sont à télécharger sur la page Nexus Mods du projet.")
                        if fichier.name.startswith("LISEZ") else
                        ("UPDATES", "Download new versions from the project's Nexus Mods page."))
        contenu, n = re.subn(rf"^{titre}\n.*?\n\n", lambda _: f"{titre}\n{texte}\n\n",
                             fichier.read_text(encoding="utf-8"), flags=re.M | re.S)
        if n != 1:
            sys.exit(f"Partie « {titre} » introuvable dans {fichier.name}")
        fichier.write_text(contenu, encoding="utf-8", newline="\n")


# fichiers dont la version simplifiée n'a pas besoin
SANS_SIMPLE = ("musique_aucun.ogg", "musique_halloween.ogg", "musique_noel.ogg", "nico_1.wav", "nico_2.wav",
               "bana_noel.mp3", "bana_noel.png", "bana_noel_2.png", "logo_entete_2.png", "logo_credits_2.png",
               "icone_2.png", "icone_2.ico")


def en_simple(depot):
    """Version simplifiée : réglage allumé, et fichiers en trop retirés du dossier et des scripts de construction."""
    version = depot / "Randomizer" / "appli" / "version.py"
    texte = version.read_bytes()
    if texte.count(b"SIMPLE = False") != 1:
        sys.exit("Réglage SIMPLE introuvable dans appli/version.py")
    version.write_bytes(texte.replace(b"SIMPLE = False", b"SIMPLE = True"))
    for script, avant, apres in (("construire_exe.bat", "%RES%", ";."), ("construire_linux.sh", "$RES/", ":.")):
        chemin = depot / "Randomizer" / script
        donnees = chemin.read_bytes()
        for nom in SANS_SIMPLE:
            bout = f' --add-data "{avant}{nom}{apres}"'.encode()
            if script.endswith(".sh") and nom.endswith(".ico"):
                continue                              # icône Windows : pas dans le programme Linux
            if donnees.count(bout) != 1:
                sys.exit(f"{nom} introuvable dans {script}")
            donnees = donnees.replace(bout, b"")
        chemin.write_bytes(donnees)
    for nom in SANS_SIMPLE:
        (depot / "Randomizer" / nom).unlink()


def main_variante(marque, transformer):
    """Archives d'une variante, depuis une copie à part (publication/depot n'est pas touché)."""
    verifier_liste()
    with tempfile.TemporaryDirectory(prefix="rehdr_variante_") as tmp:
        depot = Path(tmp) / "depot"
        for src, dst in FICHIERS.items():
            (depot / dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ICI / src, depot / dst)
        nettoyer_tableur(depot / "donnees_randomizer_RE1.xlsx")
        transformer(depot)
        archiver(depot, marque)


def archiver(depot, marque=""):
    """Construit les programmes et les range dans leurs archives (marque : « -nexus » ou « -simple » à la fin du nom : la
    mise à jour automatique de l'appli normale ne prend jamais ces archives-là). Windows et Linux en même temps."""
    # une seule appli Steam Deck : elle n'a de base ni thèmes, ni musique, ni à-côtés (Jojo, 28/12/2026)
    avec_deck = marque != "-simple"
    with ThreadPoolExecutor(2) as ex:
        linux = ex.submit(construire_linux, depot, avec_deck)
        exe = construire_exe(depot)
        binaire = linux.result()
    archive = SORTIE / f"ResidentEvilHDRemasterRandomizer-v{VERSION}-windows{marque}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(exe, "Resident Evil HD Remaster Randomizer.exe")
        z.write(depot / "docs" / "LISEZ-MOI_windows.txt", "LISEZ-MOI.txt")
        z.write(depot / "docs" / "README_windows.txt", "README.txt")
        for nom in LEGAL:
            z.write(depot / nom, f"{nom}.txt")
    exe.unlink()
    print(f"Archive prête : {archive} ({archive.stat().st_size // 1024} Ko)")

    if binaire:
        archive_linux = SORTIE / f"ResidentEvilHDRemasterRandomizer-v{VERSION}-linux{marque}.tar.gz"
        with tarfile.open(archive_linux, "w:gz") as tar:          # tar.gz : garde le droit d'exécution
            ajouter_tar(tar, "ResidentEvilHDRemasterRandomizer/Resident Evil HD Remaster Randomizer", binaire.read_bytes(), 0o755)
            ajouter_tar(tar, "ResidentEvilHDRemasterRandomizer/LISEZ-MOI.txt", (depot / "docs" / "LISEZ-MOI_linux.txt").read_bytes(), 0o644)
            ajouter_tar(tar, "ResidentEvilHDRemasterRandomizer/README.txt", (depot / "docs" / "README_linux.txt").read_bytes(), 0o644)
            for nom in LEGAL:
                ajouter_tar(tar, f"ResidentEvilHDRemasterRandomizer/{nom}", (depot / nom).read_bytes(), 0o644)
            # installation facultative dans le menu des applications (demande de ViliHun609, GitHub)
            for nom in ("install.sh", "uninstall.sh"):
                ajouter_tar(tar, f"ResidentEvilHDRemasterRandomizer/{nom}", (depot / "Randomizer" / "linux" / nom).read_bytes(), 0o755)
            ajouter_tar(tar, "ResidentEvilHDRemasterRandomizer/icon.png", (depot / "Randomizer" / "icone.png").read_bytes(), 0o644)
        binaire.unlink()
        print(f"Archive Linux prête : {archive_linux} ({archive_linux.stat().st_size // 1024} Ko)")
        if not avec_deck:
            return
        # appli Steam Deck (0.9.11) : archive à part (nom sans « -linux.tar.gz » : la mise à jour automatique de
        # l'appli Linux ne la prend pas pour elle)
        deck = SORTIE / "Resident Evil HD Remaster Randomizer Deck"
        archive_deck = SORTIE / f"ResidentEvilHDRemasterRandomizer-v{VERSION}-steamdeck{marque}.tar.gz"
        with tarfile.open(archive_deck, "w:gz") as tar:
            ajouter_tar(tar, "ResidentEvilHDRemasterRandomizerDeck/Resident Evil HD Remaster Randomizer Deck",
                        deck.read_bytes(), 0o755)
            ajouter_tar(tar, "ResidentEvilHDRemasterRandomizerDeck/LISEZ-MOI.txt",
                        (depot / "docs" / "LISEZ-MOI_deck.txt").read_bytes(), 0o644)
            ajouter_tar(tar, "ResidentEvilHDRemasterRandomizerDeck/README.txt",
                        (depot / "docs" / "README_deck.txt").read_bytes(), 0o644)
            for nom in LEGAL:
                ajouter_tar(tar, f"ResidentEvilHDRemasterRandomizerDeck/{nom}", (depot / nom).read_bytes(), 0o644)
        deck.unlink()
        print(f"Archive Steam Deck prête : {archive_deck} ({archive_deck.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    choix = [x for x in ("--normal", "--simple", "--nexus") if x in sys.argv[1:]]
    if set(sys.argv[1:]) - set(choix):
        sys.exit("Options : --normal, --simple, --nexus (aucune : tout)")
    if not choix or "--normal" in choix:
        main()
    if not choix or "--simple" in choix:
        main_variante("-simple", en_simple)
    if not choix or "--nexus" in choix:
        main_variante("-nexus", sans_mise_a_jour)
