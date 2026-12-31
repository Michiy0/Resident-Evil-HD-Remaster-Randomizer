# Resident Evil HD Remaster Randomizer (PC / Steam)

[![release](https://img.shields.io/github/v/release/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=release&color=2563eb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) [![License](https://img.shields.io/github/license/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=License&color=0a7bbb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/blob/main/LICENSE) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-0078d6) [![Game](https://img.shields.io/badge/Game-Resident%20Evil%20HD%20Remaster%20%28Steam%29-a01c1c)](https://store.steampowered.com/app/304240/) [![Archipelago](https://img.shields.io/badge/Archipelago-0.6.8%2B-8b5cf6)](https://archipelago.gg) ![Languages](https://img.shields.io/badge/Languages-9-2e8b57) [![Ko-fi](https://img.shields.io/badge/Ko--fi-Apoyar-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/jojo_michiy0)

[English](README.en.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Español** · [Italiano](README.it.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

> ⚠️ **Esta traducción todavía no ha sido revisada por un hablante nativo.** La versión en inglés
> ([README.en.md](README.en.md)) es la referencia y puede estar más actualizada. Si ves un error, avísanos en un
> [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues).

**[⬇ Descargar la última versión](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
[Informar de un problema](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

El randomizer **cambia de sitio los objetos del juego**: munición, hierbas, cintas… ya no están donde los
esperas, y cada partida nueva es distinta. El nuevo objeto aparece directamente en el suelo y en la vista previa
antes de recogerlo.

Cada mezcla tiene un número, la **seed** (semilla). La misma seed da siempre exactamente la misma mezcla:
comparte el número y un amigo podrá jugar la misma partida que tú, cada uno en su PC o Steam Deck, para comparar
tiempos o estrategias.

> **Proyecto de fans** no oficial, sin relación con Capcom. No incluye ningún archivo del juego: necesitas
> [Resident Evil HD Remaster en Steam](https://store.steampowered.com/app/304240/).

## En resumen

- **Los objetos cambian de sitio**: munición, hierbas, cintas, puñales… y, si quieres, también **las llaves y los
  objetos de puzle**, con una lógica que mantiene la partida siempre terminable.
- **Una aplicación sencilla**: instala el randomizer, elige tus opciones, genera una seed y listo. Un clic
  devuelve el juego original.
- **Nada más que instalar**: una pequeña DLL se carga con el juego y hace el trabajo. No se modifica ningún
  archivo del juego.
- **Calidad de vida**: saltar puertas, ventana sin bordes, 90 / 120 FPS, cursor del ratón oculto y los ajustes de
  pantalla del juego, integrados; **saltar los logotipos y el vídeo de inicio** y **saltar la introducción al
  empezar partida** (empiezas en el comedor, listo para jugar, en unos segundos); además, los botones **Iniciar el
  juego** y **Añadir a Steam**.
- **Chris y Jill**: Chris en Muy fácil, Fácil y Normal, Jill en Muy fácil, Fácil y Normal, en partida nueva y en
  *Una vez más*; Experto para los dos en *Una vez más* (la única forma en que el juego lo ofrece).
- **Windows y Steam Deck**: una aplicación para Windows y una aplicación Linux nativa para la Steam Deck. Además, una **app para Steam Deck** hecha para el mando y el modo Juego, que se actualiza sola (archivo `…-steamdeck.tar.gz`).
- **9 idiomas**: inglés, francés, alemán, italiano, japonés, español, portugués, ruso y chino (por defecto,
  el idioma del sistema).
- **Proyecto comunitario**: cualquier jugador puede ayudar a registrar los enemigos del juego con el modo
  registro integrado, o informar de un problema.
- **Tracker y sonidos**: un tracker en el juego con mapa, cuadrícula de
  objetos y menú de ajustes; la música y los sonidos del juego mezclados o sustituidos por los tuyos.
- **Archipelago (beta)**: juega a Resident Evil HD Remaster en un multimundo de [Archipelago](https://archipelago.gg),
  con otros jugadores y otros juegos (ver [Archipelago](#archipelago-beta)).

## Capturas

<p align="center"><img src="../images/avant_apres.gif" alt="La misma sala en el juego original y con el randomizer" width="640"><br><sub>La misma sala, juego original y luego randomizer: el puñal de la mesa ahora es una hierba verde, y la escopeta colgada de la pared se sustituye por un cargador de pistola — visible al momento, sin recoger nada</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Generar una semilla: personaje, dificultad y el recuadro «Tu seed»" width="420"><br><sub>Generar una semilla: personaje, dificultad y el recuadro «Tu seed»</sub></td>
<td align="center"><img src="../images/appli_accueil_en.png" alt="Inicio: el juego, la DLL y luego una seed" width="420"><br><sub>Inicio: el juego, la DLL y luego una seed</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_cles_en.png" alt="Llaves y objetos de puzle, listas desplegadas" width="420"><br><sub>Llaves y objetos de puzle, listas desplegadas</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler: la lista completa de cambios, en colores según el tipo de objeto" width="420"><br><sub>Spoiler: la lista completa de cambios, en colores según el tipo de objeto</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_chaos_en.png" alt="Caos: las opciones peligrosas con sus riesgos y luego la diversión" width="420"><br><sub>Caos: las opciones peligrosas con sus riesgos y luego la diversión</sub></td>
<td align="center"><img src="../images/appli_indices_en.png" alt="Pistas: una a la vez" width="420"><br><sub>Pistas: una a la vez</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Calidad de vida: ajustes de pantalla, saltar puertas, cursor oculto" width="420"><br><sub>Calidad de vida: ajustes de pantalla, saltar puertas, cursor oculto</sub></td>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: los tres pasos (crear tu archivo, enviarlo al anfitrión, unirse a la partida)" width="420"><br><sub>Archipelago: los tres pasos (crear tu archivo, enviarlo al anfitrión, unirse a la partida)</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_portes_en.png" alt="Puertas aleatorias: tres niveles y cada opción explicada" width="420"><br><sub>Puertas aleatorias: tres niveles y cada opción explicada</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, En el juego: cómo funciona el baúl a distancia y sus teclas" width="420"><br><sub>Archipelago, En el juego: cómo funciona el baúl a distancia y sus teclas</sub></td>
</tr>
</table>

## Estado

| Disponible | Próximamente |
|---|---|
| **Chris, Muy fácil, Fácil y Normal** (todo el juego registrado, laboratorio incluido; Muy fácil por Arver, Normal por Nefer); **Chris, Experto** (solo *Una vez más*, todo el juego registrado por Nico); **Jill, Muy fácil y Normal** (todo el juego registrado por Nefer; lógica de las llaves adaptada: ganzúa, mechero, lanzagranadas; opción botellas vacías del V-JOLT, aleatorias o siempre antes de la Planta 42); **Jill, Fácil** (todo el juego registrado por Arver); **Jill, Experto** (solo *Una vez más*, todo el juego registrado por Nico). Partida nueva y *Una vez más* | — |
| Unas 260 ubicaciones por dificultad: munición (pistola, escopeta y magnum), hierbas verdes, rojas y azules, cintas, puñales, granadas cegadoras, pistola de autodefensa, sprays y botiquines | — |
| Opciones **Llaves aleatorias** y **Objetos de puzle aleatorios**, **con lógica**: la partida siempre se puede terminar (una llave nunca acaba detrás de la puerta que abre). Cada objeto se puede marcar o desmarcar; los 3 discos MO uno a uno. Mansión, patio, residencia y laboratorio, puzles incluidos | El espécimen de abeja y el señuelo sin anzuelo (el puzle del acuario se bloquea si se mueven) |
| **Objetos visibles en el suelo**: el nuevo objeto aparece en la sala y en la vista previa, también los objetos que caen o aparecen durante la partida (collar del perro, emblemas de la tumba), los que se obtienen al examinar algo (emblema de la chimenea, anzuelo) y los que se toman en una breve escena; opción **Baúl inicial aleatorio** (también en *Una vez más*); opción **Llave del armario desde el inicio** | — |
| Opción **Armas aleatorias**, eligiendo qué armas mezclar (pistola, escopeta, escopeta de asalto, magnum; lanzagranadas con Jill) y **Arma garantizada al inicio** (en el inventario al empezar, con su munición; con Jill sustituye la pistola inicial); opción **Cuchillo inicial aleatorio** (¡puedes empezar sin arma!); modelos reales en el suelo para el cuchillo (el suyo propio con Jill), la Samurai Edge y el lanzacohetes ilimitados | — |
| **Enemigos aleatorios** (alfa, Windows, Linux y Steam Deck): en unas veinte salas se sustituyen los enemigos normales. Elección de familias, un control de frecuencia por enemigo, número de Tyrants y de Lisa Trevor; los jefes y los enemigos de las escenas se quedan en su sitio. Los archivos de los enemigos se extraen de tu propio juego con un clic. También en Archipelago (alfa): cada jugador con esta opción extrae los archivos en su propio ordenador | |
| **Puertas aleatorias** (alfa, Windows, Linux y Steam Deck): cada puerta lleva a otra sala, en todo el juego, y una puerta siempre te devuelve al lugar de donde vienes. Tres niveles (Fácil, Normal, Difícil) y opciones: **cerraduras aleatorias**, **sala inicial aleatoria**, **puerta de la sala de trajes**, **baúl en cualquier sitio al principio** (hasta el primer baúl de verdad), **teclado de la sala médica ya abierto** y, con Chris, **salvar a Rebecca sin cuenta atrás**. La lógica mantiene la partida terminable; comprobado por cálculo, aún no terminado en el juego | Archipelago |
| **Quitar objetos**: se pueden quitar la curación, la munición, las cintas o los objetos de defensa; otros objetos normales ocupan su lugar. **Pistolas de autodefensa por todas partes** (Caos): las familias elegidas se convierten en pistolas de una sola bala. Ambas funcionan también en Archipelago | — |
| **Cantimplora**: cantimplora aleatoria (siempre se encuentra) y cantimplora ya llena (2 cargas) | — |
| Pestaña **Caos**, en dos partes. **Diversión**: **armas extra** (Samurai Edge y lanzacohetes con munición ilimitada, cada una en lugar de un objeto al azar). **Peligroso**: **cápsula de combustible ya llena** (¡explota si corres, te golpean o disparas!), objetos importantes en el invernadero, **bengalas en cualquier lugar**, **emblema dorado mezclado**, **lanzallamas mezclado** (Chris: llévalo encima antes de recoger el objeto del pasillo de la roca, la puerta se cierra detrás de ti), **pistola de autodefensa posible al inicio** (con el arma garantizada, la pistola de autodefensa, de una sola bala, cuenta como arma inicial: puede salir como cualquier arma, pero nunca en lugar del cuchillo; si no sale, puede estar en cualquier otro sitio, baúl inicial incluido), **solo el final garantizado** y **sin lógica** (caos puro, la partida casi siempre se bloquea); **zombi muy peligroso (Forest)** (el zombi extra cubierto de granadas: dispararle = game over inmediato; si no, se retira, aunque hayas desbloqueado el extra) | — |
| Pestaña **Pistas**: dónde está cada objeto importante (zona, luego sala exacta) y si cada sala esconde algo, cada pista oculta hasta el clic, con barra de búsqueda. **Spoiler** con un código de colores por tipo de objeto (llaves, objetos de puzle, armas, curación, munición, cintas, objetos de defensa), munición de las armas escrita con todas las letras e inventario inicial | — |
| Pestaña **Calidad de vida**: **saltar puertas** (sin animación de apertura), **ventana sin bordes**, **90 / 120 FPS** (sin bordes o en ventana), **cursor del ratón oculto** y los ajustes de pantalla del juego (resolución, frecuencia de la pantalla, sincronización vertical); botones **Iniciar el juego** y **Añadir a Steam** (acceso directo no Steam con sus propias imágenes y, en Steam Deck, sus propios controles: trackpad derecho = ratón, trackpad izquierdo = desplazamiento); **saltar los logotipos y el vídeo de inicio** (directo a la pantalla de título), **saltar la introducción al empezar partida** (Chris y Jill: sin vídeo de llegada, sin escenas en el vestíbulo, sin escena de Barry; empiezas en el comedor, listo para jugar) | — |
| **Sonidos y música**: música, ambientes y efectos del juego mezclados, o sustituidos por tus archivos; packs de sonidos para compartir | — |
| **Interfaz en el juego**: tracker en el mapa del juego, cuadrícula de objetos importantes, plano de la sala, mensajes y menú de ajustes | — |
| Windows y **Steam Deck** (probado en el juego con Proton, también en tarjeta SD); Linux | — |
| **[Archipelago](#archipelago-beta)** (beta): Chris (Muy fácil, Fácil, Normal, Experto en *Una vez más*) y Jill (Muy fácil, Fácil, Normal, Experto en *Una vez más*); el mundo se instala desde la aplicación, el `.yaml` tiene su propia ventana de opciones, el cliente se inicia con el juego; los objetos de otros jugadores muestran el logo de Archipelago y su nombre real, los objetos recibidos van a un baúl a distancia; **DeathLink** | Objetos que da una escena (como el lanzagranadas de Barry) |

**Versión del juego necesaria**: el `bhd.exe` actual de Steam (9.640.360 bytes). La aplicación lo comprueba;
con cualquier otra versión el randomizer queda inactivo y el juego no se toca.

## Lo que queda por hacer

El randomizer ya se puede jugar, pero aún hay mucho previsto, más o menos en este orden:

1. **[Archipelago](#archipelago-beta)** (beta): los objetos que da una escena.
2. **El lanzallamas** (solo Chris): probar en el juego la opción de la pestaña *Caos*.
3. **Enemigos aleatorios** (alfa): terminar el registro de enemigos y llevarlos a Archipelago.
4. **Puertas aleatorias** (alfa): terminar partidas completas con ellas y llevarlas a Archipelago.

## Archipelago (beta)

[Archipelago](https://archipelago.gg) es un randomizer multijuego: los objetos de tu partida pueden acabar en los
juegos de otros jugadores (y al revés), cada uno en su propio juego, a la vez.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Mensajes en el juego: objetos recibidos y enviados a otros jugadores, con los iconos de objetos del juego" width="720"><br><sub>Los objetos que recibes de otros jugadores y los que les envías aparecen arriba a la izquierda, con el icono del objeto del juego — sin tener que mirar la aplicación mientras juegas</sub></p>

**Lo que necesitas**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 o posterior, y la
aplicación del randomizer.

### Preparación

La pestaña *Archipelago* de la aplicación muestra tres pasos, marcados en verde una vez hechos:

1. **Crea tu archivo de jugador**: pulsa **Crear mi archivo .yaml**. Se abre una ventana con todo lo que contiene el archivo: nombre de jugador,
   personaje, dificultad y las opciones que existen en Archipelago. Un inicio rápido (Descubrimiento, Clásico, Caos) o **Copiar mis opciones de
   solo** las rellena por ti. Estas opciones van aparte del modo solo y se recuerdan. Pulsa **Generar mi .yaml**.
2. **Envíalo al anfitrión**: **Mostrar mi archivo** abre su carpeta. Si el anfitrión eres tú, pulsa **Yo soy el anfitrión**: el botón instala el
   mundo (`re_hd_remaster.apworld`) en Archipelago, con los pasos para crear la partida. A mano: el archivo está en la página de versiones; va en
   la carpeta `custom_worlds` de Archipelago.
3. **Únete a la partida**: escribe el servidor (dirección:puerto) y la contraseña si la hay (tu nombre ya está puesto), y pulsa **Activar**. El
   cliente se inicia solo **con el juego**: ninguna ventana que dejar abierta. En Linux / Steam Deck, la pestaña da una opción de lanzamiento
   para copiar en Steam (aún sin probar).
4. **Jugar**: empieza una **partida nueva** con el personaje y la dificultad de tu `.yaml`.

### En el juego

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="Un objeto de Archipelago en el juego: el logo de Archipelago girando en el suelo de la sala del generador" width="480"><br><sub>Un objeto que pertenece a otro jugador: el logo de Archipelago gira sobre sí mismo para verlo bien</sub></p>

- **Objetos de Archipelago** (los de otros jugadores): un pequeño logo de Archipelago. Al recogerlo, el juego
  muestra el nombre real del objeto y su dueño (por ejemplo *Map Bombs (Nefer)*); se envía a su dueño y nunca ocupa
  un hueco del inventario, aunque esté lleno.
- **Objetos recibidos**: llegan al **baúl**. Como al principio no se llega a ningún baúl sin llave, un **baúl a
  distancia** se abre en cualquier sitio con la tecla **B** (teclado) o **L3 + R3** (los dos sticks pulsados,
  mando), desde el primer objeto recibido. Se desactiva para toda la partida en cuanto entras en una sala con un
  baúl de verdad (un mensaje lo indica).
- **Teclas del baúl a distancia**: cámbialas en la pestaña *Archipelago* de la aplicación, subpestaña *Teclas en el juego* (se aplican la próxima vez que se inicie el juego).
- **Objetos de defensa** recibidos (daga, granada cegadora, batería de litio de Jill): directamente al **arsenal
  táctico**, como al recogerlos.
- **Objetivo**: llegar al final avisa al servidor de que tu partida ha terminado.
- **Llaves y objetos de puzle**: misma lógica que el modo solo, la partida siempre se puede terminar.
- La **munición y las cintas de tinta** que recibes se suman a la casilla del baúl que ya las tiene (hasta 255 por casilla, como el juego), en lugar de formar muchos montones pequeños.
- **¿Ha cambiado la dirección del servidor?** Abre el menú del juego (**F1**, o **LB + RB + Start**), página *Archipelago*: desconéctate, cambia la dirección, el nombre o la contraseña y vuelve a conectarte, con el teclado o el mando. También puedes conectarte desde ahí sin haber activado Archipelago en la aplicación (nuevo, aún sin probar en el juego).
- **DeathLink** (casilla en la pestaña *Archipelago* de la aplicación): cuando mueres, mueren los demás jugadores; cuando muere uno de ellos, tu personaje muere en cuanto tienes el control (nunca durante una puerta o una escena). Los mensajes de muerte aparecen en rojo.

### Límites de la beta

- **Chris**: Muy fácil, Fácil, Normal y Experto (*Una vez más*); **Jill**: Muy fácil, Fácil, Normal y Experto
  (*Una vez más*).
- La opción **Sin lógica** no forma parte de Archipelago.

## Instalación

### ¿Qué archivo descargar?

Todo está en la página **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)**. Elige un solo archivo:

| | Aplicación completa | Aplicación simplificada |
|---|---|---|
| **Windows** | `ResidentEvilHDRemasterRandomizer-v…-windows.zip` | `ResidentEvilHDRemasterRandomizer-v…-windows-simple.zip` |
| **Linux** | `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` | `ResidentEvilHDRemasterRandomizer-v…-linux-simple.tar.gz` |
| **Steam Deck** (alfa) | — | `ResidentEvilHDRemasterRandomizer-v…-steamdeck.tar.gz` |

⚠️ La aplicación de Steam Deck está en **ALFA**: sus novedades aún no se han probado en una Steam Deck real.

El randomizer es exactamente el mismo en las dos. La aplicación completa añade temas de temporada, música de fondo y animaciones; la simplificada no los tiene. Cada una se actualiza con sus propios archivos. La aplicación de Steam Deck solo tiene una versión: sin temas, música ni animaciones. `re_hd_remaster.apworld` solo sirve para instalar a mano el mundo de Archipelago.

### Windows

1. Descarga `ResidentEvilHDRemasterRandomizer-v…-windows.zip` desde las
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** y descomprímelo donde quieras.
2. Abre `Resident Evil HD Remaster Randomizer.exe`. La carpeta del juego se encuentra sola (si no: **Examinar…**).
3. Página **Inicio**: haz clic en **Instalar la DLL** (una vez). Se desbloquea la página **Generar una semilla**.
4. Elige tus opciones y haz clic en **Generar la seed** (deja marcada «Instalar la seed en el juego»).
5. Inicia el juego desde Steam con el **personaje y la dificultad elegidos en la aplicación** (Chris, Fácil por
   defecto). Para Fácil, en la pregunta sobre tu estilo de juego, elige la 2.ª respuesta, **«II. Gamer»** (Normal: **«I. Old school»**). Desde
   una partida terminada («Una vez más»), elige la dificultad por su nombre. Con otro personaje u otra
   dificultad, la seed no se aplica.

Para cambiar de seed: genera una nueva y reinicia el juego. La aplicación **se actualiza sola**: lo comprueba al
abrirse y cada 10 minutos mientras sigue abierta (o al momento con el botón ⟳).

> **SmartScreen / antivirus**: el exe no está firmado (proyecto aficionado). Windows puede mostrar «Windows
> protegió su PC» → *Más información* → *Ejecutar de todas formas*. Algunos antivirus pueden marcar la DLL por
> error: usa un punto de interrupción por hardware (como Cheat Engine). Todo el código fuente está en este
> repositorio.

### Steam Deck / Linux

La aplicación tiene una **versión Linux nativa** (sin Proton); el juego sigue funcionando con Proton.

1. En **modo escritorio**, descarga `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` y descomprímelo.
2. Haz doble clic en `Resident Evil HD Remaster Randomizer` (si hace falta: clic derecho → *Propiedades* →
   *Permisos* → «Es ejecutable»). El juego se encuentra en tu biblioteca de Steam, también en la tarjeta SD.
3. Página **Inicio**: **Instalar la DLL**, luego **Copiar** la opción de lanzamiento y pegarla una vez en
   Steam (*Propiedades del juego → Opciones de lanzamiento*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Si usas **BhdTool** (u otro mod en `dinput8.dll`), marca *Cargar también dinput8.dll*.
4. **Generar la seed** e iniciar el juego.

Opcional: ejecuta `sh install.sh` en la carpeta extraída para añadir la aplicación al menú de aplicaciones (sin `sudo`; `uninstall.sh` la quita).

Para usar la aplicación en el **modo juego**, haz clic en **Añadir a Steam** abajo en la aplicación (con Steam
cerrado): se añade como juego ajeno a Steam, con sus propias imágenes y sus propios controles (los botones
manejan la aplicación, trackpad derecho = ratón, trackpad izquierdo = desplazamiento). El botón **Salir**, arriba
a la derecha, la cierra correctamente.

**Volver al juego original**: en la aplicación, **Desinstalar la DLL** (en Steam Deck, quita también la opción
de lanzamiento).

## Uso

La aplicación tiene una **barra lateral** a la izquierda con ocho páginas. Abajo de la barra: **Añadir a Steam**,
las actualizaciones (canal **Estable** o **Prueba**) y el idioma («Automático» = idioma del sistema, inglés si no).
El botón ☰ reduce la barra a sus iconos. Arriba de cada página: el estado del juego (randomizer instalado, seed
instalada) y el botón **Iniciar el juego**.

- **Inicio** — tres pasos, cada uno con un ✓ cuando está hecho: la **carpeta del juego**, la **DLL del randomizer**
  (instalar, actualizar, desinstalar; en Linux / Steam Deck, la opción de lanzamiento para copiar en Steam) y la
  **seed instalada**.
- **Generar una semilla** — se desbloquea con la DLL instalada. Una fila de pestañas arriba: *Personaje y
  dificultad*, *Arma/Objeto/Baúl*, *Llaves y objetos de puzle*, *Caos*, *Enemigos* y *Puertas*. Cada opción es una línea con su interruptor y una explicación, coloreada según el riesgo
  (gris: info, ámbar: cuidado, rojo: puede hacer la partida imposible); las listas (armas, llaves, objetos de
  puzle…) se despliegan bajo su opción. Chris y Jill son dos grandes tarjetas. Abajo, el recuadro **Tu seed** sigue visible: personaje y dificultad, número de opciones
  activas, **preajustes** (Descubrimiento, Clásico, Caos, o los tuyos, guardados con un nombre), la semilla (el dado
  elige una al azar) y **Generar la seed** — misma semilla + mismas opciones = mismo resultado. Deja marcada
  *Instalar la seed en el juego* para instalarla directamente (juego cerrado).
- **Mi seed** — **Pistas** (dónde está cada objeto importante, zona y luego sala exacta, y qué esconde cada sala;
  cada pista oculta hasta el clic) y tres vistas de spoiler, cada una oculta tras un velo hasta pulsar *Mostrar el
  spoiler*: **Objetos** (inventario inicial y todos los cambios, en color por tipo de objeto, con búsqueda y orden),
  **Enemigos** y **Salas y puertas** (adónde lleva cada puerta, qué llave pide y una **búsqueda de camino** entre dos
  salas).
- **Calidad de vida** — los ajustes de imagen del juego (resolución, frecuencia, pantalla completa / ventana / sin
  bordes, 30 / 60 / 90 / 120 FPS, sincronización vertical), saltar puertas y cursor oculto. Se aplican en el próximo
  inicio del juego.
- **Sonidos y música** — aparte de las seeds; nada cambia hasta que instalas tu elección. Mezcla la música, los ambientes y los efectos del juego
  (enemigos, armas, puertas y decorados), o pon tus propios archivos en su lugar (MP3, OGG, WAV, FLAC), al azar o uno por uno con *Yo elijo*.
  Un botón devuelve los sonidos originales. Tus archivos y sus lugares se comparten en un **pack de sonidos**, sin ningún sonido del juego.
- **Archipelago** (beta) — cuatro subpáginas: *Pasos* (tu `.yaml`, el anfitrión, unirse), *Teclas en el juego* (el baúl a distancia), *Ayuda* y *Registro* (ver [Archipelago](#archipelago-beta)).
- **Ayudar al proyecto** — el modo de registro (ver más abajo).
- **Créditos** — autor, testers, agradecimientos.

Los mensajes (seed generada, DLL instalada…) aparecen en una franja abajo de la ventana que desaparece sola. La
aplicación no escribe en la carpeta del juego mientras el juego está abierto.

**Mando**: la aplicación ya no se maneja con mando (ratón y teclado). Hay una aplicación aparte, hecha
para la Steam Deck (archivo `…-steamdeck.tar.gz`).

### Interfaz en el juego y tracker

Activada por defecto y muy recomendable, sobre todo con Archipelago (pestaña **Calidad de vida** para desactivarla: no se muestra nada, tampoco los
mensajes de Archipelago). **F1**, o **LB + RB + Start** en el mando, abre un menú de ajustes sobre el juego. El juego no se pausa. Las teclas **F1** y **T** se pueden cambiar: en este menú o en la página «Calidad de vida».

El mismo menú también permite **guardar en cualquier sitio, sin cinta** (*General*), quitar o volver a poner la música y los sonidos cambiados, y elegir los colores del tracker: blanco si el objeto es accesible, amarillo si es arriesgado, rojo si aún no lo es (nuevo, aún sin probar en el juego).

- **Tracker**, en el mapa del juego, en las salas ya visitadas (salvo documentos y mapas): oculto, solo puntos (por defecto), puntos con su importancia,
  o icono del objeto con una lista de nombres (con Archipelago, también los objetos de otros jugadores). La tecla **T** lo oculta o lo muestra.
- **Durante la partida**: una cuadrícula algo transparente de llaves, objetos de puzle y armas (en color: ya conseguido; oscuro: todavía no) y, debajo, un
  pequeño plano de la sala en la que estás, contigo y los objetos que quedan. Todo se puede ajustar (también colocar la cuadrícula y el plano libremente, juntos o por separado, y bloquearlos) o desactivar; **T** oculta o muestra ambos.
- **Mensajes**: cuáles, frase completa o corta, lugar, iconos, duración, tamaño, posición.
- **Nombre de la sala**, arriba a la derecha (desactivado por defecto).

La idea está inspirada en [PopTracker](https://github.com/black-sliver/PopTracker) y en el [mod de mapa anotado](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/270).
No se ha reutilizado su código, sus imágenes ni sus datos: todo se ha escrito para este proyecto.

### Compatibilidad

- **BhdTool**: compatible (usa `dinput8.dll`, el randomizer usa `xinput1_4.dll`).
- **Otro mod que instale un `xinput1_4.dll`**: incompatible. La aplicación lo detecta y nunca lo toca.

## Mods recomendados

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaura los
2500 fondos del juego, los escenarios prerrenderizados por los que se mueve el personaje: mucho más detalle y
una imagen más limpia, a la resolución original del juego. Instalación: copia su carpeta `nativePC` en la carpeta
del juego y reemplaza los archivos.

## Ayudar al proyecto

Los objetos ya están registrados en todas las dificultades; en algunas faltan los **enemigos** (los enemigos
aleatorios son provisionales en ellas). Cualquiera puede ayudar jugando:

1. Actualiza la DLL y borra la seed instalada (página **Inicio**), luego marca el **modo registro** (página **Ayudar al
   proyecto**). Los objetos, los enemigos y las puertas se registran a la vez.
2. Empieza una partida NUEVA: en una ya empezada faltarían los objetos recogidos y los enemigos eliminados.
3. Pasa por todas las salas. Al entrar, espera unos 2 segundos antes de recoger o disparar, y luego juega con
   normalidad.
4. Vuelve más tarde a las salas ya vistas: los enemigos cambian a lo largo de la historia (por ejemplo, los
   Hunters llegan después de la Planta 42).
5. Abre el registro (botón **Abrir el registro**) y adjúntalo a un
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), indicando personaje y dificultad.

**Consejo: [BhdTool](https://github.com/eleval/BhdTool) ahorra mucho tiempo** (saltar a cualquier sala; menú
con **F5**).

## Informar de un problema

Abre un [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) y adjunta
`randomizer_journal.txt` (botón **Abrir el registro**), con la seed, las opciones, la plataforma y lo que pasó.

## Para desarrolladores

Ver la [versión en inglés](README.en.md#for-developers) (funcionamiento, contenido del repositorio, compilación).

## Créditos

- **Autor**: **Jojo / Michiyo** (Delage Jordan) — [perfil de GitHub](https://github.com/Michiy0).
- 🏅 **Gran beta tester**: **Nefer** (Quentin B) — «FAIBLE» · pruebas beta y gran parte del registro de objetos · registro completo de Jill en Muy fácil y Normal, y de Chris en Normal · ayuda con el registro de enemigos · muchas ideas de funciones y consejos sobre el diseño de la aplicación
- 🏅 **Gran beta tester**: **Nico** (De Oliveira Gomes Nicolas) — «Number One Chris Fan» 👊 · registro completo de Chris y Jill en Experto · ayuda con el registro de enemigos · muchas ideas de funciones y consejos sobre el diseño de la aplicación · idea de Chris disparando el lanzacohetes al trineo de Navidad
- **Pruebas y registro de objetos**: **Arver** (Arnaud L.) — «J'ai pas la Ref» - StanX25 · registro completo de Chris en Muy fácil y Jill en Fácil
- **Logotipo**: **Bana Tarbiflette** · idea del bailarín del tema Halloween · depuración de Archipelago
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nombres y conexiones de las salas, el salto de puertas de la pestaña *Calidad de vida*, gran ayuda para los registros. La corrección del sonido del ascensor del laboratorio viene del mod Door Skip de FluffyQuack.
- **[Archipelago](https://archipelago.gg)**: el randomizer multijuego que permite jugar en multimundo. **ARCtool** (FluffyQuack) sirvió para explorar los archivos del juego.
- Inspirado en randomizers de la comunidad (BioRand, el antiguo randomizer de Benn Powell). Los datos de objetos de Benn Powell se compararon con nuestros registros. Gracias a él: descubre su juego [DeadOS](https://store.steampowered.com/app/1590850/DeadOS/) en Steam.

## Licencia

GPLv3 — ver [LICENSE](../LICENSE).

Puedes usar, modificar y compartir este proyecto libremente. A cambio, toda copia o versión modificada debe conservar la mención del autor (**Jojo / Michiyo** y colaboradores) y un enlace a esta página: ver [NOTICE](../NOTICE).
