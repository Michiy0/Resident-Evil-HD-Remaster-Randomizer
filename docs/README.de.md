# Resident Evil HD Remaster Randomizer (PC / Steam)

[English](README.en.md) · [Français](README.fr.md) · **Deutsch** · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

> ⚠️ **Diese Übersetzung wurde noch nicht von einem Muttersprachler geprüft.** Die englische Fassung
> ([README.en.md](README.en.md)) ist die Referenz und kann aktueller sein. Fehler bitte in einem
> [Issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) melden.

**[⬇ Neueste Version herunterladen](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
[Problem melden](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

Der Randomizer **verteilt die Gegenstände des Spiels neu**: Munition, Kräuter, Farbbänder… liegen nicht mehr
dort, wo man sie erwartet, und jedes neue Spiel läuft anders ab. Der neue Gegenstand erscheint direkt am Boden
und in der Vorschau vor dem Aufheben.

Jede Mischung hat eine Nummer, den **Seed**. Derselbe Seed ergibt immer genau dieselbe Mischung: Teile die
Nummer, und ein Freund kann dasselbe Spiel spielen wie du, jeder auf seinem PC oder Steam Deck, um Zeiten
oder Strategien zu vergleichen.

> Inoffizielles **Fanprojekt**, nicht mit Capcom verbunden. Es sind keine Spieldateien enthalten: Du brauchst
> [Resident Evil HD Remaster auf Steam](https://store.steampowered.com/app/304240/).

## Kurz gesagt

- **Gegenstände wechseln den Platz**: Munition, Kräuter, Farbbänder, Dolche… und auf Wunsch auch **Schlüssel und
  Rätselgegenstände**, mit einer Logik, die das Spiel immer schaffbar hält.
- **Eine einfache App**: Randomizer installieren, Optionen wählen, Seed erstellen, fertig. Ein Klick bringt
  das Originalspiel zurück.
- **Sonst nichts zu installieren**: Eine kleine DLL wird mit dem Spiel geladen und erledigt die Arbeit. Keine
  Spieldatei wird verändert.
- **Komfort**: Türen überspringen, randloses Fenster, 120 FPS, ausgeblendeter Mauszeiger und die
  Anzeigeeinstellungen des Spiels, alles eingebaut; dazu die Knöpfe **Spiel starten** und **Zu Steam
  hinzufügen** (mit eigenen Steam-Bildern).
- **Chris und Jill**: Chris in Sehr leicht und Leicht, Jill in Sehr leicht, im neuen Spiel und in *Noch einmal*;
  Normal und Schwer sind für beide spielbar (vorläufig).
- **Windows und Steam Deck**: eine Windows-App und eine native Linux-App für das Steam Deck. Die App lässt sich
  auch mit einem **Controller** bedienen (und auf dem Steam Deck mit den Trackpads).
- **9 Sprachen**: Englisch, Französisch, Deutsch, Italienisch, Japanisch, Spanisch, Portugiesisch, Russisch
  und Chinesisch (standardmäßig die Systemsprache).
- **Gemeinschaftsprojekt**: Jeder Spieler kann mit dem eingebauten Erfassungsmodus helfen, die Gegenstände
  des Spiels zu erfassen.
- **Archipelago (Beta)**: Spiele Resident Evil HD Remaster in einer [Archipelago](https://archipelago.gg)-Multiworld
  mit anderen Spielern und anderen Spielen (siehe [Archipelago](#archipelago-beta)).

## Bilder

<p align="center"><img src="../images/avant_apres.gif" alt="Derselbe Raum im Originalspiel und mit dem Randomizer" width="640"><br><sub>Derselbe Raum, erst Originalspiel, dann Randomizer: Der Dolch auf dem Tisch ist jetzt ein grünes Kraut, und das Gewehr an der Wand wurde durch ein Pistolenmagazin ersetzt — sofort sichtbar, ohne etwas aufzuheben</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Seed erstellen" width="420"><br><sub>Seed erstellen: Schlüssel und Rätselgegenstände</sub></td>
<td align="center"><img src="../images/appli_installation_en.png" alt="Installation" width="420"><br><sub>Installation: die DLL mit einem Klick</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_difficulte_en.png" alt="Charakter und Schwierigkeit: welche Antwort im Spiel zu wählen ist" width="420"><br><sub>Charakter und Schwierigkeit: welche Antwort im Spiel zu wählen ist</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler" width="420"><br><sub>Spoiler: die vollständige Liste der Änderungen, farbig nach Art des Gegenstands</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_options_en.png" alt="Für Verrückte: nur das Ende garantiert, ohne Logik, Gewächshaus, Signalraketen, goldenes Emblem" width="420"><br><sub>Für Verrückte: nur das Ende garantiert, ohne Logik, Gewächshaus, Signalraketen, goldenes Emblem</sub></td>
<td align="center"><img src="../images/appli_armes_en.png" alt="Waffen: zufällige Waffen, Startwaffe und Messer, Feldflasche" width="420"><br><sub>Waffen: zufällige Waffen, Startwaffe und Messer, Feldflasche</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_indices_en.png" alt="Hinweise: einer nach dem anderen" width="420"><br><sub>Hinweise: einer nach dem anderen</sub></td>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Komfort: Anzeigeeinstellungen, Türen überspringen, ausgeblendeter Mauszeiger" width="420"><br><sub>Komfort: Anzeigeeinstellungen, Türen überspringen, ausgeblendeter Mauszeiger</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: Statusleiste, Verbindung und Hinweis auf die Kiste aus der Ferne" width="420"><br><sub>Archipelago: Statusleiste, Verbindung und Hinweis auf die Kiste aus der Ferne</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, Im Spiel: wie die Kiste aus der Ferne funktioniert, und ihre Tasten" width="420"><br><sub>Archipelago, Im Spiel: wie die Kiste aus der Ferne funktioniert, und ihre Tasten</sub></td>
</tr>
</table>

## Stand

| Unterstützt | Demnächst |
|---|---|
| **Chris, Sehr leicht und Leicht** (ganzes Spiel erfasst, Labor inklusive; Sehr leicht von Arver); **Chris, Normal und Schwer: vorläufig** (unsere Erfassung in Leicht plus die Daten von Benn Powell, mit kurzen Erfassungen überprüft; Schlüssel und wichtige Gegenstände kommen nur an sichere Fundorte); **Jill, Sehr leicht** (ganzes Spiel von Nefer erfasst; Schlüssellogik angepasst: Dietrich, Feuerzeug, Granatwerfer; Option leere V-JOLT-Flaschen, zufällig oder immer vor Pflanze 42); **Jill, Normal und Schwer: vorläufig** (Nefers Erfassung in Sehr leicht plus die Daten von Benn Powell). Neues Spiel und *Noch einmal* | Jill in Leicht (muss erfasst werden) |
| 164 Fundorte: Munition (Pistole, Gewehr, Magnum), grüne, rote und blaue Kräuter, Farbbänder, Dolche, Blendgranaten, Selbstverteidigungspistole, Erste-Hilfe-Sprays und -Kästen | — |
| Optionen **Zufällige Schlüssel** und **Zufällige Rätselgegenstände**, **mit Logik**: Das Spiel bleibt immer schaffbar (ein Schlüssel landet nie hinter der Tür, die er öffnet). Jeder Gegenstand lässt sich an- oder abwählen, die 3 MO-Disks einzeln. Villa, Hof, Wohnheim und Labor, Rätsel inklusive | Bienenpräparat und Köder ohne Haken (das Aquariumrätsel blockiert, wenn sie verschoben werden) |
| **Gegenstände am Boden sichtbar**: Der neue Gegenstand erscheint im Raum und in der Vorschau, auch fallengelassene oder enthüllte Gegenstände (Hundehalsband, Grabsymbole), untersuchte Gegenstände (Emblem am Kamin, Angelhaken) und in kurzen Szenen erhaltene; Option **Zufällige Kiste am Start** (auch in *Noch einmal*); Option **Schrankschlüssel von Anfang an** | — |
| Option **Zufällige Waffen**, mit Auswahl der Waffen (Pistole, Gewehr, Kampfgewehr, Magnum; Granatwerfer mit Jill) und Option **Garantierte Startwaffe** (zu Spielbeginn ins Inventar, mit Munition; mit Jill ersetzt sie die Startpistole); Option **Zufälliges Startmesser** (du kannst ohne Waffe beginnen!); echte Bodenmodelle für das Messer (mit Jill ihr eigenes), Samurai Edge und Raketenwerfer mit unendlicher Munition | Der Flammenwerfer als normale Waffe, zufällige Gegner, zufällige Türen |
| **Feldflasche**: zufällige Feldflasche (immer auffindbar) und schon gefüllte Feldflasche (2 Ladungen) | — |
| Bereich **Spaß**: **Bonuswaffen** (Samurai Edge und Raketenwerfer mit unendlicher Munition, jeweils anstelle eines zufälligen Gegenstands) und **schon volle Treibstoffkapsel** (sie explodiert, wenn du rennst, getroffen wirst oder schießt!). **Für Verrückte**: wichtige Gegenstände im Gewächshaus, **Signalraketen überall**, **goldenes Emblem gemischt**, **Flammenwerfer gemischt** (Chris: vor dem Aufheben des Gegenstands im Felsgang mitnehmen, die Tür schließt sich hinter dir), **Selbstverteidigungspistole zu Beginn möglich** (mit der garantierten Startwaffe kann die Selbstverteidigungspistole mit nur einer Kugel wie jede Waffe gezogen werden), **nur das Ende garantiert** und **ohne Logik** (reines Chaos, das Spiel ist fast immer blockiert) | — |
| Tab **Hinweise**: wo jeder wichtige Gegenstand ist (Bereich, dann genauer Raum) und ob ein Raum etwas verbirgt, jeder Hinweis bis zum Klick verborgen, mit Suchleiste. **Spoiler** mit Farbcode nach Art des Gegenstands (Schlüssel, Rätselgegenstände, Waffen, Heilung, Munition, Farbbänder, Verteidigungsgegenstände), Munition der Waffen ausgeschrieben und Startinventar | — |
| Tab **Komfort**: **Türen überspringen** (keine Türanimationen mehr), **randloses Fenster**, **120 FPS** (randlos oder im Fenster), **ausgeblendeter Mauszeiger** und die Anzeigeeinstellungen des Spiels (Auflösung, Bildwiederholrate, vertikale Synchronisation); Knöpfe **Spiel starten** und **Zu Steam hinzufügen** (Nicht-Steam-Verknüpfung mit eigenen Bildern und, auf dem Steam Deck, eigener Steuerung: rechtes Trackpad = Maus, linkes Trackpad = Scrollen) | — |
| Windows und **Steam Deck** (im Spiel unter Proton getestet, auch SD-Karte); Linux. **Controller-Unterstützung** in der App: Steuerkreuz zum Bewegen, A zum Bestätigen, B zum Abbrechen, LT / RT für die Tabs, LB / RB für die Untertabs, rechter Stick zum Scrollen | — |
| **[Archipelago](#archipelago-beta)** (Beta): Chris (alle Schwierigkeitsgrade) und Jill (Sehr leicht, Normal, Schwer); die Welt wird aus der App installiert, die `.yaml` übernimmt die Solo-Optionen, der Client startet mit dem Spiel; Gegenstände anderer Spieler zeigen das Archipelago-Logo und ihren echten Namen, erhaltene Gegenstände landen in einer Kiste aus der Ferne; **DeathLink** | Durch Szenen erhaltene Gegenstände (wie Barrys Granatwerfer) |

**Benötigte Spielversion**: die aktuelle Steam-`bhd.exe` (9.640.360 Bytes). Die App prüft das; bei jeder
anderen Version bleibt der Randomizer inaktiv und das Spiel unverändert.

## Was noch zu tun ist

Der Randomizer ist schon spielbar, aber vieles ist noch geplant, ungefähr in dieser Reihenfolge:

1. **Weitere Schwierigkeitsgrade**: Jill in Leicht muss noch erfasst werden (neues Spiel, *II. Gamer*); kurze
   Erfassungen in Normal und Schwer würden die vorläufigen Daten bestätigen, für Chris und Jill.
2. **[Archipelago](#archipelago-beta)** (Beta): ein echtes Spiel mit mehreren Spielern und die durch
   Szenen erhaltenen Gegenstände.
3. **Der Flammenwerfer** (nur Chris): die Option *Für Verrückte* im Spiel testen.
4. **Zufällige Gegner**: die Gegner jedes Raums mischen.
5. **Zufällige Türen**: jede Tür führt in einen anderen Raum.

## Archipelago (Beta)

[Archipelago](https://archipelago.gg) ist ein Multi-Game-Randomizer: Die Gegenstände deines Spiels können in den
Spielen anderer Spieler landen (und umgekehrt), jeder in seinem eigenen Spiel, gleichzeitig.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Meldungen im Spiel: erhaltene und gesendete Gegenstände mit den Gegenstandssymbolen des Spiels" width="720"><br><sub>Gegenstände von anderen Spielern und Gegenstände, die du ihnen schickst, erscheinen oben links mit dem Symbol des Gegenstands aus dem Spiel — ohne während des Spielens in die App schauen zu müssen</sub></p>

**Was du brauchst**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 oder neuer und die
Randomizer-App.

### Einrichtung

1. **Die Welt installieren** (`re_hd_remaster.apworld`): im Tab *Archipelago* (*apworld / yaml vorbereiten*) der App auf **Welt in Archipelago
   installieren** klicken. Von Hand: Die Datei liegt im Ordner der App und auf der Release-Seite und gehört in den
   Ordner `custom_worlds` von Archipelago. Nur wer das Spiel generiert, braucht sie (meist der Host).
2. **Deine `.yaml` erstellen**: Wähle deine Optionen in den Tabs des Solomodus (Charakter, Schwierigkeit, Waffen,
   Schlüssel und Rätselgegenstände, Startmesser und Startkiste…), gib im Tab *Archipelago* (*apworld / yaml vorbereiten*) deinen Spielernamen ein
   und klicke auf **Meine .yaml-Datei erstellen**. Schicke sie dem Host, der das Spiel wie für jedes andere Spiel
   generiert.
3. **Verbinden**: Gib im Tab *Archipelago* (*Spielen*) den Server (Adresse:Port), deinen Spielernamen und gegebenenfalls das
   Passwort ein und klicke auf **Aktivieren**. Der Client startet dann von selbst **mit dem Spiel**: kein Fenster,
   das offen bleiben muss. Unter Linux / Steam Deck gibt der Tab eine Startoption zum Kopieren in Steam (noch nicht
   getestet).
4. **Spielen**: Beginne ein **neues Spiel** mit Charakter und Schwierigkeit deiner `.yaml`.

### Im Spiel

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="Ein Archipelago-Gegenstand im Spiel: das Archipelago-Logo dreht sich auf dem Boden des Generatorraums" width="480"><br><sub>Ein Gegenstand, der einem anderen Spieler gehört: das Archipelago-Logo dreht sich, damit man es gut sieht</sub></p>

- **Archipelago-Gegenstände** (die anderer Spieler): ein kleines Archipelago-Logo. Beim Aufheben zeigt das Spiel den
  echten Namen des Gegenstands und seinen Besitzer (zum Beispiel *Map Bombs (Nefer)*); er geht an seinen Besitzer
  und belegt nie einen Platz im Inventar, auch wenn es voll ist.
- **Erhaltene Gegenstände** landen in der **Kiste**. Da am Anfang ohne Schlüssel keine Kiste erreichbar ist,
  öffnet sich eine **Kiste aus der Ferne** überall mit der Taste **B** (Tastatur) oder **L3 + R3** (beide Sticks
  gedrückt, Controller), sobald du den ersten Gegenstand erhalten hast. Sie wird für das ganze Spiel abgeschaltet,
  sobald du einen Raum mit einer echten Kiste betrittst (eine Meldung sagt es).
- **Tasten der Kiste aus der Ferne**: änderbar im Tab *Archipelago* der App, Unter-Tab *Im Spiel* (gilt ab dem nächsten Spielstart).
- **Verteidigungsgegenstände** (Dolch, Blendgranate, Jills Lithiumbatterie) kommen direkt ins **taktische
  Arsenal**, wie beim Aufheben.
- **Ziel**: Wenn du das Ende erreichst, weiß der Server, dass dein Spiel abgeschlossen ist.
- **Schlüssel und Rätselgegenstände**: gleiche Logik wie im Solomodus, das Spiel bleibt immer schaffbar.
- Erhaltene **Munition und Farbbänder** kommen in das Kistenfach, das sie schon enthält (bis 255 pro Fach, wie im Spiel), statt viele kleine Stapel zu bilden.
- **DeathLink** (Kästchen im Tab *Archipelago* der App): Stirbst du, sterben die anderen Spieler; stirbt einer von ihnen, stirbt deine Figur, sobald du die Kontrolle hast (nie während einer Tür oder Szene). Todesmeldungen erscheinen in Rot.

### Grenzen der Beta

- **Chris**: alle Schwierigkeitsgrade (Normal und Schwer mit vorläufigen Daten); **Jill**: Sehr leicht, Normal und
  Schwer (vorläufig); ihr Leicht ist noch nicht erfasst.
- Die Bonuswaffen gehören nicht zu Archipelago.

## Fortschritt der Erfassung

Anteil der in einem **neuen Spiel** erfassten Räume, je Charakter und Schwierigkeit (siehe
[Projekt unterstützen](#projekt-unterstützen)). Details in der [englischen Fassung](README.en.md#survey-progress).

<img src="../images/progression_en.svg" alt="Fortschritt der Erfassung" width="800">

## Installation

### Windows

1. Lade `ResidentEvilHDRemasterRandomizer-v…-windows.zip` von den
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** herunter und entpacke es irgendwo.
2. Starte `Resident Evil HD Remaster Randomizer.exe`. Der Spielordner wird automatisch gefunden (sonst: **Durchsuchen…**).
3. Tab **Installation**: Klicke einmal auf **DLL installieren**. Der Tab **Seed erstellen** wird freigeschaltet.
4. Wähle deine Optionen und klicke auf **Seed erstellen** (lass „Seed im Spiel installieren“ angehakt).
5. Starte das Spiel über Steam mit dem **in der App gewählten Charakter und Schwierigkeitsgrad** (standardmäßig
   Chris, Leicht). Für Leicht wähle bei der Frage nach deinem Spielstil die 2. Antwort, **„II. Gamer“**. Aus einem
   abgeschlossenen Spielstand („Noch einmal“): Schwierigkeit nach Namen wählen. Mit einem anderen Charakter oder
   Schwierigkeitsgrad wird der Seed nicht angewendet.

Für einen anderen Seed: einen neuen erstellen und das Spiel neu starten. Die App **aktualisiert sich selbst**: Sie
prüft beim Start und alle 10 Minuten, solange sie offen ist (oder sofort mit dem Knopf ⟳).

> **SmartScreen / Antivirus**: Die exe ist nicht signiert (Hobbyprojekt). Windows kann „Der Computer wurde
> durch Windows geschützt“ anzeigen → *Weitere Informationen* → *Trotzdem ausführen*. Manche Antivirenprogramme
> melden die DLL fälschlich: Sie nutzt einen Hardware-Haltepunkt (wie Cheat Engine). Der gesamte Quellcode
> ist in diesem Repository.

### Steam Deck / Linux

Die App gibt es als **native Linux-Version** (ohne Proton); das Spiel selbst läuft weiter mit Proton.

1. Lade im **Desktop-Modus** `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` herunter und entpacke es.
2. Doppelklicke auf `Resident Evil HD Remaster Randomizer` (falls nötig: Rechtsklick → *Eigenschaften* →
   *Berechtigungen* → „Ausführbar“). Das Spiel wird in deiner Steam-Bibliothek gefunden, auch auf der SD-Karte.
3. Tab **Installation**: **DLL installieren**, dann die Startoption **Kopieren** und einmal in Steam einfügen
   (*Eigenschaften des Spiels → Startoptionen*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Wenn du **BhdTool** (oder einen anderen Mod in `dinput8.dll`) nutzt, hake *Auch dinput8.dll laden* an.
4. **Seed erstellen**, dann das Spiel starten.

Um die App im **Spielmodus** zu nutzen, klicke unten in der App auf **Zu Steam hinzufügen** (Steam geschlossen):
Sie wird als Nicht-Steam-Spiel hinzugefügt, mit eigenen Bildern und eigener Steuerung (die Tasten bedienen die
App, rechtes Trackpad = Maus, linkes Trackpad = Scrollen). Der Knopf **Beenden** oben rechts schließt sie sauber.

**Zurück zum Originalspiel**: in der App **DLL deinstallieren** (auf dem Steam Deck auch die Startoption
entfernen).

## Benutzung

Die App hat acht Tabs und oben rechts eine Sprachauswahl („Automatisch“ = Systemsprache).

- **Installation** — Spielordner, Status von Randomizer und installiertem Seed, DLL installieren /
  aktualisieren / deinstallieren (und die Startoption auf dem Steam Deck).
- **Seed erstellen** — mit acht Untertabs:
  - *Charakter und Schwierigkeit*: Chris (Sehr leicht, Leicht; Normal und Schwer vorläufig) oder Jill (Sehr leicht; Normal und Schwer vorläufig); was es
    nur für eine Figur gibt, wird nur mit ihr angezeigt;
  - *Optionen*: Gegenstände am Boden sichtbar, Zufällige Kiste am Start;
  - *Waffen*: Zufällige Waffen (mit Waffenliste), Garantierte Startwaffe, Zufälliges Startmesser; darunter die
    *Feldflasche* (zufällig, schon gefüllt);
  - *Schlüssel und Rätselgegenstände*: zufällige Schlüssel und Rätselgegenstände, jeweils mit Liste (*MO-Disk*
    klappt die 3 Disks auf, *Alter Schlüssel* die 5 alten Schlüssel); mit Jill eine dritte Kachel: *Leere
    Flaschen (V-JOLT)*;
  - *Für Verrückte*: nur das Ende garantiert; ohne Logik; wichtige Gegenstände im Gewächshaus; Signalraketen
    überall; goldenes Emblem gemischt; Flammenwerfer gemischt (Chris: den Gegenstand im Felsgang erst mit dem
    Flammenwerfer aufheben, die Tür schließt sich hinter dir); Selbstverteidigungspistole zu Beginn möglich;
  - *Gegner*: Zufällige Gegner (demnächst);
  - *Türen*: Zufällige Türen, jede Tür führt in einen anderen Raum (demnächst);
  - *Spaß*: Bonuswaffen (Samurai Edge, Raketenwerfer oder beide) und schon volle Treibstoffkapsel;
  - **Seed erstellen** mit dem Seed (oder „Zufällig“) daneben — gleicher Seed + gleiche Optionen = gleiches
    Ergebnis.
- **Spoiler** — das Startinventar, dann die vollständige Liste der Änderungen als Tabelle, farbig nach Art des
  Gegenstands, mit Suche und Sortierung, verborgen, bis du *Spoiler anzeigen* anhakst.
- **Hinweise** — wo jeder wichtige Gegenstand ist und ob ein Raum etwas verbirgt; jedes Feld bleibt bis zum
  Klick verborgen, mit Suchleiste. Die Gegenstände haben dieselben Farben wie im Spoiler.
- **Komfort** — die Anzeigeeinstellungen des Spiels (Auflösung, Bildwiederholrate, Vollbild / Fenster /
  randloses Fenster, 30 / 60 / 120 FPS, vertikale Synchronisation; was im gewählten Modus nicht gilt, ist
  ausgegraut), dann Türen überspringen und ausgeblendeter Mauszeiger. Gilt ab dem nächsten Spielstart.
- **Archipelago** (Beta) — die Welt installieren, deine `.yaml` erstellen, verbinden (der Client startet mit
  dem Spiel) und wie die Kiste aus der Ferne funktioniert (siehe [Archipelago](#archipelago-beta)).
- **Projekt unterstützen** — Erfassungsmodus und Fortschrittsbalken.
- **Info** — Mitwirkende und ein Link zu dieser Seite.

Unten im Fenster startet **Spiel starten** das Spiel über Steam, und **Zu Steam hinzufügen** fügt die App mit
ihren Bildern deiner Steam-Bibliothek hinzu (Steam vorher beenden).

**Controller**: Sobald du einen Controller berührst, zeigt ein roter Rahmen das gewählte Element. Steuerkreuz
oder linker Stick zum Bewegen, **A** zum Bestätigen (Auswahlliste öffnen, dann A zum Wählen), **B** zum
Abbrechen, **LT / RT** für die Tabs, **LB / RB** für die Untertabs, rechter Stick zum Scrollen; LT / RT und
LB / RB werden neben den Tabs angezeigt. Eine Mausbewegung schaltet zurück in den Mausmodus.

### Kompatibilität

- **BhdTool**: kompatibel (es nutzt `dinput8.dll`, der Randomizer `xinput1_4.dll`).
- **Ein anderer Mod, der eine `xinput1_4.dll` installiert**: nicht kompatibel. Die App erkennt ihn und rührt ihn nie an.

## Empfohlene Mods

Türen überspringen, randloses Fenster, 120 FPS und ausgeblendeter Mauszeiger sind jetzt im Randomizer
eingebaut (Tab **Komfort**): Ein eigener Komfort-Mod ist nicht mehr nötig.

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restauriert alle
2.500 Hintergründe des Spiels, die vorgerenderten Räume, durch die sich die Figur bewegt: viel mehr Details und
ein saubereres Bild, in der Originalauflösung des Spiels. Installation: den Ordner `nativePC` in den Spielordner
kopieren und die Dateien ersetzen.

## Projekt unterstützen

Der Randomizer mischt nur bereits **erfasste** Gegenstände. Jeder kann durch Spielen helfen:

1. Tab **Projekt unterstützen** → **Erfassungsmodus** anhaken (DLL installiert).
2. Ein **neues Spiel** starten.
3. Räume besuchen, ohne etwas aufzuheben; etwa 2 Sekunden in jedem bleiben.
4. Das Protokoll öffnen (Knopf **Protokoll öffnen**) und an ein
   [Issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) anhängen, mit Charakter und Schwierigkeit.

**Tipp: [BhdTool](https://github.com/eleval/BhdTool) spart viel Zeit** (Sprung in jeden Raum; Menü mit **F5**).

## Problem melden

Öffne ein [Issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) und hänge
`randomizer_journal.txt` an (Knopf **Protokoll öffnen**), mit Seed, Optionen, Plattform und dem, was passiert ist.

## Für Entwickler

Siehe die [englische Fassung](README.en.md#for-developers) (Funktionsweise, Inhalt des Repositorys, Bauen).

## Mitwirkende

- **Autor**: **Jojo / Michiyo** (Delage Jordan) — [GitHub-Profil](https://github.com/Michiy0).
- 🏅 **Top-Betatester**: **Nefer** (Quentin B) — Betatest und ein großer Teil der Erfassung der Gegenstände
- **Tests und Erfassung der Gegenstände**: **Nico** (De Oliveira Gomes Nicolas) — „Number One Chris Fan“ 👊
- **Tests und Erfassung der Gegenstände**: **Arver** (Arnaud L.)
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): Raumnamen und -verbindungen, das Türen-Überspringen im Tab *Komfort*, große Hilfe bei der Erfassung. Die Korrektur des Aufzuggeräuschs im Labor stammt aus FluffyQuacks Door-Skip-Mod.
- **[Archipelago](https://archipelago.gg)**: der Multi-Game-Randomizer, der das Spielen in einer Multiworld ermöglicht. **ARCtool** (FluffyQuack) half beim Erkunden der Spielarchive.
- Inspiriert von Community-Randomizern (BioRand, der frühere Randomizer von Benn Powell). Die vorläufigen Schwierigkeitsgrade verwenden die Gegenstandsdaten aus dem Randomizer von Benn Powell.

## Lizenz

GPLv3 — siehe [LICENSE](../LICENSE).
