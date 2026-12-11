# Resident Evil HD Remaster Randomizer (PC / Steam)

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
- **Calidad de vida**: saltar puertas, ventana sin bordes, 120 FPS, cursor del ratón oculto y los ajustes de
  pantalla del juego, integrados; además, los botones **Iniciar el juego** y **Añadir a Steam** (con sus propias
  imágenes de Steam).
- **Chris y Jill**: Chris en Muy fácil y Fácil, Jill en Muy fácil, en partida nueva y en *Una vez más*; Normal y
  Difícil se pueden jugar con los dos (provisionales).
- **Windows y Steam Deck**: una aplicación para Windows y una aplicación Linux nativa para la Steam Deck. La
  aplicación también se maneja con **mando** (y con los trackpads en Steam Deck).
- **9 idiomas**: inglés, francés, alemán, italiano, japonés, español, portugués, ruso y chino (por defecto,
  el idioma del sistema).
- **Proyecto comunitario**: cualquier jugador puede ayudar a registrar los objetos del juego con el modo
  registro integrado.
- **Archipelago (beta)**: juega a Resident Evil HD Remaster en un multimundo de [Archipelago](https://archipelago.gg),
  con otros jugadores y otros juegos (ver [Archipelago](#archipelago-beta)).

## Capturas

<p align="center"><img src="../images/avant_apres.gif" alt="La misma sala en el juego original y con el randomizer" width="640"><br><sub>La misma sala, juego original y luego randomizer: el puñal de la mesa ahora es una hierba verde, y la escopeta colgada de la pared se sustituye por un cargador de pistola — visible al momento, sin recoger nada</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Generar una semilla" width="420"><br><sub>Generar una semilla: llaves y objetos de puzle</sub></td>
<td align="center"><img src="../images/appli_installation_en.png" alt="Instalación" width="420"><br><sub>Instalación: la DLL en un clic</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_difficulte_en.png" alt="Personaje y dificultad: qué respuesta elegir en el juego" width="420"><br><sub>Personaje y dificultad: qué respuesta elegir en el juego</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler" width="420"><br><sub>Spoiler: la lista completa de cambios, en colores según el tipo de objeto</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_options_en.png" alt="Para los locos: solo el final garantizado, sin lógica, invernadero, bengalas, emblema dorado" width="420"><br><sub>Para los locos: solo el final garantizado, sin lógica, invernadero, bengalas, emblema dorado</sub></td>
<td align="center"><img src="../images/appli_armes_en.png" alt="Armas: armas aleatorias, arma y cuchillo iniciales, cantimplora" width="420"><br><sub>Armas: armas aleatorias, arma y cuchillo iniciales, cantimplora</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_indices_en.png" alt="Pistas: una a la vez" width="420"><br><sub>Pistas: una a la vez</sub></td>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Calidad de vida: ajustes de pantalla, saltar puertas, cursor oculto" width="420"><br><sub>Calidad de vida: ajustes de pantalla, saltar puertas, cursor oculto</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: barra de estado, conexión y recordatorio del baúl a distancia" width="420"><br><sub>Archipelago: barra de estado, conexión y recordatorio del baúl a distancia</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, En el juego: cómo funciona el baúl a distancia y sus teclas" width="420"><br><sub>Archipelago, En el juego: cómo funciona el baúl a distancia y sus teclas</sub></td>
</tr>
</table>

## Estado

| Disponible | Próximamente |
|---|---|
| **Chris, Muy fácil y Fácil** (todo el juego registrado, laboratorio incluido; Muy fácil por Arver); **Chris, Normal y Difícil: provisionales** (nuestro registro en Fácil más los datos de Benn Powell, comprobados con registros cortos; las llaves y los objetos importantes solo van a ubicaciones seguras); **Jill, Muy fácil** (todo el juego registrado por Nefer; lógica de las llaves adaptada: ganzúa, mechero, lanzagranadas; opción botellas vacías del V-JOLT, aleatorias o siempre antes de la Planta 42); **Jill, Normal y Difícil: provisionales** (registro en Muy fácil de Nefer más los datos de Benn Powell). Partida nueva y *Una vez más* | Jill en Fácil (falta registrarla) |
| 164 ubicaciones: munición (pistola, escopeta y magnum), hierbas verdes, rojas y azules, cintas, puñales, granadas cegadoras, pistola de autodefensa, sprays y botiquines | — |
| Opciones **Llaves aleatorias** y **Objetos de puzle aleatorios**, **con lógica**: la partida siempre se puede terminar (una llave nunca acaba detrás de la puerta que abre). Cada objeto se puede marcar o desmarcar; los 3 discos MO uno a uno. Mansión, patio, residencia y laboratorio, puzles incluidos | El espécimen de abeja y el señuelo sin anzuelo (el puzle del acuario se bloquea si se mueven) |
| **Objetos visibles en el suelo**: el nuevo objeto aparece en la sala y en la vista previa, también los objetos que caen o aparecen durante la partida (collar del perro, emblemas de la tumba), los que se obtienen al examinar algo (emblema de la chimenea, anzuelo) y los que se toman en una breve escena; opción **Baúl inicial aleatorio** (también en *Una vez más*); opción **Llave del armario desde el inicio** | — |
| Opción **Armas aleatorias**, eligiendo qué armas mezclar (pistola, escopeta, escopeta de asalto, magnum; lanzagranadas con Jill) y **Arma garantizada al inicio** (en el inventario al empezar, con su munición; con Jill sustituye la pistola inicial); opción **Cuchillo inicial aleatorio** (¡puedes empezar sin arma!); modelos reales en el suelo para el cuchillo (el suyo propio con Jill), la Samurai Edge y el lanzacohetes ilimitados | El lanzallamas como arma normal, enemigos aleatorios, puertas aleatorias |
| **Cantimplora**: cantimplora aleatoria (siempre se encuentra) y cantimplora ya llena (2 cargas) | — |
| Sección **Diversión**: **armas extra** (Samurai Edge y lanzacohetes con munición ilimitada, cada una en lugar de un objeto al azar) y **cápsula de combustible ya llena** (¡explota si corres, te golpean o disparas!). **Para los locos**: objetos importantes en el invernadero, **bengalas en cualquier lugar**, **emblema dorado mezclado**, **lanzallamas mezclado** (Chris: llévalo encima antes de recoger el objeto del pasillo de la roca, la puerta se cierra detrás de ti), **pistola de autodefensa posible al inicio** (con el arma garantizada, la pistola de autodefensa, de una sola bala, puede salir como cualquier arma), **solo el final garantizado** y **sin lógica** (caos puro, la partida casi siempre se bloquea) | — |
| Pestaña **Pistas**: dónde está cada objeto importante (zona, luego sala exacta) y si cada sala esconde algo, cada pista oculta hasta el clic, con barra de búsqueda. **Spoiler** con un código de colores por tipo de objeto (llaves, objetos de puzle, armas, curación, munición, cintas, objetos de defensa), munición de las armas escrita con todas las letras e inventario inicial | — |
| Pestaña **Calidad de vida**: **saltar puertas** (sin animación de apertura), **ventana sin bordes**, **120 FPS** (sin bordes o en ventana), **cursor del ratón oculto** y los ajustes de pantalla del juego (resolución, frecuencia de la pantalla, sincronización vertical); botones **Iniciar el juego** y **Añadir a Steam** (acceso directo no Steam con sus propias imágenes y, en Steam Deck, sus propios controles: trackpad derecho = ratón, trackpad izquierdo = desplazamiento) | — |
| Windows y **Steam Deck** (probado en el juego con Proton, también en tarjeta SD); Linux. **Soporte de mando** en la aplicación: cruceta para moverse, A para confirmar, B para cancelar, LT / RT para cambiar de pestaña, LB / RB para las subpestañas, stick derecho para desplazarse | — |
| **[Archipelago](#archipelago-beta)** (beta): Chris (todas las dificultades) y Jill (Muy fácil, Normal, Difícil); el mundo se instala desde la aplicación, el `.yaml` usa las opciones del modo solo, el cliente se inicia con el juego; los objetos de otros jugadores muestran el logo de Archipelago y su nombre real, los objetos recibidos van a un baúl a distancia; **DeathLink** | Objetos que da una escena (como el lanzagranadas de Barry) |

**Versión del juego necesaria**: el `bhd.exe` actual de Steam (9.640.360 bytes). La aplicación lo comprueba;
con cualquier otra versión el randomizer queda inactivo y el juego no se toca.

## Lo que queda por hacer

El randomizer ya se puede jugar, pero aún hay mucho previsto, más o menos en este orden:

1. **Otras dificultades**: falta registrar a Jill en Fácil (partida nueva, *II. Gamer*); registros cortos en Normal
   y Difícil confirmarían los datos provisionales, para Chris y Jill.
2. **[Archipelago](#archipelago-beta)** (beta): una partida real con varios jugadores y los objetos que da
   una escena.
3. **El lanzallamas** (solo Chris): probar en el juego la opción *Para los locos*.
4. **Enemigos aleatorios**: mezclar los enemigos de cada sala.
5. **Puertas aleatorias**: cada puerta lleva a otra sala.

## Archipelago (beta)

[Archipelago](https://archipelago.gg) es un randomizer multijuego: los objetos de tu partida pueden acabar en los
juegos de otros jugadores (y al revés), cada uno en su propio juego, a la vez.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Mensajes en el juego: objetos recibidos y enviados a otros jugadores, con los iconos de objetos del juego" width="720"><br><sub>Los objetos que recibes de otros jugadores y los que les envías aparecen arriba a la izquierda, con el icono del objeto del juego — sin tener que mirar la aplicación mientras juegas</sub></p>

**Lo que necesitas**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 o posterior, y la
aplicación del randomizer.

### Preparación

1. **Instalar el mundo** (`re_hd_remaster.apworld`): pestaña *Archipelago* (*Preparar apworld / yaml*) de la aplicación, **Instalar el mundo en
   Archipelago**. A mano: el archivo está en la carpeta de la aplicación y en la página de versiones; va en la carpeta
   `custom_worlds` de Archipelago. Solo lo necesita quien genera la partida (normalmente el anfitrión).
2. **Crear tu `.yaml`**: elige tus opciones en las pestañas del modo solo (personaje, dificultad, armas, llaves y
   objetos de puzle, cuchillo y baúl iniciales…), escribe tu nombre de jugador en la pestaña *Archipelago* (*Preparar apworld / yaml*) y pulsa
   **Crear mi archivo .yaml**. Envíaselo al anfitrión, que genera la partida como para cualquier otro juego.
3. **Conectarse**: en la pestaña *Archipelago* (*Jugar*), escribe el servidor (dirección:puerto), tu nombre de jugador y la
   contraseña si la hay, y pulsa **Activar**. El cliente se inicia solo **con el juego**: ninguna ventana que dejar
   abierta. En Linux / Steam Deck, la pestaña da una opción de lanzamiento para copiar en Steam (aún sin probar).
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
- **Teclas del baúl a distancia**: cámbialas en la pestaña *Archipelago* de la aplicación, subpestaña *En el juego* (se aplican la próxima vez que se inicie el juego).
- **Objetos de defensa** recibidos (daga, granada cegadora, batería de litio de Jill): directamente al **arsenal
  táctico**, como al recogerlos.
- **Objetivo**: llegar al final avisa al servidor de que tu partida ha terminado.
- **Llaves y objetos de puzle**: misma lógica que el modo solo, la partida siempre se puede terminar.
- La **munición y las cintas de tinta** que recibes se suman a la casilla del baúl que ya las tiene (hasta 255 por casilla, como el juego), en lugar de formar muchos montones pequeños.
- **DeathLink** (casilla en la pestaña *Archipelago* de la aplicación): cuando mueres, mueren los demás jugadores; cuando muere uno de ellos, tu personaje muere en cuanto tienes el control (nunca durante una puerta o una escena). Los mensajes de muerte aparecen en rojo.

### Límites de la beta

- **Chris**: todas las dificultades (Normal y Difícil con datos provisionales); **Jill**: Muy fácil, Normal y
  Difícil (provisionales); su Fácil aún no está registrado.
- Las armas extra no forman parte de Archipelago.

## Progreso del registro

Porcentaje de salas registradas en una **partida nueva**, por personaje y dificultad (ver
[Ayudar al proyecto](#ayudar-al-proyecto)). Detalles en la [versión en inglés](README.en.md#survey-progress).

<img src="../images/progression_en.svg" alt="Progreso del registro" width="800">

## Instalación

### Windows

1. Descarga `ResidentEvilHDRemasterRandomizer-v…-windows.zip` desde las
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** y descomprímelo donde quieras.
2. Abre `Resident Evil HD Remaster Randomizer.exe`. La carpeta del juego se encuentra sola (si no: **Examinar…**).
3. Pestaña **Instalación**: haz clic en **Instalar la DLL** (una vez). Se desbloquea la pestaña **Generar una semilla**.
4. Elige tus opciones y haz clic en **Generar la seed** (deja marcada «Instalar la seed en el juego»).
5. Inicia el juego desde Steam con el **personaje y la dificultad elegidos en la aplicación** (Chris, Fácil por
   defecto). Para Fácil, en la pregunta sobre tu estilo de juego, elige la 2.ª respuesta, **«II. Gamer»**. Desde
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
3. Pestaña **Instalación**: **Instalar la DLL**, luego **Copiar** la opción de lanzamiento y pegarla una vez en
   Steam (*Propiedades del juego → Opciones de lanzamiento*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Si usas **BhdTool** (u otro mod en `dinput8.dll`), marca *Cargar también dinput8.dll*.
4. **Generar la seed** e iniciar el juego.

Para usar la aplicación en el **modo juego**, haz clic en **Añadir a Steam** abajo en la aplicación (con Steam
cerrado): se añade como juego ajeno a Steam, con sus propias imágenes y sus propios controles (los botones
manejan la aplicación, trackpad derecho = ratón, trackpad izquierdo = desplazamiento). El botón **Salir**, arriba
a la derecha, la cierra correctamente.

**Volver al juego original**: en la aplicación, **Desinstalar la DLL** (en Steam Deck, quita también la opción
de lanzamiento).

## Uso

La aplicación tiene ocho pestañas y un selector de idioma arriba a la derecha («Automático» = idioma del sistema).

- **Instalación** — carpeta del juego, estado del randomizer y de la seed instalada, instalar / actualizar /
  desinstalar la DLL (y la opción de lanzamiento en Steam Deck).
- **Generar una semilla** — con ocho subpestañas:
  - *Personaje y dificultad*: Chris (Muy fácil, Fácil; Normal y Difícil provisionales) o Jill (Muy fácil; Normal y Difícil provisionales); lo que solo
    existe para un personaje solo se muestra con él;
  - *Opciones*: objetos visibles en el suelo, baúl inicial aleatorio;
  - *Armas*: armas aleatorias (con la lista de armas), arma garantizada al inicio, cuchillo inicial aleatorio;
    debajo, la *Cantimplora* (aleatoria, ya llena);
  - *Llaves y objetos de puzle*: llaves y objetos de puzle aleatorios, cada uno con su lista (*Disco MO*
    despliega los 3 discos, *Llave vieja* las 5 llaves viejas); con Jill, una tercera tarjeta: *Botellas vacías
    (V-JOLT)*;
  - *Para los locos*: solo el final garantizado; sin lógica; objetos importantes en el invernadero; bengalas en
    cualquier lugar; emblema dorado mezclado; lanzallamas mezclado (Chris: recoge el objeto del pasillo de la
    roca solo con el lanzallamas, la puerta se cierra detrás de ti); pistola de autodefensa posible al inicio;
  - *Enemigos*: enemigos aleatorios (próximamente);
  - *Puertas*: puertas aleatorias, cada puerta lleva a otra sala (próximamente);
  - *Diversión*: armas extra (Samurai Edge, lanzacohetes o ambos) y cápsula de combustible ya llena;
  - **Generar la seed**, con la seed (o «Al azar») al lado — misma seed + mismas opciones = mismo resultado.
- **Spoiler** — el inventario inicial y la lista completa de cambios en una tabla, en colores según el tipo de
  objeto, con búsqueda y orden, oculta hasta que marques *Mostrar el spoiler*.
- **Pistas** — dónde está cada objeto importante y si cada sala esconde algo; cada casilla queda oculta hasta el
  clic, con barra de búsqueda. Los objetos tienen los mismos colores que en el spoiler.
- **Calidad de vida** — los ajustes de pantalla del juego (resolución, frecuencia de la pantalla, pantalla
  completa / ventana / ventana sin bordes, 30 / 60 / 120 FPS, sincronización vertical; lo que no se aplica al modo
  elegido aparece en gris), luego saltar puertas y cursor oculto. Se aplica la próxima vez que inicies el juego.
- **Archipelago** (beta) — instalar el mundo, crear tu `.yaml`, conectarte (el cliente se inicia con el juego)
  y cómo funciona el baúl a distancia (ver [Archipelago](#archipelago-beta)).
- **Ayudar al proyecto** — modo registro y barras de progreso.
- **Info** — los créditos y un enlace a esta página.

Abajo en la ventana, **Iniciar el juego** lo abre con Steam, y **Añadir a Steam** añade la aplicación a tu
biblioteca de Steam con sus imágenes (cierra Steam antes).

**Mando**: en cuanto tocas un mando, un marco rojo muestra el elemento elegido. Cruceta o stick izquierdo para
moverte, **A** para confirmar (abrir una lista desplegable y luego A para elegir), **B** para cancelar, **LT / RT**
para cambiar de pestaña, **LB / RB** para las subpestañas, stick derecho para desplazarte; LT / RT y LB / RB
aparecen a cada lado de las pestañas. Mover el ratón vuelve al modo ratón.

### Compatibilidad

- **BhdTool**: compatible (usa `dinput8.dll`, el randomizer usa `xinput1_4.dll`).
- **Otro mod que instale un `xinput1_4.dll`**: incompatible. La aplicación lo detecta y nunca lo toca.

## Mods recomendados

Saltar puertas, ventana sin bordes, 120 FPS y cursor oculto ya están integrados en el randomizer (pestaña
**Calidad de vida**): ya no hace falta un mod de comodidad aparte.

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaura los
2500 fondos del juego, los escenarios prerrenderizados por los que se mueve el personaje: mucho más detalle y
una imagen más limpia, a la resolución original del juego. Instalación: copia su carpeta `nativePC` en la carpeta
del juego y reemplaza los archivos.

## Ayudar al proyecto

El randomizer solo mezcla objetos ya **registrados**. Cualquiera puede ayudar jugando:

1. Pestaña **Ayudar al proyecto** → marca el **modo registro** (DLL instalada).
2. Empieza una **partida nueva**.
3. Visita salas sin recoger nada; quédate unos 2 segundos en cada una.
4. Abre el registro (botón **Abrir el registro**) y adjúntalo a un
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
- 🏅 **Gran beta tester**: **Nefer** (Quentin B) — pruebas beta y gran parte del registro de objetos
- **Pruebas y registro de objetos**: **Nico** (De Oliveira Gomes Nicolas) — «Number One Chris Fan» 👊
- **Pruebas y registro de objetos**: **Arver** (Arnaud L.)
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nombres y conexiones de las salas, el salto de puertas de la pestaña *Calidad de vida*, gran ayuda para los registros. La corrección del sonido del ascensor del laboratorio viene del mod Door Skip de FluffyQuack.
- **[Archipelago](https://archipelago.gg)**: el randomizer multijuego que permite jugar en multimundo. **ARCtool** (FluffyQuack) sirvió para explorar los archivos del juego.
- Inspirado en randomizers de la comunidad (BioRand, el antiguo randomizer de Benn Powell). Las dificultades provisionales usan los datos de objetos del randomizer de Benn Powell.

## Licencia

GPLv3 — ver [LICENSE](../LICENSE).
