/* menu_jeu.h : menu de réglages de l'interface en jeu (27/12/2026, idée de Jojo). Inclus par messages_jeu.c.
 *
 * F1 (ou la touche choisie) ou LB + RB + Start ouvre un panneau par-dessus le jeu : flèches ou croix pour choisir et changer, effet visible
 * tout de suite. Le jeu n'est pas en pause ; tant que le panneau est ouvert, il ne reçoit ni clavier ni manette (randomizer.c),
 * et de nouveau seulement quand les touches sont relâchées. Textes : randomizer_interface_textes.txt, écrit par l'appli dans
 * sa langue (« clé<TAB>texte » ; objets : « oN<TAB>importance<TAB>nom ») ; sans ce fichier, le français ci-dessous. */

volatile LONG g_reglages[NB_REGLAGES];
int g_interface;
int g_touche_menu = VK_F1, g_touche_tracker = 'T';      /* choisies dans ce menu ou dans l'appli (Jojo, 28/12/2026) */

typedef struct { const char *cle; int page, defaut, nb; const char *choix[10]; } Reglage;
#define COULEUR 10, { "blanc", "jaune", "orange", "rouge", "rose", "violet", "bleu", "turquoise", "vert", "gris" }
#define OUI_NON 2, { "non", "oui" }
/* choix : clé de texte, ou texte tel quel après « = » */
static const Reglage g_table[NB_REGLAGES] = {
    { "tracker",   0, T_POINTS, 4, { "cache", "points", "importance", "icones_noms" } },
    { "taille_points", 0, 1, 3, { "petit", "normal", "grand" } },
    { "liste",     0, L_PIECE, 3, { "aucune", "piece_actuelle", "etage" } },
    { "cote",      0, 0, 2, { "a_droite", "a_gauche" } },
    { "touche_t",  0, 1, OUI_NON },
    { "grille",    0, 1, OUI_NON },
    { "grille_quoi", 0, 1, 2, { "cles_seules", "cles_armes" } },
    { "plan",      0, 1, OUI_NON },
    { "grille_cote", 0, 0, 3, { "a_droite", "a_gauche", "libre" } },
    { "plan_cote", 0, 0, 2, { "sous_grille", "libre" } },
    { "grille_taille", 0, 1, 4, { "=75 %", "=100 %", "=125 %", "=150 %" } },
    { "grille_fond", 0, 2, 6, { "=0 %", "=15 %", "=30 %", "=50 %", "=70 %", "=85 %" } },
    { "grille_icones", 0, 3, 6, { "=0 %", "=15 %", "=30 %", "=50 %", "=70 %", "=85 %" } },
    { "grille_pris", 0, 3, 6, { "=0 %", "=15 %", "=30 %", "=50 %", "=70 %", "=85 %" } },
    { "messages",  1, 1, OUI_NON },
    { "recus",     1, 1, OUI_NON },
    { "envoyes",   1, 1, OUI_NON },
    { "trouves",   1, 1, OUI_NON },
    { "joueurs",   1, 1, OUI_NON },
    { "morts",     1, 1, OUI_NON },
    { "style",     2, 0, 3, { "phrase", "court", "objet_seul" } },
    { "lieu",      2, 1, OUI_NON },
    { "icones",    2, 1, OUI_NON },
    { "duree",     2, 2, 5, { "=3 s", "=5 s", "=7 s", "=10 s", "=15 s" } },
    { "taille",    2, 3, 6, { "=50 %", "=65 %", "=80 %", "=100 %", "=125 %", "=150 %" } },
    { "coin",      2, 0, 4, { "haut_gauche", "haut_droite", "bas_gauche", "bas_droite" } },
    { "nombre",    2, 1, 3, { "=3", "=5", "=8" } },
    { "fond",      2, 2, 4, { "aucun", "leger", "normal", "fonce" } },
    { "nom_piece", 3, 0, OUI_NON },
    { "ouvrir",    3, 0, 1, { "" } },                     /* touche libre : g_touche_menu */
    { "manette",   3, 0, 3, { "=LB + RB + Start", "=Back + Start", "aucune_m" } },
    { "musiques",  3, 1, OUI_NON },                       /* sons remplacés : à couper ou remettre sans quitter la partie */
    { "bruitages", 3, 1, OUI_NON },
    { "couleurs",  4, 0, 2, { "par_acces", "par_type" } },   /* couleurs du tracker (Jojo, 31/12/2026) */
    { "c_oui",     4, 0, COULEUR },
    { "c_risque",  4, 1, COULEUR },
    { "c_non",     4, 3, COULEUR },
    { "c_cle",     4, 1, COULEUR },
    { "c_arme",    4, 6, COULEUR },
    { "c_autre",   4, 0, COULEUR },
};
#define NB_PAGES 6
#define PAGE_GENERAL 3
#define PAGE_AP 5
static const BYTE g_anciennes_touches[5] =      /* réglage « ouvrir » jusqu'à la v0.9.14.6 */
    { VK_F1, VK_F2, VK_F3, VK_F4, VK_F6 };
static const WORD g_boutons_ouvrir[3] = { 0x0310, 0x0030, 0 };
static const DWORD g_durees[5] = { 3000, 5000, 7000, 10000, 15000 };
static const float g_tailles[6] = { 0.5f, 0.65f, 0.8f, 1.0f, 1.25f, 1.5f };
static const int g_nombres[3] = { 3, 5, 8 };
static const float g_tailles_grille[4] = { 0.75f, 1.0f, 1.25f, 1.5f }, g_opacites[6] = { 1.0f, 0.85f, 0.70f, 0.50f, 0.30f, 0.15f };
static const BYTE g_fonds[4] = { 0, 0x60, 0xB4, 0xE8 };

/* ------------------------------------------------------------ textes */

typedef struct { const char *cle; const char *texte; } TexteMenu;
static const TexteMenu g_francais[] = {
    { "titre", "Interface en jeu" },
    { "page0", "Tracker" }, { "page1", "Messages" }, { "page2", "Affichage" }, { "page3", "Général" }, { "page4", "Couleurs" }, { "page5", "Archipelago" },
    { "ap_e_non", "Pas connecté" }, { "ap_e_envoi", "Un instant…" }, { "ap_e_connexion", "Connexion en cours…" },
    { "ap_e_connecte", "Connecté" }, { "ap_e_refuse", "Refusé par le serveur" }, { "ap_e_injoignable", "Serveur injoignable : nouvel essai bientôt" },
    { "ap_e_seed", "Connecté à une autre partie : quitte le jeu, attends 10 secondes, puis relance-le." },
    { "r_ap_serveur", "Serveur" }, { "d_ap_serveur", "Entrée ou A : changer l'adresse et le port. Exemple : archipelago.gg:38281" },
    { "r_ap_joueur", "Nom du joueur" }, { "d_ap_joueur", "Entrée ou A : changer le nom. Exactement celui de ton fichier .yaml." },
    { "r_ap_mdp", "Mot de passe" }, { "d_ap_mdp", "Entrée ou A : le changer. Laisse vide si la partie n'en a pas." },
    { "r_ap_connecter", "Se connecter" },
    { "d_ap_connecter", "Entrée ou A : se connecter avec ces réglages, gardés pour la suite. Si c'est une autre partie, elle remplace la seed du jeu quand tu le quittes." },
    { "r_ap_deconnecter", "Se déconnecter" },
    { "d_ap_deconnecter", "Entrée ou A : coupe la connexion jusqu'à ce que tu te reconnectes ou relances le jeu. Ce que tu ramasses sera envoyé à la reconnexion." },
    { "ap_vide", "Indique d'abord le serveur et le nom du joueur." },
    { "ap_erreur", "Impossible d'écrire dans le dossier du jeu." },
    { "ap_sans_client", "L'application du Randomizer ne répond pas. Windows : ouvre-la une fois, jeu fermé. Steam Deck et Linux : mets l'option de lancement de sa page Archipelago." },
    { "ap_ecrire_clavier", "Écris, puis Entrée. Ctrl + V : coller   ·   Échap : annuler" },
    { "ap_ecrire_manette", "Haut / bas : caractère   ·   Gauche / droite : déplacer   ·   LB : effacer   ·   RB : insérer   ·   A : valider   ·   B : annuler" },
    { "aide_clavier", "Flèches : choisir et changer   ·   Tab : page suivante   ·   Échap : fermer" },
    { "aide_manette", "Croix : choisir et changer   ·   LB / RB : page   ·   B : fermer" },
    { "pas_de_pause", "Le jeu continue pendant ce menu : ouvre-le plutôt dans l'inventaire, sur la carte ou dans un endroit sûr." },
    { "oui", "Oui" }, { "non", "Non" }, { "aucun", "Aucun" }, { "aucune", "Aucune" }, { "aucune_m", "Aucun bouton" },
    { "normal", "Normal" }, { "petit", "Petits" }, { "grand", "Grands" }, { "leger", "Léger" }, { "fonce", "Foncé" },
    { "cache", "Caché" }, { "points", "Points" }, { "importance", "Points + importance" }, { "icones_noms", "Icônes + noms" },
    { "piece_actuelle", "Pièce actuelle" }, { "etage", "Étage affiché" },
    { "a_droite", "À droite" }, { "a_gauche", "À gauche" },
    { "phrase", "Phrase entière" }, { "court", "Court" }, { "objet_seul", "Objet seulement" },
    { "haut_gauche", "En haut à gauche" }, { "haut_droite", "En haut à droite" },
    { "bas_gauche", "En bas à gauche" }, { "bas_droite", "En bas à droite" },
    { "r_tracker", "Objets restants sur la carte" },
    { "d_tracker", "Dans les pièces déjà visitées. « Points » : où il reste un objet. « Importance » : la forme dit s'il compte. Couleurs : page « Couleurs ». « Icônes + noms » : quel objet, donc rien n'est caché." },
    { "r_taille_points", "Taille des points" }, { "d_taille_points", "Points ou icônes, sur la carte." },
    { "r_liste", "Liste des noms" }, { "d_liste", "À côté de la carte, avec « Icônes + noms » seulement : les objets restants de la pièce où tu es, ou de tout l'étage affiché." },
    { "r_cote", "Côté de la liste" }, { "d_cote", "Si la liste cache quelque chose, mets-la de l'autre côté." },
    { "r_touche_t", "Touche : cacher ou montrer" }, { "d_touche_t", "Carte ouverte : les points. Pendant la partie : la grille et le plan de la pièce. Entrée : choisir la touche ; gauche ou droite : la couper." },
    { "sec_carte", "Sur la carte du jeu" }, { "sec_jeu", "Pendant la partie" },
    { "r_grille", "Objets récupérés ou non" }, { "d_grille", "Une grille d'icônes : en couleur, déjà récupéré ; sombre, pas encore. Elle ne dit pas où ils sont." },
    { "r_grille_quoi", "Contenu de la grille" }, { "d_grille_quoi", "En bas : exemplaires récupérés sur le total. En haut, « ×3 » : portes que la clé peut encore ouvrir." },
    { "cles_seules", "Clés et énigmes" }, { "cles_armes", "Clés, énigmes, armes" },
    { "r_plan", "Plan de la pièce" }, { "d_plan", "La pièce où tu es, en petit, avec toi (rouge) et les objets qui restent, montrés comme sur la carte." },
    { "r_grille_cote", "Position de la grille" }, { "d_grille_cote", "« Placement libre » : l'endroit choisi avec « Placer où tu veux »." },
    { "r_plan_cote", "Position du plan" },
    { "d_plan_cote", "« Sous la grille » : les deux bougent ensemble. « Placement libre » : là où tu l'as mis avec « Placer où tu veux »." },
    { "sous_grille", "Sous la grille" },
    { "libre", "Placement libre" }, { "verrouille", "Verrouillé" },
    { "r_deplacer", "Placer où tu veux" }, { "d_deplacer", "Entrée ou A : déverrouille la grille et le plan de la pièce, à déplacer ensemble ou séparément. Entrée ou A encore une fois : les verrouille." },
    { "place_titre", "Placement du tracker : déverrouillé" },
    { "place_clavier", "Souris : attraper et glisser   ·   Flèches : déplacer   ·   Tab : grille ou plan   ·   Entrée : verrouiller   ·   Échap : annuler" },
    { "place_manette", "Croix ou stick gauche : déplacer   ·   LB / RB : grille ou plan   ·   A : verrouiller   ·   B : annuler" },
    { "r_grille_taille", "Taille" }, { "d_grille_taille", "Réduite toute seule si elle ne tient pas dans l'écran." },
    { "r_grille_fond", "Transparence du fond" }, { "d_grille_fond", "Le cadre sombre derrière la grille et le plan de la pièce." },
    { "r_grille_icones", "Transparence des icônes" }, { "d_grille_icones", "Objets pas encore ramassés et plan de la pièce : pour voir ce que tu vises ou ramasses derrière." },
    { "r_grille_pris", "Transparence des objets ramassés" }, { "d_grille_pris", "Les objets déjà ramassés dans la grille : leur case, leur icône et leurs nombres." },
    { "r_messages", "Afficher les messages" }, { "d_messages", "Surtout pour Archipelago : objets, joueurs, DeathLink, connexion." },
    { "r_recus", "Objets reçus" }, { "d_recus", "Un autre joueur t'envoie un objet." },
    { "r_envoyes", "Objets envoyés" }, { "d_envoyes", "Tu ramasses l'objet d'un autre joueur." },
    { "r_trouves", "Tes objets trouvés" }, { "d_trouves", "Tu ramasses un objet de ta propre partie." },
    { "r_joueurs", "Arrivées et départs" }, { "d_joueurs", "Un joueur rejoint ou quitte la partie." },
    { "r_morts", "DeathLink" }, { "d_morts", "Un joueur meurt et tout le monde meurt avec lui. Coupe seulement le message, pas l'effet." },
    { "r_style", "Style" }, { "d_style", "« Court » : l'objet, puis le joueur et le lieu." },
    { "r_lieu", "Montrer le lieu" }, { "d_lieu", "L'endroit où l'objet a été trouvé." },
    { "r_icones", "Icônes des objets" }, { "d_icones", "L'image de l'objet devant son nom." },
    { "r_duree", "Durée" }, { "d_duree", "Temps pendant lequel un message reste affiché." },
    { "r_taille", "Taille du texte" }, { "d_taille", "Messages et nom de la pièce." },
    { "r_coin", "Position" }, { "d_coin", "Coin de l'écran où les messages apparaissent." },
    { "r_nombre", "Messages à la fois" }, { "d_nombre", "Les suivants attendent leur tour." },
    { "r_fond", "Fond" }, { "d_fond", "Cadre sombre derrière les messages et le nom de la pièce." },
    { "r_nom_piece", "Nom de la pièce" }, { "d_nom_piece", "Affiché en haut à droite, en anglais (noms du BhdTool)." },
    { "r_ouvrir", "Touche de ce menu" }, { "d_ouvrir", "La touche du clavier qui ouvre et ferme ce menu. Entrée : en choisir une autre, de préférence une que le jeu n'utilise pas." },
    { "saisie", "Appuie sur la nouvelle touche…   (Échap ou B : annuler)" },
    { "saisie_refus", "Cette touche sert déjà, ou elle est réservée au menu. Choisis-en une autre.   (Échap ou B : annuler)" },
    { "r_manette", "Boutons de ce menu" }, { "d_manette", "Sur la manette, à tenir ensemble ; le dernier appuyé doit être Start." },
    { "r_sauver", "Sauvegarder maintenant" },
    { "d_sauver", "Entrée ou A : ouvre le menu de sauvegarde là où tu es, sans ruban encreur. Évite de sauvegarder pendant un combat ou un compte à rebours." },
    { "sauver_non", "Impossible pour l'instant : reviens dans la partie, puis réessaie." },
    { "sauver_attente", "Sauvegarde annulée : le jeu était occupé. Réessaie quand tu peux bouger." },
    { "r_musiques", "Musiques changées" }, { "d_musiques", "Non : les musiques du jeu reviennent, dès le prochain changement de pièce. Se remet quand tu veux." },
    { "r_bruitages", "Bruitages changés" }, { "d_bruitages", "Non : les bruitages du jeu reviennent, au plus tard au prochain lancement du jeu. Se remet quand tu veux." },
    { "r_musique_ici", "Musique d'origine ici" },
    { "d_musique_ici", "Entrée ou A : la musique changée de cette pièce t'énerve ? Celle du jeu la remplace pour de bon, dès que la pièce est rechargée." },
    { "musique_fait", "C'est noté : la musique du jeu reviendra au prochain chargement de la pièce." },
    { "musique_rien", "Aucune musique n'est changée dans cette pièce." },
    { "r_couleurs", "Couleur des objets" }, { "d_couleurs", "« Accès » : peux-tu y aller maintenant, avec ce que tu as déjà trouvé ? « Type » : clé, arme ou autre." },
    { "par_acces", "Accès" }, { "par_type", "Type d'objet" },
    { "r_c_oui", "Accessible" }, { "d_c_oui", "Tu peux aller chercher cet objet maintenant." },
    { "r_c_risque", "Accessible, mais risqué" }, { "d_c_risque", "Endroit dangereux, ou d'où l'on ne revient pas toujours : sauvegarde avant d'y aller." },
    { "r_c_non", "Pas encore accessible" }, { "d_c_non", "Il te manque une clé ou un objet pour y aller." },
    { "r_c_cle", "Clé ou énigme" }, { "d_c_cle", "Sur la carte avec « Type d'objet », et dans la grille." },
    { "r_c_arme", "Arme" }, { "d_c_arme", "Sur la carte avec « Type d'objet », et dans la grille." },
    { "r_c_autre", "Autre objet" }, { "d_c_autre", "Sur la carte avec « Type d'objet »." },
    { "blanc", "Blanc" }, { "jaune", "Jaune" }, { "orange", "Orange" }, { "rouge", "Rouge" }, { "rose", "Rose" }, { "violet", "Violet" },
    { "bleu", "Bleu" }, { "turquoise", "Turquoise" }, { "vert", "Vert" }, { "gris", "Gris" },
    { "leg_oui", "Accessible" }, { "leg_risque", "Risqué" }, { "leg_non", "Pas encore" },
    { "r_reset", "Remettre les réglages d'origine" }, { "d_reset", "Entrée ou A : tous les réglages de ce menu reviennent comme au début." },
    { "reset_fait", "Réglages d'origine remis." },
    { "leg_important", "Clé ou énigme" }, { "leg_utile", "Arme" }, { "leg_ordinaire", "Autre" },
    { "liste_vide", "Plus d'objet à ramasser" }, { "liste_plus", "et %d de plus" }, { "autre_joueur", "Objet d'un autre joueur" },
    { "malle_coupee", "{piege}Malle à distance désactivée{} : tu as trouvé une vraie malle." },
    { "annonce_malle", "Malle n'importe où : {utile}%s{}, jusqu'à la première vraie malle" },
    { "annonce", "Réglages de l'interface et du tracker : {utile}%s{}" }, { "ou", "ou" },
    { "ex_recu", "{joueur}Rebecca{} t'envoie {#46}{prog}Clé de l'armure{}" },
    { "ex_envoye", "Tu as envoyé {utile}Arc{} à {joueur}Rebecca{} ({lieu}Mansion 1F - Art Room{})" },
    { "ex_trouve", "Tu as trouvé ton {#33}{objet}Spray de premiers secours{} ({lieu}Mansion 1F - Medical Storage Room{})" },
    { "ex_joueur", "{joueur}Rebecca{} a rejoint la partie" },
    { "ex_mort", "{mort}DeathLink : Rebecca est mort.{}" },
};
#define NB_TEXTES ((int)(sizeof g_francais / sizeof *g_francais))
static WCHAR *g_textes[NB_TEXTES];
static struct { WCHAR nom[56]; BYTE importance; } g_objets[256];
static char g_ini_interface[MAX_PATH];
static int  g_menu_vu;
int (*g_action_sauver)(void), (*g_action_musique)(void);
static const char *g_reponse;                   /* réponse à la dernière action, montrée à la place de l'explication */
static DWORD g_reponse_vue;

/* Placement libre de la grille et du plan : part de la place libre, à gauche et en haut, en millièmes (bon pour toute
 * résolution et toute taille). Changé seulement en mode placement, qui n'existe que menu ouvert : rien ne bouge par erreur. */
enum { B_GRILLE, B_PLAN };                      /* sous la grille, le plan bouge avec elle ; déplacé seul, il s'en détache */
static const float g_pos_defaut[2][2] = { { 1000, 500 }, { 0, 1000 } };
static const char *const g_pos_cles[2][2] = { { "grille_x", "grille_y" }, { "plan_x", "plan_y" } };
static float g_pos[2][2];
static int g_placement, g_cible;
static struct { float x, y, l, h, libre_x, libre_y; int ecran_l, ecran_h; } g_boites[2];  /* dernier dessin ; l = 0 : absent */

static WCHAR *en_large(const char *utf8)
{
    int n = MultiByteToWideChar(CP_UTF8, 0, utf8, -1, NULL, 0);
    WCHAR *w = (WCHAR *)calloc(n + 1, sizeof *w);
    if (w) MultiByteToWideChar(CP_UTF8, 0, utf8, -1, w, n);
    return w;
}

const WCHAR *interface_texte(const char *cle)
{
    int i;
    for (i = 0; i < NB_TEXTES; i++) if (strcmp(g_francais[i].cle, cle) == 0) return g_textes[i] ? g_textes[i] : L"";
    return L"";
}

static const WCHAR *texte_2(const char *debut, const char *cle)
{
    char c[40];
    _snprintf(c, sizeof c, "%s%s", debut, cle);
    c[sizeof c - 1] = 0;
    return interface_texte(c);
}

const WCHAR *interface_objet(int id, int *importance)
{
    if (id < 1 || id > 255) { *importance = 0; return L""; }
    *importance = g_objets[id].importance;
    return g_objets[id].nom;
}

static void ecrire_reglage(const char *cle, int valeur)
{
    char v[16];
    _snprintf(v, sizeof v, "%d", valeur);
    WritePrivateProfileStringA("Interface", cle, v, g_ini_interface);
}

/* Touches que le joueur peut choisir : lettres, chiffres, pavé numérique, F1 à F24, Inser, Suppr, Début, Fin et ponctuation.
 * Jamais celles qui servent dans le menu, ni Maj, Ctrl, Alt ou la souris. */
static int touche_permise(int v)
{
    return (v >= '0' && v <= '9') || (v >= 'A' && v <= 'Z') || (v >= VK_NUMPAD0 && v <= VK_F24) || v == VK_INSERT || v == VK_DELETE ||
           v == VK_HOME || v == VK_END || (v >= 0xBA && v <= 0xC0) || (v >= 0xDB && v <= 0xDF) || v == 0xE2;
}

static void nom_touche(int v, WCHAR *nom, int n)
{
    UINT c;
    nom[0] = 0;
    if ((v >= '0' && v <= '9') || (v >= 'A' && v <= 'Z')) _snwprintf(nom, n - 1, L"%c", v);
    else if (v >= VK_F1 && v <= VK_F24) _snwprintf(nom, n - 1, L"F%d", v - VK_F1 + 1);
    else if (v >= VK_NUMPAD0 && v <= VK_NUMPAD9) _snwprintf(nom, n - 1, L"Num %d", v - VK_NUMPAD0);
    else if (v >= VK_MULTIPLY && v <= VK_DIVIDE) _snwprintf(nom, n - 1, L"Num %c", L"*+,-./"[v - VK_MULTIPLY]);
    else if (v == VK_INSERT || v == VK_DELETE || v == VK_HOME || v == VK_END)       /* nom écrit sur le clavier, donné par Windows */
        GetKeyNameTextW((LONG)(MapVirtualKeyW(v, 0) << 16 | 1 << 24), nom, n);
    else if (v == VK_SPACE || v == VK_TAB || v == VK_RETURN || v == VK_BACK)        /* possibles pour la malle seulement */
        GetKeyNameTextW((LONG)(MapVirtualKeyW(v, 0) << 16), nom, n);
    else if (v >= VK_LEFT && v <= VK_DOWN) _snwprintf(nom, n - 1, L"%lc", L"\x2190\x2191\x2192\x2193"[v - VK_LEFT]);
    else if (v == VK_PRIOR || v == VK_NEXT) _snwprintf(nom, n - 1, L"Page %lc", v == VK_PRIOR ? 0x2191 : 0x2193);
    else if ((c = MapVirtualKeyW(v, 2) & 0xFFFF) > 32) _snwprintf(nom, n - 1, L"%lc", c);
    nom[n - 1] = 0;
    if (!nom[0]) _snwprintf(nom, n - 1, L"0x%02X", v);
}

static void ap_demarrer(const char *dossier);    /* archipelago_jeu.h */

void interface_demarrer(const char *dossier, int nom_piece)
{
    char chemin[MAX_PATH], ligne[1024];
    FILE *f;
    int i;
    _snprintf(g_ini_interface, MAX_PATH, "%srandomizer_interface.ini", dossier);
    ap_demarrer(dossier);
    if (!GetPrivateProfileIntA("Interface", "taille_v2", 0, g_ini_interface)) {     /* 50 et 65 % ajoutés devant (Nico, 27/12/2026) */
        int v = GetPrivateProfileIntA("Interface", "taille", -1, g_ini_interface);
        if (v >= 0 && v < 4) ecrire_reglage("taille", v + 2);
        ecrire_reglage("taille_v2", 1);
    }
    {
        int v = GetPrivateProfileIntA("Interface", "ouvrir", 0, g_ini_interface);
        g_touche_menu = GetPrivateProfileIntA("Interface", "touche_menu", g_anciennes_touches[v < 0 || v > 4 ? 0 : v], g_ini_interface);
        if (!touche_permise(g_touche_menu)) g_touche_menu = VK_F1;
        v = GetPrivateProfileIntA("Interface", "touche_tracker", g_touche_tracker, g_ini_interface);
        if (touche_permise(v) && v != g_touche_menu) g_touche_tracker = v;
    }
    for (i = 0; i < NB_REGLAGES; i++) {
        int v = GetPrivateProfileIntA("Interface", g_table[i].cle, i == R_PIECE ? nom_piece : g_table[i].defaut, g_ini_interface);
        g_reglages[i] = v < 0 || v >= g_table[i].nb ? g_table[i].defaut : v;
    }
    g_menu_vu = GetPrivateProfileIntA("Interface", "vu", 0, g_ini_interface);
    for (i = 0; i < 4; i++) {
        int v = GetPrivateProfileIntA("Interface", g_pos_cles[i / 2][i % 2], (int)g_pos_defaut[i / 2][i % 2], g_ini_interface);
        g_pos[i / 2][i % 2] = v < 0 || v > 1000 ? g_pos_defaut[i / 2][i % 2] : v;
    }
    for (i = 0; i < NB_TEXTES; i++) if (!g_textes[i]) g_textes[i] = en_large(g_francais[i].texte);
    for (i = 1; i < 256; i++) if (!g_objets[i].nom[0]) _snwprintf(g_objets[i].nom, 55, L"#%d", i);
    _snprintf(chemin, MAX_PATH, "%srandomizer_interface_textes.txt", dossier);
    if ((f = fopen(chemin, "rb")) == NULL) return;
    while (fgets(ligne, sizeof ligne, f)) {
        char *t = strchr(ligne, '\t'), *fin = strpbrk(ligne, "\r\n");
        if (fin) *fin = 0;
        if (!t) continue;
        *t++ = 0;
        if (ligne[0] == 'o' && ligne[1] >= '0' && ligne[1] <= '9') {
            char *nom = strchr(t, '\t');
            i = atoi(ligne + 1);
            if (!nom || i < 1 || i > 255) continue;
            g_objets[i].importance = (BYTE)(atoi(t) % 3);
            g_objets[i].nom[0] = 0;
            MultiByteToWideChar(CP_UTF8, 0, nom + 1, -1, g_objets[i].nom, 55);
            continue;
        }
        for (i = 0; i < NB_TEXTES; i++)
            if (strcmp(g_francais[i].cle, ligne) == 0) {
                WCHAR *w = en_large(t);
                if (w) { free(g_textes[i]); g_textes[i] = w; }
            }
    }
    fclose(f);
}

void interface_message(const char *cle)
{
    char texte[800];
    WideCharToMultiByte(CP_UTF8, 0, interface_texte(cle), -1, texte, sizeof texte, NULL, NULL);
    texte[sizeof texte - 1] = 0;
    messages_ajouter(texte);
}

/* Message dont le %s est remplacé par les touches. */
static void annoncer(const char *cle, const WCHAR *touches)
{
    char texte[800];
    WCHAR w[300];
    const WCHAR *modele = interface_texte(cle), *place = wcsstr(modele, L"%s");
    if (!place) return;
    _snwprintf(w, 299, L"%.*ls%ls%ls", (int)(place - modele), modele, touches, place + 2);
    w[299] = 0;
    WideCharToMultiByte(CP_UTF8, 0, w, -1, texte, sizeof texte, NULL, NULL);
    texte[sizeof texte - 1] = 0;
    messages_ajouter(texte);
}

void interface_annonce(void)
{
    WCHAR touche[32], ouvrir[128];
    int m = g_reglages[R_MANETTE];
    if (!g_interface || g_menu_vu) return;
    nom_touche(g_touche_menu, touche, 32);
    if (m == 2) lstrcpynW(ouvrir, touche, 128);
    else _snwprintf(ouvrir, 127, L"%ls %ls %hs", touche, interface_texte("ou"), g_table[R_MANETTE].choix[m] + 1);
    ouvrir[127] = 0;
    annoncer("annonce", ouvrir);
}

/* Portes aléatoires : touches de la malle à distance ; boutons : masque XInput (BoutonsMalle). */
void interface_annonce_malle(int boutons)
{
    static const struct { int bit; const WCHAR *nom; } noms[] = {
        { 0x1000, L"A" }, { 0x2000, L"B" }, { 0x4000, L"X" }, { 0x8000, L"Y" }, { 0x100, L"LB" }, { 0x200, L"RB" }, { 0x40, L"L3" },
        { 0x80, L"R3" }, { 0x20, L"Select" }, { 0x10, L"Start" }, { 1, L"\x2191" }, { 2, L"\x2193" }, { 4, L"\x2190" }, { 8, L"\x2192" } };
    WCHAR t[160] = L"";
    int i, n = 0;
    if (g_touche_malle) nom_touche(g_touche_malle, t, 48);
    for (i = 0; i < (int)(sizeof noms / sizeof *noms); i++)
        if (boutons & noms[i].bit) {
            if (n++) lstrcatW(t, L" + ");
            else if (t[0]) { lstrcatW(t, L" "); lstrcatW(t, interface_texte("ou")); lstrcatW(t, L" "); }
            lstrcatW(t, noms[i].nom);
        }
    if (t[0]) annoncer("annonce_malle", t);
}

/* ------------------------------------------------------------ touches */

enum { M_HAUT = 1, M_BAS = 2, M_GAUCHE = 4, M_DROITE = 8, M_OK = 16, M_RETOUR = 32, M_PAGE_G = 64, M_PAGE_D = 128, M_OUVRIR = 256 };
static volatile LONG g_menu_ouvert, g_menu_bascule, g_clavier_attend, g_manette_attend[4], g_manette_lue[4], g_menu_par_manette;
static int g_menu_page, g_menu_ligne;           /* ligne 0 : les onglets */
static int g_menu_refait;                       /* réglage changé : messages à remesurer */
static DWORD g_reset_vu;

/* Le menu n'existe que si nos images sont dessinées : sinon on ne cache jamais rien au jeu. */
static int menu_vivant(void) { return g_interface && g_derniere_image && (int)(GetTickCount() - g_derniere_image) < 1000; }
int interface_ouverte(void) { return g_menu_ouvert && menu_vivant(); }
int interface_clavier_bloque(void) { return (g_menu_ouvert || g_clavier_attend) && menu_vivant(); }

#include "archipelago_jeu.h"

static WORD g_retenu[4];                        /* Back ou Start en attente (interface_boutons) */

int interface_manette(DWORD n, WORD b, SHORT x, SHORT y, int gachettes)
{
    static WORD avant[4];
    WORD voulu = g_boutons_ouvrir[g_reglages[R_MANETTE]];
    LONG lu = 0;
    if (n > 3) return 0;
    if (!menu_vivant()) { avant[n] = b; g_manette_lue[n] = 0; return 0; }
    if (voulu && (b & voulu) == voulu && (avant[n] & voulu) != voulu) {
        g_manette_attend[n] = 1;
        g_retenu[n] = 0;                        /* raccourci fait : ne rien rendre au jeu */
        g_menu_par_manette = 1;
        InterlockedExchange(&g_menu_bascule, 1);
    }
    avant[n] = b;
    if (b & 0x0001 || y > 16000) lu |= M_HAUT;
    if (b & 0x0002 || y < -16000) lu |= M_BAS;
    if (b & 0x0004 || x < -16000) lu |= M_GAUCHE;
    if (b & 0x0008 || x > 16000) lu |= M_DROITE;
    if (b & 0x1000) lu |= M_OK;
    if (b & 0x2000) lu |= M_RETOUR;
    if (b & 0x0100) lu |= M_PAGE_G;
    if (b & 0x0200) lu |= M_PAGE_D;
    /* LB + RB tenus pour ouvrir : ils ne changent pas de page avant d'être relâchés */
    if (g_menu_ouvert) {
        if (g_manette_attend[n] == 1) { if (b || lu) lu = 0; else g_manette_attend[n] = 2; }
        g_manette_lue[n] = lu;
        if (!g_manette_attend[n]) g_manette_attend[n] = 2;
        return 1;
    }
    g_manette_lue[n] = 0;
    if (g_manette_attend[n]) {
        if (g_menu_bascule || b || lu || gachettes) return 1;
        g_manette_attend[n] = 0;
    }
    return 0;
}

/* Raccourci Back + Start (Nefer, 27/12/2026) : Back seul ouvre ou ferme déjà un écran du jeu, avant que Start arrive. Quand ce
 * raccourci est choisi, Back ou Start seul attend 150 ms ; relâché avant, il est rendu au jeu un court instant. */
#define M_ATTENTE 150
WORD interface_boutons(DWORD n, WORD b)
{
    static WORD rendu[4];
    static DWORD depuis[4], fin[4];
    static BYTE libre[4];
    DWORD t = GetTickCount();
    WORD seul = b & 0x0030;
    if (n > 3) return b;
    if (g_boutons_ouvrir[g_reglages[R_MANETTE]] != 0x0030 || !menu_vivant() || g_menu_ouvert) {
        g_retenu[n] = rendu[n] = 0;
        libre[n] = 0;
        return b;
    }
    if (seul) {
        if (!g_retenu[n]) { g_retenu[n] = seul; depuis[n] = t; libre[n] = 0; }
        if (!libre[n] && t - depuis[n] < M_ATTENTE) return b & ~0x0030;
        libre[n] = 1;
        return b;
    }
    if (g_retenu[n] && !libre[n]) { rendu[n] = g_retenu[n]; fin[n] = t + 80; }
    g_retenu[n] = 0;
    if (rendu[n] && (int)(fin[n] - t) > 0) return b | rendu[n];
    rendu[n] = 0;
    return b;
}

static LONG touches_clavier(void)
{
    static const struct { BYTE vk; WORD bit; } t[] = {
        { VK_UP, M_HAUT }, { VK_DOWN, M_BAS }, { VK_LEFT, M_GAUCHE }, { VK_RIGHT, M_DROITE }, { VK_RETURN, M_OK },
        { VK_SPACE, M_OK }, { VK_ESCAPE, M_RETOUR }, { VK_BACK, M_RETOUR }, { VK_PRIOR, M_PAGE_G }, { VK_NEXT, M_PAGE_D } };
    LONG r = 0;
    DWORD pid = 0;
    int i;
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    if (pid != GetCurrentProcessId()) return 0;
    if (GetAsyncKeyState(g_touche_menu) & 0x8000) r |= M_OUVRIR;
    if (!g_menu_ouvert && !g_clavier_attend) return r;
    for (i = 0; i < (int)(sizeof t / sizeof *t); i++) if (GetAsyncKeyState(t[i].vk) & 0x8000) r |= t[i].bit;
    if ((GetAsyncKeyState(VK_TAB) & 0x8000) && !(GetAsyncKeyState(VK_MENU) & 0x8000))
        r |= GetAsyncKeyState(VK_SHIFT) & 0x8000 ? M_PAGE_G : M_PAGE_D;
    return r;
}

#define L_RESET (-1)
#define L_PLACER (-2)
#define L_SAUVER (-3)
#define L_MUSIQUE (-4)
#define L_AP_CHAMP (-10)                         /* L_AP_CHAMP - k : champ k */
#define L_AP_CONNECTER (-20)
#define L_AP_DECONNECTER (-21)
#define MAX_LIGNES_MENU (NB_REGLAGES + 5)
static const char *nom_ligne(int k)             /* clé des textes d'une ligne, après « r_ » ou « d_ » */
{
    static const char *const champs[NB_CHAMPS] = { "ap_serveur", "ap_joueur", "ap_mdp" };
    if (k <= L_AP_CHAMP && k > L_AP_CHAMP - NB_CHAMPS) return champs[L_AP_CHAMP - k];
    if (k == L_AP_CONNECTER || k == L_AP_DECONNECTER) return k == L_AP_CONNECTER ? "ap_connecter" : "ap_deconnecter";
    return k >= 0 ? g_table[k].cle : k == L_PLACER ? "deplacer" : k == L_SAUVER ? "sauver" : k == L_MUSIQUE ? "musique_ici" : "reset";
}
static int lignes_page(int page, int *r)        /* réglages d'une page ; L_RESET, L_PLACER : lignes d'action */
{
    int i, n = 0;
    if (page == PAGE_AP) {
        for (i = 0; i < NB_CHAMPS; i++) r[n++] = L_AP_CHAMP - i;
        r[n++] = L_AP_CONNECTER;
        r[n++] = L_AP_DECONNECTER;
        return n;
    }
    if (page == PAGE_GENERAL) r[n++] = L_SAUVER;
    for (i = 0; i < NB_REGLAGES; i++) if (g_table[i].page == page) {
        r[n++] = i;
        if (i == R_BRUITAGES) r[n++] = L_MUSIQUE;
        if (i == R_PLAN_COTE) r[n++] = L_PLACER;
    }
    if (page == PAGE_GENERAL) r[n++] = L_RESET;
    return n;
}

int interface_regle_tracker(void) { return g_menu_ouvert && g_menu_page == 0; }

static void ecrire_position(void)
{
    int i;
    for (i = 0; i < 4; i++) ecrire_reglage(g_pos_cles[i / 2][i % 2], (int)(g_pos[i / 2][i % 2] + 0.5f));
}

/* Mode placement : commencé par Entrée ou A sur « Placer où tu veux », fini par Entrée ou A (verrouille) ou Échap ou B
 * (tout revient comme avant). Le panneau est caché, le jeu ne reçoit toujours ni touches ni clics. */
static float g_pos_avant[2][2];
static int g_avant_cote[2], g_souris_tient;

static void placement_commencer(void)
{
    memcpy(g_pos_avant, g_pos, sizeof g_pos);
    g_avant_cote[B_GRILLE] = g_reglages[R_GRILLE_COTE];
    g_avant_cote[B_PLAN] = g_reglages[R_PLAN_COTE];
    g_cible = g_reglages[R_GRILLE] ? B_GRILLE : B_PLAN;
    g_souris_tient = -1;                        /* bouton déjà appuyé : il faut le relâcher d'abord */
    g_placement = 1;
}

static void placement_finir(int garder)
{
    if (garder) {
        ecrire_position();
        ecrire_reglage(g_table[R_GRILLE_COTE].cle, g_reglages[R_GRILLE_COTE]);
        ecrire_reglage(g_table[R_PLAN_COTE].cle, g_reglages[R_PLAN_COTE]);
    } else {
        memcpy(g_pos, g_pos_avant, sizeof g_pos);
        g_reglages[R_GRILLE_COTE] = g_avant_cote[B_GRILLE];
        g_reglages[R_PLAN_COTE] = g_avant_cote[B_PLAN];
    }
    g_placement = 0;
}

static int souris_appuyee(void) { return (GetAsyncKeyState(GetSystemMetrics(SM_SWAPBUTTON) ? VK_RBUTTON : VK_LBUTTON) & 0x8000) != 0; }

/* Souris dans l'image du jeu (la fenêtre peut avoir une autre taille). 0 : le jeu n'est pas au premier plan. */
static int souris_image(float *x, float *y)
{
    HWND f = GetForegroundWindow();
    DWORD pid = 0;
    POINT p;
    RECT r;
    GetWindowThreadProcessId(f, &pid);
    if (pid != GetCurrentProcessId() || !GetCursorPos(&p) || !ScreenToClient(f, &p) || !GetClientRect(f, &r) || !r.right || !r.bottom) return 0;
    *x = (float)p.x * g_boites[0].ecran_l / r.right;
    *y = (float)p.y * g_boites[0].ecran_h / r.bottom;
    return 1;
}

static float borne(float v) { return v < 0 ? 0 : v > 1000 ? 1000 : v; }

/* Coin haut gauche voulu, en points de l'écran. */
static void mettre_a(int k, float x, float y)
{
    if (g_boites[k].libre_x > 1) g_pos[k][0] = borne((x - (g_boites[k].ecran_l - g_boites[k].l - g_boites[k].libre_x) / 2) * 1000 / g_boites[k].libre_x);
    if (g_boites[k].libre_y > 1) g_pos[k][1] = borne((y - (g_boites[k].ecran_h - g_boites[k].h - g_boites[k].libre_y) / 2) * 1000 / g_boites[k].libre_y);
}

/* Premier mouvement : la grille quitte son côté, le plan quitte la grille ; chacun part d'où il est. */
static void detacher(int k)
{
    int r = k == B_PLAN ? R_PLAN_COTE : R_GRILLE_COTE, libre = g_table[r].nb - 1;
    if (g_reglages[r] == libre) return;
    mettre_a(k, g_boites[k].x, g_boites[k].y);
    g_reglages[r] = libre;
}

static void placement_tour(LONG tenues, DWORD maintenant)
{
    static DWORD avant, debut;
    static float prise_x, prise_y;
    float dt = (float)(maintenant - avant), x, y;
    int k = g_cible;
    avant = maintenant;
    if (dt > 100) dt = 100;
    if (!(tenues & 15)) debut = maintenant;
    else if (g_boites[k].l > 1) {               /* lent d'abord, pour placer finement, puis plus vite */
        float pas = dt * g_boites[k].ecran_h / 720.0f * (maintenant - debut < 400 ? 0.08f : 0.55f);
        detacher(k);
        if (g_boites[k].libre_x > 1) g_pos[k][0] = borne(g_pos[k][0] + ((tenues & M_DROITE ? pas : 0) - (tenues & M_GAUCHE ? pas : 0)) * 1000 / g_boites[k].libre_x);
        if (g_boites[k].libre_y > 1) g_pos[k][1] = borne(g_pos[k][1] + ((tenues & M_BAS ? pas : 0) - (tenues & M_HAUT ? pas : 0)) * 1000 / g_boites[k].libre_y);
    }
    if (!souris_appuyee()) { g_souris_tient = 0; return; }
    if (g_souris_tient < 0 || !g_boites[0].ecran_h || !souris_image(&x, &y)) return;
    if (!g_souris_tient) {                      /* il faut cliquer sur la grille ou sur le plan ; à côté, rien ne bouge */
        for (k = B_PLAN; k >= 0; k--)
            if (g_boites[k].l > 1 && x >= g_boites[k].x && y >= g_boites[k].y && x <= g_boites[k].x + g_boites[k].l && y <= g_boites[k].y + g_boites[k].h) break;
        if (k < 0) { g_souris_tient = -1; return; }
        g_cible = k;
        prise_x = x - g_boites[k].x;
        prise_y = y - g_boites[k].y;
        g_souris_tient = 1;
        return;
    }
    if (g_boites[k].l < 1 || (x - prise_x == g_boites[k].x && y - prise_y == g_boites[k].y)) return;     /* simple clic : choisit seulement */
    detacher(k);
    mettre_a(k, x - prise_x, y - prise_y);
}

/* Choix d'une touche : 1 = on attend que tout soit relâché, 2 = la prochaine touche appuyée est la bonne. */
static int g_saisie, g_saisie_refus, *g_saisie_pour;

static void saisie_commencer(int *touche)
{
    g_saisie_pour = touche;
    g_saisie = 1;
    g_saisie_refus = 0;
}

/* 1 : choix fini (fait ou annulé) */
static int saisie_tour(void)
{
    static BYTE avant[256];
    DWORD pid = 0;
    LONG manette = 0;
    int v, neuve = 0, tenue = 0;
    for (v = 0; v < 4; v++) manette |= g_manette_lue[v];
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    if (pid != GetCurrentProcessId()) { memset(avant, 1, sizeof avant); return 0; }
    for (v = 8; v < 255; v++) {                 /* 1 à 6 : souris */
        BYTE bas = (GetAsyncKeyState(v) & 0x8000) != 0;
        tenue |= bas;
        /* Maj, Ctrl, Alt, Windows et verrouillages : ignorés sans rien dire */
        if (bas && !avant[v] && !(v >= VK_SHIFT && v <= VK_MENU) && v != VK_CAPITAL && v != VK_LWIN && v != VK_RWIN &&
            !(v >= VK_NUMLOCK && v <= VK_RMENU) && (!neuve || touche_permise(v))) neuve = v;
        avant[v] = bas;
    }
    if (g_saisie == 1) { if (!tenue && !manette) g_saisie = 2; return 0; }
    if (neuve == VK_ESCAPE || (manette & M_RETOUR)) return 1;
    if (!neuve) return 0;
    if (!touche_permise(neuve) || neuve == g_touche_malle || neuve == (g_saisie_pour == &g_touche_menu ? g_touche_tracker : g_touche_menu)) {
        g_saisie_refus = 1;
        return 0;
    }
    *g_saisie_pour = neuve;
    ecrire_reglage(g_saisie_pour == &g_touche_menu ? "touche_menu" : "touche_tracker", neuve);
    if (g_saisie_pour == &g_touche_tracker) { g_reglages[R_TOUCHE] = 1; ecrire_reglage(g_table[R_TOUCHE].cle, 1); }
    return 1;
}

static void menu_agir(LONG t, DWORD maintenant)
{
    int r[MAX_LIGNES_MENU], n = lignes_page(g_menu_page, r), i, sens = t & M_GAUCHE ? -1 : t & (M_DROITE | M_OK) ? 1 : 0;
    if (g_placement) {
        if (t & (M_PAGE_G | M_PAGE_D)) { if (g_reglages[R_GRILLE] && g_reglages[R_PLAN]) g_cible = !g_cible; }
        else if (t & M_RETOUR) placement_finir(0);
        else if (t & (M_OK | M_OUVRIR)) placement_finir(1);
        return;
    }
    if (t & (M_RETOUR | M_OUVRIR)) { g_menu_ouvert = 0; g_clavier_attend = 1; return; }
    if (t & (M_PAGE_G | M_PAGE_D)) {
        g_menu_page = (g_menu_page + (t & M_PAGE_G ? NB_PAGES - 1 : 1)) % NB_PAGES;
        g_menu_ligne = 1;
        g_menu_refait = 1;
        return;
    }
    if (t & M_HAUT) g_menu_ligne = (g_menu_ligne + n) % (n + 1);
    if (t & M_BAS) g_menu_ligne = (g_menu_ligne + 1) % (n + 1);
    if (!sens) return;
    if (g_menu_ligne == 0) {
        g_menu_page = (g_menu_page + NB_PAGES + sens) % NB_PAGES;
        g_menu_refait = 1;
        return;
    }
    i = r[g_menu_ligne - 1];
    if (i <= L_AP_CHAMP) {
        if (!(t & M_OK)) return;
        if (i > L_AP_CHAMP - NB_CHAMPS) ecrit_commencer(L_AP_CHAMP - i, g_menu_par_manette);
        else ap_agir(i == L_AP_CONNECTER, maintenant);
        return;
    }
    if (i == L_SAUVER || i == L_MUSIQUE) {
        if (!(t & M_OK)) return;
        g_reponse_vue = maintenant | 1;
        if (i == L_MUSIQUE) g_reponse = g_action_musique && g_action_musique() ? "musique_fait" : "musique_rien";
        else if (!g_action_sauver || g_action_sauver()) g_reponse = "sauver_non";
        else { g_reponse_vue = 0; g_menu_ouvert = 0; g_clavier_attend = 1; }
        return;
    }
    if (i == L_PLACER) {
        if ((t & M_OK) && (g_reglages[R_GRILLE] || g_reglages[R_PLAN])) placement_commencer();
        return;
    }
    if (i == R_OUVRIR || (i == R_TOUCHE && (t & M_OK))) {
        if (t & M_OK) saisie_commencer(i == R_OUVRIR ? &g_touche_menu : &g_touche_tracker);
        return;
    }
    if (i == L_RESET) {
        if (!(t & M_OK)) return;
        memcpy(g_pos, g_pos_defaut, sizeof g_pos);
        ecrire_position();
        ecrire_reglage("touche_menu", g_touche_menu = VK_F1);
        ecrire_reglage("touche_tracker", g_touche_tracker = 'T');
        for (i = 0; i < NB_REGLAGES; i++) {
            g_reglages[i] = g_table[i].defaut;
            ecrire_reglage(g_table[i].cle, g_reglages[i]);
        }
        g_reset_vu = maintenant | 1;
    } else {
        g_reglages[i] = (g_reglages[i] + g_table[i].nb + sens) % g_table[i].nb;
        ecrire_reglage(g_table[i].cle, g_reglages[i]);
    }
    g_menu_refait = 1;
}

/* À chaque image : touches appuyées depuis la précédente (les flèches se répètent). */
static void menu_tour(DWORD maintenant)
{
    static LONG avant;
    static DWORD repete;
    LONG clavier, tout, neuf;
    int i;
    if (!g_interface) return;
    if (g_menu_ouvert && g_menu_page == PAGE_AP) {
        static DWORD lu;
        if (maintenant - lu >= 500) { lu = maintenant; ap_lire_etat(); }
    }
    if (g_saisie || g_ecrit) {
        if (g_saisie ? !saisie_tour() : !ecrit_tour(maintenant)) return;
        g_saisie = g_ecrit = 0;
        g_menu_refait = 1;
        avant = -1;                             /* la touche choisie est encore tenue : elle ne doit pas fermer le menu */
        g_manette_attend[0] = g_manette_attend[1] = g_manette_attend[2] = g_manette_attend[3] = 1;
        return;
    }
    clavier = tout = touches_clavier();
    for (i = 0; i < 4; i++) tout |= g_manette_lue[i];
    neuf = tout & ~avant;
    if (neuf) repete = maintenant + 400;
    else if (g_menu_ouvert && (tout & 15) && (int)(maintenant - repete) >= 0) { neuf = tout & 15; repete = maintenant + 110; }
    avant = tout;
    if (g_placement) placement_tour(tout, maintenant);
    if (g_clavier_attend && !g_menu_ouvert && !clavier && !souris_appuyee()) g_clavier_attend = 0;
    if (InterlockedExchange(&g_menu_bascule, 0)) neuf = M_OUVRIR;
    if (!neuf) return;
    if (g_menu_ouvert) {
        if (neuf & clavier) g_menu_par_manette = 0;
        else if (neuf != M_OUVRIR) g_menu_par_manette = 1;
        menu_agir(neuf, maintenant);
    } else if (neuf & M_OUVRIR) {
        g_menu_ouvert = 1;
        g_clavier_attend = 1;
        if (clavier & M_OUVRIR) g_menu_par_manette = 0;
        g_menu_ligne = 1;
        g_menu_refait = 1;
        if (!g_menu_vu) { g_menu_vu = 1; ecrire_reglage("vu", 1); }
    }
}

/* ------------------------------------------------------------ dessin du panneau */

static int menu_exemples(void) { return g_menu_ouvert && (g_menu_page == 1 || g_menu_page == 2); }

/* Côté du panneau : à droite, sauf pour ne pas couvrir ce qu'on règle (messages placés à droite, liste des noms). */
static int menu_a_gauche(void)
{
    int r[MAX_LIGNES_MENU], k;
    if (menu_exemples()) return g_reglages[R_COIN] & 1;
    if (g_menu_page != 0 || !g_menu_ligne) return 0;
    lignes_page(0, r);
    k = r[g_menu_ligne - 1];
    if (k == R_PLAN_COTE && g_reglages[R_PLAN_COTE]) return g_pos[B_PLAN][0] > 500;
    if (k == L_PLACER || k >= R_GRILLE) return g_reglages[R_GRILLE_COTE] == 2 ? g_pos[B_GRILLE][0] > 500 : !g_reglages[R_GRILLE_COTE];
    return (k == R_LISTE || k == R_COTE) && !g_reglages[R_COTE] && g_reglages[R_TRACKER] == T_ICONES;
}

static int ligne_grise(int i)
{
    if (i == L_AP_DECONNECTER) return !ap_client_occupe();
    if (i < 0 && i != L_PLACER) return 0;
    if (i >= R_C_OUI && i <= R_C_NON) return g_reglages[R_COULEURS] != 0;
    if (i == L_PLACER) i = R_GRILLE_COTE;
    if (i == R_GRILLE || i == R_PLAN || i == R_TOUCHE) return 0;
    if (i == R_GRILLE_QUOI) return !g_reglages[R_GRILLE];
    if (i == R_PLAN_COTE) return !g_reglages[R_PLAN];
    if (i == R_GRILLE_PRIS) return !g_reglages[R_GRILLE];
    if (i >= R_GRILLE_COTE && i <= R_GRILLE_ICONES) return !g_reglages[R_GRILLE] && !g_reglages[R_PLAN];
    if (g_table[i].page == 0 && i != R_TRACKER)
        return g_reglages[R_TRACKER] == T_CACHE || ((i == R_LISTE || i == R_COTE) && g_reglages[R_TRACKER] != T_ICONES);
    if (i != R_MESSAGES && (g_table[i].page == 1 || (g_table[i].page == 2 && i != R_TAILLE && i != R_FOND)))
        return !g_reglages[R_MESSAGES];
    return 0;
}

/* Page du tracker : deux parties, chacune avec son titre, et la légende entre les deux. */
#define PAS_TRACKER 25.0f
static float place_ligne(int i) { return g_menu_page == PAGE_AP ? 62 + i * 32.0f + (i >= NB_CHAMPS ? 10 : 0) : g_menu_page ? i * 32.0f : i <= R_TOUCHE ? 24 + i * PAS_TRACKER : 24 + 5 * PAS_TRACKER + 30 + 26 + (i - R_GRILLE) * PAS_TRACKER; }

/* Mode placement : cadre jaune autour de ce qui bouge (gris : l'autre), consigne du côté où il n'est pas, pointeur si Windows n'en montre pas. */
static void placement_dessiner(IDirect3DDevice9 *dev, const D3DSURFACE_DESC *d, int textes)
{
    const float u = d->Height / 720.0f, l = 920 * u, h = 58 * u, x = (d->Width - l) / 2,
                y = g_boites[g_cible].y + g_boites[g_cible].h / 2 < d->Height / 2 ? d->Height - h - 20 * u : 20 * u;
    if (!textes) {
        int i;
        CURSORINFO ci = { sizeof ci };
        float sx, sy;
        for (i = 0; i < 2; i++) {                   /* celui qui bouge en dernier, par-dessus */
            int k = i ? g_cible : !g_cible;
            const float b = 2 * u, bx = g_boites[k].x - b, by = g_boites[k].y - b, bl = g_boites[k].l + 2 * b, bh = g_boites[k].h + 2 * b;
            const DWORD c = k != g_cible ? 0xFF8A8A94 : g_souris_tient > 0 ? 0xFFFFFFFF : 0xFFFFD228;
            if (g_boites[k].l < 1) continue;
            rectangle(dev, bx, by, bl, b, c);
            rectangle(dev, bx, by + bh - b, bl, b, c);
            rectangle(dev, bx, by, b, bh, c);
            rectangle(dev, bx + bl - b, by, b, bh, c);
        }
        rectangle(dev, x - 2 * u, y - 2 * u, l + 4 * u, h + 4 * u, 0xFF5A1414);
        rectangle(dev, x, y, l, h, 0xF20D0D12);
        if (GetCursorInfo(&ci) && (!(ci.flags & CURSOR_SHOWING) || !ci.hCursor) && souris_image(&sx, &sy)) {
            disque(dev, sx, sy, 6 * u, 0xFF000000);
            disque(dev, sx, sy, 4 * u, 0xFFFFD228);
        }
        return;
    }
    ecrire(g_police_menu, x, y + 4 * u, l, 26 * u, DT_CENTER | DT_VCENTER | DT_SINGLELINE, 0xFFFFD228, interface_texte("place_titre"));
    ecrire(g_police_petite, x, y + 30 * u, l, 22 * u, DT_CENTER | DT_VCENTER | DT_SINGLELINE, 0xFFD0D0D6,
           interface_texte(g_menu_par_manette ? "place_manette" : "place_clavier"));
}

static void menu_dessiner(IDirect3DDevice9 *dev, const D3DSURFACE_DESC *d, DWORD maintenant, int textes)
{
    const float u = d->Height / 720.0f, l = 520 * u, h = (g_menu_page ? 486 : 686) * u, m = 18 * u, pas = (g_menu_page ? 32 : PAS_TRACKER) * u, yleg = 24 + 5 * PAS_TRACKER + 2;
    float x = d->Width - l - 24 * u, y = (d->Height - h) / 2, yl = y + (g_menu_page ? 88 : 82) * u;
    int r[MAX_LIGNES_MENU], n = lignes_page(g_menu_page, r), i;
    int par_acces = !g_reglages[R_COULEURS], legende_vue = g_menu_page == 0 && g_reglages[R_TRACKER] >= (par_acces ? T_POINTS : T_IMPORTANCE);
    if (menu_a_gauche()) x = 24 * u;
    if (!textes) {
        rectangle(dev, x - 2 * u, y - 2 * u, l + 4 * u, h + 4 * u, 0xFF5A1414);
        rectangle(dev, x, y, l, h, 0xF20D0D12);
        rectangle(dev, x, y, l, 40 * u, 0xFF1C1012);
        for (i = 0; i < NB_PAGES; i++) {
            float lt = (l - 2 * m) / NB_PAGES;
            int ici = i == g_menu_page;
            rectangle(dev, x + m + i * lt, y + 48 * u, lt - 4 * u, 28 * u, ici ? 0xFF7A1C1C : 0xFF1E1E26);
            if (ici && g_menu_ligne == 0) rectangle(dev, x + m + i * lt, y + 74 * u, lt - 4 * u, 2 * u, 0xFFFFD228);
        }
        for (i = 0; i < n; i++)
            if (g_menu_ligne == i + 1) {
                rectangle(dev, x + 8 * u, yl + place_ligne(i) * u, l - 16 * u, pas - 2 * u, 0xFF3A1A1C);
                rectangle(dev, x + 8 * u, yl + place_ligne(i) * u, 3 * u, pas - 2 * u, 0xFFFFD228);
            }
        rectangle(dev, x + m, y + h - 134 * u, l - 2 * m, 1 * u < 1 ? 1 : 1 * u, 0xFF3A3A44);
        if (g_menu_page == PAGE_AP) {
            DWORD c;
            ap_etat(maintenant, &c);
            rectangle(dev, x + m, yl, l - 2 * m, 50 * u, 0xFF1A1A22);
            disque(dev, x + m + 16 * u, yl + 25 * u, 6 * u, c);
        }
        if (legende_vue)
            for (i = 0; i < 3; i++) symbole(dev, x + m + 10 * u + i * (l - 2 * m) / 3, yl + (yleg + 12) * u, 7 * u, par_acces ? O_ORDINAIRE : 2 - i,
                                            par_acces ? couleur_de(R_C_OUI + i) : couleur_de(R_C_CLE + i));
        for (i = 0; i < n; i++)                  /* pastille devant le nom de chaque couleur */
            if (r[i] >= R_C_OUI && r[i] <= R_C_AUTRE)
                symbole(dev, x + l * 0.60f, yl + (place_ligne(i) + 15) * u, 7 * u, r[i] == R_C_CLE ? O_IMPORTANT : O_ORDINAIRE, couleur_de(r[i]));
        return;
    }
    ecrire(g_police_menu, x + m, y, l - 2 * m, 40 * u, DT_LEFT | DT_VCENTER | DT_SINGLELINE, 0xFFFFFFFF, interface_texte("titre"));
    for (i = 0; i < NB_PAGES; i++) {
        char cle[8];
        float lt = (l - 2 * m) / NB_PAGES;
        _snprintf(cle, sizeof cle, "page%d", i);
        ecrire(g_police_petite, x + m + i * lt, y + 48 * u, lt - 4 * u, 28 * u, DT_CENTER | DT_VCENTER | DT_SINGLELINE,
               i == g_menu_page ? 0xFFFFFFFF : 0xFFA8A8B0, interface_texte(cle));
    }
    if (g_menu_page == 0) {
        ecrire(g_police_petite, x + m, yl, l - 2 * m, 24 * u, DT_LEFT | DT_VCENTER | DT_SINGLELINE, 0xFFE07070, interface_texte("sec_carte"));
        ecrire(g_police_petite, x + m, yl + (place_ligne(R_GRILLE) - 25) * u, l - 2 * m, 24 * u, DT_LEFT | DT_VCENTER | DT_SINGLELINE,
               0xFFE07070, interface_texte("sec_jeu"));
    }
    if (g_menu_page == PAGE_AP) {
        DWORD c;
        const char *cle = ap_etat(maintenant, &c);
        WCHAR t[400];
        lstrcpynW(t, interface_texte(cle), 200);
        if (!strcmp(cle, "ap_e_connecte")) _snwprintf(t + wcslen(t), 190, L"   \x00B7   %ls   \x00B7   %ls", g_champs[CH_JOUEUR], g_champs[CH_SERVEUR]);
        else if (!strcmp(cle, "ap_e_refuse") && g_ap_detail[0]) _snwprintf(t + wcslen(t), 190, L" (%ls)", g_ap_detail);
        t[399] = 0;
        if (!strcmp(cle, "ap_e_seed")) ecrire_lignes(g_police_petite, x + m + 34 * u, yl + 7 * u, l - 2 * m - 44 * u, 18 * u, c, t);
        else ecrire(g_police_petite, x + m + 34 * u, yl, l - 2 * m - 44 * u, 50 * u, DT_LEFT | DT_VCENTER | DT_SINGLELINE, c == 0xFF8A8A94 ? 0xFFD0D0D6 : c, t);
    }
    for (i = 0; i < n; i++) {
        int k = r[i], ici = g_menu_ligne == i + 1;
        DWORD c = ligne_grise(k) ? 0xFF74747C : 0xFFECECF0;
        ecrire(g_police_menu, x + m, yl + place_ligne(i) * u, l * 0.60f, pas - 2 * u, DT_LEFT | DT_VCENTER | DT_SINGLELINE, c,
               texte_2("r_", nom_ligne(k)));
        if (k <= L_AP_CHAMP && k > L_AP_CHAMP - NB_CHAMPS) {
            WCHAR v[80];
            champ_montrer(L_AP_CHAMP - k, g_ecrit && g_ecrit_champ == L_AP_CHAMP - k, v, 80);
            ecrire(g_police_menu, x + l * 0.34f, yl + place_ligne(i) * u, l * 0.66f - m, pas - 2 * u, DT_RIGHT | DT_VCENTER | DT_SINGLELINE,
                   ici ? 0xFFFFD228 : 0xFFB8D8FF, v);
        }
        if (k == L_PLACER)
            ecrire(g_police_menu, x + l * 0.45f, yl + place_ligne(i) * u, l * 0.55f - m, pas - 2 * u, DT_RIGHT | DT_VCENTER | DT_SINGLELINE,
                   ligne_grise(k) ? c : ici ? 0xFFFFD228 : 0xFFB8D8FF, interface_texte("verrouille"));
        if (k >= 0) {
            const char *choix = g_table[k].choix[g_reglages[k]];
            WCHAR v[80], direct[40];
            const WCHAR *t = interface_texte(choix);
            if (k == R_OUVRIR || (k == R_TOUCHE && g_reglages[k])) { nom_touche(k == R_OUVRIR ? g_touche_menu : g_touche_tracker, direct, 40); t = direct; }
            if (g_saisie && ici) t = L"…";
            if (choix[0] == '=') { MultiByteToWideChar(CP_UTF8, 0, choix + 1, -1, direct, 40); t = direct; }
            _snwprintf(v, 79, ici && k != R_OUVRIR && !g_saisie ? L"\x25C4  %ls  \x25BA" : L"%ls", t);
            v[79] = 0;
            ecrire(g_police_menu, x + l * 0.45f, yl + place_ligne(i) * u, l * 0.55f - m, pas - 2 * u, DT_RIGHT | DT_VCENTER | DT_SINGLELINE,
                   ligne_grise(k) ? c : ici ? 0xFFFFD228 : 0xFFB8D8FF, v);
        }
    }
    if (legende_vue) {
        static const char *const types[3] = { "leg_important", "leg_utile", "leg_ordinaire" }, *const acces[3] = { "leg_oui", "leg_risque", "leg_non" };
        const char *const *legende = par_acces ? acces : types;
        for (i = 0; i < 3; i++)
            ecrire(g_police_petite, x + m + 24 * u + i * (l - 2 * m) / 3, yl + yleg * u, (l - 2 * m) / 3 - 26 * u, 24 * u,
                   DT_LEFT | DT_VCENTER | DT_SINGLELINE, 0xFFD0D0D6, interface_texte(legende[i]));
    }
    {
        int k = g_menu_ligne ? r[g_menu_ligne - 1] : 0;
        const WCHAR *t = g_menu_ligne ? texte_2("d_", nom_ligne(k)) : L"";
        if (k == L_RESET && g_reset_vu && maintenant - g_reset_vu < 4000) t = interface_texte("reset_fait");
        if ((k == L_SAUVER || k == L_MUSIQUE) && g_reponse_vue && maintenant - g_reponse_vue < 5000) t = interface_texte(g_reponse);
        if (k <= L_AP_CONNECTER && g_ap_reponse_vue && maintenant - g_ap_reponse_vue < 8000) t = interface_texte(g_ap_reponse);
        if (g_saisie) t = interface_texte(g_saisie_refus ? "saisie_refus" : "saisie");
        if (g_ecrit) t = interface_texte(g_ecrit_manette ? "ap_ecrire_manette" : "ap_ecrire_clavier");
        ecrire_lignes(g_police_petite, x + m, y + h - 128 * u, l - 2 * m, 18 * u, g_saisie || g_ecrit ? 0xFFFFD228 : 0xFFD0D0D6, t);
    }
    ecrire_lignes(g_police_petite, x + m, y + h - 70 * u, l - 2 * m, 18 * u, 0xFFE0A050, interface_texte("pas_de_pause"));
    ecrire(g_police_petite, x + m, y + h - 30 * u, l - 2 * m, 22 * u, DT_LEFT | DT_VCENTER | DT_SINGLELINE, 0xFF9A9AA4,
           interface_texte(g_menu_par_manette ? "aide_manette" : "aide_clavier"));
}
