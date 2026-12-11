# Resident Evil HD Remaster Randomizer (PC / Steam)

[English](README.en.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · **Italiano** · [Português](README.pt.md) · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

> ⚠️ **Questa traduzione non è ancora stata verificata da un madrelingua.** La versione inglese
> ([README.en.md](README.en.md)) è il riferimento e può essere più aggiornata. Se trovi un errore, segnalalo in un
> [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues).

**[⬇ Scarica l'ultima versione](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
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
- **Chris e Jill**: Chris in Molto facile e Facile, Jill in Molto facile, in nuova partita e in *Ancora una volta*;
  Normale e Difficile sono giocabili per entrambi (provvisorie).
- **Windows e Steam Deck**: un'app per Windows e un'app Linux nativa per Steam Deck. L'app si usa anche con il
  **controller** (e con i trackpad su Steam Deck).
- **9 lingue**: inglese, francese, tedesco, italiano, giapponese, spagnolo, portoghese, russo e cinese (per
  impostazione predefinita, la lingua del sistema).
- **Progetto della community**: ogni giocatore può aiutare a rilevare gli oggetti del gioco con la modalità
  rilevamento integrata.
- **Archipelago (beta)**: gioca a Resident Evil HD Remaster in un multimondo [Archipelago](https://archipelago.gg),
  con altri giocatori e altri giochi (vedi [Archipelago](#archipelago-beta)).

## Immagini

<p align="center"><img src="../images/avant_apres.gif" alt="La stessa stanza nel gioco originale e con il randomizer" width="640"><br><sub>La stessa stanza, gioco originale e poi randomizer: il pugnale sul tavolo ora è un'erba verde, e il fucile appeso al muro è sostituito da un caricatore per pistola — visibili subito, senza raccogliere nulla</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Genera un seed" width="420"><br><sub>Genera un seed: chiavi e oggetti degli enigmi</sub></td>
<td align="center"><img src="../images/appli_installation_en.png" alt="Installazione" width="420"><br><sub>Installazione: la DLL in un clic</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_difficulte_en.png" alt="Personaggio e difficoltà: quale risposta scegliere nel gioco" width="420"><br><sub>Personaggio e difficoltà: quale risposta scegliere nel gioco</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler" width="420"><br><sub>Spoiler: l'elenco completo delle modifiche, colorato per tipo di oggetto</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_options_en.png" alt="Per i pazzi: solo il finale garantito, senza logica, serra, razzi di segnalazione, emblema dorato" width="420"><br><sub>Per i pazzi: solo il finale garantito, senza logica, serra, razzi di segnalazione, emblema dorato</sub></td>
<td align="center"><img src="../images/appli_armes_en.png" alt="Armi: armi casuali, arma e coltello iniziali, borraccia" width="420"><br><sub>Armi: armi casuali, arma e coltello iniziali, borraccia</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_indices_en.png" alt="Indizi: uno alla volta" width="420"><br><sub>Indizi: uno alla volta</sub></td>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Qualità della vita: impostazioni dello schermo, salto delle porte, cursore nascosto" width="420"><br><sub>Qualità della vita: impostazioni dello schermo, salto delle porte, cursore nascosto</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: barra di stato, connessione e promemoria del baule a distanza" width="420"><br><sub>Archipelago: barra di stato, connessione e promemoria del baule a distanza</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, In gioco: come funziona il baule a distanza e i suoi tasti" width="420"><br><sub>Archipelago, In gioco: come funziona il baule a distanza e i suoi tasti</sub></td>
</tr>
</table>

## Stato

| Disponibile | In arrivo |
|---|---|
| **Chris, Molto facile e Facile** (tutto il gioco rilevato, laboratorio compreso; Molto facile da Arver); **Chris, Normale e Difficile: provvisorie** (il nostro rilevamento in Facile più i dati di Benn Powell, verificati con brevi rilevamenti; chiavi e oggetti importanti vanno solo in posizioni sicure); **Jill, Molto facile** (tutto il gioco rilevato da Nefer; logica delle chiavi adattata: grimaldello, accendino, lanciagranate; opzione bottiglie vuote del V-JOLT, casuali o sempre prima della Pianta 42); **Jill, Normale e Difficile: provvisorie** (rilevamento in Molto facile di Nefer più i dati di Benn Powell). Nuova partita e *Ancora una volta* | Jill in Facile (da rilevare) |
| 164 posizioni: munizioni (pistola, fucile e magnum), erbe verdi, rosse e blu, nastri, pugnali, granate accecanti, pistola di autodifesa, spray e kit di pronto soccorso | — |
| Opzioni **Chiavi casuali** e **Oggetti degli enigmi casuali**, **con logica**: la partita resta sempre completabile (una chiave non finisce mai dietro la porta che apre). Ogni oggetto si può spuntare o togliere; i 3 dischi MO uno per uno. Villa, cortile, residenza e laboratorio, enigmi compresi | Il campione d'ape e l'esca senza amo (l'enigma dell'acquario si blocca se vengono spostati) |
| **Oggetti visibili a terra**: il nuovo oggetto appare nella stanza e nell'anteprima, anche gli oggetti lasciati cadere o rivelati durante la partita (collare del cane, stemmi della tomba), quelli ottenuti esaminando qualcosa (emblema del camino, amo) e quelli presi durante una breve scena; opzione **Baule iniziale casuale** (anche in *Ancora una volta*); opzione **Chiave dell'armadio fin dall'inizio** | — |
| Opzione **Armi casuali**, scegliendo quali armi mescolare (pistola, fucile, fucile d'assalto, magnum; lanciagranate con Jill) e **Arma garantita all'inizio** (nell'inventario all'avvio, con le munizioni; con Jill sostituisce la pistola iniziale); opzione **Coltello iniziale casuale** (puoi iniziare senza armi!); veri modelli a terra per il coltello (con Jill il suo), la Samurai Edge e il lanciarazzi illimitati | Il lanciafiamme come arma normale, nemici casuali, porte casuali |
| **Borraccia**: borraccia casuale (sempre trovabile) e borraccia già piena (2 cariche) | — |
| Sezione **Divertimento**: **armi bonus** (Samurai Edge e lanciarazzi con munizioni illimitate, ognuna al posto di un oggetto a caso) e **capsula di carburante già piena** (esplode se corri, vieni colpito o spari!). **Per i pazzi**: oggetti importanti nella serra, **razzi di segnalazione ovunque**, **emblema dorato mescolato**, **lanciafiamme mescolato** (Chris: tienilo con te prima di raccogliere l'oggetto del corridoio del masso, la porta si chiude dietro di te), **pistola di autodifesa possibile all'inizio** (con l'arma garantita, la pistola di autodifesa, con un solo colpo, può uscire come qualsiasi arma), **solo il finale garantito** e **senza logica** (caos puro, la partita è quasi sempre bloccata) | — |
| Scheda **Indizi**: dove si trova ogni oggetto importante (zona, poi stanza esatta) e se ogni stanza nasconde qualcosa, ogni indizio nascosto fino al clic, con barra di ricerca. **Spoiler** con un codice colore per tipo di oggetto (chiavi, oggetti degli enigmi, armi, cure, munizioni, nastri, oggetti di difesa), munizioni delle armi scritte per esteso e inventario iniziale | — |
| Scheda **Qualità della vita**: **salto delle porte** (niente animazione di apertura), **finestra senza bordi**, **120 FPS** (senza bordi o in finestra), **cursore del mouse nascosto** e le impostazioni dello schermo del gioco (risoluzione, frequenza dello schermo, sincronizzazione verticale); pulsanti **Avvia il gioco** e **Aggiungi a Steam** (collegamento non Steam con le sue immagini e, su Steam Deck, i suoi comandi: trackpad destro = mouse, trackpad sinistro = scorrimento) | — |
| Windows e **Steam Deck** (testato in gioco con Proton, anche su scheda SD); Linux. **Supporto del controller** nell'app: croce direzionale per muoversi, A per confermare, B per annullare, LT / RT per cambiare scheda, LB / RB per le sottoschede, stick destro per scorrere | — |
| **[Archipelago](#archipelago-beta)** (beta): Chris (tutte le difficoltà) e Jill (Molto facile, Normale, Difficile); il mondo si installa dall'app, il `.yaml` riprende le opzioni della modalità singola, il client si avvia con il gioco; gli oggetti degli altri giocatori mostrano il logo Archipelago e il loro vero nome, gli oggetti ricevuti vanno in un baule a distanza; **DeathLink** | Oggetti dati da una scena (come il lanciagranate di Barry) |

**Versione del gioco richiesta**: il `bhd.exe` attuale di Steam (9.640.360 byte). L'app lo controlla; con
qualsiasi altra versione il randomizer resta inattivo e il gioco non viene toccato.

## Cosa resta da fare

Il randomizer è già giocabile, ma c'è ancora molto in programma, più o meno in quest'ordine:

1. **Altre difficoltà**: Jill in Facile è da rilevare (nuova partita, *II. Gamer*); brevi rilevamenti in Normale e
   Difficile confermerebbero i dati provvisori, per Chris e Jill.
2. **[Archipelago](#archipelago-beta)** (beta): una vera partita con più giocatori e gli oggetti dati da
   una scena.
3. **Il lanciafiamme** (solo Chris): provare in gioco l'opzione *Per i pazzi*.
4. **Nemici casuali**: mescolare i nemici di ogni stanza.
5. **Porte casuali**: ogni porta porta a un'altra stanza.

## Archipelago (beta)

[Archipelago](https://archipelago.gg) è un randomizer multigioco: gli oggetti della tua partita possono finire nei
giochi di altri giocatori (e viceversa), ognuno nel proprio gioco, contemporaneamente.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Messaggi nel gioco: oggetti ricevuti e inviati agli altri giocatori, con le icone degli oggetti del gioco" width="720"><br><sub>Gli oggetti ricevuti dagli altri giocatori e quelli che invii loro appaiono in alto a sinistra, con l'icona dell'oggetto del gioco — senza dover guardare l'app mentre giochi</sub></p>

**Cosa serve**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 o successivo, e l'app del
randomizer.

### Preparazione

1. **Installare il mondo** (`re_hd_remaster.apworld`): scheda *Archipelago* (*Prepara apworld / yaml*) dell'app, **Installa il mondo in
   Archipelago**. A mano: il file è nella cartella dell'app e nella pagina delle versioni; va nella cartella
   `custom_worlds` di Archipelago. Serve solo a chi genera la partita (di solito l'host).
2. **Creare il tuo `.yaml`**: scegli le opzioni nelle schede della modalità singola (personaggio, difficoltà, armi,
   chiavi e oggetti degli enigmi, coltello e baule iniziali…), inserisci il tuo nome giocatore nella scheda
   *Archipelago* (*Prepara apworld / yaml*) e clicca su **Crea il mio file .yaml**. Mandalo all'host, che genera la partita come per qualsiasi
   altro gioco.
3. **Connettersi**: nella scheda *Archipelago* (*Gioca*), inserisci il server (indirizzo:porta), il tuo nome giocatore e la
   password se c'è, poi clicca su **Attiva**. Il client si avvia da solo **con il gioco**: nessuna finestra da
   tenere aperta. Su Linux / Steam Deck, la scheda dà un'opzione di avvio da copiare in Steam (non ancora provata).
4. **Giocare**: inizia una **nuova partita** con il personaggio e la difficoltà del tuo `.yaml`.

### Nel gioco

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="Un oggetto Archipelago nel gioco: il logo Archipelago che ruota sul pavimento della sala del generatore" width="480"><br><sub>Un oggetto che appartiene a un altro giocatore: il logo Archipelago ruota su sé stesso per vederlo bene</sub></p>

- **Oggetti Archipelago** (quelli degli altri giocatori): un piccolo logo Archipelago. Quando lo raccogli, il gioco
  mostra il vero nome dell'oggetto e il suo proprietario (per esempio *Map Bombs (Nefer)*); va al suo proprietario e
  non occupa mai uno spazio dell'inventario, anche se è pieno.
- **Oggetti ricevuti**: arrivano nel **baule**. Poiché all'inizio nessun baule è raggiungibile senza chiave, un
  **baule a distanza** si apre ovunque con il tasto **B** (tastiera) o **L3 + R3** (entrambi gli stick premuti,
  controller), dal primo oggetto ricevuto. Si disattiva per tutta la partita appena entri in una stanza con un vero
  baule (un messaggio lo dice).
- **Tasti del baule a distanza**: cambiali nella scheda *Archipelago* dell'app, sottoscheda *In gioco* (valgono dal prossimo avvio del gioco).
- **Oggetti di difesa** ricevuti (pugnale, granata accecante, batteria al litio di Jill): direttamente
  nell'**arsenale tattico**, come quando li raccogli.
- **Obiettivo**: raggiungere il finale avvisa il server che la tua partita è finita.
- **Chiavi e oggetti degli enigmi**: stessa logica della modalità singola, la partita resta sempre completabile.
- **Munizioni e nastri** ricevuti si aggiungono alla casella del baule che li contiene già (fino a 255 per casella, come il gioco), invece di formare tanti piccoli mucchi.
- **DeathLink** (casella nella scheda *Archipelago* dell'app): quando muori, muoiono gli altri giocatori; quando muore uno di loro, il tuo personaggio muore appena hai il controllo (mai durante una porta o una scena). I messaggi di morte sono in rosso.

### Limiti della beta

- **Chris**: tutte le difficoltà (Normale e Difficile con dati provvisori); **Jill**: Molto facile, Normale e
  Difficile (provvisorie); il suo Facile non è ancora rilevato.
- Le armi bonus non fanno parte di Archipelago.

## Avanzamento dei rilevamenti

Percentuale di stanze rilevate in una **nuova partita**, per personaggio e difficoltà (vedi
[Aiuta il progetto](#aiuta-il-progetto)). Dettagli nella [versione inglese](README.en.md#survey-progress).

<img src="../images/progression_en.svg" alt="Avanzamento dei rilevamenti" width="800">

## Installazione

### Windows

1. Scarica `ResidentEvilHDRemasterRandomizer-v…-windows.zip` dalle
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ed estrailo dove vuoi.
2. Avvia `Resident Evil HD Remaster Randomizer.exe`. La cartella del gioco viene trovata da sola (altrimenti: **Sfoglia…**).
3. Scheda **Installazione**: clicca su **Installa la DLL** (una volta). Si sblocca la scheda **Genera un seed**.
4. Scegli le opzioni e clicca su **Genera il seed** (lascia spuntata «Installa il seed nel gioco»).
5. Avvia il gioco da Steam con il **personaggio e la difficoltà scelti nell'app** (Chris, Facile per
   impostazione predefinita). Per Facile, alla domanda sul tuo stile di gioco scegli la 2ª risposta,
   **«II. Gamer»**. Da un salvataggio di gioco finito («Ancora una volta»), scegli la difficoltà per nome. Con un
   altro personaggio o un'altra difficoltà il seed non viene applicato.

Per cambiare seed: generane uno nuovo e riavvia il gioco. L'app **si aggiorna da sola**: controlla all'avvio e
ogni 10 minuti finché resta aperta (o subito con il pulsante ⟳).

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

Per usare l'app in **modalità gioco**, clicca su **Aggiungi a Steam** in basso nell'app (con Steam chiuso): viene
aggiunta come gioco non Steam, con le sue immagini e i suoi comandi (i pulsanti controllano l'app, trackpad
destro = mouse, trackpad sinistro = scorrimento). Il pulsante **Esci**, in alto a destra, la chiude correttamente.

**Tornare al gioco originale**: nell'app, **Disinstalla la DLL** (su Steam Deck, togli anche l'opzione di avvio).

## Utilizzo

L'app ha otto schede e un selettore della lingua in alto a destra («Automatica» = lingua del sistema).

- **Installazione** — cartella del gioco, stato del randomizer e del seed installato, installare / aggiornare
  / disinstallare la DLL (e l'opzione di avvio su Steam Deck).
- **Genera un seed** — con otto sottoschede:
  - *Personaggio e difficoltà*: Chris (Molto facile, Facile; Normale e Difficile provvisorie) o Jill (Molto facile; Normale e Difficile provvisorie); ciò che
    esiste solo per un personaggio si vede solo con lui;
  - *Opzioni*: oggetti visibili a terra, baule iniziale casuale;
  - *Armi*: armi casuali (con l'elenco delle armi), arma garantita all'inizio, coltello iniziale casuale; sotto, la
    *Borraccia* (casuale, già piena);
  - *Chiavi e oggetti degli enigmi*: chiavi e oggetti degli enigmi casuali, ognuno con il suo elenco (*Disco MO*
    apre i 3 dischi, *Vecchia chiave* le 5 vecchie chiavi); con Jill, una terza scheda: *Bottiglie vuote
    (V-JOLT)*;
  - *Per i pazzi*: solo il finale garantito; senza logica; oggetti importanti nella serra; razzi di segnalazione
    ovunque; emblema dorato mescolato; lanciafiamme mescolato (Chris: raccogli l'oggetto del corridoio del masso
    solo con il lanciafiamme, la porta si chiude dietro di te); pistola di autodifesa possibile all'inizio;
  - *Nemici*: nemici casuali (in arrivo);
  - *Porte*: porte casuali, ogni porta porta a un'altra stanza (in arrivo);
  - *Divertimento*: armi bonus (Samurai Edge, lanciarazzi o entrambi) e capsula di carburante già piena;
  - **Genera il seed**, con il seed (o «Casuale») accanto — stesso seed + stesse opzioni = stesso risultato.
- **Spoiler** — l'inventario iniziale e l'elenco completo delle modifiche in una tabella, colorata per tipo di
  oggetto, con ricerca e ordinamento, nascosto finché non spunti *Mostra lo spoiler*.
- **Indizi** — dove si trova ogni oggetto importante e se ogni stanza nasconde qualcosa; ogni casella resta
  nascosta fino al clic, con barra di ricerca. Gli oggetti hanno gli stessi colori dello spoiler.
- **Qualità della vita** — le impostazioni dello schermo del gioco (risoluzione, frequenza dello schermo,
  schermo intero / finestra / finestra senza bordi, 30 / 60 / 120 FPS, sincronizzazione verticale; ciò che non vale
  per la modalità scelta è in grigio), poi salto delle porte e cursore nascosto. Applicate al prossimo avvio.
- **Archipelago** (beta) — installare il mondo, creare il tuo `.yaml`, connettersi (il client si avvia con il
  gioco) e come funziona il baule a distanza (vedi [Archipelago](#archipelago-beta)).
- **Aiuta il progetto** — modalità rilevamento e barre di avanzamento.
- **Info** — i ringraziamenti e un link a questa pagina.

In basso nella finestra, **Avvia il gioco** lo avvia tramite Steam, e **Aggiungi a Steam** aggiunge l'app alla
tua libreria Steam con le sue immagini (chiudi prima Steam).

**Controller**: appena tocchi un controller, una cornice rossa mostra l'elemento scelto. Croce direzionale o
stick sinistro per muoverti, **A** per confermare (aprire un menu a tendina, poi A per scegliere), **B** per
annullare, **LT / RT** per cambiare scheda, **LB / RB** per le sottoschede, stick destro per scorrere; LT / RT e
LB / RB appaiono ai lati delle schede. Muovere il mouse torna alla modalità mouse.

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
4. Apri il registro (pulsante **Apri il registro**) e allegalo a un
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), indicando personaggio e difficoltà.

**Consiglio: [BhdTool](https://github.com/eleval/BhdTool) fa risparmiare molto tempo** (salto in qualsiasi
stanza; menu con **F5**).

## Segnalare un problema

Apri un [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) e allega
`randomizer_journal.txt` (pulsante **Apri il registro**), con seed, opzioni, piattaforma e cosa è successo.

## Per gli sviluppatori

Vedi la [versione inglese](README.en.md#for-developers) (funzionamento, contenuto del repository, compilazione).

## Ringraziamenti

- **Autore**: **Jojo / Michiyo** (Delage Jordan) — [profilo GitHub](https://github.com/Michiy0).
- 🏅 **Grande beta tester**: **Nefer** (Quentin B) — beta test e gran parte del rilevamento degli oggetti
- **Test e rilevamento degli oggetti**: **Nico** (De Oliveira Gomes Nicolas) — «Number One Chris Fan» 👊
- **Test e rilevamento degli oggetti**: **Arver** (Arnaud L.)
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nomi e collegamenti delle stanze, il salto delle porte della scheda *Qualità della vita*, un grande aiuto per i rilevamenti. La correzione del suono dell'ascensore del laboratorio viene dalla mod Door Skip di FluffyQuack.
- **[Archipelago](https://archipelago.gg)**: il randomizer multigioco che permette di giocare in multimondo. **ARCtool** (FluffyQuack) è servito a esplorare gli archivi del gioco.
- Ispirato ai randomizer della community (BioRand, il precedente randomizer di Benn Powell). Le difficoltà provvisorie usano i dati degli oggetti del randomizer di Benn Powell.

## Licenza

GPLv3 — vedi [LICENSE](../LICENSE).
