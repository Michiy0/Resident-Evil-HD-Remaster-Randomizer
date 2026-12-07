# Resident Evil HD Remaster Randomizer (PC / Steam)

[English](README.en.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · **Italiano** · [Português](README.pt.md) · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

> ⚠️ **Questa traduzione non è ancora stata verificata da un madrelingua.** La versione inglese
> ([README.en.md](README.en.md)) è il riferimento e può essere più aggiornata. Se trovi un errore, segnalalo in un
> [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues).

**[⬇ Scarica l'ultima versione](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)** ·
[Segnala un problema](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

Il randomizer **sposta gli oggetti del gioco**: munizioni, erbe, nastri inchiostratori… non sono più dove te
li aspetti, e ogni nuova partita è diversa. Il nuovo oggetto appare direttamente a terra e nell'anteprima
prima di raccoglierlo.

Ogni mescolata ha un numero, il **seed**. Lo stesso seed dà sempre esattamente la stessa mescolata: condividi
il numero e un amico potrà giocare la stessa partita, ognuno sul proprio PC o Steam Deck, per confrontare
tempi o strategie.

> **Progetto amatoriale** non ufficiale, non affiliato a Capcom. Nessun file del gioco è incluso: ti serve
> [Resident Evil HD Remaster su Steam](https://store.steampowered.com/app/304240/).

## In breve

- **Gli oggetti cambiano posto**: munizioni, erbe, nastri, pugnali… e, se vuoi, anche **le chiavi e gli oggetti
  degli enigmi**, con una logica che rende la partita sempre completabile.
- **Un'app semplice**: installa il randomizer, scegli le opzioni, genera un seed ed è fatta. Un clic riporta
  il gioco originale.
- **Nient'altro da installare**: una piccola DLL si carica con il gioco e fa il lavoro. Nessun file del gioco
  viene modificato.
- **Qualità della vita**: salto delle porte, finestra senza bordi, 120 FPS, cursore del mouse nascosto e le
  impostazioni dello schermo del gioco, integrati; in più i pulsanti **Avvia il gioco** e **Aggiungi a Steam**
  (con le sue immagini Steam).
- **Windows e Steam Deck**: un'app per Windows e un'app Linux nativa per Steam Deck.
- **9 lingue**: inglese, francese, tedesco, italiano, giapponese, spagnolo, portoghese, russo e cinese (per
  impostazione predefinita, la lingua del sistema).
- **Progetto della community**: ogni giocatore può aiutare a rilevare gli oggetti del gioco con la modalità
  rilevamento integrata.
- **Supporto ad Archipelago in preparazione**: vedi [Archipelago](#archipelago-in-arrivo).

## Immagini

<p align="center"><img src="../images/avant_apres.gif" alt="La stessa stanza nel gioco originale e con il randomizer" width="640"><br><sub>La stessa stanza, gioco originale e poi randomizer: il pugnale sul tavolo ora è un'erba verde, e il fucile appeso al muro è sostituito da un caricatore della pistola — visibile subito, senza raccogliere nulla</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Genera un seed" width="420"><br><sub>Genera un seed: chiavi e oggetti degli enigmi</sub></td>
<td align="center"><img src="../images/appli_installation_en.png" alt="Installazione" width="420"><br><sub>Installazione: la DLL in un clic</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_difficulte_en.png" alt="Personaggio e difficoltà: quale risposta scegliere nel gioco" width="420"><br><sub>Personaggio e difficoltà: quale risposta scegliere nel gioco</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler" width="420"><br><sub>Spoiler: l'elenco completo delle modifiche</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_options_en.png" alt="Per i pazzi: solo il finale garantito, senza logica, serra, razzi di segnalazione, emblema dorato" width="420"><br><sub>Per i pazzi: solo il finale garantito, senza logica, serra, razzi di segnalazione, emblema dorato</sub></td>
<td align="center"><img src="../images/appli_armes_en.png" alt="Armi: armi casuali, arma e coltello iniziali, borraccia" width="420"><br><sub>Armi: armi casuali, arma e coltello iniziali, borraccia</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_indices_en.png" alt="Indizi: uno alla volta" width="420"><br><sub>Indizi: uno alla volta</sub></td>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Qualità della vita: impostazioni dello schermo, salto delle porte, cursore nascosto" width="420"><br><sub>Qualità della vita: impostazioni dello schermo, salto delle porte, cursore nascosto</sub></td>
</tr>
</table>

## Stato

| Disponibile | In arrivo |
|---|---|
| Chris, difficoltà Facile (tutto il gioco rilevato, laboratorio compreso); **Chris, Normale e Difficile: provvisorie** (il nostro rilevamento in Facile più i dati di Benn Powell, verificati con brevi rilevamenti; chiavi e oggetti importanti vanno solo in posizioni sicure); **Jill, Molto facile** (tutto il gioco rilevato da Nefer, nuova partita e *Ancora una volta*; logica delle chiavi adattata; da provare in gioco) | Altre difficoltà |
| 164 posizioni: munizioni (pistola, fucile e magnum), erbe verdi, rosse e blu, nastri, pugnali, granate accecanti, pistola di autodifesa, spray e kit di pronto soccorso | — |
| Opzioni **Chiavi casuali** e **Oggetti degli enigmi casuali**, **con logica**: la partita resta sempre completabile (una chiave non finisce mai dietro la porta che apre). Ogni oggetto si può spuntare o togliere; i 3 dischi MO uno per uno. Villa, cortile, residenza e laboratorio, enigmi compresi | Il campione d'ape e l'esca senza amo (l'enigma dell'acquario si blocca se vengono spostati) |
| **Oggetti visibili a terra**: il nuovo oggetto appare nella stanza e nell'anteprima, anche gli oggetti lasciati cadere o rivelati durante la partita (collare del cane, stemmi della tomba), quelli ottenuti esaminando qualcosa (emblema del camino, amo) e quelli presi durante una breve scena; opzione **Baule iniziale casuale** | — |
| Opzione **Armi casuali** (pistola, fucile, fucile d'assalto, magnum) e **Arma garantita all'inizio** (nell'inventario all'avvio, con le munizioni); opzione **Coltello iniziale casuale** (puoi iniziare senza armi!); veri modelli a terra per il coltello, la Samurai Edge e il lanciarazzi illimitati | Altre armi (lanciagranate, lanciafiamme), nemici casuali, porte casuali |
| **Borraccia**: borraccia casuale (sempre trovabile) e borraccia già piena (2 cariche) | — |
| **Jill**: bottiglie vuote del V-JOLT (casuali o sempre prima della Pianta 42), accendino, lanciagranate e granate, batterie dello storditore, modello a terra del suo coltello; l'arma garantita sostituisce la sua pistola | — |
| Sezione **Divertimento**: **armi bonus** (Samurai Edge e lanciarazzi con munizioni illimitate) e **capsula di carburante già piena** (esplode se corri, vieni colpito o spari!). **Per i pazzi**: oggetti importanti nella serra, **razzi di segnalazione ovunque**, **solo il finale garantito** e **senza logica** (caos puro) | — |
| Scheda **Indizi**: dove si trova ogni oggetto importante (zona, poi stanza esatta) e se ogni stanza nasconde qualcosa, ogni indizio nascosto fino al clic, con barra di ricerca | — |
| Scheda **Qualità della vita**: **salto delle porte** (niente animazione di apertura), **finestra senza bordi**, **120 FPS** (senza bordi o in finestra), **cursore del mouse nascosto** e le impostazioni dello schermo del gioco (risoluzione, frequenza dello schermo, sincronizzazione verticale); pulsanti **Avvia il gioco** e **Aggiungi a Steam** (collegamento non Steam con le sue immagini, comodo su Steam Deck) | — |
| Windows e **Steam Deck** (testato in gioco con Proton, anche su scheda SD); Linux | **[Archipelago](#archipelago-in-arrivo)** |

**Versione del gioco richiesta**: il `bhd.exe` attuale di Steam (9.640.360 byte). L'app lo controlla; con
qualsiasi altra versione il randomizer resta inattivo e il gioco non viene toccato.

## Cosa resta da fare

Il randomizer è già giocabile, ma c'è ancora molto in programma, più o meno in quest'ordine:

1. **Jill**: provare in gioco (logica delle chiavi, modello a terra del coltello, bottiglie del V-JOLT).
2. **Altre difficoltà**: Chris Normale e Difficile sono già giocabili (provvisorie); poi Jill in Normale e Difficile
   (dai dati di Benn Powell, verificati in gioco), quindi Chris Molto facile e Jill Facile, ancora da rilevare.
3. **Il lanciafiamme** (solo Chris).
4. **Nemici casuali**.
5. **Porte casuali**: ogni porta porta in un'altra stanza.
6. **Archipelago**: multimondo con altri giochi. Gli oggetti ricevuti dagli altri giocatori saranno mostrati **nel gioco**.

## Archipelago (in arrivo)

<p align="center"><img src="../images/messages_archipelago.gif" alt="Messaggi nel gioco: oggetti ricevuti e inviati agli altri giocatori, con le icone degli oggetti del gioco" width="720"><br><sub>Funziona già nel gioco (demo con messaggi di esempio): gli oggetti ricevuti dagli altri giocatori e quelli che invii appaiono in alto a sinistra, con l'icona dell'oggetto del gioco — senza dover guardare l'app mentre giochi</sub></p>

[Archipelago](https://archipelago.gg) è un randomizer multi-gioco: gli oggetti della tua partita possono finire
nei giochi di altri giocatori (e viceversa), ognuno nel proprio gioco, contemporaneamente. Il supporto per
Resident Evil HD Remaster è in preparazione: la scheda *Archipelago* dell'app mostra già il modulo di
connessione (disattivato) e cosa resta da fare. Le chiavi con logica sono pronte dalla v0.9.8.

## Avanzamento dei rilevamenti

Percentuale di stanze rilevate in una **nuova partita**, per personaggio e difficoltà (vedi
[Aiuta il progetto](#aiuta-il-progetto)). Dettagli nella [versione inglese](README.en.md#survey-progress).

<img src="../images/progression_en.svg" alt="Avanzamento dei rilevamenti" width="800">

## Installazione

### Windows

1. Scarica `ResidentEvilHDRemasterRandomizer-v…-windows.zip` dalle
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)** ed estrailo dove vuoi.
2. Avvia `Resident Evil HD Remaster Randomizer.exe`. La cartella del gioco viene trovata da sola (altrimenti: **Sfoglia…**).
3. Scheda **Installazione**: clicca su **Installa la DLL** (una volta). Si sblocca la scheda **Genera un seed**.
4. Scegli le opzioni e clicca su **Genera il seed** (lascia spuntata «Installa il seed nel gioco»).
5. Avvia il gioco da Steam: **nuova partita, Chris, Facile**: alla domanda sul tuo stile di gioco scegli la 2ª risposta, **«II. Gamer»** (è Facile). Da un salvataggio di gioco finito: scegli **Facile**. In un'altra difficoltà il seed non viene applicato.

Per cambiare seed: generane uno nuovo e riavvia il gioco. L'app **si aggiorna da sola**.

> **SmartScreen / antivirus**: l'exe non è firmato (progetto amatoriale). Windows può mostrare «PC protetto da
> Windows» → *Ulteriori informazioni* → *Esegui comunque*. Alcuni antivirus possono segnalare la DLL per
> errore: usa un breakpoint hardware (come Cheat Engine). Tutto il codice sorgente è in questo repository.

### Steam Deck / Linux

L'app ha una **versione Linux nativa** (senza Proton); il gioco continua a girare con Proton.

1. In **modalità desktop**, scarica `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` ed estrailo.
2. Fai doppio clic su `Resident Evil HD Remaster Randomizer` (se serve: clic destro → *Proprietà* →
   *Permessi* → «È eseguibile»). Il gioco viene trovato nella tua libreria Steam, anche su scheda SD.
3. Scheda **Installazione**: **Installa la DLL**, poi **Copia** l'opzione di avvio e incollala una volta in
   Steam (*Proprietà del gioco → Opzioni di avvio*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Se usi **BhdTool** (o un'altra mod in `dinput8.dll`), spunta *Carica anche dinput8.dll*.
4. **Genera il seed**, poi avvia il gioco.

L'app si può anche aggiungere a Steam come **gioco non Steam** per usarla in **modalità gioco**: il pulsante
**Esci**, in alto a destra, la chiude correttamente.

**Tornare al gioco originale**: nell'app, **Disinstalla la DLL** (su Steam Deck, togli anche l'opzione di avvio).

## Utilizzo

L'app ha otto schede e un selettore della lingua in alto a destra («Automatica» = lingua del sistema).

- **Installazione** — cartella del gioco, stato del randomizer e del seed installato, installare / aggiornare
  / disinstallare la DLL (e l'opzione di avvio su Steam Deck).
- **Genera un seed** — con otto sottoschede:
  - *Personaggio e difficoltà*: Chris (Facile) o Jill (Molto facile); ciò che esiste solo per un personaggio si vede solo con lui;
  - *Opzioni*: oggetti visibili a terra, baule iniziale casuale;
  - *Armi*: armi casuali (con l'elenco delle armi), arma garantita all'inizio, coltello iniziale casuale; sotto, la
    *Borraccia* (casuale, già piena);
  - *Chiavi e oggetti degli enigmi*: chiavi e oggetti degli enigmi casuali, ognuno con il suo elenco (*Disco MO*
    apre i 3 dischi, *Vecchia chiave* le 5 vecchie chiavi);
    Con Jill, una terza scheda: *Bottiglie vuote (V-JOLT)*.
  - *Per i pazzi*: solo il finale garantito; senza logica; oggetti importanti nella serra; razzi di segnalazione ovunque; emblema dorato mescolato; lanciafiamme mescolato (Chris: raccogli l'oggetto del corridoio del masso solo con il lanciafiamme, la porta si chiude dietro di te);
  - *Nemici*: nemici casuali (in arrivo);
  - *Porte*: porte casuali, ogni porta porta a un'altra stanza (in arrivo);
  - *Divertimento*: armi bonus (Samurai Edge, lanciarazzi o entrambi) e capsula di carburante già piena;
  - **Genera il seed**, con il seed (o «Casuale») accanto — stesso seed + stesse opzioni = stesso risultato.
- **Spoiler** — l'elenco completo delle modifiche in una tabella, con ricerca e ordinamento, nascosto finché
  non spunti *Mostra lo spoiler*.
- **Indizi** — dove si trova ogni oggetto importante e se ogni stanza nasconde qualcosa; ogni casella resta
  nascosta fino al clic, con barra di ricerca.
- **Qualità della vita** — le impostazioni dello schermo del gioco (risoluzione, frequenza dello schermo,
  schermo intero / finestra / finestra senza bordi, 30 / 60 / 120 FPS, sincronizzazione verticale; ciò che non vale
  per la modalità scelta è in grigio), poi salto delle porte e cursore nascosto. Applicate al prossimo avvio.
- **Archipelago** — in arrivo.
- **Aiuta il progetto** — modalità rilevamento e barre di avanzamento.
- **Info** — i ringraziamenti e un link a questa pagina.

In basso nella finestra, **Avvia il gioco** lo avvia tramite Steam, e **Aggiungi a Steam** aggiunge l'app alla
tua libreria Steam con le sue immagini (chiudi prima Steam).

### Compatibilità

- **BhdTool**: compatibile (usa `dinput8.dll`, il randomizer usa `xinput1_4.dll`).
- **Un'altra mod che installa una `xinput1_4.dll`**: incompatibile. L'app la rileva e non la tocca mai.

## Mod consigliate

Salto delle porte, finestra senza bordi, 120 FPS e cursore nascosto ora sono integrati nel randomizer (scheda
**Qualità della vita**): non serve più una mod di comodità a parte.

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaura tutti i
2.500 sfondi del gioco, gli ambienti prerenderizzati in cui si muove il personaggio: molti più dettagli e
un'immagine più pulita, alla risoluzione originale del gioco. Installazione: copia la sua cartella `nativePC`
nella cartella del gioco sostituendo i file.

## Aiuta il progetto

Il randomizer mescola solo gli oggetti già **rilevati**. Chiunque può aiutare giocando:

1. Scheda **Aiuta il progetto** → spunta la **modalità rilevamento** (DLL installata).
2. Inizia una **nuova partita**.
3. Visita le stanze senza raccogliere nulla; resta circa 2 secondi in ognuna.
4. Apri il registro (pulsante **Registro del gioco**) e allegalo a un
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), indicando personaggio e difficoltà.

**Consiglio: [BhdTool](https://github.com/eleval/BhdTool) fa risparmiare molto tempo** (salto in qualsiasi
stanza, salto delle porte; menu con **F5**).

## Segnalare un problema

Apri un [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) e allega
`randomizer_journal.txt` (pulsante **Registro del gioco**), con seed, opzioni, piattaforma e cosa è successo.

## Per gli sviluppatori

Vedi la [versione inglese](README.en.md#for-developers) (funzionamento, contenuto del repository, compilazione).

## Ringraziamenti

- **Autore**: **Jojo / Michiyo** (Delage Jordan) — [profilo GitHub](https://github.com/Michiy0).
- 🏅 **Grande beta tester**: **Nefer** (Quentin B) — beta test e gran parte del rilevamento degli oggetti
- **Test e rilevamento degli oggetti**: **Nico** (De Oliveira Gomes Nicolas) — «Number One Chris Fan» 👊
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nomi e collegamenti delle stanze, il salto delle porte della scheda *Qualità della vita*, un grande aiuto per i rilevamenti. La correzione del suono dell'ascensore del laboratorio viene dalla mod Door Skip di FluffyQuack.
- Ispirato ai randomizer della community (BioRand, il precedente randomizer di Benn Powell). Le difficoltà provvisorie usano i dati degli oggetti del randomizer di Benn Powell.

## Licenza

GPLv3 — vedi [LICENSE](../LICENSE).
