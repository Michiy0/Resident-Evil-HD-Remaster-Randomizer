# Resident Evil HD Remaster Randomizer (PC / Steam)

[![release](https://img.shields.io/github/v/release/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=release&color=2563eb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) [![License](https://img.shields.io/github/license/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=License&color=0a7bbb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/blob/main/LICENSE) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-0078d6) [![Game](https://img.shields.io/badge/Game-Resident%20Evil%20HD%20Remaster%20%28Steam%29-a01c1c)](https://store.steampowered.com/app/304240/) [![Archipelago](https://img.shields.io/badge/Archipelago-0.6.8%2B-8b5cf6)](https://archipelago.gg) ![Languages](https://img.shields.io/badge/Languages-9-2e8b57) [![Ko-fi](https://img.shields.io/badge/Ko--fi-Sostieni-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/jojo_michiy0)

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
- **Qualità della vita**: salto delle porte, finestra senza bordi, 90 / 120 FPS, cursore del mouse nascosto e le
  impostazioni di visualizzazione del gioco, integrati; **salta i loghi e il video iniziale** e **salta
  l'introduzione a inizio partita** (inizi nella sala da pranzo, pronto a giocare, in pochi secondi); in più i
  pulsanti **Avvia il gioco** e **Aggiungi a Steam**.
- **Chris e Jill**: Chris in Molto facile, Facile e Normale, Jill in Molto facile, Facile e Normale, in nuova partita e in
  *Ancora una volta*; Esperto per entrambi in *Ancora una volta* (l'unico modo in cui il gioco lo propone).
- **Windows e Steam Deck**: un'app per Windows e un'app Linux nativa per Steam Deck. Inoltre un'**app per Steam Deck** pensata per il controller e la modalità Gioco, che si aggiorna da sola (archivio `…-steamdeck.tar.gz`).
- **9 lingue**: inglese, francese, tedesco, italiano, giapponese, spagnolo, portoghese, russo e cinese (per
  impostazione predefinita, la lingua del sistema).
- **Progetto della community**: ogni giocatore può aiutare a rilevare i nemici del gioco con la modalità
  rilevamento integrata, o segnalare un problema.
- **Tracker e suoni**: un tracker in gioco con mappa, griglia degli oggetti e
  menu di impostazioni; musiche e suoni del gioco mescolati o sostituiti con i tuoi.
- **Archipelago (beta)**: gioca a Resident Evil HD Remaster in un multimondo [Archipelago](https://archipelago.gg),
  con altri giocatori e altri giochi (vedi [Archipelago](#archipelago-beta)).

## Immagini

<p align="center"><img src="../images/avant_apres.gif" alt="La stessa stanza nel gioco originale e con il randomizer" width="640"><br><sub>La stessa stanza, gioco originale e poi randomizer: il pugnale sul tavolo ora è un'erba verde, e il fucile appeso al muro è sostituito da un caricatore per pistola — visibili subito, senza raccogliere nulla</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Genera un seed: personaggio, difficoltà e il riquadro «Il tuo seed»" width="420"><br><sub>Genera un seed: personaggio, difficoltà e il riquadro «Il tuo seed»</sub></td>
<td align="center"><img src="../images/appli_accueil_en.png" alt="Home: il gioco, la DLL, poi un seed" width="420"><br><sub>Home: il gioco, la DLL, poi un seed</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_cles_en.png" alt="Chiavi e oggetti degli enigmi, elenchi aperti" width="420"><br><sub>Chiavi e oggetti degli enigmi, elenchi aperti</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler: l'elenco completo delle modifiche, colorato per tipo di oggetto" width="420"><br><sub>Spoiler: l'elenco completo delle modifiche, colorato per tipo di oggetto</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_chaos_en.png" alt="Caos: le opzioni pericolose con i loro rischi, poi il divertimento" width="420"><br><sub>Caos: le opzioni pericolose con i loro rischi, poi il divertimento</sub></td>
<td align="center"><img src="../images/appli_indices_en.png" alt="Indizi: uno alla volta" width="420"><br><sub>Indizi: uno alla volta</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Qualità della vita: impostazioni dello schermo, salto delle porte, cursore nascosto" width="420"><br><sub>Qualità della vita: impostazioni dello schermo, salto delle porte, cursore nascosto</sub></td>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: i tre passaggi (creare il file, inviarlo all'host, unirsi alla partita)" width="420"><br><sub>Archipelago: i tre passaggi (creare il file, inviarlo all'host, unirsi alla partita)</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_portes_en.png" alt="Porte casuali: tre livelli e ogni opzione spiegata" width="420"><br><sub>Porte casuali: tre livelli e ogni opzione spiegata</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, In gioco: come funziona il baule a distanza e i suoi tasti" width="420"><br><sub>Archipelago, In gioco: come funziona il baule a distanza e i suoi tasti</sub></td>
</tr>
</table>

## Stato

| Disponibile | In arrivo |
|---|---|
| **Chris, Molto facile, Facile e Normale** (tutto il gioco rilevato, laboratorio compreso; Molto facile da Arver, Normale da Nefer); **Chris, Esperto** (solo *Ancora una volta*, tutto il gioco rilevato da Nico); **Jill, Molto facile e Normale** (tutto il gioco rilevato da Nefer; logica delle chiavi adattata: grimaldello, accendino, lanciagranate; opzione bottiglie vuote del V-JOLT, casuali o sempre prima della Pianta 42); **Jill, Facile** (tutto il gioco rilevato da Arver); **Jill, Esperto** (solo *Ancora una volta*, tutto il gioco rilevato da Nico). Nuova partita e *Ancora una volta* | — |
| Circa 260 posizioni per difficoltà: munizioni (pistola, fucile e magnum), erbe verdi, rosse e blu, nastri, pugnali, granate accecanti, pistola di autodifesa, spray e kit di pronto soccorso | — |
| Opzioni **Chiavi casuali** e **Oggetti degli enigmi casuali**, **con logica**: la partita resta sempre completabile (una chiave non finisce mai dietro la porta che apre). Ogni oggetto si può spuntare o togliere; i 3 dischi MO uno per uno. Villa, cortile, residenza e laboratorio, enigmi compresi | Il campione d'ape e l'esca senza amo (l'enigma dell'acquario si blocca se vengono spostati) |
| **Oggetti visibili a terra**: il nuovo oggetto appare nella stanza e nell'anteprima, anche gli oggetti lasciati cadere o rivelati durante la partita (collare del cane, stemmi della tomba), quelli ottenuti esaminando qualcosa (emblema del camino, amo) e quelli presi durante una breve scena; opzione **Baule iniziale casuale** (anche in *Ancora una volta*); opzione **Chiave dell'armadio fin dall'inizio** | — |
| Opzione **Armi casuali**, scegliendo quali armi mescolare (pistola, fucile, fucile d'assalto, magnum; lanciagranate con Jill) e **Arma garantita all'inizio** (nell'inventario all'avvio, con le munizioni; con Jill sostituisce la pistola iniziale); opzione **Coltello iniziale casuale** (puoi iniziare senza armi!); veri modelli a terra per il coltello (con Jill il suo), la Samurai Edge e il lanciarazzi illimitati | — |
| **Nemici casuali** (alfa, Windows, Linux e Steam Deck): in una ventina di stanze i nemici comuni vengono sostituiti. Scelta delle famiglie, un cursore di frequenza per ogni nemico, numero di Tyrant e di Lisa Trevor; i boss e i nemici delle scene restano al loro posto. I file dei nemici vengono estratti dal tuo gioco con un clic. Anche in Archipelago (alfa): ogni giocatore con questa opzione estrae i file sul proprio computer | |
| **Porte casuali** (alfa, Windows, Linux e Steam Deck): ogni porta conduce a un'altra stanza, in tutto il gioco, e una porta riporta sempre da dove si viene. Tre livelli (Facile, Normale, Difficile) e opzioni: **serrature casuali**, **stanza iniziale casuale**, **porta della stanza dei costumi**, **baule ovunque all'inizio** (fino al primo vero baule), **tastierino della sala medica già sbloccato** e, con Chris, **salvare Rebecca senza conto alla rovescia**. La logica mantiene la partita completabile; verificato con il calcolo, non ancora finito in gioco | Archipelago |
| **Rimuovi oggetti**: si possono rimuovere cure, munizioni, nastri o oggetti di difesa; altri oggetti comuni prendono il loro posto. **Pistole di autodifesa ovunque** (Caos): le famiglie scelte diventano pistole con un solo colpo. Entrambe funzionano anche in Archipelago | — |
| **Borraccia**: borraccia casuale (sempre trovabile) e borraccia già piena (2 cariche) | — |
| Scheda **Caos**, in due parti. **Divertimento**: **armi bonus** (Samurai Edge e lanciarazzi con munizioni illimitate, ognuna al posto di un oggetto a caso). **Pericoloso**: **capsula di carburante già piena** (esplode se corri, vieni colpito o spari!), oggetti importanti nella serra, **razzi di segnalazione ovunque**, **emblema dorato mescolato**, **lanciafiamme mescolato** (Chris: tienilo con te prima di raccogliere l'oggetto del corridoio del masso, la porta si chiude dietro di te), **pistola di autodifesa possibile all'inizio** (con l'arma garantita, la pistola di autodifesa, con un solo colpo, conta come arma iniziale: può uscire come qualsiasi arma, ma mai al posto del coltello; se non esce, può trovarsi ovunque, baule iniziale compreso), **solo il finale garantito** e **senza logica** (caos puro, la partita è quasi sempre bloccata); **zombi molto pericoloso (Forest)** (lo zombi bonus coperto di granate: sparargli = game over immediato; altrimenti rimosso, anche se hai sbloccato il bonus) | — |
| Scheda **Indizi**: dove si trova ogni oggetto importante (zona, poi stanza esatta) e se ogni stanza nasconde qualcosa, ogni indizio nascosto fino al clic, con barra di ricerca. **Spoiler** con un codice colore per tipo di oggetto (chiavi, oggetti degli enigmi, armi, cure, munizioni, nastri, oggetti di difesa), munizioni delle armi scritte per esteso e inventario iniziale | — |
| Scheda **Qualità della vita**: **salto delle porte** (niente animazione di apertura), **finestra senza bordi**, **90 / 120 FPS** (senza bordi o in finestra), **cursore del mouse nascosto** e le impostazioni dello schermo del gioco (risoluzione, frequenza dello schermo, sincronizzazione verticale); pulsanti **Avvia il gioco** e **Aggiungi a Steam** (collegamento non Steam con le sue immagini e, su Steam Deck, i suoi comandi: trackpad destro = mouse, trackpad sinistro = scorrimento); **salta i loghi e il video iniziale** (subito alla schermata del titolo), **salta l'introduzione a inizio partita** (Chris e Jill: niente video di arrivo, niente scene nell'atrio, niente scena di Barry; inizi nella sala da pranzo, pronto a giocare) | — |
| **Suoni e musica**: musiche, ambienti ed effetti del gioco mescolati, o sostituiti con i tuoi file; pacchetti di suoni da condividere | — |
| **Interfaccia in gioco**: tracker sulla mappa del gioco, griglia degli oggetti importanti, pianta della stanza, messaggi e menu di impostazioni | — |
| Windows e **Steam Deck** (testato in gioco con Proton, anche su scheda SD); Linux | — |
| **[Archipelago](#archipelago-beta)** (beta): Chris (Molto facile, Facile, Normale, Esperto in *Ancora una volta*) e Jill (Molto facile, Facile, Normale, Esperto in *Ancora una volta*); il mondo si installa dall'app, il `.yaml` ha la sua finestra di opzioni, il client si avvia con il gioco; gli oggetti degli altri giocatori mostrano il logo Archipelago e il loro vero nome, gli oggetti ricevuti vanno in un baule a distanza; **DeathLink** | Oggetti dati da una scena (come il lanciagranate di Barry) |

**Versione del gioco richiesta**: il `bhd.exe` attuale di Steam (9.640.360 byte). L'app lo controlla; con
qualsiasi altra versione il randomizer resta inattivo e il gioco non viene toccato.

## Cosa resta da fare

Il randomizer è già giocabile, ma c'è ancora molto in programma, più o meno in quest'ordine:

1. **[Archipelago](#archipelago-beta)** (beta): gli oggetti dati da una scena.
2. **Il lanciafiamme** (solo Chris): provare in gioco l'opzione della scheda *Caos*.
3. **Nemici casuali** (alfa): completare il rilevamento dei nemici, poi portarli in Archipelago.
4. **Porte casuali** (alfa): finire partite intere con esse, poi portarle in Archipelago.

## Archipelago (beta)

[Archipelago](https://archipelago.gg) è un randomizer multigioco: gli oggetti della tua partita possono finire nei
giochi di altri giocatori (e viceversa), ognuno nel proprio gioco, contemporaneamente.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Messaggi nel gioco: oggetti ricevuti e inviati agli altri giocatori, con le icone degli oggetti del gioco" width="720"><br><sub>Gli oggetti ricevuti dagli altri giocatori e quelli che invii loro appaiono in alto a sinistra, con l'icona dell'oggetto del gioco — senza dover guardare l'app mentre giochi</sub></p>

**Cosa serve**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 o successivo, e l'app del
randomizer.

### Preparazione

La scheda *Archipelago* dell'app mostra tre passaggi, spuntati in verde una volta fatti:

1. **Crea il tuo file giocatore**: clicca su **Crea il mio file .yaml**. Si apre una finestra con tutto ciò che contiene il file: nome giocatore,
   personaggio, difficoltà e le opzioni che esistono in Archipelago. Un avvio rapido (Scoperta, Classico, Caos) o **Copia le mie opzioni solo**
   le compila per te. Queste scelte sono separate dalla modalità singola e vengono ricordate. Clicca su **Genera il mio .yaml**.
2. **Invialo all'host**: **Mostra il mio file** apre la sua cartella. Se l'host sei tu, clicca su **Sono io l'host**: il pulsante installa il mondo
   (`re_hd_remaster.apworld`) in Archipelago, con i passaggi per creare la partita. A mano: il file è nella pagina delle versioni; va nella
   cartella `custom_worlds` di Archipelago.
3. **Unisciti alla partita**: inserisci il server (indirizzo:porta) e la password se c'è (il tuo nome è già inserito), poi clicca su **Attiva**. Il
   client si avvia da solo **con il gioco**: nessuna finestra da tenere aperta. Su Linux / Steam Deck, la scheda dà un'opzione di avvio da
   copiare in Steam (non ancora provata).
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
- **Tasti del baule a distanza**: cambiali nella scheda *Archipelago* dell'app, sottoscheda *Tasti in gioco* (valgono dal prossimo avvio del gioco).
- **Oggetti di difesa** ricevuti (pugnale, granata accecante, batteria al litio di Jill): direttamente
  nell'**arsenale tattico**, come quando li raccogli.
- **Obiettivo**: raggiungere il finale avvisa il server che la tua partita è finita.
- **Chiavi e oggetti degli enigmi**: stessa logica della modalità singola, la partita resta sempre completabile.
- **Munizioni e nastri** ricevuti si aggiungono alla casella del baule che li contiene già (fino a 255 per casella, come il gioco), invece di formare tanti piccoli mucchi.
- **L'indirizzo del server è cambiato?** Apri il menu in gioco (**F1**, o **LB + RB + Start**), pagina *Archipelago*: disconnettiti, cambia indirizzo, nome o password e riconnettiti, con la tastiera o il controller. Puoi anche connetterti da lì senza aver attivato Archipelago nell'app (nuovo, non ancora provato in gioco).
- **DeathLink** (casella nella scheda *Archipelago* dell'app): quando muori, muoiono gli altri giocatori; quando muore uno di loro, il tuo personaggio muore appena hai il controllo (mai durante una porta o una scena). I messaggi di morte sono in rosso.

### Limiti della beta

- **Chris**: Molto facile, Facile, Normale ed Esperto (*Ancora una volta*); **Jill**: Molto facile, Facile, Normale ed
  Esperto (*Ancora una volta*).
- L'opzione **Senza logica** non fa parte di Archipelago.

## Installazione

### Quale file scaricare?

Tutto è nella pagina **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)**. Scegli un solo file:

| | App completa | App semplificata |
|---|---|---|
| **Windows** | `ResidentEvilHDRemasterRandomizer-v…-windows.zip` | `ResidentEvilHDRemasterRandomizer-v…-windows-simple.zip` |
| **Linux** | `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` | `ResidentEvilHDRemasterRandomizer-v…-linux-simple.tar.gz` |
| **Steam Deck** (alfa) | — | `ResidentEvilHDRemasterRandomizer-v…-steamdeck.tar.gz` |

⚠️ L'app per Steam Deck è in **ALFA**: le sue novità non sono ancora state provate su una vera Steam Deck.

Il randomizer è esattamente lo stesso in entrambe. L'app completa ha in più temi stagionali, musica di sottofondo e animazioni; quella semplificata no. Ognuna si aggiorna con i propri file. L'app per Steam Deck ha una sola versione: senza temi, musica né animazioni. `re_hd_remaster.apworld` serve solo per installare a mano il mondo Archipelago.

### Windows

1. Scarica `ResidentEvilHDRemasterRandomizer-v…-windows.zip` dalle
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ed estrailo dove vuoi.
2. Avvia `Resident Evil HD Remaster Randomizer.exe`. La cartella del gioco viene trovata da sola (altrimenti: **Sfoglia…**).
3. Pagina **Home**: clicca su **Installa la DLL** (una volta). Si sblocca la pagina **Genera un seed**.
4. Scegli le opzioni e clicca su **Genera il seed** (lascia spuntata «Installa il seed nel gioco»).
5. Avvia il gioco da Steam con il **personaggio e la difficoltà scelti nell'app** (Chris, Facile per
   impostazione predefinita). Per Facile, alla domanda sul tuo stile di gioco scegli la 2ª risposta,
   **«II. Gamer»** (Normale: **«I. Old school»**). Da un salvataggio di gioco finito («Ancora una volta»), scegli la difficoltà per nome. Con un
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
3. Pagina **Home**: **Installa la DLL**, poi **Copia** l'opzione di avvio e incollala una volta in
   Steam (*Proprietà del gioco → Opzioni di avvio*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Se usi **BhdTool** (o un'altra mod in `dinput8.dll`), spunta *Carica anche dinput8.dll*.
4. **Genera il seed**, poi avvia il gioco.

Facoltativo: esegui `sh install.sh` nella cartella estratta per aggiungere l'app al menu delle applicazioni (senza `sudo`; `uninstall.sh` la rimuove).

Per usare l'app in **modalità gioco**, clicca su **Aggiungi a Steam** in basso nell'app (con Steam chiuso): viene
aggiunta come gioco non Steam, con le sue immagini e i suoi comandi (i pulsanti controllano l'app, trackpad
destro = mouse, trackpad sinistro = scorrimento). Il pulsante **Esci**, in alto a destra, la chiude correttamente.

**Tornare al gioco originale**: nell'app, **Disinstalla la DLL** (su Steam Deck, togli anche l'opzione di avvio).

## Utilizzo

L'app ha una **barra laterale** a sinistra con otto pagine. In fondo alla barra: **Aggiungi a Steam**, gli
aggiornamenti (canale **Stabile** o **Test**) e la lingua («Automatico» = lingua del sistema, altrimenti inglese).
Il pulsante ☰ riduce la barra alle sue icone. In alto in ogni pagina: lo stato del gioco (randomizer installato,
seed installato) e il pulsante **Avvia il gioco**.

- **Home** — tre passaggi, ognuno con una ✓ quando è fatto: la **cartella del gioco**, la **DLL del randomizer**
  (installare, aggiornare, disinstallare; su Linux / Steam Deck, l'opzione di avvio da copiare in Steam) e il
  **seed installato**.
- **Genera un seed** — si sblocca con la DLL installata. Una fila di schede in alto: *Personaggio e difficoltà*,
  *Arma/Oggetto/Baule*, *Chiavi e oggetti degli enigmi*, *Caos*, *Nemici* e *Porte*. Ogni opzione è una riga con il suo interruttore e una spiegazione, colorata secondo il rischio (grigio:
  info, ambra: attenzione, rosso: può rendere la partita impossibile); gli elenchi (armi, chiavi, oggetti degli
  enigmi…) si aprono sotto la loro opzione. Chris e Jill sono due grandi schede. In basso resta visibile il riquadro **Il tuo seed**: personaggio e difficoltà, numero di opzioni
  attive, **preimpostazioni** (Scoperta, Classico, Caos, o le tue, salvate con un nome), il seed (il dado ne
  sceglie uno a caso) e **Genera il seed** — stesso seed + stesse opzioni = stesso risultato. Lascia spuntata
  *Installa il seed nel gioco* per installarlo subito (gioco chiuso).
- **Il mio seed** — **Indizi** (dov'è ogni oggetto importante, zona e poi stanza esatta, e cosa nasconde ogni
  stanza; ogni indizio resta nascosto fino al clic), poi tre viste spoiler, ognuna nascosta dietro un velo finché non
  clicchi *Mostra lo spoiler*: **Oggetti** (inventario iniziale e tutte le modifiche, a colori per tipo di oggetto, con
  ricerca e ordinamento), **Nemici** e **Stanze e porte** (dove conduce ogni porta, quale chiave richiede e una
  **ricerca del percorso** tra due stanze).
- **Qualità della vita** — le impostazioni video del gioco (risoluzione, frequenza, schermo intero / finestra /
  senza bordi, 30 / 60 / 90 / 120 FPS, sincronizzazione verticale), salto delle porte e cursore nascosto. Applicate al
  prossimo avvio del gioco.
- **Suoni e musiche** — a parte dai seed; nulla cambia finché non installi la tua scelta. Mescola le musiche, gli ambienti e gli effetti del gioco
  (nemici, armi, porte e scenari), oppure metti i tuoi file al loro posto (MP3, OGG, WAV, FLAC), a caso o uno per uno con *Scelgo io*.
  Un pulsante ripristina i suoni originali. I tuoi file e i loro posti si condividono in un **pacchetto di suoni**, senza alcun suono del gioco.
- **Archipelago** (beta) — quattro sottopagine: *Passaggi* (il tuo `.yaml`, l'host, unirsi), *Tasti in gioco* (il baule a distanza), *Aiuto* e *Registro* (vedi [Archipelago](#archipelago-beta)).
- **Aiuta il progetto** — la modalità rilevamento (vedi sotto).
- **Crediti** — autore, tester, ringraziamenti.

I messaggi (seed generato, DLL installata…) compaiono in una fascia in fondo alla finestra che sparisce da sola.
L'app non scrive nella cartella del gioco mentre il gioco è aperto.

**Controller**: l'app non si usa più con il controller (mouse e tastiera). È disponibile un'app a parte fatta per
Steam Deck (archivio `…-steamdeck.tar.gz`).

### Interfaccia di gioco e tracker

Attiva di base e vivamente consigliata, soprattutto con Archipelago (scheda **Qualità della vita** per disattivarla: non appare più nulla, nemmeno i
messaggi di Archipelago). **F1**, o **LB + RB + Start** sul controller, apre un menu di impostazioni sopra il gioco. Il gioco non va in pausa. I tasti **F1** e **T** si possono cambiare: in questo menu o nella pagina «Qualità della vita».

Lo stesso menu permette anche di **salvare ovunque, senza nastro** (*Generale*), di togliere o rimettere le musiche e i suoni cambiati e di scegliere i colori del tracker: bianco se l'oggetto è raggiungibile, giallo se è rischioso, rosso se non lo è ancora (nuovo, non ancora provato in gioco).

- **Tracker**, sulla mappa del gioco, nelle stanze già visitate (tranne documenti e mappe): nascosto, solo punti (di base), punti con importanza, o icona
  dell'oggetto con un elenco dei nomi (con Archipelago, anche gli oggetti degli altri giocatori). Il tasto **T** lo nasconde o lo mostra.
- **Durante il gioco**: una griglia leggermente trasparente di chiavi, oggetti degli enigmi e armi (a colori: già ottenuto; scuro: non ancora) e, sotto, una
  piccola pianta della stanza in cui sei, con te e gli oggetti rimasti. Tutto si può regolare (anche posizionare liberamente griglia e pianta, insieme o separate, e poi bloccarle) o disattivare; **T** nasconde o mostra entrambi.
- **Messaggi**: quali, frase intera o breve, luogo, icone, durata, dimensione, posizione.
- **Nome della stanza**, in alto a destra (disattivato di base).

L'idea è ispirata a [PopTracker](https://github.com/black-sliver/PopTracker) e alla [mod della mappa annotata](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/270).
Codice, immagini e dati non sono stati ripresi: tutto è stato scritto per questo progetto.

### Compatibilità

- **BhdTool**: compatibile (usa `dinput8.dll`, il randomizer usa `xinput1_4.dll`).
- **Un'altra mod che installa una `xinput1_4.dll`**: incompatibile. L'app la rileva e non la tocca mai.

## Mod consigliate

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaura tutti i
2.500 sfondi del gioco, gli ambienti prerenderizzati in cui si muove il personaggio: molti più dettagli e
un'immagine più pulita, alla risoluzione originale del gioco. Installazione: copia la sua cartella `nativePC`
nella cartella del gioco sostituendo i file.

## Aiuta il progetto

Gli oggetti sono ora rilevati in tutte le difficoltà; in alcune mancano ancora i **nemici** (lì i nemici casuali sono
provvisori). Chiunque può aiutare giocando:

1. Aggiorna la DLL e rimuovi il seed installato (pagina **Home**), poi spunta la **modalità rilevamento** (pagina **Aiuta
   il progetto**). Oggetti, nemici e porte vengono rilevati insieme.
2. Inizia una NUOVA partita: in una già iniziata mancherebbero gli oggetti raccolti e i nemici uccisi.
3. Passa in tutte le stanze. Entrando, aspetta circa 2 secondi prima di raccogliere o sparare, poi gioca
   normalmente.
4. Torna più tardi nelle stanze già viste: i nemici cambiano nel corso della storia (per esempio, gli Hunter
   arrivano dopo la Pianta 42).
5. Apri il registro (pulsante **Apri il registro**) e allegalo a un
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
- 🏅 **Grande beta tester**: **Nefer** (Quentin B) — «FAIBLE» · beta test e gran parte del rilevamento degli oggetti · rilevamenti completi di Jill in Molto facile e Normale, e di Chris in Normale · aiuto nel rilevamento dei nemici · molte idee per le funzioni e consigli sul design dell'app
- 🏅 **Grande beta tester**: **Nico** (De Oliveira Gomes Nicolas) — «Number One Chris Fan» 👊 · rilevamenti completi di Chris e Jill in Esperto · aiuto nel rilevamento dei nemici · molte idee per le funzioni e consigli sul design dell'app · idea di Chris che spara con il lanciarazzi alla slitta di Natale
- **Test e rilevamento degli oggetti**: **Arver** (Arnaud L.) — «J'ai pas la Ref» - StanX25 · rilevamenti completi di Chris in Molto facile e Jill in Facile
- **Logo**: **Bana Tarbiflette** · idea del ballerino del tema Halloween · debug di Archipelago
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nomi e collegamenti delle stanze, il salto delle porte della scheda *Qualità della vita*, un grande aiuto per i rilevamenti. La correzione del suono dell'ascensore del laboratorio viene dalla mod Door Skip di FluffyQuack.
- **[Archipelago](https://archipelago.gg)**: il randomizer multigioco che permette di giocare in multimondo. **ARCtool** (FluffyQuack) è servito a esplorare gli archivi del gioco.
- Ispirato ai randomizer della community (BioRand, il precedente randomizer di Benn Powell). I dati degli oggetti di Benn Powell sono stati confrontati con i nostri rilevamenti. Grazie a lui: scopri il suo gioco [DeadOS](https://store.steampowered.com/app/1590850/DeadOS/) su Steam.

## Licenza

GPLv3 — vedi [LICENSE](../LICENSE).

Puoi usare, modificare e condividere liberamente questo progetto. In cambio, ogni copia o versione modificata deve mantenere l'indicazione dell'autore (**Jojo / Michiyo** e collaboratori) e un link a questa pagina: vedi [NOTICE](../NOTICE).
