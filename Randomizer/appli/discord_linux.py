"""Activité Discord sous Linux.

Le jeu y tourne dans Proton : la DLL ne peut pas joindre Discord, elle écrit donc l'activité dans le dossier du jeu
(randomizer_discord_etat.txt : numéro d'application, puis activité JSON ; réécrit toutes les 5 s). L'appli, ouverte
pendant la partie, la transmet au Discord de cet ordinateur. Sous Windows, la DLL parle directement à Discord."""
import json
import os
import select
import socket
import struct
import sys
import threading
import time
from pathlib import Path

FICHIER = "randomizer_discord_etat.txt"
PERIME = 20         # secondes sans réécriture : le jeu est fermé
PAUSE = 2
ECART = 4.5         # Discord accepte 5 changements toutes les 20 s
NOUVEL_ESSAI = 15
# paquet classique, Flatpak, Snap, Vesktop
SOUS_DOSSIERS = ("", "app/com.discordapp.Discord", ".flatpak/com.discordapp.Discord/xdg-run", "snap.discord",
                 "app/dev.vesktop.Vesktop", ".flatpak/dev.vesktop.Vesktop/xdg-run")


def prises():
    """Adresses possibles de Discord, celles qui existent seulement."""
    bases = [os.environ.get(v) for v in ("XDG_RUNTIME_DIR", "TMPDIR", "TMP", "TEMP")] + [f"/run/user/{os.getuid()}", "/tmp"]
    vues = []
    for base in dict.fromkeys(b for b in bases if b):
        for sous in SOUS_DOSSIERS:
            for n in range(10):
                p = Path(base, sous, f"discord-ipc-{n}")
                if p.exists():
                    vues.append(str(p))
    return vues


def lire_activite(dossier):
    """(numéro d'application, activité) si une partie tourne, sinon None."""
    try:
        f = Path(dossier) / FICHIER
        if abs(time.time() - f.stat().st_mtime) > PERIME:
            return None
        numero, activite = f.read_text(encoding="utf-8").split("\n", 1)
        activite = json.loads(activite)
    except (OSError, ValueError):
        return None
    return (numero.strip(), activite) if numero.strip().isdigit() and isinstance(activite, dict) else None


class Liaison:
    """Une connexion à Discord, pour un numéro d'application."""

    def __init__(self, adresse, numero):
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.numero, self.nonce = numero, 0
        try:
            self.s.settimeout(5)
            self.s.connect(adresse)
            self._ecrire(0, {"v": 1, "client_id": numero})
            code, r = self._lire()
            if code != 1 or r.get("evt") != "READY":
                raise OSError("Discord n'a pas accepté la connexion")
        except (OSError, ValueError):
            self.s.close()
            raise

    def _ecrire(self, code, objet):
        corps = json.dumps(objet).encode("utf-8")
        self.s.sendall(struct.pack("<II", code, len(corps)) + corps)

    def _octets(self, n):
        recu = b""
        while len(recu) < n:
            morceau = self.s.recv(n - len(recu))
            if not morceau:
                raise OSError("Discord a fermé la connexion")
            recu += morceau
        return recu

    def _lire(self):
        code, n = struct.unpack("<II", self._octets(8))
        if n > 1 << 20:
            raise OSError("réponse trop longue")
        return code, json.loads(self._octets(n))

    def envoyer(self, activite):
        self.nonce += 1
        self._ecrire(1, {"cmd": "SET_ACTIVITY", "nonce": str(self.nonce),
                         "args": {"pid": os.getpid(), "activity": activite}})
        for _ in range(10):
            code, r = self._lire()
            if code == 3:                           # PING : PONG, puis la vraie réponse
                self._ecrire(4, r)
            elif code != 1:
                raise OSError("Discord a fermé la connexion")
            elif r.get("nonce") == str(self.nonce):
                return
        raise OSError("pas de réponse de Discord")

    def vivante(self):
        """Faux si Discord a été fermé."""
        try:
            # select d'abord : recv attendrait le délai de la prise (5 s) quand il n'y a rien à lire
            return not select.select([self.s], [], [], 0)[0] or self.s.recv(1, socket.MSG_PEEK) != b""
        except (OSError, ValueError):
            return False

    def fermer(self):
        self.s.close()


def relier(numero):
    for adresse in prises():
        try:
            return Liaison(adresse, numero)
        except (OSError, ValueError):
            pass
    return None


def suivre(dossier, fini=lambda: False):
    """Boucle du fil : dossier() donne le dossier du jeu (ou "")."""
    liaison = affichee = None
    while not fini():
        attente = PAUSE
        d = dossier()
        partie = lire_activite(d) if d else None
        if liaison and (partie is None or partie[0] != liaison.numero or not liaison.vivante()):
            liaison.fermer()                        # jeu fermé : Discord efface l'activité avec la connexion
            liaison = affichee = None
        if partie and partie[1] != affichee:
            try:
                liaison = liaison or relier(partie[0])
                if liaison:
                    liaison.envoyer(partie[1])
                    affichee, attente = partie[1], ECART
                else:
                    attente = NOUVEL_ESSAI
            except (OSError, ValueError):
                liaison.fermer()
                liaison, affichee, attente = None, None, NOUVEL_ESSAI
        time.sleep(attente)
    if liaison:
        liaison.fermer()


def demarrer(dossier):
    if sys.platform.startswith("linux"):
        threading.Thread(target=suivre, args=(dossier,), daemon=True).start()
