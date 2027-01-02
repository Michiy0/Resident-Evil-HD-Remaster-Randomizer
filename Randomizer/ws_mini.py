"""Client WebSocket minimal (RFC 6455), sans dépendance, pour parler au serveur Archipelago (09/12/2026).

ws:// et wss:// (ssl de Python), messages texte, ping/pong, fermeture. Pas d'extension (pas de compression) : le
serveur Archipelago envoie alors des messages non compressés.

    ws = Connexion("ws://localhost:38281")
    ws.envoyer('[{"cmd": "GetDataPackage"}]')
    texte = ws.recevoir(delai=1.0)      # None si rien dans le délai
"""
import base64
import os
import socket
import ssl
import struct
import time
from urllib.parse import urlparse


class Fermee(Exception):
    pass


class Connexion:
    def __init__(self, url, delai=10):
        u = urlparse(url if "://" in url else "ws://" + url)
        securise = u.scheme == "wss"
        hote, port = u.hostname, u.port or (443 if securise else 80)
        brut = socket.create_connection((hote, port), timeout=delai)
        if securise:
            brut = ssl.create_default_context().wrap_socket(brut, server_hostname=hote)
        self.s = brut
        self.tampon = b""
        self.vu, self.demande = time.monotonic(), 0.0     # dernière donnée reçue, dernier ping envoyé
        cle = base64.b64encode(os.urandom(16)).decode()
        chemin = u.path or "/"
        requete = (f"GET {chemin} HTTP/1.1\r\nHost: {hote}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                   f"Sec-WebSocket-Key: {cle}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.s.sendall(requete.encode())
        while b"\r\n\r\n" not in self.tampon:
            morceau = self.s.recv(4096)
            if not morceau:
                raise Fermee("connexion refusée pendant la poignée de main")
            self.tampon += morceau
        entete, self.tampon = self.tampon.split(b"\r\n\r\n", 1)
        if b" 101 " not in entete.split(b"\r\n", 1)[0]:
            raise Fermee("réponse inattendue : " + entete.split(b"\r\n", 1)[0].decode(errors="replace"))

    def _trame(self, code, donnees):
        masque = os.urandom(4)
        n = len(donnees)
        if n < 126:
            entete = struct.pack("!BB", 0x80 | code, 0x80 | n)
        elif n < 65536:
            entete = struct.pack("!BBH", 0x80 | code, 0x80 | 126, n)
        else:
            entete = struct.pack("!BBQ", 0x80 | code, 0x80 | 127, n)
        corps = bytes(b ^ masque[i % 4] for i, b in enumerate(donnees))
        self.s.sendall(entete + masque + corps)

    def envoyer(self, texte):
        self._trame(0x1, texte.encode("utf-8"))

    def _lire(self, n):
        while len(self.tampon) < n:
            morceau = self.s.recv(65536)
            if not morceau:
                raise Fermee("connexion fermée par le serveur")
            self.tampon += morceau
        donnees, self.tampon = self.tampon[:n], self.tampon[n:]
        return donnees

    def recevoir(self, delai=None):
        """Message texte suivant (str), ou None si rien n'arrive dans le délai."""
        message, code_message = b"", None
        while True:
            if not self.tampon:
                self.s.settimeout(delai)
                try:
                    morceau = self.s.recv(65536)
                except (socket.timeout, TimeoutError):
                    return None
                finally:
                    self.s.settimeout(None)
                if not morceau:
                    raise Fermee("connexion fermée par le serveur")
                self.tampon += morceau
                self.vu = time.monotonic()
            b1, b2 = self._lire(2)
            fin, code = b1 & 0x80, b1 & 0x0F
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack("!H", self._lire(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._lire(8))[0]
            masque = self._lire(4) if b2 & 0x80 else None
            donnees = self._lire(n)
            if masque:
                donnees = bytes(b ^ masque[i % 4] for i, b in enumerate(donnees))
            if code == 0x9:                      # ping -> pong
                self._trame(0xA, donnees)
                continue
            if code == 0xA:
                continue
            if code == 0x8:
                raise Fermee("fermeture demandée par le serveur")
            if code in (0x1, 0x2):
                code_message, message = code, donnees
            else:                                 # suite d'un message fragmenté
                message += donnees
            if fin:
                return message.decode("utf-8", errors="replace")

    def surveiller(self, ping=20, mort=30):
        """Rien reçu depuis « ping » s : on demande un signe de vie ; toujours rien « mort » s plus tard : connexion perdue (02/01/2027 :
        Wi-Fi coupé, PC mis en veille… sans cela, on se croyait connecté sans fin)."""
        t = time.monotonic()
        if self.demande > self.vu:                    # ping sans réponse
            if t - self.demande > mort:
                raise Fermee("plus de réponse du serveur")
        elif t - self.vu > ping:
            self.demande = t
            self._trame(0x9, b"")

    def fermer(self):
        try:
            self._trame(0x8, b"")
            self.s.close()
        except OSError:
            pass
