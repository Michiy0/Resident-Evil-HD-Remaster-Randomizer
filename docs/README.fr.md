# Resident Evil HD Remaster Randomizer (PC / Steam)

[![release](https://img.shields.io/github/v/release/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=release&color=2563eb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) [![License](https://img.shields.io/github/license/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=License&color=0a7bbb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/blob/main/LICENSE) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-0078d6) [![Game](https://img.shields.io/badge/Game-Resident%20Evil%20HD%20Remaster%20%28Steam%29-a01c1c)](https://store.steampowered.com/app/304240/) [![Archipelago](https://img.shields.io/badge/Archipelago-0.6.8%2B-8b5cf6)](https://archipelago.gg) ![Languages](https://img.shields.io/badge/Languages-9-2e8b57) [![Ko-fi](https://img.shields.io/badge/Ko--fi-Soutenir-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/jojo_michiy0)

🌐 [English](README.en.md) · **Français** · [Deutsch](README.de.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

**[⬇ Télécharger la dernière version](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
[Signaler un problème](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

Le randomizer **change la place des objets** du jeu : munitions, herbes, rubans encreurs… ne sont plus là
où tu les attends, et chaque nouvelle partie se joue différemment.

Chaque mélange porte un numéro, la **graine** (ou *seed*). La même graine donne toujours exactement le
même mélange : en partageant ce numéro, un ami peut jouer la même partie que toi, chacun de son côté
(sur son PC ou son Steam Deck), pour comparer vos temps ou vos stratégies.

> Projet de fan, **non officiel**, sans lien avec Capcom. Aucun fichier du jeu n'est inclus : il faut
> posséder [Resident Evil HD Remaster sur Steam](https://store.steampowered.com/app/304240/).

## En bref

- **Les objets changent de place** : munitions, herbes, rubans encreurs, poignards… et, si tu veux, les
  **clés et objets d'énigme** aussi, avec une logique qui garde la partie toujours finissable.
- **On voit le nouvel objet** : il apparaît directement par terre dans le décor et dans l'aperçu avant
  ramassage (option « Objets visibles par terre »).
- **Une application simple** : on installe le randomizer, on choisit ses options, on génère une seed, et
  c'est prêt. Un clic suffit pour revenir au jeu d'origine.
- **Rien d'autre à installer** : une petite DLL se charge avec le jeu et fait le travail. Aucun fichier du jeu
  n'est modifié.
- **Qualité de vie** : saut des portes, fenêtre sans bordure, 90 / 120 images/s, curseur de la souris caché et
  réglages d'affichage du jeu, intégrés ; **passer les logos et la vidéo de lancement** et **passer l'introduction
  de début de partie** (tu commences dans la salle à manger, prêt à jouer, en quelques secondes) ; plus des boutons
  **Lancer le jeu** et **Ajouter à Steam**.
- **Chris et Jill** : Chris en Très facile, Facile et Normal, Jill en Très facile, Facile et Normal, en nouvelle partie et en
  *Une fois de plus* ; Expert pour les deux en *Une fois de plus* (le seul moyen que le jeu propose).
- **Windows et Steam Deck** : application Windows, application Linux native, et une **application Steam Deck**
  faite pour la manette et le mode Jeu.
- **9 langues** : français, anglais, allemand, italien, japonais, espagnol, portugais, russe et chinois (langue du système
  par défaut).
- **Projet communautaire** : chaque joueur peut aider à relever les ennemis du jeu, grâce à un mode relevé
  intégré, ou signaler un problème.
- **Tracker et sons** : un tracker en jeu avec carte, grille des objets et
  menu de réglages, et les musiques et bruitages du jeu mélangés ou remplacés par les tiens.
- **Archipelago (bêta)** : joue à Resident Evil HD Remaster dans une partie [Archipelago](https://archipelago.gg)
  multi-mondes, avec d'autres joueurs et d'autres jeux (voir [Archipelago](#archipelago-bêta)).

## Aperçu

<p align="center"><img src="../images/avant_apres.gif" alt="La même pièce dans le jeu d'origine et avec le randomizer : le poignard sur la table devient une herbe verte et le fusil du mur devient un chargeur de pistolet" width="640"><br><sub>La même pièce, jeu d'origine puis randomizer : le poignard sur la table est devenu une herbe verte, et le fusil à pompe accroché au mur est remplacé par un chargeur de pistolet — visibles tout de suite, sans avoir à les ramasser</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_fr.png" alt="Générer une seed : personnage, difficulté et la tuile « Votre seed »" width="420"><br><sub>Générer une seed : personnage, difficulté et la tuile « Votre seed »</sub></td>
<td align="center"><img src="../images/appli_accueil_fr.png" alt="Accueil : le jeu, la DLL, puis une seed" width="420"><br><sub>Accueil : le jeu, la DLL, puis une seed</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_cles_fr.png" alt="Clés et objets d'énigme, listes dépliées" width="420"><br><sub>Clés et objets d'énigme, listes dépliées</sub></td>
<td align="center"><img src="../images/appli_spoiler_fr.png" alt="Spoiler : la liste complète des changements" width="420"><br><sub>Spoiler : la liste complète des changements</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_chaos_fr.png" alt="Chaos : les options dangereuses, risques expliqués, puis le fun" width="420"><br><sub>Chaos : les options dangereuses, risques expliqués, puis le fun</sub></td>
<td align="center"><img src="../images/appli_indices_fr.png" alt="Indices : un indice à la fois" width="420"><br><sub>Indices : un indice à la fois</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_qualite_fr.png" alt="Qualité de vie : réglages d'affichage, saut des portes, curseur caché" width="420"><br><sub>Qualité de vie : réglages d'affichage, saut des portes, curseur caché</sub></td>
<td align="center"><img src="../images/appli_archipelago_fr.png" alt="Archipelago : les trois étapes (créer son fichier, l'envoyer à l'hôte, rejoindre la partie)" width="420"><br><sub>Archipelago : les trois étapes (créer son fichier, l'envoyer à l'hôte, rejoindre la partie)</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_portes_fr.png" alt="Portes aléatoires : trois niveaux, et chaque option expliquée" width="420"><br><sub>Portes aléatoires : trois niveaux, et chaque option expliquée</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_fr.png" alt="Archipelago, En jeu : fonctionnement de la malle à distance et ses touches" width="420"><br><sub>Archipelago, En jeu : fonctionnement de la malle à distance et ses touches</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="../images/appli_sons_fr.png" alt="Sons et musiques : les sons du jeu mélangés, ou les tiens" width="420"><br><sub>Sons et musiques : les sons du jeu mélangés, ou les tiens</sub></td>
</tr>
</table>

## État : version 0.9.15.2

| Pris en charge | À venir |
|---|---|
| **Chris, Très facile, Facile et Normal** (tout le jeu relevé, laboratoire compris ; Très facile par Arver, Normal par Nefer) ; **Chris, Expert** (*Une fois de plus* seulement, tout le jeu relevé par Nico) ; **Jill, Très facile et Normal** (tout le jeu relevé par Nefer ; logique des clés adaptée : crochet, briquet, lance-grenades ; option bouteilles vides du V-JOLT, aléatoires ou toujours avant la Plante 42) ; **Jill, Facile** (tout le jeu relevé par Arver) ; **Jill, Expert** (*Une fois de plus* seulement, tout le jeu relevé par Nico). Nouvelle partie et *Une fois de plus* | — |
| Environ 260 emplacements d'objets posés par difficulté : munitions (pistolet, fusil et Magnum), herbes vertes, rouges et bleues, rubans encreurs, poignards, grenades aveuglantes, pistolet d'autodéfense, sprays et trousses de premiers secours | — |
| Options **clés aléatoires** et **objets d'énigme aléatoires**, **avec logique** : la partie reste toujours finissable (une clé ne se retrouve jamais derrière la porte qu'elle ouvre). Chaque clé et chaque objet d'énigme se coche ou se décoche ; les 3 disques MO se choisissent un par un. Manoir, cour, résidence et laboratoire, énigmes comprises (statue du tigre, collier du chien, symboles de la tombe, aquarium, insecticide, filtre à diapos, terminaux MO, fusibles, capsule de carburant…) | Le spécimen d'abeille et le leurre sans hameçon de l'énigme de l'aquarium (l'énigme se bloque s'ils sont déplacés : ils restent à leur place) |
| **Objets visibles par terre** : le nouvel objet s'affiche dans le décor et dans l'aperçu avant ramassage, y compris les objets lâchés ou révélés pendant la partie (collier du chien, symboles de la tombe), les objets obtenus en examinant quelque chose (emblème de la cheminée, hameçon) et ceux pris pendant une petite scène (machine de la capsule, salle d'Enrico) ; option **malle de départ aléatoire** (aussi en *Une fois de plus*) ; option **clé du placard dès le départ** | — |
| Option **armes aléatoires**, avec le choix des armes à mélanger (pistolet, fusil, fusil d'assaut, Magnum ; lance-grenades avec Jill) et option **arme garantie au départ** (donnée dans l'inventaire au début, avec ses munitions ; avec Jill, elle remplace le pistolet de départ) ; option **couteau de départ aléatoire** (on peut commencer sans arme !) ; vrais modèles au sol (avec Chris et Jill) pour le couteau (celui de Jill avec Jill), le Samurai Edge illimité et le lance-roquettes illimité | — |
| **Ennemis aléatoires** (alpha, Windows, Linux et Steam Deck) : dans une vingtaine de pièces, les ennemis ordinaires sont remplacés. Choix des familles, une barre de fréquence par ennemi, nombre de Tyrants et de Lisa Trevor ; les boss et les ennemis des scènes restent en place. Les fichiers des ennemis sont extraits de ton propre jeu en un clic. Aussi dans Archipelago (alpha) : chaque joueur qui a cette option extrait les fichiers sur son propre ordinateur | |
| **Portes aléatoires** (alpha, Windows, Linux et Steam Deck) : chaque porte mène vers une autre pièce, dans tout le jeu, et une porte ramène toujours là d'où on vient. Trois niveaux (Facile, Normal, Difficile), et des options : **serrures aléatoires**, **pièce de départ aléatoire**, **porte de la salle des costumes**, **malle n'importe où au début** (jusqu'à la première vraie malle), **digicode de la salle médicale déjà ouvert** et, avec Chris, **sauver Rebecca sans compte à rebours**. La logique garde la partie finissable ; vérifié par calcul, pas encore fini en jeu | Archipelago |
| **Retirer des objets** : les soins, les munitions, les rubans encreurs ou les objets de défense peuvent être retirés, d'autres objets ordinaires prennent leur place. **Pistolet d'autodéfense partout** (Chaos) : les familles choisies deviennent des pistolets à une seule balle. Les deux marchent aussi en Archipelago | — |
| **Gourde** : gourde aléatoire (toujours trouvable) et gourde remplie au ramassage (2 charges) | — |
| Onglet **Chaos**, en deux parties. **Fun** : **armes bonus** (Samurai Edge et lance-roquettes illimités, chacun à la place d'un objet au hasard). **Dangereux** : **capsule de carburant pleine au ramassage** (elle explose si on court, si on se fait attaquer ou si on tire !), objets importants dans la serre, **fusées de signalisation n'importe où**, **emblème doré mélangé**, **lance-flammes mélangé** (Chris : l'avoir sur soi avant de ramasser l'objet du passage du rocher, la porte se referme derrière soi), **pistolet d'autodéfense au départ possible** (avec l'arme garantie, le pistolet d'autodéfense, une seule balle, compte comme une arme de départ : il peut sortir comme une arme, mais jamais à la place du couteau ; s'il n'est pas tiré, il peut être n'importe où ailleurs, malle de départ comprise), **zombie très dangereux (Forest)** (le zombie bonus couvert de grenades : lui tirer dessus = game over immédiat ; retiré sinon, même si tu as débloqué le bonus), **fin garantie seulement** (seule la fin est vérifiée : des clés ou objets peuvent rester introuvables) et **sans logique** (hasard pur, la partie est presque toujours bloquée) | — |
| Onglet **Indices** : où est chaque objet important (zone, puis pièce exacte) et si chaque pièce cache quelque chose, chaque indice caché jusqu'au clic, avec une barre de recherche. **Spoiler** avec un code couleur par type d'objet (clés, objets d'énigme, armes, soins, munitions, rubans), munitions des armes écrites en toutes lettres et inventaire de départ | — |
| Onglet **Qualité de vie** : **saut des portes** (plus d'animation d'ouverture), **fenêtre sans bordure**, **90 / 120 images/s** (sans bordure ou fenêtré), **curseur de la souris caché**, **passer les logos et la vidéo de lancement** (écran titre direct), **passer l'introduction de début de partie** (Chris et Jill : plus de vidéo d'arrivée, plus de scènes dans le hall, plus de scène de Barry ; tu commences dans la salle à manger, prêt à jouer), et réglages d'affichage du jeu (résolution, fréquence de l'écran, synchronisation verticale) ; boutons **Lancer le jeu** et **Ajouter à Steam** (raccourci hors Steam avec ses propres images et, sur Steam Deck, ses propres contrôles : pad droit = souris, pad gauche = défilement) | — |
| **Sons et musiques** : musiques, ambiances et bruitages du jeu mélangés, ou remplacés par tes fichiers ; packs de sons à partager | — |
| **Interface en jeu** : tracker sur la carte du jeu, grille des objets importants, plan de la pièce, messages et menu de réglages (voir [Interface en jeu et tracker](#interface-en-jeu-et-tracker)) | — |
| Windows et **Steam Deck** (testé en jeu sous Proton, carte SD comprise) ; Linux. **Application Steam Deck** : plein écran, faite pour la manette et le mode Jeu, se met à jour toute seule (voir [Application Steam Deck](#application-steam-deck)) | — |
| **[Archipelago](#archipelago-bêta)** (bêta) : Chris (Très facile, Facile, Normal, Expert en *Une fois de plus*) et Jill (Très facile, Facile, Normal, Expert en *Une fois de plus*) ; le monde s'installe depuis l'appli (qui indique s'il est à jour), le `.yaml` a sa propre fenêtre d'options, le client démarre avec le jeu ; les objets des autres joueurs ont le logo Archipelago et leur vrai nom, les objets reçus vont dans une malle à distance ; objets examinés (emblèmes, hameçon, joyaux, emblème doré), insecticide et armes bonus mélangés aussi ; arrivées et départs des joueurs annoncés en jeu ; **DeathLink** avec des messages de mort au hasard | Objets donnés par des scènes (comme le lance-grenades de Barry) |

**Version du jeu requise** : la version Steam actuelle de `bhd.exe` (9 640 360 octets, SHA-256
`39B840663E4B1A6835C60CBD176E4EE6C21B9197FC2C2DD733F2A7C36A0B429A`). L'application le vérifie ; sur une
autre version, le randomizer se met en veille et le jeu reste intact.

## Ce qu'il reste à faire

Le randomizer est déjà jouable, mais il reste beaucoup de choses prévues. À peu près dans l'ordre :

1. **[Archipelago](#archipelago-bêta)** (bêta) : les objets donnés par des scènes.
2. **Le lance-flammes** (Chris seulement) : tester en jeu l'option de l'onglet *Chaos*.
3. **Ennemis aléatoires** (alpha) : finir les relevés des ennemis, et les essayer dans Archipelago.
4. **Portes aléatoires** (alpha) : finir des parties entières avec, puis les ajouter à Archipelago.

Tu peux aider dès maintenant en relevant les ennemis : voir [Aider le projet](#aider-le-projet).

## Archipelago (bêta)

[Archipelago](https://archipelago.gg) est un randomizer multi-jeux : les objets de ta partie peuvent se retrouver
dans le jeu d'autres joueurs (et inversement), chacun sur son propre jeu, en même temps.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Messages en jeu : objets reçus et envoyés aux autres joueurs, avec les icônes d'objets du jeu" width="720"><br><sub>Les objets reçus des autres joueurs et ceux que tu leur envoies s'affichent en haut à gauche, avec l'icône de l'objet du jeu — pas besoin de regarder l'appli pendant la partie</sub></p>

**Ce qu'il faut** : [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 ou plus, et
l'application du randomizer.

### Mise en place

L'onglet *Archipelago* de l'appli montre trois étapes, cochées en vert une fois faites :

1. **Crée ton fichier de joueur** : clique sur **Créer mon fichier .yaml**. Une fenêtre s'ouvre avec tout ce que contient le fichier : nom de
   joueur, personnage, difficulté et les options qui existent dans Archipelago. Un départ rapide (Découverte, Classique, Chaos) ou **Copier mes
   options solo** les remplit pour toi. Ces choix sont à part du mode solo, et gardés. Clique sur **Générer mon .yaml**.
2. **Envoie-le à l'hôte** : **Montrer mon fichier** ouvre son dossier. Si l'hôte, c'est toi, clique sur **C'est moi l'hôte** : le bouton installe le
   monde (`re_hd_remaster.apworld`) dans Archipelago, avec la marche à suivre pour créer la partie. À la main : le fichier est sur la page des
   versions, à mettre dans le dossier `custom_worlds` d'Archipelago.
3. **Rejoins la partie** : indique le serveur (adresse:port) et le mot de passe s'il y en a un (ton nom est déjà rempli), puis **Activer**. Le
   client démarre ensuite tout seul **avec le jeu** : aucune fenêtre à garder ouverte. Sous Linux / Steam Deck, l'onglet donne une option de
   lancement à copier dans Steam (pas encore testée).
4. **Jouer** : commence une **nouvelle partie** avec le personnage et la difficulté de ton `.yaml`.

### En jeu

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="Un objet Archipelago en jeu : le logo Archipelago qui tourne sur le sol de la salle du générateur" width="480"><br><sub>Un objet qui appartient à un autre joueur : le logo Archipelago tourne sur lui-même pour bien le repérer</sub></p>

- **Objets Archipelago** (ceux des autres joueurs) : un petit logo Archipelago. Au ramassage, le jeu affiche le vrai
  nom de l'objet et son propriétaire (par exemple *Map Bombs (Nefer)*) ; il part chez son propriétaire et ne prend
  jamais de case dans l'inventaire, même plein.
- **Objets reçus** : ils arrivent dans la **malle**. Comme aucune malle n'est accessible sans clé au début, une
  **malle à distance** s'ouvre n'importe où avec la touche **B** (clavier) ou **L3 + R3** (les deux sticks
  enfoncés, manette), dès le premier objet reçu. Elle se coupe pour toute la partie dès que tu entres dans une
  pièce qui a une vraie malle (un message le dit).
- **Touches de la malle à distance** : change-les dans l'onglet *Archipelago* de l'application, sous-onglet *Touches en jeu* (prises en compte au prochain lancement du jeu).
- **Objets de défense** reçus (poignard, grenade aveuglante, batterie au lithium de Jill) : directement dans
  l'**Arsenal tactique**, comme au ramassage.
- **Objectif** : atteindre la fin prévient le serveur que ta partie est terminée.
- **Clés et objets d'énigme** : même logique que le mode solo, la partie reste toujours finissable.
- Les **munitions et rubans encreurs** reçus s'ajoutent à la case de la malle qui en contient déjà (jusqu'à 255 par case, comme le jeu), au lieu de faire plein de petits tas.
- **L'adresse du serveur a changé ?** Ouvre le menu en jeu (**F1**, ou **LB + RB + Start**), page *Archipelago* : déconnecte-toi, change l'adresse, le nom ou le mot de passe, puis reconnecte-toi, au clavier ou à la manette. On peut aussi s'y connecter sans avoir activé Archipelago dans l'appli (nouveau, pas encore essayé en jeu).
- **DeathLink** (case à cocher dans l'onglet *Archipelago* de l'appli) : quand tu meurs, les autres joueurs meurent ; quand l'un d'eux meurt, ton personnage meurt dès que tu as la main (jamais pendant une porte ou une scène). Les messages de mort sont en rouge.

### Limites de la bêta

- **Chris** : Très facile, Facile, Normal et Expert (*Une fois de plus*) ; **Jill** : Très facile, Facile, Normal et Expert
  (*Une fois de plus*).
- L'option **Sans logique** ne fait pas partie d'Archipelago.

## Installation

### Quel fichier télécharger ?

Tout est sur la page **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)**. Choisis un seul fichier :

| | Appli complète | Appli simplifiée |
|---|---|---|
| **Windows** | `ResidentEvilHDRemasterRandomizer-v…-windows.zip` | `ResidentEvilHDRemasterRandomizer-v…-windows-simple.zip` |
| **Linux** | `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` | `ResidentEvilHDRemasterRandomizer-v…-linux-simple.tar.gz` |
| **Steam Deck** (alpha) | — | `ResidentEvilHDRemasterRandomizer-v…-steamdeck.tar.gz` |

⚠️ L'appli Steam Deck est en **ALPHA** : ses nouveautés n'ont pas encore été testées sur une vraie Steam Deck.

Le randomizer est exactement le même dans les deux. L'appli complète a en plus des thèmes de saison, une musique de fond et des animations ; l'appli simplifiée n'en a pas. Chacune se met à jour avec ses propres fichiers. L'appli Steam Deck n'a qu'une seule version : elle n'a ni thèmes, ni musique, ni animations. `re_hd_remaster.apworld` ne sert qu'à installer le monde Archipelago à la main.

### Windows

1. Télécharge `ResidentEvilHDRemasterRandomizer-v…-windows.zip` dans les **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)**
   et extrais-le où tu veux.
2. Lance `Resident Evil HD Remaster Randomizer.exe`. Le dossier du jeu est trouvé automatiquement (sinon : **Parcourir…**).
3. Page **Accueil** : clique **Installer la DLL** (une seule fois). La page **Générer une seed**
   se débloque.
4. Choisis tes options, puis **Générer la seed** (laisse cochée « Installer la seed dans le jeu »).
5. Lance le jeu depuis Steam avec le **personnage et la difficulté choisis dans l'application** (Chris, Facile par défaut). Pour le Facile, à la question « Quel est votre style de jeu ? », choisis la 2e réponse, **« II. Gamer »** (Normal : **« I. Old school »**). Depuis une sauvegarde de jeu terminé (« Une fois de plus »), choisis la difficulté par son nom. Avec un autre personnage ou une autre difficulté, la seed ne s'applique pas.

Pour changer de seed : en générer une nouvelle, puis relancer le jeu.

### Mises à jour

L'application se met à jour automatiquement. Elle vérifie au démarrage, puis toutes les
10 minutes tant qu'elle reste ouverte (ou tout de suite avec le bouton ⟳).

> **SmartScreen / antivirus** : l'exe n'est pas signé (projet amateur). Windows peut afficher « Windows a
> protégé votre ordinateur » → *Informations complémentaires* → *Exécuter quand même*. Certains antivirus
> peuvent aussi signaler la DLL par erreur : elle utilise un point d'arrêt matériel (comme Cheat Engine)
> pour repérer l'objet ramassé. Tout le code source est dans ce dépôt.

### Steam Deck / Linux

L'application existe en version **Linux native** (pas besoin de Proton pour elle) ; le jeu, lui, tourne
toujours avec Proton.

1. En **mode Bureau**, télécharge `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` et extrais-le.
2. Double-clique sur `Resident Evil HD Remaster Randomizer` (si besoin : clic droit → *Propriétés* → *Permissions* →
   « Est exécutable »). Le jeu est trouvé dans la bibliothèque Steam, carte SD comprise.
3. Page **Accueil** : clique **Installer la DLL**, puis **Copier** l'option de lancement, et
   colle-la une fois dans Steam (*Propriétés du jeu → Options de lancement*) :
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Si tu utilises **BhdTool** (ou un autre mod en `dinput8.dll`), coche *Ajouter dinput8.dll* (cochée d'office
   s'il est détecté) : la ligne devient `WINEDLLOVERRIDES="xinput1_4=n,b;dinput8=n,b" %command%`.
4. **Générer la seed**, puis lance le jeu.

Facultatif : lance `sh install.sh` dans le dossier extrait pour mettre l'application dans le menu des applications
(sans `sudo` ; `uninstall.sh` l'enlève).

Pour utiliser l'application en **mode Jeu**, clique sur **Ajouter à Steam** en bas de l'application (Steam
fermé) : elle est ajoutée comme jeu hors Steam, avec ses propres images et ses propres contrôles (les boutons
pilotent l'appli, pad droit = souris, pad gauche = défilement). Le bouton **Quitter**, en haut à droite, la
ferme proprement.

> **Testé et confirmé sur Steam Deck** : la DLL fonctionne dans le jeu sous Proton (jeu installé sur la
> carte SD). En cas de souci, le bouton **Ouvrir le journal** montre ce qui s'est passé.

### Application Steam Deck

> ⚠️ **ALPHA** : elle a été essayée sur peu de Steam Deck, et ses nouveautés sur aucune pour l'instant. Si quelque chose ne marche pas, utilise l'application
> Linux ci-dessus (mode Bureau) et [signale le problème](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues).

Une application à part, faite **uniquement pour la manette et le mode Jeu** : plein écran 1280 × 800, croix ou stick
pour se déplacer, **A** pour valider, **B** pour revenir, **LB / RB** pour changer de page, **LT / RT** pour changer d'onglet, **Start** pour
le menu.
Mêmes pages que l'application PC (Accueil, Générer, Ma seed, Qualité de vie, Archipelago) et mêmes seeds. La page **Sons** mélange les musiques et
les bruitages du jeu ; choisir les sons un par un et ajouter ses propres fichiers restent sur l'application PC (ou l'application Linux en mode Bureau).

1. En **mode Bureau**, télécharge `ResidentEvilHDRemasterRandomizer-v…-steamdeck.tar.gz` sur la
   [dernière version](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) et extrais-le.
2. Rends `Resident Evil HD Remaster Randomizer Deck` exécutable (clic droit → *Propriétés* → *Permissions*).
3. Ouvre-le, puis **Accueil → Ajouter à Steam** : l'application ferme Steam, s'ajoute à ta bibliothèque avec ses
   images, puis rouvre Steam. Ne déplace plus le fichier ensuite.
4. De retour en **mode Jeu**, lance-la depuis ta bibliothèque. Sur l'**Accueil**, installe la DLL et lis l'option
   de lancement à mettre une fois dans Steam (la même ligne que ci-dessus).

**Mises à jour** : l'Accueil prévient quand une nouvelle version existe ; **Mettre à jour** la télécharge et redémarre
l'application.

### Revenir au jeu d'origine

Dans l'application : **Désinstaller la DLL** (sur Steam Deck, retire aussi l'option de lancement).
« Supprimer la seed installée » retire seulement la seed : sans seed, la DLL ne change rien au jeu.

## Utilisation

L'application a une **barre latérale** à gauche, avec huit pages. En bas de la barre : **Ajouter à Steam**, les
mises à jour (canal **Stable** ou **Test**) et la langue (« Automatique » = langue du système, anglais sinon). Le
bouton ☰ réduit la barre à ses icônes. En haut de chaque page : l'état du jeu (randomizer installé, seed installée)
et le bouton **Lancer le jeu**.

- **Accueil** — trois étapes, chacune avec un ✓ une fois faite : le **dossier du jeu**, la **DLL du randomizer**
  (installer, mettre à jour, désinstaller ; sous Linux / Steam Deck, l'option de lancement à copier dans Steam) et
  la **seed installée**.
- **Générer une seed** — débloquée une fois la DLL en place. Une rangée d'onglets en haut : *Personnage et
  difficulté*, *Arme/Objet/Malle*, *Clés et objets d'énigme*, *Chaos*, *Ennemis* et *Portes*. Chaque option est une ligne avec son interrupteur et une explication, colorée selon le risque
  (gris : info, ambre : attention, rouge : peut rendre la partie impossible) ; les listes (armes, clés, objets
  d'énigme…) se déplient sous leur option. Chris et Jill sont deux grandes cartes. En bas, la tuile **Votre seed** reste visible : personnage et difficulté, nombre d'options
  actives, **préréglages** (Découverte, Classique, Chaos, ou les tiens, enregistrés sous un nom), la graine (le dé
  en tire une au hasard) et **Générer la seed** — même graine + mêmes options = même résultat. Laisse cochée
  *Installer la seed dans le jeu* pour l'installer directement (jeu fermé).
- **Ma seed** — **Indices** (où est chaque objet important, zone puis pièce exacte, et ce que cache chaque pièce,
  chaque indice caché jusqu'au clic), puis trois vues de spoiler, chacune cachée derrière un voile tant qu'on ne clique
  pas *Afficher le spoiler* : **Objets** (inventaire de départ, puis tous les changements, en couleur par type d'objet,
  avec recherche et tri), **Ennemis**, et **Pièces et portes** (où mène chaque porte, la clé qu'elle demande, et une
  **recherche de chemin** entre deux pièces).
- **Qualité de vie** — les réglages d'affichage du jeu (résolution, fréquence, plein écran / fenêtré / sans
  bordure, 30 / 60 / 90 / 120 images/s, synchronisation verticale), le saut des portes, le curseur caché, passer les logos et la vidéo de lancement, et passer
  l'introduction de début de partie. Pris en
  compte au prochain lancement du jeu.
- **Sons et musiques** — à part des seeds ; rien ne change tant que tu n'installes pas ton choix. Mélange les musiques, les ambiances et les bruitages du jeu
  (ennemis, armes, portes et décors), ou mets tes propres fichiers à la place (MP3, OGG, WAV, FLAC), au hasard ou un par un avec *Je choisis*.
  Un bouton remet les sons d'origine. Tes ajouts et leurs places se partagent dans un **pack de sons**, qui ne contient aucun son du jeu.
- **Archipelago** (bêta) — quatre sous-pages : *Étapes* (ton `.yaml`, l'hôte, rejoindre), *Touches en jeu* (la malle à distance), *Aide* et *Journal* (voir [Archipelago](#archipelago-bêta)).
- **Aider le projet** — le mode relevé (voir plus bas).
- **Crédits** — auteur, testeurs, remerciements.

Les messages (seed générée, DLL installée…) s'affichent dans un bandeau en bas de la fenêtre, qui disparaît tout
seul. L'application refuse d'écrire dans le dossier du jeu tant que le jeu est ouvert.

**Manette** : l'application PC ne se pilote plus à la manette (souris et clavier). Une application à part, faite
pour le Steam Deck, est disponible : voir [Application Steam Deck](#application-steam-deck).

### Interface en jeu et tracker

Activée au départ et fortement recommandée, surtout avec Archipelago (onglet **Qualité de vie** pour la couper : plus rien ne s'affiche, messages
Archipelago compris). **F1**, ou **LB + RB + Start** à la manette, ouvre un menu de réglages par-dessus le jeu : flèches ou croix, et chaque
changement se voit tout de suite. Le jeu n'est pas en pause pendant ce menu, mais il ne reçoit plus tes touches. Les deux touches, **F1** et **T**
(plus bas), se changent : dans ce menu, ou dans la page « Qualité de vie ».

Le même menu permet aussi de **sauvegarder n'importe où, sans ruban** (*Général*, « Sauvegarder maintenant »), de couper ou remettre les musiques et bruitages changés, et de choisir les couleurs du tracker : blanc pour un objet accessible, jaune s'il est risqué, rouge s'il ne l'est pas encore (nouveau, pas encore essayé en jeu).

- **Tracker**, sur la carte du jeu, dans les pièces déjà visitées (sauf documents et cartes) : caché, points seuls (au départ), points avec leur
  importance (clé ou énigme, arme, autre), ou icône de l'objet avec une liste des noms. Dans Archipelago, ce dernier niveau montre aussi les
  objets des autres joueurs. Un nombre : plusieurs objets au même endroit. La touche **T** le cache ou le montre.
- **Pendant la partie** : une grille un peu transparente des clés, objets d'énigme et armes (en couleur : déjà récupéré ; sombre : pas encore), et dessous
  un petit plan de la pièce où tu es, avec toi et les objets qui restent. Contenu, position (à gauche, à droite ou placée librement puis verrouillée ; le plan de la pièce peut être placé à part), taille et transparence se règlent ; chaque partie peut être coupée,
  et **T** cache ou montre les deux.
- **Messages** : lesquels afficher (objets reçus, envoyés, trouvés, joueurs, DeathLink), phrase entière ou courte, lieu, icônes, durée, taille, position.
- **Nom de la pièce**, en haut à droite (désactivé au départ).

L'idée est inspirée de [PopTracker](https://github.com/black-sliver/PopTracker) et du [mod de carte annotée](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/270).
Leur code, leurs images et leurs données n'ont pas été repris : tout a été écrit pour ce projet.

### Compatibilité

- **BhdTool** : compatible (il utilise `dinput8.dll`, le randomizer `xinput1_4.dll`).
- **Autre mod qui installe un `xinput1_4.dll`** : incompatible. L'application le détecte et n'y touche
  jamais.

## Mods recommandés

Des mods facultatifs qui rendent le jeu plus agréable avec le randomizer. Aucun n'est obligatoire.

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaure les
2 500 fonds du jeu, les décors précalculés dans lesquels le personnage se déplace : beaucoup plus de détails et
une image plus propre, à la résolution d'origine du jeu. Installation : copier son dossier `nativePC` dans le
dossier du jeu en remplaçant les fichiers.

## Aider le projet

Les objets sont maintenant relevés dans toutes les difficultés ; il reste des **ennemis** à relever dans certaines
(les ennemis aléatoires y sont provisoires). Tout le monde peut aider en jouant :

1. Mets à jour la DLL et retire la seed installée (page **Accueil**), puis coche **Mode relevé** (page **Aider le
   projet**). Les objets, les ennemis et les portes sont relevés en même temps.
2. Lance une NOUVELLE partie : dans une partie déjà commencée, il manquerait les objets ramassés et les ennemis
   tués.
3. Passe dans toutes les pièces. En entrant, attends environ 2 secondes avant de ramasser ou de tirer, puis joue
   normalement.
4. Repasse plus tard dans les pièces déjà vues : les ennemis changent au fil de l'histoire (par exemple, les
   Hunters arrivent après la Plante 42).
5. Ouvre le journal (bouton **Ouvrir le journal**) et joins-le à une
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), en précisant le personnage et la difficulté.

**Astuce : [BhdTool](https://github.com/eleval/BhdTool) fait gagner beaucoup de temps.** Cet outil d'eleval, fait pour l'entraînement
au speedrun, s'installe en copiant son `dinput8.dll` (et `rooms.json`) dans le dossier du jeu ; il est
compatible avec le randomizer. En jeu, **F5** ouvre son menu : son outil pour **aller directement dans n'importe quelle
pièce** permet de faire le tour du manoir en quelques minutes, en mode relevé (reste toujours environ 2 secondes dans
chaque pièce).

Sur Steam Deck, coche aussi *Ajouter dinput8.dll* sous l'option de lancement de l'application.

Les traductions ont été faites pour le projet : si tu parles une des 9 langues et vois une erreur,
signale-la aussi (les textes sont dans `Randomizer/textes.py`).

## Signaler un problème

Ouvre une [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) en joignant `randomizer_journal.txt`
(bouton **Ouvrir le journal**), avec la graine, les options, ta plateforme (Windows ou Steam Deck) et ce qui
s'est passé.

---

## Pour les développeurs

### Comment ça marche

- **L'application** (`Randomizer/lancer.pyw` + `Randomizer/appli/`, Python + Tk) tire une seed à partir du tableur
  `donnees_randomizer_RE1.xlsx` (emplacements relevés en jeu) et l'écrit dans le dossier du jeu sous le
  nom `randomizer_seed.lua`. Toute la logique est dans `generateur_seed.py`, utilisable aussi en ligne de
  commande.
- **La DLL** (`DLL/randomizer.c`) se fait passer pour `xinput1_4.dll` et transmet toutes les fonctions
  manette à la vraie DLL de Windows. Elle pose un **point d'arrêt matériel** sur `bhd.exe+1512ED` (lecture
  de l'objet ramassé) et, si l'emplacement est dans la seed, remplace l'identifiant et la quantité. Un
  emplacement est reconnu par sa pièce et son **empreinte** : les 4 coins (x, z) de sa zone de ramassage,
  identiques sur tous les PC.
- **Le mode relevé** (`Releve=1` dans `randomizer.ini`) repère à l'entrée de chaque pièce les objets posés
  en mémoire grâce à leur signature (`00C233F4` / `00C2286C`), sans rien ramasser.
- `bhd.exe` est protégé par SteamStub (code chiffré sur le disque) : la DLL ne modifie jamais les fichiers,
  seulement la mémoire du jeu, toujours après avoir vérifié les octets d'origine, et se met en veille sur une
  autre version du jeu.

### Contenu du dépôt

```
donnees_randomizer_RE1.xlsx   données : pièces, objets, emplacements, pièces relevées, bonus
DLL/                          la DLL (randomizer.c, xinput1_4.def) et ses scripts de compilation
Randomizer/
  lancer.pyw                  point d'entrée de l'application (aussi le client Archipelago invisible : --archipelago)
  lancer_deck.py, deck/       l'application Steam Deck (pygame, manette, plein écran ; même cœur que l'appli PC)
  appli/                      l'application (barre latérale, 8 pages, 9 langues) : fenetre.py, modele.py (chaque
                              option une seule fois), systeme.py (disque, préférences), widgets.py, theme.py, pages/
  mise_a_jour.py              mise à jour automatique depuis les Releases GitHub
  noms_jeu.py                 noms officiels des objets, lus dans les textes du jeu installé
  generateur_seed.py          génération des seeds (aussi en ligne de commande)
  logique_cles.py             logique des clés et objets d'énigme (carte des portes, énigmes, remplissage supposé)
  modeles_sol.py              fabrique les modèles au sol (couteau, armes illimitées) à partir des fichiers du jeu
  qualite_vie.py              onglet Qualité de vie : réglages d'affichage du jeu (config.ini)
  steam_raccourci.py          bouton « Ajouter à Steam » (raccourci, images, contrôles du Steam Deck) ; creer_art_steam.py dessine les images
  manette.py                  lecture de la manette (XInput sous Windows, evdev sous Linux)
  manette_steam_deck.vdf      configuration Steam Input installée pour le Steam Deck
  icones_jeu.py               icônes d'objets des messages en jeu (Archipelago), depuis le jeu installé
  importer_journal.py         importe les journaux de relevés dans le tableur
  textes.py                   toutes les traductions
  construire_exe.bat / construire_linux.sh, creer_version_exe.py, creer_icone.py, icônes
docs/                         le README dans les autres langues et les lisez-moi des archives
preparer_publication.py       prépare le dépôt, le zip Windows, les archives Linux et Steam Deck
```

### Construire

- **Windows** — Python 3 (`pip install openpyxl pyinstaller miniaudio`) et GCC 32 bits de MSYS2
  (`pacman -S mingw-w64-i686-gcc`) :
  ```bat
  DLL\compiler.bat
  Randomizer\construire_exe.bat
  ```
- **Linux** (ou WSL ; Ubuntu 22.04 conseillé pour rester compatible avec le Steam Deck) —
  `sudo apt install python3 python3-venv python3-tk gcc-mingw-w64-i686` :
  ```sh
  sh DLL/compiler.sh
  sh Randomizer/construire_linux.sh
  sh Randomizer/construire_deck_linux.sh     # application Steam Deck
  ```
- **Sans compiler** : `python Randomizer/lancer.pyw`, ou en ligne de commande
  `python Randomizer/generateur_seed.py 12345 --armes-aleatoires --installer`.
- **Importer des relevés** :
  `python Randomizer/importer_journal.py journal.txt --personnage Chris --difficulte Facile --nouvelle-partie --ecrire`
  (sans `--nouvelle-partie` si la partie était déjà commencée : les pièces comptent alors comme visitées).

## Crédits

- **Auteur** : **Jojo / Michiyo** (Delage Jordan) — [profil GitHub](https://github.com/Michiy0).
- 🏅 **Très gros bêta-testeur** : **Nefer** (Quentin B) — « FAIBLE » · bêta-test et une grande partie des relevés des objets · relevés complets de Jill en Très facile et Normal, et de Chris en Normal · aide aux relevés des ennemis · beaucoup d'idées de fonctions et de conseils sur le design de l'appli
- 🏅 **Très gros bêta-testeur** : **Nico** (De Oliveira Gomes Nicolas) — « Number One Chris Fan » 👊 · relevés complets de Chris et Jill en Expert · aide aux relevés des ennemis · beaucoup d'idées de fonctions et de conseils sur le design de l'appli · idée de Chris qui tire au lance-roquettes sur le traîneau de Noël
- **Tests et relevés des objets** : **Arver** (Arnaud L.) — « J'ai pas la Ref » - StanX25 · relevés complets de Chris en Très facile et Jill en Facile
- **Logo** : **Bana Tarbiflette** · idée du danseur du thème Halloween · débogage d'Archipelago
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3) : son `rooms.json` fournit les noms et liaisons des pièces,
  le saut des portes de l'onglet *Qualité de vie* vient de lui, et l'outil aide beaucoup pour les relevés (voir
  [Aider le projet](#aider-le-projet)). La correction du son de l'ascenseur du labo vient du mod Door Skip de
  FluffyQuack.
- **[Archipelago](https://archipelago.gg)** : le randomizer multi-jeux qui permet de jouer en multi-mondes. **ARCtool** (FluffyQuack) a servi à explorer les archives du jeu.
- Inspiré des randomizers de la communauté (BioRand, ancien randomizer de Benn Powell). Les données d'objets de Benn Powell ont été comparées à nos relevés. Merci à lui : découvre son jeu [DeadOS](https://store.steampowered.com/app/1590850/DeadOS/) sur Steam.

## Licence

GPLv3 — voir [LICENSE](../LICENSE).

Tu peux utiliser, modifier et partager ce projet librement. En échange, toute copie ou version modifiée doit garder la mention d'auteur (**Jojo / Michiyo** et contributeurs) et un lien vers cette page : voir [NOTICE](../NOTICE).
