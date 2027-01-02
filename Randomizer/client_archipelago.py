"""Client Archipelago de l'application (onglet Archipelago, 09/12/2026), repris du client de test validé en jeu
(Archipelago/test/client_jojo.py).

Le client tourne dans un fil à part et parle au serveur Archipelago (ws_mini, sans dépendance) :
- à la connexion : LocationScouts de tous nos lieux -> seed Archipelago (randomizer_seed.lua du jeu) : nos objets
  placés directement, ceux des autres joueurs remplacés par « rien » (id 0, quantité 0). La seed n'est écrite que
  jeu FERMÉ (la DLL la lit au lancement) : si le jeu tourne avec une autre seed, elle attend sa fermeture ;
- objets reçus (ReceivedItems) -> randomizer_ap_objets.txt (« index id qte important ») : la DLL les met dans la malle ;
- lieux ramassés (randomizer_ap_lieux.txt, écrit par la DLL) -> LocationChecks ;
- messages en jeu (randomizer_messages.txt) et journal de l'onglet, dans la langue de l'application. Les objets de
  notre jeu ont leur nom officiel traduit ; ceux des autres jeux gardent leur nom anglais.
Le fil ne touche jamais à l'interface : il appelle evenement(Msg), que l'application affiche (file + after).
"""
import json
import random
import os
import sys
import threading
import time
import uuid
import zlib
from pathlib import Path

import generateur_seed as gen
import fichiers_ennemis
import logique_cles
import melange_ennemis
import qualite_vie
import ws_mini
from textes import Msg

JEU = "Resident Evil HD Remaster"
BASE_OBJET = 3_100_000_000
PORT_DEFAUT = 38281
VERSION_AP = {"major": 0, "minor": 6, "build": 8, "class": "Version"}
FICHIER_DONNEES = "archipelago_donnees.json"   # tous les scénarios du monde (construire_apworld), {"scenarios": {…}}
IDS_SANS_QTE = logique_cles.IDS_CLES | logique_cles.IDS_ENIGMES


class Refus(Exception):
    """Connexion refusée par le serveur (mauvais nom, mot de passe, jeu…) : pas de nouvelle tentative."""


def urls(adresse):
    """Adresses à essayer : celle donnée, ou wss:// puis ws:// (archipelago.gg accepte les deux), port 38281."""
    adresse = adresse.strip()
    if "://" in adresse:
        return [adresse]
    hote = adresse.rsplit("]", 1)[-1]
    if ":" not in hote:
        adresse += f":{PORT_DEFAUT}"
    if adresse.startswith(("localhost", "127.", "[::1]")):
        return ["ws://" + adresse]
    return ["wss://" + adresse, "ws://" + adresse]


def nom_objet_jeu(ident, qte, langue):
    """Nom officiel traduit d'un objet de notre jeu, avec sa quantité (pas pour les clés ni les objets d'énigme)."""
    nom = gen.nom_objet(ident, langue)
    if ident in IDS_SANS_QTE or qte <= 1:
        return nom
    return nom + gen._fois({"id": ident, "quantite": qte}, langue)


def balise(flags):
    return "prog" if flags & 1 else "utile" if flags & 2 else "piege" if flags & 4 else "objet"


def importance(flags):
    """Importance dans le tracker en jeu : 2 progression, 1 utile, 0 le reste."""
    return 2 if flags & 1 else 1 if flags & 2 else 0


def une_ligne(texte):
    return " ".join(str(texte).split())


# Modèles décoratifs qui montrent vraiment l'objet d'un emplacement (pièce, objet d'origine) : le fusil accroché au
# mur du salon (116), qu'on prend sur le mur (0.9.9.3.4). Tout autre modèle du décor reste celui du jeu.
# L'emblème de la cheminée de la salle à manger (105, 31/12/2026, Jojo) : objet examiné, montré par un modèle du décor.
DECORS_AP = {("116", 6), ("105", 69)}


def id_jeu(ap_id):
    return (ap_id - BASE_OBJET) >> 8, (ap_id - BASE_OBJET) & 0xFF


class Client(threading.Thread):
    def __init__(self, adresse, nom, mot_de_passe, dossier_jeu, donnees, langue, evenement, une_fois=False,
                 deathlink=False):
        """langue : fonction qui renvoie la langue actuelle de l'application ; evenement(Msg, genre) : journal
        (genre « etat » : nouvel état « deconnecte », « connexion », « connecte » ou « active »). une_fois :
        activation depuis l'appli : on s'arrête dès que la seed est en place (état « active »)."""
        super().__init__(daemon=True)
        self.une_fois = une_fois
        self.infos_seed, self.seed_prete = None, False
        self.options_partie = {}
        self.adresse, self.nom, self.mot_de_passe = adresse, nom, mot_de_passe
        self.dossier = Path(dossier_jeu)
        self.langue, self.evenement = langue, evenement
        # scénarios (personnage + difficulté) : celui de la partie est choisi à la connexion (slot_data) ; avant, on
        # connaît déjà tous les lieux (numéros différents d'un scénario à l'autre)
        self.scenarios = donnees.get("scenarios") or {f"{donnees['personnage']}|{donnees['difficulte']}": donnees}
        self.choisir_scenario("Chris", "Facile")
        self.f_messages = self.dossier / "randomizer_messages.txt"
        self.f_objets = self.dossier / "randomizer_ap_objets.txt"
        self.f_lieux = self.dossier / "randomizer_ap_lieux.txt"
        self.f_seed = self.dossier / gen.NOM_SEED_JEU
        self.f_fin = self.dossier / "randomizer_ap_fin.txt"     # écrit par la DLL à l'écran des résultats
        # DeathLink (11/12/2026) : la DLL écrit une ligne par mort du joueur dans randomizer_ap_morts.txt ; on écrit
        # une ligne (nom du joueur mort) par mort reçue dans randomizer_ap_tuer.txt, la DLL fait mourir le personnage.
        # Actif si la case de l'appli est cochée ou si le .yaml le demande (death_link, dans slot_data).
        self.deathlink_pref = bool(deathlink)
        self.dl_actif = False
        self.f_morts = self.dossier / "randomizer_ap_morts.txt"
        self.f_tuer = self.dossier / "randomizer_ap_tuer.txt"
        # objets donnés par la DLL (une ligne = numéro de l'objet reçu) : on annonce en jeu ceux qui n'ont pas eu leur
        # message en direct (rechargement d'une sauvegarde, nouvelle partie, objets reçus jeu fermé)
        self.f_donnes = self.dossier / "randomizer_ap_donnes.txt"
        self.f_notes = self.dossier / "randomizer_ap_notes.txt"      # objets reçus déjà passés dans le journal
        self._arret = threading.Event()
        self.ws = None
        # état pour l'onglet Archipelago du menu en jeu : attente, connexion, connecte, seed (autre partie : relancer le
        # jeu), injoignable, refuse
        self.statut, self.detail = "connexion", ""

    def choisir_scenario(self, personnage, difficulte):
        donnees = self.scenarios.get(f"{personnage}|{difficulte}") or self.scenarios.get("Chris|Facile") \
            or next(iter(self.scenarios.values()))
        self.donnees = donnees
        self.lieux = {l["id"]: l for l in donnees["lieux"]}
        self.objets = {o["nom"]: o for o in donnees["objets"]}
        # lieu ramassé : pièce + zone (+ objet d'origine depuis la 0.9.9.3.5 : zones partagées, tombe de droite 312) ;
        # la clé sans objet d'origine garde le premier lieu de la zone (anciennes DLL)
        self.par_empreinte = {}
        for l in donnees["lieux"]:
            if not l.get("empreinte"):
                continue
            cle = (l["piece"].upper().zfill(3), l["empreinte"][0].upper())
            self.par_empreinte.setdefault(cle, l["id"])
            self.par_empreinte[cle + (str(l.get("objet_jeu")),)] = l["id"]
            # + 4e valeur de l'empreinte (02/01/2027) : herbes en rang (400, 213), même 1re valeur et même objet
            if len(l["empreinte"]) == 8:
                self.par_empreinte[cle + (str(l.get("objet_jeu")), l["empreinte"][3].upper())] = l["id"]

    # ------------------------------------------------------------------ outils
    def dire(self, cle, genre="info", **valeurs):
        self.evenement(Msg(cle, **valeurs), genre)

    def etat(self, etat):
        self.evenement(etat, "etat")

    def arreter(self):
        self._arret.set()
        if self.ws:
            self.ws.fermer()

    def envoyer(self, *paquets):
        self.ws.envoyer(json.dumps(list(paquets)))

    def message_jeu(self, cle, rouge=False, **valeurs):
        """Message en jeu (balises {joueur}… dans les valeurs, texte traduit autour). Après le but, plus de messages
        d'objets : le serveur libère alors tous les objets restants, des centaines de messages (journal seulement)."""
        if getattr(self, "but_envoye", False) and cle in ("ap_jeu_recu", "ap_jeu_envoye", "ap_jeu_trouve"):
            return
        texte = Msg(cle, **valeurs).en(self.langue())
        if cle.startswith("ap_jeu_morts_"):  # liste de phrases (une par ligne) : une au hasard (16/12/2026)
            lignes = [l for l in texte.split("\n") if l.strip()]
            sep = {"fr": " : ", "ja": "：", "zh": "："}.get(self.langue(), ": ")
            texte = "DeathLink" + sep + random.choice(lignes) if lignes else texte
        if rouge:                             # DeathLink : tout le message en rouge (balise {mort} de la DLL)
            texte = "{mort}" + texte + "{}"
        try:
            with open(self.f_messages, "a", encoding="utf-8") as f:
                f.write(texte.replace("\n", " ") + "\n")
        except OSError:
            pass

    # ------------------------------------------------------------------ fil
    def run(self):
        attente = 0
        self.annonce_coupure = 0.0            # dernier message en jeu « injoignable / perdue » (0 : aucun en cours)
        while not self._arret.is_set():
            if attente:
                self.dire("ap_reconnexion", s=attente)
                if self._arret.wait(attente):
                    break
            self.etat("connexion")
            if self.statut != "injoignable":         # nouvel essai après un échec : « injoignable » reste affiché
                self.statut = "connexion"
            erreur = None
            self.moi = None
            for url in urls(self.adresse):
                self.dire("ap_connexion", url=url)
                try:
                    self.ws = ws_mini.Connexion(url)
                except (OSError, ws_mini.Fermee) as e:
                    erreur = e
                    continue
                try:
                    self.session()
                    erreur = None
                except Refus as e:
                    self.statut, self.detail = "refuse", une_ligne(e)
                    self.etat("deconnecte")
                    return
                except (OSError, ws_mini.Fermee, ValueError) as e:
                    erreur = e
                finally:
                    self.ws.fermer()
                break
            if self._arret.is_set():
                break
            self.etat("deconnecte")
            self.statut, self.detail = "injoignable", une_ligne(erreur or "")
            if erreur:
                self.dire("ap_deconnecte", "alerte", raison=str(erreur) or type(erreur).__name__)
            if self.une_fois:                     # activation : pas de nouvel essai, le joueur recliquera
                break
            perdue = self.moi is not None         # on était connecté : connexion perdue en cours de partie
            attente = 5 if not attente or perdue else min(attente * 2, 60)
            # message en jeu (09/12/2026) : sinon le joueur ne voit jamais qu'il n'est pas connecté. Au plus un toutes
            # les 2 minutes quand le serveur reste injoignable ; « reconnecté » ensuite (ap_jeu_connecte).
            if perdue or time.time() - self.annonce_coupure > 120:
                self.annonce_coupure = time.time()
                self.message_jeu("ap_jeu_perdue" if perdue else "ap_jeu_injoignable", nom="{piege}Archipelago{}",
                                 s=attente)
        self.etat("deconnecte")

    def session(self):
        self.noms_objets, self.noms_lieux, self.joueurs, self.jeux = {}, {}, {}, {}
        self.moi, self.graine, self.recus, self.pos_lieux = None, 0, {}, 0
        self.seed_prete = False               # notre seed est celle du jeu : on peut lire les lieux ramassés
        self.infos_seed = None                # seed en attente (jeu lancé avec une autre seed)
        self.but_envoye = False
        self.dl_actif = False
        try:                                  # morts d'avant la connexion : pas envoyées
            self.pos_morts = self.f_morts.stat().st_size
        except OSError:
            self.pos_morts = 0
        try:
            self.pos_donnes = self.f_donnes.stat().st_size
        except OSError:
            self.pos_donnes = 0
        self.recus_en_direct, self.donnes_session = set(), set()
        self.arme_annoncee = self.une_fois    # activation depuis l'appli : jeu fermé, personne ne verrait le message
        prochain_essai = 0
        while not self._arret.is_set():
            texte = self.ws.recevoir(0.5)
            self.ws.surveiller()              # connexion morte sans prévenir : on se reconnecte (et tout est renvoyé)
            if self.infos_seed is not None and time.time() >= prochain_essai:
                prochain_essai = time.time() + 2
                self.installer_seed(self.infos_seed)
            if self.seed_prete:
                if not self.arme_annoncee:
                    self.annoncer_arme_depart()
                self.lire_lieux()
                self.verifier_fin()
                if self.dl_actif:
                    self.lire_morts()
                self.lire_donnes()
            if texte is None:
                continue
            for p in json.loads(texte):
                self.traiter(p)

    def traiter(self, p):
        cmd = p.get("cmd")
        if cmd == "RoomInfo":
            self.graine = zlib.crc32(p.get("seed_name", "").encode()) & 0x7FFFFFFF
            self.envoyer({"cmd": "GetDataPackage", "games": p["games"]})
        elif cmd == "DataPackage":
            for jeu, d in p["data"]["games"].items():
                self.noms_objets[jeu] = {v: k for k, v in d["item_name_to_id"].items()}
                self.noms_lieux[jeu] = {v: k for k, v in d["location_name_to_id"].items()}
            self.envoyer({"cmd": "Connect", "game": JEU, "name": self.nom, "password": self.mot_de_passe,
                          "uuid": str(uuid.uuid4()), "version": VERSION_AP, "items_handling": 0b101, "tags": [],
                          "slot_data": True})
        elif cmd == "ConnectionRefused":
            erreurs = ", ".join(p.get("errors", [])) or "?"
            self.dire("ap_refuse", "alerte", erreurs=erreurs)
            self.message_jeu("ap_jeu_refuse", nom="{piege}Archipelago{}", erreurs=erreurs)
            raise Refus(erreurs)
        elif cmd == "Connected":
            self.moi = p["slot"]
            for j in p["players"]:
                self.joueurs[j["slot"]] = j["alias"] or j["name"]
            for slot, info in p["slot_info"].items():
                self.jeux[int(slot)] = info["game"]
            self.etat("connecte")
            self.statut, self.detail = "connecte", ""
            self.dire("ap_connecte", "ok", nom=self.joueurs.get(self.moi, self.nom), n=len(self.joueurs))
            # seulement les lieux de cette partie (options du .yaml : armes non mélangées = à leur place)
            self.options_partie, self._ennemis = p.get("slot_data") or {}, None
            self.choisir_scenario(self.options_partie.get("personnage", "Chris"),
                                  self.options_partie.get("difficulte", "Facile"))
            self.dl_actif = self.deathlink_pref or bool(self.options_partie.get("death_link"))
            if self.dl_actif:
                self.envoyer({"cmd": "ConnectUpdate", "tags": ["DeathLink"]})
                self.dire("ap_deathlink_actif", "ok")
            a_voir = set(p.get("missing_locations", [])) | set(p.get("checked_locations", []))
            # inventaire / malle de départ (options random_knife / random_item_box) : objets donnés par la seed, lieux
            # validés dès la seed en place (rien à ramasser)
            self.lieux_depart = sorted(i for i in a_voir & set(self.lieux) if self.lieux[i].get("propre"))
            self.envoyer({"cmd": "LocationScouts", "locations": sorted(a_voir & set(self.lieux)), "create_as_hint": 0})
            self.message_jeu("ap_jeu_reconnecte" if getattr(self, "annonce_coupure", 0) else "ap_jeu_connecte",
                             nom="{moi}Archipelago{}")
            self.annonce_coupure = 0.0
        elif cmd == "LocationInfo":
            self.installer_seed(p["locations"])
        elif cmd == "ReceivedItems":
            if p["index"] == 0:
                self.recus.clear()
            else:                             # reçus pendant la session : déjà annoncés par le serveur
                self.recus_en_direct.update(range(p["index"] + 1, p["index"] + 1 + len(p["items"])))
            self.noter_recus_absent(p)
            for k, it in enumerate(p["items"]):
                ident, qte = self.rempli(*id_jeu(it["item"])) if it["item"] >= BASE_OBJET else (0, 0)
                if ident:
                    self.recus[p["index"] + k + 1] = (ident, qte, 1 if it["flags"] & 1 else 0)
            self.ecrire_objets()
        elif cmd == "PrintJSON" and p.get("type") == "ItemSend":
            self.item_send(p)
        elif cmd == "PrintJSON" and p.get("type") in ("Join", "Part"):
            self.arrivee_depart(p)
        elif cmd == "Bounced" and "DeathLink" in (p.get("tags") or []):
            self.mort_recue(p.get("data") or {})

    def noter_recus_absent(self, p):
        """Journal : objets reçus d'autres joueurs pendant qu'on n'était pas connecté (31/12/2026, Jojo : ils n'y étaient
        jamais ; le serveur n'annonce en direct que ce qui arrive pendant la connexion). randomizer_ap_notes.txt garde
        le nombre d'objets déjà connus de cette partie, pour ne pas les réécrire à chaque connexion."""
        fin = p["index"] + len(p["items"])
        try:
            graine, connus = self.f_notes.read_text(encoding="ascii").split()
            connus = int(connus) if graine == str(self.graine) else 0
        except (OSError, ValueError):
            connus = 0
            installee = gen.seed_installee(self.dossier)
            if installee is not None and installee[0] == str(self.graine):    # partie commencée avec une version d'avant
                try:
                    connus = len(self.f_objets.read_text(encoding="ascii").splitlines())
                except (OSError, ValueError):
                    pass
        if p["index"] == 0:
            for it in p["items"][connus:]:
                if it["player"] != self.moi and it["player"] in self.joueurs:
                    self.dire("ap_recu_absent", objet=NomObjet(self, it["item"], JEU), qui=self.joueurs[it["player"]])
        if fin != connus:
            try:
                self.f_notes.write_text(f"{self.graine} {max(fin, connus)}\n", encoding="ascii")
            except OSError:
                pass

    def annoncer_arme_depart(self):
        """Arme de départ (option starting_weapon) : elle n'est dans aucun lieu, donc absente du spoiler Archipelago ; on
        la dit dans le journal et en jeu, une seule fois par partie (Jojo et Nefer, 31/12/2026 : elle revenait à chaque
        lancement). randomizer_ap_arme.txt garde la partie déjà annoncée."""
        self.arme_annoncee = True
        arme = self.options_partie.get("starting_weapon")
        if not arme or not arme.get("id"):
            return
        fait = self.dossier / "randomizer_ap_arme.txt"
        try:
            if fait.read_text(encoding="ascii").strip() == str(self.graine):
                return
        except (OSError, ValueError):
            pass
        ident, qte = int(arme["id"]), int(arme.get("qte", 1))
        self.dire("ap_arme_depart", "ok", arme=NomObjet(self, BASE_OBJET + (ident << 8) + (qte & 0xFF), JEU))
        self.message_jeu("ap_arme_depart", arme="{#%d}{utile}%s{}" % (ident, nom_objet_jeu(ident, qte, self.langue())))
        try:
            fait.write_text(f"{self.graine}\n", encoding="ascii")
        except OSError:
            pass

    # ------------------------------------------------------------------ objets envoyés / reçus
    def nom_objet(self, item, jeu, langue):
        if jeu == JEU and item >= BASE_OBJET:
            return nom_objet_jeu(*id_jeu(item), langue)
        return self.noms_objets.get(jeu, {}).get(item, "?")

    def item_send(self, p):
        it, dest = p["item"], p["receiving"]
        trouveur = it["player"]
        if self.moi not in (dest, trouveur):
            return
        jeu_dest = self.jeux.get(dest, JEU)
        lieu = self.noms_lieux.get(self.jeux.get(trouveur, JEU), {}).get(it["location"], "?")
        b = balise(it["flags"])
        icone = "{#%d}" % id_jeu(it["item"])[0] if jeu_dest == JEU and it["item"] >= BASE_OBJET else ""
        nom_jeu = self.nom_objet(it["item"], jeu_dest, self.langue())
        objet = NomObjet(self, it["item"], jeu_dest)
        if dest == self.moi and trouveur != self.moi:
            self.message_jeu("ap_jeu_recu", qui="{joueur}%s{}" % self.joueurs.get(trouveur),
                             objet="%s{%s}%s{}" % (icone, b, nom_jeu))
            self.dire("ap_recu", objet=objet, qui=self.joueurs.get(trouveur))
        elif trouveur == self.moi and dest != self.moi:
            self.message_jeu("ap_jeu_envoye", objet="{%s}%s{}" % (b, nom_jeu),
                             qui="{joueur}%s{}" % self.joueurs.get(dest), lieu="{lieu}%s{}" % lieu)
            self.dire("ap_envoye", objet=objet, qui=self.joueurs.get(dest), lieu=lieu)
        else:
            self.message_jeu("ap_jeu_trouve", objet="%s{%s}%s{}" % (icone, b, nom_jeu), lieu="{lieu}%s{}" % lieu)
            self.dire("ap_trouve", objet=objet, lieu=lieu)

    def arrivee_depart(self, p):
        """Un joueur rejoint / quitte la partie (16/12/2026, idée de Jojo) : message en jeu et dans le journal de
        l'appli. Pas pour soi-même (déjà « connecté au serveur »), ni pour les traqueurs / clients texte."""
        slot = p.get("slot")
        if slot is None or slot == self.moi or self.moi is None:
            return
        # Part n'a pas de tags : on se souvient de ceux du dernier Join de ce joueur
        if not hasattr(self, "tags_joueurs"):
            self.tags_joueurs = {}
        if p["type"] == "Join":
            self.tags_joueurs[slot] = set(p.get("tags") or ())
        if self.tags_joueurs.get(slot, set()) & {"Tracker", "TextOnly", "Spectator"}:
            return
        qui = self.joueurs.get(slot) or "?"
        if p["type"] == "Join":
            self.message_jeu("ap_jeu_rejoint", qui="{joueur}%s{}" % qui, jeu=self.jeux.get(slot, "?"))
            self.dire("ap_jeu_rejoint", qui=qui, jeu=self.jeux.get(slot, "?"))
        else:
            self.message_jeu("ap_jeu_quitte", qui="{joueur}%s{}" % qui)
            self.dire("ap_jeu_quitte", qui=qui)

    def lire_donnes(self):
        """Objets que la DLL vient de donner : message « Objet récupéré » s'il n'a pas été annoncé en direct (ou s'il
        est redonné une 2e fois dans la session : sauvegarde rechargée). Au-delà de 6 d'un coup : un message résumé."""
        try:
            taille = self.f_donnes.stat().st_size
        except OSError:
            return
        if taille < self.pos_donnes:
            self.pos_donnes = taille
        if taille == self.pos_donnes:
            return
        try:
            with open(self.f_donnes, "rb") as f:
                f.seek(self.pos_donnes)
                donnees = f.read()
                self.pos_donnes = f.tell()
        except OSError:
            return
        a_annoncer = []
        for ligne in donnees.decode("ascii", "replace").split():
            if not ligne.isdigit():
                continue
            n = int(ligne)
            if (n not in self.recus_en_direct or n in self.donnes_session) and n in self.recus:
                a_annoncer.append(n)
            self.donnes_session.add(n)
        for n in a_annoncer[:6]:
            ident, qte, imp = self.recus[n]
            objet = "{#%d}{%s}%s{}" % (ident, "prog" if imp else "objet", nom_objet_jeu(ident, qte, self.langue()))
            self.message_jeu("ap_jeu_redonne", objet=objet)
        if len(a_annoncer) > 6:
            self.message_jeu("ap_jeu_redonnes_plus", n=len(a_annoncer) - 6)

    # ------------------------------------------------------------------ DeathLink
    def mort_recue(self, data):
        if not self.dl_actif:
            return
        source = str(data.get("source") or "?")
        if source in (self.nom, self.joueurs.get(self.moi)) or data.get("time") == getattr(self, "derniere_mort", None):
            return                            # notre propre mort, renvoyée par le serveur
        try:
            with open(self.f_tuer, "a", encoding="utf-8") as f:
                f.write(source.replace("\n", " ") + "\n")
        except OSError:
            return
        # joueur mort lui aussi sur Resident Evil : phrases avec des références au jeu ; sinon phrases neutres
        slot = next((s for s, n in self.joueurs.items() if n == source), None)
        cle = "ap_jeu_morts_autre_re" if slot is not None and self.jeux.get(slot) == JEU else "ap_jeu_morts_autre"
        self.message_jeu(cle, rouge=True, qui=source)
        self.dire("ap_mort_recue", "alerte", qui=source)

    def lire_morts(self):
        try:
            taille = self.f_morts.stat().st_size
        except OSError:
            return
        if taille < self.pos_morts:
            self.pos_morts = taille
        if taille == self.pos_morts:
            return
        try:
            with open(self.f_morts, "rb") as f:
                f.seek(self.pos_morts)
                donnees = f.read()
                self.pos_morts = f.tell()
        except OSError:
            return
        if not any(l.strip() for l in donnees.decode("ascii", "replace").splitlines()):
            return
        self.derniere_mort = time.time()
        nom = self.joueurs.get(self.moi, self.nom)
        self.envoyer({"cmd": "Bounce", "tags": ["DeathLink"],
                      "data": {"time": self.derniere_mort, "source": nom,
                               "cause": f"{nom} est mort dans Resident Evil HD Remaster."}})
        self.message_jeu("ap_jeu_morts_toi", rouge=True)
        self.dire("ap_mort_envoyee", "alerte")

    def verifier_fin(self):
        """Écran des résultats atteint dans cette partie (graine) : but atteint (StatusUpdate « goal »). Renvoyé à
        chaque connexion tant que le fichier est là (le serveur l'ignore s'il le sait déjà)."""
        if self.but_envoye or not self.f_fin.exists():
            return
        try:
            graine = self.f_fin.read_text(encoding="ascii", errors="replace").split()
        except OSError:
            return
        if graine and graine[0] == str(self.graine):
            self.but_envoye = True
            self.envoyer({"cmd": "StatusUpdate", "status": 30})
            self.message_jeu("ap_jeu_but", nom="{moi}Archipelago{}")
            self.dire("ap_but", "ok")

    def ecrire_objets(self):
        if not self.seed_prete:
            return                    # le jeu tourne encore avec une autre seed : la DLL les donnerait à tort
        temp = self.f_objets.with_suffix(".tmp")
        try:
            temp.write_text("".join(f"{n} {i} {q} {imp}\n" for n, (i, q, imp) in sorted(self.recus.items())),
                            encoding="ascii")
            os.replace(temp, self.f_objets)
        except OSError:
            pass

    def lire_lieux(self):
        if not self.f_lieux.exists():
            return
        try:
            with open(self.f_lieux, "rb") as f:
                f.seek(self.pos_lieux)
                donnees = f.read()
                self.pos_lieux = f.tell()
        except OSError:
            return
        ids = []
        for ligne in donnees.decode("ascii", "replace").splitlines():
            morceaux = ligne.split()
            if len(morceaux) in (2, 3, 4):
                cle = (morceaux[0].upper().zfill(3), morceaux[1].upper())
                if len(morceaux) == 4 and cle + (morceaux[2], morceaux[3].upper()) in self.par_empreinte:
                    ids.append(self.par_empreinte[cle + (morceaux[2], morceaux[3].upper())])
                elif tuple(morceaux[2:]) and cle + (morceaux[2],) in self.par_empreinte:
                    ids.append(self.par_empreinte[cle + (morceaux[2],)])
                elif cle in self.par_empreinte:
                    ids.append(self.par_empreinte[cle])
        if ids:
            self.envoyer({"cmd": "LocationChecks", "locations": ids})

    # ------------------------------------------------------------------ seed
    def rempli(self, ident, qte):
        """Options full_canteen / full_capsule (0.6.2, 13/12/2026) : gourde donnée avec ses 2 charges, capsule de
        carburant donnée pleine (comme en solo : generateur_seed.remplir_gourde / remplir_capsule)."""
        if ident == gen.ID_GOURDE and self.options_partie.get("full_canteen"):
            return gen.ID_GOURDE, gen.GOURDE_PLEINE
        if ident == gen.CAPSULE_VIDE and self.options_partie.get("full_capsule"):
            return gen.CAPSULE_PLEINE, 1
        return ident, qte

    def ennemis(self):
        """Lignes des ennemis mélangés (option random_enemies, monde 0.7.11), ou [] : tirés ici, comme en solo, car ils ne
        changent rien à la logique. Un tirage différent pour chaque joueur. Sans les fichiers des ennemis (onglet Ennemis de
        l'appli), une pièce planterait : les ennemis du jeu restent, et le joueur est prévenu."""
        o = self.options_partie
        if not o.get("random_enemies"):
            return []
        try:
            presents, total = fichiers_ennemis.etat(self.dossier)
        except (OSError, ValueError, KeyError):
            presents, total = 0, 1
        if presents < total:
            if not getattr(self, "ennemis_dits", False):
                self.dire("ap_ennemis_fichiers", "alerte")
            self.ennemis_dits = True
            return []
        if getattr(self, "_ennemis", None) is None:
            noms = melange_ennemis.NOMS_AP
            hasard = lambda v: None if v == "random" else int(v)
            tableur = gen.trouver_tableur()
            tirage = melange_ennemis.tirer(
                tableur, self.donnees["personnage"], self.donnees["difficulte"], self.graine + 7919 * int(self.moi or 0),
                {noms[f] for f in o.get("enemy_types", noms) if f in noms},
                {noms[f]: hasard(v) for f, v in (o.get("enemy_frequencies") or {}).items() if f in noms},
                {noms[f]: int(v) for f, v in (o.get("enemy_counts") or {}).items() if f in noms},
                bool(o.get("dangerous_zombie"))) if tableur else None
            self._ennemis = melange_ennemis.lignes_lua(tirage)
            if not getattr(self, "ennemis_dits", False):           # une fois, pas à chaque reconnexion
                if tirage:
                    self.dire("ap_ennemis", "ok", n=len(tirage["ennemis"]))
                else:
                    self.dire("ap_ennemis_erreur", "alerte")
            self.ennemis_dits = True
        return self._ennemis

    def texte_seed(self, infos):
        lignes = ["-- seed Archipelago (application du randomizer) : ne pas modifier à la main", "return {",
                  f"  graine = {self.graine},", "  archipelago = 1,",
                  "  armes_aleatoires = %s," % ("true" if self.options_partie.get("random_weapons") else "false"),
                  "  objets_visibles = true,",
                  "  difficulte = %d," % int(self.donnees.get("jeu_difficulte", 0)),
                  "  perso = %d," % int(self.donnees.get("jeu_perso", 0)), "  placard = 0,",
                  "  ufp = %d," % (1 if self.options_partie.get("once_again") else 0),
                  "  forest = %d," % (1 if self.options_partie.get("dangerous_zombie") else 0),
                  *self.ennemis(), "  remplacements = {"]
        inventaire, coffre, decors, examens, decalages = [], {}, {}, [], set()
        for it in infos:
            lieu = self.lieux.get(it["location"])
            if not lieu:
                continue
            ancien = self.objets[lieu["objet"]]["objet"]
            if lieu.get("propre"):
                ident, qte = self.rempli(*id_jeu(it["item"])) if it["player"] == self.moi and it["item"] >= BASE_OBJET \
                    else (34, 1)
                if lieu["piece"] == "inventaire":
                    inventaire.append((lieu["case"], ancien, ident, qte))
                else:
                    coffre[lieu["case"]] = (ancien, ident, qte)
                continue
            ident, qte = self.rempli(*id_jeu(it["item"])) if it["player"] == self.moi and it["item"] >= BASE_OBJET \
                else (0, 0)
            if lieu.get("examen"):
                # objet EXAMINÉ (emblème doré de la cachette du bar, 0.6.5) : pas d'objet posé, seulement la ligne
                # « examen » ; lieu = numéro choisi par le monde (E0000000 + id), renvoyé par la DLL à la prise
                examens.append(f"    {{ examen = 0x{lieu['piece'].upper()}, ancien = {ancien}, id = {ident}, "
                               f"qte = {qte}, lieu = 0x{lieu['empreinte'][0].upper()} }},")
                if ident != ancien and (lieu["piece"].lower(), ancien) in DECORS_AP:
                    decors.setdefault((lieu["piece"].upper(), ancien), set()).add(ident)
                continue
            emp = ", ".join("0x" + v.upper() for v in lieu["empreinte"])
            lignes.append(f"    {{ piece = 0x{lieu['piece'].upper()}, empreinte = {{ {emp} }}, id = {ident}, "
                          f"qte = {qte}, ancien = {ancien} }},")
            # modèles décoratifs (fusil accroché au mur du salon 116), comme en solo : sans eux le mur montrait
            # encore le fusil alors que le lieu contenait un autre objet (Nefer, 11/12/2026). id 0 = logo (DLL)
            # SEULEMENT les décors connus (DECORS_AP) : une ligne pour chaque lieu changeait aussi en logo des modèles
            # du décor qui ne sont pas des objets (lune posée sur la tombe de gauche, livre blanc de l'étagère :
            # Nefer, 13/12/2026)
            if ident != ancien and (lieu["piece"].lower(), ancien) in DECORS_AP:
                decors.setdefault((lieu["piece"].upper(), ancien), set()).add(ident)
            # objets cachés dans le décor (21B, 20D) : remontés, comme en solo (Nico, 23/12/2026)
            cache = (lieu["piece"].upper(), ancien)
            if ident != ancien and cache in gen.DECALAGES and cache != ("50F", 111):
                decalages.add(cache)
            # objet posé mais donné par une scène (manivelle hexagonale d'Enrico 30A…, gen.EXAMENS_LIES) : ligne
            # « examen » avec le lieu, comme en solo ; la DLL envoie le lieu à la prise (Nefer, 12/12/2026 : il avait
            # eu une 2e manivelle au lieu de l'objet Archipelago)
            # (même si l'objet ne change pas : le lieu doit quand même être envoyé)
            if (lieu["piece"].lower(), ancien) in gen.EXAMENS_LIES:
                examens.append(f"    {{ examen = 0x{lieu['piece'].upper()}, ancien = {ancien}, id = {ident}, "
                               f"qte = {qte}, lieu = 0x{lieu['empreinte'][0].upper()} }},")
        # gourde / capsule laissées à leur place (option de mélange décochée) mais à donner pleines : leur emplacement
        # d'origine reçoit quand même une ligne (comme remplir_gourde / remplir_capsule du solo)
        actifs = {it["location"] for it in infos}
        for lieu in self.lieux.values():
            if lieu["id"] in actifs or lieu.get("propre") or lieu.get("examen") or not lieu.get("empreinte"):
                continue
            ancien = lieu.get("objet_jeu")
            ident, qte = self.rempli(ancien, 0)
            if (ident, qte) == (ancien, 0):
                continue
            emp = ", ".join("0x" + v.upper() for v in lieu["empreinte"])
            lignes.append(f"    {{ piece = 0x{lieu['piece'].upper()}, empreinte = {{ {emp} }}, id = {ident}, "
                          f"qte = {qte}, ancien = {ancien} }},")
            if (lieu["piece"].lower(), ancien) in gen.EXAMENS_LIES:      # capsule prise par une scène (50F)
                examens.append(f"    {{ examen = 0x{lieu['piece'].upper()}, ancien = {ancien}, id = {ident}, "
                               f"qte = {qte} }},")
        lignes += ["  },", "  decors = {"]
        lignes += [f"    {{ salle = 0x{piece}, ancien = {a}, nouveau = {next(iter(nv))} }},"
                   for (piece, a), nv in sorted(decors.items()) if len(nv) == 1]
        lignes += ["  },", "  mobiles = {\n  },", "  examens = {"] + examens + ["  },", "  decalages = {"]
        lignes += [f"    {{ decalage = 0x{p}, ancien = {a}, y = {gen.DECALAGES[(p, a)]} }}," for p, a in sorted(decalages)]
        lignes += ["  },"]
        # malle de départ (random_item_box) ; « Une fois de plus » : clé du placard en case 1, le reste décalé (solo)
        if coffre and self.options_partie.get("once_again"):
            coffre = {0: (gen.ID_CLE_PLACARD, gen.ID_CLE_PLACARD, 1), **{c + 1: v for c, v in coffre.items()}}
        lignes += ["  coffre = {"] + [f"    {{ malle = {c}, ancien = {a}, id = {i}, qte = {q} }},"
                                      for c, (a, i, q) in sorted(coffre.items())] + ["  },"]
        # arme de départ (option starting_weapon) : Chris -> donnée en plus (« donner ») ; Jill -> remplace son
        # pistolet de départ (case 1, ligne « inv »), comme en solo
        arme = self.options_partie.get("starting_weapon")
        if arme and arme.get("id") and arme.get("remplace"):
            inventaire.append((0, int(arme["remplace"]), int(arme["id"]), int(arme.get("qte", 1))))
        lignes += ["  inventaire = {"] + [f"    {{ inv = {c}, ancien = {a}, id = {i}, qte = {q} }},"
                                          for c, a, i, q in sorted(inventaire)] + ["  },"]
        lignes += ["  donner = {"]
        if arme and arme.get("id") and not arme.get("remplace"):
            lignes.append(f"    {{ depart = {int(arme['id'])}, qte = {int(arme.get('qte', 1))} }},")
        lignes += ["  },", "}"]
        return "\n".join(lignes) + "\n"

    def ecrire_noms_lieux(self, infos):
        """randomizer_ap_noms_lieux.txt : nom de l'objet (et son joueur) pour chaque lieu à objet d'un autre joueur."""
        encodages = encodages_jeu(self.dossier)
        lignes, tracker = [], [f"{self.graine}\n"]
        # Pièges (11/12/2026, Jojo et Nefer : « Ice Trap (Jojo) » se lisait au « Prendre ? », on pouvait l'éviter) :
        # un piège prend le nom d'un vrai objet du même joueur (objets de cette partie, sinon du jeu), toujours le
        # même pour un lieu donné. On ne le découvre qu'après l'avoir pris.
        vrais = {}
        for it in infos:
            if not it["flags"] & 4 and it["player"] != self.moi:
                vrais.setdefault(it["player"], {})[it["item"]] = it["flags"]
        for it in infos:
            lieu = self.lieux.get(it["location"])
            if not lieu or lieu.get("propre"):
                continue
            # tracker en jeu (27/12/2026) : importance, nom et joueur de l'objet de chaque lieu
            emp = lieu.get("empreinte") or ()
            emp = f"{emp[0]}:{emp[3]}".upper() if len(emp) == 8 else "0:0"     # 0:0 : objet donné par une scène
            cle, flags = f"{lieu['piece'].upper()} {emp}/{lieu.get('objet_jeu') or 0}", it["flags"]
            if it["player"] == self.moi:
                tracker.append(f"{cle} {importance(flags)} 0\t\t\n")
                continue
            jeu = self.jeux.get(it["player"], "")
            noms_jeu = self.noms_objets.get(jeu, {})
            item = it["item"]
            if it["flags"] & 4:
                sortes = {noms_jeu[i]: f for i, f in vrais.get(it["player"], {}).items() if i in noms_jeu}
                choix = sorted(sortes)
                if not choix:
                    choix = sorted(n for n in noms_jeu.values() if "trap" not in n.lower())
                flags = 0
                if choix:
                    nom = random.Random(f"{self.graine}-{it['location']}").choice(choix)
                    flags = sortes.get(nom, 0)           # même importance que l'objet dont il prend le nom
                    item = next(i for i, n in noms_jeu.items() if n == nom)
            # objet d'un autre joueur de Resident Evil : nom officiel traduit, plus le nom anglais d'Archipelago (31/12/2026)
            tracker.append(f"{cle} {importance(flags)} 1\t{une_ligne(self.nom_objet(item, jeu, self.langue()))}\t"
                           f"{une_ligne(self.joueurs.get(it['player'], '?'))}\n")
            if not lieu.get("empreinte"):
                continue
            noms = []
            for code, encodage in encodages:             # chaque langue du jeu a son nom
                texte = f"{self.nom_objet(item, jeu, LANGUE_APPLI.get(code, 'en'))} ({self.joueurs.get(it['player'], '?')})"
                if len(texte) > LONGUEUR_NOM:
                    texte = texte[:LONGUEUR_NOM - 3] + "..."
                t = nom_affichable(texte, code)
                try:
                    noms.append(t.encode(encodage).hex() if t else "-")
                except (UnicodeEncodeError, LookupError):
                    noms.append("-")
            # « /objet d'origine » : zone partagée (symboles de la tombe de droite, 312) ; ignoré par les anciennes DLL
            lignes.append(f"{lieu['piece'].upper()} {lieu['empreinte'][0].upper()}/{lieu['objet_jeu']}"
                          f"{'/' + lieu['empreinte'][3].upper() if len(lieu['empreinte']) == 8 else ''} "
                          f"{' '.join(noms)}\n")
        try:
            (self.dossier / FICHIER_NOMS_LIEUX).write_text("".join(lignes), encoding="ascii")
            (self.dossier / FICHIER_TRACKER).write_text("".join(tracker), encoding="utf-8", newline="")
        except OSError:
            pass

    def installer_seed(self, infos):
        """Écrit la seed dans le jeu (jeu fermé seulement). Même graine déjà installée : rien à changer."""
        ecrire_noms(self.dossier)
        self.ecrire_noms_lieux(infos)
        ecrire_textes(self.dossier, self.langue())
        installee = gen.seed_installee(self.dossier)
        meme = installee is not None and installee[0] == str(self.graine)
        if meme and "archipelago = 1" in self.f_seed.read_text(encoding="utf-8", errors="replace"):
            # partie déjà installée : seed réécrite si une nouvelle version de l'application l'écrit autrement
            # (décors du fusil du mur, 0.9.9.3.4), sans toucher aux lieux ramassés ni aux objets reçus
            if not qualite_vie.jeu_lance():
                try:
                    texte = self.texte_seed(infos)
                    if texte != self.f_seed.read_text(encoding="utf-8", errors="replace"):
                        self.f_seed.write_text(texte, encoding="utf-8")
                except OSError:
                    pass
            if not self.seed_prete:
                self.dire("ap_seed_deja", "ok", graine=self.graine)
            self.infos_seed, self.seed_prete = None, True
            self.pos_lieux = 0                  # partie reprise : on renvoie tout (le serveur ignore les doublons)
            self.ecrire_objets()
            self.fin_activation()
            return
        if qualite_vie.jeu_lance():
            if self.infos_seed is None:
                self.dire("ap_seed_attente", "alerte")
            self.infos_seed, self.seed_prete, self.statut = infos, False, "seed"
            return
        try:
            self.f_seed.write_text(self.texte_seed(infos), encoding="utf-8")
            for f in (self.f_lieux, self.f_objets):      # autre partie : on repart de zéro
                f.write_bytes(b"")
            if self.f_fin.exists():
                self.f_fin.unlink()
        except OSError as e:
            self.dire("ap_seed_erreur", "alerte", e=e)
            return
        self.infos_seed, self.seed_prete, self.pos_lieux = None, True, 0
        self.ecrire_objets()
        self.dire("ap_seed_installee", "ok", graine=self.graine, n=len(infos))
        self.fin_activation()

    def fin_activation(self):
        depart = getattr(self, "lieux_depart", None)
        if depart and self.ws:
            try:
                self.envoyer({"cmd": "LocationChecks", "locations": depart})
            except (OSError, ws_mini.Fermee):
                pass
        if self.une_fois:
            self.etat("active")
            self._arret.set()


# Nom de l'objet Archipelago au « Prendre ? » (09/12/2026) : la DLL emprunte la classe de l'objet 89 (reste inutilisé
# du jeu, « Elle n'a pas été utilisée. ») ; son nom dans les textes du jeu est remplacé en mémoire par « Objet Archipelago ». Le client écrit, pour
# chaque langue du jeu, l'ancien nom (octets du jeu du joueur) et le nouveau, en hexadécimal : « ancien<TAB>nouveau ».
ID_OBJET_AP = 89
FICHIER_NOMS = "randomizer_ap_noms.txt"
LANGUE_APPLI = {"fre": "fr", "eng": "en", "jpn": "ja", "spa": "es", "ger": "de", "ita": "it", "chS": "zh", "chT": "zh"}


FICHIER_TEXTES = "randomizer_ap_textes.txt"
TEXTES_DLL = {"malle_pleine": "ap_dll_malle_pleine", "malle_coupee": "ap_dll_malle_coupee"}


def ecrire_textes(dossier, langue):
    """Messages en jeu de la DLL, dans la langue de l'application : « clé<TAB>texte » (UTF-8)."""
    from textes import tr
    try:
        (Path(dossier) / FICHIER_TEXTES).write_text(
            "".join(f"{cle}\t{tr(cle_texte, langue)}\n" for cle, cle_texte in TEXTES_DLL.items()), encoding="utf-8")
    except OSError:
        pass


def encodages_jeu(dossier):
    """Langues du jeu présentes, dans l'ordre de randomizer_ap_noms.txt : [(code, encodage), …]."""
    import noms_jeu
    liste = []
    for code in noms_jeu.LANGUES_JEU.values():
        try:
            table, encodage = noms_jeu.textes_bruts(dossier, code)
        except (OSError, ValueError, KeyError):
            continue
        if table.get(f"item{ID_OBJET_AP:03d}0"):
            liste.append((code, encodage))
    return liste


# Vrai nom des objets Archipelago au « Prendre ? » (10/12/2026) : pour chaque lieu de la partie qui contient l'objet
# d'un autre joueur, « PIECE EMPREINTE0 nom_langue1 nom_langue2 … » (hexadécimal, encodage de chaque langue du jeu,
# même ordre que randomizer_ap_noms.txt ; « - » = garder « Objet Archipelago »). La DLL l'affiche à la place.
FICHIER_NOMS_LIEUX = "randomizer_ap_noms_lieux.txt"
FICHIER_TRACKER = "randomizer_ap_tracker.txt"      # ce qu'il y a dans chaque lieu, pour le tracker en jeu de la DLL
LONGUEUR_NOM = 40


def nom_affichable(texte, code):
    """Texte que la police du jeu sait afficher, ou None. Japonais / chinois : tout ; sinon, alphabet latin."""
    if code in ("jpn", "chS", "chT"):
        return texte
    if any(ord(c) > 0x24F for c in texte):
        return None
    return texte


def ecrire_noms(dossier):
    import noms_jeu
    from textes import tr
    lignes = []
    for code in noms_jeu.LANGUES_JEU.values():
        try:
            table, encodage = noms_jeu.textes_bruts(dossier, code)
        except (OSError, ValueError, KeyError):
            continue
        ancien = table.get(f"item{ID_OBJET_AP:03d}0")
        if not ancien:
            continue
        nouveau = tr("ap_objet_nom", LANGUE_APPLI.get(code, "en")).encode(encodage, "replace")
        lignes.append(ancien.hex() + "\t" + nouveau.hex() + "\n")
    try:
        (Path(dossier) / FICHIER_NOMS).write_text("".join(lignes), encoding="ascii")
    except OSError:
        pass


# Installation du monde (bouton de l'onglet, 09/12/2026, idée de Jojo) : celui qui crée la partie Archipelago a besoin
# de re_hd_remaster.apworld dans le dossier custom_worlds de son Archipelago. Fourni avec l'application.
FICHIER_APWORLD = "re_hd_remaster.apworld"


def dossiers_archipelago():
    """Dossiers custom_worlds des installations d'Archipelago trouvées (Windows : ProgramData par défaut)."""
    candidats = []
    for var in ("ProgramData", "LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)"):
        base = os.environ.get(var)
        if base:
            candidats += [Path(base) / "Archipelago", Path(base) / "Programs" / "Archipelago"]
    maison = Path.home()
    candidats += [Path("C:/Archipelago"), maison / "Archipelago", maison / ".local" / "share" / "Archipelago",
                  maison / "Applications" / "Archipelago"]
    trouves = []
    for d in candidats:
        if (d / "custom_worlds").is_dir() and d / "custom_worlds" not in trouves:
            trouves.append(d / "custom_worlds")
    return trouves


def version_apworld(chemin):
    """world_version d'un fichier .apworld (archipelago.json dans l'archive), ou None s'il est illisible."""
    import zipfile
    try:
        with zipfile.ZipFile(chemin) as z:
            nom = next(n for n in z.namelist() if n.endswith("/archipelago.json"))
            return str(json.loads(z.read(nom).decode("utf-8")).get("world_version") or "") or None
    except (OSError, ValueError, StopIteration, zipfile.BadZipFile):
        return None


def cle_version(v):
    """« 0.6.10 » -> (0, 6, 10) pour comparer (morceaux non numériques ignorés)."""
    return tuple(int(x) for x in str(v or "").split(".") if x.isdigit())


def etat_apworld(source):
    """(version livrée avec l'appli, [(dossier custom_worlds, version installée ou None)]) (16/12/2026)."""
    return version_apworld(source) if source else None, \
        [(d, version_apworld(d / FICHIER_APWORLD) if (d / FICHIER_APWORLD).is_file() else None)
         for d in dossiers_archipelago()]


def installer_apworld(source):
    """Copie l'apworld dans chaque custom_worlds trouvé (remplace l'ancienne version). Renvoie les chemins écrits."""
    import shutil
    ecrits = []
    for d in dossiers_archipelago():
        try:
            shutil.copyfile(source, d / FICHIER_APWORLD)
            ecrits.append(d / FICHIER_APWORLD)
        except OSError:
            pass
    return ecrits


class NomObjet(Msg):
    """Nom d'objet rendu dans la langue d'affichage du journal (comme un Msg : réaffiché dans une autre langue)."""

    def __init__(self, client, item, jeu):
        super().__init__(None)
        self.client, self.item, self.jeu = client, item, jeu

    def en(self, langue):
        return self.client.nom_objet(self.item, self.jeu, langue)


# ---------------------------------------------------------------------- client invisible (lancé avec le jeu)
#
# « Activer » dans l'onglet Archipelago enregistre la connexion (préférences de l'appli) ; ensuite, à chaque lancement
# du jeu, l'appli est relancée sans fenêtre avec --archipelago : par la DLL sous Windows (ligne ClientArchipelago de
# randomizer.ini), par l'option de lancement Steam sous Linux / Steam Deck. Elle attend le jeu, fait le travail du
# client, et s'arrête quand le jeu se ferme. Une seule à la fois (port local réservé). Journal :
# randomizer_archipelago_journal.txt dans le dossier du jeu.
PORT_UNIQUE = 47382
FICHIER_JOURNAL = "randomizer_archipelago_journal.txt"
# Onglet Archipelago du menu en jeu (31/12/2026, Jojo et Nefer) : la DLL écrit un ordre (« clé=valeur » par ligne, UTF-8 :
# action=connecter|deconnecter, serveur, joueur, et mdp seulement s'il a été changé) ; on l'efface dès qu'il est lu. On écrit
# l'état au même format, et on touche ce fichier toutes les 3 s : la DLL sait ainsi si un client est là.
FICHIER_ORDRE = "randomizer_ap_ordre.txt"
FICHIER_ETAT = "randomizer_ap_etat.txt"
ORDRE_PERIME = 60                                         # secondes : ordre d'un lancement précédent, à ignorer


def lire_ordre(dossier):
    """Ordre donné dans le menu en jeu, sinon None."""
    f = Path(dossier) / FICHIER_ORDRE
    try:
        recent = time.time() - f.stat().st_mtime < ORDRE_PERIME
        texte = f.read_text(encoding="utf-8", errors="replace")
        if recent and not texte.endswith("fin=1\n"):       # pas encore écrit en entier
            return None
        f.unlink()
    except OSError:
        return None
    ordre = dict(l.split("=", 1) for l in texte.splitlines() if "=" in l)
    return ordre if recent and ordre.get("action") in ("connecter", "deconnecter") else None


def ecrire_etat(dossier, statut, prefs, detail=""):
    """État montré dans le menu en jeu ; jamais le mot de passe, seulement s'il y en a un."""
    f = Path(dossier) / FICHIER_ETAT
    try:
        f.with_suffix(".tmp").write_text(
            f"etat={statut}\nserveur={prefs.get('ap_serveur', '')}\njoueur={prefs.get('ap_joueur', '')}\n"
            f"mdp={1 if prefs.get('ap_mdp') else 0}\ndetail={une_ligne(detail)[:200]}\n", encoding="utf-8")
        os.replace(f.with_suffix(".tmp"), f)
    except OSError:
        pass


def mode_automatique(prefs, donnees, langue="fr", attente_jeu=180, garder=None, apres_connexion=None):
    """prefs : préférences de l'appli (ap_auto, ap_serveur, ap_joueur, ap_mdp, ap_dossier). garder(clé, valeur) : les
    enregistre quand elles changent dans le menu en jeu. apres_connexion(dossier) : appelée jeu fermé, après une première
    connexion faite en jeu (comme « Activer » dans l'appli). Renvoie un code de sortie (0 : normal)."""
    import socket
    verrou = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        verrou.bind(("127.0.0.1", PORT_UNIQUE))           # déjà un client invisible : on laisse faire celui-là
    except OSError:
        return 0
    prefs = dict(prefs)
    actif = prefs.get("ap_auto") == "1"
    dossier = Path((prefs.get("ap_dossier") if actif else "") or prefs.get("dossier_jeu") or prefs.get("ap_dossier")
                   or gen.trouver_dossier_jeu() or ".")
    if not (dossier / "bhd.exe").exists():
        return 1
    # pas activé dans l'appli : on ne sert que pour le menu en jeu. Sous Windows, la DLL nous lance avec un ordre ; sous
    # Linux, elle ne peut pas : lancés par l'option de lancement Steam, on attend un ordre pendant toute la partie.
    if not actif and sys.platform == "win32" and not (dossier / FICHIER_ORDRE).exists():
        return 1
    journal = dossier / FICHIER_JOURNAL

    def noter(message, genre):
        if genre == "etat":
            return
        try:
            with open(journal, "a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S  ") + (message.en(langue) if isinstance(message, Msg)
                                                                 else str(message)) + "\n")
        except OSError:
            pass

    noter("---- client Archipelago (lancé avec le jeu)", "info")
    debut = time.time()
    while not qualite_vie.jeu_lance():
        if time.time() - debut > attente_jeu:
            noter("jeu pas lancé : arrêt", "info")
            return 0
        time.sleep(2)
    def connecter():
        c = Client(prefs.get("ap_serveur", ""), prefs.get("ap_joueur", ""), prefs.get("ap_mdp", ""), dossier,
                   donnees, lambda: langue, noter, deathlink=prefs.get("ap_deathlink") == "1")
        c.start()
        return c

    client = connecter() if actif else None
    a_garder = None                                       # réglages donnés en jeu, gardés seulement s'ils marchent
    absent, tour, dernier = 0, 0, None
    while True:
        ordre = lire_ordre(dossier)
        if ordre:
            if client:                                    # l'ancienne connexion est finie avant d'en ouvrir une autre
                client.arreter()
                client.join(10)
                client = None
            if ordre["action"] == "connecter":
                for cle, nom in (("ap_serveur", "serveur"), ("ap_joueur", "joueur"), ("ap_mdp", "mdp")):
                    if nom in ordre:
                        prefs[cle] = ordre[nom].strip()
                a_garder = {"ap_serveur", "ap_joueur", "ap_mdp"}
                noter("connexion demandée dans le menu en jeu", "info")
                client = connecter()
            else:
                noter("déconnexion demandée dans le menu en jeu", "info")
        if client and a_garder and client.statut in ("connecte", "seed"):
            if garder:
                for cle in a_garder:
                    garder(cle, prefs.get(cle, ""))
                garder("ap_auto", "1")
                garder("ap_dossier", str(dossier))
            a_garder = None
            nouveau = not actif
            actif = True
            if nouveau:
                prefs["a_finir"] = "1"
        etat = (client.statut, client.detail) if client else ("attente", "")
        if etat != dernier or tour % 6 == 0:
            ecrire_etat(dossier, etat[0], prefs, etat[1])
            dernier = etat
        time.sleep(0.5)
        tour += 1
        if tour % 6:
            continue
        absent = 0 if qualite_vie.jeu_lance() else absent + 1
        if absent >= 2:                                   # jeu fermé (deux vérifications de suite)
            if client and client.infos_seed is not None:  # nouvelle partie Archipelago : seed installée maintenant
                time.sleep(3)
            break
    if client:
        client.arreter()
        client.join(5)
    if prefs.get("a_finir") and apres_connexion:
        try:
            apres_connexion(dossier)
        except Exception as e:
            noter(f"fin de l'activation : {type(e).__name__} {e}", "alerte")
    try:
        (dossier / FICHIER_ETAT).unlink()
    except OSError:
        pass
    noter("jeu fermé : arrêt du client", "info")
    return 0
