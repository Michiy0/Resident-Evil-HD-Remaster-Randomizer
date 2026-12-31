"""
Textes de l'application et du générateur, en 9 langues.

Chaque entrée : clé -> (français, anglais, japonais, espagnol, portugais, russe, chinois), puis
allemand et italien dans ALLEMAND_ITALIEN (fusionnés dans T à la fin du dictionnaire).
Les textes français sont la référence ; les autres ont été traduits pour le projet et peuvent être
améliorés par des locuteurs natifs (il suffit de modifier la chaîne, en gardant les {variables}).

    from textes import tr, LANGUES
    tr("generer", "en")                       -> "Generate seed"
    tr("dll_installee", "ja", chemin="C:\\…")  -> texte avec la variable remplie
"""

LANGUES = {          # code -> nom affiché dans le sélecteur (dans sa propre langue)
    "fr": "Français",
    "en": "English",
    "ja": "日本語",
    "es": "Español",
    "pt": "Português",
    "ru": "Русский",
    "zh": "中文",
    "de": "Deutsch",
    "it": "Italiano",
}
ORDRE = tuple(LANGUES)
PAR_DEFAUT = "en"

# Police par langue : Segoe UI n'a pas les idéogrammes, on prend la police système adaptée.
POLICES = {"ja": "Yu Gothic UI", "zh": "Microsoft YaHei UI"}

T = {
    # ------------------------------------------------------------ onglets et cartes
    "onglet_randomizer": ("Randomizer", "Randomizer", "ランダマイザー", "Randomizer", "Randomizer",
                          "Рандомайзер", "随机器"),
    "onglet_spoiler": ("Spoiler", "Spoiler", "ネタバレ", "Spoiler", "Spoiler", "Спойлер", "剧透"),
    "onglet_aide": ("Aider le projet", "Help the project", "プロジェクトに協力", "Ayudar al proyecto",
                    "Ajudar o projeto", "Помочь проекту", "协助项目"),
    "onglet_installation": ("Installation", "Installation", "インストール", "Instalación", "Instalação",
                            "Установка", "安装"),
    "onglet_generer": ("Générer une seed", "Generate a seed", "シード生成", "Generar una semilla",
                       "Gerar uma seed", "Создать сид", "生成种子"),
    "install_etapes": (
        "À faire une seule fois :\n"
        "1.  Vérifie le dossier du jeu (il est trouvé tout seul la plupart du temps).\n"
        "2.  Clique « Installer la DLL ».\n"
        "3.  Les onglets « Générer une seed » et « Spoiler » se débloquent.",
        "Only once:\n"
        "1.  Check the game folder (it is usually found automatically).\n"
        "2.  Click “Install the DLL”.\n"
        "3.  The “Generate a seed” and “Spoiler” tabs unlock.",
        "最初に一度だけ：\n"
        "1.  ゲームのフォルダーを確認（ほとんどの場合は自動で見つかります）。\n"
        "2.  「DLLをインストール」をクリック。\n"
        "3.  「シード生成」と「スポイラー」のタブが使えるようになります。",
        "Solo una vez:\n"
        "1.  Comprueba la carpeta del juego (casi siempre se encuentra sola).\n"
        "2.  Haz clic en «Instalar la DLL».\n"
        "3.  Las pestañas «Generar una semilla» y «Spoiler» se desbloquean.",
        "Só uma vez:\n1.  Confira a pasta do jogo (quase sempre é encontrada sozinha).\n2.  Clique "
        "em “Instalar a DLL”.\n3.  Os separadores “Gerar uma semente” e “Spoiler” são liberadas.",
        "Только один раз:\n"
        "1.  Проверьте папку игры (обычно она находится сама).\n"
        "2.  Нажмите «Установить DLL».\n"
        "3.  Вкладки «Создать сид» и «Спойлер» станут доступны.",
        "只需一次：\n"
        "1.  确认游戏文件夹（通常会自动找到）。\n"
        "2.  点击“安装 DLL”。\n"
        "3.  “生成种子”和“剧透”选项卡随即解锁。"),
    "install_etape_proton": (
        "Sur Steam Deck / Linux : colle aussi l'option de lancement ci-dessous dans Steam.",
        "On Steam Deck / Linux: also paste the launch option below into Steam.",
        "Steam Deck / Linux：下の起動オプションもSteamに貼り付けてください。",
        "En Steam Deck / Linux: pega también la opción de lanzamiento de abajo en Steam.",
        "Na Steam Deck / Linux: cole também a opção de inicialização abaixo no Steam.",
        "На Steam Deck / Linux: вставьте также параметр запуска ниже в Steam.",
        "在 Steam Deck / Linux 上：还需把下方的启动选项粘贴到 Steam 中。"),
    "suivant_generer": ("Suivant : générer une seed  →", "Next: generate a seed  →", "次へ：シード生成  →",
                        "Siguiente: generar una semilla  →", "Próximo: gerar uma semente  →",
                        "Далее: создать сид  →", "下一步：生成种子  →"),
    "carte_jeu": ("Jeu", "Game", "ゲーム", "Juego", "Jogo", "Игра", "游戏"),
    "carte_partie": ("Personnage et difficulté", "Character and difficulty", "キャラクターと難易度",
                     "Personaje y dificultad", "Personagem e dificuldade", "Персонаж и сложность", "角色与难度"),
    "carte_options": ("Options", "Options", "オプション", "Opciones", "Opções", "Параметры", "选项"),
    "carte_fun": ("Fun", "Fun", "おたのしみ", "Diversión", "Diversão", "Для веселья", "娱乐"),
    "note_fun": ("Des options pour s'amuser : elles rendent la partie beaucoup plus facile.",
                 "Options just for fun: they make the game much easier.",
                 "お楽しみ用のオプションです。ゲームがかなり簡単になります。",
                 "Opciones para divertirse: hacen la partida mucho más fácil.",
                 "Opções para se divertir: deixam o jogo bem mais fácil.",
                 "Опции для веселья: игра становится намного проще.",
                 "娱乐选项：会让游戏变得容易得多。"),
    "note_armes_bonus_fun": (
        "Chaque arme cochée, à munitions illimitées, remplace un objet au hasard. "
        "Par terre, on voit l'objet d'origine jusqu'au ramassage.",
        "Each ticked weapon, with unlimited ammo, replaces a random item. "
        "On the ground you see the original item until you pick it up.",
        "チェックした武器（無限弾）が、それぞれランダムなアイテム1つと入れ替わります。"
        "拾うまでは元のアイテムが見えます。",
        "Cada arma marcada, con munición ilimitada, sustituye a un objeto al azar. "
        "En el suelo se ve el objeto original hasta recogerlo.",
        "Cada arma marcada, com munições ilimitadas, substitui um item aleatório. No chão, vês o "
        "item original até o apanhares.",
        "Каждое отмеченное оружие с бесконечными патронами заменяет случайный предмет. "
        "На полу виден исходный предмет, пока его не подобрать.",
        "每把勾选的无限弹药武器会替换一个随机物品。拾取之前，地上显示的是原来的物品。"),
    "arme_bonus_samurai": ("Samurai Edge", "Samurai Edge", "サムライエッジ", "Samurai Edge", "Samurai Edge",
                           "Samurai Edge", "武士之刃"),
    "arme_bonus_roquettes": ("Lance-roquettes", "Rocket launcher", "ロケットランチャー", "Lanzacohetes",
                             "Lança-foguetes", "Ракетница", "火箭筒"),
    'qdv_passer_ouverture': ('Passer les logos et la vidéo de lancement', 'Skip the logos and the startup video', '起動時のロゴとムービーをスキップ', 'Saltar los logotipos y el vídeo de inicio', "Saltar os logótipos e o vídeo de abertura", 'Пропустить логотипы и вступительное видео', '跳过启动时的标志和视频'),
    'qdv_note_passer_ouverture': ("Au lancement du jeu, les logos (Capcom…) et la vidéo d'ouverture (le zombie de la morgue) sont sautés : on arrive directement à l'écran titre. Pris en compte au prochain lancement du jeu.", 'When the game starts, the logos (Capcom…) and the opening video (the morgue zombie) are skipped: you go straight to the title screen. Takes effect the next time the game starts.', 'ゲーム起動時のロゴ（カプコンなど）とオープニングムービー（死体安置所のゾンビ）をスキップし、すぐにタイトル画面へ進みます。次回のゲーム起動から有効です。', 'Al iniciar el juego, se saltan los logotipos (Capcom…) y el vídeo de apertura (el zombi de la morgue): llegas directamente a la pantalla de título. Se aplica la próxima vez que inicies el juego.', "Ao iniciar o jogo, os logótipos (Capcom…) e o vídeo de abertura (o zombie da morgue) são saltados: vais direto para o ecrã de título. Vale a partir da próxima vez que o jogo for iniciado.", 'При запуске игры логотипы (Capcom…) и вступительное видео (зомби в морге) пропускаются: вы сразу попадаете на титульный экран. Вступает в силу при следующем запуске игры.', '启动游戏时跳过标志（Capcom 等）和开场视频（停尸房的丧尸），直接进入标题画面。下次启动游戏时生效。'),
    'qdv_passer_intro': ("Passer l'introduction de début de partie", 'Skip the new game introduction', 'ニューゲーム開始時のイントロをスキップ', 'Saltar la introducción al empezar partida', "Saltar a introdução do início do jogo", 'Пропустить вступление в начале новой игры', '跳过新游戏开场'),
    'qdv_note_passer_intro': ("Nouvelle partie, avec Chris comme avec Jill : les scènes de l'introduction dans le manoir (zombie du couloir, disparition de Wesker, et Barry pour Jill) sont considérées comme vues. Jill reçoit aussi son crochet. Les cinématiques d'arrivée se jouent encore. Toujours actif avec les portes aléatoires.", "New game, with Chris as well as Jill: the introduction scenes in the mansion (the corridor zombie, Wesker's disappearance, and Barry for Jill) count as already seen. Jill also gets her lock pick. The arrival cutscenes still play. Always on with random doors.", 'ニューゲーム時、クリスでもジルでも、洋館の導入シーン（廊下のゾンビ、ウェスカーの失踪、ジルの場合はバリー）を見たことになります。ジルはピッキングツールも受け取ります。到着時のムービーは再生されます。ランダムドアでは常に有効です。', 'Nueva partida, tanto con Chris como con Jill: las escenas de introducción de la mansión (el zombi del pasillo, la desaparición de Wesker y Barry en el caso de Jill) cuentan como vistas. Jill también recibe su ganzúa. Las cinemáticas de llegada se siguen reproduciendo. Siempre activo con las puertas aleatorias.', "Novo jogo, tanto com Chris como com Jill: as cenas de introdução da mansão (o zombie do corredor, o desaparecimento de Wesker e Barry no caso de Jill) contam como vistas. Jill também recebe a sua gazua. As cinemáticas de chegada continuam a ser mostradas. Sempre ativo com as portas aleatórias.", 'Новая игра, как за Криса, так и за Джилл: вступительные сцены в особняке (зомби в коридоре, исчезновение Вескера и Барри у Джилл) считаются просмотренными. Джилл также получает отмычку. Ролики прибытия всё ещё показываются. Всегда включено при случайных дверях.', '新游戏时，无论克里斯还是吉尔：洋馆中的开场剧情（走廊里的丧尸、威斯克失踪，以及吉尔线的巴里）都视为已看过。吉尔还会获得开锁工具。抵达时的过场动画仍会播放。开启随机门时始终生效。'),
    'note_portes_intro': ("L'introduction est passée d'office : ses scènes bloquent les portes du hall, de la Dining Room et du couloir. Ainsi, ces portes peuvent être mélangées comme les autres.", 'The introduction is skipped automatically: its scenes lock the doors of the main hall, the dining room and the corridor. This way, those doors can be shuffled like the others.', 'イントロは自動でスキップされます。イントロのシーンはホール、食堂、廊下の扉をふさぐため、スキップすることでこれらの扉も他と同じように入れ替えられます。', 'La introducción se salta automáticamente: sus escenas bloquean las puertas del vestíbulo, del comedor y del pasillo. Así, esas puertas pueden mezclarse como las demás.', "A introdução é saltada automaticamente: as suas cenas bloqueiam as portas do átrio, da sala de jantar e do corredor. Assim, essas portas podem ser baralhadas como as outras.", 'Вступление пропускается автоматически: его сцены блокируют двери холла, столовой и коридора. Так эти двери можно перемешивать, как и остальные.', '开场会自动跳过：开场剧情会锁住大厅、餐厅和走廊的门。跳过后，这些门就能和其他门一样被打乱。'),
    "ennemi_zombies": ('Zombies', 'Zombies', 'ゾンビ', 'Zombis', "Zombies", 'Зомби', '丧尸'),
    "ennemi_crimson": ("Crimson Heads", "Crimson Heads", "クリムゾン・ヘッド", "Crimson Heads", "Crimson Heads",
                       "Красноголовые", "血腥丧尸"),
    "note_ennemis_provisoire": (
        "Provisoire en Débutant (Chris et Jill), et en Facile et Expert avec Chris : les ennemis n'y sont pas "
        "encore relevés, la seed suit le relevé d'une difficulté proche.",
        "Provisional on Very Easy (Chris and Jill), and on Easy and Hard with Chris: enemies are not surveyed there yet, "
        "so the seed uses the survey of a similar difficulty.",
        "ベリーイージー（クリス・ジル）と、クリスのイージー・ハードは暫定版です。敵の調査がまだのため、近い難易度のデータを使います。",
        "Provisional en Muy fácil (Chris y Jill), y en Fácil y Difícil con Chris: allí los enemigos aún no se han "
        "registrado y la seed usa los datos de una dificultad parecida.",
        "Provisório no Muito fácil (Chris e Jill) e no Fácil e Difícil com Chris: os inimigos "
        "ainda não foram registados aí, e a seed usa os dados de uma dificuldade parecida.",
        "Временно на «Очень легко» (Крис и Джилл), а также на «Легко» и «Сложно» с Крисом: враги там ещё не записаны, "
        "поэтому сид использует данные близкой сложности.",
        "非常简单（克里斯和吉尔）以及克里斯的简单、困难为暂定版：这些难度的敌人尚未记录，种子使用相近难度的数据。"),
    "ennemi_ancien": ("Crimson ancien", "Crimson Elder", "クリムゾン・プロトタイプ1", "Crimson anciano",
                      "Crimson Head ancião", "Древний красноголовый", "初代血腥丧尸"),
    "ennemi_chiens": ('Chiens (Cerberus)', 'Dogs (Cerberus)', 'ケルベロス', 'Perros (Cerberus)', 'Cães (Cerberus)', 'Собаки (Цербер)', '地狱犬'),
    "ennemi_corbeaux": ('Corbeaux', 'Crows', 'カラス', 'Cuervos', 'Corvos', 'Вороны', '乌鸦'),
    "ennemi_hunters": ('Hunters', 'Hunters', 'ハンター', 'Hunters', 'Hunters', 'Охотники', '猎杀者'),
    "ennemi_chimeres": ('Chimères', 'Chimeras', 'キメラ', 'Quimeras', 'Quimeras', 'Химеры', '奇美拉'),
    "ennemi_araignees": ('Araignées', 'Spiders', '毒グモ', 'Arañas', 'Aranhas', 'Пауки', '毒蜘蛛'),
    "ennemi_requins": ('Requins', 'Sharks', 'サメ', 'Tiburones', 'Tubarões', 'Акулы', '鲨鱼'),
    "ennemi_tyrant": ('Tyrant (1re forme)', 'Tyrant (first form)', 'タイラント（第1形態）', 'Tyrant (primera forma)', 'Tyrant (primeira forma)', 'Тиран (первая форма)', '暴君（第一形态）'),
    "ennemi_serpents": ("Serpents", "Snakes", "ヘビ", "Serpientes", "Cobras", "Змеи", "毒蛇"),
    "ennemi_abeilles": ("Abeilles", "Bees", "ハチ", "Abejas", "Abelhas", "Пчёлы", "蜜蜂"),
    "ennemi_lisa": ("Lisa Trevor", "Lisa Trevor", "リサ・トレヴァー", "Lisa Trevor", "Lisa Trevor", "Лиза Тревор",
                    "丽莎·特雷沃"),
    "note_ennemis_types": (
        "Barre : la fréquence de cet ennemi par rapport aux autres ; à 0 %, il n'est jamais ajouté. Case décochée : les "
        "ennemis de ce type restent à leur place. Les boss du jeu restent aussi à leur place.",
        "Bar: how often this enemy appears compared to the others; at 0 %, it is never added. Unchecked: enemies of this "
        "type stay in place. The bosses of the game stay in place too.",
        "バー：他の敵と比べた出現頻度です。0 %にすると追加されません。チェックなし：その種類の敵はそのままです。"
        "ゲーム本来のボスもそのままです。",
        "Barra: la frecuencia de este enemigo respecto a los demás; al 0 %, nunca se añade. Sin marcar: los enemigos de "
        "este tipo se quedan en su sitio. Los jefes del juego también se quedan en su sitio.",
        "Barra: a frequência deste inimigo em relação aos outros; a 0 %, nunca é adicionado. "
        "Desmarcado: os inimigos deste tipo ficam no lugar. Os chefes do jogo também ficam no "
        "lugar.",
        "Ползунок: как часто этот враг встречается по сравнению с другими; при 0 % он не добавляется. Не отмечено: враги "
        "этого типа остаются на месте. Боссы игры тоже остаются на своих местах.",
        "滑块：该敌人相对于其他敌人的出现频率；为 0 % 时不会添加。不勾选：该类敌人保持原位。游戏原有的头目也保持原位。"),
    "note_ennemis_nombres": (
        "Lisa Trevor et Tyrant : combien il y en a dans la seed, un seul par pièce, dans des pièces au hasard. S'il n'y a "
        "pas assez de pièces adaptées, il y en a moins.",
        "Lisa Trevor and Tyrant: how many there are in the seed, one per room at most, in random rooms. If there are not "
        "enough suitable rooms, there are fewer.",
        "リサ・トレヴァーとタイラント：シードに登場する数です。1部屋に1体まで、部屋はランダムです。"
        "適した部屋が足りない場合は少なくなります。",
        "Lisa Trevor y Tyrant: cuántos hay en la seed, uno por sala como máximo, en salas al azar. Si no hay suficientes "
        "salas adecuadas, habrá menos.",
        "Lisa Trevor e Tyrant: quantos há na seed, no máximo um por sala, em salas aleatórias. Se não houver salas "
        "adequadas suficientes, haverá menos.",
        "Лиза Тревор и Тиран: сколько их в сиде, не больше одного на комнату, в случайных комнатах. Если подходящих "
        "комнат не хватает, их будет меньше.",
        "丽莎·特雷沃和暴君：种子中的数量，每个房间最多一个，房间随机。如果合适的房间不够，数量会减少。"),
    "ennemis_hasard": ("Au hasard", "Random", "ランダム", "Al azar", "Aleatório", "Случайно", "随机"),
    "ennemis_de": (
        "Pourcentage au hasard, tenu secret jusque dans le jeu. Clique encore pour annuler.",
        "Random percentage, kept secret until you play. Click again to cancel.",
        "割合をランダムにします。値はゲームを始めても秘密です。もう一度クリックすると元に戻ります。",
        "Porcentaje al azar, secreto hasta que juegues. Haz clic otra vez para cancelar.",
        "Percentagem aleatória, em segredo até jogares. Clica de novo para cancelar.",
        "Случайный процент, который остаётся в секрете до игры. Нажмите ещё раз, чтобы отменить.",
        "随机百分比，进入游戏前保密。再次点击可取消。"),
    "ennemis_depart": ("Remettre les valeurs de départ", "Restore default values", "初期値に戻す",
                       "Restaurar los valores iniciales", "Repor os valores iniciais", "Вернуть исходные значения",
                       "恢复默认值"),
    "gen_portes": ("Portes aléatoires : {n} portes mélangées.", "Random doors: {n} doors shuffled.",
                   "ドアランダム：{n} 個のドアをシャッフル。", "Puertas aleatorias: {n} puertas mezcladas.",
                   "Portas aleatórias: {n} portas baralhadas.", "Случайные двери: перемешано {n}.",
                   "随机门：已打乱 {n} 扇门。"),
    "gen_depart_piece": ("Pièce de départ : {piece}", "Starting room: {piece}", "開始部屋：{piece}", "Sala inicial: {piece}",
                         "Sala inicial: {piece}", "Стартовая комната: {piece}", "起始房间：{piece}"),
    "spoiler_porte": ("Porte vers {piece}", "Door to {piece}", "ドア：{piece}", "Puerta hacia {piece}",
                      "Porta para {piece}", "Дверь: {piece}", "通往 {piece} 的门"),
    "gen_ennemis_reglages": ("Ennemis : {liste}.", "Enemies: {liste}.", "敵：{liste}。", "Enemigos: {liste}.",
                             "Inimigos: {liste}.", "Враги: {liste}.", "敌人：{liste}。"),
    "col_lieu": ("Lieu", "Location", "場所", "Lugar", "Local", "Место", "地点"),
    "alerte_proton": (
        "Tu utilises la version Windows avec Proton. Sur Steam Deck (ou Linux), télécharge plutôt la version Linux "
        "(fichier …-linux.tar.gz) : elle est faite pour ça.",
        "You are using the Windows version through Proton. On Steam Deck (or Linux), download the Linux version instead "
        "(…-linux.tar.gz file): it is made for it.",
        "Proton で Windows 版を使っています。Steam Deck（または Linux）では Linux 版（…-linux.tar.gz）をダウンロードして"
        "ください。そのための版です。",
        "Estás usando la versión de Windows con Proton. En Steam Deck (o Linux), descarga mejor la versión de Linux "
        "(archivo …-linux.tar.gz): está hecha para eso.",
        "Estás a usar a versão Windows com o Proton. Na Steam Deck (ou Linux), transfere a versão "
        "Linux (ficheiro …-linux.tar.gz): foi feita para isso.",
        "Вы используете версию для Windows через Proton. На Steam Deck (или Linux) лучше скачайте версию для Linux "
        "(файл …-linux.tar.gz): она сделана для этого.",
        "你正在通过 Proton 使用 Windows 版。在 Steam Deck（或 Linux）上，请改为下载 Linux 版（…-linux.tar.gz 文件）："
        "它就是为此准备的。"),
    "onglet_indices": ("Indices", "Hints", "ヒント", "Pistas", "Dicas", "Подсказки", "提示"),
    "carte_indices_objets": ("Où est cet objet ?", "Where is this item?", "このアイテムはどこ？", "¿Dónde está este objeto?",
                             "Onde está este item?", "Где этот предмет?", "这个物品在哪里？"),
    "carte_indices_pieces": ("Cette pièce cache-t-elle quelque chose ?", "Does this room hide something?",
                             "この部屋に何かある？", "¿Esta sala esconde algo?", "Esta sala esconde algo?",
                             "Есть ли что-то в этой комнате?", "这个房间藏着什么吗？"),
    "col_indice_objet": ("Objet", "Item", "アイテム", "Objeto", "Item", "Предмет", "物品"),
    "col_indice_zone": ("Zone", "Area", "エリア", "Zona", "Área", "Зона", "区域"),
    "col_indice_piece": ("Pièce", "Room", "部屋", "Sala", "Sala", "Комната", "房间"),
    "col_indice_indice": ("Indice", "Hint", "ヒント", "Pista", "Dica", "Подсказка", "提示"),
    "indice_cache": ("▸ Cliquer pour voir", "▸ Click to see", "▸ クリックで表示", "▸ Haz clic para ver",
                     "▸ Clica para ver", "▸ Нажмите, чтобы увидеть", "▸ 点击查看"),
    "indice_important": ("Quelque chose d'important", "Something important", "何か重要なものがある",
                         "Algo importante", "Algo importante", "Что-то важное", "有重要的东西"),
    "indice_rien": ("Rien d'important", "Nothing important", "重要なものはない", "Nada importante", "Nada importante",
                    "Ничего важного", "没有重要的东西"),
    "note_indices": (
        "Seed {graine}. Coincé ? Clique sur une case pour la révéler, une à la fois : la zone d'abord, puis la pièce "
        "exacte si tu en as besoin. Sont « importants » : les clés, les objets d'énigme et les armes mélangés.",
        "Seed {graine}. Stuck? Click a cell to reveal it, one at a time: the area first, then the exact room if you "
        "need it. \"Important\" means the shuffled keys, puzzle items and weapons.",
        "シード {graine}。行き詰まった？セルをクリックすると 1 つずつ表示されます。まずエリア、必要なら正確な部屋。"
        "「重要」とは、ランダム化された鍵、謎解きアイテム、武器のことです。",
        "Semilla {graine}. ¿Atascado? Haz clic en una casilla para revelarla, una a una: primero la zona, luego la sala "
        "exacta si la necesitas. «Importante» son las llaves, los objetos de puzle y las armas mezclados.",
        "Seed {graine}. Ficaste preso? Clica numa célula para a revelar, uma de cada vez: primeiro "
        "a área, depois a sala exata se precisares. «Importante» são as chaves, os itens de enigma "
        "e as armas baralhados.",
        "Сид {graine}. Застряли? Нажмите на ячейку, чтобы открыть её, по одной: сначала зону, потом точную комнату, "
        "если нужно. «Важное» — это перемешанные ключи, предметы для головоломок и оружие.",
        "种子 {graine}。卡关了？点击单元格逐个揭示：先看区域，需要时再看具体房间。“重要”指被打乱的钥匙、谜题物品和武器。"),
    "indices_aucun": (
        "Cette seed ne mélange ni clés, ni objets d'énigme, ni armes : il n'y a pas d'indice à donner.",
        "This seed doesn't shuffle keys, puzzle items or weapons: there are no hints to give.",
        "このシードでは鍵、謎解きアイテム、武器がランダム化されていないので、ヒントはありません。",
        "Esta semilla no mezcla llaves, objetos de puzle ni armas: no hay pistas que dar.",
        "Esta seed não baralha chaves, itens de enigma nem armas: não há dicas a dar.",
        "Этот сид не перемешивает ключи, предметы для головоломок и оружие: подсказок нет.",
        "这个种子没有打乱钥匙、谜题物品或武器：没有可给的提示。"),
    "zone_manoir": ("Manoir", "Mansion", "洋館", "Mansión", "Mansão", "Особняк", "洋馆"),
    "zone_cour": ("Cour", "Courtyard", "中庭", "Patio", "Pátio", "Двор", "庭院"),
    "zone_residence": ("Résidence", "Residence", "寄宿舎", "Residencia", "Residência", "Общежитие", "宿舍"),
    "zone_labo": ("Labo", "Laboratory", "研究所", "Laboratorio", "Laboratório", "Лаборатория", "研究所"),
    "zone_heliport": ("Héliport", "Heliport", "ヘリポート", "Helipuerto", "Heliporto", "Вертолётная площадка",
                      "直升机坪"),
    "col_origine": ("Objet d'origine", "Original item", "元のアイテム", "Objeto original", "Item original",
                    "Исходный предмет", "原物品"),
    "col_nouveau": ("Remplacé par", "Replaced by", "入れ替え後", "Reemplazado por", "Substituído por", "Заменён на",
                    "替换为"),
    "rechercher": ("Rechercher", "Search", "検索", "Buscar", "Pesquisar", "Поиск", "搜索"),
    "effacer_recherche": ("Effacer", "Clear", "クリア", "Borrar", "Limpar", "Очистить", "清除"),
    "resultats_recherche": ("{n} ligne(s) trouvée(s)", "{n} line(s) found", "{n} 行見つかりました",
                            "{n} línea(s) encontrada(s)", "{n} linha(s) encontrada(s)", "Найдено строк: {n}",
                            "找到 {n} 行"),
    "carte_fous": ("Dangereux", "Dangerous", "危険", "Peligroso", "Perigoso", "Опасное", "危险"),
    "carte_chaos": ("Chaos", "Chaos", "カオス", "Caos", "Caos", "Хаос", "混乱"),       # onglet : Dangereux + Fun
    "carte_ennemis": ("Ennemis", "Enemies", "敵", "Enemigos", "Inimigos", "Враги", "敌人"),
    "carte_portes": ("Portes", "Doors", "ドア", "Puertas", "Portas", "Двери", "门"),
    "carte_spoiler": ("Spoiler", "Spoiler", "ネタバレ", "Spoiler", "Spoiler", "Спойлер", "剧透"),
    "carte_releve": ("Mode relevé", "Survey mode", "調査モード", "Modo registro", "Modo levantamento",
                     "Режим сбора данных", "记录模式"),
    "carte_avancement": ("Avancement des relevés", "Survey progress", "調査の進み具合", "Progreso del registro",
                         "Progresso do levantamento", "Прогресс сбора данных", "记录进度"),
    "langue": ("Langue", "Language", "言語", "Idioma", "Idioma", "Язык", "语言"),
    "langue_auto": ("Automatique", "Automatic", "自動", "Automático", "Automático", "Автоматически", "自动"),

    # ------------------------------------------------------------ carte Jeu
    "parcourir": ("Parcourir…", "Browse…", "参照…", "Examinar…", "Procurar…", "Обзор…", "浏览…"),
    "installer_dll": ("Installer la DLL", "Install the DLL", "DLLをインストール", "Instalar la DLL",
                      "Instalar a DLL", "Установить DLL", "安装 DLL"),
    "maj_dll": ("Mettre à jour la DLL", "Update the DLL", "DLLを更新", "Actualizar la DLL", "Atualizar a DLL",
                "Обновить DLL", "更新 DLL"),
    "desinstaller_dll": ("Désinstaller la DLL", "Uninstall the DLL", "DLLをアンインストール", "Desinstalar la DLL",
                         "Desinstalar a DLL", "Удалить DLL", "卸载 DLL"),
    "supprimer_seed": ("Supprimer la seed installée", "Remove the installed seed", "インストール済みのシードを削除",
                       "Eliminar la seed instalada", "Remover a seed instalada", "Удалить установленный сид",
                       "删除已安装的种子"),
    "note_desinstaller": ("Désinstaller la DLL suffit pour retrouver le jeu d'origine.",
                          "Uninstalling the DLL is enough to get the original game back.",
                          "DLLをアンインストールすれば元のゲームに戻ります。",
                          "Desinstalar la DLL basta para recuperar el juego original.",
                          "Desinstalar a DLL basta para voltar ao jogo original.",
                          "Чтобы вернуть исходную игру, достаточно удалить DLL.",
                          "卸载 DLL 即可恢复原版游戏。"),
    "badge_jeu_introuvable": ("●  Jeu introuvable : indique le dossier qui contient bhd.exe",
                              "●  Game not found: choose the folder that contains bhd.exe",
                              "●  ゲームが見つかりません：bhd.exe があるフォルダーを指定してください",
                              "●  Juego no encontrado: indica la carpeta que contiene bhd.exe",
                              "●  Jogo não encontrado: indica a pasta que contém bhd.exe",
                              "●  Игра не найдена: укажите папку с bhd.exe",
                              "●  未找到游戏：请选择包含 bhd.exe 的文件夹"),
    "badge_autre_dll": ("●  Un autre xinput1_4.dll est présent", "●  Another xinput1_4.dll is present",
                        "●  別の xinput1_4.dll があります", "●  Hay otro xinput1_4.dll",
                        "●  Há outro xinput1_4.dll", "●  Обнаружен другой xinput1_4.dll",
                        "●  存在另一个 xinput1_4.dll"),
    "badge_installe": ("●  Randomizer installé", "●  Randomizer installed", "●  ランダマイザー導入済み",
                       "●  Randomizer instalado", "●  Randomizer instalado", "●  Рандомайзер установлен",
                       "●  随机器已安装"),
    "badge_dll_ancienne": ("●  DLL à mettre à jour", "●  DLL needs updating", "●  DLLの更新が必要",
                           "●  Hay que actualizar la DLL", "●  A DLL tem de ser atualizada",
                           "●  DLL нужно обновить", "●  DLL 需要更新"),
    "versions_test": ("Versions de test", "Test versions", "テスト版", "Versiones de prueba", "Versões de teste",
                      "Тестовые версии", "测试版"),
    "info_versions_test": (
        "Propose aussi les versions de test (pré-versions) : nouveautés en avance, mais moins testées.",
        "Also offers test versions (pre-releases): new features early, but less tested.",
        "テスト版（プレリリース）も表示します：新機能を早く試せますが、テストは不十分です。",
        "También ofrece las versiones de prueba (pre-releases): novedades antes, pero menos probadas.",
        "Também propõe as versões de teste (pre-releases): novidades mais cedo, mas menos testadas.",
        "Предлагать и тестовые версии (пре-релизы): новинки раньше, но они менее проверены.",
        "同时提供测试版（预发布）：新功能更早，但测试较少。"),
    "maj_verifier": ("Vérifier les mises à jour", "Check for updates", "アップデートを確認", "Buscar actualizaciones",
                     "Procurar atualizações", "Проверить обновления", "检查更新"),
    "maj_test_disponible": ("Version de test v{version}", "Test version v{version}", "テスト版 v{version}",
                            "Versión de prueba v{version}", "Versão de teste v{version}",
                            "Тестовая версия v{version}", "测试版 v{version}"),
    "maj_test_info": ("Version de test v{version} disponible", "Test version v{version} available",
                      "テスト版 v{version} があります", "Versión de prueba v{version} disponible",
                      "Versão de teste v{version} disponível", "Доступна тестовая версия v{version}",
                      "有测试版 v{version}"),
    "seg_stable": ("Stable", "Stable", "安定版", "Estable", "Estável", "Стабильная", "稳定版"),
    "seg_test": ("Test", "Test", "テスト版", "Prueba", "Teste", "Тестовая", "测试版"),
    "maj_aucune": ("Pas de mise à jour", "No update", "アップデートなし", "Sin actualizaciones", "Sem atualização",
                   "Нет обновлений", "暂无更新"),
    "maj_a_jour": ("À jour", "Up to date", "最新です", "Al día", "Atualizado", "Последняя версия", "已是最新"),
    "maj_hors_ligne": ("Pas de connexion", "No connection", "接続できません", "Sin conexión", "Sem ligação",
                       "Нет соединения", "无法连接"),
    # GitHub refuse après 60 demandes par heure : pas une panne (22/12/2026)
    "maj_limite": ("Attente de GitHub", "Waiting for GitHub", "GitHub待機中", "Esperando a GitHub",
                   "À espera do GitHub", "Ожидание GitHub", "等待 GitHub"),
    "maj_limite_note": (
        "GitHub limite le nombre de vérifications par heure. Nouvel essai automatique dans {n} min.",
        "GitHub limits the number of checks per hour. Next automatic try in {n} min.",
        "GitHubの1時間あたりの確認回数の上限に達しました。{n}分後に自動で再確認します。",
        "GitHub limita el número de comprobaciones por hora. Nuevo intento automático en {n} min.",
        "O GitHub limita o número de verificações por hora. Nova tentativa automática em {n} min.",
        "GitHub ограничивает число проверок в час. Автоматическая повторная проверка через {n} мин.",
        "GitHub 限制了每小时的检查次数。将在 {n} 分钟后自动重试。"),
    "maj_disponible": ("Mise à jour v{version}", "Update v{version}", "アップデート v{version}",
                       "Actualización v{version}", "Atualização v{version}", "Обновление v{version}",
                       "更新 v{version}"),
    "maj_confirmer": (
        "La version {version} est disponible (tu as la {actuelle}).\n\nLa télécharger et l'installer maintenant ? "
        "L'application redémarrera toute seule.",
        "Version {version} is available (you have {actuelle}).\n\nDownload and install it now? "
        "The app will restart by itself.",
        "バージョン {version} が利用できます（現在 {actuelle}）。\n\n今すぐダウンロードしてインストールしますか？"
        "アプリは自動的に再起動します。",
        "La versión {version} está disponible (tienes la {actuelle}).\n\n¿Descargarla e instalarla ahora? "
        "La aplicación se reiniciará sola.",
        "A versão {version} está disponível (tens a {actuelle}).\n\nTransferir e instalar agora? A "
        "aplicação reinicia sozinha.",
        "Доступна версия {version} (у вас {actuelle}).\n\nСкачать и установить сейчас? "
        "Приложение перезапустится само.",
        "版本 {version} 已发布（当前为 {actuelle}）。\n\n现在下载并安装吗？应用将自动重启。"),
    "maj_telechargement": ("Téléchargement… {pct} %", "Downloading… {pct} %", "ダウンロード中… {pct} %",
                           "Descargando… {pct} %", "A transferir… {pct} %", "Загрузка… {pct} %", "下载中… {pct} %"),
    "maj_erreur": (
        "La mise à jour a échoué :\n{e}\n\nOuvrir la page de téléchargement ?",
        "The update failed:\n{e}\n\nOpen the download page?",
        "アップデートに失敗しました：\n{e}\n\nダウンロードページを開きますか？",
        "La actualización falló:\n{e}\n\n¿Abrir la página de descarga?",
        "A atualização falhou:\n{e}\n\nAbrir a página de transferência?",
        "Обновление не удалось:\n{e}\n\nОткрыть страницу загрузки?",
        "更新失败：\n{e}\n\n打开下载页面吗？"),
    "maj_page": (
        "La version {version} est disponible (tu as la {actuelle}).\n\nOuvrir la page de téléchargement ?",
        "Version {version} is available (you have {actuelle}).\n\nOpen the download page?",
        "バージョン {version} が利用できます（現在 {actuelle}）。\n\nダウンロードページを開きますか？",
        "La versión {version} está disponible (tienes la {actuelle}).\n\n¿Abrir la página de descarga?",
        "A versão {version} está disponível (tens a {actuelle}).\n\nAbrir a página de transferência?",
        "Доступна версия {version} (у вас {actuelle}).\n\nОткрыть страницу загрузки?",
        "版本 {version} 已发布（当前为 {actuelle}）。\n\n打开下载页面吗？"),
    "badge_origine": ("●  Jeu d'origine (DLL non installée)", "●  Original game (DLL not installed)",
                      "●  元のゲーム（DLL未インストール）", "●  Juego original (DLL no instalada)",
                      "●  Jogo original (DLL não instalada)", "●  Исходная игра (DLL не установлена)",
                      "●  原版游戏（未安装 DLL）"),
    "badge_version": ("●  Version de bhd.exe non prise en charge : le randomizer restera inactif (jeu inchangé).",
                      "●  Unsupported bhd.exe version: the randomizer will stay inactive (game unchanged).",
                      "●  未対応の bhd.exe のバージョンです：ランダマイザーは動作しません（ゲームは変更されません）。",
                      "●  Versión de bhd.exe no compatible: el randomizer quedará inactivo (juego sin cambios).",
                      "●  Versão do bhd.exe não suportada: o randomizer ficará inativo (jogo inalterado).",
                      "●  Версия bhd.exe не поддерживается: рандомайзер будет неактивен (игра не изменится).",
                      "●  不支持此 bhd.exe 版本：随机器将保持停用（游戏不变）。"),
    "badge_seed": ("●  Seed {graine}{armes}", "●  Seed {graine}{armes}", "●  シード {graine}{armes}",
                   "●  Seed {graine}{armes}", "●  Seed {graine}{armes}", "●  Сид {graine}{armes}",
                   "●  种子 {graine}{armes}"),
    "badge_armes": (" · armes", " · weapons", " · 武器", " · armas", " · armas", " · оружие", " · 武器"),
    "badge_aucune_seed": ("●  Aucune seed installée", "●  No seed installed", "●  シード未インストール",
                          "●  Ninguna seed instalada", "●  Nenhuma seed instalada", "●  Сид не установлен",
                          "●  未安装种子"),

    "proton_titre": ("Steam Deck / Linux : option de lancement du jeu", "Steam Deck / Linux: game launch option",
                     "Steam Deck / Linux：ゲームの起動オプション", "Steam Deck / Linux: opción de lanzamiento del juego",
                     "Steam Deck / Linux: opção de inicialização do jogo",
                     "Steam Deck / Linux: параметр запуска игры", "Steam Deck / Linux：游戏启动选项"),
    "proton_note": ("Le jeu tourne sous Proton : colle cette option une fois dans Steam (Propriétés du jeu → "
                    "Options de lancement) pour que la DLL soit chargée.",
                    "The game runs under Proton: paste this option once in Steam (game Properties → Launch "
                    "Options) so the DLL is loaded.",
                    "ゲームは Proton で動作します：DLL を読み込ませるため、Steam（ゲームのプロパティ → 起動オプション）に"
                    "この設定を一度貼り付けてください。",
                    "El juego funciona con Proton: pega esta opción una vez en Steam (Propiedades del juego → "
                    "Opciones de lanzamiento) para que se cargue la DLL.",
                    "O jogo corre no Proton: cola esta opção uma vez no Steam (Propriedades do jogo → Opções "
                    "de inicialização) para que a DLL seja carregada.",
                    "Игра работает через Proton: один раз вставьте этот параметр в Steam (Свойства игры → "
                    "Параметры запуска), чтобы DLL загружалась.",
                    "游戏通过 Proton 运行：请将此选项粘贴到 Steam（游戏属性 → 启动选项）中一次，以便加载 DLL。"),
    "proton_dinput8": ("Ajouter dinput8.dll (pour BhdTool ou un autre mod qui l'utilise)",
                       "Also load dinput8.dll (for BhdTool or another mod that uses it)",
                       "dinput8.dll も読み込む（BhdTool など、これを使う MOD 用）",
                       "Cargar también dinput8.dll (para BhdTool u otro mod que lo use)",
                       "Carregar também dinput8.dll (para o BhdTool ou outro mod que o use)",
                       "Также загружать dinput8.dll (для BhdTool или другого мода, который её использует)",
                       "同时加载 dinput8.dll（用于 BhdTool 或其他使用它的模组）"),
    "proton_detecte": ("  · détecté dans le dossier du jeu", "  · found in the game folder", "  ・ゲームフォルダーで検出",
                       "  · detectado en la carpeta del juego", "  · detectado na pasta do jogo",
                       "  · найден в папке игры", "  · 已在游戏文件夹中检测到"),
    "copier": ("Copier", "Copy", "コピー", "Copiar", "Copiar", "Копировать", "复制"),
    "copier_option": ("Copier l'option de lancement", "Copy launch option", "起動オプションをコピー",
                      "Copiar opción de lanzamiento", "Copiar opção de inicialização", "Копировать параметр запуска",
                      "复制启动选项"),
    "copie_ok": ("Option de lancement copiée : colle-la dans Steam, Propriétés du jeu → Options de lancement.",
                 "Launch option copied: paste it in Steam, game Properties → Launch Options.",
                 "起動オプションをコピーしました：Steam のゲームのプロパティ → 起動オプションに貼り付けてください。",
                 "Opción de lanzamiento copiada: pégala en Steam, Propiedades del juego → Opciones de lanzamiento.",
                 "Opção de inicialização copiada: cola-a no Steam, Propriedades do jogo → Opções de inicialização.",
                 "Параметр запуска скопирован: вставьте его в Steam, Свойства игры → Параметры запуска.",
                 "已复制启动选项：请粘贴到 Steam 的 游戏属性 → 启动选项 中。"),

    # ------------------------------------------------------------ carte Partie
    "personnage": ("Personnage", "Character", "キャラクター", "Personaje", "Personagem", "Персонаж", "角色"),
    "difficulte": ("Difficulté", "Difficulty", "難易度", "Dificultad", "Dificuldade", "Сложность", "难度"),
    "a_venir": ("à venir", "coming soon", "近日対応", "próximamente", "em breve", "скоро", "即将推出"),
    "diff_Très facile": ("Débutant", "Very Easy", "ベリーイージー", "Muy fácil", "Muito fácil", "Очень легко",
                         "非常简单"),
    "diff_Facile": ("Facile", "Easy", "イージー", "Fácil", "Fácil", "Легко", "简单"),
    "diff_Normal": ("Normal", "Normal", "ノーマル", "Normal", "Normal", "Нормально", "普通"),
    "diff_Difficile": ("Expert", "Hard", "ハード", "Difícil", "Difícil", "Сложно", "困难"),
    "diff_Real Survival": ("Real Survival", "Real Survival", "リアルサバイバル", "Real Survival", "Real Survival",
                           "Real Survival", "Real Survival"),

    # ------------------------------------------------------------ carte Options
    "armes_aleatoires": ("Armes aléatoires", "Random weapons", "武器もランダム", "Armas aleatorias",
                         "Armas aleatórias", "Случайное оружие", "随机武器"),
    "note_armes": (
        "Les armes de base du jeu sont mélangées avec les objets. Décoche celles qui doivent rester à leur place.",
        "The game's standard weapons are shuffled with the items. Untick those that should stay in place.",
        "ゲームの基本武器もアイテムと一緒にシャッフルされます。元の場所に残したい武器はチェックを外してください。",
        "Las armas básicas del juego se mezclan con los objetos. Desmarca las que deban quedarse en su sitio.",
        "As armas básicas do jogo são baralhadas com os itens. Desmarca as que devem ficar no lugar.",
        "Обычное оружие игры перемешивается с предметами. Снимите отметку с того, что должно остаться на месте.",
        "游戏的基础武器会与物品一起打乱。取消勾选要留在原位的武器。"),
    "arme_pistolet": ('Pistolet', 'Handgun', 'ハンドガン', 'Pistola', 'Pistola', 'Пистолет', '手枪'),
    "arme_fusil_pompe": ('Fusil à pompe', 'Shotgun', 'ショットガン', 'Escopeta', 'Espingarda', 'Дробовик', '霰弹枪'),
    "arme_fusil_assaut": ("Fusil d'assaut", 'Assault shotgun', 'アサルトショットガン', 'Escopeta de asalto', 'Espingarda de assalto', 'Штурмовой дробовик', '突击霰弹枪'),
    "arme_lance_grenades": ('Lance-grenades', 'Grenade launcher', 'グレネードランチャー', 'Lanzagranadas', 'Lança-granadas', 'Гранатомёт', '榴弹发射器'),
    "arme_lance_flammes": ('Lance-flammes', 'Flamethrower', '火炎放射器', 'Lanzallamas', 'Lança-chamas', 'Огнемёт', '火焰喷射器'),
    "arme_autodefense": ("Pistolet d'autodéfense", 'Self-defense gun', '護身用ハンドガン', 'Pistola de autodefensa', 'Pistola de autodefesa', 'Пистолет самообороны', '自卫手枪'),
    "arme_lance_roquettes": ('Lance-roquettes (fin du jeu)', 'Rocket launcher (end of game)', 'ロケットランチャー（終盤）', 'Lanzacohetes (final del juego)', 'Lança-foguetes (fim do jogo)', 'Ракетница (конец игры)', '火箭筒（游戏结尾）'),
    "arme_couteau_araignee": ("Couteau (salle de l'araignée)", "Knife (spider room)", "ナイフ（クモの部屋）",
                              "Cuchillo (sala de la araña)", "Faca (sala da aranha)", "Нож (комната паука)",
                              "小刀（蜘蛛房间）"),
    "arme_magnum": ("Magnum", "Magnum", "マグナム", "Magnum", "Magnum", "Магнум", "麦格农"),
    "chris_uniquement": ('Chris uniquement', 'Chris only', 'クリスのみ', 'solo Chris', 'só Chris', 'только Крис', '仅克里斯'),
    "jill_uniquement": ('Jill uniquement', 'Jill only', 'ジルのみ', 'solo Jill', 'só Jill', 'только Джилл', '仅吉尔'),
    "cles_aleatoires": ("Clés aléatoires", "Random keys", "鍵もランダム", "Llaves aleatorias", "Chaves aleatórias",
                        "Случайные ключи", "随机钥匙"),
    "ennemis_aleatoires": ("Ennemis aléatoires", "Random enemies", "敵もランダム", "Enemigos aleatorios",
                           "Inimigos aleatórios", "Случайные враги", "随机敌人"),
    "carte_armes": ("Armes", "Weapons", "武器", "Armas", "Armas", "Оружие", "武器"),
    "carte_cles": ("Clés et objets d'énigme", "Keys and puzzle items", "鍵と謎解きアイテム",
                   "Llaves y objetos de puzle", "Chaves e itens de enigma", "Ключи и предметы для головоломок",
                   "钥匙与谜题物品"),
    "vieille_109": ("Baignoire (salle de bain du couloir sinueux)", "Bathtub (winding corridor bathroom)",
                    "浴槽（曲がりくねった廊下の浴室）", "Bañera (baño del pasillo sinuoso)",
                    "Banheira (casa de banho do corredor sinuoso)", "Ванна (ванная извилистого коридора)", "浴缸（弯曲走廊的浴室）"),
    "vieille_10e": ("Armoire de la chambre du chercheur", "Wardrobe in the researcher's bedroom", "研究員の寝室のクローゼット",
                    "Armario del dormitorio del investigador", "Armário do quarto do pesquisador",
                    "Шкаф в спальне исследователя", "研究员卧室的衣柜"),
    "vieille_118": ("Local est (rez-de-chaussée)", "East wing storeroom (ground floor)", "東側倉庫（1 階）",
                    "Almacén este (planta baja)", "Arrecadação leste (rés-do-chão)", "Восточная кладовая (первый этаж)",
                    "东侧储藏室（一楼）"),
    "vieille_209": ("Commode de la chambre (1er étage)", "Dresser in the bedroom (upper floor)", "寝室のたんす（2 階）",
                    "Cómoda del dormitorio (primer piso)", "Cômoda do quarto (andar de cima)",
                    "Комод в спальне (второй этаж)", "卧室的五斗柜（二楼）"),
    "vieille_21c": ("Étagère de la cuisine (sous-sol)", "Shelf in the kitchen (basement)", "キッチンの棚（地下）",
                    "Estante de la cocina (sótano)", "Prateleira da cozinha (cave)", "Полка на кухне (подвал)",
                    "厨房的架子（地下）"),
    "disque_mo_93": ("Statue du tigre (manoir)", "Tiger statue (mansion)", "虎の像（洋館）", "Estatua del tigre (mansión)",
                     "Estátua do tigre (mansão)", "Статуя тигра (особняк)", "老虎雕像（洋馆）"),
    "disque_mo_94": ("Escalier du labo", "Laboratory stairway", "研究所の階段", "Escalera del laboratorio",
                     "Escada do laboratório", "Лестница лаборатории", "研究所楼梯"),
    "disque_mo_95": ("Salle des données visuelles (labo)", "Visual data room (laboratory)", "映像資料室（研究所）",
                     "Sala de datos visuales (laboratorio)", "Sala de dados visuais (laboratório)",
                     "Комната видеоданных (лаборатория)", "影像资料室（研究所）"),
    "carte_cles_seules": ("Clés", "Keys", "鍵", "Llaves", "Chaves", "Ключи", "钥匙"),
    "carte_enigmes": ("Objets d'énigme", "Puzzle items", "謎解きアイテム", "Objetos de puzle", "Itens de enigma",
                      "Предметы для головоломок", "谜题物品"),
    "carte_bouteilles": ("Bouteilles vides (V-JOLT, Jill)", "Empty bottles (V-JOLT, Jill)", "空き瓶（V-JOLT、ジル）",
                         "Botellas vacías (V-JOLT, Jill)", "Garrafas vazias (V-JOLT, Jill)",
                         "Пустые бутылки (V-JOLT, Джилл)", "空瓶（V-JOLT，吉尔）"),
    "carte_gourde": ("Gourde", "Fuel canteen", "水筒", "Cantimplora", "Cantil", "Фляга", "水壶"),
    "gourde_aleatoire": ("Gourde aléatoire", "Random fuel canteen", "水筒もランダム", "Cantimplora aleatoria",
                         "Cantil aleatório", "Случайная фляга", "随机水壶"),
    "note_gourde_aleatoire": (
        "La gourde (pour brûler les corps) est mélangée avec les objets.",
        "The fuel canteen (to burn bodies) is shuffled with the items.",
        "水筒（死体を燃やすため）がアイテムと一緒にシャッフルされます。",
        "La cantimplora (para quemar cuerpos) se mezcla con los objetos.",
        "O cantil (para queimar corpos) é baralhado com os itens.",
        "Фляга (чтобы сжигать тела) перемешивается с предметами.",
        "水壶（用于烧毁尸体）会与物品一起打乱。"),
    "gourde_remplie": ("Gourde remplie au ramassage", "Canteen already filled", "水筒を満タンで入手",
                       "Cantimplora ya llena", "Cantil já cheio", "Фляга уже наполнена", "水壶拾取时已装满"),
    "note_gourde_remplie": (
        "La gourde contient déjà ses 2 charges de kérosène quand on la ramasse.",
        "The canteen already holds its 2 charges of kerosene when you pick it up.",
        "拾った時点で水筒に灯油が2回分入っています。",
        "La cantimplora ya contiene sus 2 cargas de queroseno al recogerla.",
        "O cantil já contém as suas 2 cargas de querosene ao ser apanhado.",
        "Когда вы подбираете флягу, в ней уже 2 заряда керосина.",
        "拾取时水壶里已经有 2 次份的煤油。"),
    "modeles_sol_ok": ("Modèles au sol du couteau et des armes infinies fabriqués à partir des fichiers du jeu.",
                       "Ground models for the knife and the infinite weapons built from the game files.",
                       "ナイフと無限武器の床置きモデルをゲームのファイルから作成しました。",
                       "Modelos en el suelo del cuchillo y de las armas infinitas creados a partir de los archivos del juego.",
                       "Modelos no chão da faca e das armas infinitas criados a partir dos ficheiros do jogo.",
                       "Модели ножа и бесконечного оружия на полу созданы из файлов игры.",
                       "已根据游戏文件生成小刀和无限武器的地面模型。"),
    "modeles_sol_err": ("Modèles au sol non fabriqués ({e}) : le couteau et les armes infinies garderont l'apparence d'un "
                        "autre objet.",
                        "Ground models not built ({e}): the knife and the infinite weapons will look like another item.",
                        "床置きモデルを作成できませんでした（{e}）：ナイフと無限武器は別のアイテムの見た目になります。",
                        "No se crearon los modelos en el suelo ({e}): el cuchillo y las armas infinitas tendrán el "
                        "aspecto de otro objeto.",
                        "Modelos no chão não criados ({e}): a faca e as armas infinitas terão a aparência de outro item.",
                        "Модели на полу не созданы ({e}): нож и бесконечное оружие будут выглядеть как другой предмет.",
                        "未能生成地面模型（{e}）：小刀和无限武器将显示为其他物品的外观。"),
    "enigmes_aleatoires": ("Objets d'énigme aléatoires", "Random puzzle items", "謎解きアイテムもランダム",
                           "Objetos de puzle aleatorios", "Itens de enigma aleatórios",
                           "Случайные предметы для головоломок", "随机谜题物品"),
    "note_enigmes_aleatoires": (
        "Les objets d'énigme cochés (manivelles, masques, batterie, boîtes à bijoux…) sont mélangés avec les "
        "objets. La partie reste toujours finissable. Décoche ceux qui doivent rester à leur place.",
        "The ticked puzzle items (cranks, masks, battery, jewelry boxes…) are shuffled with the items. The game "
        "always stays finishable. Untick those that should stay in place.",
        "チェックした謎解きアイテム（クランク、仮面、バッテリー、宝石箱など）がアイテムと一緒にシャッフルされます。"
        "必ずクリアできます。元の場所に残すものはチェックを外してください。",
        "Los objetos de puzle marcados (manivelas, máscaras, batería, joyeros…) se mezclan con los objetos. La "
        "partida siempre se puede terminar. Desmarca los que deben quedarse en su sitio.",
        "Os itens de enigma marcados (manivelas, máscaras, bateria, porta-joias…) são baralhados "
        "com os itens. O jogo pode sempre ser concluído. Desmarca os que devem ficar no lugar.",
        "Отмеченные предметы для головоломок (рукоятки, маски, батарея, шкатулки…) перемешиваются с предметами. "
        "Игру всегда можно пройти. Снимите отметку с тех, что должны остаться на месте.",
        "勾选的谜题物品（摇柄、面具、电池、首饰盒等）会与物品一起打乱。游戏始终可以通关。取消勾选应保持原位的物品。"
        ""),
    "note_cles_aleatoires": (
        "Les clés du manoir (épée, armure, bouclier, casque, les 5 vieilles clés) et de la résidence (salles 001 et 003, "
        "galerie, salle de contrôle), ainsi que la clé zone haute tension du labo, sont mélangées avec les objets. La partie reste toujours finissable : une clé "
        "n'est jamais cachée derrière la porte qu'elle ouvre. Décoche celles qui doivent rester à leur "
        "place.",
        "The mansion keys (Sword, Armor, Shield, Helmet, the 5 Old Keys) and the residence keys (rooms 001 and 003, Gallery, "
        "Control Room), as well as the lab's Power Area key, are shuffled with the items. The game always stays finishable: a key is never hidden behind "
        "the door it opens. Untick those that should stay in place.",
        "洋館の鍵（剣、鎧、盾、兜、古い鍵5本）と寮の鍵（001号室・003号室、ギャラリー、制御室）、研究所の高圧電流区域の鍵がアイテムと一緒に"
        "シャッフルされます。必ずクリアできます：鍵がその鍵で開く扉の奥に隠れることはありません。元の場所に残す鍵は"
        "チェックを外してください。",
        "Las llaves de la mansión (espada, armadura, escudo, casco, las 5 llaves viejas) y de la residencia (salas 001 y 003, "
        "galería, sala de control), así como la llave de la zona de alta tensión del laboratorio, se mezclan con los objetos. La partida siempre se puede terminar: una llave nunca "
        "queda detrás de la puerta que abre. Desmarca las que deben quedarse en su sitio.",
        "As chaves da mansão (espada, armadura, escudo, elmo, as 5 chaves velhas) e da residência "
        "(salas 001 e 003, galeria, sala de controlo), além da chave da área de alta tensão do "
        "laboratório, são baralhadas com os itens. O jogo pode sempre ser concluído: uma chave "
        "nunca fica atrás da porta que abre. Desmarca as que devem ficar no lugar.",
        "Ключи особняка (меча, доспехов, щита, шлема, 5 старых ключей) и общежития (комнаты 001 и 003, галерея, "
        "диспетчерская), а также ключ от зоны высокого напряжения в лаборатории, перемешиваются с предметами. Игру всегда можно пройти: ключ никогда не лежит за дверью, "
        "которую он открывает. Снимите отметку с тех, что должны остаться на месте.",
        "洋馆钥匙（剑、盔甲、盾牌、头盔、5 把旧钥匙）和宿舍钥匙（001 和 003 号房、画廊、控制室）以及研究所的高压电区钥匙会与物品一起打乱。游戏"
        "始终可以通关：钥匙绝不会藏在它所打开的门后面。取消勾选应保持原位的钥匙。"),
    "gen_cles_echec": ("Impossible de placer les clés pour cette graine : essaie une autre graine.",
                       "Could not place the keys for this seed: try another seed.",
                       "このシードでは鍵を配置できません：別のシードを試してください。",
                       "No se pudieron colocar las llaves con esta semilla: prueba otra.",
                       "Não foi possível colocar as chaves com esta seed: tenta outra.",
                       "Не удалось расставить ключи для этого сида: попробуйте другой.",
                       "无法为此种子放置钥匙：请换一个种子。"),
    "role_releves": ("Tests et relevés des objets", "Testing and item surveys", "テストとアイテム調査",
                     "Pruebas y registro de objetos", "Testes e levantamento dos itens",
                     "Тестирование и сбор предметов", "测试与物品记录"),
    "role_beta_releves": ("Bêta-test et relevés des objets", "Beta testing and item surveys",
                          "ベータテストとアイテム調査", "Pruebas beta y registro de objetos",
                          "Testes beta e levantamento dos itens", "Бета-тестирование и сбор предметов",
                          "测试与物品记录"),
    "role_beta": ("Bêta-testeur", "Beta tester", "ベータテスター", "Beta tester", "Beta tester",
                  "Бета-тестер", "测试玩家"),
    "serre_dangereuse": ("Objets importants dans la serre", "Important items in the greenhouse",
                         "温室に重要なアイテム", "Objetos importantes en el invernadero",
                         "Itens importantes na estufa", "Важные предметы в оранжерее", "温室里的重要物品"),
    "capsule_pleine": ("Capsule de carburant pleine au ramassage", "Fuel capsule already full",
                       "燃料カプセルを満タンで入手", "Cápsula de combustible ya llena", "Cápsula de combustível já cheia",
                       "Топливная капсула уже заполнена", "燃料舱拾取时已装满"),
    "note_capsule_pleine": (
        "Normalement, la capsule de carburant du labo est vide et on la remplit sur place. Coché : elle est déjà pleine "
        "quand on la ramasse. Attention : si tu cours, si tu te fais attaquer ou si tu tires en l'ayant sur toi, elle "
        "explose (mort immédiate). Range-la vite dans une malle et marche jusqu'au générateur du labo.",
        "Normally, the lab's fuel capsule is empty and you fill it on site. Ticked: it is already full when you pick it "
        "up. Careful: if you run, get attacked or shoot while carrying it, it explodes (instant death). Put it in an "
        "item box quickly and walk to the lab's generator.",
        "通常、研究所の燃料カプセルは空で、その場で満タンにします。オン：拾った時点で満タンです。注意：持ったまま"
        "走る、攻撃を受ける、撃つと爆発します（即死）。すぐにアイテムボックスにしまい、研究所の発電機まで歩いて"
        "運びましょう。",
        "Normalmente, la cápsula de combustible del laboratorio está vacía y se llena allí. Marcado: ya está llena al "
        "recogerla. Cuidado: si corres, te atacan o disparas llevándola, explota (muerte inmediata). Guárdala pronto en "
        "un baúl y camina hasta el generador del laboratorio.",
        "Normalmente, a cápsula de combustível do laboratório está vazia e é enchida lá. Marcado: "
        "já está cheia ao ser apanhada. Cuidado: se correres, fores atacado ou disparares com ela, "
        "ela explode (morte imediata). Guarda-a logo num baú e vai a andar até ao gerador do "
        "laboratório.",
        "Обычно топливная капсула лаборатории пуста, и её заправляют на месте. Включено: она уже заполнена, когда вы "
        "её подбираете. Осторожно: если бежать, получить удар или стрелять, имея её при себе, она взрывается "
        "(мгновенная смерть). Скорее уберите её в сундук и идите шагом к генератору лаборатории.",
        "通常，研究所的燃料舱是空的，需要在那里装满。勾选后：拾取时它已经装满。注意：携带它时奔跑、被攻击或开枪，"
        "它会爆炸（立即死亡）。尽快把它放进物品箱，然后步行到研究所的发电机。"),
    'autodefense_partout': ("Pistolet d'autodéfense partout",
        'Self-defense guns everywhere',
        '護身用ピストルだらけ',
        'Pistolas de autodefensa por todas partes',
        "Pistolas de autodefesa por todo o lado",
        'Пистолеты самообороны повсюду',
        '到处都是自卫手枪'),
    'note_autodefense_partout': ("Chaque objet coché ci-dessous devient un pistolet d'autodéfense avec une seule balle. Décoche ce que tu veux garder : sans rubans encreurs, tu ne peux presque plus sauvegarder. Clés, objets d'énigme et armes ne changent pas.",
        'Every item ticked below becomes a self-defense gun with a single bullet. Untick what you want to keep: without ink ribbons, you can hardly save anymore. Keys, puzzle items and weapons do not change.',
        '下でオンにしたアイテムはすべて、弾が1発だけの護身用ピストルになります。残したいものはオフにしてください。インクリボンが無いと、ほとんどセーブできなくなります。鍵、謎解きアイテム、武器は変わりません。',
        'Cada objeto marcado abajo se convierte en una pistola de autodefensa con una sola bala. Desmarca lo que quieras conservar: sin cintas de tinta, casi no podrás guardar. Las llaves, los objetos de puzle y las armas no cambian.',
        "Cada item marcado abaixo torna-se uma pistola de autodefesa com uma única bala. Desmarca o que quiseres manter: sem fitas de tinta, quase não poderás guardar o jogo. Chaves, itens de enigma e armas não mudam.",
        'Каждый предмет, отмеченный ниже, становится пистолетом самообороны с одной пулей. Снимите отметку с того, что хотите оставить: без красящих лент сохраняться почти невозможно. Ключи, предметы для головоломок и оружие не меняются.',
        '下方勾选的每件物品都会变成只有一发子弹的自卫手枪。取消勾选想保留的物品：没有色带就几乎无法存档。钥匙、谜题物品和武器不变。'),
    'gen_autodefense_partout': ("Remplacés par des pistolets d'autodéfense : {liste}.",
        'Replaced with self-defense guns: {liste}.',
        '護身用ピストルに変更：{liste}。',
        'Sustituidos por pistolas de autodefensa: {liste}.',
        'Substituídos por pistolas de autodefesa: {liste}.',
        'Заменены пистолетами самообороны: {liste}.',
        '已替换为自卫手枪：{liste}。'),
    "autodefense_depart": ("Pistolet d'autodéfense au départ possible", "Self-defense gun possible at the start",
                           "開始時に護身用ピストルの可能性", "Pistola de autodefensa posible al inicio",
                           "Pistola de autodefesa possível no início", "Пистолет самообороны в начале игры",
                           "开局可能获得自卫手枪"),
    "note_autodefense_depart": (
        "Avec « Arme garantie au départ » : le pistolet d'autodéfense (une seule balle) compte comme une arme de départ. "
        "Il peut être tiré au sort, avec la même chance que chaque arme (Chris : en plus du couteau ; Jill : à la place "
        "du pistolet). Il ne tombe jamais à la place du couteau ; s'il n'est pas tiré, il peut être n'importe où ailleurs, malle de départ comprise.",
        "With “Guaranteed starting weapon”: the self-defense gun (a single bullet) counts as a starting weapon. It can "
        "be drawn, with the same chance as each weapon (Chris: on top of the knife; Jill: instead of the handgun). It "
        "never lands in place of the knife; if it is not drawn, it can be anywhere else, starting item box included.",
        "「開始時に武器を保証」と併用：護身用ピストル（弾は1発のみ）が開始時の武器として扱われます。各武器と同じ確率で"
        "選ばれることがあります（クリス：ナイフに加えて、ジル：ハンドガンの代わりに）。ナイフの代わりに"
        "入ることはありません。選ばれなかった場合は、開始時のアイテムボックスを含むどこにでも出ます。",
        "Con «Arma garantizada al inicio»: la pistola de autodefensa (una sola bala) cuenta como un arma inicial. "
        "Puede salir en el sorteo, con la misma probabilidad que cada arma (Chris: además del cuchillo; Jill: en lugar "
        "de la pistola). Nunca cae en lugar del cuchillo; si no sale, puede estar en cualquier otro sitio, baúl inicial incluido.",
        "Com “Arma garantida no início”: a pistola de autodefesa (uma única bala) conta como uma "
        "arma inicial. Pode sair no sorteio, com a mesma probabilidade de cada arma (Chris: além "
        "da faca; Jill: no lugar da pistola). Nunca vem no lugar da faca; se não sair, pode estar "
        "em qualquer outro lado, baú inicial incluído.",
        "С «Гарантированным оружием в начале»: пистолет самообороны (всего один патрон) считается стартовым оружием. "
        "Он может выпасть при жеребьёвке с тем же шансом, что и любое оружие (Крис: в дополнение к ножу; Джилл: вместо "
        "пистолета). Он никогда не оказывается на месте ножа; если он не выпал, он может быть где угодно, включая стартовый сундук.",
        "配合“开局保证武器”：自卫手枪（只有一发子弹）算作开局武器。它可能被抽中，概率与每种武器相同（克里斯：在小刀之外"
        "额外获得；吉尔：代替手枪）。它绝不会出现在小刀的位置；若未被抽中，可能出现在其他任何地方，包括开局物品箱。"),
    "lance_flammes_aleatoire": ("Lance-flammes mélangé (Chris)", "Flamethrower shuffled (Chris)",
                                "火炎放射器をシャッフル（クリス）", "Lanzallamas mezclado (Chris)",
                                "Lança-chamas baralhado (Chris)", "Огнемёт перемешан (Крис)", "火焰喷射器随机放置（克里斯）"),
    "note_lance_flammes_aleatoire": (
        "Le lance-flammes s'accroche au panneau du couloir droit de la grotte pour ouvrir la porte. Coché : il est "
        "caché ailleurs, et un autre objet est à sa place dans le passage du rocher. Attention : ramasser cet objet "
        "referme la porte derrière toi. Aie le lance-flammes dans ton inventaire avant de passer cette porte, sinon tu "
        "restes bloqué.",
        "The flamethrower is hung on the panel in the cave's straight passage to open the door. Ticked: it is hidden "
        "elsewhere, and another item takes its place in the boulder passage. Warning: picking up that item closes the "
        "door behind you. Have the flamethrower in your inventory before going through that door, or you will be "
        "stuck.",
        "火炎放射器は洞窟の一本道のパネルに掛けて扉を開けます。オン：別の場所に隠され、岩の通路には別のアイテムが置か"
        "れます。注意：そのアイテムを拾うと背後の扉が閉まります。その扉を通る前に火炎放射器をインベントリに入れておか"
        "ないと、出られなくなります。",
        "El lanzallamas se cuelga en el panel del pasillo recto de la cueva para abrir la puerta. Marcado: está "
        "escondido en otro lugar, y otro objeto ocupa su sitio en el pasillo de la roca. Atención: recoger ese objeto "
        "cierra la puerta detrás de ti. Lleva el lanzallamas en el inventario antes de cruzar esa puerta o te quedarás "
        "atrapado.",
        "O lança-chamas é pendurado no painel do corredor reto da caverna para abrir a porta. "
        "Marcado: fica escondido noutro sítio, e outro item ocupa o lugar dele no corredor da "
        "rocha. Atenção: apanhar esse item fecha a porta atrás de ti. Tem o lança-chamas no "
        "inventário antes de passares por essa porta, ou ficas preso.",
        "Огнемёт вешают на панель в прямом коридоре пещеры, чтобы открыть дверь. Включено: он спрятан в другом месте, "
        "а в коридоре с валуном лежит другой предмет. Осторожно: если подобрать этот предмет, дверь за вами "
        "закроется. Возьмите огнемёт в инвентарь до того, как пройти эту дверь, иначе застрянете.",
        "火焰喷射器要挂在洞穴直道的面板上才能开门。勾选后：它藏在别处，巨石通道里换成另一件物品。注意：拿起那件物品会"
        "关上身后的门。通过那扇门之前，物品栏里必须有火焰喷射器，否则会被困住。"),
    "embleme_dore": ("Emblème doré mélangé", "Golden emblem shuffled", "金のエンブレムをシャッフル",
                     "Emblema dorado mezclado", "Emblema dourado baralhado", "Золотая эмблема перемешана",
                     "金色徽章随机放置"),
    "note_embleme_dore": (
        "Dans la cachette du bar, on prend l'emblème doré et on doit y poser l'emblème pour ressortir. Coché : on y "
        "reçoit un autre objet, et l'emblème doré est caché ailleurs. Attention : si tu n'as pas l'emblème sur toi en "
        "le prenant, tu restes enfermé (recharge ta sauvegarde).",
        "In the bar's hidden room, you take the golden emblem and must place the emblem there to get out. Ticked: you "
        "get another item there, and the golden emblem is hidden elsewhere. Warning: if you don't have the emblem on "
        "you when you take it, you stay locked in (reload your save).",
        "バーの隠し部屋では、金のエンブレムを取り、外に出るにはそこにエンブレムを置く必要があります。オン：そこでは別の"
        "アイテムがもらえ、金のエンブレムは別の場所に隠されます。注意：取るときにエンブレムを持っていないと、閉じ込め"
        "られます（セーブをロードしてください）。",
        "En el escondite del bar, se coge el emblema dorado y hay que poner el emblema allí para salir. Marcado: allí "
        "recibes otro objeto, y el emblema dorado está escondido en otro lugar. Atención: si no llevas el emblema al "
        "cogerlo, te quedas encerrado (carga tu partida).",
        "No esconderijo do bar, apanha-se o emblema dourado e é preciso pôr lá o emblema para "
        "sair. Marcado: recebes lá outro item, e o emblema dourado fica escondido noutro sítio. "
        "Atenção: se não tiveres o emblema contigo ao apanhá-lo, ficas preso (carrega o teu jogo "
        "guardado).",
        "В тайнике бара берут золотую эмблему и, чтобы выйти, должны положить туда эмблему. Включено: там вы "
        "получите другой предмет, а золотая эмблема спрятана в другом месте. Осторожно: если у вас нет с собой "
        "эмблемы, когда вы её берёте, вы останетесь взаперти (загрузите сохранение).",
        "在酒吧的密室里，拿走金色徽章后必须放上徽章才能出去。勾选后：在那里会得到另一件物品，金色徽章藏在别处。"
        "注意：拿取时如果身上没有徽章，就会被困住（请读取存档）。"),
    "fusees_aleatoires": ("Fusées de signalisation n'importe où", "Signal rockets anywhere",
                          "信号弾をどこにでも", "Bengalas en cualquier lugar", "Foguetes de sinalização em qualquer lado",
                          "Сигнальные ракеты где угодно", "信号弹随机放置"),
    "note_fusees_aleatoires": (
        "À la fin du jeu, on utilise l'objet « Fusées de signalisation » (un seul objet) sur l'héliport pour appeler "
        "l'hélicoptère. Coché : cet objet est caché ailleurs dans le jeu, il faut le trouver avant la fin. Important : "
        "sur l'héliport, ramasse aussi l'objet posé à sa place, sinon il ne marchera pas.",
        "At the end of the game, you use the \"Signal Rockets\" item (a single item) on the heliport to call the "
        "helicopter. Ticked: this item is hidden somewhere else in the game, you must find it before the end. "
        "Important: on the heliport, also pick up the item lying in its place, or it won't work.",
        "ゲームの最後に、ヘリポートで「信号弾」（アイテム 1 つ）を使ってヘリを呼びます。オン：このアイテムはゲーム内の"
        "別の場所に隠され、最後までに見つける必要があります。重要：ヘリポートでは、その代わりに置かれたアイテムも"
        "拾ってください。拾わないと使えません。",
        "Al final del juego, se usa el objeto «Bengalas» (un solo objeto) en el helipuerto para llamar al helicóptero. "
        "Marcado: este objeto está escondido en otro lugar del juego y hay que encontrarlo antes del final. "
        "Importante: en el helipuerto, recoge también el objeto que hay en su lugar, si no, no funcionará.",
        "No fim do jogo, o item «Signal Rockets» (um único item) é usado no heliporto para chamar "
        "o helicóptero. Marcado: esse item fica escondido noutro sítio do jogo e é preciso "
        "encontrá-lo antes do fim. Importante: no heliporto, apanha também o item deixado no lugar "
        "dele, senão ele não funciona.",
        "В конце игры предметом «Signal Rockets» (это один предмет) на вертолётной площадке вызывают вертолёт. "
        "Включено: этот предмет спрятан в другом месте игры, его нужно найти до конца. Важно: на площадке подберите "
        "и предмет, лежащий на его месте, иначе он не сработает.",
        "游戏最后要在直升机坪使用“信号弹”（只有一个物品）呼叫直升机。勾选后：这个物品被藏在游戏中的其他地方，必须在结局前"
        "找到。重要：在直升机坪上，也要捡起放在它原位置的物品，否则它无法使用。"),
    "note_serre_dangereuse": (
        "Dans la serre, si on ouvre le mauvais tuyau, les plantes meurent : les objets mélangés à la place des "
        "plantes peuvent alors être détruits. Coché : n'importe quel objet peut remplacer une plante, armes, "
        "clés et objets d'énigme compris. Décoché : seuls des objets ordinaires (herbes, munitions…) remplacent "
        "les plantes.",
        "In the greenhouse, opening the wrong pipe kills the plants: the shuffled items placed instead of the plants "
        "can then be destroyed. Ticked: any item can replace a plant, weapons, keys and puzzle items included. Unticked: "
        "only ordinary items (herbs, ammo…) replace the plants.",
        "温室で間違ったパイプを開けると植物が枯れ、植物の代わりに置かれたアイテムが失われることがあります。オン："
        "武器、鍵、謎解きアイテムを含むどのアイテムも植物の代わりになります。オフ：植物の代わりになるのは普通のアイテム"
        "（ハーブ、弾薬など）だけです。",
        "En el invernadero, si abres la tubería equivocada, las plantas mueren: los objetos mezclados que sustituyen a "
        "las plantas pueden destruirse. Marcada: cualquier objeto puede sustituir a una planta, armas, llaves y "
        "objetos de puzle incluidos. Sin marcar: solo objetos normales (hierbas, munición…) sustituyen a las plantas.",
        "Na estufa, abrir o cano errado mata as plantas: os itens baralhados colocados no lugar "
        "das plantas podem então ser destruídos. Marcada: qualquer item pode substituir uma "
        "planta, armas, chaves e itens de enigma incluídos. Desmarcada: só itens comuns (ervas, "
        "munições…) substituem as plantas.",
        "Если в оранжерее открыть не ту трубу, растения погибнут, и предметы, поставленные вместо растений, могут "
        "исчезнуть. Включено: растение может заменить любой предмет, включая оружие, ключи и предметы для головоломок. Выключено: "
        "растения заменяют только обычные предметы (травы, патроны…).",
        "在温室里打开错误的管道会让植物枯死，取代植物的随机物品可能因此被毁。勾选：任何物品都可能取代植物，包括武器、钥匙"
        "和谜题物品。不勾选：只有普通物品（草药、弹药等）会取代植物。"),
    "partie_nouvelle": ("Nouvelle partie", "New game", "ニューゲーム", "Partida nueva", "Novo jogo", "Новая игра",
                        "新游戏"),
    "note_partie_nouvelle": ("Réponse à « Quel est votre style de jeu ? »",
                             "Answer to “What is your play style?”", "「プレイスタイル」の質問への答え",
                             "Respuesta a la pregunta sobre tu estilo de juego",
                             "Resposta à pergunta sobre o teu estilo de jogo", "Ответ на вопрос о стиле игры",
                             "对“游戏风格”问题的回答"),
    "partie_ufp": ("Une fois de plus", "Once Again", "2周目", "Nueva partida+", "Novo jogo+", "Новая игра+", "二周目"),
    "note_partie_ufp": ("Jeu déjà terminé : on choisit la difficulté par son nom. Les armes infinies débloquées ne sont pas données (voir Armes bonus).",
                        "Game already finished: you pick the difficulty by name. Unlocked infinite weapons are not given (see Bonus weapons).",
                        "クリア後：難易度を名前で選びます。解放済みの無限武器は支給されません（ボーナス武器を参照）。", "Juego ya terminado: eliges la dificultad por su nombre. Las armas infinitas desbloqueadas no se dan (ver Armas extra).",
                        "Jogo já terminado: escolhes a dificuldade pelo nome. As armas infinitas desbloqueadas não são dadas (vê Armas bónus).",
                        "Игра уже пройдена: сложность выбирается по названию. Открытое бесконечное оружие не выдаётся (см. Бонусное оружие).", "已通关：按名称选择难度。已解锁的无限武器不会给予（见奖励武器）。"),
    "note_cle_placard_ufp": ("En « Une fois de plus », le jeu met déjà la clé du placard dans la malle.",
                             "In “Once Again”, the game already puts the Closet Key in the item box.",
                             "2周目では、ゲームがもともとクローゼットのカギをアイテムボックスに入れます。",
                             "En Nueva partida+, el juego ya pone la llave del armario en el baúl.",
                             "No Novo jogo+, o jogo já coloca a chave do armário no baú.",
                             "В новой игре+ игра уже кладёт ключ от кладовой в сундук.",
                             "二周目时，游戏本来就会把衣柜钥匙放进道具箱。"),
    "cle_placard": ("Clé du placard dès le départ", "Closet Key from the start", "最初からクローゼットのカギ",
                    "Llave del armario desde el inicio", "Chave do armário desde o início",
                    "Ключ от кладовой с самого начала", "开局即有衣柜钥匙"),
    "note_cle_placard": (
        "La clé de la salle des costumes est dans la malle dès le début, comme quand on a déjà fini le jeu. "
        "Nouvelle partie seulement (en « Une fois de plus », le jeu la donne déjà).",
        "The key to the costume room is in the item box from the start, as when you have already finished the game. "
        "New game only (in “Once Again”, the game already gives it).",
        "衣装部屋のカギが、クリア後と同じように最初からアイテムボックスに入っています。ニューゲームのみ"
        "（クリアデータからのゲームでは、もともと入っています）。",
        "La llave de la sala de trajes está en el baúl desde el principio, como cuando ya has terminado el juego. "
        "Solo en partida nueva (desde una partida terminada, el juego ya la da).",
        "A chave da sala de roupas está no baú desde o início, como quando já terminaste o jogo. "
        "Só num novo jogo (a partir de um jogo terminado, o jogo já a dá).",
        "Ключ от комнаты с костюмами лежит в сундуке с самого начала, как после прохождения игры. "
        "Только для новой игры (при игре с сохранения пройденной игры он уже есть).",
        "服装间的钥匙从一开始就在道具箱里，就像已经通关时一样。仅限新游戏（从通关存档开始时，游戏本来就会给）。"),
    # retirer des objets du jeu (Jojo, 24/12/2026)
    'carte_retirer': ('Retirer des objets', 'Remove items', 'アイテムを除外', 'Quitar objetos', 'Remover itens', 'Убрать предметы', '移除物品'),
    'note_retirer': ("Les objets cochés ne sont plus dans le jeu : d'autres objets ordinaires prennent leur place. La malle de départ garde les siens, sauf avec « Malle de départ aléatoire ». Au moins une des quatre familles doit rester.",
        'Ticked items are no longer in the game: other ordinary items take their place. The starting item box keeps its own, unless “Random starting item box” is on. At least one of the four groups must stay.',
        'オンにしたアイテムはゲームから無くなり、代わりに他の通常アイテムが置かれます。最初のアイテムボックスの中身は、ボックスのランダム化をオンにしない限りそのままです。4種類のうち少なくとも1つは残す必要があります。',
        'Los objetos marcados ya no están en el juego: otros objetos corrientes ocupan su lugar. El baúl inicial conserva los suyos, salvo con el baúl inicial aleatorio. Al menos uno de los cuatro grupos debe quedarse.',
        'Os itens marcados deixam de existir no jogo: outros itens comuns ocupam o lugar deles. O baú inicial mantém os seus, exceto com o baú inicial aleatório. Pelo menos um dos quatro grupos deve ficar.',
        'Отмеченных предметов в игре больше нет: их место занимают другие обычные предметы. Стартовый сундук сохраняет своё содержимое, если не включён случайный стартовый сундук. Хотя бы одна из четырёх групп должна остаться.',
        '勾选的物品不再出现在游戏中，由其他普通物品代替。初始道具箱保留原有物品，除非开启了随机初始道具箱。四类物品中至少要保留一类。'),
    'sans_soins': ('Sans soins',
        'No healing items',
        '回復アイテムなし',
        'Sin curación',
        'Sem itens de cura',
        'Без лечения',
        '无恢复物品'),
    'note_sans_soins': ("Plus d'herbes, de sprays ni de trousses à ramasser. Les herbes en pot à utiliser sur place restent.",
        'No more herbs, sprays or first aid boxes to pick up. Potted herbs used on the spot stay.',
        'ハーブ、救急スプレー、救急箱は拾えなくなります。その場で使う鉢植えのハーブは残ります。',
        'Ya no hay hierbas, aerosoles ni botiquines que recoger. Las hierbas en maceta que se usan en el sitio se quedan.',
        "Já não há ervas, sprays nem kits para apanhar. As ervas em vaso usadas no local continuam.",
        'Больше нет трав, спреев и аптечек. Травы в горшках, которые используются на месте, остаются.',
        '不再有可拾取的草药、喷雾和急救箱。就地使用的盆栽草药仍然保留。'),
    'sans_munitions': ('Sans munitions',
        'No ammo',
        '弾薬なし',
        'Sin munición',
        "Sem munições",
        'Без боеприпасов',
        '无弹药'),
    'note_sans_munitions': ("Plus aucune munition à ramasser. Les armes gardent celles qu'elles contiennent quand tu les trouves.",
        'No more ammo to pick up. Weapons keep what is loaded in them when you find them.',
        '弾薬は一切拾えなくなります。武器は、見つけた時に装填されている分だけ使えます。',
        'Ya no hay munición que recoger. Las armas conservan la que llevan cargada al encontrarlas.',
        "Já não há munições para apanhar. As armas mantêm as que já têm carregadas quando as encontras.",
        'Больше нет боеприпасов. В оружии остаются те, что были заряжены, когда вы его нашли.',
        '不再有可拾取的弹药。找到武器时，其中已装填的弹药仍然保留。'),
    'sans_rubans': ('Sans rubans encreurs',
        'No ink ribbons',
        'インクリボンなし',
        'Sin cintas de tinta',
        'Sem fitas de tinta',
        'Без красящих лент',
        '无色带'),
    'note_sans_rubans': ("Plus aucun ruban à ramasser : tu ne peux sauvegarder qu'avec ceux de la malle de départ, s'il y en a.",
        'No more ribbons to pick up: you can only save with those in the starting item box, if there are any.',
        'インクリボンは一切拾えなくなります。最初のアイテムボックスにある分でしかセーブできません（ない場合もあります）。',
        'Ya no hay cintas que recoger: solo puedes guardar con las del baúl inicial, si las hay.',
        "Já não há fitas para apanhar: só podes guardar o jogo com as do baú inicial, se houver.",
        'Больше нет лент: сохраняться можно только с лентами из стартового сундука, если они там есть.',
        '不再有可拾取的色带：只能用初始道具箱中的色带存档（如果有的话）。'),
    'sans_defense': ('Sans objets de défense',
        'No defense items',
        '防御アイテムなし',
        'Sin objetos de defensa',
        'Sem itens de defesa',
        'Без предметов защиты',
        '无防御道具'),
    'note_sans_defense': ("Plus de poignards, ni de grenades aveuglantes (Chris) ou de batteries (Jill), pour se dégager d'un ennemi.",
        'No more daggers, flash grenades (Chris) or battery packs (Jill) to break free from an enemy.',
        '敵を振りほどくためのダガー、閃光手榴弾（クリス）、バッテリーパック（ジル）が無くなります。',
        'Ya no hay dagas, granadas cegadoras (Chris) ni baterías (Jill) para librarse de un enemigo.',
        "Já não há punhais, granadas de luz (Chris) nem baterias (Jill) para te soltares de um inimigo.",
        'Больше нет кинжалов, световых гранат (Крис) и батарей (Джилл), чтобы вырваться от врага.',
        '不再有用于挣脱敌人的匕首、闪光手榴弹（克里斯）和电池（吉尔）。'),
    'gen_retires': ('Objets retirés du jeu : {liste}.',
        'Items removed from the game: {liste}.',
        '除外したアイテム：{liste}。',
        'Objetos quitados del juego: {liste}.',
        'Itens removidos do jogo: {liste}.',
        'Убраны из игры: {liste}.',
        '已移除的物品：{liste}。'),
    # niveau des portes aléatoires (Jojo, 25/12/2026) : chiffres mesurés sur des dizaines de seeds par niveau
    'portes_niveau': ('Niveau de difficulté des portes',
        'Door difficulty level',
        'ドアの難易度',
        'Nivel de dificultad de las puertas',
        'Nível de dificuldade das portas',
        'Уровень сложности дверей',
        '门的难度等级'),
    'niveau_facile': ('Facile',
        'Easy',
        'イージー',
        'Fácil',
        'Fácil',
        'Легко',
        '简单'),
    'niveau_normal': ('Normal',
        'Normal',
        'ノーマル',
        'Normal',
        'Normal',
        'Нормально',
        '普通'),
    'niveau_difficile': ('Difficile',
        'Hard',
        'ハード',
        'Difícil',
        'Difícil',
        'Сложно',
        '困难'),
    'note_niveau_facile': ("Le jeu est très ouvert. Dès le début, tu peux aller dans au moins 60 des 117 pièces sans trouver une seule clé. Les clés et objets d'énigme sont plutôt près de l'endroit où ils servent (environ 3 portes en moyenne), et le chemin est raccourci : environ 90 portes à passer jusqu'à la fin. Avec « Serrures aléatoires », elles sont placées pour bloquer peu de pièces : au moins 75 sont ouvertes dès le début.",
        'The game is very open. From the start, you can reach at least 60 of the 117 rooms without finding a single key. Keys and puzzle items are rather close to where they are used (about 3 doors on average), and the path is shortened: about 90 doors to go through until the end. With “Random locks”, locks are placed so they block few rooms: at least 75 are open from the start.',
        'とても開けた構成です。最初から、鍵を1つも見つけなくても117部屋のうち60部屋以上に行けます。鍵と謎解きアイテムは使う場所の比較的近く（平均でドア約3枚）に置かれ、道のりも短くなります。クリアまでに通るドアは約90枚です。「ドアの鍵穴もランダム」では、施錠されたドアがふさぐ部屋は少なくなり、最初から75部屋以上に行けます。',
        'El juego está muy abierto. Desde el principio puedes ir al menos a 60 de las 117 salas sin encontrar ninguna llave. Las llaves y los objetos de puzle están bastante cerca de donde se usan (unas 3 puertas de media), y el camino es más corto: unas 90 puertas hasta el final. Con las cerraduras aleatorias, estas se colocan para bloquear pocas salas: al menos 75 están abiertas desde el principio.',
        "O jogo é bastante aberto. Desde o início, podes ir a pelo menos 60 das 117 salas sem encontrar nenhuma chave. As chaves e os itens de enigma ficam bem perto de onde são usados (cerca de 3 portas em média), e o caminho é mais curto: cerca de 90 portas até ao fim. Com as fechaduras aleatórias, elas são colocadas para bloquear poucas salas: pelo menos 75 ficam abertas desde o início.",
        'Игра очень открытая. С самого начала доступны не менее 60 из 117 комнат без единого ключа. Ключи и предметы для головоломок лежат довольно близко к местам, где они нужны (в среднем около 3 дверей), а путь короче: около 90 дверей до конца. Со случайными замками замки стоят так, чтобы перекрывать мало комнат: с самого начала открыто не менее 75.',
        '游戏非常开放。一开始无需任何钥匙，就能前往117个房间中的至少60个。钥匙和谜题物品离使用地点较近（平均约3扇门），路线也更短：到结局大约要经过90扇门。开启随机门锁时，上锁的门只会挡住较少的房间：一开始至少有75个房间开放。'),
    'note_niveau_normal': ("Rien n'est réglé : portes, serrures, clés et objets d'énigme sont tirés complètement au hasard. Tu peux commencer avec 5 pièces ouvertes comme avec 60, et trouver une clé juste à côté de sa porte ou à l'autre bout du jeu. En moyenne, environ 200 portes à passer jusqu'à la fin, mais ça change beaucoup d'une partie à l'autre.",
        'Nothing is adjusted: doors, locks, keys and puzzle items are drawn completely at random. You may start with 5 open rooms or with 60, and find a key right next to its door or at the other end of the game. On average, about 200 doors to go through until the end, but this varies a lot from one game to the next.',
        '調整なし：ドア、鍵のかかる場所、鍵、謎解きアイテムはすべて完全にランダムです。最初に行ける部屋は5部屋のことも60部屋のこともあり、鍵がドアのすぐ隣にあることも、ゲームの反対側にあることもあります。クリアまでに通るドアは平均約200枚ですが、毎回大きく変わります。',
        'Nada está ajustado: puertas, cerraduras, llaves y objetos de puzle salen totalmente al azar. Puedes empezar con 5 salas abiertas o con 60, y encontrar una llave justo al lado de su puerta o en la otra punta del juego. De media, unas 200 puertas hasta el final, pero cambia mucho de una partida a otra.',
        "Nada é ajustado: portas, fechaduras, chaves e itens de enigma são sorteados totalmente ao acaso. Podes começar com 5 salas abertas ou com 60, e encontrar uma chave mesmo ao lado da sua porta ou do outro lado do jogo. Em média, cerca de 200 portas até ao fim, mas isso varia muito de uma partida para outra.",
        'Ничего не настроено: двери, замки, ключи и предметы для головоломок выбираются полностью случайно. В начале может быть открыто и 5, и 60 комнат, а ключ может лежать рядом со своей дверью или на другом конце игры. В среднем до конца около 200 дверей, но это сильно меняется от игры к игре.',
        '不做任何调整：门、门锁、钥匙和谜题物品完全随机。开局可能只有5个房间开放，也可能有60个；钥匙可能就在门旁边，也可能在游戏的另一头。到结局平均要经过大约200扇门，但每局差别很大。'),
    'note_niveau_difficile': ("Le jeu est très fermé. Au début, tu n'as que 8 à 16 pièces ouvertes, et il faut trouver des clés pour avancer. Clés et objets d'énigme sont placés loin de l'endroit où ils servent (environ 6 portes en moyenne), et le chemin est rallongé, avec beaucoup d'allers-retours : environ 350 portes à passer jusqu'à la fin. Avec « Serrures aléatoires », elles sont placées sur des passages importants : elles bloquent au moins 50 pièces au départ.",
        'The game is very closed. At first, only 8 to 16 rooms are open, and you must find keys to move on. Keys and puzzle items are placed far from where they are used (about 6 doors on average), and the path is longer, with a lot of backtracking: about 350 doors to go through until the end. With “Random locks”, locks are placed on important passages: they block at least 50 rooms at the start.',
        'とても閉ざされた構成です。最初に行けるのは8〜16部屋だけで、進むには鍵を見つける必要があります。鍵と謎解きアイテムは使う場所から遠く（平均でドア約6枚）に置かれ、行き来が多く道のりも長くなります。クリアまでに通るドアは約350枚です。「ドアの鍵穴もランダム」では、施錠されたドアが重要な通路をふさぎ、最初は50部屋以上に行けません。',
        'El juego está muy cerrado. Al principio solo hay de 8 a 16 salas abiertas, y hay que encontrar llaves para avanzar. Las llaves y los objetos de puzle están lejos de donde se usan (unas 6 puertas de media), y el camino es más largo, con muchas idas y vueltas: unas 350 puertas hasta el final. Con las cerraduras aleatorias, estas se colocan en pasos importantes: bloquean al menos 50 salas al principio.',
        "O jogo é bastante fechado. No início, só há 8 a 16 salas abertas, e é preciso encontrar chaves para avançar. Chaves e itens de enigma ficam longe de onde são usados (cerca de 6 portas em média), e o caminho é mais longo, com muitas idas e voltas: cerca de 350 portas até ao fim. Com as fechaduras aleatórias, elas são colocadas em passagens importantes: bloqueiam pelo menos 50 salas no início.",
        'Игра очень закрытая. Вначале открыто всего от 8 до 16 комнат, и чтобы продвинуться, нужно искать ключи. Ключи и предметы для головоломок лежат далеко от мест, где они нужны (в среднем около 6 дверей), а путь длиннее, и часто приходится возвращаться: около 350 дверей до конца. Со случайными замками замки стоят на важных проходах и в начале перекрывают не менее 50 комнат.',
        '游戏非常封闭。开局只有8到16个房间开放，必须找到钥匙才能前进。钥匙和谜题物品离使用地点很远（平均约6扇门），路线更长，需要多次往返：到结局大约要经过350扇门。开启随机门锁时，上锁的门会挡住重要通道：开局至少有50个房间被挡住。'),
    'note_portes_niveau': ("Aux trois niveaux, la partie reste finissable et tu n'es jamais coincé. Les nombres de portes valent pour quelqu'un qui sait déjà où tout se trouve : en cherchant, tu en passeras bien plus. Le niveau ne change ni les ennemis, ni la quantité de soins et de munitions. Avec les options « Sans logique » ou « Fin garantie seulement » de l'onglet Chaos, il règle surtout les pièces ouvertes au début.",
        'At all three levels, the game stays finishable and you never get stuck. The door counts are for someone who already knows where everything is: while searching, you will go through many more. The level changes neither the enemies nor the amount of healing items and ammo. With “No logic” or “Ending guaranteed only” from the Chaos tab, it mostly sets how many rooms are open at the start.',
        'どのレベルでも必ずクリアでき、詰むことはありません。ドアの枚数は、すべての場所を知っている人の場合です。探しながら進むと、もっと多くなります。敵や、回復アイテムと弾薬の量は変わりません。カオスタブの「ロジックなし」や「エンディングだけ保証」では、主に最初に行ける部屋の数だけが変わります。',
        'En los tres niveles, la partida se puede terminar y nunca te quedas atrapado. El número de puertas vale para quien ya sabe dónde está todo: buscando, pasarás muchas más. El nivel no cambia ni los enemigos ni la cantidad de curación y munición. Con las opciones «Sin lógica» o de final garantizado de la pestaña Caos, ajusta sobre todo las salas abiertas al inicio.',
        "Nos três níveis, o jogo pode ser concluído e nunca ficas preso. O número de portas vale para quem já sabe onde está tudo: à procura, passarás por muitas mais. O nível não muda os inimigos nem a quantidade de cura e munições. Com as opções “Sem lógica” ou “Só o final garantido” do separador Caos, ajusta sobretudo as salas abertas no início.",
        'На всех трёх уровнях игру можно пройти, и вы никогда не застрянете. Число дверей указано для того, кто уже знает, где что лежит: в поисках вы пройдёте намного больше. Уровень не меняет ни врагов, ни количество лечения и боеприпасов. С опциями «Без логики» или «только гарантированный финал» на вкладке «Хаос» он влияет в основном на число комнат, открытых в начале.',
        '三个等级都保证可以通关，绝不会卡死。门的数量是按已经知道所有位置的玩家计算的：边找边走会经过更多的门。等级不影响敌人，也不影响恢复物品和弹药的数量。开启混乱选项卡中的“无逻辑”或“仅保证结局”时，它主要只影响开局开放的房间数。'),
    'gen_portes_niveau': ('Niveau des portes : {niveau}.',
        'Door level: {niveau}.',
        'ドアの難易度：{niveau}。',
        'Nivel de las puertas: {niveau}.',
        'Nível das portas: {niveau}.',
        'Уровень дверей: {niveau}.',
        '门的难度：{niveau}。'),
    "portes_aleatoires": ("Portes aléatoires", "Random doors", "ドアもランダム", "Puertas aleatorias",
                          "Portas aleatórias", "Случайные двери", "随机门"),
    "note_portes": (
        "Toutes les portes du jeu sont mélangées ensemble : manoir, cour, résidence et laboratoire. Une porte ramène toujours là d'où on vient, et la partie reste finissable. Active d'office toutes les clés et tous les objets d'énigme aléatoires. Pour l'instant, les fausses portes de chargement ne sont pas mélangées : ce sont celles qui relient deux côtés d'une même pièce, comme dans Aqua Ring Entry (40D). Elles mènent toujours de l'autre côté, comme dans le jeu d'origine.",
        'All the doors in the game are shuffled together: mansion, courtyard, residence and laboratory. A door always takes you back where you came from, and the game stays finishable. Automatically turns on all random keys and random puzzle items. For now, fake loading doors are not shuffled: these are the ones linking two sides of the same room, as in Aqua Ring Entry (40D). They always lead to the other side, as in the original game.',
        '洋館、中庭、寄宿舎、研究所のすべてのドアをまとめてシャッフルします。ドアを戻れば必ず元の部屋に帰れ、必ずクリアできます。すべての鍵と謎解きアイテムのランダム化が自動でオンになります。今のところ、見せかけのロードドアはシャッフルされません。同じ部屋の両側をつなぐドアのことで、Aqua Ring Entry (40D) などにあります。元のゲームと同じく、必ず反対側に出ます。',
        'Todas las puertas del juego se mezclan juntas: mansión, patio, residencia y laboratorio. Una puerta siempre te devuelve al lugar de donde vienes, y la partida se puede terminar. Activa automáticamente todas las llaves y todos los objetos de puzle aleatorios. Por ahora, las falsas puertas de carga no se mezclan: son las que unen dos lados de una misma sala, como en Aqua Ring Entry (40D). Siempre llevan al otro lado, como en el juego original.',
        "Todas as portas do jogo são baralhadas em conjunto: mansão, pátio, residência e laboratório. Uma porta leva sempre de volta ao sítio de onde vieste, e o jogo continua a poder ser concluído. Ativa automaticamente todas as chaves e todos os itens de enigma aleatórios. Por agora, as falsas portas de carregamento não são baralhadas: são as que ligam dois lados da mesma sala, como em Aqua Ring Entry (40D). Levam sempre ao outro lado, como no jogo original.",
        'Все двери игры перемешиваются вместе: особняк, двор, резиденция и лаборатория. Дверь всегда ведёт обратно туда, откуда вы пришли, и игру можно пройти. Автоматически включает все случайные ключи и предметы для головоломок. Пока что ложные двери загрузки не перемешиваются: это двери, соединяющие две стороны одной комнаты, как в Aqua Ring Entry (40D). Они всегда ведут на другую сторону, как в оригинальной игре.',
        '洋馆、庭院、宿舍和研究所的所有门会一起打乱。原路返回总能回到之前的房间，游戏始终可以通关。会自动开启全部随机钥匙和随机谜题物品。目前，假的加载门不会被打乱：它们连接同一房间的两侧，例如 Aqua Ring Entry (40D)。和原版游戏一样，它们总是通向另一侧。'),
    "portes_serrures": (
        'Serrures aléatoires',
        'Random locks',
        'ドアの鍵穴もランダム',
        'Cerraduras aleatorias',
        'Fechaduras aleatórias',
        'Случайные замки',
        '随机门锁'),
    "note_portes_serrures": (
        "Les portes fermées à clé changent aussi : la clé du casque, par exemple, ouvre d'autres portes que d'habitude. Il y a toujours le même nombre de portes pour chaque clé.",
        'The locked doors change too: the Helmet Key, for example, opens different doors than usual. Each key still opens the same number of doors.',
        '鍵のかかったドアも変わります。たとえば兜のカギは、いつもとは違うドアを開けます。それぞれの鍵で開くドアの数は変わりません。',
        'Las puertas cerradas con llave también cambian: la llave del yelmo, por ejemplo, abre puertas distintas de las habituales. Cada llave sigue abriendo el mismo número de puertas.',
        "As portas trancadas também mudam: a chave do elmo, por exemplo, abre portas diferentes das habituais. Cada chave continua a abrir o mesmo número de portas.",
        'Запертые двери тоже меняются: например, ключ со шлемом открывает не те двери, что обычно. Каждый ключ по-прежнему открывает столько же дверей.',
        '上锁的门也会改变：例如头盔钥匙会打开与平常不同的门。每把钥匙能打开的门的数量不变。'),
    "portes_depart": (
        'Pièce de départ aléatoire',
        'Random starting room',
        '開始部屋もランダム',
        'Sala inicial aleatoria',
        'Sala inicial aleatória',
        'Случайная стартовая комната',
        '随机起始房间'),
    "note_portes_depart": (
        "La partie commence dans une pièce au hasard, n'importe où dans le jeu. Le spoiler dit laquelle.",
        'The game starts in a random room, anywhere in the game. The spoiler tells you which one.',
        'ゲーム内のどこかの部屋からランダムに始まります。どの部屋かはネタバレに書かれています。',
        'La partida empieza en una sala al azar, en cualquier parte del juego. El spoiler dice cuál.',
        "O jogo começa numa sala ao acaso, em qualquer parte do jogo. O spoiler diz qual.",
        'Игра начинается в случайной комнате в любом месте игры. В спойлере указано, в какой.',
        '游戏会从任意位置的随机房间开始。剧透中会注明是哪一间。'),
    "portes_placard": (
        'Porte de la salle des costumes',
        'Costume room door',
        '衣装部屋のドア',
        'Puerta de la sala de trajes',
        'Porta da sala de trajes',
        'Дверь костюмерной',
        '服装间的门'),
    'note_portes_placard': ("La porte de la salle des costumes est mélangée avec les autres, et sa clé devient un objet à trouver quelque part dans le jeu, même en « Une fois de plus ». L'option « Clé du placard dès le départ » est désactivée.",
        'The costume room door is shuffled with the others, and its key becomes an item to find somewhere in the game, even in “Once Again”. The “Closet Key from the start” option is turned off.',
        '衣装部屋のドアも一緒にシャッフルされ、そのカギはゲーム内のどこかで見つけるアイテムになります（2周目でも同じ）。「最初からクローゼットのカギ」はオフになります。',
        'La puerta de la sala de trajes se mezcla con las demás, y su llave pasa a ser un objeto que hay que encontrar en el juego, incluso en Nueva partida+. La opción «Llave del armario desde el inicio» se desactiva.',
        "A porta da sala de trajes é baralhada com as outras, e a sua chave passa a ser um item a encontrar algures no jogo, mesmo no Novo jogo+. A opção “Chave do armário desde o início” é desativada.",
        'Дверь костюмерной перемешивается с остальными, а её ключ становится предметом, который нужно найти в игре, даже в новой игре+. Опция «Ключ от кладовой с самого начала» отключается.',
        '服装间的门会与其他门一起打乱，钥匙变成需要在游戏中寻找的物品，二周目也一样。“开局即有衣柜钥匙”选项会被关闭。'),
    'note_cle_placard_portes': ('Désactivée : la porte de la salle des costumes est mélangée (onglet Portes), sa clé est donc à trouver dans le jeu.',
        'Turned off: the costume room door is shuffled (Doors tab), so its key must be found in the game.',
        'オフ：衣装部屋のドアがシャッフルされているため（ドアタブ）、カギはゲーム内で見つける必要があります。',
        'Desactivada: la puerta de la sala de trajes está mezclada (pestaña Puertas), así que su llave hay que encontrarla en el juego.',
        "Desativada: a porta da sala de trajes está baralhada (separador Portas), por isso a chave tem de ser encontrada no jogo.",
        'Отключено: дверь костюмерной перемешана (вкладка «Двери»), поэтому её ключ нужно найти в игре.',
        '已关闭：服装间的门已被打乱（“门”选项卡），钥匙需要在游戏中寻找。'),
    "legende_porte": (
        'Portes',
        'Doors',
        'ドア',
        'Puertas',
        'Portas',
        'Двери',
        '门'),
    "armes_bonus": ("Armes bonus", "Bonus weapons", "ボーナス武器", "Armas extra", "Armas bónus",
                    "Бонусное оружие", "奖励武器"),
    "note_armes_bonus": (
        "Samurai Edge et lance-roquettes à munitions illimitées : normalement débloqués en finissant le jeu "
        "en Normal ou Difficile, en moins de 5 h et en moins de 3 h.",
        "Samurai Edge and rocket launcher with unlimited ammo: normally unlocked by finishing the game "
        "on Normal or Hard in under 5 h and under 3 h.",
        "無限弾のサムライエッジとロケットランチャー：通常はノーマルかハードを5時間以内・3時間以内に"
        "クリアすると手に入ります。",
        "Samurai Edge y lanzacohetes con munición ilimitada: normalmente se desbloquean al terminar el juego "
        "en Normal o Difícil en menos de 5 h y de 3 h.",
        "Samurai Edge e lança-foguetes com munições ilimitadas: normalmente desbloqueados ao "
        "terminar o jogo no Normal ou Difícil em menos de 5 h e de 3 h.",
        "Samurai Edge и ракетница с бесконечными патронами: обычно открываются за прохождение на «Нормально» "
        "или «Сложно» быстрее 5 ч и 3 ч.",
        "无限弹药的武士之刃与火箭筒：通常需以普通或困难难度分别在 5 小时、3 小时内通关解锁。"),
    "aucune_arme": ("Aucune arme cochée : les armes restent à leur place.",
                    "No weapon ticked: weapons stay in place.", "武器が選ばれていません：武器は元の場所のままです。",
                    "Ningún arma marcada: las armas se quedan en su sitio.",
                    "Nenhuma arma marcada: as armas ficam no lugar.",
                    "Оружие не выбрано: оно останется на своих местах.", "未勾选任何武器：武器保持原位。"),
    "bouteilles_aleatoires": ("Bouteilles vides aléatoires (Jill)", "Random empty bottles (Jill)",
                              "空き瓶をランダム化（ジル）", "Botellas vacías aleatorias (Jill)",
                              "Garrafas vazias aleatórias (Jill)", "Случайные пустые бутылки (Джилл)",
                              "随机空瓶（吉尔）"),
    "note_bouteilles_aleatoires": (
        "Les 4 bouteilles vides du V-JOLT (arme chimique contre la Plante 42) sont mélangées comme des objets "
        "ordinaires : elles peuvent arriver trop tard pour le combat.",
        "The 4 empty bottles for V-JOLT (chemical weapon against Plant 42) are shuffled like ordinary items: they may "
        "come too late for the fight.",
        "V-JOLT（植物42用の薬品）の空き瓶4本を普通のアイテムとしてシャッフルします。戦闘に間に合わないことも"
        "あります。",
        "Las 4 botellas vacías del V-JOLT (arma química contra la Planta 42) se mezclan como objetos normales: pueden "
        "llegar demasiado tarde para el combate.",
        "As 4 garrafas vazias do V-JOLT (arma química contra a Planta 42) são baralhadas como "
        "itens comuns: podem chegar demasiado tarde para a luta.",
        "4 пустые бутылки для V-JOLT (химическое оружие против Растения 42) перемешиваются как обычные предметы: "
        "они могут попасться слишком поздно для боя.",
        "用于V-JOLT（对付植物42的化学武器）的4个空瓶会像普通物品一样随机放置：可能来不及用于战斗。"),
    "bouteilles_avant_plante": ("Bouteilles vides avant la Plante 42 (Jill)", "Empty bottles before Plant 42 (Jill)",
                                "植物42より前に空き瓶（ジル）", "Botellas vacías antes de la Planta 42 (Jill)",
                                "Garrafas vazias antes da Planta 42 (Jill)",
                                "Пустые бутылки до Растения 42 (Джилл)", "植物42之前的空瓶（吉尔）"),
    "note_bouteilles_avant_plante": (
        "Les bouteilles vides sont mélangées, mais toujours ramassables avant d'entrer dans la salle de la Plante 42 : "
        "le V-JOLT reste possible pour le combat.",
        "The empty bottles are shuffled, but can always be picked up before entering Plant 42's room: V-JOLT stays "
        "possible for the fight.",
        "空き瓶はシャッフルされますが、植物42の部屋に入る前に必ず拾えます。戦闘でV-JOLTを使えます。",
        "Las botellas vacías se mezclan, pero siempre se pueden recoger antes de entrar en la sala de la Planta 42: "
        "el V-JOLT sigue siendo posible para el combate.",
        "As garrafas vazias são baralhadas, mas podem sempre ser apanhadas antes de entrar na sala "
        "da Planta 42: o V-JOLT continua possível para a luta.",
        "Пустые бутылки перемешиваются, но их всегда можно подобрать до входа в комнату Растения 42: V-JOLT "
        "останется доступен для боя.",
        "空瓶会随机放置，但总能在进入植物42的房间之前拿到：战斗中仍可使用V-JOLT。"),
    "malle_aleatoire": ("Malle de départ aléatoire", "Random starting item box", "スタート時のアイテムボックスをランダム化",
                        "Baúl inicial aleatorio", "Baú inicial aleatório", "Случайный стартовый сундук",
                        "随机初始道具箱"),
    "note_malle_aleatoire": (
        "Les objets de la malle au début de la partie sont mélangés avec les autres.",
        "The items in the item box at the start are shuffled with the others.",
        "ゲーム開始時のアイテムボックスの中身を他のアイテムと混ぜます。",
        "Los objetos del baúl al empezar se mezclan con los demás.",
        "Os itens do baú no início são baralhados com os outros.",
        "Предметы в сундуке в начале игры перемешиваются с остальными.",
        "开局时道具箱中的物品会与其他物品混合。"),
    "malle_depart": ("Malle de départ", "Starting item box", "スタート時のアイテムボックス", "Baúl inicial",
                     "Baú inicial", "Стартовый сундук", "初始道具箱"),
    "malle_case": ("case {n}", "slot {n}", "{n}番目", "casilla {n}", "espaço {n}", "ячейка {n}", "第 {n} 格"),
    "objets_visibles": ("Objets visibles par terre", "Items visible on the ground", "床の上でも見える",
                        "Objetos visibles en el suelo", "Itens visíveis no chão", "Предметы видны на полу",
                        "地上可见物品"),
    "note_objets_visibles": (
        "Le nouvel objet apparaît directement dans le décor et dans l'aperçu avant ramassage. "
        "Décoché : on voit l'objet d'origine jusqu'au ramassage.",
        "The new item shows up directly in the room and in the preview before pickup. "
        "Unticked: you see the original item until you pick it up.",
        "新しいアイテムが部屋の中と拾う前のプレビューにそのまま表示されます。"
        "オフ：拾うまで元のアイテムが表示されます。",
        "El nuevo objeto aparece directamente en la sala y en la vista previa antes de recogerlo. "
        "Desmarcado: se ve el objeto original hasta recogerlo.",
        "O novo item aparece diretamente no cenário e na pré-visualização antes de o apanhares. "
        "Desmarcado: vê-se o item original até o apanhares.",
        "Новый предмет сразу виден в комнате и в предпросмотре перед подбором. "
        "Без отметки: до подбора виден исходный предмет.",
        "新物品会直接出现在场景和拾取前的预览中。不勾选：拾取前看到的是原物品。"),
    "onglet_archipelago": ("Archipelago", "Archipelago", "Archipelago", "Archipelago", "Archipelago",
                           "Archipelago", "Archipelago"),
    "carte_archipelago": ("Archipelago  ·  à venir", "Archipelago  ·  coming soon", "Archipelago  ·  近日対応",
                          "Archipelago  ·  próximamente", "Archipelago  ·  em breve", "Archipelago  ·  скоро",
                          "Archipelago  ·  即将推出"),
    "ap_intro": (
        "Archipelago est un randomizer multi-jeux : les objets de ta partie peuvent se retrouver dans le jeu "
        "d'autres joueurs (et inversement), chacun sur son propre jeu, en même temps. Le support de Resident Evil "
        "HD Remaster est en préparation : cet onglet servira à se connecter à une partie Archipelago.",
        "Archipelago is a multi-game randomizer: the items of your game can end up in other players' games (and "
        "the other way round), each on their own game, at the same time. Support for Resident Evil HD Remaster is "
        "being prepared: this tab will be used to connect to an Archipelago game.",
        "Archipelago は複数のゲームをまたぐランダマイザーです。あなたのゲームのアイテムが他のプレイヤーのゲームに"
        "（その逆も）置かれ、各自が自分のゲームを同時に遊びます。Resident Evil HD Remaster への対応は準備中で、"
        "このタブから Archipelago のゲームに接続できるようになります。",
        "Archipelago es un randomizer multijuego: los objetos de tu partida pueden acabar en los juegos de otros "
        "jugadores (y al revés), cada uno en su propio juego, a la vez. El soporte de Resident Evil HD Remaster "
        "está en preparación: esta pestaña servirá para conectarse a una partida de Archipelago.",
        "Archipelago é um randomizer multijogos: os itens do seu jogo podem ir parar nos jogos de "
        "outros jogadores (e vice-versa), cada um no próprio jogo, ao mesmo tempo. O suporte a "
        "Resident Evil HD Remaster está em preparação: este separador servirá para se ligar a uma "
        "partida do Archipelago.",
        "Archipelago — это рандомайзер для нескольких игр: предметы из вашей игры могут оказаться в играх других "
        "игроков (и наоборот), каждый играет в свою игру одновременно. Поддержка Resident Evil HD Remaster "
        "готовится: эта вкладка будет нужна для подключения к игре Archipelago.",
        "Archipelago 是一个跨游戏的随机器：你游戏中的物品可能出现在其他玩家的游戏里（反之亦然），大家同时玩各自的游戏。"
        "Resident Evil HD Remaster 的支持正在准备中：此标签页将用于连接 Archipelago 游戏。"),
    "ap_site": ("Site d'Archipelago", "Archipelago website", "Archipelago のサイト", "Sitio de Archipelago",
                "Site do Archipelago", "Сайт Archipelago", "Archipelago 网站"),
    "carte_ap_connexion": ("Connexion", "Connection", "接続", "Conexión", "Ligação", "Подключение", "连接"),
    "ap_serveur": ("Serveur (adresse:port)", "Server (address:port)", "サーバー（アドレス:ポート）",
                   "Servidor (dirección:puerto)", "Servidor (endereço:porta)", "Сервер (адрес:порт)",
                   "服务器（地址:端口）"),
    "ap_joueur": ("Nom du joueur (slot)", "Player name (slot)", "プレイヤー名（スロット）", "Nombre del jugador (slot)",
                  "Nome do jogador (slot)", "Имя игрока (слот)", "玩家名称（槽位）"),
    "ap_mot_de_passe": ("Mot de passe (si la partie en a un)", "Password (if the game has one)",
                        "パスワード（設定されている場合）", "Contraseña (si la partida tiene una)",
                        "Palavra-passe (se a partida tiver uma)", "Пароль (если он задан)", "密码（如有）"),
    "ap_connecter": ("Se connecter", "Connect", "接続", "Conectar", "Ligar", "Подключиться", "连接"),
    "ap_etat": ("Non connecté  ·  pas encore disponible", "Not connected  ·  not available yet",
                "未接続  ·  まだ利用できません", "No conectado  ·  aún no disponible", "Não ligado  ·  ainda indisponível",
                "Не подключено  ·  пока недоступно", "未连接  ·  暂不可用"),
    "ap_deathlink": ("DeathLink (quand un joueur meurt, tout le monde meurt)",
                     "DeathLink (when one player dies, everyone dies)",
                     "DeathLink（誰かが死ぬと全員が死ぬ）", "DeathLink (si un jugador muere, mueren todos)",
                     "DeathLink (quando um jogador morre, todos morrem)", "DeathLink (смерть одного — смерть всех)",
                     "DeathLink（一人死亡，全员死亡）"),
    "carte_ap_avancement": ("Ce qu'il reste à faire", "What's left to do", "残りの作業", "Lo que falta por hacer",
                            "O que falta fazer", "Что осталось сделать", "剩余工作"),
    "ap_fait": ("fait", "done", "完了", "hecho", "feito", "готово", "已完成"),
    "ap_en_cours": ("en cours", "in progress", "進行中", "en curso", "em andamento", "в работе", "进行中"),
    "ap_a_faire": ("à faire", "to do", "未着手", "por hacer", "a fazer", "сделать", "待完成"),
    "ap_etape_releves": ("Relevé de tous les emplacements d'objets (Chris / Facile en cours)",
                         "Survey of every item location (Chris / Easy in progress)",
                         "全アイテム配置の調査（クリス／イージーを調査中）",
                         "Registro de todos los lugares de objetos (Chris / Fácil en curso)",
                         "Levantamento de todos os locais de itens (Chris / Fácil em andamento)",
                         "Сбор всех мест предметов (Крис / Лёгкая — в работе)",
                         "记录所有物品位置（克里斯／简单 进行中）"),
    "ap_etape_cles": ("Clés et objets de quête avec la logique (pour que la partie reste finissable)",
                      "Keys and quest items with logic (so the game stays beatable)",
                      "ロジック付きの鍵・クエストアイテム（クリア可能を保証）",
                      "Llaves y objetos de misión con lógica (para que la partida se pueda terminar)",
                      "Chaves e itens de missão com lógica (para o jogo continuar zerável)",
                      "Ключи и квестовые предметы с логикой (чтобы игру можно было пройти)",
                      "带逻辑的钥匙与任务物品（保证可通关）"),
    "ap_etape_envoyer": ("Signaler au serveur chaque emplacement ramassé", "Report every picked-up location to the server",
                         "拾った配置をサーバーに送信", "Avisar al servidor de cada lugar recogido",
                         "Avisar o servidor de cada local coletado", "Сообщать серверу о каждом подобранном месте",
                         "向服务器报告每个已拾取的位置"),
    "ap_etape_recevoir": ("Recevoir dans l'inventaire les objets envoyés par les autres joueurs",
                          "Receive the items sent by other players into the inventory",
                          "他のプレイヤーから届いたアイテムをインベントリに受け取る",
                          "Recibir en el inventario los objetos enviados por otros jugadores",
                          "Receber no inventário os itens enviados por outros jogadores",
                          "Получать в инвентарь предметы от других игроков",
                          "把其他玩家发来的物品收进物品栏"),
    "ap_etape_monde": ("Le « monde » Archipelago du jeu (fichier .apworld : objets, emplacements, règles)",
                       "The game's Archipelago \"world\" (.apworld file: items, locations, rules)",
                       "ゲームの Archipelago「ワールド」（.apworld ファイル：アイテム・配置・ルール）",
                       "El «mundo» de Archipelago del juego (archivo .apworld: objetos, lugares, reglas)",
                       "O \"mundo\" do Archipelago do jogo (ficheiro .apworld: itens, locais, regras)",
                       "«Мир» Archipelago для игры (файл .apworld: предметы, места, правила)",
                       "游戏的 Archipelago「世界」（.apworld 文件：物品、位置、规则）"),
    "ap_etape_objectif": ("Objectif de la partie (fin du jeu) envoyé au serveur",
                          "Game goal (ending) sent to the server", "ゲームの目標（エンディング）をサーバーに送信",
                          "Objetivo de la partida (final del juego) enviado al servidor",
                          "Objetivo da partida (final do jogo) enviado ao servidor",
                          "Цель игры (концовка) отправляется на сервер", "将游戏目标（通关）发送到服务器"),
    "onglet_info": ('Info', 'Info', '情報', 'Info', 'Info', 'Инфо', '信息'),
    "carte_projet": ('Projet', 'Project', 'プロジェクト', 'Proyecto', 'Projeto', 'Проект', '项目'),
    "carte_auteur": ('Auteur', 'Author', '作者', 'Autor', 'Autor', 'Автор', '作者'),
    "carte_grands_testeurs": ("Très gros bêta-testeurs", "Top beta testers", "トップベータテスター",
                              "Grandes beta testers", "Principais beta testers", "Главные бета-тестеры", "核心测试玩家"),
    "carte_tests": ('Tests et relevés des objets', 'Testing and item surveys', 'テストとアイテム調査', 'Pruebas y registro de objetos', 'Testes e levantamento de itens', 'Тестирование и сбор данных о предметах', '测试与物品记录'),
    "carte_remerciements": ('Remerciements', 'Thanks', '謝辞', 'Agradecimientos', 'Agradecimentos', 'Благодарности', '致谢'),
    "info_description": ('Mélange les objets du manoir à chaque partie.', "Shuffles the mansion's items for every playthrough.", 'プレイごとに洋館のアイテムをシャッフルします。', 'Mezcla los objetos de la mansión en cada partida.', "Baralha os itens da mansão a cada partida.", 'Перемешивает предметы особняка в каждой игре.', '每局打乱洋馆中的物品。'),
    "lien_projet": ('Page du projet sur GitHub', 'Project page on GitHub', 'GitHub のプロジェクトページ', 'Página del proyecto en GitHub', 'Página do projeto no GitHub', 'Страница проекта на GitHub', 'GitHub 项目主页'),
    "lien_profil": ('Profil GitHub', 'GitHub profile', 'GitHub プロフィール', 'Perfil de GitHub', 'Perfil no GitHub', 'Профиль на GitHub', 'GitHub 个人主页'),
    "info_licence": ("© 2026 Jojo / Michiyo et contributeurs · Licence GPLv3 : code source libre, à condition de citer l'auteur et le projet d'origine.", '© 2026 Jojo / Michiyo and contributors · GPLv3 licence: free and open source, as long as the author and original project are credited.', '© 2026 Jojo / Michiyo と協力者 · GPLv3 ライセンス：オープンソース。作者と元のプロジェクトの表記が必要です。', '© 2026 Jojo / Michiyo y colaboradores · Licencia GPLv3: código abierto, siempre que se cite al autor y el proyecto original.', '© 2026 Jojo / Michiyo e colaboradores · Licença GPLv3: código aberto, desde que cites o autor e o projeto original.', '© 2026 Jojo / Michiyo и участники · Лицензия GPLv3: открытый исходный код, с указанием автора и исходного проекта.', '© 2026 Jojo / Michiyo 及贡献者 · GPLv3 许可证：开源，须注明作者和原项目。'),
    "info_fan": ('Projet de fan, non officiel, sans lien avec Capcom. Resident Evil est une marque de Capcom.', 'Unofficial fan project, not affiliated with Capcom. Resident Evil is a trademark of Capcom.', '非公式のファンプロジェクトであり、カプコンとは無関係です。バイオハザードはカプコンの商標です。', 'Proyecto de fans no oficial, sin relación con Capcom. Resident Evil es una marca de Capcom.', "Projeto de fãs não oficial, sem ligação à Capcom. Resident Evil é uma marca da Capcom.", 'Неофициальный фанатский проект, не связанный с Capcom. Resident Evil — торговая марка Capcom.', '非官方粉丝项目，与 Capcom 无关。Resident Evil 是 Capcom 的商标。'),
    "info_bhdtool": ('BhdTool (eleval) : noms et liaisons des pièces, et aide précieuse pour les relevés.', 'BhdTool (eleval): room names and connections, and a great help for surveys.', 'BhdTool（eleval）：部屋の名前とつながり、調査にも大いに役立ちました。', 'BhdTool (eleval): nombres y conexiones de las salas, y gran ayuda para los registros.', 'BhdTool (eleval): nomes e ligações das salas, e grande ajuda nos levantamentos.', 'BhdTool (eleval): названия и связи комнат, большая помощь при сборе данных.', 'BhdTool（eleval）：房间名称与连接，并为物品记录提供了很大帮助。'),
    "info_inspiration": ("Inspiré des randomizers de la communauté : BioRand et l'ancien randomizer de Benn Powell.", "Inspired by community randomizers: BioRand and Benn Powell's earlier randomizer.", 'コミュニティのランダマイザー（BioRand、Benn Powell 氏の旧ランダマイザー）に着想を得ています。', 'Inspirado en randomizers de la comunidad: BioRand y el antiguo randomizer de Benn Powell.', 'Inspirado nos randomizers da comunidade: BioRand e o antigo randomizer de Benn Powell.', 'Вдохновлено рандомайзерами сообщества: BioRand и прежним рандомайзером Benn Powell.', '灵感来自社区随机器：BioRand 以及 Benn Powell 早期的随机器。'),
    "quitter": ("Quitter", "Quit", "終了", "Salir", "Sair", "Выход", "退出"),
    "sans_logique": ("Sans logique", "No logic", "ロジックなし", "Sin lógica", "Sem lógica", "Без логики", "无逻辑"),
    "fin_garantie": ("Fin garantie seulement", "Ending guaranteed only", "エンディングだけ保証",
                     "Solo el final garantizado", "Só o final garantido", "Гарантирован только финал", "仅保证结局"),
    "note_fin_garantie": (
        "Les clés et objets d'énigme cochés sont mélangés presque au hasard : la seule chose vérifiée, c'est qu'on peut "
        "finir le jeu. Certaines clés ou certains objets peuvent rester introuvables, et des pièces peuvent rester "
        "fermées pour toute la partie.",
        "The ticked keys and puzzle items are shuffled almost at random: the only thing checked is that you can finish "
        "the game. Some keys or items may never be found, and some rooms may stay locked for the whole game.",
        "チェックした鍵と謎解きアイテムはほぼランダムにシャッフルされます。確認するのはゲームをクリアできることだけです。"
        "見つからない鍵やアイテムがあったり、最後まで開かない部屋があったりします。",
        "Las llaves y objetos de puzle marcados se mezclan casi al azar: lo único que se comprueba es que se pueda "
        "terminar el juego. Algunas llaves u objetos pueden no encontrarse nunca, y algunas salas pueden quedar "
        "cerradas toda la partida.",
        "As chaves e os itens de enigma marcados são baralhados quase ao acaso: a única coisa "
        "verificada é que dá para terminar o jogo. Algumas chaves ou itens podem nunca ser "
        "encontrados, e algumas salas podem ficar fechadas o jogo todo.",
        "Отмеченные ключи и предметы для головоломок перемешиваются почти случайно: проверяется только то, что игру "
        "можно пройти. Некоторые ключи или предметы можно так и не найти, а некоторые комнаты могут остаться "
        "закрытыми всю игру.",
        "勾选的钥匙和谜题物品几乎完全随机打乱：唯一检查的是游戏能够通关。有些钥匙或物品可能永远找不到，有些房间可能"
        "整局都无法进入。"),
    "note_sans_logique": (
        "Les clés et objets d'énigme cochés (onglet « Clés et objets d'énigme ») sont mélangés au hasard, sans vérifier "
        "que la partie reste finissable : une clé peut se retrouver derrière la porte qu'elle ouvre, et la partie "
        "peut devenir impossible à finir. Sans effet si aucune de ces deux options n'est cochée.",
        "The ticked keys and puzzle items (\"Keys and puzzle items\" tab) are shuffled at random, without checking that "
        "the game stays completable: a key may end up behind the door it opens, and the game may become impossible "
        "to finish. No effect if neither of these two options is ticked.",
        "チェックした鍵と謎解きアイテム（「鍵と謎解きアイテム」タブ）を、クリアできるか確認せずに完全ランダムで"
        "シャッフルします。鍵がその鍵で開く扉の奥に置かれることもあり、クリアできなくなる可能性があります。"
        "その 2 つのオプションがどちらもオフなら効果はありません。",
        "Las llaves y objetos de puzle marcados (pestaña «Llaves y objetos de puzle») se mezclan al azar, sin comprobar "
        "que la partida se pueda terminar: una llave puede acabar detrás de la puerta que abre, y la partida puede "
        "volverse imposible de terminar. Sin efecto si ninguna de esas dos opciones está marcada.",
        "As chaves e os itens de enigma marcados (separador «Chaves e itens de enigma») são "
        "baralhados ao acaso, sem verificar se o jogo pode ser terminado: uma chave pode ficar "
        "atrás da porta que abre, e o jogo pode ficar impossível de terminar. Sem efeito se "
        "nenhuma destas duas opções estiver marcada.",
        "Отмеченные ключи и предметы для головоломок (вкладка «Ключи и предметы для головоломок») перемешиваются "
        "случайно, без проверки, что игру можно пройти: ключ может оказаться за дверью, которую он открывает, и "
        "игру может стать невозможно пройти. Ничего не меняет, если ни одна из этих двух опций не включена.",
        "勾选的钥匙和谜题物品（“钥匙与谜题物品”标签页）会完全随机打乱，不检查游戏能否通关：钥匙可能出现在它所开的"
        "门后面，游戏可能无法通关。如果这两个选项都没有勾选，则没有效果。"),
    "arme_depart": ("Arme garantie au départ", "Guaranteed starting weapon", "序盤に武器を確保",
                    "Arma garantizada al inicio", "Arma garantida no início", "Оружие в начале игры",
                    "开局保证有武器"),
    "note_arme_depart_jill": (
        "Avec Jill : le pistolet de départ est remplacé par une des armes mélangées, et le pistolet prend la place de "
        "cette arme. Jill commence à mains nues : équipe l'arme depuis l'inventaire.",
        "With Jill: the starting handgun is replaced by one of the shuffled weapons, and the handgun takes that "
        "weapon's place. Jill starts bare-handed: equip the weapon from the inventory.",
        "ジルの場合：開始時のハンドガンがシャッフルされた武器のひとつに置き換わり、ハンドガンはその武器の場所に"
        "移ります。ジルは素手で始まるので、インベントリから武器を装備してください。",
        "Con Jill: la pistola inicial se sustituye por una de las armas mezcladas, y la pistola ocupa el lugar de esa "
        "arma. Jill empieza sin arma en la mano: equipa el arma desde el inventario.",
        "Com Jill: a pistola inicial é trocada por uma das armas baralhadas, e a pistola fica no "
        "lugar dessa arma. Jill começa de mãos vazias: equipa a arma no inventário.",
        "С Джилл: стартовый пистолет заменяется одним из перемешанных видов оружия, а пистолет занимает его место. "
        "Джилл начинает с пустыми руками: экипируйте оружие из инвентаря.",
        "使用吉尔时：开局手枪会换成一把随机放置的武器，手枪则放到那把武器的位置。吉尔开局空手：请在物品栏中装备武器。"),
    "note_arme_depart": (
        "Une des armes mélangées est donnée dans l'inventaire au début de la partie, avec ses munitions de base. "
        "Son emplacement reçoit un objet au hasard à la place.",
        "One of the shuffled weapons is given in the inventory at the start, with its basic ammo. Its location "
        "gets a random item instead.",
        "シャッフルされた武器の1つが、基本の弾薬とともにゲーム開始時にインベントリに入ります。その場所には代わりに"
        "ランダムなアイテムが置かれます。",
        "Una de las armas mezcladas se da en el inventario al empezar, con su munición básica. Su ubicación recibe "
        "un objeto al azar en su lugar.",
        "Uma das armas baralhadas é dada no inventário no início, com as suas munições básicas. O "
        "local dela recebe um item aleatório no lugar.",
        "Одно из перемешанных орудий выдаётся в инвентарь в начале игры, с базовыми патронами. На его месте будет "
        "случайный предмет.",
        "被打乱的武器之一会在开局时连同基础弹药放入物品栏，其原位置改为放置一个随机物品。"),
    "couteau_aleatoire": ("Couteau de départ aléatoire", "Random starting knife", "初期装備のナイフをランダム化",
                          "Cuchillo inicial aleatorio", "Faca inicial aleatória", "Случайный стартовый нож",
                          "随机初始小刀"),
    "provisoire": ("provisoire", "provisional", "暫定", "provisional", "provisório", "предварительно", "临时"),
    "note_provisoire": (
        "Difficulté provisoire : les objets viennent de notre relevé dans une autre difficulté et des données de "
        "l'ancien randomizer de Benn Powell. Les clés et objets importants ne vont que sur les emplacements sûrs.",
        "Provisional difficulty: items come from our survey in another difficulty and from Benn Powell's former "
        "randomizer data. Keys and important items only go to safe locations.",
        "暫定の難易度：アイテムは別の難易度での調査と、Benn Powell 氏の以前のランダマイザーのデータによるものです。"
        "鍵や重要なアイテムは安全な場所にしか置かれません。",
        "Dificultad provisional: los objetos vienen de nuestro registro en otra dificultad y de los datos del antiguo "
        "randomizer de Benn Powell. Las llaves y objetos importantes solo van a lugares seguros.",
        "Dificuldade provisória: os itens vêm do nosso levantamento em outra dificuldade e dos dados do antigo "
        "randomizer de Benn Powell. Chaves e itens importantes só vão para locais seguros.",
        "Предварительная сложность: предметы взяты из нашего сбора на другой сложности и из данных прежнего "
        "рандомайзера Benn Powell. Ключи и важные предметы попадают только в надёжные места.",
        "临时难度：物品来自我们在另一难度下的记录，以及 Benn Powell 旧版随机器的数据。钥匙和重要物品只会放在可靠的位置。"),
    "note_difficulte": (
        "Choisis dans le jeu la même difficulté et le même personnage que la seed, sinon elle ne s'applique pas.",
        "Pick the same difficulty and character in the game as the seed, otherwise it is not applied.",
        "ゲームではシードと同じ難易度とキャラクターを選んでください。違う場合、シードは適用されません。",
        "Elige en el juego la misma dificultad y el mismo personaje que la semilla; si no, no se aplica.",
        "Escolhe no jogo a mesma dificuldade e a mesma personagem da seed; senão, ela não é aplicada.",
        "Выберите в игре ту же сложность и того же персонажа, что и у сида, иначе он не применяется.",
        "请在游戏中选择与种子相同的难度和角色，否则种子不会生效。"),
    "note_couteau_aleatoire": (
        "Le couteau du début est remplacé par un objet au hasard et se retrouve ailleurs. Sans « Arme garantie au "
        "départ », tu risques de commencer la partie sans aucune arme !",
        "The starting knife is replaced by a random item and ends up somewhere else. Without “Guaranteed starting "
        "weapon”, you may start the game with no weapon at all!",
        "最初のナイフがランダムなアイテムに置き換わり、別の場所に移ります。「序盤に武器を確保」なしでは、武器なしで"
        "始まることがあります！",
        "El cuchillo inicial se sustituye por un objeto al azar y acaba en otro sitio. Sin «Arma garantizada al "
        "inicio», ¡puedes empezar sin ninguna arma!",
        "A faca inicial é substituída por um item aleatório e vai parar a outro sítio. Sem “Arma "
        "garantida no início”, podes começar sem nenhuma arma!",
        "Стартовый нож заменяется случайным предметом и оказывается в другом месте. Без «Гарантированного оружия» "
        "можно начать игру вообще без оружия!",
        "开局的小刀会被随机物品替换并出现在别处。如果不勾选“开局保证有武器”，可能会在没有任何武器的情况下开始游戏！"
        ""),
    "inventaire_depart": ("Inventaire de départ", "Starting inventory", "初期インベントリ", "Inventario inicial",
                          "Inventário inicial", "Стартовый инвентарь", "初始物品栏"),
    "gen_inventaire_depart": ("Inventaire de départ : {objets}", "Starting inventory: {objets}",
                              "初期インベントリ：{objets}", "Inventario inicial: {objets}",
                              "Inventário inicial: {objets}", "Стартовый инвентарь: {objets}", "初始物品栏：{objets}"),
    "legende_titre": ("Couleur de l'objet placé :", "Colour of the placed item:", "配置されたアイテムの色：",
                      "Color del objeto colocado:", "Cor do item colocado:", "Цвет размещённого предмета:",
                      "放置物品的颜色："),
    "legende_cle": ("Clés", "Keys", "鍵", "Llaves", "Chaves", "Ключи", "钥匙"),
    "legende_enigme": ("Objets d'énigme", "Puzzle items", "謎解きアイテム", "Objetos de puzles", "Itens de enigma",
                       "Предметы для загадок", "解谜道具"),
    "legende_arme": ("Armes", "Weapons", "武器", "Armas", "Armas", "Оружие", "武器"),
    "legende_soin": ("Soins", "Healing", "回復", "Curación", "Cura", "Лечение", "治疗"),
    "legende_munitions": ("Munitions", "Ammo", "弾薬", "Munición", "Munições", "Боеприпасы", "弹药"),
    "legende_ruban": ("Rubans encreurs", "Ink ribbons", "インクリボン", "Cintas de tinta", "Fitas de tinta",
                      "Красящие ленты", "色带"),
    "legende_defense": ("Objets de défense", "Defense items", "防御アイテム", "Objetos de defensa",
                        "Itens de defesa", "Предметы защиты", "防御道具"),
    "legende_ennemi": ("Ennemis", "Enemies", "敵", "Enemigos", "Inimigos", "Враги", "敌人"),
    "legende_meme": ("Resté à sa place", "Left in place", "元の場所のまま", "Sin cambiar de sitio",
                     "Ficou no lugar", "Остался на месте", "未移动"),
    "gen_munition": ("({n} munition)", "({n} round)", "（弾数 {n}）", "({n} bala)", "({n} bala)",
                     "(патронов: {n})", "（{n} 发弹药）"),
    "gen_munitions": ("({n} munitions)", "({n} rounds)", "（弾数 {n}）", "({n} balas)", "({n} balas)",
                      "(патронов: {n})", "（{n} 发弹药）"),
    "graine": ("Graine", "Seed", "シード", "Semilla", "Semente", "Сид", "种子"),
    "au_hasard": ("Au hasard", "Random", "ランダム", "Al azar", "Aleatória", "Случайно", "随机"),
    "note_graine": ("Même graine + mêmes options = même résultat.", "Same seed + same options = same result.",
                    "同じシード＋同じオプション＝同じ結果。", "Misma semilla + mismas opciones = mismo resultado.",
                    "Mesma semente + mesmas opções = mesmo resultado.",
                    "Тот же сид + те же параметры = тот же результат.", "相同种子 + 相同选项 = 相同结果。"),

    # ------------------------------------------------------------ actions et journal
    "generer": ("Générer la seed", "Generate seed", "シードを生成", "Generar la seed", "Gerar a seed",
                "Создать сид", "生成种子"),
    "installer_seed_case": ("Installer la seed dans le jeu", "Install the seed in the game",
                            "シードをゲームにインストール", "Instalar la seed en el juego", "Instalar a seed no jogo",
                            "Установить сид в игру", "将种子安装到游戏"),
    "dossier_seeds": ("Dossier des seeds", "Seeds folder", "シードのフォルダー", "Carpeta de seeds",
                      "Pasta das seeds", "Папка сидов", "种子文件夹"),
    "pret": ("Prêt. Choisis tes options puis « Générer la seed ».",
             "Ready. Choose your options, then click “Generate seed”.",
             "準備完了。オプションを選んで「シードを生成」を押してください。",
             "Listo. Elige tus opciones y pulsa «Generar la seed».",
             "Pronto. Escolhe as opções e clica em “Gerar a seed”.",
             "Готово. Выберите параметры и нажмите «Создать сид».",
             "就绪。选择选项后点击“生成种子”。"),
    "donnees_absentes": ("Fichier de données {fichier} introuvable : génération impossible.",
                         "Data file {fichier} not found: cannot generate.",
                         "データファイル {fichier} が見つかりません：生成できません。",
                         "No se encuentra el archivo de datos {fichier}: no se puede generar.",
                         "Ficheiro de dados {fichier} não encontrado: impossível gerar.",
                         "Файл данных {fichier} не найден: создание невозможно.",
                         "找不到数据文件 {fichier}：无法生成。"),
    "generation": ("Génération…", "Generating…", "生成中…", "Generando…", "A gerar…", "Создание…", "生成中…"),
    "erreur": ("ERREUR : {e}", "ERROR: {e}", "エラー：{e}", "ERROR: {e}", "ERRO: {e}", "ОШИБКА: {e}", "错误：{e}"),
    "echec_generation": ("La génération ou l'installation a échoué.", "Generation or installation failed.",
                         "生成またはインストールに失敗しました。", "La generación o la instalación ha fallado.",
                         "A geração ou a instalação falhou.", "Не удалось создать или установить сид.",
                         "生成或安装失败。"),
    "renvoi_spoiler": ("(liste complète des changements : page « Ma seed »)",
                       "(full list of changes: “My seed” page)",
                       "（変更の全一覧：「マイシード」ページ）",
                       "(lista completa de cambios: página «Mi seed»)",
                       "(lista completa das mudanças: página “A minha seed”)",
                       "(полный список изменений: страница «Мой сид»)",
                       "（完整更改列表：“我的种子”页面）"),

    # ------------------------------------------------------------ onglet Spoiler
    "afficher_spoiler": ("Afficher le spoiler", "Show spoiler", "ネタバレを表示", "Mostrar el spoiler",
                         "Mostrar o spoiler", "Показать спойлер", "显示剧透"),
    "spoiler_aucun": ("Aucune seed générée ou installée pour l'instant.", "No seed generated or installed yet.",
                      "まだシードが生成・インストールされていません。", "Todavía no hay ninguna seed generada o instalada.",
                      "Nenhuma seed gerada ou instalada ainda.", "Пока нет созданного или установленного сида.",
                      "尚未生成或安装种子。"),
    "spoiler_genere": ("Dernière seed générée", "Last generated seed", "最後に生成したシード",
                       "Última seed generada", "Última seed gerada", "Последний созданный сид", "最近生成的种子"),
    "spoiler_installe": ("Seed installée dans le jeu", "Seed installed in the game", "ゲームにインストール済みのシード",
                         "Seed instalada en el juego", "Seed instalada no jogo", "Сид, установленный в игру",
                         "已安装到游戏的种子"),
    "spoiler_masque": ("{titre} : spoiler masqué. Coche la case pour voir quel objet remplace quoi.",
                       "{titre}: spoiler hidden. Tick the box to see which item replaces which.",
                       "{titre}：ネタバレは非表示です。チェックを入れるとどのアイテムが何に置き換わったか表示されます。",
                       "{titre}: spoiler oculto. Marca la casilla para ver qué objeto sustituye a cuál.",
                       "{titre}: spoiler oculto. Marque a caixa para ver qual item substitui qual.",
                       "{titre}: спойлер скрыт. Отметьте флажок, чтобы увидеть, какой предмет чем заменён.",
                       "{titre}：剧透已隐藏。勾选即可查看哪件物品替换了哪件。"),

    # ------------------------------------------------------------ onglet Aider le projet
    "releve_intro": (
        "Tous les relevés d'objets sont terminés : merci à ceux qui ont aidé ! Il reste des relevés d'ennemis à faire. Pendant que tu joues, la DLL note les objets, les ennemis et les portes de chaque pièce visitée, sans rien changer à ta partie.",
        "All item surveys are complete: thanks to everyone who helped! Some enemy surveys are still missing. While you play, the DLL records the items, enemies and doors of every room you visit, without changing your game.",
        "アイテムの調査はすべて完了しました。協力してくださった皆さん、ありがとうございます！敵の調査はまだ残っています。プレイ中、DLL が訪れた部屋のアイテム・敵・ドアを記録します（ゲームには何も影響しません）。",
        "Todos los registros de objetos están terminados: ¡gracias a quienes ayudaron! Aún faltan registros de enemigos. Mientras juegas, la DLL anota los objetos, los enemigos y las puertas de cada sala que visitas, sin cambiar nada de tu partida.",
        "Todos os levantamentos de itens estão concluídos: obrigado a quem ajudou! Ainda faltam levantamentos de inimigos. Enquanto jogas, a DLL regista os itens, os inimigos e as portas de cada sala visitada, sem alterar nada na tua partida.",
        "Сбор данных о предметах полностью завершён: спасибо всем, кто помогал! Данные о врагах собраны ещё не все. Пока вы играете, DLL записывает предметы, врагов и двери каждой посещённой комнаты, не меняя вашу игру.",
        "所有物品记录均已完成：感谢所有帮助过的人！敌人的记录还有一些未完成。在你游玩时，DLL 会记录你进入的每个房间里的物品、敌人和门，不会改变你的游戏。"),
    "releve_case": ("Activer le mode relevé (au prochain lancement du jeu)",
                    "Enable survey mode (next time the game starts)", "調査モードを有効にする（次回のゲーム起動時）",
                    "Activar el modo registro (en el próximo inicio del juego)",
                    "Ativar o modo levantamento (no próximo início do jogo)",
                    "Включить режим сбора (при следующем запуске игры)", "启用记录模式（下次启动游戏时生效）"),
    "etape1": (
        "1.  Mets à jour la DLL et retire la seed installée (page Accueil), puis coche la case ci-dessus. Les objets, les ennemis et les portes sont relevés en même temps.",
        "1.  Update the DLL and remove the installed seed (Home page), then tick the box above. Items, enemies and doors are all surveyed at the same time.",
        "1.  DLL を更新し、インストール済みのシードを削除してから（「ホーム」ページ）、上のボックスにチェックを入れます。アイテム・敵・ドアは同時に調査されます。",
        "1.  Actualiza la DLL y borra la seed instalada (página Inicio), luego marca la casilla de arriba. Los objetos, los enemigos y las puertas se registran a la vez.",
        "1.  Atualiza a DLL e remove a seed instalada (página Início), depois marca a caixa acima. Itens, inimigos e portas são levantados ao mesmo tempo.",
        "1.  Обновите DLL и удалите установленный сид (страница «Главная»), затем отметьте флажок выше. Предметы, враги и двери записываются одновременно.",
        "1.  更新 DLL 并删除已安装的种子（主页），然后勾选上方的复选框。物品、敌人和门会同时记录。"),
    "releve_prevention": (
        "⚠  Pendant le mode relevé, les objets visibles par terre et leur aperçu sont désactivés. Pour jouer avec "
        "une seed, décoche cette case puis relance le jeu. Pour relever, supprime d'abord la seed installée.",
        "⚠  While survey mode is on, items visible on the ground and their preview are turned off. To play with a "
        "seed, untick this box and restart the game. To survey, remove the installed seed first.",
        "⚠  調査モード中は、地面に見えるアイテムとそのプレビューが無効になります。シードで遊ぶときは、このボックスの"
        "チェックを外してゲームを再起動してください。調査するときは、先にインストール済みのシードを削除してください。",
        "⚠  Con el modo registro activo, los objetos visibles en el suelo y su vista previa se desactivan. Para "
        "jugar con una seed, desmarca esta casilla y reinicia el juego. Para registrar, borra antes la seed instalada.",
        "⚠  Com o modo levantamento ativo, os itens visíveis no chão e a pré-visualização ficam "
        "desativados. Para jogar com uma seed, desmarca esta caixa e reinicia o jogo. Para fazer o "
        "levantamento, remove antes a seed instalada.",
        "⚠  В режиме сбора данных предметы на полу и их предпросмотр отключены. Чтобы играть с сидом, снимите "
        "этот флажок и перезапустите игру. Для сбора данных сначала удалите установленный сид.",
        "⚠  记录模式开启时，地上可见的物品及其预览会被关闭。要用种子游玩，请取消勾选此框并重启游戏。"
        "要进行记录，请先删除已安装的种子。"),
    "alerte_releve_titre": ("Mode relevé actif", "Survey mode is on", "調査モードが有効です", "Modo registro activo",
                            "Modo levantamento ativo", "Режим сбора данных включён", "记录模式已开启"),
    "alerte_releve": (
        "Les objets visibles par terre (et leur aperçu avant ramassage) sont désactivés car le mode relevé est "
        "actif. Les objets seront seulement remplacés au moment du ramassage.\n\nDésactive le mode relevé pour "
        "les voir, puis relance le jeu.",
        "Items visible on the ground (and their preview before pickup) are turned off because survey mode is on. "
        "Items will only be replaced when you pick them up.\n\nTurn survey mode off to see them, then restart "
        "the game.",
        "調査モードが有効なため、地面に見えるアイテム（拾う前のプレビューも）は無効です。アイテムは拾ったときにだけ"
        "入れ替わります。\n\n表示するには調査モードを無効にして、ゲームを再起動してください。",
        "Los objetos visibles en el suelo (y su vista previa) están desactivados porque el modo registro está "
        "activo. Los objetos solo se sustituirán al recogerlos.\n\nDesactiva el modo registro para verlos y "
        "reinicia el juego.",
        "Os itens visíveis no chão (e a pré-visualização antes de apanhar) estão desativados "
        "porque o modo levantamento está ativo. Os itens só serão trocados quando os "
        "apanhares.\n\nDesativa o modo levantamento para os veres e reinicia o jogo.",
        "Предметы на полу (и их предпросмотр) отключены, потому что включён режим сбора данных. Предметы будут "
        "заменяться только при подборе.\n\nОтключите режим сбора данных, чтобы их видеть, и перезапустите игру.",
        "由于记录模式已开启，地上可见的物品（及拾取前的预览）被关闭，物品只会在拾取时替换。\n\n"
        "请关闭记录模式以显示它们，然后重启游戏。"),
    "alerte_releve_desactiver": ("Désactiver le mode relevé", "Turn survey mode off", "調査モードを無効にする",
                                 "Desactivar el modo registro", "Desativar o modo levantamento",
                                 "Отключить режим сбора данных", "关闭记录模式"),
    "alerte_releve_garder": ("Garder le mode relevé", "Keep survey mode", "調査モードのままにする",
                             "Mantener el modo registro", "Manter o modo levantamento",
                             "Оставить режим сбора данных", "保持记录模式"),
    "alerte_releve_fait": ("Mode relevé désactivé : relance le jeu pour voir les objets par terre.",
                           "Survey mode turned off: restart the game to see the items on the ground.",
                           "調査モードを無効にしました。地面のアイテムを見るにはゲームを再起動してください。",
                           "Modo registro desactivado: reinicia el juego para ver los objetos en el suelo.",
                           "Modo levantamento desativado: reinicie o jogo para ver os itens no chão.",
                           "Режим сбора данных отключён: перезапустите игру, чтобы видеть предметы на полу.",
                           "记录模式已关闭：重启游戏即可看到地上的物品。"),
    "etape2": (
        "2.  Lance une NOUVELLE partie : dans une partie déjà commencée, il manquerait les objets ramassés et les ennemis tués.",
        "2.  Start a NEW game: in a game already in progress, picked-up items and killed enemies would be missing.",
        "2.  「ニューゲーム」で始めます：途中のゲームでは、拾ったアイテムや倒した敵が記録から抜けてしまいます。",
        "2.  Empieza una partida NUEVA: en una ya empezada faltarían los objetos recogidos y los enemigos eliminados.",
        "2.  Começa um jogo NOVO: numa partida já iniciada, faltariam os itens apanhados e os inimigos mortos.",
        "2.  Начните НОВУЮ игру: в уже начатой не хватало бы подобранных предметов и убитых врагов.",
        "2.  开始新游戏：在已进行的存档中，会缺少已拾取的物品和已击杀的敌人。"),
    "etape3": (
        "3.  Passe dans toutes les pièces. En entrant, attends environ 2 secondes avant de ramasser ou de tirer, puis joue normalement.",
        "3.  Go through every room. When you enter, wait about 2 seconds before picking anything up or shooting, then play normally.",
        "3.  すべての部屋を回ります。部屋に入ったら、拾ったり撃ったりする前に約2秒待ち、その後は普通にプレイしてください。",
        "3.  Pasa por todas las salas. Al entrar, espera unos 2 segundos antes de recoger o disparar, y luego juega con normalidad.",
        "3.  Passa por todas as salas. Ao entrar, espera cerca de 2 segundos antes de apanhar algo ou disparar, depois joga normalmente.",
        "3.  Пройдите через все комнаты. Войдя, подождите около 2 секунд, прежде чем подбирать предметы или стрелять, затем играйте как обычно.",
        "3.  走遍所有房间。进入后先等约 2 秒再拾取或开枪，然后正常游玩。"),
    "etape4": (
        "4.  Repasse plus tard dans les pièces déjà vues : les ennemis changent au fil de l'histoire (par exemple, les Hunters arrivent après la Plante 42).",
        "4.  Come back later to rooms you have already seen: enemies change as the story goes on (for example, Hunters arrive after Plant 42).",
        "4.  一度見た部屋にも後で戻ってください：敵は物語の進行で変わります（例：植物42の後にハンターが現れます）。",
        "4.  Vuelve más tarde a las salas ya vistas: los enemigos cambian a lo largo de la historia (por ejemplo, los Hunters llegan después de la Planta 42).",
        "4.  Volta mais tarde às salas já vistas: os inimigos mudam ao longo da história (por exemplo, os Hunters chegam depois da Planta 42).",
        "4.  Позже вернитесь в уже посещённые комнаты: враги меняются по ходу сюжета (например, Охотники появляются после Растения 42).",
        "4.  之后再回到去过的房间：敌人会随剧情变化（例如，击败植物42后会出现猎杀者）。"),
    "etape5": (
        "5.  Envoie le journal du jeu (boutons ci-dessous) en précisant le personnage et la difficulté.",
        "5.  Send the game log (buttons below), stating your character and difficulty.",
        "5.  ゲームのログ（下のボタン）を、キャラクターと難易度を書き添えて送ってください。",
        "5.  Envía el registro del juego (botones de abajo) indicando el personaje y la dificultad.",
        "5.  Envia o registo do jogo (botões abaixo) e indica a personagem e a dificuldade.",
        "5.  Отправьте журнал игры (кнопки ниже), указав персонажа и сложность.",
        "5.  发送游戏日志（下方按钮），并注明角色和难度。"),
    "releve_saccade": ("Petite saccade (~0,3 s) en entrant dans une pièce : décoche la case pour jouer normalement.",
                       "Small stutter (~0.3 s) when entering a room: untick the box to play normally.",
                       "部屋に入るときに少しカクつきます（約0.3秒）：普通に遊ぶときはチェックを外してください。",
                       "Pequeño tirón (~0,3 s) al entrar en una sala: desmarca la casilla para jugar con normalidad.",
                       "Pequena paragem (~0,3 s) ao entrar numa sala: desmarca a caixa para jogares normalmente.",
                       "Небольшое подтормаживание (~0,3 с) при входе в комнату: снимите флажок для обычной игры.",
                       "进入房间时会有轻微卡顿（约 0.3 秒）：正常游玩时请取消勾选。"),
    "journal_du_jeu": ("Ouvrir le journal", "Open the log", "ログを開く", "Abrir el registro", "Abrir o registo",
                       "Открыть журнал", "打开日志"),
    "signaler_github": ("Signaler / envoyer sur GitHub", "Report / send on GitHub", "GitHub で報告・送信",
                        "Informar / enviar en GitHub", "Reportar / enviar no GitHub", "Сообщить / отправить на GitHub",
                        "在 GitHub 上反馈/发送"),
    "visitees": (" · +{n} visitées", " · +{n} visited", " · +{n} 訪問済み", " · +{n} visitadas", " · +{n} visitadas",
                 " · +{n} посещено", " · +{n} 已访问"),
    "armes_bonus": ("Armes bonus", "Bonus weapons", "ボーナス武器", "Armas extra", "Armas bónus", "Бонусное оружие",
                    "奖励武器"),
    "bonus_identifiees": ("{a}/{b} identifiées", "{a}/{b} identified", "{a}/{b} 判明", "{a}/{b} identificadas",
                          "{a}/{b} identificadas", "{a}/{b} определено", "已识别 {a}/{b}"),
    "liste_a_completer": ("liste à compléter", "list to be completed", "リスト作成中", "lista por completar",
                          "lista a completar", "список пополняется", "列表待完善"),
    "note_avancement": ("Pièces relevées en nouvelle partie, sur {total}. Rouge : complètes · rouge pâle : visitées "
                        "en partie commencée. Données de la version {version} : tes relevés apparaîtront à la "
                        "version suivante.",
                        "Rooms surveyed in a new game, out of {total}. Red: complete · pale red: visited in a game "
                        "already in progress. Data from version {version}: your surveys will appear in the next "
                        "version.",
                        "ニューゲームで調査済みの部屋（全{total}室中）。赤：完了・薄い赤：プレイ途中のデータで訪問済み。"
                        "バージョン{version}のデータです。あなたの調査結果は次のバージョンに反映されます。",
                        "Salas registradas en partida nueva, de {total}. Rojo: completas · rojo claro: visitadas en "
                        "una partida ya empezada. Datos de la versión {version}: tus registros aparecerán en la "
                        "siguiente versión.",
                        "Salas levantadas em jogo novo, de {total}. Vermelho: completas · vermelho claro: visitadas "
                        "num jogo já começado. Dados da versão {version}: seus levantamentos aparecerão na próxima "
                        "versão.",
                        "Комнаты, собранные в новой игре, из {total}. Красный: полностью · бледно-красный: посещены "
                        "в уже начатой игре. Данные версии {version}: ваши данные появятся в следующей версии.",
                        "在新游戏中记录的房间（共 {total} 个）。红色：已完成 · 浅红色：在进行中的存档里访问过。"
                        "数据来自 {version} 版：你的记录会出现在下一版本中。"),
    "avancement_indispo": ("Avancement indisponible : {e}", "Progress unavailable: {e}", "進み具合を表示できません：{e}",
                           "Progreso no disponible: {e}", "Progresso indisponível: {e}", "Прогресс недоступен: {e}",
                           "无法显示进度：{e}"),

    # ------------------------------------------------------------ messages et boîtes de dialogue
    "choisir_dossier": ("Dossier du jeu (celui qui contient bhd.exe)", "Game folder (the one containing bhd.exe)",
                        "ゲームフォルダー（bhd.exe があるフォルダー）", "Carpeta del juego (la que contiene bhd.exe)",
                        "Pasta do jogo (a que contém bhd.exe)", "Папка игры (с файлом bhd.exe)",
                        "游戏文件夹（包含 bhd.exe 的文件夹）"),
    "err_ini": ("Impossible de modifier randomizer.ini :\n{e}", "Cannot modify randomizer.ini:\n{e}",
                "randomizer.ini を変更できません：\n{e}", "No se puede modificar randomizer.ini:\n{e}",
                "Não foi possível modificar randomizer.ini:\n{e}", "Не удалось изменить randomizer.ini:\n{e}",
                "无法修改 randomizer.ini：\n{e}"),
    "releve_active": ("Mode relevé activé (au prochain lancement du jeu). À chaque nouvelle pièce, les objets présents "
                      "sont notés dans le journal du jeu (lignes « Releve auto »).",
                      "Survey mode enabled (next time the game starts). In each new room, the items present are "
                      "written to the game log (“Releve auto” lines).",
                      "調査モードを有効にしました（次回のゲーム起動時から）。新しい部屋に入るたびに、そこにあるアイテムが"
                      "ゲームのログ（「Releve auto」行）に記録されます。",
                      "Modo registro activado (en el próximo inicio del juego). En cada sala nueva, los objetos "
                      "presentes se anotan en el registro del juego (líneas «Releve auto»).",
                      "Modo levantamento ativado (no próximo início do jogo). Em cada sala nova, os itens "
                      "presentes são anotados no registo do jogo (linhas “Releve auto”).",
                      "Режим сбора включён (со следующего запуска игры). В каждой новой комнате предметы "
                      "записываются в журнал игры (строки «Releve auto»).",
                      "已启用记录模式（下次启动游戏时生效）。每进入一个新房间，其中的物品都会写入游戏日志"
                      "（“Releve auto”行）。"),
    "releve_dll_absente": ("\nAttention : la DLL n'est pas installée, clique « Installer la DLL ».",
                           "\nWarning: the DLL is not installed, click “Install the DLL”.",
                           "\n注意：DLL がインストールされていません。「DLLをインストール」を押してください。",
                           "\nAtención: la DLL no está instalada, pulsa «Instalar la DLL».",
                           "\nAtenção: a DLL não está instalada, clique em “Instalar a DLL”.",
                           "\nВнимание: DLL не установлена, нажмите «Установить DLL».",
                           "\n注意：DLL 未安装，请点击“安装 DLL”。"),
    "releve_desactive": ("Mode relevé désactivé (au prochain lancement du jeu).",
                         "Survey mode disabled (next time the game starts).", "調査モードを無効にしました（次回のゲーム起動時から）。",
                         "Modo registro desactivado (en el próximo inicio del juego).",
                         "Modo levantamento desativado (no próximo início do jogo).",
                         "Режим сбора отключён (со следующего запуска игры).", "已停用记录模式（下次启动游戏时生效）。"),
    "dll_supprimee": ("DLL du randomizer supprimée : {chemin}", "Randomizer DLL removed: {chemin}",
                      "ランダマイザーの DLL を削除しました：{chemin}", "DLL del randomizer eliminada: {chemin}",
                      "DLL do randomizer removida: {chemin}", "DLL рандомайзера удалена: {chemin}",
                      "已删除随机器 DLL：{chemin}"),
    "seed_supprimee": ("Seed installée supprimée : {chemin}", "Installed seed removed: {chemin}",
                       "インストール済みのシードを削除しました：{chemin}", "Seed instalada eliminada: {chemin}",
                       "Seed instalada removida: {chemin}", "Установленный сид удалён: {chemin}",
                       "已删除已安装的种子：{chemin}"),
    "err_supprimer": ("Impossible de supprimer {nom} :\n{e}\n\nLe jeu est-il encore lancé ? Ferme-le puis réessaie.",
                      "Cannot delete {nom}:\n{e}\n\nIs the game still running? Close it and try again.",
                      "{nom} を削除できません：\n{e}\n\nゲームが起動したままではありませんか？終了してからもう一度お試しください。",
                      "No se puede eliminar {nom}:\n{e}\n\n¿Sigue abierto el juego? Ciérralo y vuelve a intentarlo.",
                      "Não foi possível excluir {nom}:\n{e}\n\nO jogo ainda está aberto? Feche-o e tente de novo.",
                      "Не удалось удалить {nom}:\n{e}\n\nИгра всё ещё запущена? Закройте её и повторите.",
                      "无法删除 {nom}：\n{e}\n\n游戏是否仍在运行？请关闭后重试。"),
    "pas_notre_dll": ("Ce xinput1_4.dll n'est pas celui du randomizer : il n'est pas supprimé.",
                      "This xinput1_4.dll is not the randomizer's: it was not deleted.",
                      "この xinput1_4.dll はランダマイザーのものではないため、削除しません。",
                      "Este xinput1_4.dll no es el del randomizer: no se ha eliminado.",
                      "Este xinput1_4.dll não é o do randomizer: não foi eliminado.",
                      "Этот xinput1_4.dll не принадлежит рандомайзеру: он не удалён.",
                      "此 xinput1_4.dll 不是随机器的文件，不会删除。"),
    "confirmer_desinstaller": ("Désinstaller la DLL du randomizer ?\n\nLe jeu redeviendra le jeu d'origine au "
                               "prochain lancement. La seed installée est conservée (elle ne sert plus à rien sans "
                               "la DLL).",
                               "Uninstall the randomizer DLL?\n\nThe game will be the original game again next "
                               "time it starts. The installed seed is kept (it does nothing without the DLL).",
                               "ランダマイザーの DLL をアンインストールしますか？\n\n次回の起動から元のゲームに戻ります。"
                               "インストール済みのシードは残ります（DLL がなければ何もしません）。",
                               "¿Desinstalar la DLL del randomizer?\n\nEl juego volverá a ser el original en el "
                               "próximo inicio. La seed instalada se conserva (sin la DLL no hace nada).",
                               "Desinstalar a DLL do randomizer?\n\nO jogo volta a ser o original no próximo início. A seed "
                               "instalada é mantida (sem a DLL não faz nada).",
                               "Удалить DLL рандомайзера?\n\nПри следующем запуске игра снова станет исходной. "
                               "Установленный сид сохранится (без DLL он ни на что не влияет).",
                               "卸载随机器 DLL？\n\n下次启动时游戏将恢复为原版。已安装的种子会保留（没有 DLL 时不起作用）。"),
    "sans_randomizer": ("Le jeu se lancera sans randomizer. Pour le remettre : « Installer la DLL ».",
                        "The game will start without the randomizer. To bring it back: “Install the DLL”.",
                        "ゲームはランダマイザーなしで起動します。元に戻すには「DLLをインストール」を押してください。",
                        "El juego se iniciará sin randomizer. Para volver a ponerlo: «Instalar la DLL».",
                        "O jogo vai iniciar sem o randomizer. Para o voltares a pôr: “Instalar a DLL”.",
                        "Игра запустится без рандомайзера. Чтобы вернуть его: «Установить DLL».",
                        "游戏将在没有随机器的情况下启动。要恢复：点击“安装 DLL”。"),
    "confirmer_supprimer_seed": ("Supprimer la seed installée ({graine}{armes}) ?\n\nSes fichiers restent dans le "
                                 "dossier des seeds. Sans seed, la DLL laisse le jeu tel quel.",
                                 "Remove the installed seed ({graine}{armes})?\n\nIts files stay in the seeds "
                                 "folder. Without a seed, the DLL leaves the game as it is.",
                                 "インストール済みのシード（{graine}{armes}）を削除しますか？\n\nファイルはシードのフォルダーに"
                                 "残ります。シードがなければ DLL はゲームを変更しません。",
                                 "¿Eliminar la seed instalada ({graine}{armes})?\n\nSus archivos se quedan en la "
                                 "carpeta de seeds. Sin seed, la DLL deja el juego tal cual.",
                                 "Remover a seed instalada ({graine}{armes})?\n\nOs ficheiros dela continuam na pasta das "
                                 "seeds. Sem seed, a DLL deixa o jogo como está.",
                                 "Удалить установленный сид ({graine}{armes})?\n\nЕго файлы останутся в папке "
                                 "сидов. Без сида DLL не меняет игру.",
                                 "删除已安装的种子（{graine}{armes}）？\n\n其文件仍保留在种子文件夹中。没有种子时，DLL 不会改变游戏。"),
    "avec_armes": (" avec armes", " with weapons", "・武器あり", " con armas", " com armas", " с оружием", "，含武器"),
    "version_confirmer": ("Ta version de bhd.exe n'est pas celle prise en charge.\n\nLa DLL restera inactive (le jeu "
                          "ne sera pas modifié). L'installer quand même ?",
                          "Your bhd.exe version is not the supported one.\n\nThe DLL will stay inactive (the game "
                          "will not be modified). Install it anyway?",
                          "お使いの bhd.exe は対応バージョンではありません。\n\nDLL は動作しません（ゲームは変更されません）。"
                          "それでもインストールしますか？",
                          "Tu versión de bhd.exe no es la compatible.\n\nLa DLL quedará inactiva (el juego no se "
                          "modificará). ¿Instalarla de todos modos?",
                          "A tua versão do bhd.exe não é a suportada.\n\nA DLL ficará inativa (o jogo não será "
                          "modificado). Instalar mesmo assim?",
                          "Ваша версия bhd.exe не поддерживается.\n\nDLL будет неактивна (игра не изменится). "
                          "Всё равно установить?",
                          "你的 bhd.exe 版本不受支持。\n\nDLL 将保持停用（游戏不会被修改）。仍要安装吗？"),
    "dll_installee": ("DLL installée : {chemin}\nPour désinstaller : supprimer ce fichier.",
                      "DLL installed: {chemin}\nTo uninstall: delete this file.",
                      "DLL をインストールしました：{chemin}\nアンインストールするにはこのファイルを削除します。",
                      "DLL instalada: {chemin}\nPara desinstalar: elimina este archivo.",
                      "DLL instalada: {chemin}\nPara desinstalar: elimina este ficheiro.",
                      "DLL установлена: {chemin}\nЧтобы удалить: удалите этот файл.",
                      "已安装 DLL：{chemin}\n卸载方法：删除此文件。"),
    "err_copier_dll": ("Impossible de copier la DLL :\n{e}\n\nLe jeu est-il encore lancé ?",
                       "Cannot copy the DLL:\n{e}\n\nIs the game still running?",
                       "DLL をコピーできません：\n{e}\n\nゲームが起動したままではありませんか？",
                       "No se puede copiar la DLL:\n{e}\n\n¿Sigue abierto el juego?",
                       "Não foi possível copiar a DLL:\n{e}\n\nO jogo ainda está aberto?",
                       "Не удалось скопировать DLL:\n{e}\n\nИгра всё ещё запущена?",
                       "无法复制 DLL：\n{e}\n\n游戏是否仍在运行？"),
    "pas_de_journal": ("Pas encore de journal : il se crée au premier lancement du jeu avec la DLL installée.",
                       "No log yet: it is created the first time the game starts with the DLL installed.",
                       "まだログがありません：DLL をインストールしてゲームを初めて起動したときに作成されます。",
                       "Todavía no hay registro: se crea la primera vez que el juego se inicia con la DLL instalada.",
                       "Ainda não há registo: é criado na primeira vez que o jogo inicia com a DLL instalada.",
                       "Журнала пока нет: он создаётся при первом запуске игры с установленной DLL.",
                       "还没有日志：安装 DLL 后首次启动游戏时会创建。"),
    "graine_invalide": ("La graine doit être un nombre entier positif.", "The seed must be a positive whole number.",
                        "シードは正の整数で入力してください。", "La semilla debe ser un número entero positivo.",
                        "A semente deve ser um número inteiro positivo.", "Сид должен быть целым положительным числом.",
                        "种子必须是正整数。"),
    "dossier_introuvable": ("Dossier du jeu introuvable : choisis-le, ou décoche l'installation.",
                            "Game folder not found: choose it, or untick the installation.",
                            "ゲームフォルダーが見つかりません：フォルダーを選ぶか、インストールのチェックを外してください。",
                            "No se encuentra la carpeta del juego: elígela o desmarca la instalación.",
                            "Pasta do jogo não encontrada: escolhe-a ou desmarca a instalação.",
                            "Папка игры не найдена: выберите её или снимите флажок установки.",
                            "未找到游戏文件夹：请选择文件夹，或取消勾选安装。"),

    # ------------------------------------------------------------ générateur (résumé, spoiler, installation)
    "gen_resume": ("Graine {graine} — armes aléatoires : {armes}", "Seed {graine} — random weapons: {armes}",
                   "シード {graine} — 武器ランダム：{armes}", "Semilla {graine} — armas aleatorias: {armes}",
                   "Semente {graine} — armas aleatórias: {armes}", "Сид {graine} — случайное оружие: {armes}",
                   "种子 {graine} — 随机武器：{armes}"),
    "gen_oui": ("OUI", "YES", "あり", "SÍ", "SIM", "ДА", "是"),
    "gen_non": ("non", "no", "なし", "no", "não", "нет", "否"),
    "gen_compte": ("{n} objets mélangés, {m} laissés à leur place (clés et objets spéciaux{pistolet}).",
                   "{n} items shuffled, {m} left in place (keys and special items{pistolet}).",
                   "{n}個のアイテムをシャッフル、{m}個はそのまま（鍵・特殊アイテム{pistolet}）。",
                   "{n} objetos mezclados, {m} dejados en su sitio (llaves y objetos especiales{pistolet}).",
                   "{n} itens baralhados, {m} deixados no lugar (chaves e itens especiais{pistolet}).",
                   "Перемешано предметов: {n}, оставлено на месте: {m} (ключи и особые предметы{pistolet}).",
                   "已打乱 {n} 件物品，{m} 件保持原位（钥匙和特殊物品{pistolet}）。"),
    "gen_pistolet": (", pistolet", ", handgun", "・ハンドガン", ", pistola", ", pistola", ", пистолет", "、手枪"),
    "gen_non_utilises": ("Emplacements non utilisés (valeurs fixes incomplètes) :",
                         "Unused locations (incomplete fixed values):", "未使用の配置（固定値が不完全）：",
                         "Ubicaciones no usadas (valores fijos incompletos):",
                         "Locais não usados (valores fixos incompletos):",
                         "Неиспользованные места (неполные постоянные значения):", "未使用的位置（固定值不完整）："),
    "gen_fichiers": ("\nFichiers écrits dans {dossier} : {a}, {b} et {c}\n",
                     "\nFiles written to {dossier}: {a}, {b} and {c}\n", "\n{dossier} に書き出したファイル：{a}、{b}、{c}\n",
                     "\nArchivos escritos en {dossier}: {a}, {b} y {c}\n",
                     "\nFicheiros gravados em {dossier}: {a}, {b} e {c}\n",
                     "\nФайлы записаны в {dossier}: {a}, {b} и {c}\n", "\n已写入 {dossier}：{a}、{b} 和 {c}\n"),
    "gen_donnees": ("Fichier de données introuvable : {fichier}", "Data file not found: {fichier}",
                    "データファイルが見つかりません：{fichier}", "No se encuentra el archivo de datos: {fichier}",
                    "Ficheiro de dados não encontrado: {fichier}", "Файл данных не найден: {fichier}",
                    "找不到数据文件：{fichier}"),
    "gen_aucun": ("Aucun emplacement relevé pour {personnage} / {difficulte} : rien à mélanger.",
                  "No surveyed locations for {personnage} / {difficulte}: nothing to shuffle.",
                  "{personnage} / {difficulte} の調査済みの配置がありません：シャッフルするものがありません。",
                  "No hay ubicaciones registradas para {personnage} / {difficulte}: nada que mezclar.",
                  "Nenhum local levantado para {personnage} / {difficulte}: nada para baralhar.",
                  "Нет собранных мест для {personnage} / {difficulte}: перемешивать нечего.",
                  "{personnage} / {difficulte} 没有已记录的位置：没有可打乱的物品。"),
    "gen_install_impossible": ("INSTALLATION IMPOSSIBLE : dossier du jeu introuvable (bhd.exe absent). "
                               "Indique-le avec --dossier-jeu.",
                               "CANNOT INSTALL: game folder not found (no bhd.exe).",
                               "インストールできません：ゲームフォルダーが見つかりません（bhd.exe がありません）。",
                               "NO SE PUEDE INSTALAR: no se encuentra la carpeta del juego (falta bhd.exe).",
                               "IMPOSSÍVEL INSTALAR: pasta do jogo não encontrada (bhd.exe ausente).",
                               "УСТАНОВКА НЕВОЗМОЖНА: папка игры не найдена (нет bhd.exe).",
                               "无法安装：未找到游戏文件夹（缺少 bhd.exe）。"),
    "gen_installee": ("Seed {graine}{armes} installée : {chemin}", "Seed {graine}{armes} installed: {chemin}",
                      "シード {graine}{armes} をインストールしました：{chemin}", "Seed {graine}{armes} instalada: {chemin}",
                      "Seed {graine}{armes} instalada: {chemin}", "Сид {graine}{armes} установлен: {chemin}",
                      "已安装种子 {graine}{armes}：{chemin}"),
    "gen_armes": (" (armes)", " (weapons)", "（武器あり）", " (armas)", " (armas)", " (оружие)", "（含武器）"),
    "gen_remplace": ("  (remplace la seed {ancienne})", "  (replaces seed {ancienne})", "  （シード {ancienne} を置き換え）",
                     "  (sustituye a la seed {ancienne})", "  (substitui a seed {ancienne})",
                     "  (заменяет сид {ancienne})", "  （替换种子 {ancienne}）"),
    "gen_ini_autre": ("ATTENTION : randomizer.ini demande la seed « {seed} », pas {nom}.",
                      "WARNING: randomizer.ini asks for seed “{seed}”, not {nom}.",
                      "注意：randomizer.ini は {nom} ではなくシード「{seed}」を指定しています。",
                      "ATENCIÓN: randomizer.ini pide la seed «{seed}», no {nom}.",
                      "ATENÇÃO: randomizer.ini pede a seed “{seed}”, não {nom}.",
                      "ВНИМАНИЕ: randomizer.ini указывает сид «{seed}», а не {nom}.",
                      "注意：randomizer.ini 指定的种子是“{seed}”，而不是 {nom}。"),
    "gen_ini_inactif": ("ATTENTION : randomizer.ini contient Actif=0, le randomizer est désactivé.",
                        "WARNING: randomizer.ini contains Actif=0, the randomizer is disabled.",
                        "注意：randomizer.ini に Actif=0 があるため、ランダマイザーは無効です。",
                        "ATENCIÓN: randomizer.ini contiene Actif=0, el randomizer está desactivado.",
                        "ATENÇÃO: randomizer.ini contém Actif=0, o randomizer está desativado.",
                        "ВНИМАНИЕ: в randomizer.ini указано Actif=0, рандомайзер отключён.",
                        "注意：randomizer.ini 中有 Actif=0，随机器已停用。"),
    "gen_dll_absente": ("ATTENTION : xinput1_4.dll absent du dossier du jeu, la seed ne sera pas appliquée "
                        "(copie DLL\\xinput1_4.dll).",
                        "WARNING: xinput1_4.dll is missing from the game folder, the seed will not be applied "
                        "(install the DLL).",
                        "注意：ゲームフォルダーに xinput1_4.dll がないため、シードは適用されません（DLL をインストールしてください）。",
                        "ATENCIÓN: falta xinput1_4.dll en la carpeta del juego, la seed no se aplicará "
                        "(instala la DLL).",
                        "ATENÇÃO: xinput1_4.dll não está na pasta do jogo, a seed não será aplicada (instala a "
                        "DLL).",
                        "ВНИМАНИЕ: в папке игры нет xinput1_4.dll, сид не будет применён (установите DLL).",
                        "注意：游戏文件夹中缺少 xinput1_4.dll，种子不会生效（请安装 DLL）。"),
    "gen_relance": ("Relance le jeu pour que la nouvelle seed soit prise en compte.",
                    "Restart the game for the new seed to take effect.", "新しいシードを反映するにはゲームを再起動してください。",
                    "Reinicia el juego para que se aplique la nueva seed.",
                    "Reinicia o jogo para que a nova seed seja aplicada.",
                    "Перезапустите игру, чтобы новый сид вступил в силу.", "重新启动游戏以使新种子生效。"),

    # ------------------------------------------------------------ armes bonus (spoiler)
    # Les autres objets prennent leur nom officiel dans le jeu (noms_objets.py). Ces deux-là n'ont pas de nom
    # à part dans le jeu : nom officiel de l'arme + mention des munitions illimitées (anglais si le jeu n'a
    # pas la langue : portugais, russe ; « Samurai Edge » n'est pas traduit en chinois dans nos sources).
    "objet_5": ("Samurai Edge (munitions illimitées)", "Samurai Edge (unlimited ammo)", "サムライエッジ（無限弾）",
                "Samurai Edge (munición ilimitada)", "Samurai Edge (munições ilimitadas)",
                "Samurai Edge (бесконечные патроны)", "Samurai Edge（无限弹药）"),
    "objet_14": ("Lance-roquettes (munitions illimitées)", "Rocket Launcher (unlimited ammo)",
                 "ロケットランチャー（無限弾）", "Lanzacohetes (munición ilimitada)", "Rocket Launcher (munições ilimitadas)",
                 "Rocket Launcher (бесконечные патроны)", "火箭筒（无限弹药）"),
}


# Allemand et italien (ajoutés le 20/11/2026) : clé -> (allemand, italien)
ALLEMAND_ITALIEN = {
    'onglet_randomizer': ('Randomizer',
                          'Randomizer'),
    'onglet_spoiler': ('Spoiler',
                       'Spoiler'),
    'onglet_aide': ('Projekt unterstützen',
                    'Aiuta il progetto'),
    'onglet_installation': ('Installation',
                            'Installazione'),
    'onglet_generer': ('Seed erstellen',
                       'Genera un seed'),
    'install_etapes': ('Nur einmal:\n1.  Spielordner prüfen (er wird meist automatisch gefunden).\n2.  Auf „DLL installieren“ klicken.\n3.  Die Tabs „Seed erstellen“ und „Spoiler“ werden freigeschaltet.',
                       'Solo una volta:\n1.  Controlla la cartella del gioco (di solito viene trovata da sola).\n2.  Clicca su «Installa la DLL».\n3.  Le schede «Genera un seed» e «Spoiler» si sbloccano.'),
    'install_etape_proton': ('Auf Steam Deck / Linux: zusätzlich die Startoption unten in Steam einfügen.',
                             "Su Steam Deck / Linux: incolla anche l'opzione di avvio qui sotto in Steam."),
    'suivant_generer': ('Weiter: Seed erstellen  →',
                        'Avanti: genera un seed  →'),
    'carte_jeu': ('Spiel',
                  'Gioco'),
    'carte_partie': ('Charakter und Schwierigkeit',
                     'Personaggio e difficoltà'),
    'carte_options': ('Optionen',
                      'Opzioni'),
    'carte_fun': ('Spaß',
                  'Divertimento'),
    'note_fun': ('Optionen nur zum Spaß: Sie machen das Spiel deutlich leichter.',
                 'Opzioni solo per divertirsi: rendono il gioco molto più facile.'),
    'note_armes_bonus_fun': ('Jede angehakte Waffe ersetzt mit unendlicher Munition einen zufälligen Gegenstand. Am Boden siehst du den ursprünglichen Gegenstand, bis du ihn aufhebst.',
                             "Ogni arma spuntata, con munizioni illimitate, sostituisce un oggetto a caso. A terra vedi l'oggetto originale finché non lo raccogli."),
    'arme_bonus_samurai': ('Samurai Edge',
                           'Samurai Edge'),
    'arme_bonus_roquettes': ('Raketenwerfer',
                             'Lanciarazzi'),
    'qdv_passer_ouverture': ('Logos und Startvideo überspringen', 'Salta i loghi e il video iniziale'),
    'qdv_note_passer_ouverture': ('Beim Spielstart werden die Logos (Capcom…) und das Eröffnungsvideo (der Zombie in der Leichenhalle) übersprungen: Du landest direkt im Titelbildschirm. Gilt ab dem nächsten Spielstart.', "All'avvio del gioco, i loghi (Capcom…) e il video d'apertura (lo zombi dell'obitorio) vengono saltati: arrivi direttamente alla schermata del titolo. Valido dal prossimo avvio del gioco."),
    'qdv_passer_intro': ('Einleitung zu Spielbeginn überspringen', "Salta l'introduzione a inizio partita"),
    'qdv_note_passer_intro': ('Neues Spiel, mit Chris wie mit Jill: Die Einleitungsszenen im Herrenhaus (der Zombie im Flur, Weskers Verschwinden und bei Jill Barry) gelten als gesehen. Jill erhält außerdem ihren Dietrich. Die Ankunftssequenzen laufen weiterhin. Mit zufälligen Türen immer aktiv.', 'Nuova partita, sia con Chris sia con Jill: le scene introduttive nella villa (lo zombi del corridoio, la scomparsa di Wesker e, per Jill, Barry) contano come già viste. Jill riceve anche il grimaldello. I filmati di arrivo vengono ancora riprodotti. Sempre attivo con le porte casuali.'),
    'note_portes_intro': ('Die Einleitung wird automatisch übersprungen: Ihre Szenen blockieren die Türen der Eingangshalle, des Speisesaals und des Flurs. So können diese Türen wie die anderen gemischt werden.', "L'introduzione viene saltata automaticamente: le sue scene bloccano le porte dell'atrio, della sala da pranzo e del corridoio. Così queste porte possono essere mescolate come le altre."),
    'ennemi_zombies': ('Zombies', 'Zombi'),
    'ennemi_crimson': ('Crimson Heads', 'Crimson Heads'),
    'note_ennemis_provisoire': (
        'Vorläufig auf Sehr leicht (Chris und Jill) sowie auf Leicht und Schwer mit Chris: Die Gegner sind dort noch '
        'nicht erfasst, der Seed nutzt die Daten eines ähnlichen Schwierigkeitsgrads.',
        'Provvisorio a Molto facile (Chris e Jill) e a Facile e Difficile con Chris: lì i nemici non sono ancora stati '
        'rilevati, il seed usa i dati di una difficoltà simile.'),
    'ennemi_ancien': ('Crimson-Ältester', 'Crimson anziano'),
    'ennemi_chiens': ('Hunde (Cerberus)', 'Cani (Cerberus)'),
    'ennemi_corbeaux': ('Krähen', 'Corvi'),
    'ennemi_hunters': ('Hunter', 'Hunter'),
    'ennemi_chimeres': ('Chimären', 'Chimere'),
    'ennemi_araignees': ('Spinnen', 'Ragni'),
    'ennemi_requins': ('Haie', 'Squali'),
    'ennemi_tyrant': ('Tyrant (erste Form)', 'Tyrant (prima forma)'),
    'ennemi_serpents': ('Schlangen', 'Serpenti'),
    'ennemi_abeilles': ('Bienen', 'Api'),
    'ennemi_lisa': ('Lisa Trevor', 'Lisa Trevor'),
    'note_ennemis_types': (
        'Regler: wie oft dieser Gegner im Vergleich zu den anderen vorkommt; bei 0 % wird er nie hinzugefügt. Nicht '
        'angehakt: Gegner dieses Typs bleiben an ihrem Platz. Auch die Bosse des Spiels bleiben an ihrem Platz.',
        'Barra: la frequenza di questo nemico rispetto agli altri; a 0 % non viene mai aggiunto. Non spuntato: i nemici '
        'di questo tipo restano al loro posto. Anche i boss del gioco restano al loro posto.'),
    'note_ennemis_nombres': (
        'Lisa Trevor und Tyrant: wie viele es im Seed gibt, höchstens einer pro Raum, in zufälligen Räumen. Gibt es nicht '
        'genug passende Räume, sind es weniger.',
        'Lisa Trevor e Tyrant: quanti ce ne sono nel seed, al massimo uno per stanza, in stanze casuali. Se non ci sono '
        'abbastanza stanze adatte, ce ne sono meno.'),
    'ennemis_hasard': ('Zufällig', 'A caso'),
    'ennemis_de': (
        'Zufälliger Prozentsatz, geheim bis zum Spiel. Zum Abbrechen erneut klicken.',
        'Percentuale casuale, segreta fino al gioco. Fai di nuovo clic per annullare.'),
    'ennemis_depart': ('Startwerte wiederherstellen', 'Ripristina i valori iniziali'),
    'gen_ennemis_reglages': ('Gegner: {liste}.', 'Nemici: {liste}.'),
    'alerte_proton': ('Du verwendest die Windows-Version mit Proton. Lade auf dem Steam Deck (oder unter Linux) lieber '
                      'die Linux-Version herunter (Datei …-linux.tar.gz): Sie ist dafür gemacht.',
                      'Stai usando la versione Windows con Proton. Su Steam Deck (o Linux), scarica invece la versione '
                      'Linux (file …-linux.tar.gz): è fatta apposta.'),
    'onglet_indices': ('Hinweise', 'Indizi'),
    'carte_indices_objets': ('Wo ist dieser Gegenstand?', "Dov'è questo oggetto?"),
    'carte_indices_pieces': ('Verbirgt dieser Raum etwas?', 'Questa stanza nasconde qualcosa?'),
    'col_indice_objet': ('Gegenstand', 'Oggetto'),
    'col_indice_zone': ('Bereich', 'Zona'),
    'col_indice_piece': ('Raum', 'Stanza'),
    'col_indice_indice': ('Hinweis', 'Indizio'),
    'indice_cache': ('▸ Klicken zum Anzeigen', '▸ Clicca per vedere'),
    'indice_important': ('Etwas Wichtiges', 'Qualcosa di importante'),
    'indice_rien': ('Nichts Wichtiges', 'Niente di importante'),
    'note_indices': ('Seed {graine}. Festgefahren? Klicke auf ein Feld, um es aufzudecken, eines nach dem anderen: '
                     'zuerst den Bereich, dann bei Bedarf den genauen Raum. „Wichtig“ sind die gemischten Schlüssel, '
                     'Rätselgegenstände und Waffen.',
                     'Seed {graine}. Bloccato? Clicca su una casella per rivelarla, una alla volta: prima la zona, '
                     'poi la stanza esatta se serve. «Importanti» sono le chiavi, gli oggetti degli enigmi e le armi '
                     'mescolati.'),
    'indices_aucun': ('Dieser Seed mischt weder Schlüssel noch Rätselgegenstände noch Waffen: Es gibt keine Hinweise.',
                      'Questo seed non mescola chiavi, oggetti degli enigmi né armi: non ci sono indizi da dare.'),
    'zone_manoir': ('Villa', 'Villa'),
    'zone_cour': ('Hof', 'Cortile'),
    'zone_residence': ('Wohnheim', 'Residenza'),
    'zone_labo': ('Labor', 'Laboratorio'),
    'zone_heliport': ('Hubschrauberlandeplatz', 'Eliporto'),
    'col_lieu': ('Ort',
                 'Luogo'),
    'col_origine': ('Ursprünglicher Gegenstand',
                    'Oggetto originale'),
    'col_nouveau': ('Ersetzt durch',
                    'Sostituito da'),
    'rechercher': ('Suchen',
                   'Cerca'),
    'effacer_recherche': ('Leeren',
                          'Cancella'),
    'resultats_recherche': ('{n} Zeile(n) gefunden',
                            '{n} riga/e trovate'),
    'carte_fous': ('Gefährlich', 'Pericoloso'),
    'carte_chaos': ('Chaos', 'Caos'),
    'carte_ennemis': ('Gegner',
                      'Nemici'),
    'carte_portes': ('Türen', 'Porte'),
    'carte_armes': ('Waffen', 'Armi'),
    'carte_cles': ('Schlüssel und Rätselgegenstände', 'Chiavi e oggetti degli enigmi'),
    'carte_gourde': ('Feldflasche', 'Borraccia'),
    'vieille_109': ('Badewanne (Bad am gewundenen Flur)', 'Vasca da bagno (bagno del corridoio tortuoso)'),
    'vieille_10e': ('Schrank im Schlafzimmer des Forschers', "Armadio della camera del ricercatore"),
    'vieille_118': ('Lager im Ostflügel (Erdgeschoss)', 'Ripostiglio est (piano terra)'),
    'vieille_209': ('Kommode im Schlafzimmer (Obergeschoss)', 'Cassettiera della camera (primo piano)'),
    'vieille_21c': ('Regal in der Küche (Keller)', 'Scaffale della cucina (seminterrato)'),
    'disque_mo_93': ('Tigerstatue (Villa)', 'Statua della tigre (villa)'),
    'disque_mo_94': ('Treppe des Labors', 'Scala del laboratorio'),
    'disque_mo_95': ('Raum der Bilddaten (Labor)', 'Sala dei dati visivi (laboratorio)'),
    'gourde_aleatoire': ('Zufällige Feldflasche', 'Borraccia casuale'),
    'note_gourde_aleatoire': ('Die Feldflasche (zum Verbrennen von Leichen) wird mit den Gegenständen gemischt.',
                              'La borraccia (per bruciare i corpi) viene mescolata con gli oggetti.'),
    'gourde_remplie': ('Feldflasche schon gefüllt', 'Borraccia già piena'),
    'note_gourde_remplie': ('Die Feldflasche enthält beim Aufheben schon ihre 2 Ladungen Kerosin.',
                            'La borraccia contiene già le sue 2 cariche di cherosene quando la raccogli.'),
    'modeles_sol_ok': ('Bodenmodelle für das Messer und die unendlichen Waffen aus den Spieldateien erstellt.',
                       'Modelli a terra del coltello e delle armi infinite creati dai file del gioco.'),
    'modeles_sol_err': ('Bodenmodelle nicht erstellt ({e}): Das Messer und die unendlichen Waffen sehen wie ein anderer '
                        'Gegenstand aus.',
                        "Modelli a terra non creati ({e}): il coltello e le armi infinite avranno l'aspetto di un altro "
                        "oggetto."),
    'enigmes_aleatoires': ('Zufällige Rätselgegenstände', 'Oggetti degli enigmi casuali'),
    'note_enigmes_aleatoires': ('Die angehakten Rätselgegenstände (Kurbeln, Masken, Batterie, Schmuckkästchen…) '
                                'werden mit den Gegenständen gemischt. Das Spiel bleibt immer schaffbar. Hake die ab, '
                                'die an ihrem Platz bleiben sollen.',
                                'Gli oggetti degli enigmi selezionati (manovelle, maschere, batteria, portagioie…) '
                                'vengono mescolati con gli oggetti. La partita resta sempre completabile. Deseleziona '
                                'quelli che devono restare al loro posto.'),
    'note_cles_aleatoires': ('Die Schlüssel des Herrenhauses (Schwert, Rüstung, Schild, Helm, die 5 alten Schlüssel) und der '
                             'Unterkunft (Räume 001 und 003, Galerie, Kontrollraum) sowie der Schlüssel für den Hochspannungsbereich im Labor werden mit den Gegenständen '
                             'gemischt. Das Spiel bleibt immer schaffbar: Ein Schlüssel liegt nie hinter der Tür, die '
                             'er öffnet. Hake die ab, die an ihrem Platz bleiben sollen.',
                             'Le chiavi della villa (spada, armatura, scudo, elmo, le 5 chiavi vecchie) e della residenza '
                             '(stanze 001 e 003, galleria, sala di controllo), oltre alla chiave della zona ad alta tensione del laboratorio, vengono mescolate con gli oggetti. La '
                             'partita resta sempre completabile: una chiave non è mai dietro la porta che apre. Deseleziona '
                             'quelle che devono restare al loro posto.'),
    'gen_cles_echec': ('Die Schlüssel konnten für diesen Seed nicht platziert werden: Versuche einen anderen.',
                       'Impossibile piazzare le chiavi con questo seed: provane un altro.'),
    'role_beta': ('Betatester', 'Beta tester'),
    'role_beta_releves': ('Betatest und Erfassung der Gegenstände', 'Beta test e rilevamento degli oggetti'),
    'role_releves': ('Tests und Erfassung der Gegenstände', 'Test e rilevamento degli oggetti'),
    'serre_dangereuse': ('Wichtige Gegenstände im Gewächshaus', 'Oggetti importanti nella serra'),
    'capsule_pleine': ('Treibstoffkapsel schon voll', 'Capsula di carburante già piena'),
    'note_capsule_pleine': ('Normalerweise ist die Treibstoffkapsel im Labor leer und wird dort gefüllt. Aktiviert: '
                            'Sie ist beim Aufheben schon voll. Achtung: Wenn du rennst, angegriffen wirst oder '
                            'schießt, während du sie trägst, explodiert sie (sofortiger Tod). Leg sie schnell in eine '
                            'Truhe und geh zu Fuß zum Generator im Labor.',
                            "Normalmente la capsula di carburante del laboratorio è vuota e si riempie sul posto. "
                            "Attivato: è già piena quando la raccogli. Attenzione: se corri, vieni attaccato o spari "
                            "mentre la porti, esplode (morte immediata). Mettila subito in un baule e cammina fino al "
                            "generatore del laboratorio."),
    'autodefense_partout': ('Überall Selbstverteidigungspistolen',
        'Pistole di autodifesa ovunque'),
    'note_autodefense_partout': ('Jeder unten angekreuzte Gegenstand wird zu einer Selbstverteidigungspistole mit nur einer Kugel. Entferne das Häkchen bei allem, was bleiben soll: Ohne Farbbänder kannst du kaum noch speichern. Schlüssel, Rätselgegenstände und Waffen ändern sich nicht.',
        'Ogni oggetto selezionato qui sotto diventa una pistola di autodifesa con un solo colpo. Deseleziona ciò che vuoi tenere: senza nastri inchiostrati non puoi quasi più salvare. Chiavi, oggetti degli enigmi e armi non cambiano.'),
    'gen_autodefense_partout': ('Durch Selbstverteidigungspistolen ersetzt: {liste}.',
        'Sostituiti con pistole di autodifesa: {liste}.'),
    "autodefense_depart": ("Selbstverteidigungspistole zu Beginn möglich", "Pistola di autodifesa possibile all'inizio"),
    "note_autodefense_depart": (
        "Mit „Garantierte Startwaffe“: Die Selbstverteidigungspistole (nur eine Kugel) zählt als Startwaffe. Sie kann "
        "ausgelost werden, mit derselben Chance wie jede Waffe (Chris: zusätzlich zum Messer; Jill: statt der Pistole). "
        "Sie landet nie an der Stelle des Messers; wird sie nicht gezogen, kann sie überall sonst sein, auch in der Startkiste.",
        "Con «Arma garantita all'inizio»: la pistola di autodifesa (un solo colpo) conta come arma iniziale. Può uscire "
        "al sorteggio, con la stessa probabilità di ciascuna arma (Chris: oltre al coltello; Jill: al posto della "
        "pistola). Non finisce mai al posto del coltello; se non esce, può trovarsi ovunque, baule iniziale compreso."),
    'lance_flammes_aleatoire': ('Flammenwerfer gemischt (Chris)', 'Lanciafiamme mescolato (Chris)'),
    'note_lance_flammes_aleatoire': (
        'Der Flammenwerfer wird an die Halterung im geraden Gang der Höhle gehängt, um die Tür zu öffnen. Aktiviert: '
        'Er ist woanders versteckt, und ein anderer Gegenstand liegt an seiner Stelle im Felsgang. Achtung: Nimmst du '
        'diesen Gegenstand, schließt sich die Tür hinter dir. Hab den Flammenwerfer im Inventar, bevor du durch diese '
        'Tür gehst, sonst sitzt du fest.',
        "Il lanciafiamme si appende al pannello del corridoio dritto della grotta per aprire la porta. Attivato: è "
        "nascosto altrove, e un altro oggetto prende il suo posto nel corridoio del masso. Attenzione: raccogliere "
        "quell'oggetto chiude la porta dietro di te. Tieni il lanciafiamme nell'inventario prima di passare quella "
        "porta, altrimenti resti bloccato."),
    'embleme_dore': ('Goldenes Emblem gemischt', 'Emblema dorato mescolato'),
    'note_embleme_dore': ('Im Versteck der Bar nimmt man das goldene Emblem und muss dort das Emblem einsetzen, um '
                          'wieder hinauszukommen. Aktiviert: Dort bekommt man einen anderen Gegenstand, und das '
                          'goldene Emblem ist woanders versteckt. Achtung: Hast du das Emblem beim Nehmen nicht dabei, '
                          'bleibst du eingesperrt (lade deinen Spielstand).',
                          "Nel nascondiglio del bar si prende l'emblema dorato e bisogna mettervi l'emblema per "
                          "uscire. Attivato: lì ricevi un altro oggetto, e l'emblema dorato è nascosto altrove. "
                          "Attenzione: se non hai l'emblema con te quando lo prendi, resti chiuso dentro (ricarica il "
                          "salvataggio)."),
    'fusees_aleatoires': ('Signalraketen überall', 'Razzi di segnalazione ovunque'),
    'note_fusees_aleatoires': ('Am Ende des Spiels ruft man mit dem Gegenstand „Signalraketen“ (ein einziger '
                               'Gegenstand) auf dem Hubschrauberlandeplatz den Hubschrauber. Aktiviert: Dieser '
                               'Gegenstand ist woanders im Spiel versteckt und muss vor dem Ende gefunden werden. '
                               'Wichtig: Heb auf dem Landeplatz auch den Gegenstand auf, der an seiner Stelle liegt, '
                               'sonst funktioniert er nicht.',
                               "Alla fine del gioco, si usa l'oggetto «Razzo di segnalazione» (un solo oggetto) "
                               "sull'eliporto per chiamare l'elicottero. Attivato: questo oggetto è nascosto altrove "
                               "nel gioco e va trovato prima della fine. Importante: sull'eliporto, raccogli anche "
                               "l'oggetto messo al suo posto, altrimenti non funzionerà."),
    'note_serre_dangereuse': ('Öffnet man im Gewächshaus das falsche Rohr, sterben die Pflanzen: Die gemischten '
                              'Gegenstände an Stelle der Pflanzen können dann zerstört werden. Aktiviert: Jeder '
                              'Gegenstand kann eine Pflanze ersetzen, Waffen, Schlüssel und Rätselgegenstände inklusive. '
                              'Deaktiviert: Nur gewöhnliche Gegenstände (Kräuter, Munition…) ersetzen die Pflanzen.',
                              'Nella serra, aprendo il tubo sbagliato le piante muoiono: gli oggetti mescolati al '
                              'posto delle piante possono quindi essere distrutti. Attivata: qualsiasi oggetto può '
                              'sostituire una pianta, armi, chiavi e oggetti degli enigmi compresi. Disattivata: solo '
                              'oggetti comuni (erbe, munizioni…) sostituiscono le piante.'),
    'partie_nouvelle': ('Neues Spiel', 'Nuova partita'),
    'note_partie_nouvelle': ('Antwort auf die Frage nach deinem Spielstil', 'Risposta alla domanda sul tuo stile di gioco'),
    'partie_ufp': ('Neues Spiel+', 'Nuova partita+'),
    'note_partie_ufp': ('Spiel schon beendet: Der Schwierigkeitsgrad wird nach Namen gewählt. Freigeschaltete unendliche Waffen werden nicht gegeben (siehe Bonuswaffen).',
                        'Gioco già finito: scegli la difficoltà per nome. Le armi infinite sbloccate non vengono date (vedi Armi bonus).'),
    'note_cle_placard_ufp': ('Bei Neues Spiel+ legt das Spiel den Kammerschlüssel schon in die Kiste.',
                             'In Nuova partita+ il gioco mette già la chiave del ripostiglio nel baule.'),
    'cle_placard': ('Kammerschlüssel von Anfang an', "Chiave del ripostiglio dall'inizio"),
    'note_cle_placard': ('Der Schlüssel zum Kostümraum liegt von Anfang an in der Kiste, wie nach dem Durchspielen. '
                         'Nur bei einem neuen Spiel (aus einem abgeschlossenen Spielstand gibt ihn das Spiel schon).',
                         "La chiave della stanza dei costumi è nel baule fin dall'inizio, come quando hai già finito "
                         "il gioco. Solo in una nuova partita (da un salvataggio di gioco finito, il gioco la dà già)."),
    'portes_aleatoires': ('Zufällige Türen', 'Porte casuali'),
    'note_portes': ('Alle Türen des Spiels werden zusammen gemischt: Herrenhaus, Hof, Unterkunft und Labor. Eine Tür führt immer dorthin zurück, wo man herkam, und das Spiel bleibt schaffbar. Schaltet automatisch alle zufälligen Schlüssel und Rätselgegenstände ein. Vorerst werden falsche Ladetüren nicht gemischt: Sie verbinden zwei Seiten desselben Raums, wie in Aqua Ring Entry (40D). Sie führen immer auf die andere Seite, wie im Originalspiel.',
        'Tutte le porte del gioco vengono mescolate insieme: villa, cortile, residenza e laboratorio. Una porta riporta sempre da dove si è venuti e la partita resta completabile. Attiva automaticamente tutte le chiavi e tutti gli oggetti degli enigmi casuali. Per ora, le false porte di caricamento non vengono mescolate: sono quelle che collegano due lati della stessa stanza, come in Aqua Ring Entry (40D). Portano sempre dall\'altro lato, come nel gioco originale.'),
    'portes_serrures': ('Zufällige Schlösser',
        'Serrature casuali'),
    'note_portes_serrures': ('Auch die abgeschlossenen Türen ändern sich: Der Helmschlüssel öffnet zum Beispiel andere Türen als sonst. Jeder Schlüssel öffnet weiterhin gleich viele Türen.',
        "Cambiano anche le porte chiuse a chiave: la chiave dell'elmo, per esempio, apre porte diverse dal solito. Ogni chiave apre sempre lo stesso numero di porte."),
    'portes_depart': ('Zufälliger Startraum',
        'Stanza iniziale casuale'),
    'note_portes_depart': ('Das Spiel beginnt in einem zufälligen Raum, irgendwo im Spiel. Der Spoiler verrät, in welchem.',
        'La partita inizia in una stanza a caso, in qualunque punto del gioco. Lo spoiler dice quale.'),
    'portes_placard': ('Tür zum Kostümraum',
        'Porta della stanza dei costumi'),
    'note_portes_placard': ('Die Tür zum Kostümraum wird mit den anderen gemischt, und ihr Schlüssel wird zu einem Gegenstand, den du irgendwo im Spiel finden musst, auch bei Neues Spiel+. Die Option „Kammerschlüssel von Anfang an“ wird ausgeschaltet.',
        "La porta della stanza dei costumi viene mescolata con le altre e la sua chiave diventa un oggetto da trovare nel gioco, anche in Nuova partita+. L'opzione «Chiave del ripostiglio dall'inizio» viene disattivata."),
    'note_cle_placard_portes': ('Ausgeschaltet: Die Tür zum Kostümraum ist gemischt (Reiter „Türen“), ihr Schlüssel muss also im Spiel gefunden werden.',
        'Disattivata: la porta della stanza dei costumi è mescolata (scheda Porte), quindi la chiave va trovata nel gioco.'),
    'legende_porte': ('Türen',
        'Porte'),
    'carte_spoiler': ('Spoiler',
                      'Spoiler'),
    'carte_releve': ('Erfassungsmodus',
                     'Modalità rilevamento'),
    'carte_avancement': ('Fortschritt der Erfassung',
                         'Avanzamento dei rilevamenti'),
    'langue': ('Sprache',
               'Lingua'),
    'langue_auto': ('Automatisch',
                    'Automatica'),
    'parcourir': ('Durchsuchen…',
                  'Sfoglia…'),
    'installer_dll': ('DLL installieren',
                      'Installa la DLL'),
    'maj_dll': ('DLL aktualisieren',
                'Aggiorna la DLL'),
    'desinstaller_dll': ('DLL deinstallieren',
                         'Disinstalla la DLL'),
    'supprimer_seed': ('Installierten Seed entfernen',
                       'Rimuovi il seed installato'),
    'note_desinstaller': ('Die DLL zu deinstallieren genügt, um das Originalspiel zurückzubekommen.',
                          'Basta disinstallare la DLL per riavere il gioco originale.'),
    'badge_jeu_introuvable': ('●  Spiel nicht gefunden: wähle den Ordner mit bhd.exe',
                              '●  Gioco non trovato: scegli la cartella che contiene bhd.exe'),
    'badge_autre_dll': ('●  Eine andere xinput1_4.dll ist vorhanden',
                        "●  È presente un'altra xinput1_4.dll"),
    'badge_installe': ('●  Randomizer installiert',
                       '●  Randomizer installato'),
    'badge_dll_ancienne': ('●  DLL muss aktualisiert werden',
                           '●  La DLL va aggiornata'),
    'versions_test': ('Testversionen', 'Versioni di prova'),
    'info_versions_test': ('Bietet auch Testversionen (Pre-Releases) an: Neues früher, aber weniger getestet.',
                           'Propone anche le versioni di prova (pre-release): novità in anticipo, ma meno testate.'),
    'maj_verifier': ('Nach Updates suchen', 'Cerca aggiornamenti'),
    'maj_test_disponible': ('Testversion v{version}', 'Versione di prova v{version}'),
    'maj_test_info': ('Testversion v{version} verfügbar', 'Versione di prova v{version} disponibile'),
    'seg_stable': ('Stabil', 'Stabile'),
    'seg_test': ('Test', 'Test'),
    'maj_aucune': ('Kein Update', 'Nessun aggiornamento'),
    'maj_a_jour': ('Aktuell', 'Aggiornato'),
    'maj_limite': ('Warten auf GitHub', 'In attesa di GitHub'),
    'maj_limite_note': (
        'GitHub begrenzt die Anzahl der Prüfungen pro Stunde. Nächster automatischer Versuch in {n} Min.',
        'GitHub limita il numero di verifiche all\'ora. Nuovo tentativo automatico tra {n} min.'),
    'maj_hors_ligne': ('Keine Verbindung', 'Nessuna connessione'),
    'maj_disponible': ('Update v{version}',
                       'Aggiornamento v{version}'),
    'maj_confirmer': ('Version {version} ist verfügbar (du hast {actuelle}).\n\nJetzt herunterladen und installieren? Die App startet danach von selbst neu.',
                      "È disponibile la versione {version} (hai la {actuelle}).\n\nScaricarla e installarla ora? L'app si riavvierà da sola."),
    'maj_telechargement': ('Herunterladen… {pct} %',
                           'Download… {pct} %'),
    'maj_erreur': ('Das Update ist fehlgeschlagen:\n{e}\n\nDownload-Seite öffnen?',
                   "L'aggiornamento non è riuscito:\n{e}\n\nAprire la pagina di download?"),
    'maj_page': ('Version {version} ist verfügbar (du hast {actuelle}).\n\nDownload-Seite öffnen?',
                 'È disponibile la versione {version} (hai la {actuelle}).\n\nAprire la pagina di download?'),
    'badge_origine': ('●  Originalspiel (DLL nicht installiert)',
                      '●  Gioco originale (DLL non installata)'),
    'badge_version': ('●  Nicht unterstützte bhd.exe-Version: Der Randomizer bleibt inaktiv (Spiel unverändert).',
                      '●  Versione di bhd.exe non supportata: il randomizer resterà inattivo (gioco invariato).'),
    'badge_seed': ('●  Seed {graine}{armes}',
                   '●  Seed {graine}{armes}'),
    'badge_armes': (' · Waffen',
                    ' · armi'),
    'badge_aucune_seed': ('●  Kein Seed installiert',
                          '●  Nessun seed installato'),
    'proton_titre': ('Steam Deck / Linux: Startoption des Spiels',
                     'Steam Deck / Linux: opzione di avvio del gioco'),
    'proton_note': ('Das Spiel läuft unter Proton: Füge diese Option einmal in Steam ein (Eigenschaften des Spiels → Startoptionen), damit die DLL geladen wird.',
                    'Il gioco gira con Proton: incolla questa opzione una volta in Steam (Proprietà del gioco → Opzioni di avvio) perché la DLL venga caricata.'),
    'proton_dinput8': ('Auch dinput8.dll laden (für BhdTool oder einen anderen Mod, der sie nutzt)',
                       "Carica anche dinput8.dll (per BhdTool o un'altra mod che la usa)"),
    'proton_detecte': ('  · im Spielordner gefunden',
                       '  · trovata nella cartella del gioco'),
    'copier': ('Kopieren',
               'Copia'),
    'copie_ok': ('Startoption kopiert: in Steam einfügen, Eigenschaften des Spiels → Startoptionen.',
                 'Opzione di avvio copiata: incollala in Steam, Proprietà del gioco → Opzioni di avvio.'),
    'personnage': ('Charakter',
                   'Personaggio'),
    'difficulte': ('Schwierigkeit',
                   'Difficoltà'),
    'a_venir': ('demnächst',
                'in arrivo'),
    'diff_Très facile': ('Sehr leicht',
                         'Molto facile'),
    'diff_Facile': ('Leicht',
                    'Facile'),
    'diff_Normal': ('Normal',
                    'Normale'),
    'diff_Difficile': ('Schwer',
                       'Difficile'),
    'diff_Real Survival': ('Real Survival',
                           'Real Survival'),
    'armes_aleatoires': ('Zufällige Waffen',
                         'Armi casuali'),
    'note_armes': ('Die normalen Waffen des Spiels werden mit den Gegenständen gemischt. Entferne den Haken bei denen, die an ihrem Platz bleiben sollen.',
                   'Le armi normali del gioco vengono mescolate con gli oggetti. Togli la spunta a quelle che devono restare al loro posto.'),
    'arme_pistolet': ('Pistole',
                      'Pistola'),
    'arme_fusil_pompe': ('Gewehr',
                         'Fucile'),
    'arme_fusil_assaut': ('Kampfgewehr',
                          "Fucile d'assalto"),
    'arme_lance_grenades': ('Granatwerfer',
                            'Lanciagranate'),
    'arme_lance_flammes': ('Flammenwerfer',
                           'Lanciafiamme'),
    'arme_autodefense': ('Selbstverteidigungswaffe',
                         'Pistola per autodifesa'),
    'arme_lance_roquettes': ('Raketenwerfer (Spielende)',
                             'Lanciarazzi (fine del gioco)'),
    'arme_couteau_araignee': ('Messer (Spinnenraum)', 'Coltello (stanza del ragno)'),
    'arme_magnum': ('Magnum',
                    'Magnum'),
    'chris_uniquement': ('Nur Chris',
                         'Solo Chris'),
    'jill_uniquement': ('Nur Jill',
                        'Solo Jill'),
    'cles_aleatoires': ('Zufällige Schlüssel',
                        'Chiavi casuali'),
    'ennemis_aleatoires': ('Zufällige Gegner',
                           'Nemici casuali'),
    'armes_bonus': ('Bonuswaffen',
                    'Armi bonus'),
    'note_armes_bonus': ('Samurai Edge und Raketenwerfer mit unendlicher Munition: normalerweise freigeschaltet, wenn man das Spiel auf Normal oder Schwer in unter 5 h bzw. unter 3 h beendet.',
                         'Samurai Edge e lanciarazzi con munizioni illimitate: di norma si sbloccano finendo il gioco a Normale o Difficile in meno di 5 h e di 3 h.'),
    'aucune_arme': ('Keine Waffe angehakt: Die Waffen bleiben an ihrem Platz.',
                    'Nessuna arma spuntata: le armi restano al loro posto.'),
    'objets_visibles': ('Gegenstände am Boden sichtbar',
                        'Oggetti visibili a terra'),
    'note_objets_visibles': ('Der neue Gegenstand erscheint direkt im Raum und in der Vorschau vor dem Aufheben. Ohne Haken siehst du den ursprünglichen Gegenstand, bis du ihn aufhebst.',
                             "Il nuovo oggetto appare direttamente nella stanza e nell'anteprima prima di raccoglierlo. Senza spunta vedi l'oggetto originale finché non lo raccogli."),
    'onglet_archipelago': ('Archipelago',
                           'Archipelago'),
    'carte_archipelago': ('Archipelago  ·  demnächst',
                          'Archipelago  ·  in arrivo'),
    'ap_intro': ('Archipelago ist ein Multi-Game-Randomizer: Die Gegenstände deines Spiels können in den Spielen anderer Spieler landen (und umgekehrt), jeder in seinem eigenen Spiel, gleichzeitig. Die Unterstützung für Resident Evil HD Remaster ist in Vorbereitung: Über diesen Tab wirst du dich mit einem Archipelago-Spiel verbinden.',
                 'Archipelago è un randomizer multi-gioco: gli oggetti della tua partita possono finire nei giochi di altri giocatori (e viceversa), ognuno nel proprio gioco, contemporaneamente. Il supporto per Resident Evil HD Remaster è in preparazione: questa scheda servirà a collegarsi a una partita Archipelago.'),
    'ap_site': ('Archipelago-Website',
                'Sito di Archipelago'),
    'carte_ap_connexion': ('Verbindung',
                           'Connessione'),
    'ap_serveur': ('Server (Adresse:Port)',
                   'Server (indirizzo:porta)'),
    'ap_joueur': ('Spielername (Slot)',
                  'Nome del giocatore (slot)'),
    'ap_mot_de_passe': ('Passwort (falls das Spiel eines hat)',
                        'Password (se la partita ne ha una)'),
    'ap_connecter': ('Verbinden',
                     'Connetti'),
    'ap_etat': ('Nicht verbunden  ·  noch nicht verfügbar',
                'Non connesso  ·  non ancora disponibile'),
    'ap_deathlink': ('DeathLink (stirbt ein Spieler, sterben alle)',
                     'DeathLink (se un giocatore muore, muoiono tutti)'),
    'carte_ap_avancement': ('Was noch zu tun ist',
                            'Cosa resta da fare'),
    'ap_fait': ('erledigt',
                'fatto'),
    'ap_en_cours': ('in Arbeit',
                    'in corso'),
    'ap_a_faire': ('offen',
                   'da fare'),
    'ap_etape_releves': ('Erfassung aller Fundorte (Chris / Leicht in Arbeit)',
                         'Rilevamento di tutti i punti degli oggetti (Chris / Facile in corso)'),
    'ap_etape_cles': ('Schlüssel und Questgegenstände mit Logik (damit das Spiel schaffbar bleibt)',
                      'Chiavi e oggetti della missione con logica (perché il gioco resti completabile)'),
    'ap_etape_envoyer': ('Jeden aufgehobenen Fundort an den Server melden',
                         'Inviare al server ogni punto raccolto'),
    'ap_etape_recevoir': ('Die von anderen Spielern geschickten Gegenstände ins Inventar bekommen',
                          "Ricevere nell'inventario gli oggetti inviati dagli altri giocatori"),
    'ap_etape_monde': ('Die Archipelago-„Welt“ des Spiels (.apworld-Datei: Gegenstände, Fundorte, Regeln)',
                       'Il «mondo» Archipelago del gioco (file .apworld: oggetti, punti, regole)'),
    'ap_etape_objectif': ('Spielziel (Ende) an den Server senden',
                          'Obiettivo del gioco (finale) inviato al server'),
    'onglet_info': ('Info',
                    'Info'),
    'carte_projet': ('Projekt',
                     'Progetto'),
    'carte_auteur': ('Autor',
                     'Autore'),
    'carte_grands_testeurs': ('Top-Betatester', 'Grandi beta tester'),
    'carte_tests': ('Tests und Erfassung der Gegenstände',
                    'Test e rilevamento degli oggetti'),
    'carte_remerciements': ('Danke',
                            'Ringraziamenti'),
    'info_description': ('Mischt die Gegenstände des Herrenhauses bei jedem Durchlauf.',
                         'Mescola gli oggetti della villa a ogni partita.'),
    'lien_projet': ('Projektseite auf GitHub',
                    'Pagina del progetto su GitHub'),
    'lien_profil': ('GitHub-Profil',
                    'Profilo GitHub'),
    'info_licence': ('© 2026 Jojo / Michiyo und Mitwirkende · GPLv3-Lizenz: frei und quelloffen, mit Nennung des Autors und des Originalprojekts.',
                     "© 2026 Jojo / Michiyo e collaboratori · Licenza GPLv3: libero e open source, citando l'autore e il progetto originale."),
    'info_fan': ('Inoffizielles Fanprojekt, nicht mit Capcom verbunden. Resident Evil ist eine Marke von Capcom.',
                 'Progetto amatoriale non ufficiale, non affiliato a Capcom. Resident Evil è un marchio di Capcom.'),
    'info_bhdtool': ('BhdTool (eleval): Raumnamen und Verbindungen und eine große Hilfe bei der Erfassung.',
                     'BhdTool (eleval): nomi e collegamenti delle stanze, e un grande aiuto per i rilevamenti.'),
    'info_inspiration': ('Inspiriert von Community-Randomizern: BioRand und dem früheren Randomizer von Benn Powell.',
                         'Ispirato ai randomizer della community: BioRand e il precedente randomizer di Benn Powell.'),
    'quitter': ('Beenden',
                'Esci'),
    'sans_logique': ('Ohne Logik',
                     'Senza logica'),
    'fin_garantie': ('Nur das Ende garantiert', 'Solo il finale garantito'),
    'note_fin_garantie': ('Die angehakten Schlüssel und Rätselgegenstände werden fast zufällig gemischt: Geprüft wird '
                          'nur, dass man das Spiel beenden kann. Manche Schlüssel oder Gegenstände sind vielleicht nie '
                          'zu finden, und manche Räume bleiben das ganze Spiel über verschlossen.',
                          'Le chiavi e gli oggetti degli enigmi spuntati vengono mescolati quasi a caso: si verifica '
                          'solo che si possa finire il gioco. Alcune chiavi o oggetti potrebbero non trovarsi mai, e '
                          'alcune stanze potrebbero restare chiuse per tutta la partita.'),
    'note_sans_logique': ('Die angehakten Schlüssel und Rätselgegenstände (Tab „Schlüssel und Rätselgegenstände“) '
                          'werden zufällig gemischt, ohne zu prüfen, ob das Spiel schaffbar bleibt: Ein Schlüssel '
                          'kann hinter der Tür landen, die er öffnet, und das Spiel kann unschaffbar werden. Ohne '
                          'Wirkung, wenn keine der beiden Optionen angehakt ist.',
                          'Le chiavi e gli oggetti degli enigmi spuntati (scheda «Chiavi e oggetti degli enigmi») '
                          'vengono mescolati a caso, senza verificare che la partita resti completabile: una chiave può '
                          'finire dietro la porta che apre, e la partita può diventare impossibile da finire. Nessun '
                          'effetto se nessuna delle due opzioni è spuntata.'),
    'arme_depart': ('Garantierte Startwaffe',
                    "Arma garantita all'inizio"),
    "note_arme_depart_jill": (
        "Mit Jill: Die Startpistole wird durch eine der gemischten Waffen ersetzt, und die Pistole nimmt deren Platz "
        "ein. Jill beginnt mit leeren Händen: Rüste die Waffe im Inventar aus.",
        "Con Jill: la pistola iniziale è sostituita da una delle armi mescolate, e la pistola prende il posto di "
        "quell'arma. Jill inizia a mani nude: equipaggia l'arma dall'inventario."),
    'note_arme_depart': ("Eine der gemischten Waffen kommt zu Spielbeginn mit ihrer Grundmunition ins Inventar. "
                         "An ihrem Fundort liegt stattdessen ein zufälliger Gegenstand.",
                         "Una delle armi mescolate viene data nell'inventario all'inizio, con le sue munizioni di "
                         "base. Al suo posto ci sarà un oggetto a caso."),
    'graine': ('Seed',
               'Seed'),
    'au_hasard': ('Zufällig',
                  'Casuale'),
    'note_graine': ('Gleicher Seed + gleiche Optionen = gleiches Ergebnis.',
                    'Stesso seed + stesse opzioni = stesso risultato.'),
    'generer': ('Seed erstellen',
                'Genera il seed'),
    'installer_seed_case': ('Seed im Spiel installieren',
                            'Installa il seed nel gioco'),
    'dossier_seeds': ('Seed-Ordner',
                      'Cartella dei seed'),
    'pret': ('Bereit. Wähle deine Optionen und klicke dann auf „Seed erstellen“.',
             'Pronto. Scegli le opzioni, poi clicca su «Genera il seed».'),
    'donnees_absentes': ('Datendatei {fichier} nicht gefunden: Erstellen nicht möglich.',
                         'File di dati {fichier} non trovato: impossibile generare.'),
    'generation': ('Wird erstellt…',
                   'Generazione…'),
    'erreur': ('FEHLER: {e}',
               'ERRORE: {e}'),
    'echec_generation': ('Erstellen oder Installieren fehlgeschlagen.',
                         'Generazione o installazione non riuscita.'),
    'renvoi_spoiler': ('(vollständige Liste der Änderungen: Seite „Mein Seed“)',
                       '(elenco completo delle modifiche: pagina «Il mio seed»)'),
    'afficher_spoiler': ('Spoiler anzeigen',
                         'Mostra lo spoiler'),
    'spoiler_aucun': ('Noch kein Seed erstellt oder installiert.',
                      'Nessun seed ancora generato o installato.'),
    'spoiler_genere': ('Zuletzt erstellter Seed',
                       'Ultimo seed generato'),
    'spoiler_installe': ('Im Spiel installierter Seed',
                         'Seed installato nel gioco'),
    'spoiler_masque': ('{titre}: Spoiler ausgeblendet. Setze den Haken, um zu sehen, welcher Gegenstand welchen ersetzt.',
                       '{titre}: spoiler nascosto. Spunta la casella per vedere quale oggetto sostituisce quale.'),
    'releve_intro': (
        "Alle Gegenstände sind erfasst: Danke an alle, die geholfen haben! Bei den Gegnern fehlen noch Daten. Während du spielst, notiert die DLL Gegenstände, Gegner und Türen jedes besuchten Raums, ohne dein Spiel zu verändern.",
        "Tutti i rilevamenti degli oggetti sono completi: grazie a chi ha aiutato! Mancano ancora alcuni rilevamenti dei nemici. Mentre giochi, la DLL annota oggetti, nemici e porte di ogni stanza visitata, senza cambiare nulla nella tua partita."),
    'releve_case': ('Erfassungsmodus aktivieren (beim nächsten Spielstart)',
                    'Attiva la modalità rilevamento (al prossimo avvio del gioco)'),
    'etape1': (
        "1.  Aktualisiere die DLL und entferne den installierten Seed (Seite Start), setze dann oben den Haken. Gegenstände, Gegner und Türen werden gleichzeitig erfasst.",
        "1.  Aggiorna la DLL e rimuovi il seed installato (pagina Home), poi spunta la casella qui sopra. Oggetti, nemici e porte vengono rilevati insieme."),
    'releve_prevention': ('⚠  Im Erfassungsmodus sind die am Boden sichtbaren Gegenstände und ihre Vorschau deaktiviert. Um mit einem Seed zu spielen, entferne diesen Haken und starte das Spiel neu. Zum Erfassen entferne zuerst den installierten Seed.',
                          '⚠  Con la modalità rilevamento attiva, gli oggetti visibili a terra e la loro anteprima sono disattivati. Per giocare con un seed, togli questa spunta e riavvia il gioco. Per rilevare, rimuovi prima il seed installato.'),
    'alerte_releve_titre': ('Erfassungsmodus ist aktiv',
                            'Modalità rilevamento attiva'),
    'alerte_releve': ('Die am Boden sichtbaren Gegenstände (und ihre Vorschau vor dem Aufheben) sind deaktiviert, weil der Erfassungsmodus aktiv ist. Gegenstände werden erst beim Aufheben ersetzt.\n\nDeaktiviere den Erfassungsmodus, um sie zu sehen, und starte dann das Spiel neu.',
                      'Gli oggetti visibili a terra (e la loro anteprima prima di raccoglierli) sono disattivati perché la modalità rilevamento è attiva. Gli oggetti verranno sostituiti solo quando li raccogli.\n\nDisattiva la modalità rilevamento per vederli, poi riavvia il gioco.'),
    'alerte_releve_desactiver': ('Erfassungsmodus deaktivieren',
                                 'Disattiva la modalità rilevamento'),
    'alerte_releve_garder': ('Erfassungsmodus behalten',
                             'Mantieni la modalità rilevamento'),
    'alerte_releve_fait': ('Erfassungsmodus deaktiviert: Starte das Spiel neu, um die Gegenstände am Boden zu sehen.',
                           'Modalità rilevamento disattivata: riavvia il gioco per vedere gli oggetti a terra.'),
    'etape2': (
        "2.  Starte ein NEUES Spiel: In einem laufenden Spiel würden aufgehobene Gegenstände und getötete Gegner fehlen.",
        "2.  Inizia una NUOVA partita: in una già iniziata mancherebbero gli oggetti raccolti e i nemici uccisi."),
    'etape3': (
        "3.  Gehe durch alle Räume. Warte beim Betreten etwa 2 Sekunden, bevor du etwas aufhebst oder schießt, und spiele dann normal.",
        "3.  Passa in tutte le stanze. Entrando, aspetta circa 2 secondi prima di raccogliere o sparare, poi gioca normalmente."),
    'etape4': (
        "4.  Kehre später in bereits gesehene Räume zurück: Die Gegner ändern sich im Lauf der Geschichte (zum Beispiel kommen die Hunter nach Pflanze 42).",
        "4.  Torna più tardi nelle stanze già viste: i nemici cambiano nel corso della storia (per esempio, gli Hunter arrivano dopo la Pianta 42)."),
    'etape5': (
        "5.  Schicke das Spielprotokoll (Knöpfe unten) und gib Charakter und Schwierigkeit an.",
        "5.  Invia il registro del gioco (pulsanti qui sotto), indicando personaggio e difficoltà."),
    'releve_saccade': ('Kleines Ruckeln (~0,3 s) beim Betreten eines Raums: Haken entfernen, um normal zu spielen.',
                       'Piccolo scatto (~0,3 s) entrando in una stanza: togli la spunta per giocare normalmente.'),
    'journal_du_jeu': ('Protokoll öffnen',
                       'Apri il registro'),
    'signaler_github': ('Auf GitHub melden / senden',
                        'Segnala / invia su GitHub'),
    'visitees': (' · +{n} besucht',
                 ' · +{n} visitate'),
    'bonus_identifiees': ('{a}/{b} identifiziert',
                          '{a}/{b} identificate'),
    'liste_a_completer': ('Liste noch unvollständig',
                          'elenco da completare'),
    'note_avancement': ('In einem neuen Spiel erfasste Räume, von {total}. Rot: vollständig · hellrot: in einem bereits laufenden Spiel besucht. Daten aus Version {version}: Deine Erfassungen erscheinen in der nächsten Version.',
                        'Stanze rilevate in una nuova partita, su {total}. Rosso: completa · rosso chiaro: visitata in una partita già iniziata. Dati della versione {version}: i tuoi rilevamenti compariranno nella prossima versione.'),
    'avancement_indispo': ('Fortschritt nicht verfügbar: {e}',
                           'Avanzamento non disponibile: {e}'),
    'choisir_dossier': ('Spielordner (der mit bhd.exe)',
                        'Cartella del gioco (quella che contiene bhd.exe)'),
    'err_ini': ('randomizer.ini kann nicht geändert werden:\n{e}',
                'Impossibile modificare randomizer.ini:\n{e}'),
    'releve_active': ('Erfassungsmodus aktiviert (beim nächsten Spielstart). In jedem neuen Raum werden die vorhandenen Gegenstände ins Spielprotokoll geschrieben (Zeilen „Releve auto“).',
                      'Modalità rilevamento attivata (al prossimo avvio del gioco). In ogni nuova stanza, gli oggetti presenti vengono scritti nel registro del gioco (righe «Releve auto»).'),
    'releve_dll_absente': ('\nAchtung: Die DLL ist nicht installiert, klicke auf „DLL installieren“.',
                           '\nAttenzione: la DLL non è installata, clicca su «Installa la DLL».'),
    'releve_desactive': ('Erfassungsmodus deaktiviert (beim nächsten Spielstart).',
                         'Modalità rilevamento disattivata (al prossimo avvio del gioco).'),
    'dll_supprimee': ('Randomizer-DLL entfernt: {chemin}',
                      'DLL del randomizer rimossa: {chemin}'),
    'seed_supprimee': ('Installierter Seed entfernt: {chemin}',
                       'Seed installato rimosso: {chemin}'),
    'err_supprimer': ('{nom} kann nicht gelöscht werden:\n{e}\n\nLäuft das Spiel noch? Schließe es und versuche es erneut.',
                      'Impossibile eliminare {nom}:\n{e}\n\nIl gioco è ancora aperto? Chiudilo e riprova.'),
    'pas_notre_dll': ('Diese xinput1_4.dll gehört nicht zum Randomizer: Sie wurde nicht gelöscht.',
                      'Questa xinput1_4.dll non è quella del randomizer: non è stata eliminata.'),
    'confirmer_desinstaller': ('Die Randomizer-DLL deinstallieren?\n\nBeim nächsten Start ist das Spiel wieder das Original. Der installierte Seed bleibt erhalten (ohne die DLL bewirkt er nichts).',
                               'Disinstallare la DLL del randomizer?\n\nAl prossimo avvio il gioco tornerà quello originale. Il seed installato viene conservato (senza la DLL non fa nulla).'),
    'sans_randomizer': ('Das Spiel startet ohne den Randomizer. Zum Zurückholen: „DLL installieren“.',
                        'Il gioco si avvierà senza il randomizer. Per riaverlo: «Installa la DLL».'),
    'confirmer_supprimer_seed': ('Den installierten Seed ({graine}{armes}) entfernen?\n\nSeine Dateien bleiben im Seed-Ordner. Ohne Seed lässt die DLL das Spiel unverändert.',
                                 "Rimuovere il seed installato ({graine}{armes})?\n\nI suoi file restano nella cartella dei seed. Senza seed, la DLL lascia il gioco com'è."),
    'avec_armes': (' mit Waffen',
                   ' con armi'),
    'version_confirmer': ('Deine bhd.exe-Version ist nicht die unterstützte.\n\nDie DLL bleibt inaktiv (das Spiel wird nicht verändert). Trotzdem installieren?',
                          'La tua versione di bhd.exe non è quella supportata.\n\nLa DLL resterà inattiva (il gioco non verrà modificato). Installarla comunque?'),
    'dll_installee': ('DLL installiert: {chemin}\nZum Deinstallieren: diese Datei löschen.',
                      'DLL installata: {chemin}\nPer disinstallarla: elimina questo file.'),
    'err_copier_dll': ('Die DLL kann nicht kopiert werden:\n{e}\n\nLäuft das Spiel noch?',
                       'Impossibile copiare la DLL:\n{e}\n\nIl gioco è ancora aperto?'),
    'pas_de_journal': ('Noch kein Protokoll: Es wird beim ersten Spielstart mit installierter DLL erstellt.',
                       'Nessun registro per ora: viene creato al primo avvio del gioco con la DLL installata.'),
    'graine_invalide': ('Der Seed muss eine positive ganze Zahl sein.',
                        'Il seed deve essere un numero intero positivo.'),
    'dossier_introuvable': ('Spielordner nicht gefunden: wähle ihn aus oder entferne den Haken bei der Installation.',
                            "Cartella del gioco non trovata: sceglila, o togli la spunta all'installazione."),
    'gen_resume': ('Seed {graine} — zufällige Waffen: {armes}',
                   'Seed {graine} — armi casuali: {armes}'),
    'gen_oui': ('JA',
                'SÌ'),
    'gen_non': ('nein',
                'no'),
    'gen_compte': ('{n} Gegenstände gemischt, {m} an ihrem Platz gelassen (Schlüssel und Spezialgegenstände{pistolet}).',
                   '{n} oggetti mescolati, {m} lasciati al loro posto (chiavi e oggetti speciali{pistolet}).'),
    'gen_pistolet': (', Pistole',
                     ', pistola'),
    'gen_non_utilises': ('Nicht genutzte Fundorte (feste Werte unvollständig):',
                         'Punti non usati (valori fissi incompleti):'),
    'gen_fichiers': ('\nDateien geschrieben in {dossier}: {a}, {b} und {c}\n',
                     '\nFile scritti in {dossier}: {a}, {b} e {c}\n'),
    'gen_donnees': ('Datendatei nicht gefunden: {fichier}',
                    'File di dati non trovato: {fichier}'),
    'gen_aucun': ('Keine erfassten Fundorte für {personnage} / {difficulte}: nichts zu mischen.',
                  'Nessun punto rilevato per {personnage} / {difficulte}: niente da mescolare.'),
    'gen_install_impossible': ('INSTALLATION NICHT MÖGLICH: Spielordner nicht gefunden (keine bhd.exe).',
                               'INSTALLAZIONE IMPOSSIBILE: cartella del gioco non trovata (nessun bhd.exe).'),
    'gen_installee': ('Seed {graine}{armes} installiert: {chemin}',
                      'Seed {graine}{armes} installato: {chemin}'),
    'gen_armes': (' (Waffen)',
                  ' (armi)'),
    'gen_remplace': ('  (ersetzt Seed {ancienne})',
                     '  (sostituisce il seed {ancienne})'),
    'gen_ini_autre': ('ACHTUNG: randomizer.ini verlangt den Seed „{seed}“, nicht {nom}.',
                      'ATTENZIONE: randomizer.ini chiede il seed «{seed}», non {nom}.'),
    'gen_ini_inactif': ('ACHTUNG: randomizer.ini enthält Actif=0, der Randomizer ist deaktiviert.',
                        'ATTENZIONE: randomizer.ini contiene Actif=0, il randomizer è disattivato.'),
    'gen_dll_absente': ('ACHTUNG: xinput1_4.dll fehlt im Spielordner, der Seed wird nicht angewendet (DLL installieren).',
                        'ATTENZIONE: xinput1_4.dll manca nella cartella del gioco, il seed non verrà applicato (installa la DLL).'),
    'gen_relance': ('Starte das Spiel neu, damit der neue Seed wirkt.',
                    'Riavvia il gioco perché il nuovo seed abbia effetto.'),
    'objet_5': ('Samurai Edge (unendliche Munition)',
                'Samurai Edge (munizioni illimitate)'),
    'objet_14': ('Raketenwerfer (unendliche Munition)',
                 'Lanciarazzi (munizioni illimitate)'),
}
ALLEMAND_ITALIEN.update({
    "couteau_aleatoire": ("Zufälliges Startmesser", "Coltello iniziale casuale"),
    "provisoire": ("vorläufig", "provvisorio"),
    "note_provisoire": (
        "Vorläufiger Schwierigkeitsgrad: Die Gegenstände stammen aus unserer Erfassung in einem anderen "
        "Schwierigkeitsgrad und aus den Daten des früheren Randomizers von Benn Powell. Schlüssel und wichtige "
        "Gegenstände kommen nur an sichere Orte.",
        "Difficoltà provvisoria: gli oggetti vengono dal nostro rilevamento in un'altra difficoltà e dai dati del "
        "precedente randomizer di Benn Powell. Chiavi e oggetti importanti vanno solo in posizioni sicure."),
    "note_difficulte": (
        "Wähle im Spiel denselben Schwierigkeitsgrad und denselben Charakter wie der Seed, sonst wird er nicht "
        "angewendet.",
        "Scegli nel gioco la stessa difficoltà e lo stesso personaggio del seed, altrimenti non viene applicato."),
    "note_couteau_aleatoire": (
        "Das Messer vom Anfang wird durch einen zufälligen Gegenstand ersetzt und landet woanders. Ohne „Garantierte "
        "Startwaffe“ beginnst du das Spiel eventuell ganz ohne Waffe!",
        "Il coltello iniziale viene sostituito da un oggetto a caso e finisce altrove. Senza «Arma garantita "
        "all'inizio» rischi di iniziare la partita senza nessuna arma!"),
    "inventaire_depart": ("Startinventar", "Inventario iniziale"),
    'carte_retirer': ('Gegenstände entfernen', 'Rimuovi oggetti'),
    'note_retirer': ('Angekreuzte Gegenstände gibt es im Spiel nicht mehr: Andere gewöhnliche Gegenstände nehmen ihren Platz ein. Die Startkiste behält ihren Inhalt, außer bei zufälliger Startkiste. Mindestens eine der vier Gruppen muss bleiben.',
        'Gli oggetti selezionati non sono più nel gioco: altri oggetti comuni prendono il loro posto. Il baule iniziale conserva i suoi, salvo con il baule iniziale casuale. Almeno uno dei quattro gruppi deve restare.'),
    'sans_soins': ('Keine Heilmittel',
        'Senza cure'),
    'note_sans_soins': ('Keine Kräuter, Sprays oder Verbandskästen mehr zum Aufheben. Topfkräuter zur direkten Benutzung bleiben.',
        'Niente più erbe, spray o kit da raccogliere. Le erbe in vaso da usare sul posto restano.'),
    'sans_munitions': ('Keine Munition',
        'Senza munizioni'),
    'note_sans_munitions': ('Keine Munition mehr zum Aufheben. Waffen behalten, was beim Fund geladen ist.',
        'Niente più munizioni da raccogliere. Le armi conservano quelle già caricate quando le trovi.'),
    'sans_rubans': ('Keine Farbbänder',
        "Senza nastri inchiostrati"),
    'note_sans_rubans': ('Keine Farbbänder mehr zum Aufheben: Speichern geht nur mit denen aus der Startkiste, falls vorhanden.',
        'Niente più nastri da raccogliere: puoi salvare solo con quelli del baule iniziale, se ce ne sono.'),
    'sans_defense': ('Keine Verteidigungsgegenstände',
        'Senza oggetti di difesa'),
    'note_sans_defense': ('Keine Dolche, Blendgranaten (Chris) oder Batterien (Jill) mehr, um sich von Gegnern zu befreien.',
        'Niente più pugnali, granate accecanti (Chris) o batterie (Jill) per liberarsi da un nemico.'),
    'gen_retires': ('Aus dem Spiel entfernt: {liste}.',
        'Oggetti rimossi dal gioco: {liste}.'),
    'portes_niveau': ('Schwierigkeitsgrad der Türen',
        'Livello di difficoltà delle porte'),
    'niveau_facile': ('Leicht',
        'Facile'),
    'niveau_normal': ('Normal',
        'Normale'),
    'niveau_difficile': ('Schwer',
        'Difficile'),
    'note_niveau_facile': ('Das Spiel ist sehr offen. Von Anfang an erreichst du mindestens 60 der 117 Räume, ohne einen einzigen Schlüssel zu finden. Schlüssel und Rätselgegenstände liegen eher nahe an dem Ort, an dem sie gebraucht werden (im Schnitt etwa 3 Türen), und der Weg ist kürzer: etwa 90 Türen bis zum Ende. Mit zufälligen Schlössern versperren diese nur wenige Räume: Mindestens 75 sind von Anfang an offen.',
        "Il gioco è molto aperto. Fin dall'inizio puoi raggiungere almeno 60 delle 117 stanze senza trovare nessuna chiave. Le chiavi e gli oggetti degli enigmi sono piuttosto vicini a dove servono (circa 3 porte in media), e il percorso è più corto: circa 90 porte fino alla fine. Con le serrature casuali, queste sono messe in modo da bloccare poche stanze: almeno 75 sono aperte fin dall'inizio."),
    'note_niveau_normal': ('Nichts wird angepasst: Türen, Schlösser, Schlüssel und Rätselgegenstände werden völlig zufällig gezogen. Du kannst mit 5 offenen Räumen beginnen oder mit 60, und ein Schlüssel kann direkt neben seiner Tür liegen oder am anderen Ende des Spiels. Im Schnitt etwa 200 Türen bis zum Ende, aber das schwankt stark.',
        "Niente è regolato: porte, serrature, chiavi e oggetti degli enigmi sono estratti del tutto a caso. Puoi iniziare con 5 stanze aperte o con 60, e trovare una chiave accanto alla sua porta o dall'altra parte del gioco. In media circa 200 porte fino alla fine, ma cambia molto da una partita all'altra."),
    'note_niveau_difficile': ('Das Spiel ist sehr geschlossen. Am Anfang sind nur 8 bis 16 Räume offen, und du musst Schlüssel finden, um voranzukommen. Schlüssel und Rätselgegenstände liegen weit von dem Ort entfernt, an dem sie gebraucht werden (im Schnitt etwa 6 Türen), und der Weg ist länger, mit viel Hin und Her: etwa 350 Türen bis zum Ende. Mit zufälligen Schlössern versperren diese wichtige Durchgänge: am Anfang mindestens 50 Räume.',
        "Il gioco è molto chiuso. All'inizio sono aperte solo da 8 a 16 stanze, e bisogna trovare chiavi per avanzare. Chiavi e oggetti degli enigmi sono lontani da dove servono (circa 6 porte in media), e il percorso è più lungo, con molti andirivieni: circa 350 porte fino alla fine. Con le serrature casuali, queste sono messe su passaggi importanti: all'inizio bloccano almeno 50 stanze."),
    'note_portes_niveau': ('Auf allen drei Stufen bleibt das Spiel schaffbar, und du sitzt nie fest. Die Türzahlen gelten für jemanden, der schon weiß, wo alles ist: Beim Suchen werden es deutlich mehr. Die Stufe ändert weder die Gegner noch die Menge an Heilmitteln und Munition. Mit den Chaos-Optionen „Ohne Logik“ oder nur garantiertem Ende bestimmt sie vor allem, wie viele Räume am Anfang offen sind.',
        "A tutti e tre i livelli il gioco si può finire e non resti mai bloccato. Il numero di porte vale per chi sa già dove si trova tutto: cercando, ne attraverserai molte di più. Il livello non cambia né i nemici né la quantità di cure e munizioni. Con le opzioni «Senza logica» o solo finale garantito della scheda Caos, regola soprattutto le stanze aperte all'inizio."),
    'gen_portes_niveau': ('Türen-Stufe: {niveau}.',
        'Livello delle porte: {niveau}.'),
    "gen_portes": ("Zufällige Türen: {n} Türen gemischt.", "Porte casuali: {n} porte mescolate."),
    "gen_depart_piece": ("Startraum: {piece}", "Stanza iniziale: {piece}"),
    "spoiler_porte": ("Tür zu {piece}", "Porta verso {piece}"),
    "gen_inventaire_depart": ("Startinventar: {objets}", "Inventario iniziale: {objets}"),
    "legende_titre": ("Farbe des platzierten Gegenstands:", "Colore dell'oggetto piazzato:"),
    "legende_cle": ("Schlüssel", "Chiavi"),
    "legende_enigme": ("Rätselgegenstände", "Oggetti degli enigmi"),
    "legende_arme": ("Waffen", "Armi"),
    "legende_soin": ("Heilung", "Cure"),
    "legende_munitions": ("Munition", "Munizioni"),
    "legende_ruban": ("Farbbänder", "Nastri inchiostrati"),
    "legende_defense": ("Verteidigungsgegenstände", "Oggetti di difesa"),
    "legende_ennemi": ("Gegner", "Nemici"),
    "legende_meme": ("Am Platz geblieben", "Rimasto al suo posto"),
    "gen_munition": ("({n} Schuss)", "({n} colpo)"),
    "gen_munitions": ("({n} Schuss)", "({n} colpi)"),
    "carte_cles_seules": ("Schlüssel", "Chiavi"),
    "carte_enigmes": ("Rätselgegenstände", "Oggetti degli enigmi"),
    "carte_bouteilles": ("Leere Flaschen (V-JOLT, Jill)", "Bottiglie vuote (V-JOLT, Jill)"),
    "bouteilles_aleatoires": ("Zufällige leere Flaschen (Jill)", "Bottiglie vuote casuali (Jill)"),
    "note_bouteilles_aleatoires": (
        "Die 4 leeren Flaschen für V-JOLT (chemische Waffe gegen Pflanze 42) werden wie normale Gegenstände gemischt: "
        "Sie können für den Kampf zu spät kommen.",
        "Le 4 bottiglie vuote del V-JOLT (arma chimica contro la Pianta 42) vengono mescolate come oggetti normali: "
        "possono arrivare troppo tardi per lo scontro."),
    "bouteilles_avant_plante": ("Leere Flaschen vor Pflanze 42 (Jill)", "Bottiglie vuote prima della Pianta 42 (Jill)"),
    "note_bouteilles_avant_plante": (
        "Die leeren Flaschen werden gemischt, sind aber immer vor dem Betreten des Raums von Pflanze 42 erreichbar: "
        "V-JOLT bleibt für den Kampf möglich.",
        "Le bottiglie vuote vengono mescolate, ma si possono sempre raccogliere prima di entrare nella stanza della "
        "Pianta 42: il V-JOLT resta possibile per lo scontro."),
    "malle_aleatoire": ("Zufällige Kiste am Start", "Baule iniziale casuale"),
    "note_malle_aleatoire": (
        "Die Gegenstände in der Kiste zu Spielbeginn werden mit den anderen gemischt.",
        "Gli oggetti del baule all'inizio vengono mescolati con gli altri."),
    "malle_depart": ("Kiste am Start", "Baule iniziale"),
    "malle_case": ("Platz {n}", "casella {n}"),
})
# --- onglet « Qualité de vie » (07/12/2026) : fr, en, ja, es, pt, ru, zh puis de, it
T.update({
    "onglet_qualite": ("Qualité de vie", "Quality of Life", "快適性", "Calidad de vida", "Qualidade de vida",
                       "Удобство", "便利设置"),
    "carte_qdv_affichage": ("Affichage du jeu", "Game display", "ゲームの表示", "Pantalla del juego", "Ecrã do jogo",
                            "Изображение игры", "游戏显示"),
    "qdv_intro": (
        "Les réglages d'affichage du jeu, réunis ici. Ils sont enregistrés dans le fichier de réglages du jeu et "
        "pris en compte à son prochain lancement.",
        "The game's display settings, gathered here. They are saved in the game's settings file and used the next "
        "time the game starts.",
        "ゲームの表示設定をここにまとめました。ゲームの設定ファイルに保存され、次にゲームを起動したときに反映されます。",
        "Los ajustes de pantalla del juego, reunidos aquí. Se guardan en el archivo de ajustes del juego y se aplican "
        "la próxima vez que se inicie.",
        "As definições de ecrã do jogo, reunidas aqui. São guardadas no ficheiro de definições do "
        "jogo e aplicadas na próxima vez que ele for iniciado.",
        "Настройки изображения игры, собранные здесь. Они сохраняются в файле настроек игры и применяются при "
        "следующем запуске.",
        "游戏的显示设置集中在这里。它们会保存到游戏的设置文件中，并在下次启动游戏时生效。"),
    "qdv_resolution": ("Résolution", "Resolution", "解像度", "Resolución", "Resolução", "Разрешение", "分辨率"),
    "qdv_frequence": ("Fréquence de l'écran", "Refresh rate", "リフレッシュレート", "Frecuencia de la pantalla",
                      "Taxa de atualização", "Частота обновления", "刷新率"),
    "qdv_mode": ("Mode d'affichage", "Display mode", "表示モード", "Modo de pantalla", "Modo de visualização",
                 "Режим экрана", "显示模式"),
    "qdv_plein_ecran": ("Plein écran", "Full screen", "フルスクリーン", "Pantalla completa", "Ecrã inteiro",
                        "Полный экран", "全屏"),
    "qdv_fenetre": ("Fenêtré", "Windowed", "ウィンドウ", "Ventana", "Janela", "В окне", "窗口"),
    "qdv_sans_bordure": ("Fenêtre sans bordure", "Borderless window", "ボーダーレスウィンドウ", "Ventana sin bordes",
                         "Janela sem margens", "Окно без рамки", "无边框窗口"),
    "qdv_images": ("Images par seconde", "Frame rate", "フレームレート", "Fotogramas por segundo",
                   "Fotogramas por segundo", "Частота кадров", "帧率"),
    "qdv_60": ("60 images/s", "60 FPS", "60 FPS", "60 FPS", "60 FPS", "60 к/с", "60 帧"),
    "qdv_30": ("30 images/s", "30 FPS", "30 FPS", "30 FPS", "30 FPS", "30 к/с", "30 帧"),
    "qdv_90": ("90 images/s", "90 FPS", "90 FPS", "90 FPS", "90 FPS", "90 к/с", "90 帧"),
    "qdv_variable": ("120 images/s", "120 FPS", "120 FPS", "120 FPS", "120 FPS", "120 к/с", "120 帧"),
    "qdv_note_images": (
        "90 et 120 images/s : seulement en fenêtre sans bordure ou en mode fenêtré. En plein écran, le jeu reste à 60 "
        "images/s, avec ou sans synchronisation verticale. Avec la synchronisation verticale, il ne dépasse pas la "
        "fréquence de l'écran. 90 convient à l'écran 90 Hz du Steam Deck OLED.",
        "90 and 120 FPS: only in borderless window or windowed mode. In full screen, the game stays at 60 FPS, with or "
        "without vertical sync. With vertical sync, it does not go above the screen's refresh rate. "
        "90 suits the 90 Hz screen of the Steam Deck OLED.",
        "90 / 120 FPS：ボーダーレスウィンドウかウィンドウモードのときだけです。フルスクリーンでは、垂直同期の有無にかかわらず 60 FPS "
        "のままです。垂直同期がオンだと、画面のリフレッシュレートを超えません。90 は Steam Deck OLED の 90 Hz 画面向けです。",
        "90 y 120 FPS: solo en ventana sin bordes o en modo ventana. En pantalla completa, el juego se queda en 60 FPS, con "
        "o sin sincronización vertical. Con la sincronización vertical, no supera la frecuencia de la pantalla. "
        "90 va bien con la pantalla de 90 Hz de la Steam Deck OLED.",
        "90 e 120 FPS: só em janela sem margens ou no modo janela. Em ecrã inteiro, o jogo fica a "
        "60 FPS, com ou sem sincronização vertical. Com a sincronização vertical, não passa da "
        "taxa de atualização do ecrã. 90 combina com o ecrã de 90 Hz da Steam Deck OLED.",
        "90 и 120 к/с: только в окне без рамки или в оконном режиме. В полноэкранном режиме игра остаётся на 60 к/с, с "
        "вертикальной синхронизацией или без неё. С синхронизацией частота не превышает частоту экрана. "
        "90 подходит для экрана 90 Гц Steam Deck OLED.",
        "90 / 120 帧：仅限无边框窗口或窗口模式。全屏时，无论是否开启垂直同步，游戏都保持 60 帧。开启垂直同步时，帧率不会超过"
        "屏幕刷新率。90 适合 Steam Deck OLED 的 90 Hz 屏幕。"),
    "qdv_seulement_plein_ecran": ("plein écran seulement", "full screen only", "フルスクリーンのみ",
                                  "solo pantalla completa", "só ecrã inteiro", "только полный экран", "仅限全屏"),
    "qdv_pas_plein_ecran": ("(pas en plein écran)", "(not in full screen)", "（フルスクリーンでは不可）",
                            "(no en pantalla completa)", "(não em ecrã inteiro)", "(не в полноэкранном режиме)",
                            "（全屏时不可用）"),
    "qdv_alerte_120": (
        "Enregistré. Attention : en plein écran, le jeu reste à 60 images/s. Choisis « Fenêtre sans bordure » pour "
        "avoir 120 tout en gardant l'image sur tout l'écran.",
        "Saved. Note: in full screen, the game stays at 60 FPS. Choose “Borderless window” to get 120 while keeping "
        "the picture on the whole screen.",
        "保存しました。注意：フルスクリーンではゲームは 60 FPS のままです。画面全体に表示したまま 120 にするには、"
        "「ボーダーレスウィンドウ」を選んでください。",
        "Guardado. Atención: en pantalla completa, el juego se queda en 60 FPS. Elige «Ventana sin bordes» para tener "
        "120 manteniendo la imagen en toda la pantalla.",
        "Guardado. Atenção: em ecrã inteiro, o jogo fica em 60 FPS. Escolha “Janela sem margens” "
        "para ter 120 mantendo a imagem no ecrã toda.",
        "Сохранено. Внимание: в полноэкранном режиме игра остаётся на 60 к/с. Выберите «Окно без рамки», чтобы "
        "получить 120 и сохранить картинку на весь экран.",
        "已保存。注意：全屏时游戏保持 60 帧。选择“无边框窗口”，即可在铺满屏幕的同时达到 120 帧。"),
    "qdv_vsync": ("Synchronisation verticale", "Vertical sync", "垂直同期", "Sincronización vertical",
                  "Sincronização vertical", "Вертикальная синхронизация", "垂直同步"),
    "qdv_appliquer": ("Enregistrer", "Save", "保存", "Guardar", "Guardar", "Сохранить", "保存"),
    "qdv_relire": ("Relire", "Reload", "再読み込み", "Volver a leer", "Recarregar", "Перечитать", "重新读取"),
    "qdv_pas_de_config": (
        "Fichier de réglages du jeu introuvable : lance le jeu une fois pour qu'il le crée, puis reviens sur cet "
        "onglet.",
        "Game settings file not found: start the game once so it creates it, then come back to this tab.",
        "ゲームの設定ファイルが見つかりません。一度ゲームを起動して作成させてから、このタブに戻ってください。",
        "No se encuentra el archivo de ajustes del juego: inicia el juego una vez para que lo cree y vuelve a esta "
        "pestaña.",
        "Ficheiro de definições do jogo não encontrado: inicia o jogo uma vez para que ele o crie "
        "e depois volta a este separador.",
        "Файл настроек игры не найден: запустите игру один раз, чтобы она его создала, затем вернитесь на эту "
        "вкладку.",
        "找不到游戏的设置文件：请先启动一次游戏让它生成该文件，然后回到此标签页。"),
    "qdv_pfx_vu": ("Dossier Proton du jeu trouvé, mais sans fichier de réglages : {chemin}",
                   "Game's Proton folder found, but without a settings file: {chemin}",
                   "ゲームの Proton フォルダーは見つかりましたが、設定ファイルがありません：{chemin}",
                   "Carpeta Proton del juego encontrada, pero sin archivo de ajustes: {chemin}",
                   "Pasta Proton do jogo encontrada, mas sem ficheiro de definições: {chemin}",
                   "Папка Proton игры найдена, но файла настроек в ней нет: {chemin}",
                   "已找到游戏的 Proton 文件夹，但其中没有设置文件：{chemin}"),
    "qdv_pas_de_pfx": ("Dossier Proton du jeu (compatdata/304240) introuvable dans les bibliothèques Steam.",
                       "Game's Proton folder (compatdata/304240) not found in the Steam libraries.",
                       "Steam ライブラリにゲームの Proton フォルダー（compatdata/304240）が見つかりません。",
                       "No se encuentra la carpeta Proton del juego (compatdata/304240) en las bibliotecas de Steam.",
                       "Pasta Proton do jogo (compatdata/304240) não encontrada nas bibliotecas do Steam.",
                       "Папка Proton игры (compatdata/304240) не найдена в библиотеках Steam.",
                       "在 Steam 库中找不到游戏的 Proton 文件夹（compatdata/304240）。"),
    "qdv_fichier": ("Fichier : {chemin}", "File: {chemin}", "ファイル：{chemin}", "Archivo: {chemin}",
                    "Ficheiro: {chemin}", "Файл: {chemin}", "文件：{chemin}"),
    "qdv_jeu_lance": (
        "Le jeu est lancé : ferme-le d'abord (il réécrit ses réglages en quittant).",
        "The game is running: close it first (it rewrites its settings when it quits).",
        "ゲームが起動中です。先に終了してください（終了時に設定を書き直すため）。",
        "El juego está abierto: ciérralo primero (reescribe sus ajustes al salir).",
        "O jogo está aberto: fecha-o primeiro (ele volta a gravar as definições ao sair).",
        "Игра запущена: сначала закройте её (при выходе она перезаписывает свои настройки).",
        "游戏正在运行：请先关闭游戏（它在退出时会重写设置）。"),
    "qdv_erreur": ("Impossible d'enregistrer : {erreur}", "Could not save: {erreur}", "保存できません：{erreur}",
                   "No se pudo guardar: {erreur}", "Não foi possível guardar: {erreur}",
                   "Не удалось сохранить: {erreur}", "无法保存：{erreur}"),
    "qdv_enregistre": (
        "Réglages enregistrés : ils s'appliqueront au prochain lancement du jeu.",
        "Settings saved: they will apply the next time the game starts.",
        "設定を保存しました。次にゲームを起動したときに反映されます。",
        "Ajustes guardados: se aplicarán la próxima vez que inicies el juego.",
        "Definições guardadas: serão aplicadas na próxima vez que o jogo for iniciado.",
        "Настройки сохранены: они применятся при следующем запуске игры.",
        "设置已保存：将在下次启动游戏时生效。"),
    "carte_qdv_confort": ("Confort en jeu", "In-game comfort", "ゲーム中の快適性", "Comodidad en el juego",
                          "Conforto no jogo", "Удобство в игре", "游戏内便利功能"),
    "qdv_note_door_skip": (
        "Les portes s'ouvrent sans leur animation. Pris en compte au prochain lancement du jeu. Si tu utilises aussi "
        "le BhdTool avec son propre door skip coché, les portes resteront sans animation même en décochant ici.",
        "Doors open without their animation. Applied the next time the game starts. If you also use BhdTool with its "
        "own door skip ticked, doors will stay without animation even if you untick this.",
        "ドアがアニメーションなしで開きます。次にゲームを起動したときに反映されます。BhdTool も使っていて、そちらのドアスキップが"
        "オンになっている場合は、ここでオフにしてもドアのアニメーションは表示されません。",
        "Las puertas se abren sin su animación. Se aplica la próxima vez que inicies el juego. Si también usas el "
        "BhdTool con su propio door skip marcado, las puertas seguirán sin animación aunque desmarques esto.",
        "As portas abrem sem a animação. Aplicado na próxima vez que o jogo for iniciado. Se "
        "também usas o BhdTool com o door skip dele marcado, as portas continuarão sem animação "
        "mesmo que desmarques aqui.",
        "Двери открываются без анимации. Применяется при следующем запуске игры. Если вы также используете BhdTool "
        "с включённым в нём door skip, двери останутся без анимации, даже если снять отметку здесь.",
        "开门时不再播放动画。下次启动游戏时生效。如果你也在使用 BhdTool 并勾选了它自己的 door skip，"
        "即使在这里取消勾选，开门动画也仍会被跳过。"),
    "qdv_pas_de_jeu": (
        "Dossier du jeu introuvable : indique-le sur la page Accueil.",
        "Game folder not found: set it on the Home page.",
        "ゲームフォルダが見つかりません。「ホーム」ページで指定してください。",
        "No se encuentra la carpeta del juego: indícala en la página Inicio.",
        "Pasta do jogo não encontrada: indica-a na página Início.",
        "Папка игры не найдена: укажите её на странице «Главная».",
        "找不到游戏文件夹：请在“主页”中指定。"),
    "qdv_note_sans_bordure": (
        "Fenêtre sans bordure : le jeu tourne en fenêtré, sans cadre, à la taille de l'écran (alt-tab instantané). "
        "Garde la résolution de ton écran pour une image nette.",
        "Borderless window: the game runs windowed, without a frame, the size of the screen (instant alt-tab). Keep "
        "your screen's resolution for a sharp picture.",
        "ボーダーレスウィンドウ：ゲームは枠のないウィンドウで、画面いっぱいに表示されます（Alt+Tab がすぐに切り替わる）。"
        "画面の解像度のままにすると、くっきり表示されます。",
        "Ventana sin bordes: el juego va en ventana, sin marco, del tamaño de la pantalla (alt-tab instantáneo). "
        "Deja la resolución de tu pantalla para una imagen nítida.",
        "Janela sem margens: o jogo corre em janela, sem moldura, do tamanho do ecrã (alt-tab "
        "instantâneo). Mantém a resolução do teu ecrã para uma imagem nítida.",
        "Окно без рамки: игра идёт в окне без рамки во весь экран (мгновенный Alt+Tab). Оставьте разрешение вашего "
        "экрана для чёткой картинки.",
        "无边框窗口：游戏以无边框窗口运行，铺满整个屏幕（Alt+Tab 即时切换）。保持屏幕分辨率可获得清晰的画面。"),
    "qdv_note_curseur": (
        "Le curseur disparaît après 2 secondes sans bouger la souris au-dessus du jeu, et revient dès qu'elle bouge.",
        "The cursor disappears after 2 seconds without moving the mouse over the game, and comes back as soon as it "
        "moves.",
        "ゲーム上でマウスを 2 秒動かさないとカーソルが消え、動かすとすぐに戻ります。",
        "El cursor desaparece tras 2 segundos sin mover el ratón sobre el juego y vuelve en cuanto se mueve.",
        "O cursor desaparece após 2 segundos sem mexer o rato sobre o jogo e volta assim que ele se move.",
        "Курсор исчезает, если 2 секунды не двигать мышь над игрой, и возвращается, как только она сдвинется.",
        "在游戏上方 2 秒不移动鼠标时指针会消失，一移动就会重新出现。"),
    "qdv_jeu_lance_option": (
        "Le jeu est lancé : ferme-le d'abord pour changer cette option.",
        "The game is running: close it first to change this option.",
        "ゲームが起動中です。このオプションを変更するには、先にゲームを終了してください。",
        "El juego está abierto: ciérralo primero para cambiar esta opción.",
        "O jogo está aberto: fecha-o primeiro para mudares esta opção.",
        "Игра запущена: сначала закройте её, чтобы изменить этот параметр.",
        "游戏正在运行：请先关闭游戏再更改此选项。"),
    "qdv_door_skip": (
        "Passer l'animation des portes (door skip)", "Skip the door animations (door skip)",
        "ドアのアニメーションをスキップ（ドアスキップ）", "Saltar la animación de las puertas (door skip)",
        "Saltar a animação das portas (door skip)", "Пропуск анимации дверей (door skip)", "跳过开门动画（door skip）"),
    "qdv_curseur": ("Cacher le curseur de la souris pendant la partie", "Hide the mouse cursor while playing",
                    "プレイ中はマウスカーソルを隠す", "Ocultar el cursor del ratón durante la partida",
                    "Esconder o cursor do rato durante a partida", "Скрывать курсор мыши во время игры",
                    "游戏时隐藏鼠标指针"),
    "qdv_sans_bordure_detail": (
        "Fenêtre sans bordure, à la taille de l'écran (alt-tab instantané)",
        "Borderless window, the size of the screen (instant alt-tab)",
        "画面サイズのボーダーレスウィンドウ（Alt+Tab がすぐに切り替わる）",
        "Ventana sin bordes, del tamaño de la pantalla (alt-tab instantáneo)",
        "Janela sem margens, do tamanho do ecrã (alt-tab instantâneo)",
        "Окно без рамки во весь экран (мгновенный Alt+Tab)",
        "与屏幕同尺寸的无边框窗口（Alt+Tab 即时切换）"),
    "qdv_plus_de_60": ("Plus de 60 images par seconde", "More than 60 frames per second", "60 FPS を超えるフレームレート",
                       "Más de 60 fotogramas por segundo", "Mais de 60 quadros por segundo",
                       "Больше 60 кадров в секунду", "超过 60 帧"),
    "qdv_note_confort": (
        "Ces options passent par la DLL du randomizer : aucun autre programme à installer.",
        "These options use the randomizer's DLL: nothing else to install.",
        "これらのオプションはランダマイザーの DLL を使います。ほかに何もインストールする必要はありません。",
        "Estas opciones usan la DLL del randomizer: no hay que instalar nada más.",
        "Estas opções usam a DLL do randomizer: não há mais nada para instalar.",
        "Эти функции работают через DLL рандомайзера: больше ничего устанавливать не нужно.",
        "这些选项使用随机器的 DLL：无需安装其他程序。"),
    # --- bas de la fenêtre : lancer le jeu, ajouter l'appli à Steam (07/12/2026)
    "lancer_jeu": ("Lancer le jeu", "Launch the game", "ゲームを起動", "Iniciar el juego", "Iniciar o jogo",
                   "Запустить игру", "启动游戏"),
    "ajouter_steam": ("Ajouter à Steam", "Add to Steam", "Steam に追加", "Añadir a Steam", "Adicionar ao Steam",
                      "Добавить в Steam", "添加到 Steam"),
    "jeu_deja_lance": ("Le jeu est déjà lancé.", "The game is already running.", "ゲームはすでに起動しています。",
                       "El juego ya está abierto.", "O jogo já está aberto.", "Игра уже запущена.", "游戏已经在运行。"),
    "lancer_jeu_erreur": ("Impossible de lancer le jeu par Steam :\n{e}", "Could not launch the game through Steam:\n{e}",
                          "Steam からゲームを起動できません：\n{e}", "No se pudo iniciar el juego con Steam:\n{e}",
                          "Não foi possível iniciar o jogo pelo Steam:\n{e}", "Не удалось запустить игру через Steam:\n{e}",
                          "无法通过 Steam 启动游戏：\n{e}"),
    "steam_ouvert": (
        "Ferme d'abord Steam complètement (menu Steam > Quitter), puis clique de nouveau sur « Ajouter à Steam » : "
        "Steam réécrit la liste de ses jeux en quittant et perdrait l'ajout.",
        "Close Steam completely first (Steam menu > Exit), then click “Add to Steam” again: Steam rewrites its game "
        "list when it quits and would lose the new entry.",
        "先に Steam を完全に終了してから（Steam メニュー > 終了）、もう一度「Steam に追加」をクリックしてください。"
        "Steam は終了時にゲーム一覧を書き直すため、追加が消えてしまいます。",
        "Cierra primero Steam por completo (menú Steam > Salir) y vuelve a hacer clic en «Añadir a Steam»: Steam "
        "reescribe su lista de juegos al salir y perdería lo añadido.",
        "Fecha primeiro o Steam por completo (menu Steam > Sair) e clica de novo em “Adicionar ao "
        "Steam”: o Steam volta a gravar a lista de jogos ao sair e perderia o que foi adicionado.",
        "Сначала полностью закройте Steam (меню Steam > Выход), затем снова нажмите «Добавить в Steam»: при выходе "
        "Steam перезаписывает список игр и потерял бы добавленное.",
        "请先完全退出 Steam（Steam 菜单 > 退出），然后再次点击“添加到 Steam”：Steam 退出时会重写游戏列表，"
        "否则添加的内容会丢失。"),
    "steam_introuvable": ("Steam introuvable sur cet ordinateur.", "Steam was not found on this computer.",
                          "このコンピューターで Steam が見つかりません。", "No se encuentra Steam en este ordenador.",
                          "O Steam não foi encontrado neste computador.", "Steam не найден на этом компьютере.",
                          "在这台电脑上找不到 Steam。"),
    "steam_version_linux": (
        "Sous Linux et sur Steam Deck, utilise la version Linux du randomizer pour l'ajouter à Steam.",
        "On Linux and Steam Deck, use the Linux version of the randomizer to add it to Steam.",
        "Linux と Steam Deck では、Linux 版のランダマイザーを使って Steam に追加してください。",
        "En Linux y Steam Deck, usa la versión Linux del randomizer para añadirlo a Steam.",
        "No Linux e na Steam Deck, usa a versão Linux do randomizer para o adicionares ao Steam.",
        "В Linux и на Steam Deck используйте Linux-версию рандомайзера, чтобы добавить его в Steam.",
        "在 Linux 和 Steam Deck 上，请使用随机器的 Linux 版本将其添加到 Steam。"),
    "steam_erreur": ("Impossible d'ajouter le randomizer à Steam :\n{e}", "Could not add the randomizer to Steam:\n{e}",
                     "ランダマイザーを Steam に追加できません：\n{e}", "No se pudo añadir el randomizer a Steam:\n{e}",
                     "Não foi possível adicionar o randomizer ao Steam:\n{e}",
                     "Не удалось добавить рандомайзер в Steam:\n{e}", "无法将随机器添加到 Steam：\n{e}"),
    "steam_ajoute": (
        "Le randomizer est ajouté à Steam, avec ses images. Relance Steam : il apparaît dans ta bibliothèque "
        "(sur Steam Deck, dans « Hors Steam » en mode Jeu)."
        " Sur Steam Deck, la manette pilote l'appli (gâchettes : onglets, croix : choix, A : valider), le pad droit sert de souris et le pad gauche fait défiler.",
        "The randomizer has been added to Steam, with its artwork. Restart Steam: it shows up in your library "
        "(on Steam Deck, under “Non-Steam” in Game Mode)."
        " On Steam Deck, the controller drives the app (triggers: tabs, D-pad: choices, A: confirm), the right trackpad is a mouse and the left trackpad scrolls.",
        "ランダマイザーを画像付きで Steam に追加しました。Steam を再起動すると、ライブラリに表示されます"
        "（Steam Deck ではゲームモードの「Steam 以外」）。"
        "Steam Deck ではコントローラーでアプリを操作できます（トリガー：タブ、十字キー：選択、A：決定）。右トラックパッドはマウス、左トラックパッドはスクロールです。",
        "El randomizer se ha añadido a Steam, con sus imágenes. Reinicia Steam: aparece en tu biblioteca (en Steam "
        "Deck, en «No de Steam» en el modo Juego)."
        " En Steam Deck, el mando maneja la app (gatillos: pestañas, cruceta: opciones, A: confirmar), el trackpad derecho es el ratón y el izquierdo desplaza.",
        "O randomizer foi adicionado ao Steam, com as imagens. Reinicia o Steam: ele aparece na "
        "tua biblioteca (na Steam Deck, em “Não Steam” no modo Jogo). Na Steam Deck, o comando "
        "controla a aplicação (gatilhos: separadores, botões direcionais: opções, A: confirmar), o "
        "trackpad direito é o rato e o esquerdo desloca a página.",
        "Рандомайзер добавлен в Steam вместе с изображениями. Перезапустите Steam: он появится в библиотеке (на "
        "Steam Deck — в разделе «Не из Steam» в игровом режиме)."
        " На Steam Deck приложением можно управлять контроллером (курки — вкладки, крестовина — выбор, A — подтвердить), правый трекпад работает как мышь, левый — прокрутка.",
        "随机器已连同图片添加到 Steam。重新启动 Steam 后，它会出现在你的库中（Steam Deck 游戏模式下位于“非 Steam”）。"
        "在 Steam Deck 上可用手柄操作本程序（扳机键：切换标签，方向键：选择，A：确认），右触控板为鼠标，左触控板用于滚动。"),
})
ALLEMAND_ITALIEN.update({
    "onglet_qualite": ("Komfort", "Qualità della vita"),
    "carte_qdv_affichage": ("Spielanzeige", "Schermo del gioco"),
    "qdv_intro": (
        "Die Anzeigeeinstellungen des Spiels, hier gesammelt. Sie werden in der Einstellungsdatei des Spiels "
        "gespeichert und beim nächsten Spielstart übernommen.",
        "Le impostazioni dello schermo del gioco, riunite qui. Vengono salvate nel file di impostazioni del gioco e "
        "applicate al prossimo avvio."),
    "qdv_resolution": ("Auflösung", "Risoluzione"),
    "qdv_frequence": ("Bildwiederholrate", "Frequenza dello schermo"),
    "qdv_mode": ("Anzeigemodus", "Modalità schermo"),
    "qdv_plein_ecran": ("Vollbild", "Schermo intero"),
    "qdv_fenetre": ("Fenster", "Finestra"),
    "qdv_sans_bordure": ("Randloses Fenster", "Finestra senza bordi"),
    "qdv_images": ("Bilder pro Sekunde", "Fotogrammi al secondo"),
    "qdv_60": ("60 FPS", "60 FPS"),
    "qdv_30": ("30 FPS", "30 FPS"),
    "qdv_90": ("90 FPS", "90 FPS"),
    "qdv_variable": ("120 FPS", "120 FPS"),
    "qdv_note_images": (
        "90 und 120 FPS: nur im randlosen Fenster oder im Fenstermodus. Im Vollbild bleibt das Spiel bei 60 FPS, mit oder "
        "ohne vertikale Synchronisation. Mit vertikaler Synchronisation übersteigt es die Bildwiederholrate des "
        "Bildschirms nicht. 90 passt zum 90-Hz-Bildschirm des Steam Deck OLED.",
        "90 e 120 FPS: solo in finestra senza bordi o in modalità finestra. A schermo intero il gioco resta a 60 FPS, con o "
        "senza sincronizzazione verticale. Con la sincronizzazione verticale non supera la frequenza dello schermo. "
        "90 è adatto allo schermo a 90 Hz dello Steam Deck OLED."),
    "qdv_seulement_plein_ecran": ("nur im Vollbild", "solo schermo intero"),
    "qdv_pas_plein_ecran": ("(nicht im Vollbild)", "(non a schermo intero)"),
    "qdv_alerte_120": (
        "Gespeichert. Achtung: Im Vollbild bleibt das Spiel bei 60 FPS. Wähle „Randloses Fenster“, um 120 zu "
        "erhalten und das Bild trotzdem auf dem ganzen Bildschirm zu haben.",
        "Salvato. Attenzione: a schermo intero il gioco resta a 60 FPS. Scegli «Finestra senza bordi» per avere 120 "
        "mantenendo l'immagine su tutto lo schermo."),
    "qdv_vsync": ("Vertikale Synchronisation", "Sincronizzazione verticale"),
    "qdv_appliquer": ("Speichern", "Salva"),
    "qdv_relire": ("Neu laden", "Ricarica"),
    "qdv_pas_de_config": (
        "Einstellungsdatei des Spiels nicht gefunden: Starte das Spiel einmal, damit es sie anlegt, und komm dann "
        "zu diesem Tab zurück.",
        "File di impostazioni del gioco non trovato: avvia il gioco una volta perché lo crei, poi torna su questa "
        "scheda."),
    "qdv_pfx_vu": ("Proton-Ordner des Spiels gefunden, aber ohne Einstellungsdatei: {chemin}",
                   "Cartella Proton del gioco trovata, ma senza file di impostazioni: {chemin}"),
    "qdv_pas_de_pfx": ("Proton-Ordner des Spiels (compatdata/304240) in den Steam-Bibliotheken nicht gefunden.",
                       "Cartella Proton del gioco (compatdata/304240) non trovata nelle librerie di Steam."),
    "qdv_fichier": ("Datei: {chemin}", "File: {chemin}"),
    "qdv_jeu_lance": (
        "Das Spiel läuft: Schließe es zuerst (es schreibt seine Einstellungen beim Beenden neu).",
        "Il gioco è aperto: chiudilo prima (riscrive le impostazioni quando si chiude)."),
    "qdv_erreur": ("Speichern nicht möglich: {erreur}", "Impossibile salvare: {erreur}"),
    "qdv_enregistre": (
        "Einstellungen gespeichert: Sie gelten ab dem nächsten Spielstart.",
        "Impostazioni salvate: verranno applicate al prossimo avvio del gioco."),
    "carte_qdv_confort": ("Komfort im Spiel", "Comodità nel gioco"),
    "qdv_note_door_skip": (
        "Türen öffnen sich ohne Animation. Gilt ab dem nächsten Spielstart. Wenn du auch das BhdTool mit seinem "
        "eigenen Door Skip nutzt, bleiben die Türen ohne Animation, selbst wenn du das hier abwählst.",
        "Le porte si aprono senza animazione. Applicato al prossimo avvio del gioco. Se usi anche il BhdTool con il suo "
        "door skip spuntato, le porte resteranno senza animazione anche togliendo la spunta qui."),
    "qdv_pas_de_jeu": (
        "Spielordner nicht gefunden: Gib ihn auf der Seite Start an.",
        "Cartella del gioco non trovata: indicala nella pagina Home."),
    "qdv_note_sans_bordure": (
        "Randloses Fenster: Das Spiel läuft im Fenster, ohne Rahmen, in Bildschirmgröße (sofortiges Alt-Tab). "
        "Behalte die Auflösung deines Bildschirms für ein scharfes Bild.",
        "Finestra senza bordi: il gioco va in finestra, senza cornice, grande quanto lo schermo (alt-tab istantaneo). "
        "Lascia la risoluzione del tuo schermo per un'immagine nitida."),
    "qdv_note_curseur": (
        "Der Mauszeiger verschwindet, wenn die Maus 2 Sekunden lang nicht über dem Spiel bewegt wird, und kommt "
        "zurück, sobald sie sich bewegt.",
        "Il cursore scompare dopo 2 secondi senza muovere il mouse sopra il gioco e ricompare appena si muove."),
    "qdv_jeu_lance_option": (
        "Das Spiel läuft: Schließe es zuerst, um diese Option zu ändern.",
        "Il gioco è aperto: chiudilo prima per cambiare questa opzione."),
    "qdv_door_skip": ("Türanimationen überspringen (Door Skip)", "Saltare l'animazione delle porte (door skip)"),
    "qdv_curseur": ("Mauszeiger beim Spielen ausblenden", "Nascondere il cursore del mouse durante la partita"),
    "qdv_sans_bordure_detail": (
        "Randloses Fenster in Bildschirmgröße (sofortiges Alt-Tab)",
        "Finestra senza bordi grande quanto lo schermo (alt-tab istantaneo)"),
    "qdv_plus_de_60": ("Mehr als 60 Bilder pro Sekunde", "Più di 60 fotogrammi al secondo"),
    "qdv_note_confort": (
        "Diese Optionen nutzen die DLL des Randomizers: nichts weiter zu installieren.",
        "Queste opzioni usano la DLL del randomizer: nient'altro da installare."),
    "lancer_jeu": ("Spiel starten", "Avvia il gioco"),
    "ajouter_steam": ("Zu Steam hinzufügen", "Aggiungi a Steam"),
    "jeu_deja_lance": ("Das Spiel läuft bereits.", "Il gioco è già aperto."),
    "lancer_jeu_erreur": ("Das Spiel konnte nicht über Steam gestartet werden:\n{e}",
                          "Impossibile avviare il gioco tramite Steam:\n{e}"),
    "steam_ouvert": (
        "Beende Steam zuerst vollständig (Steam-Menü > Beenden) und klicke dann erneut auf „Zu Steam hinzufügen“: "
        "Steam schreibt seine Spieleliste beim Beenden neu und würde den Eintrag verlieren.",
        "Chiudi prima Steam completamente (menu Steam > Esci), poi clicca di nuovo su «Aggiungi a Steam»: Steam "
        "riscrive l'elenco dei giochi quando si chiude e perderebbe l'aggiunta."),
    "steam_introuvable": ("Steam wurde auf diesem Computer nicht gefunden.", "Steam non trovato su questo computer."),
    "steam_version_linux": (
        "Unter Linux und auf dem Steam Deck nutze die Linux-Version des Randomizers, um ihn zu Steam hinzuzufügen.",
        "Su Linux e Steam Deck usa la versione Linux del randomizer per aggiungerlo a Steam."),
    "steam_erreur": ("Der Randomizer konnte nicht zu Steam hinzugefügt werden:\n{e}",
                     "Impossibile aggiungere il randomizer a Steam:\n{e}"),
    "steam_ajoute": (
        "Der Randomizer wurde mit seinen Bildern zu Steam hinzugefügt. Starte Steam neu: Er erscheint in deiner "
        "Bibliothek (auf dem Steam Deck unter „Nicht-Steam“ im Spielmodus)."
        " Auf dem Steam Deck steuert der Controller die App (Trigger: Tabs, Steuerkreuz: Auswahl, A: bestätigen), das rechte Trackpad ist die Maus, das linke scrollt.",
        "Il randomizer è stato aggiunto a Steam, con le sue immagini. Riavvia Steam: compare nella tua libreria (su "
        "Steam Deck, in «Non Steam» nella modalità Gioco)."
        " Su Steam Deck il controller comanda l'app (grilletti: schede, croce: scelte, A: conferma), il trackpad destro fa da mouse e quello sinistro scorre."),
})

# ------------------------------------------------------------ client Archipelago (onglet, 09/12/2026)
T.update({
    "carte_archipelago": ("Archipelago  ·  version de test", "Archipelago  ·  test version",
                          "Archipelago  ·  テスト版", "Archipelago  ·  versión de prueba", "Archipelago  ·  versão de teste",
                          "Archipelago  ·  тестовая версия", "Archipelago  ·  测试版"),
    "ap_intro": (
        "Archipelago est un randomizer multi-jeux : les objets de ta partie peuvent se retrouver dans le jeu "
        "d'autres joueurs (et inversement), chacun sur son propre jeu, en même temps. Version de test : Chris, "
        "difficulté Facile. Celui qui crée la partie Archipelago a besoin du fichier re_hd_remaster.apworld.",
        "Archipelago is a multi-game randomizer: the items of your game can end up in other players' games (and "
        "the other way round), each on their own game, at the same time. Test version: Chris, Easy difficulty. "
        "Whoever creates the Archipelago game needs the re_hd_remaster.apworld file.",
        "Archipelago は複数のゲームをまたぐランダマイザーです。あなたのゲームのアイテムが他のプレイヤーのゲームに"
        "（その逆も）置かれ、各自が自分のゲームを同時に遊びます。テスト版：クリス、難易度イージー。Archipelago の"
        "ゲームを作成する人には re_hd_remaster.apworld ファイルが必要です。",
        "Archipelago es un randomizer multijuego: los objetos de tu partida pueden acabar en los juegos de otros "
        "jugadores (y al revés), cada uno en su propio juego, a la vez. Versión de prueba: Chris, dificultad Fácil. "
        "Quien crea la partida de Archipelago necesita el archivo re_hd_remaster.apworld.",
        "Archipelago é um randomizer multijogos: os itens do seu jogo podem ir parar nos jogos de "
        "outros jogadores (e vice-versa), cada um no próprio jogo, ao mesmo tempo. Versão de "
        "teste: Chris, dificuldade Fácil. Quem cria a partida do Archipelago precisa do ficheiro "
        "re_hd_remaster.apworld.",
        "Archipelago — это рандомайзер для нескольких игр: предметы из вашей игры могут оказаться в играх других "
        "игроков (и наоборот), каждый играет в свою игру одновременно. Тестовая версия: Крис, лёгкая сложность. "
        "Тому, кто создаёт игру Archipelago, нужен файл re_hd_remaster.apworld.",
        "Archipelago 是一个跨游戏的随机器：你游戏中的物品可能出现在其他玩家的游戏里（反之亦然），大家同时玩各自的游戏。"
        "测试版：克里斯，简单难度。创建 Archipelago 游戏的人需要 re_hd_remaster.apworld 文件。"),
    "carte_ap_journal": ("Journal", "Log", "ログ", "Registro", "Registo", "Журнал", "日志"),
    "ap_note_seed": (
        "Se connecter installe la seed Archipelago dans le jeu, à la place de la seed actuelle (seulement jeu "
        "fermé). Ensuite : lance le jeu et commence une nouvelle partie Facile avec Chris. Garde l'application "
        "ouverte pendant que tu joues.",
        "Connecting installs the Archipelago seed in the game, replacing the current seed (only while the game is "
        "closed). Then start the game and begin a new Easy game with Chris. Keep the app open while you play.",
        "接続すると、Archipelago のシードが現在のシードの代わりにゲームへインストールされます（ゲームを閉じている"
        "ときのみ）。その後ゲームを起動し、クリスでイージーの新しいゲームを始めてください。プレイ中はアプリを開いた"
        "ままにしてください。",
        "Al conectarte se instala la semilla de Archipelago en el juego, en lugar de la semilla actual (solo con el "
        "juego cerrado). Después, inicia el juego y empieza una partida nueva en Fácil con Chris. Deja la aplicación "
        "abierta mientras juegas.",
        "Ao ligar, a semente do Archipelago é instalada no jogo, no lugar da semente atual (só com "
        "o jogo fechado). Depois, inicie o jogo e comece uma nova partida no Fácil com o Chris. "
        "Deixe a aplicação aberto enquanto joga.",
        "При подключении сид Archipelago устанавливается в игру вместо текущего (только когда игра закрыта). "
        "Затем запустите игру и начните новую игру на лёгкой сложности за Криса. Не закрывайте приложение во "
        "время игры.",
        "连接后，Archipelago 种子会替换当前种子安装到游戏中（仅在游戏关闭时）。然后启动游戏，用克里斯开始一局简单难度的"
        "新游戏。游玩时请保持本程序打开。"),
    "ap_deconnecter": ("Se déconnecter", "Disconnect", "切断", "Desconectar", "Desligar", "Отключиться", "断开"),
    "ap_etat_deconnecte": ("Non connecté", "Not connected", "未接続", "No conectado", "Não ligado",
                           "Не подключено", "未连接"),
    "ap_etat_connexion": ("Connexion…", "Connecting…", "接続中…", "Conectando…", "A ligar…", "Подключение…",
                          "正在连接…"),
    "ap_etat_connecte": ("Connecté", "Connected", "接続済み", "Conectado", "Ligado", "Подключено", "已连接"),
    "ap_connexion": ("Connexion à {url}…", "Connecting to {url}…", "{url} に接続中…", "Conectando a {url}…",
                     "A ligar a {url}…", "Подключение к {url}…", "正在连接 {url}…"),
    "ap_connecte": ("Connecté en tant que {nom} ({n} joueurs dans la partie).",
                    "Connected as {nom} ({n} players in the game).", "{nom} として接続しました（参加者 {n} 人）。",
                    "Conectado como {nom} ({n} jugadores en la partida).",
                    "Ligado como {nom} ({n} jogadores na partida).", "Подключено как {nom} (игроков: {n}).",
                    "已以 {nom} 身份连接（本局 {n} 名玩家）。"),
    "ap_arme_depart": ("Arme de départ : {arme}", "Starting weapon: {arme}", "初期武器：{arme}",
                       "Arma inicial: {arme}", "Arma inicial: {arme}", "Стартовое оружие: {arme}", "初始武器：{arme}"),
    "ap_refuse": ("Connexion refusée par le serveur : {erreurs}", "Connection refused by the server: {erreurs}",
                  "サーバーが接続を拒否しました：{erreurs}", "El servidor rechazó la conexión: {erreurs}",
                  "O servidor recusou a ligação: {erreurs}", "Сервер отклонил подключение: {erreurs}",
                  "服务器拒绝连接：{erreurs}"),
    "ap_deconnecte": ("Connexion perdue : {raison}", "Connection lost: {raison}", "接続が切れました：{raison}",
                      "Conexión perdida: {raison}", "Ligação perdida: {raison}", "Соединение потеряно: {raison}",
                      "连接中断：{raison}"),
    "ap_reconnexion": ("Nouvel essai dans {s} s…", "Retrying in {s} s…", "{s} 秒後に再試行…",
                       "Nuevo intento en {s} s…", "Nova tentativa em {s} s…", "Повтор через {s} с…",
                       "{s} 秒后重试…"),
    "ap_deconnexion_demandee": ("Déconnecté.", "Disconnected.", "切断しました。", "Desconectado.", "Desligado.",
                                "Отключено.", "已断开。"),
    "ap_champs_vides": ("Indique le serveur et le nom du joueur.", "Enter the server and the player name.",
                        "サーバーとプレイヤー名を入力してください。", "Indica el servidor y el nombre del jugador.",
                        "Indica o servidor e o nome do jogador.", "Укажите сервер и имя игрока.",
                        "请填写服务器和玩家名称。"),
    "ap_jeu_introuvable": ("Dossier du jeu introuvable : choisis-le sur la page Accueil.",
                           "Game folder not found: choose it on the Home page.",
                           "ゲームのフォルダーが見つかりません：「ホーム」ページで選んでください。",
                           "No se encuentra la carpeta del juego: elígela en la página Inicio.",
                           "Pasta do jogo não encontrada: escolhe-a na página Início.",
                           "Папка игры не найдена: выберите её на странице «Главная».",
                           "找不到游戏文件夹：请在「主页」中选择。"),
    "ap_donnees_absentes": ("Fichier archipelago_donnees.json introuvable : réinstalle l'application.",
                            "File archipelago_donnees.json not found: reinstall the app.",
                            "archipelago_donnees.json が見つかりません：アプリを再インストールしてください。",
                            "No se encuentra archipelago_donnees.json: reinstala la aplicación.",
                            "Ficheiro archipelago_donnees.json não encontrado: reinstala a aplicação.",
                            "Файл archipelago_donnees.json не найден: переустановите приложение.",
                            "找不到 archipelago_donnees.json：请重新安装本程序。"),
    "ap_seed_installee": (
        "Seed Archipelago installée (graine {graine}, {n} lieux). Lance le jeu et commence une nouvelle partie "
        "Facile avec Chris.",
        "Archipelago seed installed (seed {graine}, {n} locations). Start the game and begin a new Easy game with "
        "Chris.",
        "Archipelago のシードをインストールしました（シード {graine}、{n} か所）。ゲームを起動し、クリスでイージーの"
        "新しいゲームを始めてください。",
        "Semilla de Archipelago instalada (semilla {graine}, {n} lugares). Inicia el juego y empieza una partida "
        "nueva en Fácil con Chris.",
        "Seed do Archipelago instalada (semente {graine}, {n} locais). Inicia o jogo e começa uma "
        "nova partida com a personagem e a dificuldade escolhidas.",
        "Сид Archipelago установлен (сид {graine}, мест: {n}). Запустите игру и начните новую игру на лёгкой "
        "сложности за Криса.",
        "已安装 Archipelago 种子（种子 {graine}，{n} 个位置）。启动游戏，用克里斯开始一局简单难度的新游戏。"),
    "ap_seed_deja": ("Seed Archipelago déjà en place (graine {graine}) : tu peux reprendre ta partie.",
                     "Archipelago seed already in place (seed {graine}): you can resume your game.",
                     "Archipelago のシードはインストール済みです（シード {graine}）：ゲームを再開できます。",
                     "La semilla de Archipelago ya está instalada (semilla {graine}): puedes continuar tu partida.",
                     "A seed do Archipelago já está instalada (semente {graine}): podes continuar a tua partida.",
                     "Сид Archipelago уже установлен (сид {graine}): можно продолжить игру.",
                     "Archipelago 种子已安装（种子 {graine}）：可以继续你的游戏。"),
    "ap_seed_attente": (
        "Le jeu est lancé avec une autre seed : ferme-le, la seed Archipelago s'installera toute seule.",
        "The game is running with another seed: close it, the Archipelago seed will install itself.",
        "ゲームが別のシードで起動中です：ゲームを閉じると Archipelago のシードが自動でインストールされます。",
        "El juego está abierto con otra semilla: ciérralo y la semilla de Archipelago se instalará sola.",
        "O jogo está aberto com outra seed: fecha-o e a seed do Archipelago será instalada sozinha.",
        "Игра запущена с другим сидом: закройте её, и сид Archipelago установится сам.",
        "游戏正以另一个种子运行：关闭游戏后，Archipelago 种子会自动安装。"),
    "ap_seed_erreur": ("Impossible d'installer la seed Archipelago : {e}", "Could not install the Archipelago seed: {e}",
                       "Archipelago のシードをインストールできません：{e}",
                       "No se pudo instalar la semilla de Archipelago: {e}",
                       "Não foi possível instalar a seed do Archipelago: {e}",
                       "Не удалось установить сид Archipelago: {e}", "无法安装 Archipelago 种子：{e}"),
    "ap_recu": ("Reçu : {objet} (de {qui})", "Received: {objet} (from {qui})", "受け取り：{objet}（{qui} から）",
                "Recibido: {objet} (de {qui})", "Recebido: {objet} (de {qui})", "Получено: {objet} (от {qui})",
                "收到：{objet}（来自 {qui}）"),
    "ap_envoye": ("Envoyé : {objet} à {qui} ({lieu})", "Sent: {objet} to {qui} ({lieu})",
                  "送信：{objet} を {qui} へ（{lieu}）", "Enviado: {objet} a {qui} ({lieu})",
                  "Enviado: {objet} para {qui} ({lieu})", "Отправлено: {objet} для {qui} ({lieu})",
                  "已发送：{objet} 给 {qui}（{lieu}）"),
    "ap_trouve": ("Trouvé : {objet} ({lieu})", "Found: {objet} ({lieu})", "発見：{objet}（{lieu}）",
                  "Encontrado: {objet} ({lieu})", "Encontrado: {objet} ({lieu})", "Найдено: {objet} ({lieu})",
                  "找到：{objet}（{lieu}）"),
    "ap_jeu_connecte": ("{nom} : connecté au serveur", "{nom}: connected to the server", "{nom}：サーバーに接続しました",
                        "{nom}: conectado al servidor", "{nom}: ligado ao servidor", "{nom}: подключено к серверу",
                        "{nom}：已连接服务器"),
    "ap_jeu_recu": ("{qui} t'envoie {objet}", "{qui} sent you {objet}", "{qui} から {objet} が届いた",
                    "{qui} te envía {objet}", "{qui} enviou-te {objet}", "{qui} отправляет тебе {objet}",
                    "{qui} 发给你 {objet}"),
    "ap_jeu_envoye": ("Tu as envoyé {objet} à {qui} ({lieu})", "You sent {objet} to {qui} ({lieu})",
                      "{objet} を {qui} に送った（{lieu}）", "Enviaste {objet} a {qui} ({lieu})",
                      "Enviaste {objet} para {qui} ({lieu})", "Ты отправил {objet} для {qui} ({lieu})",
                      "你把 {objet} 发给了 {qui}（{lieu}）"),
    "ap_jeu_trouve": ("Tu as trouvé ton {objet} ({lieu})", "You found your {objet} ({lieu})",
                      "自分の {objet} を見つけた（{lieu}）", "Encontraste tu {objet} ({lieu})",
                      "Encontraste o teu {objet} ({lieu})", "Ты нашёл свой предмет: {objet} ({lieu})",
                      "你找到了自己的 {objet}（{lieu}）"),
    # arrivées / départs des joueurs (16/12/2026, idée de Jojo)
    "ap_jeu_rejoint": ("{qui} a rejoint la partie ({jeu})", "{qui} joined the game ({jeu})",
                       "{qui} がゲームに参加しました（{jeu}）", "{qui} se unió a la partida ({jeu})",
                       "{qui} entrou na partida ({jeu})", "{qui} присоединяется к игре ({jeu})",
                       "{qui} 加入了游戏（{jeu}）"),
    "ap_jeu_quitte": ("{qui} a quitté la partie", "{qui} left the game", "{qui} がゲームから退出しました",
                      "{qui} salió de la partida", "{qui} saiu da partida", "{qui} покидает игру",
                      "{qui} 离开了游戏"),
})

ALLEMAND_ITALIEN.update({
    "carte_archipelago": ("Archipelago  ·  Testversion", "Archipelago  ·  versione di prova"),
    "ap_intro": (
        "Archipelago ist ein Multi-Game-Randomizer: Die Gegenstände deines Spiels können in den Spielen anderer "
        "Spieler landen (und umgekehrt), jeder in seinem eigenen Spiel, gleichzeitig. Testversion: Chris, "
        "Schwierigkeit Leicht. Wer das Archipelago-Spiel erstellt, braucht die Datei re_hd_remaster.apworld.",
        "Archipelago è un randomizer multigioco: gli oggetti della tua partita possono finire nei giochi di altri "
        "giocatori (e viceversa), ognuno nel proprio gioco, nello stesso momento. Versione di prova: Chris, "
        "difficoltà Facile. Chi crea la partita Archipelago ha bisogno del file re_hd_remaster.apworld."),
    "carte_ap_journal": ("Protokoll", "Registro"),
    "ap_note_seed": (
        "Beim Verbinden wird der Archipelago-Seed anstelle des aktuellen Seeds ins Spiel installiert (nur bei "
        "geschlossenem Spiel). Starte danach das Spiel und beginne ein neues Spiel auf Leicht mit Chris. Lass die "
        "App beim Spielen geöffnet.",
        "Collegandoti, il seed di Archipelago viene installato nel gioco al posto del seed attuale (solo a gioco "
        "chiuso). Poi avvia il gioco e inizia una nuova partita a Facile con Chris. Tieni l'app aperta mentre giochi."),
    "ap_deconnecter": ("Trennen", "Disconnetti"),
    "ap_etat_deconnecte": ("Nicht verbunden", "Non connesso"),
    "ap_etat_connexion": ("Verbinde…", "Connessione…"),
    "ap_etat_connecte": ("Verbunden", "Connesso"),
    "ap_connexion": ("Verbinde mit {url}…", "Connessione a {url}…"),
    "ap_connecte": ("Verbunden als {nom} ({n} Spieler im Spiel).", "Connesso come {nom} ({n} giocatori nella partita)."),
    "ap_arme_depart": ("Startwaffe: {arme}", "Arma iniziale: {arme}"),
    "ap_refuse": ("Verbindung vom Server abgelehnt: {erreurs}", "Connessione rifiutata dal server: {erreurs}"),
    "ap_deconnecte": ("Verbindung verloren: {raison}", "Connessione persa: {raison}"),
    "ap_reconnexion": ("Neuer Versuch in {s} s…", "Nuovo tentativo tra {s} s…"),
    "ap_deconnexion_demandee": ("Getrennt.", "Disconnesso."),
    "ap_champs_vides": ("Gib den Server und den Spielernamen an.", "Indica il server e il nome del giocatore."),
    "ap_jeu_introuvable": ("Spielordner nicht gefunden: Wähle ihn auf der Seite Start.",
                           "Cartella del gioco non trovata: sceglila nella pagina Home."),
    "ap_donnees_absentes": ("Datei archipelago_donnees.json nicht gefunden: Installiere die App neu.",
                            "File archipelago_donnees.json non trovato: reinstalla l'app."),
    "ap_seed_installee": (
        "Archipelago-Seed installiert (Seed {graine}, {n} Orte). Starte das Spiel und beginne ein neues Spiel auf "
        "Leicht mit Chris.",
        "Seed di Archipelago installato (seed {graine}, {n} luoghi). Avvia il gioco e inizia una nuova partita a "
        "Facile con Chris."),
    "ap_seed_deja": ("Archipelago-Seed bereits installiert (Seed {graine}): Du kannst dein Spiel fortsetzen.",
                     "Seed di Archipelago già installato (seed {graine}): puoi riprendere la partita."),
    "ap_seed_attente": (
        "Das Spiel läuft mit einem anderen Seed: Schließe es, der Archipelago-Seed installiert sich dann selbst.",
        "Il gioco è aperto con un altro seed: chiudilo, il seed di Archipelago si installerà da solo."),
    "ap_seed_erreur": ("Archipelago-Seed konnte nicht installiert werden: {e}",
                       "Impossibile installare il seed di Archipelago: {e}"),
    "ap_recu": ("Erhalten: {objet} (von {qui})", "Ricevuto: {objet} (da {qui})"),
    "ap_envoye": ("Gesendet: {objet} an {qui} ({lieu})", "Inviato: {objet} a {qui} ({lieu})"),
    "ap_trouve": ("Gefunden: {objet} ({lieu})", "Trovato: {objet} ({lieu})"),
    "ap_jeu_connecte": ("{nom}: mit dem Server verbunden", "{nom}: connesso al server"),
    "ap_jeu_recu": ("{qui} schickt dir {objet}", "{qui} ti invia {objet}"),
    "ap_jeu_envoye": ("Du hast {objet} an {qui} geschickt ({lieu})", "Hai inviato {objet} a {qui} ({lieu})"),
    "ap_jeu_trouve": ("Du hast dein {objet} gefunden ({lieu})", "Hai trovato il tuo {objet} ({lieu})"),
    "ap_jeu_rejoint": ("{qui} ist dem Spiel beigetreten ({jeu})", "{qui} è entrato nella partita ({jeu})"),
    "ap_jeu_quitte": ("{qui} hat das Spiel verlassen", "{qui} ha lasciato la partita"),
})

# ------------------------------------------------------------ Archipelago : activation, malle, .yaml (09/12/2026)
T.update({
    "ap_activer": ("Activer", "Enable", "有効にする", "Activar", "Ativar", "Включить", "启用"),
    "ap_desactiver": ("Désactiver", "Disable", "無効にする", "Desactivar", "Desativar", "Отключить", "停用"),
    "ap_etat_active": ("Activé : le client démarre avec le jeu", "Enabled: the client starts with the game",
                       "有効：クライアントはゲームと一緒に起動します", "Activado: el cliente se inicia con el juego",
                       "Ativado: o cliente inicia com o jogo", "Включено: клиент запускается вместе с игрой",
                       "已启用：客户端随游戏启动"),
    "ap_etat_inactif": ("Non activé", "Not enabled", "無効", "No activado", "Não ativado", "Не включено", "未启用"),
    "ap_note_activer": (
        "« Activer » se connecte une fois pour installer la seed Archipelago dans le jeu (jeu fermé), puis enregistre "
        "la connexion : ensuite, un petit client sans fenêtre démarre avec le jeu et s'arrête avec lui. Tu peux "
        "fermer l'application. Commence une nouvelle partie Facile avec Chris. « Désactiver » arrête ce démarrage "
        "automatique (installe ensuite une seed normale pour rejouer en solo).",
        "“Enable” connects once to install the Archipelago seed in the game (game closed), then saves the "
        "connection: from then on, a small windowless client starts with the game and stops with it. You can close "
        "the app. Start a new Easy game with Chris. “Disable” stops this automatic start (then install a normal "
        "seed to play solo again).",
        "「有効にする」は一度接続して Archipelago のシードをゲームにインストールし（ゲームを閉じた状態で）、接続情報を"
        "保存します。以後、ウィンドウのない小さなクライアントがゲームと一緒に起動・終了します。アプリは閉じてかまいま"
        "せん。クリスでイージーの新しいゲームを始めてください。「無効にする」で自動起動を止めます（その後、ソロで遊ぶ"
        "には通常のシードをインストールしてください）。",
        "«Activar» se conecta una vez para instalar la semilla de Archipelago en el juego (con el juego cerrado) y "
        "guarda la conexión: después, un pequeño cliente sin ventana se inicia con el juego y se detiene con él. "
        "Puedes cerrar la aplicación. Empieza una partida nueva en Fácil con Chris. «Desactivar» detiene este inicio "
        "automático (luego instala una semilla normal para volver a jugar en solitario).",
        "“Ativar” conecta uma vez para instalar a semente do Archipelago no jogo (com o jogo "
        "fechado) e salva a ligação: depois, um pequeno cliente sem janela inicia com o jogo e "
        "para junto com ele. Você pode fechar a aplicação. Comece uma nova partida no Fácil com o "
        "Chris. “Desativar” interrompe esse início automático (depois instale uma semente normal "
        "para voltar a jogar sozinho).",
        "«Включить» один раз подключается, чтобы установить сид Archipelago в игру (игра закрыта), и сохраняет "
        "подключение: дальше маленький клиент без окна запускается и останавливается вместе с игрой. Приложение "
        "можно закрыть. Начните новую игру на лёгкой сложности за Криса. «Отключить» убирает этот автозапуск "
        "(затем установите обычный сид, чтобы снова играть одному).",
        "「启用」会连接一次，把 Archipelago 种子安装到游戏中（游戏需关闭），并保存连接信息：之后，一个没有窗口的小客户端"
        "会随游戏启动和退出。你可以关闭本程序。用克里斯开始一局简单难度的新游戏。「停用」会取消自动启动（之后安装普通"
        "种子即可回到单人游戏）。"),
    "ap_option_linux": (
        "Linux / Steam Deck : colle cette ligne dans les options de lancement du jeu sur Steam (Propriétés → "
        "Général), à la place de l'option du randomizer. Elle démarre le client avec le jeu.",
        "Linux / Steam Deck: paste this line into the game's launch options on Steam (Properties → General), "
        "instead of the randomizer option. It starts the client with the game.",
        "Linux / Steam Deck：この行を Steam のゲームの起動オプション（プロパティ → 一般）に、ランダマイザーの"
        "オプションの代わりに貼り付けてください。ゲームと一緒にクライアントが起動します。",
        "Linux / Steam Deck: pega esta línea en las opciones de lanzamiento del juego en Steam (Propiedades → "
        "General), en lugar de la opción del randomizer. Inicia el cliente con el juego.",
        "Linux / Steam Deck: cola esta linha nas opções de inicialização do jogo no Steam "
        "(Propriedades → Geral), no lugar da opção do randomizer. Ela inicia o cliente com o jogo.",
        "Linux / Steam Deck: вставьте эту строку в параметры запуска игры в Steam (Свойства → Общие) вместо "
        "параметра рандомайзера. Она запускает клиент вместе с игрой.",
        "Linux / Steam Deck：把这一行粘贴到 Steam 中游戏的启动选项（属性 → 通用），替换随机器的选项。它会随游戏启动"
        "客户端。"),
    "ap_option_copiee": ("Option de lancement copiée.", "Launch option copied.", "起動オプションをコピーしました。",
                         "Opción de lanzamiento copiada.", "Opção de inicialização copiada.",
                         "Параметр запуска скопирован.", "已复制启动选项。"),
    "ap_desactive": ("Désactivé : le client ne démarrera plus avec le jeu.",
                     "Disabled: the client will no longer start with the game.",
                     "無効にしました：クライアントはゲームと一緒に起動しなくなります。",
                     "Desactivado: el cliente ya no se iniciará con el juego.",
                     "Desativado: o cliente já não vai iniciar com o jogo.",
                     "Отключено: клиент больше не будет запускаться вместе с игрой.",
                     "已停用：客户端不再随游戏启动。"),
    "ap_fermer_jeu": ("Ferme le jeu avant d'activer Archipelago.", "Close the game before enabling Archipelago.",
                      "Archipelago を有効にする前にゲームを閉じてください。",
                      "Cierra el juego antes de activar Archipelago.", "Fecha o jogo antes de ativar o Archipelago.",
                      "Закройте игру перед включением Archipelago.", "启用 Archipelago 前请先关闭游戏。"),
    "ap_active_windows": (
        "Activé. Tu peux fermer l'application : le client démarrera avec le jeu.",
        "Enabled. You can close the app: the client will start with the game.",
        "有効にしました。アプリを閉じてかまいません：クライアントはゲームと一緒に起動します。",
        "Activado. Puedes cerrar la aplicación: el cliente se iniciará con el juego.",
        "Ativado. Podes fechar a aplicação: o cliente vai iniciar com o jogo.",
        "Включено. Приложение можно закрыть: клиент запустится вместе с игрой.",
        "已启用。你可以关闭本程序：客户端会随游戏启动。"),
    "ap_active_linux": (
        "Activé. Copie l'option de lancement ci-dessus dans Steam, puis tu peux fermer l'application.",
        "Enabled. Copy the launch option above into Steam, then you can close the app.",
        "有効にしました。上の起動オプションを Steam にコピーしたら、アプリを閉じてかまいません。",
        "Activado. Copia la opción de lanzamiento de arriba en Steam y luego puedes cerrar la aplicación.",
        "Ativado. Copia a opção de inicialização acima no Steam e depois podes fechar a aplicação.",
        "Включено. Скопируйте параметр запуска выше в Steam, после этого приложение можно закрыть.",
        "已启用。把上面的启动选项复制到 Steam 后，即可关闭本程序。"),
    "ap_yaml": ("Créer mon fichier .yaml", "Create my .yaml file", ".yaml ファイルを作成", "Crear mi archivo .yaml",
                "Criar o meu ficheiro .yaml", "Создать файл .yaml", "创建我的 .yaml 文件"),
    "ap_yaml_nom": ("Indique d'abord ton nom de joueur (il sera dans le fichier).",
                    "First enter your player name (it goes into the file).",
                    "先にプレイヤー名を入力してください（ファイルに書き込まれます）。",
                    "Indica primero tu nombre de jugador (irá en el archivo).",
                    "Indica primeiro o teu nome de jogador (vai no ficheiro).",
                    "Сначала укажите имя игрока (оно будет в файле).", "请先填写玩家名称（会写入文件）。"),
    "ap_yaml_cree": (
        "Fichier créé : {chemin}. Donne-le à la personne qui crée la partie Archipelago (avec le fichier "
        "re_hd_remaster.apworld).",
        "File created: {chemin}. Give it to the person who creates the Archipelago game (with the "
        "re_hd_remaster.apworld file).",
        "ファイルを作成しました：{chemin}。Archipelago のゲームを作成する人に渡してください（re_hd_remaster.apworld "
        "ファイルと一緒に）。",
        "Archivo creado: {chemin}. Dáselo a la persona que crea la partida de Archipelago (con el archivo "
        "re_hd_remaster.apworld).",
        "Ficheiro criado: {chemin}. Entrega-o à pessoa que cria a partida do Archipelago (com o "
        "ficheiro re_hd_remaster.apworld).",
        "Файл создан: {chemin}. Передайте его тому, кто создаёт игру Archipelago (вместе с файлом "
        "re_hd_remaster.apworld).",
        "文件已创建：{chemin}。把它交给创建 Archipelago 游戏的人（连同 re_hd_remaster.apworld 文件）。"),
    "carte_ap_malle": ("Malle à distance", "Remote item box", "どこでもアイテムボックス", "Baúl a distancia",
                       "Baú à distância", "Сундук на расстоянии", "远程道具箱"),
    "ap_malle_explication": (
        "Les objets envoyés par les autres joueurs arrivent dans la malle. Au début, aucune malle n'est accessible "
        "sans clé : en Archipelago, la touche B (clavier) ou L3 + R3 (les deux sticks enfoncés, manette) ouvre donc "
        "la malle n'importe où, dès que tu as reçu ton premier objet Archipelago. Dès que tu entres dans une pièce "
        "qui a une vraie malle, cette malle à distance est désactivée pour toute la partie (un message le dit en "
        "jeu). Touches réglables dans randomizer.ini (ToucheMalle, BoutonsMalle).",
        "Items sent by other players arrive in the item box. At the start, no item box can be reached without a "
        "key: in Archipelago, the B key (keyboard) or L3 + R3 (both sticks pressed, controller) opens the item box "
        "anywhere, as soon as you have received your first Archipelago item. As soon as you enter a room with a "
        "real item box, this remote box is disabled for the whole game (a message says so in game). Keys can be "
        "changed in randomizer.ini (ToucheMalle, BoutonsMalle).",
        "他のプレイヤーから送られたアイテムはアイテムボックスに届きます。序盤は鍵がないとアイテムボックスのある部屋に"
        "行けないため、Archipelago では最初の Archipelago アイテムを受け取った後、B キー（キーボード）または L3 + R3"
        "（両スティック押し込み、コントローラー）でどこでもアイテムボックスを開けます。本物のアイテムボックスがある"
        "部屋に入ると、このゲーム中はずっと無効になります（ゲーム内でお知らせします）。キーは randomizer.ini"
        "（ToucheMalle、BoutonsMalle）で変更できます。",
        "Los objetos enviados por otros jugadores llegan al baúl. Al principio no se puede llegar a ningún baúl sin "
        "llave: en Archipelago, la tecla B (teclado) o L3 + R3 (los dos sticks pulsados, mando) abre el baúl en "
        "cualquier lugar en cuanto recibes tu primer objeto de Archipelago. En cuanto entras en una sala con un baúl "
        "de verdad, este baúl a distancia se desactiva para toda la partida (un mensaje lo indica en el juego). "
        "Teclas configurables en randomizer.ini (ToucheMalle, BoutonsMalle).",
        "Os itens enviados por outros jogadores chegam ao baú. No início, nenhum baú é alcançável "
        "sem chave: no Archipelago, a tecla B (teclado) ou L3 + R3 (os dois analógicos "
        "pressionados, comando) abre o baú em qualquer lado assim que você recebe seu primeiro "
        "item do Archipelago. Assim que você entra numa sala com um baú de verdade, esse baú à "
        "distância é desativado pelo resto da partida (uma mensagem avisa no jogo). Teclas "
        "ajustáveis em randomizer.ini (ToucheMalle, BoutonsMalle).",
        "Предметы от других игроков попадают в сундук. В начале ни до одного сундука не добраться без ключа: в "
        "Archipelago клавиша B (клавиатура) или L3 + R3 (оба стика нажаты, геймпад) открывает сундук где угодно, "
        "как только вы получили первый предмет Archipelago. Как только вы входите в комнату с настоящим сундуком, "
        "сундук на расстоянии отключается до конца игры (об этом сообщается в игре). Клавиши настраиваются в "
        "randomizer.ini (ToucheMalle, BoutonsMalle).",
        "其他玩家发来的物品会进入道具箱。游戏开始时，没有钥匙就到不了任何道具箱：因此在 Archipelago 中，收到第一个 "
        "Archipelago 物品后，按 B 键（键盘）或 L3 + R3（同时按下两个摇杆，手柄）即可在任何地方打开道具箱。一旦进入有真正"
        "道具箱的房间，远程道具箱会在本局中永久停用（游戏内会有提示）。按键可在 randomizer.ini（ToucheMalle、"
        "BoutonsMalle）中修改。"),
    "ap_jeu_refuse": ("{nom} : connexion refusée ({erreurs})", "{nom}: connection refused ({erreurs})",
                      "{nom}：接続が拒否されました（{erreurs}）", "{nom}: conexión rechazada ({erreurs})",
                      "{nom}: ligação recusada ({erreurs})", "{nom}: подключение отклонено ({erreurs})",
                      "{nom}：连接被拒绝（{erreurs}）"),
})

ALLEMAND_ITALIEN.update({
    "ap_activer": ("Aktivieren", "Attiva"),
    "ap_desactiver": ("Deaktivieren", "Disattiva"),
    "ap_etat_active": ("Aktiviert: Der Client startet mit dem Spiel", "Attivato: il client si avvia con il gioco"),
    "ap_etat_inactif": ("Nicht aktiviert", "Non attivato"),
    "ap_note_activer": (
        "„Aktivieren“ verbindet sich einmal, um den Archipelago-Seed ins Spiel zu installieren (Spiel geschlossen), "
        "und speichert die Verbindung: Danach startet ein kleiner Client ohne Fenster mit dem Spiel und endet mit "
        "ihm. Du kannst die App schließen. Beginne ein neues Spiel auf Leicht mit Chris. „Deaktivieren“ beendet "
        "diesen automatischen Start (installiere danach einen normalen Seed, um wieder solo zu spielen).",
        "«Attiva» si collega una volta per installare il seed di Archipelago nel gioco (a gioco chiuso) e salva la "
        "connessione: da quel momento un piccolo client senza finestra si avvia con il gioco e si chiude con lui. "
        "Puoi chiudere l'app. Inizia una nuova partita a Facile con Chris. «Disattiva» ferma questo avvio "
        "automatico (poi installa un seed normale per tornare a giocare da solo)."),
    "ap_option_linux": (
        "Linux / Steam Deck: Füge diese Zeile in die Startoptionen des Spiels in Steam ein (Eigenschaften → "
        "Allgemein), anstelle der Randomizer-Option. Sie startet den Client mit dem Spiel.",
        "Linux / Steam Deck: incolla questa riga nelle opzioni di avvio del gioco su Steam (Proprietà → Generale), "
        "al posto dell'opzione del randomizer. Avvia il client con il gioco."),
    "copier_option": ("Startoption kopieren", "Copia opzione di avvio"),
    "ap_option_copiee": ("Startoption kopiert.", "Opzione di avvio copiata."),
    "ap_desactive": ("Deaktiviert: Der Client startet nicht mehr mit dem Spiel.",
                     "Disattivato: il client non si avvierà più con il gioco."),
    "ap_fermer_jeu": ("Schließe das Spiel, bevor du Archipelago aktivierst.",
                      "Chiudi il gioco prima di attivare Archipelago."),
    "ap_active_windows": ("Aktiviert. Du kannst die App schließen: Der Client startet mit dem Spiel.",
                          "Attivato. Puoi chiudere l'app: il client si avvierà con il gioco."),
    "ap_active_linux": ("Aktiviert. Kopiere die Startoption oben in Steam, danach kannst du die App schließen.",
                        "Attivato. Copia l'opzione di avvio qui sopra in Steam, poi puoi chiudere l'app."),
    "ap_yaml": ("Meine .yaml-Datei erstellen", "Crea il mio file .yaml"),
    "ap_yaml_nom": ("Gib zuerst deinen Spielernamen an (er kommt in die Datei).",
                    "Indica prima il tuo nome giocatore (finirà nel file)."),
    "ap_yaml_cree": (
        "Datei erstellt: {chemin}. Gib sie der Person, die das Archipelago-Spiel erstellt (mit der Datei "
        "re_hd_remaster.apworld).",
        "File creato: {chemin}. Dallo a chi crea la partita Archipelago (insieme al file re_hd_remaster.apworld)."),
    "carte_ap_malle": ("Kiste aus der Ferne", "Baule a distanza"),
    "ap_malle_explication": (
        "Gegenstände von anderen Spielern landen in der Kiste. Am Anfang ist ohne Schlüssel keine Kiste erreichbar: "
        "In Archipelago öffnet die Taste B (Tastatur) oder L3 + R3 (beide Sticks gedrückt, Controller) die Kiste "
        "überall, sobald du deinen ersten Archipelago-Gegenstand erhalten hast. Sobald du einen Raum mit einer "
        "echten Kiste betrittst, wird diese Fernkiste für das ganze Spiel deaktiviert (eine Meldung im Spiel sagt "
        "es). Tasten einstellbar in randomizer.ini (ToucheMalle, BoutonsMalle).",
        "Gli oggetti inviati dagli altri giocatori arrivano nel baule. All'inizio nessun baule è raggiungibile "
        "senza chiave: in Archipelago il tasto B (tastiera) o L3 + R3 (le due levette premute, controller) apre il "
        "baule ovunque, appena hai ricevuto il tuo primo oggetto Archipelago. Appena entri in una stanza con un "
        "vero baule, il baule a distanza si disattiva per tutta la partita (un messaggio lo dice nel gioco). Tasti "
        "modificabili in randomizer.ini (ToucheMalle, BoutonsMalle)."),
    "ap_jeu_refuse": ("{nom}: Verbindung abgelehnt ({erreurs})", "{nom}: connessione rifiutata ({erreurs})"),
})

# ------------------------------------------------------------ Archipelago : fin de partie (09/12/2026)
T.update({
    "ap_but": ("Fin du jeu atteinte : le serveur Archipelago sait que ta partie est finie.",
               "Ending reached: the Archipelago server knows your game is complete.",
               "エンディングに到達：Archipelago サーバーにクリアを通知しました。",
               "Final alcanzado: el servidor de Archipelago sabe que tu partida ha terminado.",
               "Final alcançado: o servidor do Archipelago sabe que a tua partida terminou.",
               "Концовка достигнута: сервер Archipelago знает, что ваша игра пройдена.",
               "已达成结局：Archipelago 服务器已知道你的游戏完成了。"),
    "ap_jeu_but": ("{nom} : objectif atteint, partie finie !", "{nom}: goal reached, game complete!",
                   "{nom}：目標達成、クリア！", "{nom}: ¡objetivo cumplido, partida terminada!",
                   "{nom}: objetivo alcançado, partida concluída!", "{nom}: цель достигнута, игра пройдена!",
                   "{nom}：目标达成，游戏完成！"),
})
ALLEMAND_ITALIEN.update({
    "ap_but": ("Ende erreicht: Der Archipelago-Server weiß, dass dein Spiel abgeschlossen ist.",
               "Finale raggiunto: il server di Archipelago sa che la tua partita è completata."),
    "ap_jeu_but": ("{nom}: Ziel erreicht, Spiel abgeschlossen!", "{nom}: obiettivo raggiunto, partita completata!"),
})

T.update({
    "ap_objet_nom": ("Objet Archipelago", "Archipelago Item", "Archipelagoのアイテム", "Objeto de Archipelago",
                     "Item do Archipelago", "Предмет Archipelago", "Archipelago 物品"),
})
ALLEMAND_ITALIEN.update({"ap_objet_nom": ("Archipelago-Gegenstand", "Oggetto Archipelago")})

# ------------------------------------------------------------ Archipelago : installation du monde (09/12/2026)
T.update({
    "ap_apworld": ("Installer le monde dans Archipelago", "Install the world into Archipelago",
                   "Archipelago にワールドをインストール", "Instalar el mundo en Archipelago",
                   "Instalar o mundo no Archipelago", "Установить мир в Archipelago", "将世界安装到 Archipelago"),
    # exemples grisés des cases de connexion (16/12/2026)
    "ap_ex_joueur": ("ex. : Barry_42", "e.g. Barry_42", "例：Barry_42", "ej.: Barry_42", "ex.: Barry_42", "напр.: Barry_42",
                     "例如：Barry_42"),
    "ap_ex_mdp": ("(facultatif)", "(optional)", "（任意）", "(opcional)", "(opcional)", "(необязательно)", "（可选）"),
    # état du monde installé (16/12/2026)
    "ap_apworld_maj": ("Mettre à jour le monde dans Archipelago", "Update the world in Archipelago",
                       "Archipelago のワールドを更新", "Actualizar el mundo en Archipelago",
                       "Atualizar o mundo no Archipelago", "Обновить мир в Archipelago", "更新 Archipelago 中的世界"),
    "ap_monde_a_jour": ("✓  Monde à jour dans Archipelago (version {v}).", "✓  World up to date in Archipelago (version {v}).",
                        "✓  Archipelago のワールドは最新です（バージョン {v}）。",
                        "✓  Mundo actualizado en Archipelago (versión {v}).",
                        "✓  Mundo atualizado no Archipelago (versão {v}).",
                        "✓  Мир в Archipelago обновлён (версия {v}).", "✓  Archipelago 中的世界已是最新（版本 {v}）。"),
    "ap_monde_ancien": ("Archipelago a une ancienne version du monde ({installe}) ; l'appli a la {v} : mets-le à jour.",
                        "Archipelago has an old version of the world ({installe}); the app has {v}: update it.",
                        "Archipelago のワールドは古いバージョン（{installe}）です。アプリは {v}：更新してください。",
                        "Archipelago tiene una versión antigua del mundo ({installe}); la app tiene la {v}: actualízalo.",
                        "O Archipelago tem uma versão antiga do mundo ({installe}); a aplicação tem a {v}: atualiza-o.",
                        "В Archipelago старая версия мира ({installe}), в приложении — {v}: обновите её.",
                        "Archipelago 中的世界是旧版本（{installe}），本程序为 {v}：请更新。"),
    "ap_monde_recent": ("Archipelago a une version du monde plus récente ({installe}) que l'appli ({v}) : mets l'appli "
                        "à jour.",
                        "Archipelago has a newer world ({installe}) than the app ({v}): update the app.",
                        "Archipelago のワールド（{installe}）はアプリ（{v}）より新しいです：アプリを更新してください。",
                        "Archipelago tiene un mundo más reciente ({installe}) que la app ({v}): actualiza la app.",
                        "O Archipelago tem um mundo mais recente ({installe}) do que a aplicação ({v}): atualiza a aplicação.",
                        "В Archipelago мир новее ({installe}), чем в приложении ({v}): обновите приложение.",
                        "Archipelago 中的世界（{installe}）比本程序（{v}）更新：请更新本程序。"),
    "ap_monde_absent": ("Monde pas encore installé dans Archipelago (version de l'appli : {v}).",
                        "World not installed in Archipelago yet (app version: {v}).",
                        "ワールドはまだ Archipelago にインストールされていません（アプリのバージョン：{v}）。",
                        "Mundo aún no instalado en Archipelago (versión de la app: {v}).",
                        "Mundo ainda não instalado no Archipelago (versão da aplicação: {v}).",
                        "Мир ещё не установлен в Archipelago (версия приложения: {v}).",
                        "世界尚未安装到 Archipelago（本程序版本：{v}）。"),
    "ap_monde_introuvable": ("Archipelago introuvable sur ce PC (version du monde de l'appli : {v}).",
                             "Archipelago not found on this PC (app world version: {v}).",
                             "この PC に Archipelago が見つかりません（アプリのワールド：{v}）。",
                             "Archipelago no encontrado en este PC (versión del mundo de la app: {v}).",
                             "Archipelago não encontrado neste PC (versão do mundo da aplicação: {v}).",
                             "Archipelago не найден на этом ПК (версия мира в приложении: {v}).",
                             "此电脑上未找到 Archipelago（本程序的世界版本：{v}）。"),
    "ap_apworld_installe": (
        "Monde installé : {chemin}. Relance l'Archipelago Launcher s'il était ouvert.",
        "World installed: {chemin}. Restart the Archipelago Launcher if it was open.",
        "ワールドをインストールしました：{chemin}。Archipelago Launcher を開いていた場合は再起動してください。",
        "Mundo instalado: {chemin}. Reinicia el Archipelago Launcher si estaba abierto.",
        "Mundo instalado: {chemin}. Reinicia o Archipelago Launcher se estava aberto.",
        "Мир установлен: {chemin}. Перезапустите Archipelago Launcher, если он был открыт.",
        "世界已安装：{chemin}。如果 Archipelago Launcher 已打开，请重新启动。"),
    "ap_apworld_enregistre": (
        "Archipelago introuvable sur ce PC : fichier enregistré ({chemin}). Double-clique dessus pour l'installer avec "
        "l'Archipelago Launcher, ou donne-le à la personne qui crée la partie.",
        "Archipelago not found on this PC: file saved ({chemin}). Double-click it to install it with the Archipelago "
        "Launcher, or give it to the person who creates the game.",
        "この PC に Archipelago が見つかりません：ファイルを保存しました（{chemin}）。ダブルクリックで Archipelago "
        "Launcher からインストールするか、ゲームを作成する人に渡してください。",
        "No se encontró Archipelago en este PC: archivo guardado ({chemin}). Haz doble clic para instalarlo con el "
        "Archipelago Launcher, o dáselo a quien crea la partida.",
        "Archipelago não encontrado neste PC: ficheiro guardado ({chemin}). Faz duplo clique para "
        "o instalar com o Archipelago Launcher, ou entrega-o a quem cria a partida.",
        "Archipelago не найден на этом ПК: файл сохранён ({chemin}). Дважды щёлкните по нему, чтобы установить через "
        "Archipelago Launcher, или передайте его тому, кто создаёт игру.",
        "此电脑上未找到 Archipelago：文件已保存（{chemin}）。双击它即可通过 Archipelago Launcher 安装，或把它交给创建游戏的人。"),
    "ap_apworld_absent": ("Fichier re_hd_remaster.apworld introuvable : réinstalle l'application.",
                          "File re_hd_remaster.apworld not found: reinstall the app.",
                          "re_hd_remaster.apworld が見つかりません：アプリを再インストールしてください。",
                          "No se encuentra re_hd_remaster.apworld: reinstala la aplicación.",
                          "Ficheiro re_hd_remaster.apworld não encontrado: reinstala a aplicação.",
                          "Файл re_hd_remaster.apworld не найден: переустановите приложение.",
                          "找不到 re_hd_remaster.apworld：请重新安装本程序。"),
})
ALLEMAND_ITALIEN.update({
    "ap_apworld": ("Welt in Archipelago installieren", "Installa il mondo in Archipelago"),
    "ap_apworld_maj": ("Welt in Archipelago aktualisieren", "Aggiorna il mondo in Archipelago"),
    "ap_ex_joueur": ("z. B. Barry_42", "es.: Barry_42"),
    "ap_ex_mdp": ("(optional)", "(facoltativa)"),
    "ap_monde_a_jour": ("✓  Welt in Archipelago aktuell (Version {v}).", "✓  Mondo aggiornato in Archipelago (versione {v})."),
    "ap_monde_ancien": ("Archipelago hat eine alte Version der Welt ({installe}); die App hat {v}: aktualisiere sie.",
                        "Archipelago ha una versione vecchia del mondo ({installe}); l'app ha la {v}: aggiornalo."),
    "ap_monde_recent": ("Archipelago hat eine neuere Welt ({installe}) als die App ({v}): aktualisiere die App.",
                        "Archipelago ha un mondo più recente ({installe}) dell'app ({v}): aggiorna l'app."),
    "ap_monde_absent": ("Welt noch nicht in Archipelago installiert (App-Version: {v}).",
                        "Mondo non ancora installato in Archipelago (versione dell'app: {v})."),
    "ap_monde_introuvable": ("Archipelago auf diesem PC nicht gefunden (Welt-Version der App: {v}).",
                             "Archipelago non trovato su questo PC (versione del mondo dell'app: {v})."),
    "ap_apworld_installe": ("Welt installiert: {chemin}. Starte den Archipelago Launcher neu, falls er offen war.",
                            "Mondo installato: {chemin}. Riavvia l'Archipelago Launcher se era aperto."),
    "ap_apworld_enregistre": (
        "Archipelago auf diesem PC nicht gefunden: Datei gespeichert ({chemin}). Doppelklicke darauf, um sie mit dem "
        "Archipelago Launcher zu installieren, oder gib sie der Person, die das Spiel erstellt.",
        "Archipelago non trovato su questo PC: file salvato ({chemin}). Fai doppio clic per installarlo con "
        "l'Archipelago Launcher, oppure dallo a chi crea la partita."),
    "ap_apworld_absent": ("Datei re_hd_remaster.apworld nicht gefunden: Installiere die App neu.",
                          "File re_hd_remaster.apworld non trovato: reinstalla l'app."),
})

# ------------------------------------------------------------ messages en jeu de la DLL (09/12/2026)
# Balises du jeu : {piege}…{} en couleur « piège » (voir messages_jeu.c). Écrits par le client dans
# randomizer_ap_textes.txt, dans la langue de l'application ; la DLL garde le français si le fichier manque.
T.update({
    "ap_dll_malle_pleine": (
        "{piege}Malle et inventaire pleins{} : un objet reçu attend une place libre",
        "{piege}Item box and inventory full{}: a received item is waiting for a free slot",
        "{piege}アイテムボックスとインベントリが満杯{}：受け取ったアイテムが空きを待っています",
        "{piege}Baúl e inventario llenos{}: un objeto recibido espera un hueco libre",
        "{piege}Baú e inventário cheios{}: um item recebido está à espera de um espaço livre",
        "{piege}Сундук и инвентарь заполнены{}: полученный предмет ждёт свободного места",
        "{piege}道具箱和物品栏已满{}：收到的物品正在等待空位"),
    "ap_dll_malle_coupee": (
        "{piege}Malle à distance désactivée{} : tu as trouvé une vraie malle.",
        "{piege}Remote item box disabled{}: you found a real item box.",
        "{piege}どこでもアイテムボックスは無効になりました{}：本物のアイテムボックスを見つけました。",
        "{piege}Baúl a distancia desactivado{}: has encontrado un baúl de verdad.",
        "{piege}Baú à distância desativado{}: encontraste um baú de verdade.",
        "{piege}Сундук на расстоянии отключён{}: вы нашли настоящий сундук.",
        "{piege}远程道具箱已停用{}：你找到了真正的道具箱。"),
})
ALLEMAND_ITALIEN.update({
    "ap_dll_malle_pleine": ("{piege}Kiste und Inventar voll{}: Ein erhaltener Gegenstand wartet auf einen freien Platz",
                            "{piege}Baule e inventario pieni{}: un oggetto ricevuto aspetta uno spazio libero"),
    "ap_dll_malle_coupee": ("{piege}Kiste aus der Ferne deaktiviert{}: Du hast eine echte Kiste gefunden.",
                            "{piege}Baule a distanza disattivato{}: hai trovato un vero baule."),
})
# ------------------------------------------------------------ onglet Archipelago refait (09/12/2026) : 3 étapes + en jeu
T.update({
    "ap_resume": (
        "Joue à Resident Evil HD Remaster dans une partie Archipelago, avec d'autres joueurs et d'autres jeux : les "
        "objets de ta partie peuvent atterrir chez eux, et les leurs chez toi.",
        "Play Resident Evil HD Remaster in an Archipelago game, with other players and other games: the items of "
        "your game can end up in theirs, and theirs in yours.",
        "Resident Evil HD Remaster を Archipelago のゲームで、ほかのプレイヤーやほかのゲームと一緒に遊べます。"
        "あなたのアイテムが相手のゲームに、相手のアイテムがあなたのゲームに置かれることがあります。",
        "Juega a Resident Evil HD Remaster en una partida de Archipelago, con otros jugadores y otros juegos: los "
        "objetos de tu partida pueden acabar en la suya, y los suyos en la tuya.",
        "Joga Resident Evil HD Remaster numa partida do Archipelago, com outros jogadores e outros "
        "jogos: os itens da tua partida podem ir parar às deles, e os deles à tua.",
        "Играйте в Resident Evil HD Remaster в партии Archipelago вместе с другими игроками и другими играми: "
        "предметы из вашей игры могут оказаться у них, а их предметы — у вас.",
        "在 Archipelago 游戏中与其他玩家、其他游戏一起玩 Resident Evil HD Remaster：你的物品可能出现在他们的游戏里，"
        "他们的物品也可能出现在你的游戏里。"),
    "ap_limites": (
        "Version de test : Chris uniquement, difficulté Facile. DeathLink n'est pas encore actif, et les armes bonus "
        "ne font pas partie d'Archipelago.",
        "Test version: Chris only, Easy difficulty. DeathLink is not active yet, and the bonus weapons are not part "
        "of Archipelago.",
        "テスト版：クリスのみ、難易度イージー。DeathLink はまだ動作せず、ボーナス武器は Archipelago に含まれません。",
        "Versión de prueba: solo Chris, dificultad Fácil. DeathLink aún no funciona y las armas extra no forman parte "
        "de Archipelago.",
        "Versão de teste: só o Chris, dificuldade Fácil. O DeathLink ainda não funciona, e as "
        "armas bónus não fazem parte do Archipelago.",
        "Тестовая версия: только Крис, лёгкая сложность. DeathLink пока не работает, а бонусное оружие не входит "
        "в Archipelago.",
        "测试版：仅限克里斯，简单难度。DeathLink 尚未生效，奖励武器不在 Archipelago 中。"),
    "carte_ap_etape1": ("Étape 1  ·  Installer le monde du jeu", "Step 1  ·  Install the game's world",
                        "ステップ 1  ·  ゲームのワールドをインストール", "Paso 1  ·  Instalar el mundo del juego",
                        "Passo 1  ·  Instalar o mundo do jogo", "Шаг 1  ·  Установить мир игры",
                        "第 1 步  ·  安装游戏的世界"),
    "ap_etape1": (
        "Pour générer la partie, Archipelago a besoin du « monde » de Resident Evil HD Remaster (fichier "
        "re_hd_remaster.apworld). Seule la personne qui génère la partie en a besoin, souvent l'hôte. Le bouton le "
        "copie dans le dossier custom_worlds d'Archipelago (version 0.6.8 ou plus).",
        "To generate the game, Archipelago needs the Resident Evil HD Remaster “world” (re_hd_remaster.apworld "
        "file). Only the person who generates the game needs it, usually the host. The button copies it into "
        "Archipelago's custom_worlds folder (version 0.6.8 or newer).",
        "ゲームを生成するには、Archipelago に Resident Evil HD Remaster の「ワールド」（re_hd_remaster.apworld "
        "ファイル）が必要です。必要なのはゲームを生成する人（たいていホスト）だけです。ボタンを押すと Archipelago "
        "の custom_worlds フォルダーにコピーされます（バージョン 0.6.8 以降）。",
        "Para generar la partida, Archipelago necesita el «mundo» de Resident Evil HD Remaster (archivo "
        "re_hd_remaster.apworld). Solo lo necesita quien genera la partida, normalmente el anfitrión. El botón lo "
        "copia en la carpeta custom_worlds de Archipelago (versión 0.6.8 o posterior).",
        "Para gerar a partida, o Archipelago precisa do “mundo” de Resident Evil HD Remaster "
        "(ficheiro re_hd_remaster.apworld). Só quem gera a partida precisa dele, normalmente o "
        "anfitrião. O botão o copia para a pasta custom_worlds do Archipelago (versão 0.6.8 ou "
        "mais recente).",
        "Чтобы создать партию, Archipelago нужен «мир» Resident Evil HD Remaster (файл re_hd_remaster.apworld). "
        "Он нужен только тому, кто создаёт партию, обычно хосту. Кнопка копирует его в папку custom_worlds "
        "Archipelago (версия 0.6.8 или новее).",
        "生成游戏时，Archipelago 需要 Resident Evil HD Remaster 的“世界”（re_hd_remaster.apworld 文件）。只有生成"
        "游戏的人需要它，通常是房主。按钮会把它复制到 Archipelago 的 custom_worlds 文件夹（0.6.8 或更高版本）。"),
    "carte_ap_etape2": ("Étape 2  ·  Créer ton fichier .yaml", "Step 2  ·  Create your .yaml file",
                        "ステップ 2  ·  .yaml ファイルを作成", "Paso 2  ·  Crear tu archivo .yaml",
                        "Passo 2  ·  Criar seu ficheiro .yaml", "Шаг 2  ·  Создать файл .yaml",
                        "第 2 步  ·  创建你的 .yaml 文件"),
    "ap_etape2": (
        "Le .yaml décrit ta partie pour le générateur. Il reprend les options choisies dans les onglets du mode "
        "solo : armes aléatoires, arme de départ, clés et objets d'énigme, lance-flammes, fusées éclairantes, serre "
        "dangereuse et autodéfense dès le départ. Indique ton nom de joueur, crée le fichier, puis envoie-le à l'hôte.",
        "The .yaml describes your game for the generator. It uses the options chosen in the solo mode tabs: random "
        "weapons, starting weapon, keys and puzzle items, flamethrower, flares, dangerous greenhouse and self-defense "
        "from the start. Enter your player name, create the file, then send it to the host.",
        ".yaml はジェネレーターにあなたのゲームを伝えるファイルです。ソロモードのタブで選んだオプション（ランダム"
        "武器、初期武器、鍵と謎解きアイテム、火炎放射器、照明弾、危険な温室、最初からの護身）がそのまま使われます。"
        "プレイヤー名を入力してファイルを作成し、ホストに送ってください。",
        "El .yaml describe tu partida para el generador. Usa las opciones elegidas en las pestañas del modo solo: "
        "armas aleatorias, arma inicial, llaves y objetos de puzle, lanzallamas, bengalas, invernadero peligroso y "
        "autodefensa desde el inicio. Escribe tu nombre de jugador, crea el archivo y envíaselo al anfitrión.",
        "O .yaml descreve sua partida para o gerador. Ele usa as opções escolhidas nos separadores "
        "do modo solo: armas aleatórias, arma inicial, chaves e itens de enigma, lança-chamas, "
        "sinalizadores, estufa perigosa e autodefesa desde o início. Informe seu nome de jogador, "
        "crie o ficheiro e envie-o ao anfitrião.",
        "Файл .yaml описывает вашу игру для генератора. В него попадают параметры, выбранные на вкладках одиночного "
        "режима: случайное оружие, стартовое оружие, ключи и предметы для головоломок, огнемёт, сигнальные ракеты, "
        "опасная оранжерея и самооборона с начала игры. Введите имя игрока, создайте файл и отправьте его хосту.",
        ".yaml 文件向生成器描述你的游戏。它沿用单人模式各标签页中选择的选项：随机武器、初始武器、钥匙和谜题物品、"
        "火焰喷射器、照明弹、危险温室以及开局自卫。填写玩家名，创建文件，然后发给房主。"),
    "carte_ap_etape3": ("Étape 3  ·  Se connecter et jouer", "Step 3  ·  Connect and play",
                        "ステップ 3  ·  接続してプレイ", "Paso 3  ·  Conectarse y jugar", "Passo 3  ·  Ligar e jogar",
                        "Шаг 3  ·  Подключиться и играть", "第 3 步  ·  连接并开始游戏"),
    "ap_deathlink_bientot": (
        "DeathLink (quand un joueur meurt, tout le monde meurt)  ·  bientôt",
        "DeathLink (when one player dies, everyone dies)  ·  coming soon",
        "DeathLink（誰かが死ぬと全員が死ぬ）  ·  近日対応",
        "DeathLink (cuando un jugador muere, mueren todos)  ·  próximamente",
        "DeathLink (quando um jogador morre, todos morrem)  ·  em breve",
        "DeathLink (когда умирает один игрок, умирают все)  ·  скоро",
        "DeathLink（一名玩家死亡，所有人都会死亡）  ·  即将推出"),
    "carte_ap_en_jeu": ("Ce qui change en jeu", "What changes in game", "ゲーム内で変わること",
                        "Lo que cambia en el juego", "O que muda no jogo", "Что меняется в игре", "游戏中的变化"),
    "ap_point_objets": (
        "Objets Archipelago : les objets des autres joueurs ont la forme du logo Archipelago et s'appellent « Objet "
        "Archipelago ». Les ramasser les envoie à leur propriétaire.",
        "Archipelago items: other players' items look like the Archipelago logo and are called “Archipelago item”. "
        "Picking them up sends them to their owner.",
        "Archipelago アイテム：ほかのプレイヤーのアイテムは Archipelago のロゴの形をしていて、「Archipelago "
        "アイテム」という名前です。拾うと持ち主に送られます。",
        "Objetos de Archipelago: los objetos de otros jugadores tienen la forma del logo de Archipelago y se llaman "
        "«Objeto de Archipelago». Al recogerlos se envían a su dueño.",
        "Itens do Archipelago: os itens de outros jogadores têm a forma do logótipo do Archipelago "
        "e se chamam “Item do Archipelago”. Ao apanhá-los, eles são enviados ao dono.",
        "Предметы Archipelago: предметы других игроков выглядят как логотип Archipelago и называются «Предмет "
        "Archipelago». Подобрав их, вы отправляете их владельцу.",
        "Archipelago 物品：其他玩家的物品外形是 Archipelago 的标志，名为“Archipelago 物品”。拾取后会发送给它的主人。"),
    "ap_point_messages": (
        "Messages : en haut à gauche de l'écran, ce que tu reçois, ce que tu envoies et à qui, avec l'icône de "
        "l'objet. Pas besoin de regarder l'application en jouant.",
        "Messages: in the top-left corner of the screen, what you receive, what you send and to whom, with the "
        "item's icon. No need to look at the app while playing.",
        "メッセージ：画面の左上に、受け取ったもの、送ったものと送り先が、アイテムのアイコン付きで表示されます。"
        "プレイ中にアプリを見る必要はありません。",
        "Mensajes: arriba a la izquierda de la pantalla, lo que recibes, lo que envías y a quién, con el icono del "
        "objeto. No hace falta mirar la aplicación mientras juegas.",
        "Mensagens: no canto superior esquerdo do ecrã, o que recebes, o que envias e a quem, com "
        "o ícone do item. Não é preciso olhar para a aplicação enquanto jogas.",
        "Сообщения: в левом верхнем углу экрана — что вы получаете, что отправляете и кому, со значком предмета. "
        "Во время игры смотреть в приложение не нужно.",
        "消息：屏幕左上角会显示你收到了什么、发送了什么以及发给谁，并带有物品图标。游戏时无需查看应用。"),
    "ap_point_recus": (
        "Objets reçus : ils arrivent dans la malle (voir la malle à distance), ou dans l'inventaire si "
        "elle est pleine. S'il n'y a de place nulle part, ils attendent une place libre.",
        "Received items: they arrive in the item box (see the remote item box), or in the inventory if it is "
        "full. If there is no room anywhere, they wait for a free slot.",
        "受け取ったアイテム：アイテムボックスに届きます（「どこでもアイテムボックス」を参照）。ボックスが"
        "いっぱいならインベントリに入ります。どこにも空きがなければ、空くまで待ちます。",
        "Objetos recibidos: llegan al baúl (ver el baúl a distancia), o al inventario si está lleno. Si no "
        "hay sitio en ninguna parte, esperan un hueco libre.",
        "Itens recebidos: chegam ao baú (vê o baú à distância), ou ao inventário se ele "
        "estiver cheio. Se não houver espaço em lado nenhum, esperam por um espaço livre.",
        "Полученные предметы: попадают в сундук (см. сундук на расстоянии), а если он полон — в инвентарь. "
        "Если места нигде нет, они ждут свободной ячейки.",
        "收到的物品：会进入道具箱（见远程道具箱），道具箱满了则进入物品栏。都没有空位时，会等待空出位置。"),
    "ap_point_defense": (
        "Objets de défense : les poignards et grenades aveuglantes reçus vont directement dans l'Arsenal tactique, "
        "comme au ramassage.",
        "Defense items: received daggers and flash grenades go straight into the tactical arsenal, as when you pick "
        "them up.",
        "防御アイテム：受け取ったダガーと閃光手榴弾は、拾ったときと同じように直接タクティカルアーセナルに入ります。",
        "Objetos de defensa: las dagas y granadas cegadoras recibidas van directamente al arsenal táctico, como al "
        "recogerlas.",
        "Itens de defesa: as punhais e granadas de luz recebidas vão direto para o arsenal tático, como ao apanhá-las.",
        "Предметы самообороны: полученные кинжалы и светошумовые гранаты сразу попадают в тактический арсенал, как "
        "при подборе.",
        "防御物品：收到的匕首和闪光弹会像拾取时一样直接进入战术军械库。"),
    "ap_point_cles": (
        "Clés et objets d'énigme : même logique que le mode solo, la partie reste toujours finissable. Une clé peut "
        "se trouver dans le jeu d'un autre joueur.",
        "Keys and puzzle items: same logic as solo mode, the game always stays finishable. A key can be in another "
        "player's game.",
        "鍵と謎解きアイテム：ソロモードと同じロジックで、ゲームは必ずクリアできます。鍵がほかのプレイヤーのゲームに"
        "あることもあります。",
        "Llaves y objetos de puzle: misma lógica que el modo solo, la partida siempre se puede terminar. Una llave "
        "puede estar en el juego de otro jugador.",
        "Chaves e itens de enigma: mesma lógica do modo solo, a partida pode sempre ser concluída. "
        "Uma chave pode estar no jogo de outro jogador.",
        "Ключи и предметы для головоломок: та же логика, что в одиночном режиме, игру всегда можно пройти. Ключ "
        "может оказаться в игре другого игрока.",
        "钥匙和谜题物品：与单人模式相同的逻辑，游戏始终可以通关。钥匙可能在其他玩家的游戏里。"),
    "ap_point_fin": (
        "Objectif : atteindre la fin du jeu prévient le serveur que ta partie est terminée.",
        "Goal: reaching the ending tells the server that your game is finished.",
        "目標：エンディングに到達すると、あなたのゲームが終わったことがサーバーに伝わります。",
        "Objetivo: llegar al final del juego avisa al servidor de que tu partida ha terminado.",
        "Objetivo: chegar ao final do jogo avisa o servidor de que a tua partida terminou.",
        "Цель: когда вы доходите до концовки, сервер узнаёт, что ваша игра завершена.",
        "目标：到达结局后，服务器会知道你的游戏已经完成。"),
})
ALLEMAND_ITALIEN.update({
    "ap_resume": (
        "Spiele Resident Evil HD Remaster in einem Archipelago-Spiel mit anderen Spielern und anderen Spielen: Die "
        "Gegenstände deines Spiels können bei ihnen landen und ihre bei dir.",
        "Gioca a Resident Evil HD Remaster in una partita Archipelago, con altri giocatori e altri giochi: gli "
        "oggetti della tua partita possono finire nella loro, e i loro nella tua."),
    "ap_limites": (
        "Testversion: nur Chris, Schwierigkeit Leicht. DeathLink ist noch nicht aktiv, und die Bonuswaffen sind "
        "nicht Teil von Archipelago.",
        "Versione di prova: solo Chris, difficoltà Facile. Il DeathLink non è ancora attivo e le armi bonus non "
        "fanno parte di Archipelago."),
    "carte_ap_etape1": ("Schritt 1  ·  Die Welt des Spiels installieren", "Passo 1  ·  Installare il mondo del gioco"),
    "ap_etape1": (
        "Um das Spiel zu generieren, braucht Archipelago die „Welt“ von Resident Evil HD Remaster (Datei "
        "re_hd_remaster.apworld). Nur wer das Spiel generiert, braucht sie, meist der Host. Die Schaltfläche kopiert "
        "sie in den Ordner custom_worlds von Archipelago (Version 0.6.8 oder neuer).",
        "Per generare la partita, Archipelago ha bisogno del «mondo» di Resident Evil HD Remaster (file "
        "re_hd_remaster.apworld). Serve solo a chi genera la partita, di solito l'host. Il pulsante lo copia nella "
        "cartella custom_worlds di Archipelago (versione 0.6.8 o successiva)."),
    "carte_ap_etape2": ("Schritt 2  ·  Deine .yaml-Datei erstellen", "Passo 2  ·  Creare il tuo file .yaml"),
    "ap_etape2": (
        "Die .yaml beschreibt dein Spiel für den Generator. Sie übernimmt die in den Tabs des Solomodus gewählten "
        "Optionen: zufällige Waffen, Startwaffe, Schlüssel und Rätselgegenstände, Flammenwerfer, Leuchtfackeln, "
        "gefährliches Gewächshaus und Selbstverteidigung von Anfang an. Gib deinen Spielernamen ein, erstelle die "
        "Datei und schicke sie dem Host.",
        "Il .yaml descrive la tua partita per il generatore. Riprende le opzioni scelte nelle schede della modalità "
        "singola: armi casuali, arma iniziale, chiavi e oggetti degli enigmi, lanciafiamme, razzi di segnalazione, "
        "serra pericolosa e autodifesa dall'inizio. Inserisci il tuo nome giocatore, crea il file e mandalo all'host."),
    "carte_ap_etape3": ("Schritt 3  ·  Verbinden und spielen", "Passo 3  ·  Connettersi e giocare"),
    "ap_deathlink_bientot": ("DeathLink (stirbt ein Spieler, sterben alle)  ·  bald",
                             "DeathLink (quando un giocatore muore, muoiono tutti)  ·  in arrivo"),
    "carte_ap_en_jeu": ("Was sich im Spiel ändert", "Cosa cambia nel gioco"),
    "ap_point_objets": (
        "Archipelago-Gegenstände: Die Gegenstände anderer Spieler haben die Form des Archipelago-Logos und heißen "
        "„Archipelago-Gegenstand“. Wenn du sie aufhebst, gehen sie an ihren Besitzer.",
        "Oggetti Archipelago: gli oggetti degli altri giocatori hanno la forma del logo Archipelago e si chiamano "
        "«Oggetto Archipelago». Raccoglierli li invia al loro proprietario."),
    "ap_point_messages": (
        "Meldungen: oben links auf dem Bildschirm, was du erhältst, was du schickst und an wen, mit dem Symbol des "
        "Gegenstands. Beim Spielen musst du nicht in die App schauen.",
        "Messaggi: in alto a sinistra sullo schermo, cosa ricevi, cosa invii e a chi, con l'icona dell'oggetto. Non "
        "serve guardare l'app mentre giochi."),
    "ap_point_recus": (
        "Erhaltene Gegenstände: Sie landen in der Kiste (siehe Kiste aus der Ferne) oder im Inventar, wenn sie "
        "voll ist. Ist nirgends Platz, warten sie auf einen freien Platz.",
        "Oggetti ricevuti: arrivano nel baule (vedi il baule a distanza), o nell'inventario se è pieno. Se "
        "non c'è posto da nessuna parte, aspettano uno spazio libero."),
    "ap_point_defense": (
        "Verteidigungsgegenstände: Erhaltene Dolche und Blendgranaten kommen direkt ins taktische Arsenal, wie beim "
        "Aufheben.",
        "Oggetti di difesa: i pugnali e le granate accecanti ricevuti vanno direttamente nell'arsenale tattico, come "
        "quando li raccogli."),
    "ap_point_cles": (
        "Schlüssel und Rätselgegenstände: gleiche Logik wie im Solomodus, das Spiel bleibt immer schaffbar. Ein "
        "Schlüssel kann im Spiel eines anderen Spielers liegen.",
        "Chiavi e oggetti degli enigmi: stessa logica della modalità singola, la partita resta sempre completabile. "
        "Una chiave può trovarsi nel gioco di un altro giocatore."),
    "ap_point_fin": ("Ziel: Wenn du das Ende erreichst, weiß der Server, dass dein Spiel abgeschlossen ist.",
                     "Obiettivo: raggiungere il finale avvisa il server che la tua partita è finita."),
})
T.update({
    "ap_fermer_appli": (
        "Une fois activé, tu n'as plus besoin de garder cette application ouverte : le client Archipelago démarre "
        "et s'arrête tout seul avec le jeu.",
        "Once enabled, you don't need to keep this app open: the Archipelago client starts and stops by itself with "
        "the game.",
        "有効にしたら、このアプリを開いたままにする必要はありません。Archipelago クライアントはゲームと一緒に自動で"
        "起動・終了します。",
        "Una vez activado, no hace falta dejar esta aplicación abierta: el cliente de Archipelago se inicia y se "
        "cierra solo con el juego.",
        "Depois de ativado, não é preciso deixar esta aplicação aberta: o cliente do Archipelago "
        "abre e fecha sozinho com o jogo.",
        "После включения это приложение можно закрыть: клиент Archipelago сам запускается и закрывается вместе "
        "с игрой.",
        "启用后无需保持此应用打开：Archipelago 客户端会随游戏自动启动和关闭。"),
    "ap_malle_touches": (
        "Ouvrir la malle n'importe où :   B (clavier)   ·   L3 + R3 (manette)",
        "Open the item box anywhere:   B (keyboard)   ·   L3 + R3 (controller)",
        "どこでもアイテムボックスを開く：   B（キーボード）   ·   L3 + R3（コントローラー）",
        "Abrir el baúl en cualquier sitio:   B (teclado)   ·   L3 + R3 (mando)",
        "Abrir o baú em qualquer lado:   B (teclado)   ·   L3 + R3 (comando)",
        "Открыть сундук где угодно:   B (клавиатура)   ·   L3 + R3 (геймпад)",
        "随处打开道具箱：   B（键盘）   ·   L3 + R3（手柄）"),
})
ALLEMAND_ITALIEN.update({
    "ap_fermer_appli": (
        "Nach dem Aktivieren musst du diese App nicht offen lassen: Der Archipelago-Client startet und beendet sich "
        "von selbst mit dem Spiel.",
        "Una volta attivato, non serve tenere aperta questa app: il client Archipelago si avvia e si chiude da solo "
        "insieme al gioco."),
    "ap_malle_touches": ("Kiste überall öffnen:   B (Tastatur)   ·   L3 + R3 (Controller)",
                         "Aprire il baule ovunque:   B (tastiera)   ·   L3 + R3 (controller)"),
})
T.update({
    "ap_jeu_injoignable": (
        "{nom} : serveur injoignable, nouvel essai dans {s} s", "{nom}: server unreachable, retrying in {s} s",
        "{nom}：サーバーに接続できません。{s} 秒後に再試行します", "{nom}: servidor inaccesible, nuevo intento en {s} s",
        "{nom}: servidor inacessível, nova tentativa em {s} s", "{nom}: сервер недоступен, новая попытка через {s} с",
        "{nom}：无法连接服务器，{s} 秒后重试"),
    "ap_jeu_perdue": (
        "{nom} : connexion perdue, nouvel essai dans {s} s", "{nom}: connection lost, retrying in {s} s",
        "{nom}：接続が切れました。{s} 秒後に再試行します", "{nom}: conexión perdida, nuevo intento en {s} s",
        "{nom}: ligação perdida, nova tentativa em {s} s", "{nom}: соединение потеряно, новая попытка через {s} с",
        "{nom}：连接已断开，{s} 秒后重试"),
    "ap_jeu_reconnecte": (
        "{nom} : reconnecté au serveur", "{nom}: reconnected to the server", "{nom}：サーバーに再接続しました",
        "{nom}: reconectado al servidor", "{nom}: ligado de novo ao servidor", "{nom}: снова подключено к серверу",
        "{nom}：已重新连接到服务器"),
})
ALLEMAND_ITALIEN.update({
    "ap_jeu_injoignable": ("{nom}: Server nicht erreichbar, neuer Versuch in {s} s",
                           "{nom}: server irraggiungibile, nuovo tentativo tra {s} s"),
    "ap_jeu_perdue": ("{nom}: Verbindung verloren, neuer Versuch in {s} s",
                      "{nom}: connessione persa, nuovo tentativo tra {s} s"),
    "ap_jeu_reconnecte": ("{nom}: wieder mit dem Server verbunden", "{nom}: riconnesso al server"),
})
# ------------------------------------------------------------ onglet Info compacté, remerciements complétés (09/12/2026)
T.update({
    "info_bhdtool": (
        "BhdTool (eleval) : noms et liaisons des pièces, saut des portes de l'onglet Qualité de vie, et aide "
        "précieuse pour les relevés.",
        "BhdTool (eleval): room names and connections, the door skip of the Quality of Life tab, and a great help "
        "for the surveys.",
        "BhdTool（eleval）：部屋の名前とつながり、「快適性」タブのドアスキップ、そして調査への大きな助け。",
        "BhdTool (eleval): nombres y conexiones de las salas, el salto de puertas de la pestaña Calidad de vida, y una "
        "gran ayuda para los registros.",
        "BhdTool (eleval): nomes e ligações das salas, o saltar portas do separador Qualidade de "
        "vida, e uma grande ajuda nos levantamentos.",
        "BhdTool (eleval): названия и связи комнат, пропуск дверей во вкладке «Удобство» и большая помощь при "
        "сборе данных.",
        "BhdTool（eleval）：房间名称与连接、“便利设置”标签页的跳过开门动画，以及对物品记录的巨大帮助。"),
    "info_fluffyquack": (
        "FluffyQuack : le son de l'ascenseur du labo pour le saut des portes (mod Door Skip), et ARCtool pour "
        "explorer les archives du jeu.",
        "FluffyQuack: the lab elevator sound for the door skip (Door Skip mod), and ARCtool to explore the game's "
        "archives.",
        "FluffyQuack：ドアスキップ用の研究所エレベーターの音（Door Skip MOD）、そしてゲームのアーカイブを調べる "
        "ARCtool。",
        "FluffyQuack: el sonido del ascensor del laboratorio para el salto de puertas (mod Door Skip), y ARCtool "
        "para explorar los archivos del juego.",
        "FluffyQuack: o som do elevador do laboratório para o saltar portas (mod Door Skip), e o "
        "ARCtool para explorar os ficheiros do jogo.",
        "FluffyQuack: звук лифта лаборатории для пропуска дверей (мод Door Skip) и ARCtool для изучения архивов "
        "игры.",
        "FluffyQuack：跳过开门动画所用的实验室电梯音效（Door Skip 模组），以及用来研究游戏档案的 ARCtool。"),
    "info_inspiration": (
        "Inspiré des randomizers de la communauté : BioRand et l'ancien randomizer de Benn Powell. "
        "Merci à lui : découvre DeadOS, son jeu sur Steam.",
        "Inspired by community randomizers: BioRand and Benn Powell's former randomizer. "
        "Thanks to him: check out DeadOS, his game on Steam.",
        "コミュニティのランダマイザーに着想を得ています：BioRand と Benn Powell の旧ランダマイザー。"
        "感謝を込めて：彼のゲーム DeadOS（Steam）もぜひ。",
        "Inspirado en los randomizers de la comunidad: BioRand y el antiguo randomizer de Benn Powell. "
        "Gracias a él: descubre DeadOS, su juego en Steam.",
        "Inspirado nos randomizers da comunidade: BioRand e o antigo randomizer de Benn Powell. "
        "Obrigado a Benn: descobre DeadOS, o seu jogo no Steam.",
        "Вдохновлено рандомайзерами сообщества: BioRand и прежним рандомайзером Benn Powell. "
        "Спасибо ему: загляните в DeadOS, его игру в Steam.",
        "灵感来自社区的随机器：BioRand 以及 Benn Powell 以前的随机器。感谢他：欢迎了解他在 Steam 上的游戏 DeadOS。"),
    "info_archipelago": (
        "Archipelago : le randomizer multi-jeux qui permet de jouer en multi-mondes avec d'autres jeux.",
        "Archipelago: the multi-game randomizer that lets you play in a multiworld with other games.",
        "Archipelago：ほかのゲームとマルチワールドで遊べる、複数ゲーム対応のランダマイザー。",
        "Archipelago: el randomizer multijuego que permite jugar en multimundo con otros juegos.",
        "Archipelago: o randomizer multijogos que permite jogar em multimundo com outros jogos.",
        "Archipelago: рандомайзер для нескольких игр, позволяющий играть в мультимире с другими играми.",
        "Archipelago：跨游戏的随机器，可以与其他游戏一起进行多世界游戏。"),
})
ALLEMAND_ITALIEN.update({
    "info_bhdtool": (
        "BhdTool (eleval): Raumnamen und -verbindungen, das Türüberspringen im Tab Komfort und eine große Hilfe bei "
        "der Erfassung.",
        "BhdTool (eleval): nomi e collegamenti delle stanze, il salto delle porte della scheda Qualità della vita, e un grande "
        "aiuto per i rilevamenti."),
    "info_fluffyquack": (
        "FluffyQuack: der Sound des Labor-Aufzugs für das Türüberspringen (Mod Door Skip) und ARCtool, um die "
        "Archive des Spiels zu erkunden.",
        "FluffyQuack: il suono dell'ascensore del laboratorio per il salto delle porte (mod Door Skip), e ARCtool "
        "per esplorare gli archivi del gioco."),
    "info_inspiration": (
        "Inspiriert von Randomizern der Community: BioRand und der frühere Randomizer von Benn Powell. "
        "Danke an ihn: Schau dir DeadOS an, sein Spiel "
        "auf Steam.",
        "Ispirato ai randomizer della community: BioRand e il vecchio randomizer di Benn Powell. "
        "Grazie a lui: scopri DeadOS, il suo gioco su Steam."),
    "info_archipelago": (
        "Archipelago: der Multi-Game-Randomizer, mit dem man in einer Multiworld mit anderen Spielen spielt.",
        "Archipelago: il randomizer multigioco che permette di giocare in multimondo con altri giochi."),
})
T.update({
    "journal_emplacement": ("Ouvrir l'emplacement du journal", "Open the log's location", "ログの場所を開く",
                            "Abrir la ubicación del registro", "Abrir o local do registo",
                            "Открыть расположение журнала", "打开日志所在位置"),
})
ALLEMAND_ITALIEN.update({
    "journal_emplacement": ("Speicherort des Protokolls öffnen", "Apri il percorso del registro"),
})
T.update({
    "ap_yaml_emplacement": ("Ouvrir l'emplacement du .yaml", "Open the .yaml's location", ".yaml の場所を開く",
                            "Abrir la ubicación del .yaml", "Abrir o local do .yaml", "Открыть расположение .yaml",
                            "打开 .yaml 所在位置"),
    "ap_yaml_absent": ("Aucun fichier .yaml créé pour l'instant : clique d'abord sur « Créer mon fichier .yaml ».",
                       "No .yaml file created yet: first click “Create my .yaml file”.",
                       ".yaml ファイルはまだ作成されていません。先に「.yaml ファイルを作成」を押してください。",
                       "Todavía no se ha creado ningún archivo .yaml: primero pulsa «Crear mi archivo .yaml».",
                       "Ainda não foi criado nenhum ficheiro .yaml: clica primeiro em “Criar o meu ficheiro .yaml”.",
                       "Файл .yaml ещё не создан: сначала нажмите «Создать файл .yaml».",
                       "还没有创建 .yaml 文件：请先点击“创建我的 .yaml 文件”。"),
})
ALLEMAND_ITALIEN.update({
    "ap_yaml_emplacement": ("Speicherort der .yaml öffnen", "Apri il percorso del .yaml"),
    "ap_yaml_absent": ("Noch keine .yaml-Datei erstellt: Klicke zuerst auf „Meine .yaml-Datei erstellen“.",
                       "Nessun file .yaml creato per ora: clicca prima su «Crea il mio file .yaml»."),
})
T.update({
    "ap_nom_verrouille": (
        "Grisé car Archipelago est activé avec ce nom : clique sur « Désactiver » (étape 3) pour en changer.",
        "Greyed out because Archipelago is enabled with this name: click “Disable” (step 3) to change it.",
        "この名前で Archipelago が有効になっているため変更できません。変更するにはステップ 3 の「無効にする」を押してください。",
        "En gris porque Archipelago está activado con este nombre: pulsa «Desactivar» (paso 3) para cambiarlo.",
        "Desativado porque o Archipelago está ativado com este nome: clique em “Desativar” (passo 3) para mudá-lo.",
        "Недоступно, так как Archipelago включён с этим именем: нажмите «Отключить» (шаг 3), чтобы его изменить.",
        "Archipelago 已用此名称启用，因此不可更改：要更改，请点击第 3 步的“停用”。"),
})
ALLEMAND_ITALIEN.update({
    "ap_nom_verrouille": (
        "Ausgegraut, weil Archipelago mit diesem Namen aktiviert ist: Klicke auf „Deaktivieren“ (Schritt 3), um ihn zu ändern.",
        "Disattivato perché Archipelago è attivato con questo nome: clicca su «Disattiva» (passo 3) per cambiarlo."),
})
# ------------------------------------------------------------ Archipelago : toutes les difficultés de Chris (10/12/2026)
T.update({
    'ap_note_activer': ("« Activer » se connecte une fois pour installer la seed Archipelago dans le jeu (jeu fermé), puis enregistre la connexion : ensuite, un petit client sans fenêtre démarre avec le jeu et s'arrête avec lui. Tu peux fermer l'application. Commence avec Chris une partie dans la difficulté choisie pour le .yaml. « Désactiver » arrête ce démarrage automatique (installe ensuite une seed normale pour rejouer en solo).", '“Enable” connects once to install the Archipelago seed in the game (game closed), then saves the connection: from then on, a small windowless client starts with the game and stops with it. You can close the app. Start a game with Chris in the difficulty chosen for the .yaml. “Disable” stops this automatic start (then install a normal seed to play solo again).', '「有効にする」は一度接続して Archipelago のシードをゲームにインストールし（ゲームを閉じた状態で）、接続情報を保存します。以後、ウィンドウのない小さなクライアントがゲームと一緒に起動・終了します。アプリは閉じてかまいません。クリスで、.yaml に選んだ難易度のゲームを始めてください。「無効にする」で自動起動を止めます（その後、ソロで遊ぶには通常のシードをインストールしてください）。', '«Activar» se conecta una vez para instalar la semilla de Archipelago en el juego (con el juego cerrado) y guarda la conexión: después, un pequeño cliente sin ventana se inicia con el juego y se detiene con él. Puedes cerrar la aplicación. Empieza una partida con Chris en la dificultad elegida para el .yaml. «Desactivar» detiene este inicio automático (luego instala una semilla normal para volver a jugar en solitario).', "“Ativar” conecta uma vez para instalar a semente do Archipelago no jogo (com o jogo fechado) e salva a ligação: depois, um pequeno cliente sem janela inicia com o jogo e para junto com ele. Você pode fechar a aplicação. Comece uma partida com o Chris na dificuldade escolhida para o .yaml. “Desativar” interrompe esse início automático (depois instale uma semente normal para voltar a jogar sozinho).", '«Включить» один раз подключается, чтобы установить сид Archipelago в игру (игра закрыта), и сохраняет подключение: дальше маленький клиент без окна запускается и останавливается вместе с игрой. Приложение можно закрыть. Начните игру за Криса на сложности, выбранной для .yaml. «Отключить» убирает этот автозапуск (затем установите обычный сид, чтобы снова играть одному).', '「启用」会连接一次，把 Archipelago 种子安装到游戏中（游戏需关闭），并保存连接信息：之后，一个没有窗口的小客户端会随游戏启动和退出。你可以关闭本程序。用克里斯以 .yaml 中选择的难度开始游戏。「停用」会取消自动启动（之后安装普通种子即可回到单人游戏）。'),
    'ap_limites': ("Version de test : Chris uniquement, toutes difficultés (Normal et Difficile provisoires). DeathLink n'est pas encore actif, et les armes bonus ne font pas partie d'Archipelago.", 'Test version: Chris only, all difficulties (Normal and Hard provisional). DeathLink is not active yet, and the bonus weapons are not part of Archipelago.', 'テスト版：クリスのみ、全難易度（ノーマルとハードは暫定）。DeathLink はまだ動作せず、ボーナス武器は Archipelago に含まれません。', 'Versión de prueba: solo Chris, todas las dificultades (Normal y Difícil provisionales). DeathLink aún no funciona y las armas extra no forman parte de Archipelago.', "Versão de teste: só o Chris, todas as dificuldades (Normal e Difícil provisórias). O DeathLink ainda não funciona, e as armas bónus não fazem parte do Archipelago.", 'Тестовая версия: только Крис, все уровни сложности (Нормальный и Сложный — временные). DeathLink пока не работает, а бонусное оружие не входит в Archipelago.', '测试版：仅限克里斯，所有难度（普通和困难为暂定）。DeathLink 尚未生效，奖励武器不在 Archipelago 中。'),
    'ap_etape2': ("Le .yaml décrit ta partie pour le générateur. Il reprend les options choisies dans les onglets du mode solo : difficulté (et « Une fois de plus »), armes aléatoires, arme de départ, clés et objets d'énigme, lance-flammes, fusées éclairantes, serre dangereuse et autodéfense dès le départ. Indique ton nom de joueur, crée le fichier, puis envoie-le à l'hôte.", 'The .yaml describes your game for the generator. It uses the options chosen in the solo mode tabs: difficulty (and “Once Again”), random weapons, starting weapon, keys and puzzle items, flamethrower, flares, dangerous greenhouse and self-defense from the start. Enter your player name, create the file, then send it to the host.', '.yaml はジェネレーターにあなたのゲームを伝えるファイルです。ソロモードのタブで選んだオプション（難易度と「2周目」、ランダム武器、初期武器、鍵と謎解きアイテム、火炎放射器、照明弾、危険な温室、最初からの護身）がそのまま使われます。プレイヤー名を入力してファイルを作成し、ホストに送ってください。', 'El .yaml describe tu partida para el generador. Usa las opciones elegidas en las pestañas del modo solo: dificultad (y «Nueva partida+»), armas aleatorias, arma inicial, llaves y objetos de puzle, lanzallamas, bengalas, invernadero peligroso y autodefensa desde el inicio. Escribe tu nombre de jugador, crea el archivo y envíaselo al anfitrión.', "O .yaml descreve sua partida para o gerador. Ele usa as opções escolhidas nos separadores do modo solo: dificuldade (e “Novo jogo+”), armas aleatórias, arma inicial, chaves e itens de enigma, lança-chamas, sinalizadores, estufa perigosa e autodefesa desde o início. Informe seu nome de jogador, crie o ficheiro e envie-o ao anfitrião.", 'Файл .yaml описывает вашу игру для генератора. В него попадают параметры, выбранные на вкладках одиночного режима: сложность (и «Новая игра+»), случайное оружие, стартовое оружие, ключи и предметы для головоломок, огнемёт, сигнальные ракеты, опасная оранжерея и самооборона с начала игры. Введите имя игрока, создайте файл и отправьте его хосту.', '.yaml 文件向生成器描述你的游戏。它沿用单人模式各标签页中选择的选项：难度（及“二周目”）、随机武器、初始武器、钥匙和谜题物品、火焰喷射器、照明弹、危险温室以及开局自卫。填写玩家名，创建文件，然后发给房主。'),
})
ALLEMAND_ITALIEN.update({
    'ap_note_activer': ('„Aktivieren“ verbindet sich einmal, um den Archipelago-Seed ins Spiel zu installieren (Spiel geschlossen), und speichert die Verbindung: Danach startet ein kleiner Client ohne Fenster mit dem Spiel und endet mit ihm. Du kannst die App schließen. Beginne ein Spiel mit Chris in der für die .yaml gewählten Schwierigkeit. „Deaktivieren“ beendet diesen automatischen Start (installiere danach einen normalen Seed, um wieder solo zu spielen).', "«Attiva» si collega una volta per installare il seed di Archipelago nel gioco (a gioco chiuso) e salva la connessione: da quel momento un piccolo client senza finestra si avvia con il gioco e si chiude con lui. Puoi chiudere l'app. Inizia una partita con Chris nella difficoltà scelta per il .yaml. «Disattiva» ferma questo avvio automatico (poi installa un seed normale per tornare a giocare da solo)."),
    'ap_limites': ('Testversion: nur Chris, alle Schwierigkeitsgrade (Normal und Schwer vorläufig). DeathLink ist noch nicht aktiv, und die Bonuswaffen sind nicht Teil von Archipelago.', 'Versione di prova: solo Chris, tutte le difficoltà (Normale e Difficile provvisorie). Il DeathLink non è ancora attivo e le armi bonus non fanno parte di Archipelago.'),
    'ap_etape2': ('Die .yaml beschreibt dein Spiel für den Generator. Sie übernimmt die in den Tabs des Solomodus gewählten Optionen: Schwierigkeit (und „Neues Spiel+“), zufällige Waffen, Startwaffe, Schlüssel und Rätselgegenstände, Flammenwerfer, Leuchtfackeln, gefährliches Gewächshaus und Selbstverteidigung von Anfang an. Gib deinen Spielernamen ein, erstelle die Datei und schicke sie dem Host.', "Il .yaml descrive la tua partita per il generatore. Riprende le opzioni scelte nelle schede della modalità singola: difficoltà (e «Nuova partita+»), armi casuali, arma iniziale, chiavi e oggetti degli enigmi, lanciafiamme, razzi di segnalazione, serra pericolosa e autodifesa dall'inizio. Inserisci il tuo nome giocatore, crea il file e mandalo all'host."),
})
# ------------------------------------------------------------ Archipelago : Jill (10/12/2026)
T.update({
    'ap_limites': ("Version de test : Chris (toutes difficultés, Normal et Difficile provisoires) et Jill (Très facile). DeathLink n'est pas encore actif, et les armes bonus ne font pas partie d'Archipelago.", 'Test version: Chris (all difficulties, Normal and Hard provisional) and Jill (Very Easy). DeathLink is not active yet, and the bonus weapons are not part of Archipelago.', 'テスト版：クリス（全難易度、ノーマルとハードは暫定）とジル（ベリーイージー）。DeathLink はまだ動作せず、ボーナス武器は Archipelago に含まれません。', 'Versión de prueba: Chris (todas las dificultades, Normal y Difícil provisionales) y Jill (Muy fácil). DeathLink aún no funciona y las armas extra no forman parte de Archipelago.', "Versão de teste: Chris (todas as dificuldades, Normal e Difícil provisórias) e Jill (Muito fácil). O DeathLink ainda não funciona, e as armas bónus não fazem parte do Archipelago.", 'Тестовая версия: Крис (все уровни сложности, Нормальный и Сложный — временные) и Джилл (очень лёгкий). DeathLink пока не работает, а бонусное оружие не входит в Archipelago.', '测试版：克里斯（所有难度，普通和困难为暂定）和吉尔（非常简单）。DeathLink 尚未生效，奖励武器不在 Archipelago 中。'),
    'ap_note_activer': ("« Activer » se connecte une fois pour installer la seed Archipelago dans le jeu (jeu fermé), puis enregistre la connexion : ensuite, un petit client sans fenêtre démarre avec le jeu et s'arrête avec lui. Tu peux fermer l'application. Commence une partie avec le personnage et la difficulté choisis pour le .yaml. « Désactiver » arrête ce démarrage automatique (installe ensuite une seed normale pour rejouer en solo).", '“Enable” connects once to install the Archipelago seed in the game (game closed), then saves the connection: from then on, a small windowless client starts with the game and stops with it. You can close the app. Start a game with the character and difficulty chosen for the .yaml. “Disable” stops this automatic start (then install a normal seed to play solo again).', '「有効にする」は一度接続して Archipelago のシードをゲームにインストールし（ゲームを閉じた状態で）、接続情報を保存します。以後、ウィンドウのない小さなクライアントがゲームと一緒に起動・終了します。アプリは閉じてかまいません。.yaml に選んだキャラクターと難易度でゲームを始めてください。「無効にする」で自動起動を止めます（その後、ソロで遊ぶには通常のシードをインストールしてください）。', '«Activar» se conecta una vez para instalar la semilla de Archipelago en el juego (con el juego cerrado) y guarda la conexión: después, un pequeño cliente sin ventana se inicia con el juego y se detiene con él. Puedes cerrar la aplicación. Empieza una partida con el personaje y la dificultad elegidos para el .yaml. «Desactivar» detiene este inicio automático (luego instala una semilla normal para volver a jugar en solitario).', "“Ativar” conecta uma vez para instalar a semente do Archipelago no jogo (com o jogo fechado) e salva a ligação: depois, um pequeno cliente sem janela inicia com o jogo e para junto com ele. Você pode fechar a aplicação. Comece uma partida com o personagem e a dificuldade escolhidos para o .yaml. “Desativar” interrompe esse início automático (depois instale uma semente normal para voltar a jogar sozinho).", '«Включить» один раз подключается, чтобы установить сид Archipelago в игру (игра закрыта), и сохраняет подключение: дальше маленький клиент без окна запускается и останавливается вместе с игрой. Приложение можно закрыть. Начните игру за персонажа и на сложности, выбранных для .yaml. «Отключить» убирает этот автозапуск (затем установите обычный сид, чтобы снова играть одному).', '「启用」会连接一次，把 Archipelago 种子安装到游戏中（游戏需关闭），并保存连接信息：之后，一个没有窗口的小客户端会随游戏启动和退出。你可以关闭本程序。以 .yaml 中选择的角色和难度开始游戏。「停用」会取消自动启动（之后安装普通种子即可回到单人游戏）。'),
    'ap_etape2': ("Le .yaml décrit ta partie pour le générateur. Il reprend les options choisies dans les onglets du mode solo : personnage, difficulté (et « Une fois de plus »), armes aléatoires, arme de départ, clés et objets d'énigme, lance-flammes, fusées éclairantes, serre dangereuse et autodéfense dès le départ. Indique ton nom de joueur, crée le fichier, puis envoie-le à l'hôte.", 'The .yaml describes your game for the generator. It uses the options chosen in the solo mode tabs: character, difficulty (and “Once Again”), random weapons, starting weapon, keys and puzzle items, flamethrower, flares, dangerous greenhouse and self-defense from the start. Enter your player name, create the file, then send it to the host.', '.yaml はジェネレーターにあなたのゲームを伝えるファイルです。ソロモードのタブで選んだオプション（キャラクター、難易度と「2周目」、ランダム武器、初期武器、鍵と謎解きアイテム、火炎放射器、照明弾、危険な温室、最初からの護身）がそのまま使われます。プレイヤー名を入力してファイルを作成し、ホストに送ってください。', 'El .yaml describe tu partida para el generador. Usa las opciones elegidas en las pestañas del modo solo: personaje, dificultad (y «Nueva partida+»), armas aleatorias, arma inicial, llaves y objetos de puzle, lanzallamas, bengalas, invernadero peligroso y autodefensa desde el inicio. Escribe tu nombre de jugador, crea el archivo y envíaselo al anfitrión.', "O .yaml descreve sua partida para o gerador. Ele usa as opções escolhidas nos separadores do modo solo: personagem, dificuldade (e “Novo jogo+”), armas aleatórias, arma inicial, chaves e itens de enigma, lança-chamas, sinalizadores, estufa perigosa e autodefesa desde o início. Informe seu nome de jogador, crie o ficheiro e envie-o ao anfitrião.", 'Файл .yaml описывает вашу игру для генератора. В него попадают параметры, выбранные на вкладках одиночного режима: персонаж, сложность (и «Новая игра+»), случайное оружие, стартовое оружие, ключи и предметы для головоломок, огнемёт, сигнальные ракеты, опасная оранжерея и самооборона с начала игры. Введите имя игрока, создайте файл и отправьте его хосту.', '.yaml 文件向生成器描述你的游戏。它沿用单人模式各标签页中选择的选项：角色、难度（及“二周目”）、随机武器、初始武器、钥匙和谜题物品、火焰喷射器、照明弹、危险温室以及开局自卫。填写玩家名，创建文件，然后发给房主。'),
})
ALLEMAND_ITALIEN.update({
    'ap_limites': ('Testversion: Chris (alle Schwierigkeitsgrade, Normal und Schwer vorläufig) und Jill (Sehr leicht). DeathLink ist noch nicht aktiv, und die Bonuswaffen sind nicht Teil von Archipelago.', 'Versione di prova: Chris (tutte le difficoltà, Normale e Difficile provvisorie) e Jill (Molto facile). Il DeathLink non è ancora attivo e le armi bonus non fanno parte di Archipelago.'),
    'ap_note_activer': ('„Aktivieren“ verbindet sich einmal, um den Archipelago-Seed ins Spiel zu installieren (Spiel geschlossen), und speichert die Verbindung: Danach startet ein kleiner Client ohne Fenster mit dem Spiel und endet mit ihm. Du kannst die App schließen. Beginne ein Spiel mit der für die .yaml gewählten Figur und Schwierigkeit. „Deaktivieren“ beendet diesen automatischen Start (installiere danach einen normalen Seed, um wieder solo zu spielen).', "«Attiva» si collega una volta per installare il seed di Archipelago nel gioco (a gioco chiuso) e salva la connessione: da quel momento un piccolo client senza finestra si avvia con il gioco e si chiude con lui. Puoi chiudere l'app. Inizia una partita con il personaggio e la difficoltà scelti per il .yaml. «Disattiva» ferma questo avvio automatico (poi installa un seed normale per tornare a giocare da solo)."),
    'ap_etape2': ('Die .yaml beschreibt dein Spiel für den Generator. Sie übernimmt die in den Tabs des Solomodus gewählten Optionen: Figur, Schwierigkeit (und „Neues Spiel+“), zufällige Waffen, Startwaffe, Schlüssel und Rätselgegenstände, Flammenwerfer, Leuchtfackeln, gefährliches Gewächshaus und Selbstverteidigung von Anfang an. Gib deinen Spielernamen ein, erstelle die Datei und schicke sie dem Host.', "Il .yaml descrive la tua partita per il generatore. Riprende le opzioni scelte nelle schede della modalità singola: personaggio, difficoltà (e «Nuova partita+»), armi casuali, arma iniziale, chiavi e oggetti degli enigmi, lanciafiamme, razzi di segnalazione, serra pericolosa e autodifesa dall'inizio. Inserisci il tuo nome giocatore, crea il file e mandalo all'host."),
})
# ------------------------------------------------------------ Archipelago : Jill Normal / Difficile (10/12/2026)
T.update({
    'ap_limites': ("Version de test : Chris (toutes difficultés, Normal et Difficile provisoires) et Jill (Très facile ; Normal et Difficile provisoires). DeathLink n'est pas encore actif, et les armes bonus ne font pas partie d'Archipelago.", 'Test version: Chris (all difficulties, Normal and Hard provisional) and Jill (Very Easy; Normal and Hard provisional). DeathLink is not active yet, and the bonus weapons are not part of Archipelago.', 'テスト版：クリス（全難易度、ノーマルとハードは暫定）とジル（ベリーイージー、ノーマルとハードは暫定）。DeathLink はまだ動作せず、ボーナス武器は Archipelago に含まれません。', 'Versión de prueba: Chris (todas las dificultades, Normal y Difícil provisionales) y Jill (Muy fácil; Normal y Difícil provisionales). DeathLink aún no funciona y las armas extra no forman parte de Archipelago.', "Versão de teste: Chris (todas as dificuldades, Normal e Difícil provisórias) e Jill (Muito fácil; Normal e Difícil provisórias). O DeathLink ainda não funciona, e as armas bónus não fazem parte do Archipelago.", 'Тестовая версия: Крис (все уровни сложности, Нормальный и Сложный — временные) и Джилл (очень лёгкий; Нормальный и Сложный — временные). DeathLink пока не работает, а бонусное оружие не входит в Archipelago.', '测试版：克里斯（所有难度，普通和困难为暂定）和吉尔（非常简单；普通和困难为暂定）。DeathLink 尚未生效，奖励武器不在 Archipelago 中。'),
})
ALLEMAND_ITALIEN.update({
    'ap_limites': ('Testversion: Chris (alle Schwierigkeitsgrade, Normal und Schwer vorläufig) und Jill (Sehr leicht; Normal und Schwer vorläufig). DeathLink ist noch nicht aktiv, und die Bonuswaffen sind nicht Teil von Archipelago.', 'Versione di prova: Chris (tutte le difficoltà, Normale e Difficile provvisorie) e Jill (Molto facile; Normale e Difficile provvisorie). Il DeathLink non è ancora attivo e le armi bonus non fanno parte di Archipelago.'),
})
# ------------------------------------------------------------ onglet Archipelago refait en sous-onglets (10/12/2026)
T.update({
    'ap_onglet_jouer': ("Jouer", "Play", "プレイ", "Jugar", "Jogar", "Играть", "游玩"),
    'ap_onglet_preparer': ("Préparer apworld / yaml", "Prepare apworld / yaml", "apworld / yaml の準備",
                           "Preparar apworld / yaml", "Preparar apworld / yaml", "Подготовка apworld / yaml",
                           "准备 apworld / yaml"),
    'ap_onglet_en_jeu': ("En jeu", "In game", "ゲーム内", "En el juego", "No jogo", "В игре", "游戏中"),
    'ap_carte_monde': ("1  ·  Le monde du jeu (.apworld)", "1  ·  The game's world (.apworld)",
                       "1  ·  ゲームのワールド（.apworld）", "1  ·  El mundo del juego (.apworld)",
                       "1  ·  O mundo do jogo (.apworld)", "1  ·  Мир игры (.apworld)", "1  ·  游戏世界（.apworld）"),
    'ap_carte_yaml': ("2  ·  Ton fichier .yaml", "2  ·  Your .yaml file", "2  ·  あなたの .yaml ファイル",
                      "2  ·  Tu archivo .yaml", "2  ·  O teu ficheiro .yaml", "2  ·  Ваш файл .yaml", "2  ·  你的 .yaml 文件"),
    'ap_carte_limites': ("Limites de la version de test", "Test version limits", "テスト版の制限",
                         "Límites de la versión de prueba", "Limites da versão de teste",
                         "Ограничения тестовой версии", "测试版的限制"),
    'ap_prep_monde': (
        "Seule la personne qui génère la partie en a besoin (souvent l'hôte). Le bouton l'installe dans "
        "Archipelago (version 0.6.8 ou plus).",
        "Only the person who generates the game needs it (often the host). The button installs it into "
        "Archipelago (version 0.6.8 or newer).",
        "必要なのはゲームを生成する人（多くはホスト）だけです。ボタンで Archipelago（0.6.8 以降）にインストールします。",
        "Solo la necesita quien genera la partida (a menudo el anfitrión). El botón la instala en Archipelago "
        "(versión 0.6.8 o superior).",
        "Só quem gera a partida precisa dele (muitas vezes o anfitrião). O botão instala-o no "
        "Archipelago (versão 0.6.8 ou mais recente).",
        "Нужен только тому, кто генерирует игру (обычно хосту). Кнопка устанавливает его в Archipelago "
        "(версия 0.6.8 или новее).",
        "只有生成游戏的人（通常是主持人）需要它。按钮会把它安装到 Archipelago（0.6.8 或更高版本）。"),
    'ap_prep_yaml': (
        "Il décrit ta partie : il reprend tes options des onglets du mode solo (personnage, difficulté, armes, "
        "clés…). Crée-le, puis envoie-le à l'hôte.",
        "It describes your game, using your options from the solo mode tabs (character, difficulty, weapons, "
        "keys…). Create it, then send it to the host.",
        "あなたのゲームの設定です。ソロモードのタブのオプション（キャラクター、難易度、武器、鍵など）を使います。"
        "作成して、ホストに送ってください。",
        "Describe tu partida con tus opciones de las pestañas del modo solo (personaje, dificultad, armas, "
        "llaves…). Créalo y envíaselo al anfitrión.",
        "Descreve a tua partida com as tuas opções dos separadores do modo solo (personagem, "
        "dificuldade, armas, chaves…). Cria-o e envia-o ao anfitrião.",
        "Он описывает вашу игру по настройкам вкладок одиночного режима (персонаж, сложность, оружие, "
        "ключи…). Создайте его и отправьте хосту.",
        "它描述你的游戏，沿用单人模式各标签页中的选项（角色、难度、武器、钥匙等）。创建后发给主持人。"),
    'ap_note_activer_court': (
        "« Activer » (en haut) installe la seed Archipelago dans le jeu (jeu fermé) et retient la connexion. "
        "Commence ensuite une partie avec le personnage et la difficulté de ton .yaml. « Désactiver » arrête tout : "
        "installe une seed normale pour rejouer en solo.",
        "\"Activate\" (at the top) installs the Archipelago seed into the game (game closed) and remembers the "
        "connection. Then start a game with the character and difficulty of your .yaml. \"Deactivate\" stops it "
        "all: install a normal seed to play solo again.",
        "「有効にする」（上部）でゲームに Archipelago のシードを入れ（ゲームは閉じておく）、接続を記憶します。"
        "その後、.yaml のキャラクターと難易度でゲームを始めてください。「無効にする」ですべて止まります。"
        "ソロに戻るには通常のシードを入れてください。",
        "«Activar» (arriba) instala la seed de Archipelago en el juego (con el juego cerrado) y recuerda la "
        "conexión. Luego empieza una partida con el personaje y la dificultad de tu .yaml. «Desactivar» lo detiene "
        "todo: instala una seed normal para volver al modo solo.",
        "\"Ativar\" (no topo) instala a seed do Archipelago no jogo (com o jogo fechado) e lembra-se "
        "da ligação. Depois começa uma partida com a personagem e a dificuldade do teu .yaml. "
        "\"Desativar\" para tudo: instala uma seed normal para voltares ao modo solo.",
        "«Включить» (вверху) устанавливает сид Archipelago в игру (игра закрыта) и запоминает подключение. "
        "Затем начните игру с персонажем и сложностью из вашего .yaml. «Выключить» всё останавливает: "
        "установите обычный сид, чтобы снова играть одному.",
        "“启用”（顶部）会把 Archipelago 种子装入游戏（游戏需关闭）并记住连接。然后用 .yaml 中的角色和难度开始游戏。"
        "“停用”会停止一切：安装普通种子即可回到单人模式。"),
    'ap_nom_verrouille': (
        "Grisé car Archipelago est activé avec ce nom : clique sur « Désactiver » pour en changer.",
        "Greyed out because Archipelago is activated with this name: click \"Disable\" to change it.",
        "この名前で Archipelago が有効なため変更できません。変更するには「無効にする」を押してください。",
        "En gris porque Archipelago está activado con este nombre: pulsa «Desactivar» para cambiarlo.",
        "A cinzento porque o Archipelago está ativado com este nome: clica em \"Desativar\" para o mudares.",
        "Недоступно, потому что Archipelago включён с этим именем: нажмите «Отключить», чтобы изменить.",
        "已以此名称启用 Archipelago，因此不可更改：点击“停用”即可修改。"),
    'ap_malle_rappel': (
        "Les objets reçus arrivent dans la malle, que tu peux ouvrir n'importe où avec {clavier} (clavier) ou "
        "{manette} (manette), tant que tu n'as pas trouvé de vraie malle.",
        "Received items arrive in the item box, which you can open anywhere with {clavier} (keyboard) or "
        "{manette} (controller), as long as you have not found a real item box.",
        "受け取ったアイテムはアイテムボックスに届きます。本物のアイテムボックスを見つけるまでは、{clavier}"
        "（キーボード）または {manette}（コントローラー）でどこでも開けます。",
        "Los objetos recibidos llegan al baúl, que puedes abrir en cualquier sitio con {clavier} (teclado) o "
        "{manette} (mando), mientras no hayas encontrado un baúl de verdad.",
        "Os itens recebidos chegam ao baú, que podes abrir em qualquer lado com {clavier} "
        "(teclado) ou {manette} (comando), enquanto não tiveres encontrado um baú de verdade.",
        "Полученные предметы попадают в сундук, который можно открыть где угодно клавишей {clavier} "
        "(клавиатура) или {manette} (геймпад), пока вы не нашли настоящий сундук.",
        "收到的物品会进入道具箱。在找到真正的道具箱之前，可以随时按 {clavier}（键盘）或 {manette}（手柄）打开它。"),
    'ap_malle_plus': (
        "→  Comment marche la malle, et changer les touches : onglet « En jeu »",
        "→  How the item box works, and changing the keys: \"In game\" tab",
        "→  アイテムボックスの仕組みとキーの変更：「ゲーム内」タブ",
        "→  Cómo funciona el baúl y cambiar las teclas: pestaña «En el juego»",
        "→  Como o baú funciona e como mudar as teclas: separador \"No jogo\"",
        "→  Как работает сундук и как сменить клавиши: вкладка «В игре»",
        "→  道具箱如何使用、更改按键：见“游戏中”标签页"),
    'ap_malle_touches2': (
        "Ouvrir la malle n'importe où :   {clavier} (clavier)   ·   {manette} (manette)",
        "Open the item box anywhere:   {clavier} (keyboard)   ·   {manette} (controller)",
        "どこでもアイテムボックスを開く：   {clavier}（キーボード）   ·   {manette}（コントローラー）",
        "Abrir el baúl en cualquier sitio:   {clavier} (teclado)   ·   {manette} (mando)",
        "Abrir o baú em qualquer lado:   {clavier} (teclado)   ·   {manette} (comando)",
        "Открыть сундук где угодно:   {clavier} (клавиатура)   ·   {manette} (геймпад)",
        "随处打开道具箱：   {clavier}（键盘）   ·   {manette}（手柄）"),
    'ap_malle_comment': (
        "Les objets envoyés par les autres joueurs arrivent dans la malle. Au début de la partie, aucune malle "
        "n'est accessible : dès ton premier objet Archipelago reçu, {clavier} (clavier) ou {manette} (manette) "
        "ouvre donc la malle n'importe où, sauf pendant une cinématique ou un passage de porte. Dès que tu entres "
        "dans une pièce qui a une vraie malle, la malle à distance est désactivée pour le reste de la partie (un "
        "message le dit en jeu) : sers-toi alors des vraies malles. Si la malle et l'inventaire sont pleins, "
        "l'objet reçu attend une place libre.",
        "Items sent by other players arrive in the item box. At the start of the game no item box can be reached: "
        "as soon as you receive your first Archipelago item, {clavier} (keyboard) or {manette} (controller) opens "
        "the item box anywhere, except during a cutscene or a door transition. As soon as you enter a room that "
        "has a real item box, the remote item box is turned off for the rest of the game (an in-game message says "
        "so): use the real item boxes from then on. If the item box and the inventory are full, the received item "
        "waits for a free slot.",
        "ほかのプレイヤーから届いたアイテムはアイテムボックスに入ります。序盤はどのアイテムボックスにも行けないので、"
        "最初の Archipelago アイテムを受け取ると、{clavier}（キーボード）または {manette}（コントローラー）で"
        "どこでも開けます（ムービー中や扉の移動中を除く）。本物のアイテムボックスがある部屋に入ると、"
        "このどこでもアイテムボックスはそのゲームの間ずっと無効になります（ゲーム内に表示されます）。"
        "以後は本物のアイテムボックスを使ってください。ボックスもインベントリも満杯なら、"
        "受け取ったアイテムは空きができるまで待ちます。",
        "Los objetos enviados por los demás jugadores llegan al baúl. Al principio de la partida no se puede "
        "llegar a ningún baúl: en cuanto recibes tu primer objeto de Archipelago, {clavier} (teclado) o {manette} "
        "(mando) abre el baúl en cualquier sitio, salvo durante una cinemática o al cruzar una puerta. En cuanto "
        "entras en una sala con un baúl de verdad, el baúl a distancia se desactiva el resto de la partida (un "
        "mensaje lo indica en el juego): usa entonces los baúles de verdad. Si el baúl y el inventario están "
        "llenos, el objeto recibido espera un hueco libre.",
        "Os itens enviados pelos outros jogadores chegam ao baú. No início da partida nenhum baú "
        "está ao alcance: assim que recebes o teu primeiro item do Archipelago, {clavier} "
        "(teclado) ou {manette} (comando) abre o baú em qualquer lado, exceto durante uma cena ou "
        "ao passar por uma porta. Assim que entras numa sala com um baú de verdade, o baú à "
        "distância é desativado até ao fim da partida (uma mensagem avisa no jogo): usa então os "
        "baús de verdade. Se o baú e o inventário estiverem cheios, o item recebido espera por um "
        "espaço livre.",
        "Предметы от других игроков попадают в сундук. В начале игры ни один сундук недоступен: как только вы "
        "получите первый предмет Archipelago, {clavier} (клавиатура) или {manette} (геймпад) открывает сундук "
        "где угодно, кроме катсцен и прохода через дверь. Как только вы войдёте в комнату с настоящим сундуком, "
        "сундук на расстоянии отключается до конца игры (об этом скажет сообщение в игре): дальше пользуйтесь "
        "настоящими сундуками. Если сундук и инвентарь заполнены, полученный предмет ждёт свободного места.",
        "其他玩家送来的物品会进入道具箱。游戏开始时无法到达任何道具箱：收到第一个 Archipelago 物品后，按 "
        "{clavier}（键盘）或 {manette}（手柄）即可随处打开道具箱（过场动画和开门过程中除外）。一旦进入有真正道具箱的"
        "房间，远程道具箱会在本局剩余时间内停用（游戏内会有提示）：之后请使用真正的道具箱。如果道具箱和物品栏都满了，"
        "收到的物品会等待空位。"),
    'ap_touches_titre': ("Changer les touches", "Change the keys", "キーの変更", "Cambiar las teclas",
                         "Mudar as teclas", "Сменить клавиши", "更改按键"),
    'ap_touche_clavier': ("Clavier", "Keyboard", "キーボード", "Teclado", "Teclado", "Клавиатура", "键盘"),
    'ap_touche_manette': ("Manette", "Controller", "コントローラー", "Mando", "Comando", "Геймпад", "手柄"),
    'ap_touches_note': (
        "Clique sur la touche du clavier puis appuie sur la nouvelle ; choisis un ou deux boutons de manette. "
        "Pris en compte au prochain lancement du jeu (change-les jeu fermé).",
        "Click the keyboard key, then press the new one; pick one or two controller buttons. Applied the next "
        "time the game starts (change them with the game closed).",
        "キーボードのボタンを押してから新しいキーを押してください。コントローラーは 1 つか 2 つのボタンを選びます。"
        "次にゲームを起動したときに反映されます（ゲームを閉じて変更してください）。",
        "Haz clic en la tecla del teclado y pulsa la nueva; elige uno o dos botones del mando. Se aplica la "
        "próxima vez que se inicie el juego (cámbialas con el juego cerrado).",
        "Clica na tecla do teclado e prime a nova; escolhe um ou dois botões do comando. Vale a "
        "partir da próxima vez que o jogo abrir (muda com o jogo fechado).",
        "Нажмите на кнопку клавиатуры, затем нажмите новую клавишу; выберите одну или две кнопки геймпада. "
        "Применится при следующем запуске игры (меняйте при закрытой игре).",
        "点击键盘按钮后按下新按键；手柄可选一个或两个按钮。下次启动游戏时生效（请在游戏关闭时修改）。"),
    'ap_touches_enregistrees': (
        "Enregistré : pris en compte au prochain lancement du jeu.", "Saved: applied the next time the game starts.",
        "保存しました：次にゲームを起動したときに反映されます。",
        "Guardado: se aplica la próxima vez que se inicie el juego.",
        "Guardado: vale a partir da próxima vez que o jogo abrir.",
        "Сохранено: применится при следующем запуске игры.", "已保存：下次启动游戏时生效。"),
    'ap_touche_attente': (
        "Appuie sur la nouvelle touche… (Échap : annuler)", "Press the new key… (Esc: cancel)",
        "新しいキーを押してください…（Esc：キャンセル）", "Pulsa la nueva tecla… (Esc: cancelar)",
        "Prime a nova tecla… (Esc: cancelar)", "Нажмите новую клавишу… (Esc — отмена)",
        "请按下新按键…（Esc：取消）"),
    'ap_touche_invalide': (
        "Touche non prise en charge : choisis une lettre, un chiffre, F1 à F12 ou une touche comme Espace ou Tab.",
        "Key not supported: pick a letter, a digit, F1 to F12 or a key such as Space or Tab.",
        "このキーは使えません。英字、数字、F1〜F12、またはスペースや Tab などのキーを選んでください。",
        "Tecla no admitida: elige una letra, un número, F1 a F12 o una tecla como Espacio o Tab.",
        "Tecla não suportada: escolhe uma letra, um número, F1 a F12 ou uma tecla como Espaço ou Tab.",
        "Клавиша не поддерживается: выберите латинскую букву, цифру, F1–F12 или клавишу вроде Пробела или Tab.",
        "不支持此按键：请选择字母、数字、F1–F12，或空格、Tab 等按键。"),
    'ap_touches_identiques': (
        "Choisis deux boutons différents.", "Pick two different buttons.", "異なる 2 つのボタンを選んでください。",
        "Elige dos botones distintos.", "Escolhe dois botões diferentes.", "Выберите две разные кнопки.",
        "请选择两个不同的按钮。"),
})
ALLEMAND_ITALIEN.update({
    'ap_onglet_jouer': ("Spielen", "Gioca"),
    'ap_onglet_preparer': ("apworld / yaml vorbereiten", "Prepara apworld / yaml"),
    'ap_onglet_en_jeu': ("Im Spiel", "In gioco"),
    'ap_carte_monde': ("1  ·  Die Spielwelt (.apworld)", "1  ·  Il mondo del gioco (.apworld)"),
    'ap_carte_yaml': ("2  ·  Deine .yaml-Datei", "2  ·  Il tuo file .yaml"),
    'ap_carte_limites': ("Grenzen der Testversion", "Limiti della versione di prova"),
    'ap_prep_monde': (
        "Nur wer das Spiel generiert, braucht sie (oft der Host). Der Knopf installiert sie in Archipelago "
        "(Version 0.6.8 oder neuer).",
        "Serve solo a chi genera la partita (spesso l'host). Il pulsante lo installa in Archipelago "
        "(versione 0.6.8 o successiva)."),
    'ap_prep_yaml': (
        "Sie beschreibt dein Spiel mit deinen Optionen aus den Tabs des Solomodus (Figur, Schwierigkeit, Waffen, "
        "Schlüssel…). Erstelle sie und schicke sie dem Host.",
        "Descrive la tua partita con le opzioni delle schede della modalità singola (personaggio, difficoltà, "
        "armi, chiavi…). Crealo e invialo all'host."),
    'ap_note_activer_court': (
        "„Aktivieren“ (oben) installiert den Archipelago-Seed ins Spiel (Spiel geschlossen) und merkt sich die "
        "Verbindung. Starte dann ein Spiel mit Figur und Schwierigkeit deiner .yaml. „Deaktivieren“ beendet alles: "
        "installiere einen normalen Seed, um wieder allein zu spielen.",
        "«Attiva» (in alto) installa il seed Archipelago nel gioco (a gioco chiuso) e ricorda la connessione. "
        "Poi inizia una partita con il personaggio e la difficoltà del tuo .yaml. «Disattiva» ferma tutto: "
        "installa un seed normale per tornare a giocare da solo."),
    'ap_nom_verrouille': (
        "Ausgegraut, weil Archipelago mit diesem Namen aktiviert ist: Klicke auf „Deaktivieren“, um ihn zu "
        "ändern.",
        "Disattivato perché Archipelago è attivato con questo nome: clicca su «Disattiva» per cambiarlo."),
    'ap_malle_rappel': (
        "Empfangene Gegenstände kommen in die Kiste, die du überall mit {clavier} (Tastatur) oder {manette} "
        "(Controller) öffnen kannst, solange du keine echte Kiste gefunden hast.",
        "Gli oggetti ricevuti arrivano nel baule, che puoi aprire ovunque con {clavier} (tastiera) o {manette} "
        "(controller), finché non hai trovato un baule vero."),
    'ap_malle_plus': ("→  Wie die Kiste funktioniert und Tasten ändern: Tab „Im Spiel“",
                      "→  Come funziona il baule e cambiare i tasti: scheda «In gioco»"),
    'ap_malle_touches2': ("Kiste überall öffnen:   {clavier} (Tastatur)   ·   {manette} (Controller)",
                          "Aprire il baule ovunque:   {clavier} (tastiera)   ·   {manette} (controller)"),
    'ap_malle_comment': (
        "Gegenstände anderer Spieler kommen in die Kiste. Zu Spielbeginn ist keine Kiste erreichbar: Sobald du "
        "deinen ersten Archipelago-Gegenstand erhältst, öffnet {clavier} (Tastatur) oder {manette} (Controller) "
        "die Kiste überall, außer während einer Zwischensequenz oder eines Türübergangs. Sobald du einen Raum mit "
        "einer echten Kiste betrittst, ist die Kiste aus der Ferne für den Rest des Spiels aus (eine Meldung im "
        "Spiel sagt es): Nutze dann die echten Kisten. Sind Kiste und Inventar voll, wartet der Gegenstand auf "
        "einen freien Platz.",
        "Gli oggetti inviati dagli altri giocatori arrivano nel baule. All'inizio della partita nessun baule è "
        "raggiungibile: appena ricevi il tuo primo oggetto Archipelago, {clavier} (tastiera) o {manette} "
        "(controller) apre il baule ovunque, tranne durante una scena o il passaggio di una porta. Appena entri in "
        "una stanza con un baule vero, il baule a distanza si disattiva per il resto della partita (un messaggio "
        "lo dice in gioco): usa allora i bauli veri. Se baule e inventario sono pieni, l'oggetto ricevuto aspetta "
        "un posto libero."),
    'ap_touches_titre': ("Tasten ändern", "Cambiare i tasti"),
    'ap_touche_clavier': ("Tastatur", "Tastiera"),
    'ap_touche_manette': ("Controller", "Controller"),
    'ap_touches_note': (
        "Klicke auf die Tastatur-Taste und drücke dann die neue; wähle einen oder zwei Controller-Knöpfe. Gilt "
        "ab dem nächsten Spielstart (bei geschlossenem Spiel ändern).",
        "Clicca sul tasto della tastiera e premi quello nuovo; scegli uno o due pulsanti del controller. Vale dal "
        "prossimo avvio del gioco (cambiali a gioco chiuso)."),
    'ap_touches_enregistrees': ("Gespeichert: gilt ab dem nächsten Spielstart.",
                                "Salvato: vale dal prossimo avvio del gioco."),
    'ap_touche_attente': ("Drücke die neue Taste… (Esc: abbrechen)", "Premi il nuovo tasto… (Esc: annulla)"),
    'ap_touche_invalide': (
        "Taste nicht unterstützt: Wähle einen Buchstaben, eine Ziffer, F1 bis F12 oder eine Taste wie Leertaste "
        "oder Tab.",
        "Tasto non supportato: scegli una lettera, una cifra, da F1 a F12 o un tasto come Spazio o Tab."),
    'ap_touches_identiques': ("Wähle zwei verschiedene Knöpfe.", "Scegli due pulsanti diversi."),
})
# ------------------------------------------------------------ « Ce qui change en jeu » : vrais noms, batterie de Jill (10/12/2026)
T.update({
    'ap_point_objets': (
        "Objets Archipelago : les objets des autres joueurs ont la forme du logo Archipelago. Au ramassage, le jeu "
        "affiche leur vrai nom et leur propriétaire (ex. « Map Bombs (Nefer) ») ; ils ne prennent jamais de case "
        "et partent tout de suite chez leur propriétaire.",
        "Archipelago items: other players' items look like the Archipelago logo. When you pick one up, the game "
        "shows its real name and owner (e.g. \u201cMap Bombs (Nefer)\u201d); they never take a slot and go "
        "straight to their owner.",
        "Archipelago アイテム：ほかのプレイヤーのアイテムは Archipelago のロゴの形をしています。拾うと本当の名前と"
        "持ち主が表示され（例：「Map Bombs (Nefer)」）、枠を使わずにすぐ持ち主に送られます。",
        "Objetos de Archipelago: los objetos de otros jugadores tienen la forma del logo de Archipelago. Al "
        "recogerlos, el juego muestra su nombre real y su dueño (p. ej. «Map Bombs (Nefer)»); nunca ocupan un "
        "hueco y van directos a su dueño.",
        "Itens do Archipelago: os itens de outros jogadores têm a forma do logótipo do "
        "Archipelago. Ao apanhá-los, o jogo mostra o nome real e o dono (ex.: “Map Bombs "
        "(Nefer)”); nunca ocupam espaço e vão diretos para o dono.",
        "Предметы Archipelago: предметы других игроков выглядят как логотип Archipelago. При подборе игра "
        "показывает их настоящее название и владельца (например, «Map Bombs (Nefer)»); они не занимают ячейку и "
        "сразу уходят владельцу.",
        "Archipelago 物品：其他玩家的物品外形是 Archipelago 的标志。拾取时游戏会显示它的真实名称和主人（例如"
        "“Map Bombs (Nefer)”）；它们不占格子，会直接送到主人那里。"),
    'ap_point_defense': (
        "Objets de défense : les poignards, grenades aveuglantes et batteries au lithium reçus vont directement "
        "dans l'Arsenal tactique, comme au ramassage.",
        "Defense items: received daggers, flash grenades and lithium batteries go straight into the tactical "
        "arsenal, as when you pick them up.",
        "防御アイテム：受け取ったダガー、閃光手榴弾、リチウムバッテリーは、拾ったときと同じように直接"
        "タクティカルアーセナルに入ります。",
        "Objetos de defensa: las dagas, granadas cegadoras y baterías de litio recibidas van directamente al "
        "arsenal táctico, como al recogerlas.",
        "Itens de defesa: os punhais, granadas de luz e baterias de lítio recebidos vão diretos "
        "para o arsenal tático, como ao apanhá-los.",
        "Предметы самообороны: полученные кинжалы, светошумовые гранаты и литиевые батареи сразу попадают в "
        "тактический арсенал, как при подборе.",
        "防御物品：收到的匕首、闪光弹和锂电池会像拾取时一样直接进入战术军械库。"),
})
ALLEMAND_ITALIEN.update({
    'ap_point_objets': (
        "Archipelago-Gegenstände: Die Gegenstände anderer Spieler haben die Form des Archipelago-Logos. Beim "
        "Aufheben zeigt das Spiel ihren echten Namen und Besitzer (z. B. „Map Bombs (Nefer)“); sie belegen nie "
        "einen Platz und gehen sofort an ihren Besitzer.",
        "Oggetti Archipelago: gli oggetti degli altri giocatori hanno la forma del logo Archipelago. Quando li "
        "raccogli, il gioco mostra il loro vero nome e il proprietario (es. «Map Bombs (Nefer)»); non occupano "
        "mai uno slot e vanno subito al proprietario."),
    'ap_point_defense': (
        "Verteidigungsgegenstände: Erhaltene Dolche, Blendgranaten und Lithiumbatterien kommen direkt ins "
        "taktische Arsenal, wie beim Aufheben.",
        "Oggetti di difesa: i pugnali, le granate accecanti e le batterie al litio ricevuti vanno direttamente "
        "nell'arsenale tattico, come quando li raccogli."),
})
# DeathLink (11/12/2026)
T.update({
    "ap_deathlink": ("DeathLink : si un joueur meurt, tout le monde meurt", "DeathLink: when a player dies, everyone dies",
                     "DeathLink：誰かが死ぬと全員が死ぬ", "DeathLink: si un jugador muere, mueren todos",
                     "DeathLink: se um jogador morre, todos morrem", "DeathLink: если один игрок умирает, умирают все",
                     "DeathLink：一名玩家死亡，所有人都会死亡"),
    "ap_deathlink_actif": ("DeathLink activé : ta mort est envoyée aux autres joueurs, et la leur te tue.",
                           "DeathLink on: your deaths are sent to the other players, and theirs kill you.",
                           "DeathLink 有効：自分の死はほかのプレイヤーに送られ、ほかのプレイヤーの死で自分も死ぬ。",
                           "DeathLink activado: tu muerte se envía a los demás jugadores, y la suya te mata.",
                           "DeathLink ativado: a tua morte é enviada aos outros jogadores, e a deles mata-te.",
                           "DeathLink включён: твоя смерть отправляется другим игрокам, а их смерть убивает тебя.",
                           "DeathLink 已开启：你的死亡会发送给其他玩家，他们的死亡也会让你死亡。"),
    "ap_mort_envoyee": ("Tu es mort : DeathLink envoyé aux autres joueurs.",
                        "You died: DeathLink sent to the other players.",
                        "死亡：DeathLink をほかのプレイヤーに送信した。",
                        "Has muerto: DeathLink enviado a los demás jugadores.",
                        "Morreste: DeathLink enviado aos outros jogadores.",
                        "Ты умер: DeathLink отправлен другим игрокам.",
                        "你死了：已向其他玩家发送 DeathLink。"),
    "ap_mort_recue": ("DeathLink : {qui} est mort, ton personnage meurt aussi.",
                      "DeathLink: {qui} died, your character dies too.",
                      "DeathLink：{qui} が死んだため、自分のキャラクターも死ぬ。",
                      "DeathLink: {qui} ha muerto, tu personaje también muere.",
                      "DeathLink: {qui} morreu, a tua personagem também morre.",
                      "DeathLink: {qui} умер, твой персонаж тоже умирает.",
                      "DeathLink：{qui} 死了，你的角色也会死亡。"),
    "ap_jeu_mort_envoyee": ("DeathLink : ta mort emporte les autres joueurs !",
                            "DeathLink: your death takes the other players with you!",
                            "DeathLink：ほかのプレイヤーも道連れだ！",
                            "DeathLink: ¡tu muerte se lleva a los demás jugadores!",
                            "DeathLink: sua morte leva os outros jogadores junto!",
                            "DeathLink: твоя смерть забирает с собой других игроков!",
                            "DeathLink：你的死亡带走了其他玩家！"),
    "ap_jeu_mort_recue": ("DeathLink : {qui} est mort… toi aussi !", "DeathLink: {qui} died… and so do you!",
                          "DeathLink：{qui} が死んだ……自分も道連れだ！", "DeathLink: {qui} ha muerto… ¡y tú también!",
                          "DeathLink: {qui} morreu… e você também!", "DeathLink: {qui} умер… и ты тоже!",
                          "DeathLink：{qui} 死了……你也一样！"),
    # phrases de mort tirées au hasard (16/12/2026, choisies par Jojo) : une phrase par ligne, même nombre dans
    # chaque langue ; « toi » : ta mort dans RE ; « autre » : n'importe quel jeu ; « autre_re » : joueur aussi sur RE
    'ap_jeu_morts_toi': ("Le manoir a gagné… et il a emporté tes amis avec toi.\nIl fallait prendre l'herbe verte. Trop tard pour tout le monde.\nFélicitations : tu viens de tuer tout le monde.\nTa mort a fait un effet domino.\nMessage pour l'équipe : désolé.",
        'The mansion won… and it took your friends with you.\nYou should have taken the green herb. Too late for everyone.\nCongratulations: you just killed everyone.\nYour death set off a domino effect.\nMessage to the team: sorry.',
        '洋館の勝ちだ……仲間も一緒に連れていかれた。\nグリーンハーブを使うべきだった。もう全員手遅れだ。\nおめでとう：全員を道連れにした。\nあなたの死がドミノ倒しを起こした。\nチームへのメッセージ：ごめん。',
        'La mansión ganó… y se llevó a tus amigos contigo.\nHabía que tomar la hierba verde. Demasiado tarde para todos.\nEnhorabuena: acabas de matar a todos.\nTu muerte provocó un efecto dominó.\nMensaje para el equipo: lo siento.',
        "A mansão venceu… e levou os teus amigos contigo.\nEra para teres usado a erva verde. Tarde demais para toda a gente.\nParabéns: acabaste de matar toda a gente.\nA tua morte causou um efeito dominó.\nRecado para a equipa: foi mal.",
        'Особняк победил… и забрал твоих друзей вместе с тобой.\nНадо было взять зелёную траву. Теперь поздно для всех.\nПоздравляем: ты только что убил всех.\nТвоя смерть вызвала эффект домино.\nСообщение для команды: простите.',
        '洋馆赢了……还把你的朋友们一起带走了。\n早该用绿色草药的。对所有人来说都太迟了。\n恭喜：你刚刚害死了所有人。\n你的死引发了多米诺效应。\n致队友：对不起。'),
    'ap_jeu_morts_autre': ("{qui} est mort. Solidarité oblige.\n{qui} a fait une erreur. Tu en assumes les conséquences.\nOn ne part jamais seul : {qui} t'emmène avec lui.\n{qui} vient de mourir. Tu l'accompagnes, par politesse.\nLe lien est fait pour ça : {qui} tombe, tu tombes.\nMauvaise nouvelle de {qui} : il est mort. Pire nouvelle : toi aussi.\nUne minute de silence pour {qui}. Et pour toi.\n{qui} est parti en éclaireur… vers l'au-delà.\n{qui} est mort. Tu as gagné un aller simple pour l'écran de game over.",
        "{qui} died. Solidarity demands it.\n{qui} made a mistake. You bear the consequences.\nNobody leaves alone: {qui} takes you along.\n{qui} just died. You go along, out of politeness.\nThat's what the link is for: {qui} falls, you fall.\nBad news from {qui}: they died. Worse news: so did you.\nA minute of silence for {qui}. And for you.\n{qui} went ahead to scout… the afterlife.\n{qui} died. You won a one-way ticket to the game over screen.",
        '{qui} が死んだ。連帯責任だ。\n{qui} がミスをした。その結果を背負うのはあなた。\nひとりでは逝かない：{qui} があなたを連れていく。\n{qui} が死んだ。礼儀としてお供する。\nリンクとはそういうもの：{qui} が倒れれば、あなたも倒れる。\n{qui} から悪い知らせ：死んだ。もっと悪い知らせ：あなたも。\n{qui} に黙祷を。そしてあなたにも。\n{qui} が偵察に出た……あの世へ。\n{qui} が死んだ。ゲームオーバー画面への片道切符が当たった。',
        '{qui} ha muerto. La solidaridad obliga.\n{qui} cometió un error. Tú cargas con las consecuencias.\nNadie se va solo: {qui} te lleva consigo.\n{qui} acaba de morir. Lo acompañas, por cortesía.\nPara eso está el vínculo: {qui} cae, tú caes.\nMala noticia de {qui}: ha muerto. Peor noticia: tú también.\nUn minuto de silencio por {qui}. Y por ti.\n{qui} se adelantó a explorar… el más allá.\n{qui} ha muerto. Ganaste un billete de ida a la pantalla de game over.',
        "{qui} morreu. A solidariedade obriga.\n{qui} falhou. Tu sofres as consequências.\nNinguém vai sozinho: {qui} leva-te também.\n{qui} acabou de morrer. Vais atrás, por educação.\nA ligação serve para isto: {qui} cai, tu cais.\nMá notícia de {qui}: morreu. Notícia pior: tu também.\nUm minuto de silêncio por {qui}. E por ti.\n{qui} foi à frente explorar… o além.\n{qui} morreu. Ganhaste um bilhete só de ida para o ecrã de game over.",
        '{qui} погиб. Солидарность обязывает.\n{qui} ошибся. Последствия на тебе.\nВ одиночку не уходят: {qui} забирает тебя с собой.\n{qui} только что погиб. Ты составишь компанию, из вежливости.\nДля этого и нужна связь: {qui} падает — падаешь и ты.\nПлохая новость от {qui}: он погиб. Новость похуже: ты тоже.\nМинута молчания по {qui}. И по тебе.\n{qui} ушёл на разведку… в загробный мир.\n{qui} погиб. Ты выиграл билет в один конец на экран «Game Over».',
        '{qui} 死了。团结就是力量。\n{qui} 犯了错。后果由你承担。\n没人会独自离开：{qui} 带上了你。\n{qui} 刚刚死了。出于礼貌，你也陪着去了。\n链接就是这样：{qui} 倒下，你也倒下。\n来自 {qui} 的坏消息：他死了。更坏的消息：你也是。\n为 {qui} 默哀一分钟。也为你自己。\n{qui} 先行探路……去了另一个世界。\n{qui} 死了。你赢得了一张通往游戏结束画面的单程票。'),
    'ap_jeu_morts_autre_re': ("{qui} a ouvert la mauvaise porte. Tu en paies le prix.\n{qui} a oublié de sauvegarder. Toi aussi, visiblement.\n{qui} n'avait plus de ruban encreur. Toi non plus, apparemment.\n{qui} a caressé un Cerberus. Mauvaise idée, pour vous deux.\n{qui} a voulu esquiver un Hunter. Le Hunter n'était pas d'accord.\n{qui} est mort. Le manoir te réclame aussi.\n{qui} a goûté au V-JOLT. Tu en as bu aussi, on dirait.\n{qui} a confondu herbe rouge et herbe verte. Funérailles groupées.\n{qui} s'est penché sur un zombie « mort ». Il ne l'était pas.\n{qui} a réveillé la Plante 42. Elle a faim pour deux.\n{qui} pensait que le plafond s'arrêterait. Il ne s'est pas arrêté.\n{qui} est devenu de la nourriture pour Yawn. Il restait de la place.",
        '{qui} opened the wrong door. You pay the price.\n{qui} forgot to save. So did you, apparently.\n{qui} was out of ink ribbons. So are you, apparently.\n{qui} tried to pet a Cerberus. Bad idea, for both of you.\n{qui} tried to dodge a Hunter. The Hunter disagreed.\n{qui} died. The mansion wants you too.\n{qui} tasted the V-JOLT. Looks like you had some too.\n{qui} mixed up the red and green herbs. Group funeral.\n{qui} leaned over a "dead" zombie. It wasn\'t.\n{qui} woke up Plant 42. It\'s eating for two.\n{qui} thought the ceiling would stop. It didn\'t.\n{qui} became food for Yawn. There was room for more.',
        '{qui} が間違った扉を開けた。代償を払うのはあなた。\n{qui} はセーブを忘れた。あなたも忘れていたようだ。\n{qui} はインクリボンが切れていた。あなたもらしい。\n{qui} がケルベロスをなでた。二人にとって悪い考えだった。\n{qui} はハンターをかわそうとした。ハンターは同意しなかった。\n{qui} が死んだ。洋館はあなたも求めている。\n{qui} が V-JOLT を味見した。あなたも飲んだようだ。\n{qui} が赤と緑のハーブを取り違えた。合同葬儀だ。\n{qui} が「死んだ」ゾンビに近づいた。死んでいなかった。\n{qui} がプラント42を起こした。二人分の食欲だ。\n{qui} は天井が止まると思っていた。止まらなかった。\n{qui} はヨーンのエサになった。まだ腹に余裕があった。',
        '{qui} abrió la puerta equivocada. Tú pagas el precio.\n{qui} olvidó guardar. Tú también, por lo visto.\n{qui} se quedó sin cintas de tinta. Tú también, por lo visto.\n{qui} acarició a un Cerberus. Mala idea, para los dos.\n{qui} quiso esquivar a un Hunter. El Hunter no estuvo de acuerdo.\n{qui} ha muerto. La mansión también te reclama.\n{qui} probó el V-JOLT. Parece que tú también bebiste.\n{qui} confundió la hierba roja con la verde. Funeral en grupo.\n{qui} se asomó a un zombi «muerto». No lo estaba.\n{qui} despertó a la Planta 42. Tiene hambre para dos.\n{qui} pensó que el techo se detendría. No se detuvo.\n{qui} acabó como comida de Yawn. Quedaba sitio.',
        "{qui} abriu a porta errada. Tu pagas o preço.\n{qui} esqueceu-se de guardar o jogo. Tu também, pelos vistos.\n{qui} ficou sem fitas de tinta. Tu também, pelos vistos.\n{qui} fez festas a um Cerberus. Má ideia, para os dois.\n{qui} tentou desviar-se de um Hunter. O Hunter discordou.\n{qui} morreu. A mansão também te quer a ti.\n{qui} provou o V-JOLT. Parece que também bebeste.\n{qui} confundiu a erva vermelha com a verde. Funeral coletivo.\n{qui} debruçou-se sobre um zombie \"morto\". Não estava.\n{qui} acordou a Planta 42. Ela tem fome por dois.\n{qui} achou que o teto ia parar. Não parou.\n{qui} virou comida do Yawn. Ainda havia espaço.",
        '{qui} открыл не ту дверь. Расплачиваешься ты.\n{qui} забыл сохраниться. Ты, похоже, тоже.\nУ {qui} кончились красящие ленты. У тебя, похоже, тоже.\n{qui} погладил Цербера. Плохая идея — для вас обоих.\n{qui} хотел увернуться от Хантера. Хантер был против.\n{qui} погиб. Особняк требует и тебя.\n{qui} попробовал V-JOLT. Похоже, ты тоже глотнул.\n{qui} перепутал красную и зелёную траву. Похороны на всех.\n{qui} наклонился над «мёртвым» зомби. Он не был мёртв.\n{qui} разбудил Растение 42. Оно голодно за двоих.\n{qui} думал, что потолок остановится. Не остановился.\n{qui} стал кормом для Яуна. Место ещё оставалось.',
        '{qui} 打开了错误的门。代价由你来付。\n{qui} 忘了存档。看来你也是。\n{qui} 的色带用完了。看来你也是。\n{qui} 摸了地狱犬。对你们俩来说都是坏主意。\n{qui} 想躲开 Hunter。Hunter 不同意。\n{qui} 死了。洋馆也在召唤你。\n{qui} 尝了 V-JOLT。看来你也喝了。\n{qui} 把红草药和绿草药搞混了。集体葬礼。\n{qui} 凑近了一只"死掉"的僵尸。它没死。\n{qui} 唤醒了 42 号植物。它要吃两人份。\n{qui} 以为天花板会停下。它没停。\n{qui} 成了 Yawn 的食物。它的肚子还有空位。'),
})
ALLEMAND_ITALIEN.update({
    'ap_jeu_morts_toi': ('Das Herrenhaus hat gewonnen… und deine Freunde gleich mitgenommen.\nDu hättest das grüne Kraut nehmen sollen. Zu spät für alle.\nGlückwunsch: Du hast gerade alle umgebracht.\nDein Tod hat einen Dominoeffekt ausgelöst.\nNachricht an das Team: Sorry.',
        "La villa ha vinto… e si è portata via anche i tuoi amici.\nDovevi prendere l'erba verde. Troppo tardi per tutti.\nCongratulazioni: hai appena ucciso tutti.\nLa tua morte ha scatenato un effetto domino.\nMessaggio per la squadra: scusate."),
    'ap_jeu_morts_autre': ('{qui} ist gestorben. Solidarität verpflichtet.\n{qui} hat einen Fehler gemacht. Du trägst die Folgen.\nNiemand geht allein: {qui} nimmt dich mit.\n{qui} ist gerade gestorben. Du gehst aus Höflichkeit mit.\nDafür ist der Link da: {qui} fällt, du fällst.\nSchlechte Nachricht von {qui}: tot. Schlimmere Nachricht: du auch.\nEine Schweigeminute für {qui}. Und für dich.\n{qui} ist vorausgegangen… ins Jenseits.\n{qui} ist gestorben. Du gewinnst ein One-Way-Ticket zum Game-over-Bildschirm.',
        "{qui} è morto. La solidarietà lo impone.\n{qui} ha sbagliato. Tu ne paghi le conseguenze.\nNessuno se ne va da solo: {qui} ti porta con sé.\n{qui} è appena morto. Lo accompagni, per cortesia.\nIl legame serve a questo: {qui} cade, tu cadi.\nBrutta notizia da {qui}: è morto. Notizia peggiore: anche tu.\nUn minuto di silenzio per {qui}. E per te.\n{qui} è andato in avanscoperta… nell'aldilà.\n{qui} è morto. Hai vinto un biglietto di sola andata per la schermata di game over."),
    'ap_jeu_morts_autre_re': ('{qui} hat die falsche Tür geöffnet. Du zahlst den Preis.\n{qui} hat vergessen zu speichern. Du offenbar auch.\n{qui} hatte kein Farbband mehr. Du offenbar auch nicht.\n{qui} hat einen Cerberus gestreichelt. Schlechte Idee, für euch beide.\n{qui} wollte einem Hunter ausweichen. Der Hunter war anderer Meinung.\n{qui} ist gestorben. Das Herrenhaus will dich auch.\n{qui} hat V-JOLT probiert. Sieht aus, als hättest du auch getrunken.\n{qui} hat rotes und grünes Kraut verwechselt. Sammelbeerdigung.\n{qui} hat sich über einen „toten“ Zombie gebeugt. Er war es nicht.\n{qui} hat Pflanze 42 geweckt. Sie hat Hunger für zwei.\n{qui} dachte, die Decke hält an. Sie hielt nicht an.\n{qui} wurde zu Futter für Yawn. Es war noch Platz.',
        "{qui} ha aperto la porta sbagliata. Tu ne paghi il prezzo.\n{qui} si è dimenticato di salvare. A quanto pare anche tu.\n{qui} era senza nastri d'inchiostro. A quanto pare anche tu.\n{qui} ha accarezzato un Cerberus. Pessima idea, per entrambi.\n{qui} ha cercato di schivare un Hunter. Il Hunter non era d'accordo.\n{qui} è morto. La villa reclama anche te.\n{qui} ha assaggiato il V-JOLT. Sembra che tu ne abbia bevuto anche tu.\n{qui} ha confuso l'erba rossa con quella verde. Funerale di gruppo.\n{qui} si è chinato su uno zombie «morto». Non lo era.\n{qui} ha svegliato la Pianta 42. Ha fame per due.\n{qui} pensava che il soffitto si sarebbe fermato. Non si è fermato.\n{qui} è diventato cibo per Yawn. C'era ancora posto."),
    "ap_deathlink": ("DeathLink: Stirbt ein Spieler, sterben alle", "DeathLink: se un giocatore muore, muoiono tutti"),
    "ap_deathlink_actif": ("DeathLink an: Dein Tod wird an die anderen Spieler gesendet, und ihrer tötet dich.",
                           "DeathLink attivo: la tua morte viene inviata agli altri giocatori, e la loro uccide te."),
    "ap_mort_envoyee": ("Du bist gestorben: DeathLink an die anderen Spieler gesendet.",
                        "Sei morto: DeathLink inviato agli altri giocatori."),
    "ap_mort_recue": ("DeathLink: {qui} ist gestorben, deine Figur stirbt auch.",
                      "DeathLink: {qui} è morto, muore anche il tuo personaggio."),
    "ap_jeu_mort_envoyee": ("DeathLink: Dein Tod reißt die anderen Spieler mit!",
                            "DeathLink: la tua morte trascina con sé gli altri giocatori!"),
    "ap_jeu_mort_recue": ("DeathLink: {qui} ist gestorben… und du auch!", "DeathLink: {qui} è morto… e anche tu!"),
})
T.update({
    "ap_limites": ("Version de test : Chris (Très facile et Facile) et Jill (Très facile). Normal et Expert arriveront après leur relevé. Les armes bonus ne font pas partie d'Archipelago.", 'Test version: Chris (Very Easy and Easy) and Jill (Very Easy). Normal and Hard will come after they are surveyed. The bonus weapons are not part of Archipelago.', 'テスト版：クリス（ベリーイージーとイージー）とジル（ベリーイージー）。ノーマルとハードは調査後に追加予定です。ボーナス武器は Archipelago に含まれません。', 'Versión de prueba: Chris (Muy fácil y Fácil) y Jill (Muy fácil). Normal y Difícil llegarán tras su relevamiento. Las armas extra no forman parte de Archipelago.', "Versão de teste: Chris (Muito fácil e Fácil) e Jill (Muito fácil). Normal e Difícil virão após o levantamento. As armas bónus não fazem parte do Archipelago.", 'Тестовая версия: Крис (очень лёгкий и лёгкий) и Джилл (очень лёгкий). Нормальный и Сложный появятся после их обследования. Бонусное оружие не входит в Archipelago.', '测试版：克里斯（非常简单和简单）和吉尔（非常简单）。普通和困难将在完成调查后加入。奖励武器不在 Archipelago 中。'),
    "ap_point_deathlink": (
        "DeathLink (si la case est cochée) : quand tu meurs, les autres joueurs meurent ; quand l'un d'eux meurt, ton personnage meurt dès qu'il a la main (jamais pendant une porte ou une scène).",
        "DeathLink (if the box is ticked): when you die, the other players die; when one of them dies, your character dies as soon as you have control (never during a door or a scene).",
        "DeathLink（チェック時）：自分が死ぬとほかのプレイヤーも死ぬ。ほかのプレイヤーが死ぬと、操作できるようになった時点で自分のキャラクターも死ぬ（ドアやシーンの最中は除く）。",
        "DeathLink (si la casilla está marcada): cuando mueres, mueren los demás jugadores; cuando muere uno de ellos, tu personaje muere en cuanto tienes el control (nunca durante una puerta o una escena).",
        "DeathLink (se a caixa estiver marcada): quando morres, os outros jogadores morrem; quando um deles morre, a tua personagem morre assim que tiveres o controlo (nunca durante uma porta ou uma cena).",
        "DeathLink (если отмечено): когда ты умираешь, умирают другие игроки; когда умирает один из них, твой персонаж умирает, как только ты получаешь управление (не во время двери или сцены).",
        "DeathLink（勾选时）：你死亡时，其他玩家也会死亡；其他玩家死亡时，你的角色会在你能操作时立即死亡（不会在开门或过场中）。"),
})
ALLEMAND_ITALIEN.update({
    "ap_limites": ('Testversion: Chris (Sehr leicht und Leicht) und Jill (Sehr leicht). Normal und Schwer kommen nach ihrer Erfassung. Die Bonuswaffen sind nicht Teil von Archipelago.', 'Versione di prova: Chris (Molto facile e Facile) e Jill (Molto facile). Normale e Difficile arriveranno dopo il rilevamento. Le armi bonus non fanno parte di Archipelago.'),
    "ap_point_deathlink": (
        "DeathLink (wenn angehakt): Stirbst du, sterben die anderen Spieler; stirbt einer von ihnen, stirbt deine Figur, sobald du die Kontrolle hast (nie während einer Tür oder Szene).",
        "DeathLink (se la casella è spuntata): quando muori, muoiono gli altri giocatori; quando muore uno di loro, il tuo personaggio muore appena hai il controllo (mai durante una porta o una scena)."),
})
# objets redonnés par la DLL (11/12/2026)
T.update({
    "ap_jeu_redonne": ("Objet récupéré : {objet}", "Item recovered: {objet}", "アイテムを回収：{objet}",
                       "Objeto recuperado: {objet}", "Item recuperado: {objet}", "Предмет возвращён: {objet}",
                       "物品已找回：{objet}"),
    # journal de l'appli : objet reçu d'un autre joueur pendant qu'on n'était pas connecté (31/12/2026)
    "ap_recu_absent": ("Reçu pendant ton absence : {objet} (de {qui})", "Received while you were away: {objet} (from {qui})",
                       "不在中に受け取り：{objet}（{qui} から）", "Recibido durante tu ausencia: {objet} (de {qui})",
                       "Recebido durante a tua ausência: {objet} (de {qui})",
                       "Получено, пока тебя не было: {objet} (от {qui})", "你不在时收到：{objet}（来自 {qui}）"),
    "ap_jeu_redonnes_plus": ("… et {n} autres objets récupérés", "… and {n} more items recovered",
                             "……ほか {n} 個のアイテムを回収", "… y {n} objetos recuperados más",
                             "… e mais {n} itens recuperados", "… и ещё {n} предметов возвращено",
                             "……以及另外 {n} 个物品已找回"),
})
ALLEMAND_ITALIEN.update({
    "ap_jeu_redonne": ("Gegenstand zurückerhalten: {objet}", "Oggetto recuperato: {objet}"),
    "ap_recu_absent": ("Während deiner Abwesenheit erhalten: {objet} (von {qui})",
                       "Ricevuto durante la tua assenza: {objet} (da {qui})"),
    "ap_jeu_redonnes_plus": ("… und {n} weitere Gegenstände zurückerhalten", "… e altri {n} oggetti recuperati"),
})
# fichiers des ennemis (17/12/2026)
T.update({
    "ennemis_fichiers_titre": ("Fichiers des ennemis", "Enemy files", "敵のファイル", "Archivos de enemigos",
                               "Ficheiros dos inimigos", "Файлы врагов", "敌人文件"),
    "ennemis_fichiers_note": (
        "Pour les ennemis aléatoires (alpha) : copie depuis ton jeu les fichiers dont chaque pièce a besoin pour charger n'importe quel ennemi, comme l'« Enemy Swap Patch » de Benn Powell. Rien n'est téléchargé ; « Retirer » supprime seulement ces fichiers.",
        "For random enemies (alpha): copies from your game the files each room needs to load any enemy, like Benn Powell's \"Enemy Swap Patch\". Nothing is downloaded; \"Remove\" deletes only these files.",
        "敵のランダム化（アルファ版）用：どの部屋でもすべての敵を読み込めるように、必要なファイルをゲームからコピーします（Benn Powell の「Enemy Swap Patch」と同じ）。ダウンロードはしません。「削除」はこれらのファイルだけを消します。",
        "Para los enemigos aleatorios (alfa): copia desde tu juego los archivos que cada sala necesita para cargar cualquier enemigo, como el «Enemy Swap Patch» de Benn Powell. No se descarga nada; «Quitar» solo borra estos archivos.",
        "Para os inimigos aleatórios (alfa): copia do teu jogo os ficheiros de que cada sala precisa para carregar qualquer inimigo, como o \"Enemy Swap Patch\" de Benn Powell. Nada é transferido da Internet; \"Remover\" apaga apenas esses ficheiros.",
        "Для случайных врагов (альфа): копирует из твоей игры файлы, нужные каждой комнате, чтобы загрузить любого врага, как «Enemy Swap Patch» Benn Powell. Ничего не скачивается; «Удалить» стирает только эти файлы.",
        "用于随机敌人（Alpha 版）：从你的游戏中复制每个房间加载任意敌人所需的文件，与 Benn Powell 的“Enemy Swap Patch”相同。不会下载任何内容；“移除”只删除这些文件。"),
    "ennemis_extraire": ("Extraire les fichiers", "Extract the files", "ファイルを展開", "Extraer los archivos",
                         "Extrair os ficheiros", "Извлечь файлы", "提取文件"),
    "ennemis_retirer": ("Retirer les fichiers des ennemis", "Remove the enemy files", "敵のファイルを削除",
                        "Quitar los archivos de enemigos", "Remover os ficheiros dos inimigos", "Удалить файлы врагов",
                        "移除敌人文件"),
    "ennemis_etat_ok": ("Installés ({n} fichiers)", "Installed ({n} files)", "インストール済み（{n} ファイル）",
                        "Instalados ({n} archivos)", "Instalados ({n} ficheiros)", "Установлены ({n} файлов)",
                        "已安装（{n} 个文件）"),
    "ennemis_etat_absent": ("Non installés", "Not installed", "未インストール", "No instalados", "Não instalados",
                            "Не установлены", "未安装"),
    "ennemis_etat_partiel": ("Incomplets ({n}/{total})", "Incomplete ({n}/{total})", "不完全（{n}/{total}）",
                             "Incompletos ({n}/{total})", "Incompletos ({n}/{total})", "Неполные ({n}/{total})",
                             "不完整（{n}/{total}）"),
    "ennemis_en_cours": ("Extraction… {n}/{total}", "Extracting… {n}/{total}", "展開中… {n}/{total}",
                         "Extrayendo… {n}/{total}", "A extrair… {n}/{total}", "Извлечение… {n}/{total}",
                         "正在提取… {n}/{total}"),
    "ennemis_extraits": ("Fichiers des ennemis extraits ({n} créés).", "Enemy files extracted ({n} created).",
                         "敵のファイルを展開しました（{n} 個作成）。", "Archivos de enemigos extraídos ({n} creados).",
                         "Ficheiros dos inimigos extraídos ({n} criados).", "Файлы врагов извлечены (создано: {n}).",
                         "敌人文件已提取（创建 {n} 个）。"),
    "ennemis_erreurs": ("Extraction incomplète : {n} fichier(s) introuvable(s) dans le jeu.",
                        "Extraction incomplete: {n} file(s) not found in the game.",
                        "展開が不完全です：ゲーム内に見つからないファイルが {n} 個あります。",
                        "Extracción incompleta: {n} archivo(s) no encontrado(s) en el juego.",
                        "Extração incompleta: {n} ficheiro(s) não encontrado(s) no jogo.",
                        "Извлечение не завершено: в игре не найдено файлов: {n}.",
                        "提取不完整：游戏中找不到 {n} 个文件。"),
    "ennemis_retires": ("Fichiers des ennemis retirés ({n}).", "Enemy files removed ({n}).",
                        "敵のファイルを削除しました（{n}）。", "Archivos de enemigos quitados ({n}).",
                        "Ficheiros dos inimigos removidos ({n}).", "Файлы врагов удалены ({n}).", "敌人文件已移除（{n}）。"),
    "releve_seed_installee": (
        "Une seed est installée : retire-la d'abord (page Accueil, bouton « Supprimer la seed installée ») pour activer le mode relevé.",
        "A seed is installed: remove it first (Home page, \"Remove the installed seed\" button) to enable survey mode.",
        "シードがインストールされています。調査モードを有効にするには、先に削除してください（ホーム画面の「インストール済みのシードを削除」ボタン）。",
        "Hay una seed instalada: quítala primero (página Inicio, botón «Eliminar la seed instalada») para activar el modo registro.",
        "Há uma seed instalada: remove-a primeiro (página Início, botão \"Remover a seed instalada\") para ativares o modo levantamento.",
        "Установлен сид: сначала удали его (страница «Главная», кнопка «Удалить установленный сид»), чтобы включить режим записи.",
        "已安装种子：请先移除它（主页的“删除已安装的种子”按钮），才能启用记录模式。"),
    "note_ennemis_fichiers": ("Demande les fichiers des ennemis (bouton ci-dessous) : sans eux, l'option reste grisée.",
                              "Requires the enemy files (button below): without them, the option stays greyed out.",
                              "敵のファイルが必要です（下のボタン）。ない場合、このオプションは選択できません。",
                              "Requiere los archivos de enemigos (botón de abajo): sin ellos, la opción queda desactivada.",
                              "Requer os ficheiros dos inimigos (botão abaixo): sem eles, a opção fica desativada.",
                              "Нужны файлы врагов (кнопка ниже): без них опция недоступна.",
                              "需要敌人文件（下方按钮）：没有它们，此选项保持灰色。"),
    "ennemis_confirmer_retirer": (
        "Supprimer les fichiers des ennemis créés par le randomizer ? Les fichiers d'origine du jeu ne sont pas touchés.",
        "Delete the enemy files created by the randomizer? The game's original files are not touched.",
        "ランダマイザーが作成した敵のファイルを削除しますか？ゲームの元のファイルには触れません。",
        "¿Borrar los archivos de enemigos creados por el randomizer? Los archivos originales del juego no se tocan.",
        "Apagar os ficheiros dos inimigos criados pelo randomizer? Os ficheiros originais do jogo não são alterados.",
        "Удалить файлы врагов, созданные рандомайзером? Оригинальные файлы игры не затрагиваются.",
        "删除随机器创建的敌人文件？游戏的原始文件不会被改动。"),
})
ALLEMAND_ITALIEN.update({
    "ennemis_fichiers_titre": ("Gegnerdateien", "File dei nemici"),
    "ennemis_fichiers_note": (
        "Für zufällige Gegner (Alpha): kopiert aus deinem Spiel die Dateien, die jeder Raum braucht, um jeden Gegner zu laden, wie Benn Powells „Enemy Swap Patch“. Nichts wird heruntergeladen; „Entfernen“ löscht nur diese Dateien.",
        "Per i nemici casuali (alfa): copia dal tuo gioco i file di cui ogni stanza ha bisogno per caricare qualsiasi nemico, come l'«Enemy Swap Patch» di Benn Powell. Non viene scaricato nulla; «Rimuovi» cancella solo questi file."),
    "ennemis_extraire": ("Dateien extrahieren", "Estrai i file"),
    "ennemis_retirer": ("Gegnerdateien entfernen", "Rimuovi i file dei nemici"),
    "ennemis_etat_ok": ("Installiert ({n} Dateien)", "Installati ({n} file)"),
    "ennemis_etat_absent": ("Nicht installiert", "Non installati"),
    "ennemis_etat_partiel": ("Unvollständig ({n}/{total})", "Incompleti ({n}/{total})"),
    "ennemis_en_cours": ("Extrahiere… {n}/{total}", "Estrazione… {n}/{total}"),
    "ennemis_extraits": ("Gegnerdateien extrahiert ({n} erstellt).", "File dei nemici estratti ({n} creati)."),
    "ennemis_erreurs": ("Extraktion unvollständig: {n} Datei(en) im Spiel nicht gefunden.",
                        "Estrazione incompleta: {n} file non trovati nel gioco."),
    "ennemis_retires": ("Gegnerdateien entfernt ({n}).", "File dei nemici rimossi ({n})."),
    "releve_seed_installee": (
        "Ein Seed ist installiert: entferne ihn zuerst (Seite „Start“, Schaltfläche „Installierten Seed entfernen“), um den Erfassungsmodus zu aktivieren.",
        "È installato un seed: rimuovilo prima (pagina Home, pulsante «Rimuovi il seed installato») per attivare la modalità rilevamento."),
    "note_ennemis_fichiers": ("Benötigt die Gegnerdateien (Schaltfläche unten): ohne sie bleibt die Option ausgegraut.",
                              "Richiede i file dei nemici (pulsante sotto): senza di essi l'opzione resta disattivata."),
    "ennemis_confirmer_retirer": (
        "Vom Randomizer erstellte Gegnerdateien löschen? Die Originaldateien des Spiels bleiben unberührt.",
        "Eliminare i file dei nemici creati dal randomizer? I file originali del gioco non vengono toccati."),
})
# textes de réglage (18/12/2026)
T.update({
    "dev_titre": ("Mode développeur", "Developer mode", "開発者モード", "Modo desarrollador", "Modo de programador",
                  "Режим разработчика", "开发者模式"),
    "dev_malle": ("Malle partout", "Item box everywhere", "どこでもアイテムボックス", "Baúl en todas partes",
                  "Baú em todo o lado", "Сундук везде", "随处使用道具箱"),
    "dev_note_malle": (
        "En jeu, la touche B (ou L3 + R3 à la manette) ouvre la malle n'importe où et tout le temps, en solo comme en Archipelago. Relance le jeu après un changement.",
        "In game, the B key (or L3 + R3 on a controller) opens the item box anywhere, at any time, solo or in Archipelago. Restart the game after a change.",
        "ゲーム中、Bキー（コントローラーはL3 + R3）でいつでもどこでもアイテムボックスを開けます（ソロでもArchipelagoでも）。変更後はゲームを再起動してください。",
        "En el juego, la tecla B (o L3 + R3 con mando) abre el baúl en cualquier lugar y momento, en solitario o en Archipelago. Reinicia el juego tras un cambio.",
        "No jogo, a tecla B (ou L3 + R3 no comando) abre o baú em qualquer lado e a qualquer momento, a solo ou no Archipelago. Reinicia o jogo após uma mudança.",
        "В игре клавиша B (или L3 + R3 на геймпаде) открывает сундук где угодно и когда угодно, в одиночной игре и в Archipelago. Перезапусти игру после изменения.",
        "游戏中按 B 键（手柄为 L3 + R3）可随时随地打开道具箱，单人和 Archipelago 均可。更改后请重启游戏。"),
    "dev_piece": ("Nom de la pièce", "Room name", "部屋の名前", "Nombre de la sala", "Nome da sala",
                  "Название комнаты", "房间名称"),
    "dev_note_piece": (
        "En jeu, le nom et le numéro de la pièce (ceux du BhdTool) restent affichés en haut à droite. Relance le jeu après un changement.",
        "In game, the room's name and number (as in BhdTool) stay on screen at the top right. Restart the game after a change.",
        "ゲーム中、部屋の名前と番号（BhdToolと同じ）を画面右上に常に表示します。変更後はゲームを再起動してください。",
        "En el juego, el nombre y el número de la sala (los de BhdTool) se muestran siempre arriba a la derecha. Reinicia el juego tras un cambio.",
        "No jogo, o nome e o número da sala (os do BhdTool) ficam sempre visíveis no canto superior direito. Reinicia o jogo após uma mudança.",
        "В игре название и номер комнаты (как в BhdTool) всегда видны справа вверху. Перезапусти игру после изменения.",
        "游戏中，房间的名称和编号（与 BhdTool 相同）会一直显示在右上角。更改后请重启游戏。"),
    "dev_note": ("Pour les tests et le développement seulement. Même geste pour quitter ce mode.", "For testing and development only. Same gesture to leave this mode.", "テストと開発専用です。同じ操作でこのモードを終了します。", "Solo para pruebas y desarrollo. El mismo gesto sirve para salir de este modo.", "Apenas para testes e desenvolvimento. O mesmo gesto serve para sair deste modo.", "Только для тестов и разработки. Тот же жест выключает этот режим.", "仅用于测试和开发。用同样的操作退出此模式。"),
    "dev_active": ("Mode développeur activé (page Qualité de vie).", "Developer mode on (Quality of Life page).",
                   "開発者モードをオンにしました（快適性ページ）。", "Modo desarrollador activado (página Calidad de vida).",
                   "Modo de programador ativado (página Qualidade de vida).", "Режим разработчика включён (страница «Удобство»).",
                   "开发者模式已开启（便利设置页面）。"),
    "dev_desactive": ("Mode développeur désactivé.", "Developer mode off.", "開発者モードをオフにしました。",
                      "Modo desarrollador desactivado.", "Modo de programador desativado.", "Режим разработчика выключен.",
                      "开发者模式已关闭。"),
})
ALLEMAND_ITALIEN.update({
    "dev_titre": ("Entwicklermodus", "Modalità sviluppatore"),
    "dev_malle": ("Kiste überall", "Baule ovunque"),
    "dev_note_malle": (
        "Im Spiel öffnet die Taste B (oder L3 + R3 am Controller) die Kiste überall und jederzeit, solo wie in Archipelago. Starte das Spiel nach einer Änderung neu.",
        "Nel gioco, il tasto B (o L3 + R3 sul controller) apre il baule ovunque e in qualsiasi momento, in solitario o in Archipelago. Riavvia il gioco dopo una modifica."),
    "dev_piece": ("Raumname", "Nome della stanza"),
    "dev_note_piece": (
        "Im Spiel bleiben Name und Nummer des Raums (wie im BhdTool) oben rechts eingeblendet. Starte das Spiel nach einer Änderung neu.",
        "Nel gioco, il nome e il numero della stanza (quelli di BhdTool) restano visibili in alto a destra. Riavvia il gioco dopo una modifica."),
    "dev_note": ("Nur für Tests und Entwicklung. Dieselbe Geste beendet diesen Modus.", "Solo per test e sviluppo. Lo stesso gesto fa uscire da questa modalità."),
    "dev_active": ("Entwicklermodus an (Seite Komfort).", "Modalità sviluppatore attiva (pagina Qualità della vita)."),
    "dev_desactive": ("Entwicklermodus aus.", "Modalità sviluppatore disattivata."),
})
# activité Discord (23/12/2026)
T.update({
    "carte_discord": ("Discord", "Discord", "Discord", "Discord", "Discord", "Discord", "Discord"),
    "discord_activer": ("Afficher ma partie sur Discord", "Show my game on Discord", "プレイ状況をDiscordに表示",
                        "Mostrar mi partida en Discord", "Mostrar a minha partida no Discord",
                        "Показывать мою игру в Discord", "在 Discord 上显示我的游戏"),
    "discord_note": (
        "Ton profil affiche le personnage, la difficulté, la pièce et le temps de jeu. Discord doit être ouvert sur cet ordinateur.",
        "Your profile shows the character, difficulty, room and play time. Discord must be open on this computer.",
        "プロフィールにキャラクター、難易度、部屋、プレイ時間を表示します。このパソコンでDiscordを起動しておいてください。",
        "Tu perfil muestra el personaje, la dificultad, la sala y el tiempo de juego. Discord debe estar abierto en este ordenador.",
        "O teu perfil mostra a personagem, a dificuldade, a sala e o tempo de jogo. O Discord tem de estar aberto neste computador.",
        "В профиле видны персонаж, сложность, комната и время игры. Discord должен быть открыт на этом компьютере.",
        "个人资料会显示角色、难度、房间和游戏时间。此电脑上需要打开 Discord。"),
    "discord_note_linux": (
        "Sous Linux, laisse aussi cette appli ouverte pendant la partie.",
        "On Linux, also keep this app open while you play.",
        "Linuxでは、プレイ中もこのアプリを開いたままにしてください。",
        "En Linux, deja también esta app abierta mientras juegas.",
        "No Linux, deixa também esta aplicação aberta enquanto jogas.",
        "В Linux не закрывай и это приложение во время игры.",
        "在 Linux 上，游戏时也请保持本应用打开。"),
    "discord_seed": ("Montrer aussi le numéro de la seed", "Also show the seed number", "シード番号も表示",
                     "Mostrar también el número de la seed", "Mostrar também o número da seed",
                     "Показывать и номер сида", "同时显示种子编号"),
    "discord_note_seed": (
        "Avec ce numéro et les mêmes réglages, quelqu'un peut refaire ta seed et voir où sont les objets. Jamais montré en Archipelago.",
        "With this number and the same settings, someone can rebuild your seed and see where the items are. Never shown in Archipelago.",
        "この番号と同じ設定があれば、他の人が同じシードを作り、アイテムの場所を見ることができます。Archipelagoでは表示しません。",
        "Con este número y los mismos ajustes, alguien puede rehacer tu seed y ver dónde están los objetos. Nunca se muestra en Archipelago.",
        "Com este número e as mesmas opções, alguém pode refazer a tua seed e ver onde estão os itens. Nunca aparece no Archipelago.",
        "Зная номер и те же настройки, можно воссоздать твой сид и увидеть, где лежат предметы. В Archipelago не показывается.",
        "有了这个编号和相同的设置，别人可以重建你的种子并看到物品位置。Archipelago 中从不显示。"),
    "discord_menu": ("Dans les menus", "In the menus", "メニュー画面", "En los menús", "Nos menus", "В меню", "在菜单中"),
    "discord_ennemis": ("Ennemis aléatoires", "Random enemies", "敵ランダム", "Enemigos aleatorios",
                        "Inimigos aleatórios", "Случайные враги", "随机敌人"),
    "discord_bouton": ("Télécharger", "Download", "ダウンロード", "Descargar", "Transferir", "Скачать", "下载"),
})
ALLEMAND_ITALIEN.update({
    "carte_discord": ("Discord", "Discord"),
    "discord_activer": ("Mein Spiel auf Discord zeigen", "Mostra la mia partita su Discord"),
    "discord_note": (
        "Dein Profil zeigt Figur, Schwierigkeit, Raum und Spielzeit. Discord muss auf diesem Computer geöffnet sein.",
        "Il tuo profilo mostra il personaggio, la difficoltà, la stanza e il tempo di gioco. Discord deve essere aperto su questo computer."),
    "discord_note_linux": (
        "Lass unter Linux auch diese App während des Spiels geöffnet.",
        "Su Linux, lascia aperta anche questa app mentre giochi."),
    "discord_seed": ("Auch die Seed-Nummer zeigen", "Mostra anche il numero del seed"),
    "discord_note_seed": (
        "Mit dieser Nummer und denselben Einstellungen kann jemand deinen Seed nachbauen und sehen, wo die Gegenstände liegen. In Archipelago nie sichtbar.",
        "Con questo numero e le stesse impostazioni, qualcuno può rifare il tuo seed e vedere dove sono gli oggetti. Mai mostrato in Archipelago."),
    "discord_menu": ("In den Menüs", "Nei menu"),
    "discord_ennemis": ("Zufällige Gegner", "Nemici casuali"),
    "discord_bouton": ("Herunterladen", "Scarica"),
})
# ennemis et portes en alpha (18/12/2026)
T.update({
    "note_alpha_ennemis": (
        "ALPHA : première version, à tester. Fais une nouvelle partie et garde plusieurs sauvegardes.",
        "ALPHA: first version, for testing. Start a new game and keep several saves.",
        "アルファ版：最初のテスト版です。ニューゲームで始め、セーブデータを複数残してください。",
        "ALFA: primera versión, para probar. Empieza una partida nueva y guarda en varias ranuras.",
        "ALFA: primeira versão, para testes. Começa um novo jogo e mantém vários jogos guardados.",
        "АЛЬФА: первая версия для проверки. Начните новую игру и храните несколько сохранений.",
        "ALPHA：首个测试版本。请开始新游戏并保留多个存档。"),
    "note_alpha": ("ALPHA : en cours de développement, pas stable, pas jouable pour l'instant.",
                   "ALPHA: in development, not stable, not playable for now.",
                   "アルファ版：開発中のため不安定で、現時点ではプレイできません。",
                   "ALFA: en desarrollo, no es estable ni jugable por ahora.",
                   "ALFA: em desenvolvimento, não é estável nem jogável por enquanto.",
                   "АЛЬФА: в разработке, нестабильно, пока не играбельно.",
                   "ALPHA：开发中，不稳定，暂时无法游玩。"),
})
ALLEMAND_ITALIEN.update({
    "note_alpha_ennemis": (
        "ALPHA: erste Version zum Testen. Starte ein neues Spiel und behalte mehrere Spielstände.",
        "ALPHA: prima versione, da provare. Inizia una nuova partita e tieni più salvataggi."),
    "note_alpha": ("ALPHA: in Entwicklung, nicht stabil, vorerst nicht spielbar.",
                   "ALPHA: in sviluppo, non stabile, per ora non giocabile."),
})
# page de dons Ko-fi (18/12/2026)
T.update({
    "soutenir_kofi": ("Soutenir sur Ko-fi", "Support on Ko-fi", "Ko-fiで支援する", "Apoyar en Ko-fi", "Apoiar no Ko-fi",
                      "Поддержать на Ko-fi", "在 Ko-fi 上支持"),
})
ALLEMAND_ITALIEN.update({
    "soutenir_kofi": ("Auf Ko-fi unterstützen", "Sostieni su Ko-fi"),
})
# Générer fermé en mode relevé (18/12/2026)
T.update({
    "generer_bloque_releve": ("Mode relevé actif : décoche-le (page Aider le projet) pour générer une seed.",
                              "Survey mode is on: untick it (Help the project page) to generate a seed.",
                              "調査モードが有効です。シードを生成するには、オフにしてください（プロジェクトに協力ページ）。",
                              "Modo registro activo: desmárcalo (página Ayudar al proyecto) para generar una semilla.",
                              "Modo levantamento ativo: desmarca-o (página Ajudar o projeto) para gerares uma seed.",
                              "Режим записи включён: отключи его (страница «Помочь проекту»), чтобы создать сид.",
                              "记录模式已开启：取消勾选（协助项目页面）才能生成种子。"),
})
ALLEMAND_ITALIEN.update({
    "generer_bloque_releve": ("Erfassungsmodus aktiv: Deaktiviere ihn (Seite Projekt unterstützen), um einen Seed zu erzeugen.",
                              "Modalità rilevamento attiva: disattivala (pagina Aiuta il progetto) per generare un seed."),
})
# Ma seed : objets, ennemis, pièces et portes séparés ; recherche de chemin (25/12/2026)
T.update({
    "onglet_objets": (
        "Objets",
        "Items",
        "アイテム",
        "Objetos",
        "Itens",
        "Предметы",
        "物品",
    ),
    "onglet_pieces": (
        "Pièces et portes",
        "Rooms and doors",
        "部屋とドア",
        "Salas y puertas",
        "Salas e portas",
        "Комнаты и двери",
        "房间与门",
    ),
    "spoiler_masque_vue": (
        "{titre} : contenu masqué, pour ne rien te dévoiler.",
        "{titre}: hidden, so nothing is spoiled.",
        "{titre}：ネタバレ防止のため非表示です。",
        "{titre}: contenido oculto, para no desvelarte nada.",
        "{titre}: conteúdo oculto, para não revelar nada.",
        "{titre}: скрыто, чтобы ничего не раскрыть.",
        "{titre}：内容已隐藏，以免剧透。",
    ),
    "seed_sans_ennemis": (
        "Les ennemis ne sont pas mélangés dans cette seed.",
        "Enemies are not shuffled in this seed.",
        "このシードでは敵はシャッフルされていません。",
        "Los enemigos no están mezclados en esta seed.",
        "Os inimigos não estão baralhados nesta seed.",
        "В этом сиде враги не перемешаны.",
        "此种子未打乱敌人。",
    ),
    "seed_sans_portes": (
        "Les portes ne sont pas mélangées dans cette seed.",
        "Doors are not shuffled in this seed.",
        "このシードではドアはシャッフルされていません。",
        "Las puertas no están mezcladas en esta seed.",
        "As portas não estão baralhadas nesta seed.",
        "В этом сиде двери не перемешаны.",
        "此种子未打乱门。",
    ),
    "col_ennemis_avant": (
        "Ennemis d'origine",
        "Original enemies",
        "元の敵",
        "Enemigos originales",
        "Inimigos originais",
        "Исходные враги",
        "原敌人",
    ),
    "col_porte": (
        "Porte",
        "Door",
        "ドア",
        "Puerta",
        "Porta",
        "Дверь",
        "门",
    ),
    "col_porte_mene": (
        "Mène maintenant à",
        "Now leads to",
        "現在の行き先",
        "Ahora lleva a",
        "Agora leva a",
        "Теперь ведёт в",
        "现在通往",
    ),
    "carte_chemin": (
        "Trouver mon chemin",
        "Find my way",
        "道を探す",
        "Encontrar el camino",
        "Encontrar o caminho",
        "Найти путь",
        "寻找路线",
    ),
    "note_chemin": (
        "Choisis la pièce où tu es et celle où tu veux aller : tu vois les portes à prendre, dans l'ordre. Tu peux taper une partie du nom ou le numéro.",
        "Pick the room you are in and the one you want to reach: the doors to take are listed in order. You can type part of the name or the number.",
        "今いる部屋と行きたい部屋を選ぶと、通るドアが順番に表示されます。名前の一部や番号を入力することもできます。",
        "Elige la sala donde estás y a la que quieres ir: verás las puertas que debes tomar, en orden. Puedes escribir parte del nombre o el número.",
        "Escolhe a sala onde estás e a sala para onde queres ir: vês as portas a usar, por ordem. Podes escrever parte do nome ou o número.",
        "Выбери комнату, где ты находишься, и куда хочешь попасть: двери будут показаны по порядку. Можно ввести часть названия или номер.",
        "选择你所在的房间和目的地：将按顺序列出要走的门。可输入部分名称或编号。",
    ),
    "chemin_de": (
        "Je suis dans",
        "I am in",
        "現在地",
        "Estoy en",
        "Estou em",
        "Я здесь",
        "我在",
    ),
    "chemin_vers": (
        "Je vais à",
        "I'm going to",
        "目的地",
        "Voy a",
        "Vou para",
        "Мне нужно в",
        "我要去",
    ),
    "chemin_simple": (
        "Le plus simple",
        "Easiest",
        "簡単な道",
        "El más sencillo",
        "Mais simples",
        "Самый простой",
        "最简单",
    ),
    "chemin_court": (
        "Le plus court",
        "Shortest",
        "最短",
        "El más corto",
        "Mais curto",
        "Самый короткий",
        "最短",
    ),
    "chemin_toutes": (
        "Toutes les portes",
        "All doors",
        "すべてのドア",
        "Todas las puertas",
        "Todas as portas",
        "Все двери",
        "所有门",
    ),
    "col_chemin_de": (
        "Tu es dans",
        "You are in",
        "現在地",
        "Estás en",
        "Estás em",
        "Ты в",
        "你在",
    ),
    "col_chemin_porte": (
        "Prends la porte qui menait à",
        "Take the door that used to lead to",
        "元の行き先がここのドアを通る",
        "Toma la puerta que llevaba a",
        "Usa a porta que levava a",
        "Дверь, которая вела в",
        "走原本通往此处的门",
    ),
    "col_chemin_arrivee": (
        "Tu arrives dans",
        "You arrive in",
        "到着する部屋",
        "Llegas a",
        "Chegas a",
        "Ты попадёшь в",
        "到达",
    ),
    "col_chemin_besoin": (
        "Il faut",
        "You need",
        "必要なもの",
        "Necesitas",
        "Precisas de",
        "Нужно",
        "需要",
    ),
    "chemin_resume": (
        "{n} porte(s) à passer, dont {m} qui demande(nt) quelque chose.",
        "{n} door(s) to go through, {m} of them with a requirement.",
        "通るドア：{n}（条件付き：{m}）",
        "{n} puerta(s) por cruzar, {m} con algún requisito.",
        "{n} porta(s) a passar, {m} com algum requisito.",
        "Дверей на пути: {n}, из них с условием: {m}.",
        "需经过 {n} 扇门，其中 {m} 扇有条件。",
    ),
    "chemin_deja": (
        "Tu y es déjà.",
        "You are already there.",
        "すでにその部屋にいます。",
        "Ya estás ahí.",
        "Já lá estás.",
        "Ты уже здесь.",
        "你已经在那里了。",
    ),
    "chemin_aucun": (
        "Aucun chemin trouvé entre ces deux pièces.",
        "No way found between these two rooms.",
        "この2部屋の間に道が見つかりません。",
        "No hay camino entre estas dos salas.",
        "Nenhum caminho entre estas duas salas.",
        "Путь между этими комнатами не найден.",
        "这两个房间之间没有路线。",
    ),
    "chemin_apres": (
        "être déjà passé par {piece}",
        "having been to {piece}",
        "{piece} に行っておくこと",
        "haber pasado por {piece}",
        "ter passado por {piece}",
        "сначала побывать в {piece}",
        "先去过 {piece}",
    ),
    "chemin_autre_cote": (
        "s'ouvre seulement de l'autre côté",
        "only opens from the other side",
        "反対側からのみ開く",
        "solo se abre desde el otro lado",
        "só abre pelo outro lado",
        "открывается только с другой стороны",
        "只能从另一侧打开",
    ),
    "chemin_meme_piece": (
        "La porte au milieu de la pièce",
        "The door in the middle of the room",
        "部屋の中央のドア",
        "La puerta en medio de la sala",
        "A porta no meio da sala",
        "Дверь посреди комнаты",
        "房间中间的门",
    ),
    "chemin_sans_retour": (
        "Passage sans retour, comme dans le jeu d'origine",
        "One-way passage, as in the original game",
        "一方通行（元のゲームと同じ）",
        "Paso sin retorno, como en el juego original",
        "Passagem sem volta, como no jogo original",
        "Путь в один конец, как в оригинале",
        "单向通道，与原版相同",
    ),
})
ALLEMAND_ITALIEN.update({
    "onglet_objets": (
        "Gegenstände",
        "Oggetti",
    ),
    "onglet_pieces": (
        "Räume und Türen",
        "Stanze e porte",
    ),
    "spoiler_masque_vue": (
        "{titre}: verborgen, um nichts zu verraten.",
        "{titre}: contenuto nascosto, per non svelarti nulla.",
    ),
    "seed_sans_ennemis": (
        "In diesem Seed sind die Gegner nicht gemischt.",
        "In questo seed i nemici non sono mescolati.",
    ),
    "seed_sans_portes": (
        "In diesem Seed sind die Türen nicht gemischt.",
        "In questo seed le porte non sono mescolate.",
    ),
    "col_ennemis_avant": (
        "Ursprüngliche Gegner",
        "Nemici originali",
    ),
    "col_porte": (
        "Tür",
        "Porta",
    ),
    "col_porte_mene": (
        "Führt jetzt zu",
        "Ora porta a",
    ),
    "carte_chemin": (
        "Weg finden",
        "Trova la strada",
    ),
    "note_chemin": (
        "Wähle den Raum, in dem du bist, und dein Ziel: Die Türen werden der Reihe nach angezeigt. Du kannst einen Teil des Namens oder die Nummer eingeben.",
        "Scegli la stanza in cui sei e quella da raggiungere: vedrai le porte da prendere, in ordine. Puoi scrivere parte del nome o il numero.",
    ),
    "chemin_de": (
        "Ich bin in",
        "Sono in",
    ),
    "chemin_vers": (
        "Ich will nach",
        "Vado a",
    ),
    "chemin_simple": (
        "Am einfachsten",
        "Il più semplice",
    ),
    "chemin_court": (
        "Am kürzesten",
        "Il più corto",
    ),
    "chemin_toutes": (
        "Alle Türen",
        "Tutte le porte",
    ),
    "col_chemin_de": (
        "Du bist in",
        "Sei in",
    ),
    "col_chemin_porte": (
        "Nimm die Tür, die führte nach",
        "Prendi la porta che portava a",
    ),
    "col_chemin_arrivee": (
        "Du kommst nach",
        "Arrivi in",
    ),
    "col_chemin_besoin": (
        "Du brauchst",
        "Ti serve",
    ),
    "chemin_resume": (
        "{n} Tür(en), davon {m} mit einer Bedingung.",
        "{n} porta/e da attraversare, di cui {m} con un requisito.",
    ),
    "chemin_deja": (
        "Du bist schon da.",
        "Ci sei già.",
    ),
    "chemin_aucun": (
        "Kein Weg zwischen diesen beiden Räumen gefunden.",
        "Nessuna strada trovata tra queste due stanze.",
    ),
    "chemin_apres": (
        "vorher in {piece} gewesen sein",
        "essere già passato da {piece}",
    ),
    "chemin_autre_cote": (
        "öffnet sich nur von der anderen Seite",
        "si apre solo dall'altro lato",
    ),
    "chemin_meme_piece": (
        "Die Tür in der Mitte des Raums",
        "La porta in mezzo alla stanza",
    ),
    "chemin_sans_retour": (
        "Weg ohne Rückkehr, wie im Originalspiel",
        "Passaggio senza ritorno, come nel gioco originale",
    ),
})
# malle n'importe où, option des portes aléatoires (29/12/2026)
T.update({
    "portes_malle": (
        "Malle n'importe où au début",
        "Item box anywhere at the start",
        "序盤はどこでもアイテムボックス",
        "Baúl en cualquier sitio al principio",
        "Baú em qualquer lado no início",
        "Сундук где угодно в начале игры",
        "开局随处打开道具箱",
    ),
    "note_portes_malle": (
        "Avec des portes mélangées, les pièces qui ont une malle peuvent être très loin, et l'inventaire se remplit vite. Coché : tu ouvres la malle où tu veux dès le début de la partie, avec la touche B du clavier ou L3 + R3 à la manette (touches par défaut), sauf pendant une cinématique ou un passage de porte. Dès que tu entres dans une pièce qui a une vraie malle, c'est fini pour le reste de la partie, et un message le dit en jeu. Même fonction que dans Archipelago.",
        "With shuffled doors, the rooms that have an item box can be very far away, and the inventory fills up quickly. Ticked: you open the item box wherever you like from the start of the game, with the B key on the keyboard or L3 + R3 on the controller (default keys), except during a cutscene or a door transition. As soon as you enter a room that has a real item box, it stops for the rest of the game, and an in-game message says so. Same feature as in Archipelago.",
        "ドアがシャッフルされていると、アイテムボックスのある部屋がとても遠いことがあり、インベントリはすぐにいっぱいになります。オン：ゲーム開始時から、キーボードの B キーまたはコントローラーの L3 + R3（初期設定のキー）で、どこでもアイテムボックスを開けます。ムービー中とドアの移動中は開けません。本物のアイテムボックスがある部屋に入ると、そのゲームでは以後使えなくなり、ゲーム内のメッセージで知らせます。Archipelago と同じ機能です。",
        "Con las puertas mezcladas, las salas que tienen un baúl pueden estar muy lejos, y el inventario se llena rápido. Marcada: abres el baúl donde quieras desde el principio de la partida, con la tecla B del teclado o L3 + R3 en el mando (teclas por defecto), salvo durante una escena o al cruzar una puerta. En cuanto entras en una sala que tiene un baúl de verdad, se acaba para el resto de la partida, y un mensaje lo dice en el juego. La misma función que en Archipelago.",
        "Com as portas baralhadas, as salas que têm um baú podem estar muito longe, e o inventário enche depressa. Marcada: abres o baú onde quiseres desde o início do jogo, com a tecla B do teclado ou L3 + R3 no comando (teclas predefinidas), exceto durante uma cena ou ao passar uma porta. Assim que entras numa sala que tem um baú de verdade, acaba para o resto do jogo, e uma mensagem avisa-te no jogo. A mesma função que no Archipelago.",
        "Когда двери перемешаны, комнаты с сундуком могут быть очень далеко, а инвентарь быстро заполняется. Включено: с самого начала игры сундук можно открыть где угодно клавишей B на клавиатуре или L3 + R3 на геймпаде (по умолчанию), кроме сцен и переходов через двери. Как только вы войдёте в комнату с настоящим сундуком, эта возможность отключится до конца игры, и игра сообщит об этом. Та же функция, что и в Archipelago.",
        "门被打乱后，有道具箱的房间可能非常远，而物品栏很快就会装满。勾选：从游戏开始起，你可以用键盘 B 键或手柄 L3 + R3（默认按键）随处打开道具箱，过场动画和过门时除外。一旦进入有真正道具箱的房间，本局之后就不能再这样打开，游戏内会有提示。与 Archipelago 中的功能相同。",
    ),
    "gen_portes_malle": (
        "Malle n'importe où, jusqu'à la première vraie malle.",
        "Item box anywhere, until the first real item box.",
        "どこでもアイテムボックス：本物を見つけるまで。",
        "Baúl en cualquier sitio, hasta el primer baúl de verdad.",
        "Baú em qualquer lado, até ao primeiro baú de verdade.",
        "Сундук где угодно, до первого настоящего сундука.",
        "随处打开道具箱，直到找到第一个真正的道具箱。",
    ),
})
ALLEMAND_ITALIEN.update({
    "portes_malle": (
        "Kiste am Anfang überall öffnen",
        "Baule ovunque all'inizio",
    ),
    "note_portes_malle": (
        "Mit gemischten Türen können die Räume mit einer Kiste sehr weit weg sein, und das Inventar füllt sich schnell. Angehakt: Du öffnest die Kiste von Spielbeginn an, wo du willst, mit der Taste B auf der Tastatur oder L3 + R3 auf dem Controller (Standardtasten), außer während einer Zwischensequenz oder eines Türübergangs. Sobald du einen Raum mit einer echten Kiste betrittst, ist das für den Rest des Spiels vorbei, und eine Meldung im Spiel sagt es. Dieselbe Funktion wie in Archipelago.",
        "Con le porte mescolate, le stanze che hanno un baule possono essere molto lontane, e l'inventario si riempie in fretta. Selezionata: apri il baule dove vuoi fin dall'inizio della partita, con il tasto B della tastiera o L3 + R3 sul controller (tasti predefiniti), tranne durante una scena o il passaggio di una porta. Appena entri in una stanza che ha un vero baule, finisce per il resto della partita, e un messaggio lo dice nel gioco. La stessa funzione di Archipelago.",
    ),
    "gen_portes_malle": (
        "Kiste überall, bis zur ersten echten Kiste.",
        "Baule ovunque, fino al primo vero baule.",
    ),
})
# digicode de la Gallery (408), option des portes aléatoires (25/12/2026)
T.update({
    "portes_digicode": (
        "Digicode de la salle médicale déjà ouvert",
        "Medical room keypad already unlocked",
        "医務室の電子ロックを解除済みにする",
        "Teclado de la sala médica ya abierto",
        "Teclado da sala médica já aberto",
        "Кодовый замок медкомнаты уже открыт",
        "医疗室密码门已解锁",
    ),
    "note_portes_digicode": (
        "Dans la résidence, une porte de la Gallery (408) est fermée par un digicode ; dans le jeu d'origine, elle mène à la Medical Room (409). Coché : la porte est déjà ouverte, tu n'as rien à savoir. Décoché : tu devras taper un code à 3 chiffres. Il change d'une partie à l'autre, donc celui d'un guide ou d'une ancienne partie peut être faux. Pour le trouver, va dans la salle de billard, la Rec Room (404), et allume les trois lampes : la couleur de chaque lampe indique la boule de billard à lire, et le nombre de traits sur son œil donne la place du chiffre dans le code. Tu pourras toujours atteindre cette salle avant d'avoir besoin de la porte. À décocher si tu connais cette énigme ou si tu veux la chercher.",
        "In the residence, one door of the Gallery (408) is locked by a keypad; in the original game it leads to the Medical Room (409). Ticked: the door is already open, you need no knowledge. Unticked: you must enter a 3-digit code. It changes from one playthrough to the next, so a code from a guide or an old game may be wrong. To find it, go to the pool table room, the Rec Room (404), and turn on the three lamps: each lamp's color tells you which pool ball to read, and the number of lines on its eye gives the digit's position in the code. You can always reach that room before you need the door. Untick it if you know this puzzle or want to solve it.",
        "寄宿舎の Gallery (408) には電子ロックのドアがあり、元のゲームでは Medical Room (409) に通じています。オン：ドアは最初から開いていて、何も知らなくて大丈夫です。オフ：3桁のコードを入力する必要があります。コードはプレイごとに変わるため、攻略サイトや以前のプレイのコードは違うことがあります。調べるには、ビリヤード台のある Rec Room (404) で3つのランプをつけます。ランプの色が見るべきボールを、目に描かれた線の数がその数字の位置を示します。ドアが必要になる前に、必ずこの部屋へ行けます。この謎を知っている人や自分で解きたい人はオフにしてください。",
        "En la residencia, una puerta de la Gallery (408) está cerrada con un teclado; en el juego original lleva a la Medical Room (409). Marcada: la puerta ya está abierta, no necesitas saber nada. Sin marcar: tendrás que introducir un código de 3 cifras. Cambia de una partida a otra, así que el de una guía o una partida anterior puede no servir. Para encontrarlo, ve a la sala de billar, la Rec Room (404), y enciende las tres lámparas: el color de cada una indica qué bola leer, y el número de líneas de su ojo da la posición de la cifra en el código. Siempre podrás llegar a esa sala antes de necesitar la puerta. Desmárcala si conoces este enigma o quieres resolverlo.",
        "Na residência, uma porta da Gallery (408) é trancada por um teclado; no jogo original leva à Medical Room (409). Marcada: a porta já está aberta, não precisas de saber nada. Desmarcada: terás de escrever um código de 3 algarismos. Muda de uma partida para outra, por isso o de um guia ou de uma partida antiga pode estar errado. Para o encontrares, vai à sala de bilhar, a Rec Room (404), e acende os três candeeiros: a cor de cada um indica que bola ler, e o número de traços no olho dá a posição do algarismo no código. Poderás sempre chegar a essa sala antes de precisares da porta. Desmarca se conheces este enigma ou queres resolvê-lo.",
        "В общежитии одна дверь в Gallery (408) закрыта кодовым замком; в оригинале она ведёт в Medical Room (409). Включено: дверь уже открыта, знать ничего не нужно. Выключено: придётся ввести код из 3 цифр. Он меняется от прохождения к прохождению, поэтому код из руководства или старой игры может не подойти. Чтобы его узнать, зайди в бильярдную, Rec Room (404), и включи три лампы: цвет лампы указывает, какой шар смотреть, а число линий на её глазе — место цифры в коде. До этой комнаты всегда можно добраться раньше, чем понадобится дверь. Выключи, если знаешь эту загадку или хочешь решить её.",
        "宿舍的 Gallery (408) 有一扇密码门，原版中通往 Medical Room (409)。勾选：门已打开，无需任何知识。不勾选：需要输入 3 位密码。密码每次游玩都会变化，因此攻略或旧存档中的密码可能不对。要找到密码，请前往有台球桌的 Rec Room (404)，打开三盏灯：灯的颜色表示要看哪颗球，灯上眼睛的线条数表示该数字在密码中的位置。在需要这扇门之前，你一定能到达那个房间。如果你了解这个谜题或想自己解开，请取消勾选。",
    ),
    "gen_digicode_ouvert": (
        "Digicode de la salle médicale : déjà ouvert.",
        "Medical room keypad: already unlocked.",
        "医務室の電子ロック：解除済み。",
        "Teclado de la sala médica: ya abierto.",
        "Teclado da sala médica: já aberto.",
        "Кодовый замок медкомнаты: уже открыт.",
        "医疗室密码门：已解锁。",
    ),
    "gen_digicode_ferme": (
        "Digicode de la salle médicale : code à trouver.",
        "Medical room keypad: code to be found.",
        "医務室の電子ロック：コードを探す必要あり。",
        "Teclado de la sala médica: hay que encontrar el código.",
        "Teclado da sala médica: é preciso encontrar o código.",
        "Кодовый замок медкомнаты: код нужно найти.",
        "医疗室密码门：需要找到密码。",
    ),
})
ALLEMAND_ITALIEN.update({
    "portes_digicode": (
        "Tastenfeld des Medizinraums bereits offen",
        "Tastierino della sala medica già sbloccato",
    ),
    "note_portes_digicode": (
        "In der Residenz ist eine Tür der Gallery (408) mit einem Tastenfeld verschlossen; im Originalspiel führt sie zum Medical Room (409). Angehakt: Die Tür ist schon offen, du musst nichts wissen. Nicht angehakt: Du musst einen dreistelligen Code eingeben. Er ändert sich bei jedem Durchgang, daher kann ein Code aus einem Guide oder einem alten Spiel falsch sein. Du findest ihn im Billardraum, dem Rec Room (404): Schalte die drei Lampen ein. Die Farbe jeder Lampe zeigt, welche Kugel du ablesen musst, und die Zahl der Striche auf ihrem Auge gibt die Stelle der Ziffer im Code an. Du kannst diesen Raum immer erreichen, bevor du die Tür brauchst. Entferne das Häkchen, wenn du das Rätsel kennst oder lösen willst.",
        "Nella residenza, una porta della Gallery (408) è chiusa da un tastierino; nel gioco originale porta alla Medical Room (409). Selezionata: la porta è già aperta, non devi sapere nulla. Non selezionata: dovrai inserire un codice di 3 cifre. Cambia da una partita all'altra, quindi quello di una guida o di una vecchia partita può essere sbagliato. Per trovarlo, vai nella sala del biliardo, la Rec Room (404), e accendi le tre lampade: il colore di ognuna indica quale palla leggere, e il numero di linee sul suo occhio dà la posizione della cifra nel codice. Potrai sempre raggiungere quella stanza prima di aver bisogno della porta. Deselezionala se conosci questo enigma o vuoi risolverlo.",
    ),
    "gen_digicode_ouvert": (
        "Tastenfeld des Medizinraums: bereits offen.",
        "Tastierino della sala medica: già sbloccato.",
    ),
    "gen_digicode_ferme": (
        "Tastenfeld des Medizinraums: Code muss gefunden werden.",
        "Tastierino della sala medica: codice da trovare.",
    ),
})
# sauvetage de Rebecca sans compte à rebours, option des portes aléatoires (25/12/2026)
T.update({
    "portes_rebecca": (
        "Sauver Rebecca sans compte à rebours",
        "Save Rebecca without a countdown",
        "制限時間なしでレベッカを救出",
        "Salvar a Rebecca sin cuenta atrás",
        "Salvar Rebecca sem contagem decrescente",
        "Спасение Ребекки без ограничения времени",
        "营救瑞贝卡无倒计时",
    ),
    "note_portes_rebecca": (
        "Avec Chris, entrer dans la Courtyard Study (119) lance une cinématique, puis un compte à rebours de quelques minutes : si tu n'arrives pas à temps auprès de Rebecca, dans la Small Library (206), elle meurt et la meilleure fin est perdue. Avec des portes mélangées, cette pièce peut être très loin. Coché : tu prends tout le temps que tu veux pour la rejoindre. Une fois dans la pièce, il faut quand même la sauver du Hunter : si tu repars sans l'aider, elle meurt. Décoché : le compte à rebours est le même que dans le jeu d'origine ; pour réussir, il faut déjà connaître le chemin jusqu'à cette pièce, ou avoir de la chance. Dans les deux cas, la partie peut toujours être finie.",
        "With Chris, entering the Courtyard Study (119) starts a cutscene, then a countdown of a few minutes: if you do not reach Rebecca in time, in the Small Library (206), she dies and the best ending is lost. With shuffled doors, that room can be very far away. Ticked: take all the time you want to reach her. Once in the room, you still have to save her from the Hunter: if you leave without helping her, she dies. Unticked: the countdown is the same as in the original game; to succeed, you must already know the way to that room, or be lucky. Either way, the game can always be finished.",
        "クリスで Courtyard Study (119) に入るとムービーが流れ、その後数分の制限時間が始まります。時間内に Small Library (206) のレベッカのもとへ着けないと、彼女は死亡し、最良のエンディングは見られなくなります。ドアがシャッフルされていると、この部屋がとても遠いことがあります。オン：好きなだけ時間をかけて向かえます。部屋に入ったら、ハンターから彼女を救う必要があり、助けずに立ち去ると死亡します。オフ：制限時間は元のゲームと同じです。成功するには、その部屋への道をすでに知っているか、運が必要です。どちらの場合も、ゲームは必ずクリアできます。",
        "Con Chris, al entrar en la Courtyard Study (119) empieza una escena y luego una cuenta atrás de unos minutos: si no llegas a tiempo junto a Rebecca, en la Small Library (206), ella muere y se pierde el mejor final. Con las puertas mezcladas, esa sala puede estar muy lejos. Marcada: tómate todo el tiempo que quieras para llegar. Una vez en la sala, todavía tienes que salvarla del Hunter: si te vas sin ayudarla, muere. Sin marcar: la cuenta atrás es la misma que en el juego original; para lograrlo, tienes que conocer ya el camino hasta esa sala o tener suerte. En ambos casos, la partida siempre se puede terminar.",
        "Com Chris, entrar na Courtyard Study (119) inicia uma cena e depois uma contagem decrescente de alguns minutos: se não chegares a tempo a Rebecca, na Small Library (206), ela morre e o melhor final perde-se. Com as portas baralhadas, essa sala pode estar muito longe. Marcada: demora o tempo que quiseres a chegar até ela. Dentro da sala, ainda tens de a salvar do Hunter: se saíres sem a ajudar, ela morre. Desmarcada: a contagem é a mesma do jogo original; para conseguires, já tens de conhecer o caminho até essa sala ou ter sorte. Nos dois casos, a partida pode sempre ser terminada.",
        "Когда Крис входит в Courtyard Study (119), начинается сцена, а затем отсчёт в несколько минут: если не успеть к Ребекке в Small Library (206), она погибнет, и лучшая концовка будет потеряна. Когда двери перемешаны, эта комната может быть очень далеко. Включено: добирайся до неё сколько угодно. В самой комнате её всё равно нужно спасти от Охотника: если уйти, не помогая, она погибнет. Выключено: отсчёт такой же, как в оригинале; чтобы успеть, нужно уже знать дорогу до этой комнаты или надеяться на удачу. В обоих случаях игру всегда можно пройти.",
        "使用克里斯时，进入 Courtyard Study (119) 会触发过场动画，随后开始几分钟的倒计时：如果没有及时赶到 Small Library (206) 的瑞贝卡身边，她就会死亡，并失去最佳结局。门被打乱后，那个房间可能非常远。勾选：你可以不限时间地赶过去。进入房间后，仍然需要从猎杀者手中救下她：如果不帮忙就离开，她会死亡。不勾选：倒计时与原版相同；要成功，你需要已经知道去那个房间的路，或者靠运气。无论哪种情况，游戏都一定可以通关。",
    ),
    "gen_rebecca": (
        "Sauvetage de Rebecca : sans compte à rebours.",
        "Saving Rebecca: no countdown.",
        "レベッカの救出：制限時間なし。",
        "Rescate de Rebecca: sin cuenta atrás.",
        "Resgate de Rebecca: sem contagem decrescente.",
        "Спасение Ребекки: без ограничения времени.",
        "营救瑞贝卡：无倒计时。",
    ),
})
ALLEMAND_ITALIEN.update({
    "portes_rebecca": (
        "Rebecca ohne Countdown retten",
        "Salvare Rebecca senza conto alla rovescia",
    ),
    "note_portes_rebecca": (
        "Mit Chris startet beim Betreten des Courtyard Study (119) eine Zwischensequenz und danach ein Countdown von einigen Minuten: Bist du nicht rechtzeitig bei Rebecca in der Small Library (206), stirbt sie und das beste Ende ist verloren. Mit gemischten Türen kann dieser Raum sehr weit weg sein. Angehakt: Du kannst dir beliebig viel Zeit lassen. Im Raum musst du sie trotzdem vor dem Hunter retten: Gehst du, ohne ihr zu helfen, stirbt sie. Nicht angehakt: Der Countdown ist wie im Originalspiel; um es zu schaffen, musst du den Weg zu diesem Raum schon kennen oder Glück haben. In beiden Fällen kann das Spiel immer beendet werden.",
        "Con Chris, entrare nella Courtyard Study (119) avvia una scena e poi un conto alla rovescia di pochi minuti: se non raggiungi in tempo Rebecca, nella Small Library (206), lei muore e il finale migliore è perso. Con le porte mescolate, quella stanza può essere molto lontana. Selezionata: prenditi tutto il tempo che vuoi per raggiungerla. Una volta nella stanza, devi comunque salvarla dall'Hunter: se te ne vai senza aiutarla, muore. Non selezionata: il conto alla rovescia è lo stesso del gioco originale; per riuscirci devi già conoscere la strada per quella stanza, o avere fortuna. In entrambi i casi, la partita può sempre essere finita.",
    ),
    "gen_rebecca": (
        "Rebeccas Rettung: ohne Countdown.",
        "Salvataggio di Rebecca: senza conto alla rovescia.",
    ),
})
# ennemis aléatoires dans Archipelago (31/12/2026)
T.update({
    "ap_ennemis": (
        "Ennemis mélangés : {n} dans ta partie.",
        "Enemies shuffled: {n} in your game.",
        "敵をシャッフルしました：{n} 体。",
        "Enemigos mezclados: {n} en tu partida.",
        "Inimigos baralhados: {n} no teu jogo.",
        "Враги перемешаны: {n} в твоей игре.",
        "敌人已随机：你的游戏中有 {n} 个。"),
    "ap_ennemis_fichiers": (
        "Ennemis non mélangés : il manque leurs fichiers. Onglet Générer > Ennemis : extrais-les (jeu fermé), puis réactive la partie Archipelago.",
        "Enemies not shuffled: their files are missing. Generate tab > Enemies: extract them (game closed), then activate the Archipelago game again.",
        "敵はシャッフルされていません：敵のファイルがありません。「シード生成」タブ > 敵 で作成し（ゲームは終了しておく）、もう一度 Archipelago を有効にしてください。",
        "Enemigos sin mezclar: faltan sus archivos. Pestaña Generar > Enemigos: créalos (juego cerrado) y vuelve a activar la partida de Archipelago.",
        "Inimigos não baralhados: faltam os ficheiros deles. Separador Gerar > Inimigos: cria-os (jogo fechado) e ativa de novo o jogo do Archipelago.",
        "Враги не перемешаны: нет их файлов. Вкладка генерации > Враги: создай их (игра закрыта), затем снова активируй игру Archipelago.",
        "敌人未随机：缺少敌人文件。在“生成”页 > 敌人 中创建（先关闭游戏），然后重新启用 Archipelago 游戏。"),
    "ap_ennemis_erreur": (
        "Ennemis non mélangés : pas de relevé pour ce personnage et cette difficulté.",
        "Enemies not shuffled: no data for this character and difficulty.",
        "敵はシャッフルされていません：このキャラクターと難易度のデータがありません。",
        "Enemigos sin mezclar: no hay datos para este personaje y esta dificultad.",
        "Inimigos não baralhados: não há dados para esta personagem e esta dificuldade.",
        "Враги не перемешаны: нет данных для этого персонажа и сложности.",
        "敌人未随机：没有该角色和难度的数据。"),
})
ALLEMAND_ITALIEN.update({
    "ap_ennemis": ("Gegner gemischt: {n} in deinem Spiel.",
        "Nemici mescolati: {n} nella tua partita."),
    "ap_ennemis_fichiers": ("Gegner nicht gemischt: Ihre Dateien fehlen. Tab Generieren > Gegner: Erstelle sie (Spiel geschlossen) und aktiviere die Archipelago-Partie erneut.",
        "Nemici non mescolati: mancano i loro file. Scheda Genera > Nemici: creali (gioco chiuso), poi riattiva la partita Archipelago."),
    "ap_ennemis_erreur": ("Gegner nicht gemischt: Keine Daten für diese Figur und Schwierigkeit.",
        "Nemici non mescolati: nessun dato per questo personaggio e questa difficoltà."),
})
# zombie Forest (One Dangerous Zombie), option Pour les fous (18/12/2026)
T.update({
    "forest_dangereux": ("Zombie très dangereux (Forest)", "One Dangerous Zombie (Forest)", "とても危険なゾンビ（フォレスト）",
                         "Zombi muy peligroso (Forest)", "Zombie muito perigoso (Forest)", "Очень опасный зомби (Форест)",
                         "极度危险的僵尸（福里斯特）"),
    "note_forest_dangereux": (
        "Forest, couvert de grenades, peut apparaître à 6 endroits du manoir (bonus « One Dangerous Zombie »). Si tu lui tires dessus, il explose : game over immédiat. Sans cette option, il est retiré, même si le bonus est débloqué dans ton jeu. Avec les ennemis aléatoires, ces 6 pièces gardent leurs ennemis d'origine.",
        "Forest, covered in grenades, can appear in 6 places of the mansion (\"One Dangerous Zombie\" bonus). If you shoot him, he explodes: instant game over. Without this option he is removed, even if the bonus is unlocked in your game. With random enemies, these 6 rooms keep their original enemies.",
        "手榴弾を身につけたフォレストが洋館の6か所に現れることがあります（ボーナス「One Dangerous Zombie」）。撃つと爆発し、即ゲームオーバーになります。このオプションがない場合、ボーナスが解放済みでも出現しません。敵もランダムの場合、この6部屋の敵は元のままです。",
        "Forest, cubierto de granadas, puede aparecer en 6 lugares de la mansión (bonus «One Dangerous Zombie»). Si le disparas, explota: game over inmediato. Sin esta opción se retira, aunque el bonus esté desbloqueado en tu juego. Con los enemigos aleatorios, esas 6 salas conservan sus enemigos originales.",
        "Forest, coberto de granadas, pode aparecer em 6 lugares da mansão (bónus \"One Dangerous Zombie\"). Se disparares contra ele, explode: game over imediato. Sem esta opção é removido, mesmo com o bónus desbloqueado no teu jogo. Com os inimigos aleatórios, essas 6 salas mantêm os inimigos originais.",
        "Форест, обвешанный гранатами, может появиться в 6 местах особняка (бонус «One Dangerous Zombie»). Если выстрелить в него, он взорвётся: мгновенный конец игры. Без этой опции его нет, даже если бонус открыт в твоей игре. При случайных врагах в этих 6 комнатах остаются обычные враги.",
        "挂满手榴弹的福里斯特可能出现在洋馆的 6 个地点（奖励「One Dangerous Zombie」）。向他开枪就会爆炸：立即游戏结束。不勾选此选项时，即使游戏中已解锁该奖励，他也不会出现。启用随机敌人时，这 6 个房间保留原本的敌人。"),
})
ALLEMAND_ITALIEN.update({
    "forest_dangereux": ("Sehr gefährlicher Zombie (Forest)", "Zombi molto pericoloso (Forest)"),
    "note_forest_dangereux": (
        "Forest, mit Granaten behängt, kann an 6 Stellen der Villa auftauchen (Bonus „One Dangerous Zombie“). Schießt du auf ihn, explodiert er: sofortiges Game Over. Ohne diese Option wird er entfernt, auch wenn der Bonus in deinem Spiel freigeschaltet ist. Bei zufälligen Gegnern behalten diese 6 Räume ihre ursprünglichen Gegner.",
        "Forest, coperto di granate, può comparire in 6 punti della villa (bonus «One Dangerous Zombie»). Se gli spari, esplode: game over immediato. Senza questa opzione viene rimosso, anche se il bonus è sbloccato nel tuo gioco. Con i nemici casuali, queste 6 stanze mantengono i nemici originali."),
})
# « Pour les fous » : pourquoi ces options sont dangereuses (Jojo, 22/12/2026)
T.update({
    "note_fous": (
        "Ces options retirent des sécurités du randomizer : tu peux rester enfermé, perdre un objet important, mourir d'un coup ou te retrouver avec une partie impossible à finir. Lis bien chaque description avant d'activer, et garde plusieurs sauvegardes.",
        "These options remove some of the randomizer's safeguards: you can get locked in, lose an important item, die instantly or end up with a game that cannot be finished. Read each description carefully before turning one on, and keep several saves.",
        "これらのオプションは、ランダマイザーの安全対策の一部を外します。閉じ込められる、重要なアイテムを失う、即死する、クリア不可能になるといったことが起こり得ます。有効にする前に各説明をよく読み、セーブデータは複数残しておいてください。",
        "Estas opciones quitan protecciones del randomizer: puedes quedarte encerrado, perder un objeto importante, morir al instante o acabar con una partida imposible de terminar. Lee bien cada descripción antes de activarla y guarda varias partidas.",
        "Estas opções retiram proteções do randomizer: podes ficar preso, perder um item importante, morrer de imediato ou acabar com um jogo impossível de terminar. Lê bem cada descrição antes de ativares e mantém vários jogos guardados.",
        "Эти опции снимают часть защит рандомайзера: можно оказаться взаперти, потерять важный предмет, мгновенно погибнуть или получить игру, которую невозможно пройти. Внимательно читай каждое описание перед включением и храни несколько сохранений.",
        "这些选项会取消随机器的部分保护：你可能被困住、丢失重要物品、瞬间死亡，甚至导致游戏无法通关。启用前请仔细阅读每条说明，并保留多个存档。"),
})
ALLEMAND_ITALIEN.update({
    "note_fous": (
        "Diese Optionen heben Schutzmaßnahmen des Randomizers auf: Du kannst eingesperrt werden, einen wichtigen Gegenstand verlieren, sofort sterben oder ein Spiel haben, das sich nicht beenden lässt. Lies jede Beschreibung genau, bevor du sie aktivierst, und behalte mehrere Spielstände.",
        "Queste opzioni tolgono alcune protezioni del randomizer: puoi restare chiuso dentro, perdere un oggetto importante, morire all'istante o ritrovarti con una partita impossibile da finire. Leggi bene ogni descrizione prima di attivarla e conserva più salvataggi."),
})
for _cle, _traductions in ALLEMAND_ITALIEN.items():
    T[_cle] = T[_cle] + _traductions


def tr(cle, langue="fr", **valeurs):
    """Texte de la clé dans la langue demandée (français si la langue ou la clé manque)."""
    textes = T.get(cle)
    if textes is None:
        return cle
    i = ORDRE.index(langue) if langue in ORDRE else 0
    texte = textes[i] or textes[0]
    return texte.format(**valeurs) if valeurs else texte


class Msg:
    """Message traduit au moment de l'affichage (et non de sa création) : le journal de l'application peut ainsi
    être réaffiché dans une autre langue. Les valeurs peuvent elles-mêmes être des Msg."""

    def __init__(self, cle, *suite, **valeurs):
        self.cle, self.suite, self.valeurs = cle, suite, valeurs

    def en(self, langue):
        valeurs = {k: rendre(v, langue) for k, v in self.valeurs.items()}
        texte = tr(self.cle, langue, **valeurs) if self.cle else ""
        return texte + "".join(rendre(s, langue) for s in self.suite)


def rendre(texte, langue):
    """Texte d'un Msg dans la langue demandée ; une chaîne ordinaire est rendue telle quelle."""
    return texte.en(langue) if isinstance(texte, Msg) else str(texte)


def langue_systeme():
    """Langue du système (Windows ou Linux) si elle est disponible, sinon l'anglais."""
    import sys
    if sys.platform != "win32":
        import os
        for variable in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
            valeur = os.environ.get(variable, "")
            if valeur and valeur not in ("C", "POSIX"):
                code = valeur.split(":")[0][:2].lower()
                return code if code in LANGUES else PAR_DEFAUT
        return PAR_DEFAUT
    try:
        import ctypes
        primaire = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        return {0x0C: "fr", 0x09: "en", 0x11: "ja", 0x0A: "es", 0x16: "pt", 0x19: "ru", 0x04: "zh", 0x07: "de",
                0x10: "it"}.get(
            primaire, PAR_DEFAUT)
    except Exception:
        return PAR_DEFAUT


def verifier():
    """Contrôle : chaque clé a ses 9 traductions et les mêmes {variables} dans chaque langue."""
    import string
    problemes = []
    for cle, textes in T.items():
        if len(textes) != len(ORDRE):
            problemes.append(f"{cle} : {len(textes)} traductions au lieu de {len(ORDRE)}")
            continue
        ref = {v for _, v, _, _ in string.Formatter().parse(textes[0]) if v}
        for code, texte in zip(ORDRE, textes):
            noms = {v for _, v, _, _ in string.Formatter().parse(texte) if v}
            if noms != ref:
                problemes.append(f"{cle} [{code}] : variables {sorted(noms)} au lieu de {sorted(ref)}")
    return problemes


if __name__ == "__main__":
    p = verifier()
    print("\n".join(p) if p else f"OK : {len(T)} textes × {len(ORDRE)} langues")
