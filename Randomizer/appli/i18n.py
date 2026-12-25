"""Traductions : toutes celles de textes.py (lues, jamais modifiées) + les quelques textes propres au prototype.

Ordre des langues : celui de textes.ORDRE (fr, en, ja, es, pt, ru, zh, de, it)."""
import textes

# Textes nouveaux du prototype (9 langues, même ordre que textes.ORDRE)
NOUVEAUX = {
    "nav_accueil": ("Accueil", "Home", "ホーム", "Inicio", "Início", "Главная", "主页", "Start", "Home"),
    "nav_seed": ("Ma seed", "My seed", "マイシード", "Mi seed", "Minha seed", "Мой сид", "我的种子", "Mein Seed",
                 "Il mio seed"),
    "nav_projet": ("Projet", "Project", "プロジェクト", "Proyecto", "Projeto", "Проект", "项目", "Projekt", "Progetto"),
    "accueil_sous": ("Trois étapes, une seule fois : le jeu, la DLL, puis une seed.",
                     "Three one-time steps: the game, the DLL, then a seed.",
                     "最初に一度だけ：ゲーム、DLL、そしてシード。",
                     "Tres pasos, una sola vez: el juego, la DLL y una seed.",
                     "Três passos, uma única vez: o jogo, a DLL e uma seed.",
                     "Три шага, один раз: игра, DLL, затем сид.",
                     "三个步骤，只需一次：游戏、DLL，然后是种子。",
                     "Drei einmalige Schritte: das Spiel, die DLL, dann ein Seed.",
                     "Tre passaggi, una volta sola: il gioco, la DLL, poi un seed."),
    "etape_jeu": ("Dossier du jeu", "Game folder", "ゲームフォルダー", "Carpeta del juego", "Pasta do jogo",
                  "Папка игры", "游戏文件夹", "Spielordner", "Cartella del gioco"),
    "etape_dll": ("DLL du randomizer", "Randomizer DLL", "ランダマイザーDLL", "DLL del randomizer",
                  "DLL do randomizer", "DLL рандомайзера", "随机器 DLL", "Randomizer-DLL", "DLL del randomizer"),
    "etape_seed": ("Seed installée", "Installed seed", "導入済みシード", "Seed instalada", "Seed instalada",
                   "Установленный сид", "已安装的种子", "Installierter Seed", "Seed installato"),
    "recherche_jeu": ("Vérification du jeu…", "Checking the game…", "ゲームを確認中…", "Comprobando el juego…",
                      "Verificando o jogo…", "Проверка игры…", "正在检查游戏…", "Spiel wird geprüft…",
                      "Verifica del gioco…"),
    "aller_generer": ("Créer une seed", "Create a seed", "シードを作成", "Crear una seed", "Criar uma seed",
                      "Создать сид", "创建种子", "Seed erstellen", "Crea un seed"),
    "prereglages": ("Préréglages", "Presets", "プリセット", "Ajustes rápidos", "Predefinições", "Пресеты", "预设",
                    "Vorlagen", "Preimpostazioni"),
    "preset_decouverte": ("Découverte", "Discovery", "おためし", "Descubrimiento", "Descoberta", "Знакомство", "入门",
                          "Einstieg", "Scoperta"),
    "preset_classique": ("Classique", "Classic", "クラシック", "Clásico", "Clássico", "Классика", "经典", "Klassisch",
                         "Classico"),
    "preset_chaos": ("Chaos", "Chaos", "カオス", "Caos", "Caos", "Хаос", "混沌", "Chaos", "Caos"),
    "options_actives": ("{n} options actives", "{n} active options", "有効なオプション {n} 個",
                        "{n} opciones activas", "{n} opções ativas", "Активных опций: {n}", "{n} 个选项已启用",
                        "{n} aktive Optionen", "{n} opzioni attive"),
    "option_active": ("{n} option active", "{n} active option", "有効なオプション {n} 個", "{n} opción activa",
                      "{n} opção ativa", "Активных опций: {n}", "{n} 个选项已启用", "{n} aktive Option",
                      "{n} opzione attiva"),
    "resume": ("Votre seed", "Your seed", "あなたのシード", "Tu seed", "Sua seed", "Ваш сид", "你的种子", "Dein Seed",
               "Il tuo seed"),
    "install_jeu_lance": ("Le jeu est lancé : ferme-le avant d'installer quoi que ce soit dans son dossier.",
                          "The game is running: close it before installing anything in its folder.",
                          "ゲームが起動中です。フォルダーに何かを導入する前に閉じてください。",
                          "El juego está abierto: ciérralo antes de instalar nada en su carpeta.",
                          "O jogo está aberto: feche-o antes de instalar algo na pasta dele.",
                          "Игра запущена: закройте её, прежде чем что-либо устанавливать в её папку.",
                          "游戏正在运行：请先关闭游戏，再向其文件夹安装任何内容。",
                          "Das Spiel läuft: Schließe es, bevor du etwas in seinem Ordner installierst.",
                          "Il gioco è avviato: chiudilo prima di installare qualcosa nella sua cartella."),
    "jeu_tourne": ("Jeu en cours", "Game running", "ゲーム実行中", "Juego en curso", "Jogo em execução",
                   "Игра запущена", "游戏运行中", "Spiel läuft", "Gioco in corso"),
    "journal": ("Journal", "Log", "ログ", "Registro", "Registro", "Журнал", "日志", "Protokoll", "Registro"),
    "credits": ("Crédits", "Credits", "クレジット", "Créditos", "Créditos", "Авторы", "致谢", "Mitwirkende", "Crediti"),
    "ap_yaml_difficulte": (
        "Pas de .yaml créé : Archipelago ne prend pas encore en charge {perso} en {diff}. Choisis dans l'onglet "
        "Générer une combinaison acceptée ({acceptes}), puis recrée le .yaml.",
        "No .yaml created: Archipelago does not support {perso} on {diff} yet. In the Generate tab, pick a supported "
        "combination ({acceptes}), then create the .yaml again.",
        ".yaml は作成されませんでした：Archipelago は {perso}（{diff}）にまだ対応していません。シード生成タブで対応する"
        "組み合わせ（{acceptes}）を選んでから、もう一度 .yaml を作成してください。",
        "No se ha creado el .yaml: Archipelago aún no admite a {perso} en {diff}. En la pestaña Generar, elige una "
        "combinación admitida ({acceptes}) y vuelve a crear el .yaml.",
        "Nenhum .yaml criado: o Archipelago ainda não suporta {perso} em {diff}. Na aba Gerar, escolha uma "
        "combinação suportada ({acceptes}) e crie o .yaml de novo.",
        ".yaml не создан: Archipelago пока не поддерживает {perso} на сложности «{diff}». Во вкладке генерации "
        "выберите поддерживаемый вариант ({acceptes}) и создайте .yaml заново.",
        "未创建 .yaml：Archipelago 暂不支持 {perso}（{diff}）。请在“生成”页选择受支持的组合（{acceptes}），然后重新创建 .yaml。",
        "Keine .yaml erstellt: Archipelago unterstützt {perso} auf {diff} noch nicht. Wähle im Tab Generieren eine "
        "unterstützte Kombination ({acceptes}) und erstelle die .yaml erneut.",
        "Nessun .yaml creato: Archipelago non supporta ancora {perso} in {diff}. Nella scheda Genera scegli una "
        "combinazione supportata ({acceptes}), poi ricrea il .yaml."),
    "ap_yaml_reprend": (
        "Le .yaml reprend le personnage, la difficulté et les options de l'onglet Générer : {choix}.",
        "The .yaml uses the character, difficulty and options of the Generate tab: {choix}.",
        ".yaml にはシード生成タブのキャラクター、難易度、オプションが使われます：{choix}。",
        "El .yaml usa el personaje, la dificultad y las opciones de la pestaña Generar: {choix}.",
        "O .yaml usa o personagem, a dificuldade e as opções da aba Gerar: {choix}.",
        ".yaml использует персонажа, сложность и опции вкладки генерации: {choix}.",
        ".yaml 使用“生成”页中的角色、难度和选项：{choix}。",
        "Die .yaml übernimmt Figur, Schwierigkeit und Optionen aus dem Tab Generieren: {choix}.",
        "Il .yaml usa personaggio, difficoltà e opzioni della scheda Genera: {choix}."),
    "role_nico": ("Bêta-test, relevés des objets et relevés complets de Chris et Jill en Expert · aide aux relevés des ennemis · beaucoup d'idées de fonctions et de conseils sur le design de l'appli\nIdée de Chris qui tire au lance-roquettes sur le traîneau de Noël",
                  "Beta testing, item surveys and full surveys of Chris and Jill on Expert · help with the enemy surveys · many feature ideas and much advice on the app's design\nIdea of Chris firing the rocket launcher at Santa's sleigh",
                  "ベータテスト、アイテム調査、クリスとジル（エキスパート）の全調査・敵の調査への協力・多くの機能の提案とアプリのデザインへの助言\nサンタのそりをロケットランチャーで撃つクリスのアイデア",
                  "Pruebas beta, registro de objetos y registro completo de Chris y Jill en Experto · ayuda con el registro de enemigos · muchas ideas de funciones y consejos sobre el diseño de la aplicación\nIdea de Chris disparando el lanzacohetes al trineo de Navidad",
                  "Testes beta, levantamento dos itens e levantamentos completos de Chris e Jill no Especialista · ajuda no levantamento dos inimigos · muitas ideias de funções e conselhos sobre o design do aplicativo\nIdeia do Chris disparando o lança-foguetes no trenó de Natal",
                  "Бета-тестирование, сбор предметов и полный обход за Криса и Джилл на «Эксперте» · помощь в сборе данных о врагах · много идей новых функций и советов по дизайну приложения\nИдея с Крисом, стреляющим из ракетницы по саням Санты",
                  "测试、物品记录及克里斯和吉尔“专家”难度的完整记录 · 协助记录敌人 · 提出许多功能创意和应用设计建议\n克里斯用火箭筒射击圣诞雪橇的创意",
                  "Betatest, Erfassung der Gegenstände und vollständige Erfassung von Chris und Jill auf Experte · Hilfe bei der Erfassung der Gegner · viele Ideen für Funktionen und Ratschläge zum Design der App\nIdee: Chris schießt mit dem Raketenwerfer auf den Weihnachtsschlitten",
                  "Beta test, rilevamento degli oggetti e rilevamenti completi di Chris e Jill in Esperto · aiuto nel rilevamento dei nemici · molte idee per le funzioni e consigli sul design dell'app\nIdea di Chris che spara con il lanciarazzi alla slitta di Natale"),
    "ap_tuile_active": ("Archipelago activé", "Archipelago enabled", "Archipelago 有効", "Archipelago activado",
                        "Archipelago ativado", "Archipelago включён", "Archipelago 已启用", "Archipelago aktiviert",
                        "Archipelago attivato"),
    "ap_tuile_inactive": ("Archipelago désactivé", "Archipelago disabled", "Archipelago 無効", "Archipelago desactivado",
                          "Archipelago desativado", "Archipelago выключен", "Archipelago 未启用",
                          "Archipelago deaktiviert", "Archipelago disattivato"),
    "role_nefer": ("Bêta-test, relevés des objets et relevés complets de Jill en Très facile et Normal, et de Chris en Normal · aide aux relevés des ennemis · beaucoup d'idées de fonctions et de conseils sur le design de l'appli",
                   "Beta testing, item surveys and full surveys of Jill on Very Easy and Normal, and Chris on Normal · help with the enemy surveys · many feature ideas and much advice on the app's design",
                   "ベータテスト、アイテム調査、ジル（ベリーイージー、ノーマル）とクリス（ノーマル）の全調査・敵の調査への協力・多くの機能の提案とアプリのデザインへの助言",
                   "Pruebas beta, registro de objetos y registro completo de Jill en Muy fácil y Normal, y de Chris en Normal · ayuda con el registro de enemigos · muchas ideas de funciones y consejos sobre el diseño de la aplicación",
                   "Testes beta, levantamento dos itens e levantamentos completos de Jill no Muito fácil e Normal, e de Chris no Normal · ajuda no levantamento dos inimigos · muitas ideias de funções e conselhos sobre o design do aplicativo",
                   "Бета-тестирование, сбор предметов и полный обход за Джилл на «Очень легко» и «Нормально» и за Криса на «Нормально» · помощь в сборе данных о врагах · много идей новых функций и советов по дизайну приложения",
                   "测试、物品记录及吉尔“非常简单”和“普通”、克里斯“普通”难度的完整记录 · 协助记录敌人 · 提出许多功能创意和应用设计建议",
                   "Betatest, Erfassung der Gegenstände und vollständige Erfassung von Jill auf Sehr leicht und Normal sowie Chris auf Normal · Hilfe bei der Erfassung der Gegner · viele Ideen für Funktionen und Ratschläge zum Design der App",
                   "Beta test, rilevamento degli oggetti e rilevamenti completi di Jill in Molto facile e Normale, e di Chris in Normale · aiuto nel rilevamento dei nemici · molte idee per le funzioni e consigli sul design dell'app"),
    "musique_activer": ("Musique de fond : activer", "Background music: turn on", "BGM：オンにする",
                        "Música de fondo: activar", "Música de fundo: ativar", "Фоновая музыка: включить",
                        "背景音乐：开启", "Hintergrundmusik: einschalten", "Musica di sottofondo: attiva"),
    "musique_couper": ("Musique de fond : couper", "Background music: turn off", "BGM：オフにする",
                       "Música de fondo: silenciar", "Música de fundo: silenciar", "Фоновая музыка: выключить",
                       "背景音乐：关闭", "Hintergrundmusik: ausschalten", "Musica di sottofondo: disattiva"),
    "musique_volume": ("Volume de la musique", "Music volume", "音楽の音量", "Volumen de la música", "Volume da música",
                       "Громкость музыки", "音乐音量", "Musiklautstärke", "Volume della musica"),
    "role_bana": ("Création du logo\nIdée du danseur d'Halloween",
                  "Logo design\nIdea for the Halloween dancer",
                  "ロゴ制作\nハロウィンのダンサーの発案",
                  "Creación del logotipo\nIdea del bailarín de Halloween",
                  "Criação do logotipo\nIdeia do dançarino de Halloween",
                  "Создание логотипа\nИдея танцора на Хэллоуин",
                  "标志设计\n万圣节舞者的创意",
                  "Gestaltung des Logos\nIdee für den Halloween-Tänzer",
                  "Creazione del logo\nIdea del ballerino di Halloween"),
    "role_arver": ("Test et relevés complets de Chris en Très facile et Jill en Facile", "Testing and full surveys of Chris on Very Easy and Jill on Easy",
                   "テスト、クリス（ベリーイージー）とジル（イージー）の全調査", "Pruebas y registro completo de Chris en Muy fácil y Jill en Fácil",
                   "Testes e levantamentos completos de Chris no Muito fácil e Jill no Fácil", "Тесты и полный обход за Криса на «Очень легко» и Джилл на «Легко»",
                   "测试及克里斯“非常简单”和吉尔“简单”难度的完整记录", "Tests und vollständige Erfassung von Chris auf Sehr leicht und Jill auf Leicht",
                   "Test e rilevamenti completi di Chris in Molto facile e Jill in Facile"),
    "maj_installer": ("Mettre à jour", "Update", "アップデート", "Actualizar", "Atualizar", "Обновить", "更新",
                      "Aktualisieren", "Aggiorna"),
    "aucun_prereglage": ("Aucun préréglage", "No preset", "プリセットなし", "Sin ajuste rápido", "Sem predefinição",
                         "Без пресета", "无预设", "Keine Vorlage", "Nessuna preimpostazione"),
    "carte_armes_malle": ("Arme/Objet/Malle", "Weapon/Item/Box", "武器/アイテム/ボックス", "Arma/Objeto/Baúl",
                          "Arma/Item/Baú", "Оружие/Предмет/Сундук", "武器/物品/道具箱", "Waffe/Objekt/Kiste", "Arma/Oggetto/Baule"),
    "prereglage_enregistrer": ("+ Enregistrer mes options…", "+ Save my options…", "＋ 現在の設定を保存…",
                               "+ Guardar mis opciones…", "+ Salvar minhas opções…", "+ Сохранить мои настройки…",
                               "＋ 保存我的选项…", "+ Meine Optionen speichern…", "+ Salva le mie opzioni…"),
    "prereglage_nouveau": ("Nouveau préréglage", "New preset", "新しいプリセット", "Nuevo ajuste rápido",
                           "Nova predefinição", "Новый пресет", "新预设", "Neue Vorlage", "Nuova preimpostazione"),
    "prereglage_nom": (
        "Donne un nom à ce préréglage. Il retiendra toutes les options cochées, listes d'armes, de clés et d'objets "
        "d'énigme comprises (pas le personnage ni la difficulté).",
        "Name this preset. It will keep every ticked option, including the weapon, key and puzzle item lists (not "
        "the character or the difficulty).",
        "このプリセットに名前を付けてください。武器・鍵・謎解きアイテムのリストを含め、チェックしたオプションをすべて記憶します（キャラクターと難易度は除く）。",
        "Ponle un nombre a este ajuste. Guardará todas las opciones marcadas, incluidas las listas de armas, llaves "
        "y objetos de puzle (no el personaje ni la dificultad).",
        "Dê um nome a esta predefinição. Ela guardará todas as opções marcadas, incluindo as listas de armas, chaves "
        "e itens de enigma (não o personagem nem a dificuldade).",
        "Назовите этот пресет. Он запомнит все отмеченные опции, включая списки оружия, ключей и предметов для "
        "головоломок (но не персонажа и сложность).",
        "为此预设命名。它会记住所有勾选的选项，包括武器、钥匙和解谜道具列表（不含角色和难度）。",
        "Gib dieser Vorlage einen Namen. Sie merkt sich alle angehakten Optionen samt Waffen-, Schlüssel- und "
        "Rätselobjektlisten (nicht Figur und Schwierigkeit).",
        "Dai un nome a questa preimpostazione. Ricorderà tutte le opzioni spuntate, comprese le liste di armi, "
        "chiavi e oggetti degli enigmi (non il personaggio né la difficoltà)."),
    "prereglage_enregistre": ("Préréglage « {nom} » enregistré", "Preset \"{nom}\" saved", "プリセット「{nom}」を保存しました",
                              "Ajuste «{nom}» guardado", "Predefinição \"{nom}\" salva", "Пресет «{nom}» сохранён",
                              "预设“{nom}”已保存", "Vorlage „{nom}“ gespeichert", "Preimpostazione «{nom}» salvata"),
    "prereglage_supprimer": ("Supprimer ce préréglage", "Delete this preset", "このプリセットを削除",
                             "Eliminar este ajuste", "Excluir esta predefinição", "Удалить этот пресет", "删除此预设",
                             "Diese Vorlage löschen", "Elimina questa preimpostazione"),
    "prereglage_supprimer_texte": (
        "Supprimer le préréglage « {nom} » ? Les options cochées en ce moment ne changent pas.",
        "Delete the preset \"{nom}\"? The options ticked right now stay as they are.",
        "プリセット「{nom}」を削除しますか？現在チェックしているオプションは変わりません。",
        "¿Eliminar el ajuste «{nom}»? Las opciones marcadas ahora no cambian.",
        "Excluir a predefinição \"{nom}\"? As opções marcadas agora não mudam.",
        "Удалить пресет «{nom}»? Отмеченные сейчас опции не изменятся.",
        "删除预设“{nom}”？当前勾选的选项保持不变。",
        "Vorlage „{nom}“ löschen? Die gerade angehakten Optionen bleiben, wie sie sind.",
        "Eliminare la preimpostazione «{nom}»? Le opzioni spuntate ora restano come sono."),
    "enregistrer": ("Enregistrer", "Save", "保存", "Guardar", "Salvar", "Сохранить", "保存", "Speichern", "Salva"),
    "annuler": ("Annuler", "Cancel", "キャンセル", "Cancelar", "Cancelar", "Отмена", "取消", "Abbrechen", "Annulla"),
    "supprimer": ("Supprimer", "Delete", "削除", "Eliminar", "Excluir", "Удалить", "删除", "Löschen", "Elimina"),
    "theme": ("Thème", "Theme", "テーマ", "Tema", "Tema", "Тема", "主题", "Design", "Tema"),
    "theme_aucun": ("Aucun thème", "No theme", "テーマなし", "Sin tema", "Sem tema", "Без темы", "无主题", "Kein Design",
                    "Nessun tema"),
    "theme_halloween": ("Halloween", "Halloween", "ハロウィン", "Halloween", "Halloween", "Хэллоуин", "万圣节",
                        "Halloween", "Halloween"),
    "theme_noel": ("Noël", "Christmas", "クリスマス", "Navidad", "Natal", "Рождество", "圣诞节", "Weihnachten",
                   "Natale"),
    "effet_neige": ("Neige", "Snow", "雪", "Nieve", "Neve", "Снег", "雪", "Schnee", "Neve"),
    "effet_sans_neige": ("Sans neige", "No snow", "雪なし", "Sin nieve", "Sem neve", "Без снега", "无雪", "Kein Schnee",
                         "Niente neve"),
    "effet_sang": ("Sang", "Blood", "血", "Sangre", "Sangue", "Кровь", "血", "Blut", "Sangue"),
    "effet_sans_sang": ("Sans sang", "No blood", "血なし", "Sin sangre", "Sem sangue", "Без крови", "无血", "Kein Blut",
                        "Niente sangue"),
    "langue": ("Langue", "Language", "言語", "Idioma", "Idioma", "Язык", "语言", "Sprache", "Lingua"),
}

LANGUES = textes.LANGUES
ORDRE = textes.ORDRE


def tr(cle, langue, **valeurs):
    """Texte de la clé : d'abord les textes du prototype, puis ceux de l'appli (textes.py)."""
    if cle in NOUVEAUX:
        i = ORDRE.index(langue) if langue in ORDRE else 1
        texte = NOUVEAUX[cle][i]
        return texte.format(**valeurs) if valeurs else texte
    return textes.tr(cle, langue, **valeurs)


def sans_pastille(texte):
    """Les badges de textes.py commencent par « ●  » : le prototype dessine ses propres pastilles."""
    return texte.lstrip("●").strip()
