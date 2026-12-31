/* interface_jeu.h : interface en jeu (27/12/2026) : ce que partagent randomizer.c (tracker, touches) et messages_jeu.c
 * (dessin, menu de réglages). Les réglages sont changés en jeu et gardés dans randomizer_interface.ini. */
#ifndef INTERFACE_JEU_H
#define INTERFACE_JEU_H
#include <windows.h>

/* Réglages : valeur = rang du choix dans le tableau de menu_jeu.h (même ordre). */
enum { R_TRACKER, R_POINTS, R_LISTE, R_COTE, R_TOUCHE,
       R_GRILLE, R_GRILLE_QUOI, R_PLAN, R_GRILLE_COTE, R_PLAN_COTE, R_GRILLE_TAILLE, R_GRILLE_FOND, R_GRILLE_ICONES, R_GRILLE_PRIS,
       R_MESSAGES, R_RECUS, R_ENVOYES, R_TROUVES, R_JOUEURS, R_MORTS,
       R_STYLE, R_LIEU, R_ICONES, R_DUREE, R_TAILLE, R_COIN, R_NOMBRE, R_FOND,
       R_PIECE, R_OUVRIR, R_MANETTE, R_MUSIQUES, R_BRUITAGES,
       R_COULEURS, R_C_OUI, R_C_RISQUE, R_C_NON, R_C_CLE, R_C_ARME, R_C_AUTRE, NB_REGLAGES };
enum { A_OUI, A_RISQUE, A_NON, A_INCONNU };                         /* accès à un lieu, maintenant (31/12/2026) */
enum { T_CACHE, T_POINTS, T_IMPORTANCE, T_ICONES };                 /* R_TRACKER */
enum { L_AUCUNE, L_PIECE, L_ETAGE };                                /* R_LISTE */
enum { O_ORDINAIRE, O_UTILE, O_IMPORTANT };                         /* importance d'un objet */
#define ID_AUTRE_JOUEUR (-1)

extern volatile LONG g_reglages[NB_REGLAGES];
extern int g_touche_menu, g_touche_tracker, g_touche_malle;          /* codes de touches Windows ; 0 : aucune */
extern int g_interface;                 /* MenuJeu dans randomizer.ini : 1 par défaut */

/* Point de la carte : nb objets réunis ; image de 1280 x 720, comme les menus du jeu ; id et importance du plus important. */
typedef struct { float x, y; int nb, piece, importance, id, acces; } PointCarte;
int  reunir_points(PointCarte *p, int n);                            /* points trop proches : un seul, avec leur nombre */
/* Ligne de la liste des noms ; nb : exemplaires. */
typedef struct { WCHAR nom[80], joueur[32]; int importance, id, nb, acces; } LigneListe;

/* Grille des objets, pendant la partie : pris sur total ; usages : serrures qu'une clé peut encore ouvrir (-1 : pas une clé portée). */
typedef struct { BYTE id, importance, pris, total; signed char usages; } CaseGrille;
/* Plan de la pièce actuelle : 1 ou 2 morceaux de la carte du jeu (place et taille dans l'image de 1280 x 720 ; endroit dans la
 * planche randomizer_plans.dds), objets restants, joueur. */
typedef struct {
    int nb, nb_points, joueur;
    struct { float x, y, l, h; int u, v, lt, ht; } morceaux[2];
    float jx, jy;
    PointCarte points[32];
} PlanPiece;

int  messages_demarrer(const char *dossier, void (*noter)(const char *fmt, ...));
void messages_limiter_images(int ips);
void messages_ajouter(const char *utf8);
void messages_piece(const char *nom, const char *numero);
void messages_lire_fichier(void);
void messages_preparer(const char *dossier);                         /* avant de lancer le client Archipelago */
void messages_bilan(LONG *present, LONG *present_chaine, LONG *fin_scene);
/* tracker, demandés à chaque image : points ; puis liste des noms (renvoie -1 : pas de liste) et son titre */
void messages_points(int (*points)(PointCarte *, int), int (*liste)(LigneListe *, int, WCHAR *, int));

/* pendant la partie : objets de la grille (-1 : rien à montrer maintenant), plan de la pièce (0 : inconnu) */
void messages_grille(int (*grille)(CaseGrille *, int), int (*plan)(PlanPiece *));

/* menu de réglages */
void interface_message(const char *cle);                            /* un texte du menu, montré comme un message */
extern int (*g_action_sauver)(void);        /* « Sauvegarder maintenant » ; 0 : demande prise, sinon impossible */
extern int (*g_action_musique)(void);       /* remet la musique du jeu dans cette pièce ; 0 : aucune n'y est changée */
extern int (*g_action_client)(void);       /* lance le client Archipelago ; 0 : lancé */
void interface_demarrer(const char *dossier, int nom_piece);        /* lit les réglages et les textes */
const WCHAR *interface_texte(const char *cle);                      /* texte dans la langue de l'appli, sinon en français */
const WCHAR *interface_objet(int id, int *importance);              /* nom d'un objet du jeu */
void interface_annonce(void);                                       /* « F1 : réglages », jusqu'à la première ouverture */
void interface_annonce_malle(int boutons);                          /* « malle n'importe où », au début d'une partie à portes */
int  interface_ouverte(void);
int  interface_regle_tracker(void);                                 /* menu ouvert sur la page du tracker */
int  interface_clavier_bloque(void);                                /* le jeu ne doit pas lire le clavier */
int  interface_manette(DWORD numero, WORD boutons, SHORT x, SHORT y, int gachettes);   /* 1 : à cacher au jeu */
WORD interface_boutons(DWORD numero, WORD boutons);     /* menu fermé : boutons à donner au jeu (Back + Start) */
#endif
