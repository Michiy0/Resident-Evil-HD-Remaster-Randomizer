# Resident Evil HD Remaster Randomizer (PC / Steam)

[![release](https://img.shields.io/github/v/release/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=release&color=2563eb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) [![License](https://img.shields.io/github/license/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=License&color=0a7bbb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/blob/main/LICENSE) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-0078d6) [![Game](https://img.shields.io/badge/Game-Resident%20Evil%20HD%20Remaster%20%28Steam%29-a01c1c)](https://store.steampowered.com/app/304240/) [![Archipelago](https://img.shields.io/badge/Archipelago-0.6.8%2B-8b5cf6)](https://archipelago.gg) ![Languages](https://img.shields.io/badge/Languages-9-2e8b57) [![Ko-fi](https://img.shields.io/badge/Ko--fi-Unterst%C3%BCtzen-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/jojo_michiy0)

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
- **Komfort**: Türen überspringen, randloses Fenster, 90 / 120 FPS, ausgeblendeter Mauszeiger und die
  Anzeigeeinstellungen des Spiels, alles eingebaut; **Logos und Startvideo überspringen** und **Einleitung zu
  Spielbeginn überspringen** (du startest in wenigen Sekunden spielbereit im Speisesaal); dazu die Knöpfe
  **Spiel starten** und **Zu Steam hinzufügen**.
- **Chris und Jill**: Chris in Sehr leicht, Leicht und Normal, Jill in Sehr leicht, Leicht und Normal, im neuen Spiel und in
  *Noch einmal*; Experte für beide in *Noch einmal* (nur dort bietet das Spiel ihn an).
- **Windows und Steam Deck**: eine Windows-App und eine native Linux-App für das Steam Deck. Dazu eine **Steam-Deck-App** für Controller und Spielmodus, die sich selbst aktualisiert (Archiv `…-steamdeck.tar.gz`).
- **9 Sprachen**: Englisch, Französisch, Deutsch, Italienisch, Japanisch, Spanisch, Portugiesisch, Russisch
  und Chinesisch (standardmäßig die Systemsprache).
- **Gemeinschaftsprojekt**: Jeder Spieler kann mit dem eingebauten Erfassungsmodus helfen, die Gegner des Spiels
  zu erfassen, oder ein Problem melden.
- **Tracker und Sounds**: ein Tracker im Spiel mit Karte, Gegenstandsraster und
  Einstellungsmenü; Musik und Geräusche des Spiels gemischt oder durch eigene ersetzt.
- **Archipelago (Beta)**: Spiele Resident Evil HD Remaster in einer [Archipelago](https://archipelago.gg)-Multiworld
  mit anderen Spielern und anderen Spielen (siehe [Archipelago](#archipelago-beta)).

## Bilder

<p align="center"><img src="../images/avant_apres.gif" alt="Derselbe Raum im Originalspiel und mit dem Randomizer" width="640"><br><sub>Derselbe Raum, erst Originalspiel, dann Randomizer: Der Dolch auf dem Tisch ist jetzt ein grünes Kraut, und das Gewehr an der Wand wurde durch ein Pistolenmagazin ersetzt — sofort sichtbar, ohne etwas aufzuheben</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Seed erstellen: Charakter, Schwierigkeit und die Kachel „Dein Seed“" width="420"><br><sub>Seed erstellen: Charakter, Schwierigkeit und die Kachel „Dein Seed“</sub></td>
<td align="center"><img src="../images/appli_accueil_en.png" alt="Start: das Spiel, die DLL, dann ein Seed" width="420"><br><sub>Start: das Spiel, die DLL, dann ein Seed</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_cles_en.png" alt="Schlüssel und Rätselgegenstände, Listen aufgeklappt" width="420"><br><sub>Schlüssel und Rätselgegenstände, Listen aufgeklappt</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler: die vollständige Liste der Änderungen, farbig nach Art des Gegenstands" width="420"><br><sub>Spoiler: die vollständige Liste der Änderungen, farbig nach Art des Gegenstands</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_chaos_en.png" alt="Chaos: die gefährlichen Optionen mit ihren Risiken, dann der Spaß" width="420"><br><sub>Chaos: die gefährlichen Optionen mit ihren Risiken, dann der Spaß</sub></td>
<td align="center"><img src="../images/appli_indices_en.png" alt="Hinweise: einer nach dem anderen" width="420"><br><sub>Hinweise: einer nach dem anderen</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Komfort: Anzeigeeinstellungen, Türen überspringen, ausgeblendeter Mauszeiger" width="420"><br><sub>Komfort: Anzeigeeinstellungen, Türen überspringen, ausgeblendeter Mauszeiger</sub></td>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: die drei Schritte (Datei erstellen, dem Host schicken, der Partie beitreten)" width="420"><br><sub>Archipelago: die drei Schritte (Datei erstellen, dem Host schicken, der Partie beitreten)</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_portes_en.png" alt="Zufällige Türen: drei Stufen, jede Option erklärt" width="420"><br><sub>Zufällige Türen: drei Stufen, jede Option erklärt</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, Im Spiel: wie die Kiste aus der Ferne funktioniert, und ihre Tasten" width="420"><br><sub>Archipelago, Im Spiel: wie die Kiste aus der Ferne funktioniert, und ihre Tasten</sub></td>
</tr>
</table>

## Stand

| Unterstützt | Demnächst |
|---|---|
| **Chris, Sehr leicht, Leicht und Normal** (ganzes Spiel erfasst, Labor inklusive; Sehr leicht von Arver, Normal von Nefer); **Chris, Experte** (nur *Noch einmal*, ganzes Spiel von Nico erfasst); **Jill, Sehr leicht und Normal** (ganzes Spiel von Nefer erfasst; Schlüssellogik angepasst: Dietrich, Feuerzeug, Granatwerfer; Option leere V-JOLT-Flaschen, zufällig oder immer vor Pflanze 42); **Jill, Leicht** (ganzes Spiel von Arver erfasst); **Jill, Experte** (nur *Noch einmal*, ganzes Spiel von Nico erfasst). Neues Spiel und *Noch einmal* | — |
| Etwa 260 Fundorte je Schwierigkeit: Munition (Pistole, Gewehr, Magnum), grüne, rote und blaue Kräuter, Farbbänder, Dolche, Blendgranaten, Selbstverteidigungspistole, Erste-Hilfe-Sprays und -Kästen | — |
| Optionen **Zufällige Schlüssel** und **Zufällige Rätselgegenstände**, **mit Logik**: Das Spiel bleibt immer schaffbar (ein Schlüssel landet nie hinter der Tür, die er öffnet). Jeder Gegenstand lässt sich an- oder abwählen, die 3 MO-Disks einzeln. Villa, Hof, Wohnheim und Labor, Rätsel inklusive | Bienenpräparat und Köder ohne Haken (das Aquariumrätsel blockiert, wenn sie verschoben werden) |
| **Gegenstände am Boden sichtbar**: Der neue Gegenstand erscheint im Raum und in der Vorschau, auch fallengelassene oder enthüllte Gegenstände (Hundehalsband, Grabsymbole), untersuchte Gegenstände (Emblem am Kamin, Angelhaken) und in kurzen Szenen erhaltene; Option **Zufällige Kiste am Start** (auch in *Noch einmal*); Option **Schrankschlüssel von Anfang an** | — |
| Option **Zufällige Waffen**, mit Auswahl der Waffen (Pistole, Gewehr, Kampfgewehr, Magnum; Granatwerfer mit Jill) und Option **Garantierte Startwaffe** (zu Spielbeginn ins Inventar, mit Munition; mit Jill ersetzt sie die Startpistole); Option **Zufälliges Startmesser** (du kannst ohne Waffe beginnen!); echte Bodenmodelle für das Messer (mit Jill ihr eigenes), Samurai Edge und Raketenwerfer mit unendlicher Munition | — |
| **Zufällige Gegner** (Alpha, Windows, Linux und Steam Deck): In etwa zwanzig Räumen werden die gewöhnlichen Gegner ersetzt. Auswahl der Familien, ein Häufigkeitsregler pro Gegner, Anzahl der Tyrants und Lisa Trevors; Bosse und Gegner aus Szenen bleiben an ihrem Platz. Die Gegnerdateien werden mit einem Klick aus deinem eigenen Spiel extrahiert. Auch in Archipelago (Alpha): Jeder Spieler mit dieser Option extrahiert die Dateien auf seinem eigenen Computer | |
| **Zufällige Türen** (Alpha, Windows, Linux und Steam Deck): Jede Tür führt in einen anderen Raum, im ganzen Spiel, und eine Tür führt immer dorthin zurück, woher man kam. Drei Stufen (Leicht, Normal, Schwer) und Optionen: **zufällige Schlösser**, **zufälliger Startraum**, **Tür zum Kostümraum**, **Kiste am Anfang überall öffnen** (bis zur ersten echten Kiste), **Tastenfeld des Medizinraums bereits offen** und mit Chris **Rebecca ohne Countdown retten**. Die Logik hält das Spiel schaffbar; rechnerisch geprüft, im Spiel noch nicht durchgespielt | Archipelago |
| **Gegenstände entfernen**: Heilung, Munition, Farbbänder oder Verteidigungsgegenstände lassen sich entfernen, andere gewöhnliche Gegenstände nehmen ihren Platz ein. **Überall Selbstverteidigungspistolen** (Chaos): Die gewählten Arten werden zu Pistolen mit nur einer Kugel. Beides geht auch in Archipelago | — |
| **Feldflasche**: zufällige Feldflasche (immer auffindbar) und schon gefüllte Feldflasche (2 Ladungen) | — |
| Tab **Chaos**, in zwei Teilen. **Spaß**: **Bonuswaffen** (Samurai Edge und Raketenwerfer mit unendlicher Munition, jeweils anstelle eines zufälligen Gegenstands). **Gefährlich**: **schon volle Treibstoffkapsel** (sie explodiert, wenn du rennst, getroffen wirst oder schießt!), wichtige Gegenstände im Gewächshaus, **Signalraketen überall**, **goldenes Emblem gemischt**, **Flammenwerfer gemischt** (Chris: vor dem Aufheben des Gegenstands im Felsgang mitnehmen, die Tür schließt sich hinter dir), **Selbstverteidigungspistole zu Beginn möglich** (mit der garantierten Startwaffe zählt die Selbstverteidigungspistole mit nur einer Kugel als Startwaffe: Sie kann wie jede Waffe gezogen werden, landet aber nie an der Stelle des Messers; wird sie nicht gezogen, kann sie überall sonst sein, auch in der Startkiste), **nur das Ende garantiert** und **ohne Logik** (reines Chaos, das Spiel ist fast immer blockiert); **ein sehr gefährlicher Zombie (Forest)** (der Bonus-Zombie voller Granaten: auf ihn schießen = sofort Game Over; sonst entfernt, auch wenn der Bonus freigeschaltet ist) | — |
| Tab **Hinweise**: wo jeder wichtige Gegenstand ist (Bereich, dann genauer Raum) und ob ein Raum etwas verbirgt, jeder Hinweis bis zum Klick verborgen, mit Suchleiste. **Spoiler** mit Farbcode nach Art des Gegenstands (Schlüssel, Rätselgegenstände, Waffen, Heilung, Munition, Farbbänder, Verteidigungsgegenstände), Munition der Waffen ausgeschrieben und Startinventar | — |
| Tab **Komfort**: **Türen überspringen** (keine Türanimationen mehr), **randloses Fenster**, **90 / 120 FPS** (randlos oder im Fenster), **ausgeblendeter Mauszeiger** und die Anzeigeeinstellungen des Spiels (Auflösung, Bildwiederholrate, vertikale Synchronisation); Knöpfe **Spiel starten** und **Zu Steam hinzufügen** (Nicht-Steam-Verknüpfung mit eigenen Bildern und, auf dem Steam Deck, eigener Steuerung: rechtes Trackpad = Maus, linkes Trackpad = Scrollen); **Logos und Startvideo überspringen** (direkt zum Titelbildschirm), **Einleitung zu Spielbeginn überspringen** (Chris und Jill: kein Ankunftsvideo, keine Szenen in der Eingangshalle, keine Barry-Szene; Start spielbereit im Speisesaal) | — |
| **Sounds und Musik**: Musik, Umgebungsgeräusche und Soundeffekte des Spiels gemischt oder durch eigene Dateien ersetzt; Soundpakete zum Teilen | — |
| **Oberfläche im Spiel**: Tracker auf der Spielkarte, Raster der wichtigen Gegenstände, Raumplan, Meldungen und Einstellungsmenü | — |
| Windows und **Steam Deck** (im Spiel unter Proton getestet, auch SD-Karte); Linux | — |
| **[Archipelago](#archipelago-beta)** (Beta): Chris (Sehr leicht, Leicht, Normal, Experte in *Noch einmal*) und Jill (Sehr leicht, Leicht, Normal, Experte in *Noch einmal*); die Welt wird aus der App installiert, die `.yaml` hat ein eigenes Optionsfenster, der Client startet mit dem Spiel; Gegenstände anderer Spieler zeigen das Archipelago-Logo und ihren echten Namen, erhaltene Gegenstände landen in einer Kiste aus der Ferne; **DeathLink** | Durch Szenen erhaltene Gegenstände (wie Barrys Granatwerfer) |

**Benötigte Spielversion**: die aktuelle Steam-`bhd.exe` (9.640.360 Bytes). Die App prüft das; bei jeder
anderen Version bleibt der Randomizer inaktiv und das Spiel unverändert.

## Was noch zu tun ist

Der Randomizer ist schon spielbar, aber vieles ist noch geplant, ungefähr in dieser Reihenfolge:

1. **[Archipelago](#archipelago-beta)** (Beta): die durch Szenen erhaltenen Gegenstände.
2. **Der Flammenwerfer** (nur Chris): die Option im Tab *Chaos* im Spiel testen.
3. **Zufällige Gegner** (Alpha): die Erfassung der Gegner abschließen, dann Archipelago.
4. **Zufällige Türen** (Alpha): ganze Spiele damit beenden, dann Archipelago.

## Archipelago (Beta)

[Archipelago](https://archipelago.gg) ist ein Multi-Game-Randomizer: Die Gegenstände deines Spiels können in den
Spielen anderer Spieler landen (und umgekehrt), jeder in seinem eigenen Spiel, gleichzeitig.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Meldungen im Spiel: erhaltene und gesendete Gegenstände mit den Gegenstandssymbolen des Spiels" width="720"><br><sub>Gegenstände von anderen Spielern und Gegenstände, die du ihnen schickst, erscheinen oben links mit dem Symbol des Gegenstands aus dem Spiel — ohne während des Spielens in die App schauen zu müssen</sub></p>

**Was du brauchst**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 oder neuer und die
Randomizer-App.

### Einrichtung

Der Tab *Archipelago* der App zeigt drei Schritte, die nach Erledigung grün abgehakt werden:

1. **Erstelle deine Spielerdatei**: Klicke auf **Meine .yaml-Datei erstellen**. Ein Fenster zeigt alles, was in die Datei kommt: Spielername, Figur,
   Schwierigkeit und die Optionen, die es in Archipelago gibt. Ein Schnellstart (Einstieg, Klassisch, Chaos) oder **Meine Solo-Optionen
   übernehmen** füllt sie aus. Diese Auswahl ist vom Solomodus getrennt und bleibt gespeichert. Klicke auf **Meine .yaml erstellen**.
2. **Schicke sie dem Host**: **Meine Datei zeigen** öffnet ihren Ordner. Bist du selbst der Host, klicke auf **Ich bin der Host**: Die Schaltfläche
   dort installiert die Welt (`re_hd_remaster.apworld`) in Archipelago, mit Anleitung zum Erstellen der Partie. Von Hand: Die Datei liegt auf der
   Release-Seite und gehört in den Ordner `custom_worlds` von Archipelago.
3. **Tritt der Partie bei**: Gib den Server (Adresse:Port) und gegebenenfalls das Passwort ein (dein Name steht schon da) und klicke auf
   **Aktivieren**. Der Client startet dann von selbst **mit dem Spiel**: kein Fenster, das offen bleiben muss. Unter Linux / Steam Deck gibt der
   Tab eine Startoption zum Kopieren in Steam (noch nicht getestet).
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
- **Tasten der Kiste aus der Ferne**: änderbar im Tab *Archipelago* der App, Unter-Tab *Tasten im Spiel* (gilt ab dem nächsten Spielstart).
- **Verteidigungsgegenstände** (Dolch, Blendgranate, Jills Lithiumbatterie) kommen direkt ins **taktische
  Arsenal**, wie beim Aufheben.
- **Ziel**: Wenn du das Ende erreichst, weiß der Server, dass dein Spiel abgeschlossen ist.
- **Schlüssel und Rätselgegenstände**: gleiche Logik wie im Solomodus, das Spiel bleibt immer schaffbar.
- Erhaltene **Munition und Farbbänder** kommen in das Kistenfach, das sie schon enthält (bis 255 pro Fach, wie im Spiel), statt viele kleine Stapel zu bilden.
- **Serveradresse geändert?** Öffne das Menü im Spiel (**F1** oder **LB + RB + Start**), Seite *Archipelago*: trennen, Adresse, Name oder Passwort ändern und neu verbinden, mit Tastatur oder Controller. Du kannst dich dort auch verbinden, ohne Archipelago in der App aktiviert zu haben (neu, noch nicht im Spiel getestet).
- **DeathLink** (Kästchen im Tab *Archipelago* der App): Stirbst du, sterben die anderen Spieler; stirbt einer von ihnen, stirbt deine Figur, sobald du die Kontrolle hast (nie während einer Tür oder Szene). Todesmeldungen erscheinen in Rot.

### Grenzen der Beta

- **Chris**: Sehr leicht, Leicht, Normal und Experte (*Noch einmal*); **Jill**: Sehr leicht, Leicht, Normal und Experte
  (*Noch einmal*).
- Die Option **Ohne Logik** gehört nicht zu Archipelago.

## Installation

### Welche Datei herunterladen?

Alles steht auf der Seite **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)**. Wähle eine Datei:

| | Vollständige App | Vereinfachte App |
|---|---|---|
| **Windows** | `ResidentEvilHDRemasterRandomizer-v…-windows.zip` | `ResidentEvilHDRemasterRandomizer-v…-windows-simple.zip` |
| **Linux** | `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` | `ResidentEvilHDRemasterRandomizer-v…-linux-simple.tar.gz` |
| **Steam Deck** (Alpha) | — | `ResidentEvilHDRemasterRandomizer-v…-steamdeck.tar.gz` |

⚠️ Die Steam-Deck-App ist in der **ALPHA**: Ihre Neuerungen wurden noch nicht auf einem echten Steam Deck getestet.

Der Randomizer ist in beiden genau gleich. Die vollständige App hat zusätzlich saisonale Designs, Hintergrundmusik und Animationen; die vereinfachte nicht. Jede aktualisiert sich mit ihren eigenen Dateien. Die Steam-Deck-App gibt es nur in einer Version: ohne Designs, Musik und Animationen. `re_hd_remaster.apworld` brauchst du nur, um die Archipelago-Welt von Hand zu installieren.

### Windows

1. Lade `ResidentEvilHDRemasterRandomizer-v…-windows.zip` von den
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** herunter und entpacke es irgendwo.
2. Starte `Resident Evil HD Remaster Randomizer.exe`. Der Spielordner wird automatisch gefunden (sonst: **Durchsuchen…**).
3. Seite **Start**: Klicke einmal auf **DLL installieren**. Die Seite **Seed erstellen** wird freigeschaltet.
4. Wähle deine Optionen und klicke auf **Seed erstellen** (lass „Seed im Spiel installieren“ angehakt).
5. Starte das Spiel über Steam mit dem **in der App gewählten Charakter und Schwierigkeitsgrad** (standardmäßig
   Chris, Leicht). Für Leicht wähle bei der Frage nach deinem Spielstil die 2. Antwort, **„II. Gamer“** (Normal: **„I. Old school“**). Aus einem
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
3. Seite **Start**: **DLL installieren**, dann die Startoption **Kopieren** und einmal in Steam einfügen
   (*Eigenschaften des Spiels → Startoptionen*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Wenn du **BhdTool** (oder einen anderen Mod in `dinput8.dll`) nutzt, hake *Auch dinput8.dll laden* an.
4. **Seed erstellen**, dann das Spiel starten.

Optional: Führe `sh install.sh` im entpackten Ordner aus, um die App ins Anwendungsmenü aufzunehmen (ohne `sudo`; `uninstall.sh` entfernt sie).

Um die App im **Spielmodus** zu nutzen, klicke unten in der App auf **Zu Steam hinzufügen** (Steam geschlossen):
Sie wird als Nicht-Steam-Spiel hinzugefügt, mit eigenen Bildern und eigener Steuerung (die Tasten bedienen die
App, rechtes Trackpad = Maus, linkes Trackpad = Scrollen). Der Knopf **Beenden** oben rechts schließt sie sauber.

**Zurück zum Originalspiel**: in der App **DLL deinstallieren** (auf dem Steam Deck auch die Startoption
entfernen).

## Benutzung

Die App hat links eine **Seitenleiste** mit acht Seiten. Unten in der Leiste: **Zu Steam hinzufügen**, die
Updates (Kanal **Stabil** oder **Test**) und die Sprache („Automatisch“ = Systemsprache, sonst Englisch). Der Knopf ☰
verkleinert die Leiste auf ihre Symbole. Oben auf jeder Seite: der Zustand des Spiels (Randomizer installiert, Seed
installiert) und der Knopf **Spiel starten**.

- **Start** — drei Schritte, jeder mit einem ✓, sobald er erledigt ist: der **Spielordner**, die **Randomizer-DLL**
  (installieren, aktualisieren, deinstallieren; unter Linux / Steam Deck die Startoption zum Kopieren in Steam) und
  der **installierte Seed**.
- **Seed erstellen** — freigeschaltet, sobald die DLL installiert ist. Oben eine Reihe von Tabs: *Charakter und
  Schwierigkeit*, *Waffe/Objekt/Kiste*, *Schlüssel und Rätselgegenstände*, *Chaos*, *Gegner* und *Türen*. Jede Option ist eine Zeile mit Schalter und Erklärung, gefärbt nach Risiko
  (grau: Info, bernstein: Vorsicht, rot: kann das Spiel unschaffbar machen); Listen (Waffen, Schlüssel,
  Rätselgegenstände…) klappen unter ihrer Option auf. Chris und Jill sind zwei große Karten. Unten bleibt die Kachel **Dein Seed** sichtbar: Charakter und Schwierigkeit,
  Zahl der aktiven Optionen, **Voreinstellungen** (Entdeckung, Klassisch, Chaos oder deine eigenen, unter einem
  Namen gespeichert), die Seed-Nummer (der Würfel wählt eine zufällig) und **Seed erstellen** — gleiche Nummer +
  gleiche Optionen = gleiches Ergebnis. Lass *Seed im Spiel installieren* angehakt, um ihn direkt zu installieren
  (Spiel geschlossen).
- **Mein Seed** — **Hinweise** (wo jeder wichtige Gegenstand ist, Bereich und dann genauer Raum, und was jeder
  Raum versteckt; jeder Hinweis bleibt bis zum Klick verborgen), dann drei Spoiler-Ansichten, jede hinter einem
  Schleier, bis du auf *Spoiler anzeigen* klickst: **Gegenstände** (Startinventar, dann alle Änderungen, nach
  Gegenstandsart gefärbt, mit Suche und Sortierung), **Gegner** und **Räume und Türen** (wohin jede Tür führt, welchen
  Schlüssel sie braucht, und eine **Wegsuche** zwischen zwei Räumen).
- **Komfort** — die Anzeigeeinstellungen des Spiels (Auflösung, Bildwiederholrate, Vollbild / Fenster / randlos,
  30 / 60 / 90 / 120 FPS, vertikale Synchronisation), Türen überspringen und versteckter Mauszeiger. Gilt ab dem
  nächsten Spielstart.
- **Sounds & Musik** — unabhängig von den Seeds; nichts ändert sich, bis du deine Auswahl installierst. Mischt Musik, Umgebungsklänge und Geräusche des Spiels (Gegner,
  Waffen, Türen und Umgebung) oder ersetzt sie durch deine eigenen Dateien (MP3, OGG, WAV, FLAC), zufällig oder einzeln mit *Ich wähle*.
  Ein Knopf stellt die Originale wieder her. Deine Dateien und ihre Plätze lassen sich als **Sound-Paket** teilen; es enthält keine Sounds des Spiels.
- **Archipelago** (Beta) — vier Unterseiten: *Schritte* (deine `.yaml`, der Host, Beitritt), *Tasten im Spiel* (die Kiste aus der Ferne), *Hilfe* und *Protokoll* (siehe [Archipelago](#archipelago-beta)).
- **Projekt unterstützen** — Erfassungsmodus (siehe unten).
- **Mitwirkende** — Autor, Tester, Danksagungen.

Meldungen (Seed erstellt, DLL installiert…) erscheinen in einem Band unten im Fenster, das von selbst verschwindet.
Die App schreibt nichts in den Spielordner, solange das Spiel läuft.

**Controller**: Die App wird nicht mehr mit dem Controller bedient (Maus und Tastatur). Eine eigene App für das
Steam Deck ist verfügbar (Archiv `…-steamdeck.tar.gz`).

### Oberfläche im Spiel und Tracker

Standardmäßig an und sehr empfohlen, vor allem mit Archipelago (Tab **Komfort** zum Ausschalten: Dann wird nichts mehr angezeigt, auch keine
Archipelago-Meldungen). **F1** oder **LB + RB + Start** am Controller öffnet ein Einstellungsmenü über dem Spiel. Das Spiel pausiert dabei nicht. Die Tasten **F1** und **T** lassen sich ändern: in diesem Menü oder auf der Seite „Komfort“.

Im selben Menü kannst du auch **überall ohne Farbband speichern** (*Allgemein*), geänderte Musik und Geräusche aus- und wieder einschalten und die Farben des Trackers wählen: Weiß für erreichbar, Gelb für riskant, Rot für noch nicht erreichbar (neu, noch nicht im Spiel getestet).

- **Tracker** auf der Karte des Spiels, in bereits besuchten Räumen (außer Dokumenten und Karten): aus, nur Punkte (Standard), Punkte mit Wichtigkeit,
  oder Symbol des Items mit Namensliste (mit Archipelago auch die Items der anderen Spieler). Die Taste **T** blendet ihn aus oder ein.
- **Während des Spiels**: ein leicht transparentes Raster mit Schlüsseln, Rätsel-Items und Waffen (farbig: schon erhalten; dunkel: noch nicht), darunter ein
  kleiner Plan des aktuellen Raums mit dir und den übrigen Items. Alles einstellbar (Raster und Raumplan auch einzeln frei platzierbar, danach gesperrt) und einzeln abschaltbar; **T** blendet beides aus oder ein.
- **Meldungen**: welche, ganzer Satz oder kurz, Ort, Symbole, Dauer, Größe, Position.
- **Raumname** oben rechts (standardmäßig aus).

Die Idee ist von [PopTracker](https://github.com/black-sliver/PopTracker) und der [annotierten Karte (Mod)](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/270) inspiriert.
Weder Code noch Bilder oder Daten wurden übernommen: Alles wurde für dieses Projekt geschrieben.

### Kompatibilität

- **BhdTool**: kompatibel (es nutzt `dinput8.dll`, der Randomizer `xinput1_4.dll`).
- **Ein anderer Mod, der eine `xinput1_4.dll` installiert**: nicht kompatibel. Die App erkennt ihn und rührt ihn nie an.

## Empfohlene Mods

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restauriert alle
2.500 Hintergründe des Spiels, die vorgerenderten Räume, durch die sich die Figur bewegt: viel mehr Details und
ein saubereres Bild, in der Originalauflösung des Spiels. Installation: den Ordner `nativePC` in den Spielordner
kopieren und die Dateien ersetzen.

## Projekt unterstützen

Die Gegenstände sind jetzt in allen Schwierigkeitsgraden erfasst; in einigen fehlen noch die **Gegner** (zufällige
Gegner sind dort vorläufig). Jeder kann durch Spielen helfen:

1. Aktualisiere die DLL und entferne den installierten Seed (Seite **Start**), dann **Erfassungsmodus** anhaken (Seite
   **Projekt unterstützen**). Gegenstände, Gegner und Türen werden gleichzeitig erfasst.
2. Starte ein NEUES Spiel: In einem laufenden Spiel würden aufgehobene Gegenstände und getötete Gegner fehlen.
3. Gehe durch alle Räume. Warte beim Betreten etwa 2 Sekunden, bevor du etwas aufhebst oder schießt, und spiele
   dann normal.
4. Kehre später in bereits gesehene Räume zurück: Die Gegner ändern sich im Lauf der Geschichte (zum Beispiel
   kommen die Hunter nach Pflanze 42).
5. Das Protokoll öffnen (Knopf **Protokoll öffnen**) und an ein
   [Issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) anhängen, mit Charakter und Schwierigkeit.

**Tipp: [BhdTool](https://github.com/eleval/BhdTool) spart viel Zeit** (Sprung in jeden Raum; Menü mit **F5**).

## Problem melden

Öffne ein [Issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) und hänge
`randomizer_journal.txt` an (Knopf **Protokoll öffnen**), mit Seed, Optionen, Plattform und dem, was passiert ist.

## Für Entwickler

Siehe die [englische Fassung](README.en.md#for-developers) (Funktionsweise, Inhalt des Repositorys, Bauen).

## Mitwirkende

- **Autor**: **Jojo / Michiyo** (Delage Jordan) — [GitHub-Profil](https://github.com/Michiy0).
- 🏅 **Top-Betatester**: **Nefer** (Quentin B) — „FAIBLE“ · Betatest und ein großer Teil der Erfassung der Gegenstände · vollständige Erfassung von Jill auf Sehr leicht und Normal sowie Chris auf Normal · Hilfe bei der Erfassung der Gegner · viele Ideen für Funktionen und Ratschläge zum Design der App
- 🏅 **Top-Betatester**: **Nico** (De Oliveira Gomes Nicolas) — „Number One Chris Fan“ 👊 · vollständige Erfassung von Chris und Jill auf Experte · Hilfe bei der Erfassung der Gegner · viele Ideen für Funktionen und Ratschläge zum Design der App · Idee: Chris schießt mit dem Raketenwerfer auf den Weihnachtsschlitten
- **Tests und Erfassung der Gegenstände**: **Arver** (Arnaud L.) — „J'ai pas la Ref“ - StanX25 · vollständige Erfassung von Chris auf Sehr leicht und Jill auf Leicht
- **Logo**: **Bana Tarbiflette** · Idee für den Tänzer des Halloween-Designs · Fehlersuche bei Archipelago
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): Raumnamen und -verbindungen, das Türen-Überspringen im Tab *Komfort*, große Hilfe bei der Erfassung. Die Korrektur des Aufzuggeräuschs im Labor stammt aus FluffyQuacks Door-Skip-Mod.
- **[Archipelago](https://archipelago.gg)**: der Multi-Game-Randomizer, der das Spielen in einer Multiworld ermöglicht. **ARCtool** (FluffyQuack) half beim Erkunden der Spielarchive.
- Inspiriert von Community-Randomizern (BioRand, der frühere Randomizer von Benn Powell). Die Gegenstandsdaten von Benn Powell wurden mit unseren Erfassungen verglichen. Danke an ihn: Schau dir sein Spiel [DeadOS](https://store.steampowered.com/app/1590850/DeadOS/) auf Steam an.

## Lizenz

GPLv3 — siehe [LICENSE](../LICENSE).

Du darfst dieses Projekt frei nutzen, ändern und teilen. Im Gegenzug muss jede Kopie oder geänderte Version die Autorenangabe (**Jojo / Michiyo** und Mitwirkende) und einen Link zu dieser Seite behalten: siehe [NOTICE](../NOTICE).
