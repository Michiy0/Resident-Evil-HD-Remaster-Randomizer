"""Musique de fond de l'appli (Jojo, 23/12/2026) : une par thème, coupée tant que le joueur ne l'a pas activée.

Lecture par miniaudio (module facultatif : sans lui, ou sans carte son, l'appli marche sans musique et les réglages sont
cachés). Le fichier est décodé une fois en mémoire et rejoué en boucle sans coupure ; volume réglé en direct. La musique
s'arrête pendant que le jeu tourne."""
import atexit

from . import systeme
from .version import SIMPLE

try:
    import miniaudio
except ImportError:
    miniaudio = None

VOLUME_DEFAUT = 70 if SIMPLE else 30             # version simplifiée : la barre ne règle que les aperçus


def possible():
    return miniaudio is not None and not SIMPLE


class Musique:
    def __init__(self, app):
        self.app, self.prefs = app, app.prefs
        self.appareil = None
        self.joue = None                       # thème de la musique chargée
        self.ecoute = None                     # aperçu de l'onglet Sons et musiques : suit la même barre
        self.pause = False                     # le jeu tourne
        self.gain, self._fondu = 0.0, None
        atexit.register(self.fermer)           # une carte son ouverte empêcherait le programme de se terminer
        self._demande = 0                      # seul le dernier chargement demandé compte

    # ------------------------------------------------------------------ réglages
    def active(self):
        return self.prefs.get("musique") == "1"

    def volume(self):
        try:
            return min(max(int(self.prefs.get("musique_volume", VOLUME_DEFAUT)), 0), 100)
        except (TypeError, ValueError):
            return VOLUME_DEFAUT

    def puissance(self):
        """Volume choisi, de 0 à 1, comme l'oreille l'entend (elle ne suit pas les nombres de façon régulière) ; pour la
        musique et pour les autres sons de l'appli."""
        v = getattr(self, "_volume_en_cours", None)
        return ((self.volume() if v is None else v) / 100) ** 1.7

    def volume_apercus(self):
        """Pour les aperçus de l'onglet Sons et musiques, de 0 à 1 ; plus fort que la musique de fond : on les écoute."""
        v = getattr(self, "_volume_en_cours", None)
        return (self.volume() if v is None else v) / 100

    def activer(self, oui):
        self.prefs.set("musique", "1" if oui else "0")
        self.actualiser()

    def regler_volume(self, n, garder=True):
        if garder:
            self.prefs.set("musique_volume", str(n))
        self._volume_en_cours = n
        systeme.regler_sons(self.puissance())
        if self.ecoute:
            self.ecoute.regler_volume()
        if self.appareil and self._fondu is None:
            self._appliquer(1.0)

    def en_pause(self, oui):
        if oui != self.pause:
            self.pause = oui
            self.actualiser()

    # ------------------------------------------------------------------ lecture
    def actualiser(self):
        """Lance, change ou arrête la musique selon les réglages, le thème et le jeu ; toujours en fondu."""
        if not possible():
            return
        voulue = self.app.theme if self.active() and not self.pause else None
        if voulue == self.joue:
            if voulue:
                self._fondre(1.0)
            return
        self.joue = voulue
        self._demande += 1
        self._fondre(0.0, lambda n=self._demande: self._changer(n))

    def _changer(self, n):
        if n != self._demande:
            return
        self._fermer_appareil()
        fichier = systeme.ressource(f"musique_{self.joue}.ogg") if self.joue else None
        if fichier:
            self.app.executer(lambda: self._ouvrir(str(fichier)), lambda r: self._ouvert(n, r))

    @staticmethod
    def _ouvrir(fichier):                      # dans un fil : décodage et carte son
        son = miniaudio.decode_file(fichier, output_format=miniaudio.SampleFormat.SIGNED16, nchannels=2,
                                    sample_rate=44100)
        donnees = memoryview(son.samples).cast("B")
        appareil = miniaudio.PlaybackDevice(output_format=miniaudio.SampleFormat.SIGNED16, nchannels=2,
                                            sample_rate=44100, buffersize_msec=200, app_name=systeme.NOM_APPLI)
        appareil.set_master_volume(0.0)

        def boucle():
            i, demande = 0, (yield b"")
            while True:
                n = demande * 4                # 2 voies de 16 bits
                bloc = bytes(donnees[i:i + n])
                while len(bloc) < n:
                    bloc += bytes(donnees[:n - len(bloc)])
                i = (i + n) % len(donnees)
                demande = yield bloc
        lecture = boucle()
        next(lecture)
        appareil.start(lecture)
        return appareil

    def _ouvert(self, n, r):
        if isinstance(r, Exception):           # pas de carte son : silence, sans erreur
            if n == self._demande:
                self.joue = None
            return
        if n != self._demande:                 # réglage changé pendant le chargement
            self.app.executer(r.close)
            return
        self.appareil = r
        self.gain = 0.0
        self._fondre(1.0)

    def _appliquer(self, gain):
        self.gain = gain
        if self.appareil:
            try:
                self.appareil.set_master_volume(gain * self.puissance())
            except miniaudio.MiniaudioError:
                pass

    def _fondre(self, cible, fin=None):
        if self._fondu:
            self.app.after_cancel(self._fondu)
            self._fondu = None
        if not self.appareil or abs(self.gain - cible) < .01:
            self._appliquer(cible)
            if fin:
                fin()
            return
        pas = .06 if cible > self.gain else -.12
        self._appliquer(min(max(self.gain + pas, 0.0), 1.0))
        self._fondu = self.app.after(40, self._fondre, cible, fin)

    def _fermer_appareil(self, attendre=False):
        appareil, self.appareil = self.appareil, None
        if appareil and attendre:
            appareil.close()
        elif appareil:                         # dans un fil : la fermeture peut figer l'interface un instant
            self.app.executer(appareil.close)
        self.gain = 0.0

    def fermer(self):
        self._demande += 1
        self.joue = None
        self._fermer_appareil(attendre=True)
