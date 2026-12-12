# Resident Evil HD Remaster Randomizer (PC / Steam)

🌐 **English** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

**[⬇ Download the latest version](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
[Report a problem](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

The randomizer **moves the game's items around**: ammo, herbs, ink ribbons… are no longer where you
expect them, and every new game plays differently. The new item shows up directly on the floor and in the
preview before pickup.

Each shuffle has a number, the **seed**. The same seed always gives exactly the same shuffle: share the
number and a friend can play the same game as you, each on their own PC or Steam Deck, to compare times
or strategies.

> Unofficial **fan project**, not affiliated with Capcom. No game files are included: you need to own
> [Resident Evil HD Remaster on Steam](https://store.steampowered.com/app/304240/).

## In short

- **Items change places**: ammo, herbs, ink ribbons, daggers… and, if you want, **keys and puzzle items**
  too, with logic that keeps the game always completable.
- **A simple app**: install the randomizer, choose your options, generate a seed, and you're ready. One
  click brings back the original game.
- **Nothing else to install**: a small DLL loads with the game and does the work. No game file is modified.
- **Quality of Life**: door skip, borderless window, 120 FPS, hidden mouse cursor and the game's display
  settings, built in; plus **Launch the game** and **Add to Steam** buttons (with its own Steam artwork).
- **Chris and Jill**: Chris in Very Easy and Easy, Jill in Very Easy, in a new game and in *Once Again*; Normal
  and Hard will come after they are surveyed.
- **Windows and Steam Deck**: a Windows app, and a native Linux app for the Steam Deck. The app can be
  used with a **controller** (and with the trackpads on Steam Deck).
- **9 languages**: English, French, German, Italian, Japanese, Spanish, Portuguese, Russian and Chinese (system language
  by default).
- **Community project**: every player can help survey the game's items with the built-in survey mode.
- **Archipelago (beta)**: play Resident Evil HD Remaster in an [Archipelago](https://archipelago.gg) multiworld,
  with other players and other games (see [Archipelago](#archipelago-beta)).

## Screenshots

<p align="center"><img src="../images/avant_apres.gif" alt="Same room in the original game and with the randomizer: the dagger on the table becomes a green herb and the shotgun on the wall becomes a handgun magazine" width="640"><br><sub>Same room, original game then randomizer: the dagger on the table is now a green herb, and the shotgun hanging on the wall is replaced by a handgun magazine — visible right away, no need to pick them up</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Generate a seed: keys and puzzle items" width="420"><br><sub>Generate a seed: keys and puzzle items</sub></td>
<td align="center"><img src="../images/appli_installation_en.png" alt="Installation: the DLL in one click" width="420"><br><sub>Installation: the DLL in one click</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_difficulte_en.png" alt="Character and difficulty: which answer to pick in the game" width="420"><br><sub>Character and difficulty: which answer to pick in the game</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler: the full list of changes" width="420"><br><sub>Spoiler: the full list of changes</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_options_en.png" alt="For the crazy ones: ending guaranteed only, no logic, greenhouse, signal rockets anywhere, golden emblem" width="420"><br><sub>For the crazy ones: ending guaranteed only, no logic, greenhouse, signal rockets anywhere, golden emblem</sub></td>
<td align="center"><img src="../images/appli_armes_en.png" alt="Weapons: random weapons, starting weapon and knife, fuel canteen" width="420"><br><sub>Weapons: random weapons, starting weapon and knife, fuel canteen</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_indices_en.png" alt="Hints: reveal one clue at a time" width="420"><br><sub>Hints: reveal one clue at a time</sub></td>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Quality of Life: display settings, door skip, hidden cursor" width="420"><br><sub>Quality of Life: display settings, door skip, hidden cursor</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: status bar, connection and a reminder of the remote item box" width="420"><br><sub>Archipelago: status bar, connection and a reminder of the remote item box</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, In game: how the remote item box works and its keys" width="420"><br><sub>Archipelago, In game: how the remote item box works and its keys</sub></td>
</tr>
</table>

## Status: version 0.9.9.3.9

| Supported | Coming |
|---|---|
| **Chris, Very Easy and Easy** (whole game surveyed, laboratory included; Very Easy by Arver); **Jill, Very Easy** (whole game surveyed by Nefer; keys logic adapted: lock pick, lighter, grenade launcher; empty V-JOLT bottles option, random or always before Plant 42). New game and *Once Again* | Normal and Hard for both (need a survey in game); Jill in Easy (needs a survey) |
| 164 placed-item locations: ammo (handgun, shotgun and magnum), green, red and blue herbs, ink ribbons, daggers, flash grenades, self-defense gun, first aid sprays and boxes | — |
| **Random keys** and **random puzzle items** options, **with logic**: the game always stays completable (a key never ends up behind the door it opens). Each key and puzzle item can be ticked or unticked; the 3 MO disks can be chosen one by one. Mansion, courtyard, residence and laboratory, including puzzles (tiger statue, dog collar, grave crests, fish tank, insecticide, slide filter, MO terminals, fuse, fuel capsule…) | The bee specimen and the hookless lure of the fish tank puzzle (the puzzle locks up if they are moved, so they stay in place) |
| **Items visible on the ground**: the new item appears in the room and in the preview before pickup, including items dropped or revealed during the game (dog collar, grave crests), items obtained by examining something (fireplace emblem, fish hook) and items taken during a short scene (fuel capsule machine, Enrico's room); **random starting item box** option (also in *Once Again*); **Closet Key from the start** option | — |
| **Random weapons** option, with a choice of which weapons to shuffle (handgun, shotgun, assault shotgun, magnum; grenade launcher with Jill) and a **guaranteed starting weapon** option (given in the inventory at the start, with its ammo; with Jill, it replaces the starting handgun); **random starting knife** option (you may start with no weapon!); real ground models for the knife (Jill's own knife with Jill), the unlimited Samurai Edge and the unlimited rocket launcher (with Chris and Jill) | The flamethrower as an ordinary weapon, random enemies, random doors |
| **Fuel canteen**: random canteen (always findable) and canteen already filled (2 charges) | — |
| **Fun** section: **bonus weapons** (unlimited Samurai Edge and rocket launcher, each replacing a random item) and **fuel capsule already full** (it explodes if you run, get hit or shoot!). **For the crazy ones**: important items in the greenhouse, **signal rockets anywhere**, **golden emblem shuffled**, **flamethrower shuffled** (Chris: have it on you before picking up the item in the boulder passage, the door closes behind you), **self-defense gun possible at the start** (with the guaranteed starting weapon, the one-bullet self-defense gun counts as a starting weapon: it can be drawn like any weapon, but never lands in place of the knife; if it is not drawn, it can be anywhere else, starting item box included), **ending guaranteed only** (only the ending is checked: some keys or items may never be found) and **no logic** (pure chaos, the game is almost always blocked) | — |
| **Hints** tab: where is each important item (area, then exact room) and does each room hide something, every hint hidden until you click it, with a search bar. **Spoiler** with a colour code by kind of item (keys, puzzle items, weapons, healing, ammo, ink ribbons), weapon ammo spelled out and the starting inventory | — |
| **Quality of Life** tab: **door skip** (no door-opening animations), **borderless window**, **120 FPS** (borderless or windowed), **hidden mouse cursor**, and the game's display settings (resolution, refresh rate, vertical sync); **Launch the game** and **Add to Steam** buttons (non-Steam shortcut with its own artwork and, on Steam Deck, its own controls: right trackpad = mouse, left trackpad = scroll) | — |
| Windows and **Steam Deck** (tested in game under Proton, SD card included); Linux. **Controller support** in the app: D-pad to move, A to confirm, B to cancel, LT / RT to change tabs, LB / RB for sub-tabs, right stick to scroll | — |
| **[Archipelago](#archipelago-beta)** (beta): Chris (Very Easy, Easy) and Jill (Very Easy); the world installs from the app, the `.yaml` uses the solo options, the client starts with the game; other players' items show the Archipelago logo and their real name, received items go to a remote item box; **DeathLink** | Items given by scenes (such as Barry's grenade launcher) |

**Required game version**: the current Steam `bhd.exe` (9,640,360 bytes, SHA-256
`39B840663E4B1A6835C60CBD176E4EE6C21B9197FC2C2DD733F2A7C36A0B429A`). The app checks it; on any other
version the randomizer stays inactive and the game is untouched.

## What's left to do

The randomizer is already playable, but a lot is still planned. Roughly in order:

1. **Other difficulties**: Jill in Easy needs a survey (new game, *II. Gamer*); Normal and Hard
   need a full survey in game, for Chris and Jill (removed until then: their provisional data missed some locations).
2. **[Archipelago](#archipelago-beta)** (beta): a real game with several players, and the items given by
   scenes.
3. **The flamethrower** (Chris only): test the *For the crazy ones* option in game.
4. **Random enemies**: shuffle which enemies appear in each room.
5. **Random doors**: each door leads to a different room than usual.

You can help right now by surveying item locations: see [Help the project](#help-the-project).

## Archipelago (beta)

[Archipelago](https://archipelago.gg) is a multi-game randomizer: the items of your game can end up in other
players' games (and the other way round), each on their own game, at the same time.

<p align="center"><img src="../images/messages_archipelago.gif" alt="In-game messages: items received from and sent to other players, with the game's item icons" width="720"><br><sub>Items received from other players and items you send them appear in the top-left corner, with the game's own item icon — no need to look at the app while playing</sub></p>

**What you need**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 or newer, and the
randomizer app.

### Setting up

1. **Install the world** (`re_hd_remaster.apworld`): in the app's *Archipelago* (*Prepare apworld / yaml*) tab, click **Install the world into
   Archipelago**. You can also do it by hand: the file is in the app's folder and on the release page; put it in
   Archipelago's `custom_worlds` folder. Everyone who generates the multiworld needs it (usually the host).
2. **Create your `.yaml`**: choose your options in the solo tabs (character, difficulty, random weapons, starting weapon, keys and puzzle
   items, flamethrower, flares, dangerous greenhouse, self-defense start,
   random starting knife and item box), enter your player name in the
   *Archipelago* (*Prepare apworld / yaml*) tab, then click **Create my .yaml file**. Send it to the host, who generates the multiworld as
   for any other game.
3. **Connect**: in the *Archipelago* (*Play*) tab, enter the server (address:port), your player name and the password if
   there is one, then click **Enable**. The client then starts by itself **with the game**: no window to keep
   open. On Linux / Steam Deck, the tab gives a launch option to copy into Steam (not tested yet).
4. **Play**: start a **new game** with the character and difficulty of your `.yaml` (see the limits below). The randomized items are placed when you
   enter each room, like in solo mode.

### In game

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="An Archipelago item in game: the Archipelago logo spinning on the floor of the Generator Room" width="480"><br><sub>An item that belongs to another player: the Archipelago logo spins on itself, so it is easy to spot</sub></p>

- **Archipelago items** (items that belong to other players) look like a small Archipelago logo. When you pick
  one up, the game shows the real name of the item and its owner (for example *Map Bombs (Nefer)*); it is sent
  to its owner and never takes a slot in your inventory, even when it is full.
- **Items you receive** go into the **item box**. As no item box can be reached without a key at the start, a
  **remote item box** opens anywhere with the **B** key (keyboard) or **L3 + R3** (both sticks pressed,
  controller), as soon as you have received your first Archipelago item. It is turned off for the rest of the
  game once you enter a room with a real item box (a message tells you). Items wait if the box and the inventory
  are both full.
- **Remote item box keys**: change them in the app's *Archipelago* tab, *In game* sub-tab (applied the next time the game starts).
- **Defense items** you receive (dagger, flash grenade, Jill's lithium battery) go straight into the **tactical arsenal**, like when you
  pick them up.
- **Goal**: reaching the ending tells the server your game is finished.
- **Keys and puzzle items** follow the same logic as solo mode, so the game always stays finishable.
- **Ammo and ink ribbons** you receive stack on the item box slot that already holds them (up to 255 per slot, like the game), instead of making many small piles.
- **DeathLink** (box to tick in the app's *Archipelago* tab): when you die, the other players die; when one of them dies, your character dies as soon as you have control (never during a door or a scene). Death messages are shown in red.

### Limits of the beta

- **Chris**: Very Easy and Easy; **Jill**: Very Easy (her Easy is not surveyed yet). Normal and Hard will come after
  their survey.
- The bonus weapons are not part of Archipelago.

## Survey progress

Percentage of rooms surveyed in a **new game**, for each character and difficulty (see
[Help the project](#help-the-project)). Updated with every version.

<!-- progression-en:debut -->

<img src="../images/progression_en.svg" alt="Survey progress" width="800">

<details><summary>Details (text)</summary>

| Character | Difficulty | Complete rooms | Visited (game in progress) | Items surveyed |
|---|---|---|---|---|
| Chris | Very Easy | 118/118 (100%) | 0 | 260 |
| Chris | Easy | 118/118 (100%) | 0 | 260 |
| Chris | Normal | 0/118 (0%) | 12 | 24 |
| Chris | Hard | 0/118 (0%) | 11 | 24 |
| Jill | Very Easy | 118/118 (100%) | 0 | 258 |
| Jill | Easy | 0/118 (0%) | 0 | 0 |
| Jill | Normal | 0/118 (0%) | 0 | 0 |
| Jill | Hard | 0/118 (0%) | 0 | 0 |

Bonus weapons: 2/2 identified. Updated 2026-12-12.

</details>

<!-- progression-en:fin -->

## Installing

### Windows

1. Download `ResidentEvilHDRemasterRandomizer-v…-windows.zip` from the
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)** and extract it anywhere.
2. Run `Resident Evil HD Remaster Randomizer.exe`. The game folder is found automatically (otherwise: **Browse…**).
3. **Installation** tab: click **Install the DLL** (once). The **Generate a seed** tab unlocks.
4. Choose your options, then **Generate seed** (keep “Install the seed in the game” ticked).
5. Start the game from Steam with the **character and difficulty chosen in the app** (Chris, Easy by default). For Easy, at the question “What is your play style?”, pick the 2nd answer, **“II. Gamer”**. From a cleared save (“Once Again”), pick the difficulty by name. On any other character or difficulty the seed is not applied.

To change seeds: generate a new one, then restart the game.

**Updates**: the app updates itself automatically since **v0.7**. It checks when it starts and every 10
minutes while it stays open (or right away with the ⟳ button).

> **SmartScreen / antivirus**: the exe is not signed (hobby project). Windows may show “Windows protected
> your PC” → *More info* → *Run anyway*. Some antivirus tools may also flag the DLL by mistake: it uses a
> hardware breakpoint (like Cheat Engine) to detect the item being picked up. The full source code is in
> this repository.

### Steam Deck / Linux

The app has a **native Linux** version (no Proton needed for it); the game itself still runs with Proton.

1. In **Desktop Mode**, download `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` and extract it.
2. Double-click `Resident Evil HD Remaster Randomizer` (if needed: right-click → *Properties* → *Permissions* → “Is
   executable”). The game is found in your Steam library, SD card included.
3. **Installation** tab: click **Install the DLL**, then **Copy** the launch option, and paste it once
   in Steam (*game Properties → Launch Options*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   If you use **BhdTool** (or another mod in `dinput8.dll`), tick *Also load dinput8.dll* (ticked
   automatically when it is found): the line becomes `WINEDLLOVERRIDES="xinput1_4=n,b;dinput8=n,b" %command%`.
4. **Generate seed**, then start the game.

To use the app in **Game Mode**, click **Add to Steam** at the bottom of the app (Steam closed): it is added
as a non-Steam game with its own artwork and its own controls (buttons drive the app, right trackpad =
mouse, left trackpad = scroll). The **Quit** button, at the top right, closes it cleanly.

> **Tested and confirmed on Steam Deck**: the DLL works in game under Proton (game installed on the SD
> card). If something goes wrong, the **Open the log** button shows what happened.

**Back to the original game**: in the app, **Uninstall the DLL** (on Steam Deck, also remove the launch
option). “Remove the installed seed” only removes the seed: without a seed, the DLL changes nothing.

## Usage

The app has eight tabs, and a language selector at the top right (“Automatic” = system language, English
otherwise).

- **Installation** — game folder, randomizer and installed seed status, install / update / uninstall the
  DLL (and the launch option on Steam Deck). The app opens here until the DLL is installed and up to date.
- **Generate a seed** — unlocked once the DLL is in place, with eight sub-tabs:
  - *Character and difficulty*: Chris (Very Easy, Easy) or Jill (Very Easy); Normal and Hard show as coming soon; what only exists for one character is only
    shown with that character. The difficulty in two columns, *New game* (answer to the first question:
    I. Old school, II. Gamer, III. Casual) and *Once Again* (game already finished, difficulty picked by name;
    unlocked infinite weapons are not given, use *Bonus weapons* instead), and the *Closet Key from the start*
    option (the key to the costume room is in the item box from the start, and its door works);
  - *Options*: items visible on the ground (ticked by default; unticked, you see the original item until pickup) and random starting item box (ticked by default);
  - *Weapons*: random weapons (ticking it shows the weapon list, including the knife of the spider room; untick those that should stay in place),
    guaranteed starting weapon (given in the inventory, with its ammo; its location gets a random item instead;
    with Jill, it replaces her starting handgun, which goes in its place) and
    random starting knife (the knife ends up elsewhere: without a guaranteed weapon, you may start with no weapon);
    below, the *Fuel canteen* card: random canteen and canteen already filled;
  - *Keys and puzzle items*: random keys and random puzzle items, each with its list (untick an item to leave it
    in place; *MO Disk* unfolds the 3 disks, *Old Key* the 5 old keys), in two cards; with Jill, a third card,
    *Empty bottles (V-JOLT)*: random, or random but always found before Plant 42. The logic keeps the game
    completable;
  - *For the crazy ones*: ending guaranteed only (only the ending is checked) and no logic (pure chaos; both need random keys or puzzle items), important items in the greenhouse (opening the wrong pipe there kills the plants and can destroy the items placed instead of them; unticked, only ordinary items replace the plants), signal rockets anywhere (to call the helicopter at the end, you must first pick up the item lying in their place on the heliport), golden emblem shuffled (in the bar's hidden room you get another item; have the emblem on you when you take it, or you stay locked in), flamethrower shuffled (Chris: picking up the item in the boulder passage closes the door behind you, have the flamethrower on you first) and self-defense gun possible at the start (with the guaranteed starting weapon, the one-bullet self-defense gun counts as a starting weapon: it can be drawn like any weapon, but never lands in place of the knife; if it is not drawn, it can be anywhere else, starting item box included);
  - *Enemies*: random enemies (coming soon);
  - *Doors*: random doors, each door leads to a different room (coming soon);
  - *Fun*: bonus weapons (choose the Samurai Edge, the rocket launcher or both) and fuel capsule already full;
  - **Generate seed**, with the seed (or “Random”) next to it — same seed + same options = same result: writes
    the seed to the `seeds` folder and installs it in the game.
- **Spoiler** — unlocked as soon as there is a seed: the starting inventory, then the full list of changes as a
  table (location, original item, replacement), coloured by kind of item (keys, puzzle items, weapons,
  healing, ammo, ink ribbons, defense items, left in place), with search and sorting, hidden until you tick
  *Show spoiler*.
- **Hints** — unlocked with the spoiler: where each important item is (area, then exact room) and whether each
  room hides something; each cell stays hidden until you click it, with a search bar. Items use the same
  colours as the spoiler.
- **Quality of Life** — the game's display settings (resolution, refresh rate, full screen / windowed /
  borderless window, 30 / 60 / 120 FPS, vertical sync; what does not apply to the chosen mode is greyed out),
  then door skip and hidden mouse cursor. Applied the next time the game starts.
- **Archipelago** (beta) — install the world, create your `.yaml`, connect (the client starts with the game), and
  how the remote item box works (see [Archipelago](#archipelago-beta)).
- **Help the project** — survey mode and the progress bars (see below).
- **Info** — the credits (author, top beta testers in a golden card, testers, thanks) and a link to this page.

At the bottom of the window, **Launch the game** starts it through Steam, and **Add to Steam** adds the app to
your Steam library with its artwork (close Steam first).

Options marked “coming soon” (enemies, doors…) are visible but greyed out.

**Controller**: as soon as you touch a controller, a red frame shows the selected element. D-pad or left
stick to move, **A** to confirm (open a drop-down list, then A to choose), **B** to cancel, **LT / RT** to
change tabs, **LB / RB** for sub-tabs, right stick to scroll; LT / RT and LB / RB are shown on each side of
the tabs. Moving the mouse goes back to mouse mode.

### Compatibility

- **BhdTool**: compatible (it uses `dinput8.dll`, the randomizer uses `xinput1_4.dll`).
- **Another mod that installs an `xinput1_4.dll`**: incompatible. The app detects it and never touches it.

## Recommended mods

Optional mods that make the game nicer to play with the randomizer. None of them is required.

Door skip, borderless window, 120 FPS and hidden cursor are now built into the randomizer (**Quality of
Life** tab): no need for a separate comfort mod anymore.

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restores all
2,500 of the game's backgrounds, the pre-rendered rooms your character walks through: much more detail and a
cleaner picture, at the game's original resolution. Install: copy its `nativePC` folder into the game folder
and overwrite the files.

## Help the project

The randomizer only shuffles items that have already been **surveyed**. Anyone can help by playing:

1. **Help the project** tab → tick **Survey mode** (DLL installed).
2. Start a **new game**: items already picked up no longer exist in memory.
3. Visit rooms without picking anything up; stay about 2 seconds in each. The DLL records the items in
   the game log (small stutter of about 0.3 s when entering a room).
4. Open the log (**Open the log** button) and attach it to an
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), stating your character and difficulty.

**Tip: [BhdTool](https://github.com/eleval/BhdTool) saves a lot of time.** This tool by eleval, made for speedrun practice, is
installed by copying its `dinput8.dll` (and `rooms.json`) into the game folder; it works alongside the
randomizer. In game, **F5** opens its menu:
- its tool to **jump to any room** lets you go around the mansion in a few minutes in survey mode (still
  stay about 2 seconds in each room);
- **Door Skip** removes the door-opening animations.

On Steam Deck, also tick *Also load dinput8.dll* under the app's launch option.

Translations were made for the project: if you speak one of the 9 languages and spot a mistake, please
report it too (texts are in `Randomizer/textes.py`).

## Reporting a problem

Open an [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) and attach `randomizer_journal.txt`
(**Open the log** button), with the seed, options, platform (Windows or Steam Deck) and what happened.

## For developers

### How it works

- **The app** (`Randomizer/application.py`, Python + Tk) builds a seed from the spreadsheet
  `donnees_randomizer_RE1.xlsx` (locations surveyed in game) and writes it to the game folder as
  `randomizer_seed.lua`. All the logic is in `generateur_seed.py`, also usable from the command line.
- **The DLL** (`DLL/randomizer.c`) poses as `xinput1_4.dll` and forwards every controller function to the
  real Windows DLL. It sets a **hardware breakpoint** on `bhd.exe+1512ED` (where the picked-up item is
  read) and, if the location is in the seed, replaces the item id and quantity. A location is identified
  by its room and its **fingerprint**: the 4 corners (x, z) of its pick-up area, identical on every PC.
- **Survey mode** (`Releve=1` in `randomizer.ini`) finds the placed items in memory when entering each
  room, using their signature (`00C233F4` / `00C2286C`), without picking anything up.
- `bhd.exe` is protected by SteamStub (code encrypted on disk): the DLL never modifies the files, only the
  game's memory, always after checking the original bytes, and goes idle on any other game version.

### Repository contents

```
donnees_randomizer_RE1.xlsx   data: rooms, items, locations, surveyed rooms, bonus
DLL/                          the DLL (randomizer.c, xinput1_4.def) and its build scripts
Randomizer/
  application.py              the app (8 tabs, 9 languages)
  mise_a_jour.py              automatic update from the GitHub Releases
  noms_jeu.py                 official item names, read from the installed game's texts
  generateur_seed.py          seed generation (also command line)
  logique_cles.py             keys and puzzle items logic (door map, puzzles, assumed fill)
  modeles_sol.py              builds the ground models (knife, unlimited weapons) from the installed game's files
  qualite_vie.py              Quality of Life tab: the game's display settings (config.ini)
  steam_raccourci.py          “Add to Steam” button (non-Steam shortcut, artwork, Steam Deck controls); creer_art_steam.py draws the artwork
  manette.py                  reads the controller (XInput on Windows, evdev on Linux)
  navigation_manette.py       controller mode of the app; creer_touches_manette.py draws the LT / RT / LB / RB buttons
  manette_steam_deck.vdf      Steam Input configuration installed for the Steam Deck
  icones_jeu.py               item icons for the in-game messages (Archipelago), from the installed game
  importer_journal.py         imports survey logs into the spreadsheet
  progression.py              progress bars of this README
  textes.py                   all translations
  construire_exe.bat / construire_linux.sh, creer_version_exe.py, creer_icone.py, icons
docs/                         the README in other languages and the archives' read-me files
preparer_publication.py       prepares the repository, the Windows zip and the Linux archive
```

### Building

- **Windows** — Python 3 (`pip install openpyxl pyinstaller`) and 32-bit GCC from MSYS2
  (`pacman -S mingw-w64-i686-gcc`):
  ```bat
  DLL\compiler.bat
  Randomizer\construire_exe.bat
  ```
- **Linux** (or WSL; Ubuntu 22.04 recommended to stay compatible with the Steam Deck) —
  `sudo apt install python3 python3-venv python3-tk gcc-mingw-w64-i686`:
  ```sh
  sh DLL/compiler.sh
  sh Randomizer/construire_linux.sh
  ```
- **Without building**: `python Randomizer/application.py`, or from the command line
  `python Randomizer/generateur_seed.py 12345 --armes-aleatoires --installer`.
- **Importing surveys**:
  `python Randomizer/importer_journal.py journal.txt --personnage Chris --difficulte Facile --nouvelle-partie --ecrire`
  (without `--nouvelle-partie` if the game was already in progress: rooms then only count as visited).

The code, file names and command-line options are in French (the project's working language).

## Credits

- **Author**: **Jojo / Michiyo** (Delage Jordan) — [GitHub profile](https://github.com/Michiy0).
- 🏅 **Top beta tester**: **Nefer** (Quentin B) — beta testing and a big share of the item surveys
- **Testing and item surveys**: **Nico** (De Oliveira Gomes Nicolas) — “Number One Chris Fan” 👊
- **Testing and item surveys**: **Arver** (Arnaud L.)
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): its `rooms.json` provides the room names and connections,
  the door skip of the *Quality of Life* tab comes from it, and the tool is a great help for surveys (see
  [Help the project](#help-the-project)). The lab elevator sound fix of the door skip comes from FluffyQuack's
  Door Skip mod.
- **[Archipelago](https://archipelago.gg)**: the multi-game randomizer that makes multiworld play possible. **ARCtool** (FluffyQuack) helped explore the game's archives.
- Inspired by community randomizers (BioRand, Benn Powell's former randomizer). Benn Powell's item data was compared with our surveys.

## License

GPLv3 — see [LICENSE](../LICENSE).
