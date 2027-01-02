/*
 * randomizer.c : randomizer Resident Evil HD Remaster sans Cheat Engine (version 0.1)
 *
 * Cible : bhd.exe Steam de 9 640 360 octets
 *         (SHA-256 39B840663E4B1A6835C60CBD176E4EE6C21B9197FC2C2DD733F2A7C36A0B429A).
 *
 * Principe (le même que appliquer_seed.lua, déjà validé en jeu) :
 *   - un point d'arrêt matériel (registre de débogage DR0) sur bhd.exe+1512ED, l'endroit où le jeu
 *     va lire l'objet posé que le joueur ramasse (EAX = structure de l'objet) ;
 *   - quand il se déclenche, on identifie l'emplacement (pièce + 8 valeurs fixes en +0x10..+0x2C)
 *     et, si la seed prévoit un autre objet, on écrit (id << 16) | quantité en +0x34.
 *   Le code du jeu n'est jamais modifié : sur le disque il est chiffré par la protection Steam,
 *   on ne peut donc pas y poser un détour sans connaître les octets déchiffrés.
 *
 * Chargement : la DLL se fait passer pour xinput1_4.dll (le jeu l'importe, et dinput8.dll est
 * déjà occupé par BhdTool). Toutes les fonctions XInput sont transmises à la vraie DLL de Windows.
 *
 * Fichiers, tous dans le dossier du jeu :
 *   randomizer.ini            (facultatif) [Randomizer] Actif=1  Seed=randomizer_seed.lua
 *   randomizer_seed.lua       seed produite par generateur_seed.py (le fichier seed_<n>.lua renommé)
 *   randomizer_journal.txt    ce que fait la DLL : seed chargée, remplacements, objets non répertoriés
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <ctype.h>
#include <math.h>

#define TAILLE_BHD_EXE  9640360u             /* seule version prise en charge */
#define BASE_JEU        0x400000u            /* bhd.exe n'utilise pas l'ASLR */
#define ADR_LECTURE     (BASE_JEU + 0x1512EDu)
#ifndef ADR_PTR_PARTIE
#define ADR_PTR_PARTIE  (BASE_JEU + 0x8F2F28u)
#define ADR_TABLE_OBJETS (BASE_JEU + 0x8C11D0u)   /* table des objets : 0x90 o par id, nom « iNNN » en +0x0C */
#endif
#define OFF_ZONE        0xE472Cu
#define OFF_PIECE       0xE4730u

#define MAX_EMPLACEMENTS 2048
#define MAX_THREADS      1024

typedef struct {
    DWORD piece;
    DWORD empreinte[8];
    DWORD id, qte;
    DWORD ancien;            /* id d'origine (seeds v0.9.8+ ; 0 = inconnu) : on ne remplace que lui */
    DWORD obj;               /* objet « mobile » (v0.9.8+) : repéré par son identifiant ([objet+0x30] >> 16), pas par
                              * sa position (le collier du balcon suit un corps) ; 0 = repéré par sa position */
} Emplacement;

/* L'emplacement e correspond-il à l'objet (pièce, valeurs +0x10..+0x2C, identifiant +0x30 >> 16) ? */
static int correspond(const Emplacement *e, DWORD piece, const DWORD *valeurs, DWORD obj)
{
    if (e->piece != piece) return 0;
    if (e->obj) return e->obj == obj;
    return memcmp(e->empreinte, valeurs, 8 * sizeof(DWORD)) == 0;
}

static Emplacement g_seed[MAX_EMPLACEMENTS];
static int   g_nb;
static long  g_graine = -1;
static int   g_armes = -1;               /* -1 inconnu, 0 non, 1 oui */
static int   g_visible_seed;              /* objets_visibles = true dans la seed */

/* Modèles décoratifs à remplacer : dans la pièce « salle », un modèle de l'objet « ancien » devient « nouveau »
 * (lignes « salle = …, ancien = …, nouveau = … » de la seed, v0.8.7+). */
#define MAX_DECORS 512
/* modele : id réellement demandé au jeu (classe empruntée d'un modèle fait maison, ex. 89 pour le logo Archipelago :
 * fusil du mur du salon 116 resté affiché en Archipelago, Nefer, 11/12/2026 ; nouveau = 0 : objet d'un autre joueur) */
typedef struct { DWORD piece, ancien, nouveau, modele; BYTE ok; } Decor;
static Decor g_decors[MAX_DECORS];
static int   g_nb_decors;

/* Objets « examinés » (donnés sans objet posé dans la pièce : joyaux des têtes de trophées, document sur le corps
 * de Wesker…) : dans la pièce « examen », l'objet d'id « ancien » devient id / qte
 * (lignes « examen = …, ancien = …, id = …, qte = … » de la seed, v0.9.3+). */
#define MAX_EXAMENS 256
/* lieu (Archipelago, 12/12/2026) : 1re valeur de l'empreinte du lieu posé que le jeu donne par une scène (manivelle
 * hexagonale sur le corps d'Enrico, 30A : Nefer en a eu une 2e au lieu de l'objet Archipelago) ; 0 = pas un lieu AP */
typedef struct { DWORD piece, ancien, id, qte, lieu; } Examen;
static Examen g_examens[MAX_EXAMENS];
static int    g_nb_examens;

/* Objets posés dans un mécanisme (ex. la capsule de carburant dans la machine de la 50F) : leur point de
 * placement est caché dans le décor, seul le modèle d'origine dépasse. Le nouvel objet est remonté de « y »
 * (lignes « decalage = pièce, ancien = id d'origine, y = … » de la seed, v0.9.3+). */
/* Malle de départ (v0.9.5) : au début d'une nouvelle partie, la case « malle » de la malle, qui contient l'objet
 * « ancien », reçoit id / qte (lignes « malle = case, ancien = …, id = …, qte = … » de la seed). */
/* Inventaire de départ (v0.9.6) : au début d'une nouvelle partie, la case « inv » de l'inventaire qui contient
 * l'objet « ancien » reçoit id / qte (option « Couteau de départ aléatoire ») ; l'arme « depart » x qte est donnée
 * dans la première case vide (option « Arme garantie au départ »). Lignes « inv = case, ancien, id, qte » et
 * « depart = id, qte » de la seed. */
#define MAX_INV 8
typedef struct { DWORD caseno, ancien, id, qte; } CaseInv;
static CaseInv g_inv[MAX_INV];
static int     g_nb_inv;
static DWORD   g_depart_id, g_depart_qte;
/* Difficulté de la partie pour laquelle la seed est faite ([partie]+0x24 : 0 Facile, 1 Normal, 2 Expert,
 * 3 Débutant ; relevé le 22/11/2026). -1 : seed d'avant la v0.9.7, aucune vérification. */
static LONG    g_difficulte = -1;
/* Personnage de la seed (« perso = 0/1 », v0.9.8.5 : 0 Chris, 1 Jill = [partie]+0x5110). -1 : seed plus ancienne
 * (Chris seulement), aucune vérification. */
static LONG    g_perso = -1;
/* « placard = 1 » : option Clé du placard dès le départ (v0.9.7.3), voir ADR_PLACARD */
static int     g_placard;
/* « malle_sans_cle = 1 » (25/12/2026) : porte de la salle des costumes mélangée, sa clé est par terre dans le jeu ; celle que
 * le jeu met dans la malle en « Une fois de plus » est retirée (cle_hors_malle) */
static int     g_malle_sans_cle;
/* « digicode = 1 » (25/12/2026) : porte à digicode de la Gallery (408) déjà ouverte, voir ADR_DIGICODE */
static int     g_digicode;
/* « rebecca = 1 » (25/12/2026) : sauvetage de Rebecca sans compte à rebours, voir ADR_REBECCA */
static int     g_rebecca;
/* « malle_partout = 1 » (29/12/2026) : portes aléatoires, la malle à distance d'Archipelago marche aussi en solo, dès le début et
 * jusqu'à la première vraie malle */
static int     g_malle_partout;
static volatile LONG g_cle_malle_depuis;    /* heure de la nouvelle partie (0 : rien à faire) */
/* « ufp = 1 » : seed pour une partie « Une fois de plus » (v0.9.7.3), voir ADR_NP_ARMES */
static int     g_ufp;
/* « forest = 1 » (option « Pour les fous », 18/12/2026) : zombie Forest (bonus One Dangerous Zombie) ; sinon il est
 * retiré. Le jeu le crée (type 0x17, variante 3, à 6 endroits du manoir) seulement si le bit 0 de [partie+0x28] est mis
 * (bhd.exe+47ED80) ; ce bit est recopié des options à chaque nouvelle partie, et le bonus, une fois débloqué, est actif
 * partout dans la version Steam (Nico). Bit 1 = partie « Une fois de plus » (relevé de Nico) : jamais touché. */
static int     g_forest;
static int     g_seed_passer_intro;   /* « passer_intro = 1 » : portes aléatoires (Jojo, 18/12/2026) */
/* Secours du chien du balcon (v0.9.8.4, ligne « secours = 0x40C, id, qte ») : une fois la Plante 42 tuée, le chien
 * (appelé avec le sifflet) ne vient plus. Si on ramasse l'objet de la salle de la Plante 42 sans avoir eu celui du
 * chien, il est mis dans la malle (par la boucle de surveillance, pas pendant le ramassage). Depuis le 09/12/2026,
 * « chien pris » et « secours donné » sont rangés dans l'état de la partie (EtatPartie, enregistré avec la
 * sauvegarde) : plus de double après une relance du jeu, et un vieux chargement retrouve le bon état. */
#define PIECE_CHIEN 0x203
static DWORD   g_secours_piece, g_secours_id, g_secours_qte;
static volatile LONG g_secours_a_donner;
/* Archipelago (version de test, 09/12/2026) : seed « archipelago = 1 » écrite par le client de l'appli. Chaque
 * ramassage d'un emplacement de la seed est noté (file g_ap_*) puis écrit par la boucle de surveillance dans
 * randomizer_ap_lieux.txt (une ligne « piece empreinte0 ancien », ancien = objet d'origine : zones partagées) ; l'appli l'envoie au serveur. Les objets reçus des autres
 * joueurs arrivent dans randomizer_ap_objets.txt (lignes « index id qte », index à partir de 1) : la DLL donne ceux
 * dont l'index dépasse EtatPartie.ap_recus (rangé dans la sauvegarde : jamais deux fois, et un vieux chargement les
 * redonne). Un objet d'un autre joueur ramassé ici est remplacé par « rien » (id 0, quantité 0 : l'objet disparaît
 * du sol et n'arrive pas dans l'inventaire, test du 09/12/2026). */
static int g_ap;
#define AP_FILE 64
static DWORD g_ap_piece[AP_FILE], g_ap_emp[AP_FILE], g_ap_ancien[AP_FILE], g_ap_emp3[AP_FILE];   /* emp3 : herbes en rang (400, 213) */
static volatile LONG g_ap_ecrit, g_ap_lu;

#define MAX_MALLE 32
typedef struct { DWORD caseno, ancien, id, qte; } CaseMalle;
static CaseMalle g_malle[MAX_MALLE];
static int       g_nb_malle;

#define MAX_DECALAGES 64
typedef struct { DWORD piece, ancien; float y; } Decalage;
static Decalage g_decalages[MAX_DECALAGES];
static int      g_nb_decalages;
static int      g_test_hauteurs;   /* TestHauteurs=1 (essai) : les objets remontés changent de hauteur à chaque visite */

static char  g_dossier[MAX_PATH];        /* dossier du jeu, avec la barre oblique finale */
static char  g_journal[MAX_PATH];
static CRITICAL_SECTION g_verrou_journal;

static volatile LONG g_actif;            /* 1 : point d'arrêt armé */
static volatile LONG g_coupe;            /* 1 : garde-fou déclenché, on désarme tout */
static DWORD g_fenetre_debut, g_fenetre_compte, g_messages;

/* Messages affichés par-dessus l'image du jeu (messages_jeu.c, Archipelago, 07/12/2026). */
typedef void (*FonctionJournal)(const char *fmt, ...);
#include "interface_jeu.h"
/* Activité sur le profil Discord (discord.c, 23/12/2026). */
void discord_demarrer(const char *dossier, FonctionJournal noter, const char *bouton);
void discord_activite(const char *ligne1, const char *ligne2);
/* Messages en jeu de la DLL traduits (09/12/2026) : randomizer_ap_textes.txt, écrit par le client Archipelago dans la
 * langue de l'application (« clé<TAB>texte », UTF-8) ; à défaut, le texte français. */
static const char *texte_jeu(const char *cle, const char *defaut)
{
    static char texte[512];
    char chemin[MAX_PATH], ligne[512];
    size_t n = strlen(cle);
    FILE *f;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_textes.txt", g_dossier);
    if ((f = fopen(chemin, "rb")) == NULL) return defaut;
    while (fgets(ligne, sizeof ligne, f)) {
        if (strncmp(ligne, cle, n) == 0 && ligne[n] == '\t') {
            char *fin = strpbrk(ligne + n + 1, "\r\n");
            if (fin) *fin = 0;
            lstrcpynA(texte, ligne + n + 1, sizeof texte);
            fclose(f);
            return texte;
        }
    }
    fclose(f);
    return defaut;
}
static int g_messages_jeu;               /* MessagesJeu=1 dans randomizer.ini */
static int g_limite_images;              /* LimiteImages=90 : images par seconde au plus (0 = pas de limite) */

/* ------------------------------------------------------------------ journal */

static void journal(const char *fmt, ...)
{
    char ligne[1024];
    SYSTEMTIME t;
    int n;
    va_list ap;
    HANDLE f;
    DWORD ecrit;

    GetLocalTime(&t);
    /* Date (16/12/2026, Jojo : journal de Nico sur plusieurs jours, impossible de savoir lesquels) : au premier
     * message et à chaque changement de jour, une ligne « ---- date … » (date, heure UTC, fuseau) avant le message. */
    {
        static WORD jour_note, mois_note, annee_note;
        if (t.wDay != jour_note || t.wMonth != mois_note || t.wYear != annee_note) {
            SYSTEMTIME u;
            TIME_ZONE_INFORMATION fz;
            DWORD r = GetTimeZoneInformation(&fz);
            long biais = -(long)fz.Bias - (r == TIME_ZONE_ID_DAYLIGHT ? (long)fz.DaylightBias : 0);
            char date[160];
            int m;
            GetSystemTime(&u);
            jour_note = t.wDay; mois_note = t.wMonth; annee_note = t.wYear;
            m = _snprintf(date, sizeof date - 2, "%02d:%02d:%02d\t---- date : %02d/%02d/%04d (heure UTC %02d:%02d, "
                          "fuseau UTC%+ld:%02ld)\r\n", t.wHour, t.wMinute, t.wSecond, t.wDay, t.wMonth, t.wYear,
                          u.wHour, u.wMinute, biais / 60, (biais < 0 ? -biais : biais) % 60);
            if (m > 0) {
                EnterCriticalSection(&g_verrou_journal);
                f = CreateFileA(g_journal, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL,
                                OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
                if (f != INVALID_HANDLE_VALUE) {
                    WriteFile(f, date, (DWORD)m, &ecrit, NULL);
                    CloseHandle(f);
                }
                LeaveCriticalSection(&g_verrou_journal);
            }
        }
    }
    n = _snprintf(ligne, sizeof ligne - 2, "%02d:%02d:%02d\t", t.wHour, t.wMinute, t.wSecond);
    va_start(ap, fmt);
    n += _vsnprintf(ligne + n, sizeof ligne - 2 - n, fmt, ap);
    va_end(ap);
    if (n < 0 || n > (int)sizeof ligne - 2) n = (int)sizeof ligne - 2;
    ligne[n++] = '\r';
    ligne[n++] = '\n';

    EnterCriticalSection(&g_verrou_journal);
    f = CreateFileA(g_journal, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL,
                    OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f != INVALID_HANDLE_VALUE) {
        WriteFile(f, ligne, (DWORD)n, &ecrit, NULL);
        CloseHandle(f);
    }
    LeaveCriticalSection(&g_verrou_journal);
}

/* ------------------------------------------------------------- lecture seed */

/* Lit le fichier seed_<n>.lua produit par generateur_seed.py. On ne fait pas un vrai analyseur
 * Lua : chaque ligne contenant « piece = » donne, dans l'ordre, 11 nombres :
 * pièce, 8 valeurs d'empreinte, id, quantité. */
static int lire_nombres(const char *ligne, DWORD *sortie, int max)
{
    int n = 0;
    const char *p = ligne;
    while (*p && n < max) {
        int debut_mot = (p == ligne) || !(isalnum((unsigned char)p[-1]) || p[-1] == '_');
        if (debut_mot && isdigit((unsigned char)*p)) {
            char *fin;
            sortie[n++] = (DWORD)strtoul(p, &fin, 0);   /* base 0 : gère 0x... et le décimal */
            p = fin;
        } else {
            p++;
        }
    }
    return n;
}

/* Ennemis aléatoires (22/12/2026, première version) : lignes « ennemi = pièce, drapeau, ancien, type, variante, anim,
 * octet » de la seed. L'ennemi de cette pièce qui porte ce numéro de drapeau ET ce type d'origine est remplacé juste
 * avant sa création (voir remplacer_ennemi). octet = 256 : laissé tel quel. « sons = pièce, type » : banque de sons
 * chargée dans la pièce. « reveil_crimson = N » : chance sur 100 qu'un corps couché se relève au passage du joueur. */
#define MAX_ENNEMIS_SEED 256
#define MAX_SONS_SEED 64
/* Portes mélangées de la seed (23/12/2026) : « porte = pièce, n°, arrivée, caméra, serrure, x, y, z, angle, drapeau »
 * (serrure 255 : celle du jeu ; drapeau, facultatif : numéro du groupe 4 qui retient que la serrure est ouverte, le même
 * des deux côtés ; le jeu ne se sert pas de 0x80 à 0xFF) et « commencer = arrivée, caméra, x, y, z, angle » (pièce de départ d'une nouvelle partie). */
typedef struct { DWORD piece, n, dest, camera, serrure; float pos[3], angle; DWORD drapeau; } PorteSeed;
#define MAX_PORTES_SEED 400
static PorteSeed g_portes_seed[MAX_PORTES_SEED], g_commencer;
static int g_nb_portes_seed;
typedef struct { DWORD piece, drapeau, ancien, type, variante, anim, octet; } EnnemiSeed;
static EnnemiSeed g_ennemis_seed[MAX_ENNEMIS_SEED];
static struct { DWORD piece, type; } g_sons_seed[MAX_SONS_SEED];
static int g_nb_ennemis_seed, g_nb_sons_seed, g_seed_reveil;

#define MAX_LOGIQUE 1200
static char *g_acces_seed[MAX_LOGIQUE + 1];
static int g_nb_acces_seed;

static int charger_seed(const char *chemin)
{
    FILE *f = fopen(chemin, "rb");
    char ligne[1024];
    if (!f) return 0;
    g_nb = 0;
    while (fgets(ligne, sizeof ligne, f)) {
        if (strstr(ligne, "secours =")) {
            DWORD v[4];
            if (lire_nombres(ligne, v, 4) == 3 && v[1] > 0 && v[1] < 0x100) {
                g_secours_piece = v[0];
                g_secours_id = v[1];
                g_secours_qte = v[2];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "ennemi =")) {
            DWORD v[8];
            if (lire_nombres(ligne, v, 8) == 7 && g_nb_ennemis_seed < MAX_ENNEMIS_SEED && v[3] < 0x33 && v[5] < 32) {
                EnnemiSeed *e = &g_ennemis_seed[g_nb_ennemis_seed++];
                e->piece = v[0]; e->drapeau = v[1]; e->ancien = v[2]; e->type = v[3];
                e->variante = v[4]; e->anim = v[5]; e->octet = v[6];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "\"acces =")) {         /* portes mélangées : logique pour les couleurs du tracker (31/12/2026) */
            char *a = strstr(ligne, "acces =") + 7, *b;
            while (*a == ' ') a++;
            if ((b = strchr(a, '"')) != NULL) *b = 0;
            if (g_nb_acces_seed < MAX_LOGIQUE && (g_acces_seed[g_nb_acces_seed] = _strdup(a)) != NULL) g_nb_acces_seed++;
        } else if (strstr(ligne, "porte =")) {
            PorteSeed p = { 0 };
            if (sscanf(strstr(ligne, "porte =") + 7, " %li , %li , %li , %li , %li , %f , %f , %f , %f , %li", (long *)&p.piece,
                       (long *)&p.n, (long *)&p.dest, (long *)&p.camera, (long *)&p.serrure, &p.pos[0], &p.pos[1], &p.pos[2],
                       &p.angle, (long *)&p.drapeau) >= 9 && p.drapeau < 0x100 && g_nb_portes_seed < MAX_PORTES_SEED && p.dest >= 0x100 && p.dest < 0x600)
                g_portes_seed[g_nb_portes_seed++] = p;
            else journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
        } else if (strstr(ligne, "commencer =")) {
            PorteSeed p = { 0 };
            if (sscanf(strstr(ligne, "commencer =") + 11, " { %li , %li , %f , %f , %f , %f", (long *)&p.dest, (long *)&p.camera,
                       &p.pos[0], &p.pos[1], &p.pos[2], &p.angle) == 6 && p.dest >= 0x100 && p.dest < 0x600)
                g_commencer = p;
            else journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
        } else if (strstr(ligne, "sons =")) {
            DWORD v[3];
            if (lire_nombres(ligne, v, 3) == 2 && g_nb_sons_seed < MAX_SONS_SEED && v[1] < 0x33) {
                g_sons_seed[g_nb_sons_seed].piece = v[0];
                g_sons_seed[g_nb_sons_seed++].type = v[1];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "reveil_crimson =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1 && v[0] <= 100) g_seed_reveil = (int)v[0];
        } else if (strstr(ligne, "passer_intro =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_seed_passer_intro = v[0] != 0;
        } else if (strstr(ligne, "forest =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_forest = v[0] != 0;
        } else if (strstr(ligne, "ufp =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_ufp = v[0] != 0;
        } else if (strstr(ligne, "malle_sans_cle =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_malle_sans_cle = v[0] != 0;
        } else if (strstr(ligne, "malle_partout =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_malle_partout = v[0] != 0;
        } else if (strstr(ligne, "rebecca =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_rebecca = v[0] != 0;
        } else if (strstr(ligne, "digicode =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_digicode = v[0] != 0;
        } else if (strstr(ligne, "placard =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_placard = v[0] != 0;
        } else if (strstr(ligne, "perso =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1 && v[0] <= 1) g_perso = (LONG)v[0];
            else journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
        } else if (strstr(ligne, "difficulte =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1 && v[0] <= 3) g_difficulte = (LONG)v[0];
            else journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
        } else if (strstr(ligne, "inv =")) {
            DWORD v[5];
            if (lire_nombres(ligne, v, 5) == 4 && g_nb_inv < MAX_INV && v[0] < 10) {
                g_inv[g_nb_inv].caseno = v[0];
                g_inv[g_nb_inv].ancien = v[1];
                g_inv[g_nb_inv].id = v[2];
                g_inv[g_nb_inv++].qte = v[3];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "depart =")) {
            DWORD v[3];
            if (lire_nombres(ligne, v, 3) == 2 && v[0] > 0 && v[0] < 0x85) {
                g_depart_id = v[0];
                g_depart_qte = v[1];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "malle =")) {
            DWORD v[5];
            if (lire_nombres(ligne, v, 5) == 4 && g_nb_malle < MAX_MALLE && v[0] < 256) {
                g_malle[g_nb_malle].caseno = v[0];
                g_malle[g_nb_malle].ancien = v[1];
                g_malle[g_nb_malle].id = v[2];
                g_malle[g_nb_malle++].qte = v[3];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "decalage =")) {
            DWORD v[4];
            if (lire_nombres(ligne, v, 4) == 3 && g_nb_decalages < MAX_DECALAGES) {
                g_decalages[g_nb_decalages].piece = v[0];
                g_decalages[g_nb_decalages].ancien = v[1];
                g_decalages[g_nb_decalages++].y = (float)v[2];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "examen =")) {
            DWORD v[5];
            int nv = lire_nombres(ligne, v, 5);
            if (nv >= 4 && g_nb_examens < MAX_EXAMENS) {
                g_examens[g_nb_examens].piece = v[0];
                g_examens[g_nb_examens].ancien = v[1];
                g_examens[g_nb_examens].id = v[2];
                g_examens[g_nb_examens].lieu = nv == 5 ? v[4] : 0;
                g_examens[g_nb_examens++].qte = v[3];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "mobile =")) {
            DWORD v[6];
            if (lire_nombres(ligne, v, 6) == 5 && g_nb < MAX_EMPLACEMENTS) {
                Emplacement *e = &g_seed[g_nb++];
                memset(e, 0, sizeof *e);
                e->piece = v[0];
                e->obj = v[1];
                e->ancien = v[2];
                e->id = v[3];
                e->qte = v[4];
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "piece =")) {
            DWORD v[13];
            int n = lire_nombres(ligne, v, 13);
            if ((n == 11 || n == 12) && g_nb < MAX_EMPLACEMENTS) {
                Emplacement *e = &g_seed[g_nb++];
                e->piece = v[0];
                memcpy(e->empreinte, &v[1], sizeof e->empreinte);
                e->id = v[9];
                e->qte = v[10];
                e->ancien = n == 12 ? v[11] : 0;
                e->obj = 0;
            } else {
                journal("Ligne de seed ignoree (format inattendu) : %.200s", ligne);
            }
        } else if (strstr(ligne, "graine =")) {
            DWORD v[1];
            if (lire_nombres(ligne, v, 1) == 1) g_graine = (long)v[0];
        } else if (strstr(ligne, "salle =")) {
            DWORD v[4];
            if (lire_nombres(ligne, v, 4) == 3 && g_nb_decors < MAX_DECORS) {
                g_decors[g_nb_decors].piece = v[0];
                g_decors[g_nb_decors].ancien = v[1];
                g_decors[g_nb_decors].nouveau = v[2];
                g_decors[g_nb_decors++].ok = 0;
            }
        } else if (strstr(ligne, "archipelago =")) {
            g_ap = strstr(ligne, "1") ? 1 : 0;
        } else if (strstr(ligne, "objets_visibles =")) {
            g_visible_seed = strstr(ligne, "true") ? 1 : 0;
        } else if (strstr(ligne, "armes_aleatoires =")) {
            g_armes = strstr(ligne, "true") ? 1 : (strstr(ligne, "false") ? 0 : -1);
        }
    }
    fclose(f);
    return 1;
}

/* ------------------------------------------------------ accès mémoire sûr */

static int lisible(const void *adr, SIZE_T taille, int ecriture)
{
    MEMORY_BASIC_INFORMATION mbi;
    DWORD ok = ecriture
        ? (PAGE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY)
        : (PAGE_READONLY | PAGE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_READ |
           PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY);
    if (!adr || !VirtualQuery(adr, &mbi, sizeof mbi)) return 0;
    if (mbi.State != MEM_COMMIT || !(mbi.Protect & ok) || (mbi.Protect & PAGE_GUARD)) return 0;
    return (ULONG_PTR)adr + taille <= (ULONG_PTR)mbi.BaseAddress + mbi.RegionSize;
}

static int piece_actuelle(DWORD *piece)
{
    DWORD p;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0)) return 0;
    p = *(DWORD *)ADR_PTR_PARTIE;
    if (!p || !lisible((void *)(p + OFF_ZONE), 8, 0)) return 0;
    *piece = (*(DWORD *)(p + OFF_ZONE)) * 256u + *(DWORD *)(p + OFF_PIECE);
    return 1;
}

/* NomPiece=1 (tests, 23/12/2026, idée de Jojo) : nom et numéro de la pièce affichés en haut à droite tant qu'on y est. */
#include "noms_pieces.h"
static int g_nom_piece;

/* Scène en cours du jeu (gestionnaire [0xD597D0], scènes en +0x382C : 0 = aBhd, toujours là, 1 = la scène en cours).
 * L'écran titre garde la pièce 106 en mémoire : seule la scène le distingue d'une vraie partie dans le hall. */
#define ADR_GEST_SCENES  (BASE_JEU + 0x9597D0u)
#define VT_GEST_SCENES   (BASE_JEU + 0x82D770u)
#define OFS_SCENE_COURS  0x3830u
static const struct { DWORD vtable; const char *nom; } g_scenes_hors_partie[] = {
    { BASE_JEU + 0x8216A0u, "aEnding" },  { BASE_JEU + 0x821798u, "aGallery" }, { BASE_JEU + 0x821928u, "aInit" },
    { BASE_JEU + 0x821978u, "aIntroduction" }, { BASE_JEU + 0x821A08u, "aLogo" }, { BASE_JEU + 0x821AB8u, "aRanking" },
    { BASE_JEU + 0x821B68u, "aStartup" }, { BASE_JEU + 0x821BE8u, "aTitle" },
};

/* 1 si le jeu est au titre, dans la galerie, le classement, la fin… */
static int hors_partie(void)
{
    static DWORD notee = 1;
    DWORD gest, scene, vtable = 0;
    const char *nom = NULL;
    size_t i;
    if (!lisible((void *)ADR_GEST_SCENES, 4, 0) || !(gest = *(DWORD *)ADR_GEST_SCENES) || !lisible((void *)gest, 4, 0) ||
        *(DWORD *)gest != VT_GEST_SCENES || !lisible((void *)(gest + OFS_SCENE_COURS), 4, 0)) return 0;
    scene = *(DWORD *)(gest + OFS_SCENE_COURS);
    if (scene && lisible((void *)scene, 4, 0)) vtable = *(DWORD *)scene;
    for (i = 0; i < sizeof g_scenes_hors_partie / sizeof *g_scenes_hors_partie; i++)
        if (g_scenes_hors_partie[i].vtable == vtable) nom = g_scenes_hors_partie[i].nom;
    if (vtable != notee) {
        notee = vtable;
        journal("Scene du jeu : %s (%08lX).", nom ? nom : vtable == BASE_JEU + 0x821854u ? "aGame" : vtable ? "?" : "aucune",
                (unsigned long)vtable);
    }
    return nom != NULL;
}

static const char *nom_de_piece(DWORD piece)
{
    size_t i;
    for (i = 0; i < sizeof g_noms_pieces / sizeof *g_noms_pieces; i++)
        if (g_noms_pieces[i].piece == piece) return g_noms_pieces[i].nom;
    return NULL;
}

static void afficher_nom_piece(void)
{
    static DWORD vue;
    DWORD piece = 0;
    char numero[16];
    const char *nom;
    if ((g_interface && !g_reglages[R_PIECE]) || hors_partie() || !piece_actuelle(&piece)) piece = 0;   /* 0 : menu, chargement, coupé */
    if (piece == vue) return;
    vue = piece;
    if (!piece) { messages_piece(NULL, NULL); return; }
    nom = nom_de_piece(piece);
    _snprintf(numero, sizeof numero, nom ? "  (%lX)" : "(%lX)", (unsigned long)piece);
    numero[sizeof numero - 1] = 0;
    messages_piece(nom, g_nom_piece || !nom ? numero : NULL);      /* le numéro : NomPiece=1 seulement */
    if (g_nom_piece) journal("NomPiece : %s %s", nom ? nom : "piece sans nom", numero);
}

/* ------------------------------------------------- état du randomizer dans la sauvegarde (09/12/2026)
 *
 * La sauvegarde (biodata.bin, Blowfish ECB, clé trouvée dans bhd.exe) contient les 0x5088 premiers octets de la
 * structure de partie, au même endroit. De 0x885 à 0x5088 : toujours des zéros (7 emplacements de Jojo, dont des
 * parties finies, et 5 copies de la mémoire). Test « TestMarque » : un repère écrit en [partie+0x5000] revient bien
 * après sauvegarde, fermeture du jeu et chargement ; le retour à l'écran titre l'efface. On y range donc l'état du
 * randomizer pour CETTE partie. Il n'est créé qu'au premier besoin (jamais sur l'écran titre) ; une sauvegarde
 * d'une autre seed (graine différente) repart de zéro ; si la zone contient autre chose, on n'y touche pas. */
#define OFS_ETAT 0x5000u
#define ETAT_MAGIE 0x5A444E52u          /* "RNDZ" */
#define ETAT_CHIEN_PRIS 0x1u            /* objet du chien du balcon ramassé */
#define ETAT_SECOURS_DONNE 0x2u         /* secours du chien déjà mis dans la malle */
#define ETAT_CLE_MALLE_VUE 0x8u         /* clé du placard du jeu : retirée de la malle, ou plus à chercher (0x4 : voir ETAT_MALLE_COUPEE) */
typedef struct {
    DWORD magie, version, graine, drapeaux;
    DWORD ap_recus;                     /* Archipelago (à venir) : nombre d'objets reçus déjà donnés */
    DWORD reserve[3];
} EtatPartie;

static EtatPartie *etat_partie(int creer)
{
    static int prevenu;
    DWORD partie;
    EtatPartie *e;
    const DWORD *m;
    int i;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return NULL;
    e = (EtatPartie *)(partie + OFS_ETAT);
    if (!lisible(e, sizeof *e, 1)) return NULL;
    if (e->magie == ETAT_MAGIE && e->graine == (DWORD)g_graine) return e;
    if (!creer) return NULL;
    if (e->magie != ETAT_MAGIE) {           /* la zone doit être vide : sinon, le jeu s'en sert, on n'y touche pas */
        m = (const DWORD *)e;
        for (i = 0; i < (int)(sizeof *e / 4); i++)
            if (m[i]) {
                if (!prevenu) {
                    prevenu = 1;
                    journal("Etat de la partie : zone [partie+%X] non vide (%08lX), rien n'y est ecrit.",
                            OFS_ETAT, (unsigned long)m[i]);
                }
                return NULL;
            }
    }
    memset(e, 0, sizeof *e);
    e->version = 1;
    e->graine = (DWORD)g_graine;
    e->magie = ETAT_MAGIE;
    journal("Etat de la partie cree (seed %ld) : enregistre avec la sauvegarde.", g_graine);
    return e;
}

static int etat_a(DWORD drapeau)
{
    EtatPartie *e = etat_partie(0);
    return e && (e->drapeaux & drapeau);
}

static void etat_noter(DWORD drapeau)
{
    EtatPartie *e = etat_partie(1);
    if (e) e->drapeaux |= drapeau;
}

/* ------------------------------------------------- difficulté de la partie (v0.9.7)
 *
 * Les objets ne sont pas les mêmes selon la difficulté : une seed n'est appliquée que si la partie est dans la
 * difficulté de ses relevés. [partie]+0x24 (relevé le 22/11/2026, nouvelle partie et « Une fois de plus ») :
 * 0 Facile (« II. Gamer »), 1 Normal (« I. Old school », et l'écran titre), 2 Expert (et le mode Survie),
 * 3 Débutant (« III. Casual »). [partie]+0x20 : 0 partie normale, 1 Survie, 2 Invisible. */
#define OFF_DIFFICULTE 0x24u
static const char *const g_noms_difficulte[4] = { "Facile", "Normal", "Expert", "Debutant" };

static LONG difficulte_jeu(void)
{
    DWORD p;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0)) return -1;
    p = *(DWORD *)ADR_PTR_PARTIE;
    if (!p || !lisible((void *)(p + OFF_DIFFICULTE), 4, 0)) return -1;
    return (LONG)*(DWORD *)(p + OFF_DIFFICULTE);
}

static LONG perso_jeu(void)                    /* [partie]+0x5110 : 0 Chris, 1 Jill ; -1 si illisible */
{
    DWORD p;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0)) return -1;
    p = *(DWORD *)ADR_PTR_PARTIE;
    if (!p || !lisible((void *)(p + 0x5110), 4, 0)) return -1;
    return (LONG)*(DWORD *)(p + 0x5110);
}

/* 1 si la seed peut s'appliquer à la partie en cours (même difficulté et même personnage, ou seed sans ces
 * renseignements). */
static int bonne_difficulte(void)
{
    return (g_difficulte < 0 || difficulte_jeu() == g_difficulte) && (g_perso < 0 || perso_jeu() == g_perso);
}

/* Personnage, difficulté, pièce et temps de jeu sur le profil Discord du joueur, quand une seed est chargée (Discord=0
 * pour couper ; actif par défaut). DiscordSeed=1 : numéro de la
 * seed en plus (caché par défaut : avec lui et les mêmes réglages, on peut refaire la seed et voir où est tout). Jamais
 * d'adresse ni de mot de passe de serveur Archipelago. Textes dans la langue de l'application :
 * randomizer_discord_textes.txt (« clé<TAB>texte », UTF-8) ; à défaut, en anglais. */
static int g_discord, g_discord_seed;
enum { TD_MENU, TD_D0, TD_D1, TD_D2, TD_D3, TD_ENNEMIS, TD_BOUTON, NB_TD };
static char g_textes_discord[NB_TD][64] = { "In the menus", "Easy", "Normal", "Hard", "Very Easy", "Random enemies",
                                            "Download" };

static void demarrer_discord(void)
{
    static const char *const cles[NB_TD] = { "menu", "d0", "d1", "d2", "d3", "ennemis", "bouton" };
    char chemin[MAX_PATH], ligne[256], *tab;
    FILE *f;
    int i;
    _snprintf(chemin, MAX_PATH, "%srandomizer_discord_textes.txt", g_dossier);
    if ((f = fopen(chemin, "rb")) != NULL) {
        while (fgets(ligne, sizeof ligne, f)) {
            ligne[strcspn(ligne, "\r\n")] = 0;
            if (!(tab = strchr(ligne, '\t')) || !tab[1] || strlen(tab + 1) >= sizeof g_textes_discord[0]) continue;
            *tab = 0;
            for (i = 0; i < NB_TD; i++) if (!strcmp(ligne, cles[i])) strcpy(g_textes_discord[i], tab + 1);
        }
        fclose(f);
    }
    discord_demarrer(g_dossier, journal, g_textes_discord[TD_BOUTON]);
}

static void discord_tour(void)
{
    char l1[256], l2[128];
    const char *nom, *difficulte;
    DWORD piece = 0, partie, mode = 0;
    LONG d;
    if (hors_partie()) { discord_activite(g_textes_discord[TD_MENU], ""); return; }
    if (!piece_actuelle(&piece) || !piece) return;                     /* chargement : on garde la pièce d'avant */
    partie = *(DWORD *)ADR_PTR_PARTIE;
    if (lisible((void *)(partie + 0x20), 4, 0)) mode = *(DWORD *)(partie + 0x20);
    d = difficulte_jeu();
    difficulte = mode == 1 ? "Real Survival" : mode == 2 ? "Invisible Enemy" : d >= 0 && d <= 3 ? g_textes_discord[TD_D0 + d] : "?";
    _snprintf(l1, sizeof l1 - 1, "%s - %s", perso_jeu() == 1 ? "Jill" : "Chris", difficulte);
    l1[sizeof l1 - 1] = 0;
    if (g_graine >= 0 && !g_coupe && bonne_difficulte()) {
        size_t n = strlen(l1);
        if (g_ap) _snprintf(l1 + n, sizeof l1 - 1 - n, " \xC2\xB7 Archipelago");
        else if (g_discord_seed) _snprintf(l1 + n, sizeof l1 - 1 - n, " \xC2\xB7 Seed %ld", g_graine);
        n = strlen(l1);
        if (g_nb_ennemis_seed) _snprintf(l1 + n, sizeof l1 - 1 - n, " \xC2\xB7 %s", g_textes_discord[TD_ENNEMIS]);
    }
    nom = nom_de_piece(piece);
    _snprintf(l2, sizeof l2 - 1, nom ? "%s (%lX)" : "%s(%lX)", nom ? nom : "", (unsigned long)piece);
    l2[sizeof l2 - 1] = 0;
    discord_activite(l1, l2);
}

/* Une ligne dans le journal à chaque changement de difficulté, pour que le joueur sache pourquoi rien ne bouge. */
static void noter_difficulte(void)
{
    /* Une ligne à chaque changement de difficulté ou de personnage (hors écran titre, qui compte comme Normal avec
     * Chris). « la seed s'applique » seulement si la difficulté ET le personnage sont ceux de la seed (06/12/2026 :
     * la ligne le disait aussi quand le personnage différait). */
    static LONG derniere = -2, perso_note = -2;
    LONG d = difficulte_jeu(), pj = perso_jeu();
    int perso_ok = g_perso < 0 || pj < 0 || pj == g_perso;
    if (d < 0 || (d == derniere && (g_perso < 0 || pj == perso_note))) return;
    if (g_difficulte < 0 && g_perso < 0) return;
    derniere = d;
    perso_note = pj;
    if (g_difficulte >= 0 && d != g_difficulte)
        journal("Difficulte du jeu : %s (%ld), la seed est faite pour %s (%ld) : rien n'est melange tant que la "
                "difficulte differe (l'ecran titre compte comme Normal).", d <= 3 ? g_noms_difficulte[d] : "?", d,
                g_noms_difficulte[g_difficulte], g_difficulte);
    else if (!perso_ok)
        journal("Difficulte du jeu : %s (%ld), celle de la seed, mais personnage %s alors que la seed est faite pour "
                "%s : rien n'est melange avec ce personnage.", d <= 3 ? g_noms_difficulte[d] : "?", d,
                pj == 1 ? "Jill" : "Chris", g_perso == 1 ? "Jill" : "Chris");
    else if (g_perso < 0)                       /* seed d'avant la v0.9.8.5 : pas de personnage */
        journal("Difficulte du jeu : %s (%ld), celle de la seed : la seed s'applique.",
                d <= 3 ? g_noms_difficulte[d] : "?", d);
    else
        journal("Difficulte du jeu : %s (%ld), personnage %s : ceux de la seed, la seed s'applique.",
                d <= 3 ? g_noms_difficulte[d] : "?", d, pj == 1 ? "Jill" : "Chris");
}

/* ------------------------------------------------- traitement du ramassage */

static DWORD g_id_modele[MAX_EMPLACEMENTS];    /* défini plus bas (objets visibles) */
/* Objets Archipelago dont le « Prendre ? » est ouvert : événement et emplacement. Événement de ramassage : l'octet
 * +0x0C (bit 0) = objet encore là ; il passe à 0 quand l'objet est vraiment pris (relevé TestEvtAP, 09/12/2026). */
#define MAX_PRISES 8
static volatile DWORD g_prise_evt[MAX_PRISES];
static int g_prise_emp[MAX_PRISES];
static volatile LONG g_prise_passee[MAX_PRISES];   /* 1 : un autre « Prendre ? » s'est ouvert depuis */
static volatile DWORD g_prise_fermee[MAX_PRISES];  /* quand l'écran a été vu fermé (0 : encore ouvert) */
static int g_prise_logo[MAX_PRISES];       /* 1 : objet d'un autre joueur (logo) ; 0 : objet de ce jeu */

/* Ramassage des objets Archipelago (10/12/2026, relevés TestRamassage de Jojo) : trois points d'arrêt.
 * - bhd.exe+3A066D (ret 4 de la fonction des textes, bhd.exe+3A0650 : liste de textes + numéro -> texte) : pendant le
 *   « Prendre ? » d'un objet Archipelago, le nom (« Elle n'a pas été utilisée. » ou « Objet Archipelago ») devient
 *   celui de l'objet de l'autre joueur (randomizer_ap_noms_lieux.txt, écrit par le client) ; posé seulement pendant
 *   ce « Prendre ? » (fonction très appelée).
 * - bhd.exe+1513CF (appel de bhd.exe+149520 : reste-t-il de la place ?) : toujours oui pour un objet Archipelago.
 * - bhd.exe+1515A4 (début de la prise, après les sauvegardes de registres) : un objet Archipelago n'est pas ajouté à
 *   l'inventaire (plus d'icône de munitions de lance-grenades, plus besoin de case libre) : saut à bhd.exe+151683. */
#define ADR_NOM_RET     (BASE_JEU + 0x3A066Du)
#define ADR_PLACE       (BASE_JEU + 0x1513CFu)
#define ADR_PLACE_FN    (BASE_JEU + 0x149520u)
#define ADR_PRISE_AP    (BASE_JEU + 0x1515A4u)
#define ADR_PRISE_FN    (BASE_JEU + 0x149290u)
#define ADR_PRISE_FIN   (BASE_JEU + 0x151683u)
static const BYTE g_nom_ret_attendu[3] = { 0xC2, 0x04, 0x00 };
static const BYTE g_place_attendu[5] = { 0xE8, 0x4C, 0x81, 0xFF, 0xFF };
static const BYTE g_prise_ap_attendu[5] = { 0xE8, 0xE7, 0x7C, 0xFF, 0xFF };
static volatile LONG g_nom_ret_pose, g_place_pose, g_prise_ap_pose, g_prise_ap_vue;
static int poser_int3(DWORD adr, const BYTE *attendu, DWORD taille, volatile LONG *pose, int poser, const char *nom);
#define NB_LANGUES_NOM 12
static char g_nom_ancien[NB_LANGUES_NOM][64], g_nom_defaut[NB_LANGUES_NOM][96], g_nom_courant[NB_LANGUES_NOM][128];
static int g_nb_langues_nom = -1;

static int hex_vers_texte(const char *h, char *sortie, int taille)
{
    int n = 0;
    while (h[0] && h[1] && h[0] != ' ' && h[0] != '\t' && h[0] != '\r' && h[0] != '\n' && n < taille - 1) {
        unsigned v;
        if (sscanf(h, "%2x", &v) != 1) break;
        sortie[n++] = (char)v;
        h += 2;
    }
    sortie[n] = 0;
    return n;
}

static void charger_noms_defaut(void)
{
    char chemin[MAX_PATH], ligne[512];
    FILE *f;
    if (g_nb_langues_nom >= 0) return;
    g_nb_langues_nom = 0;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_noms.txt", g_dossier);
    if (!(f = fopen(chemin, "rb"))) return;
    while (g_nb_langues_nom < NB_LANGUES_NOM && fgets(ligne, sizeof ligne, f)) {
        char *tab = strchr(ligne, '\t');
        if (!tab) continue;
        if (hex_vers_texte(ligne, g_nom_ancien[g_nb_langues_nom], 64) > 0 &&
            hex_vers_texte(tab + 1, g_nom_defaut[g_nb_langues_nom], 96) > 0) g_nb_langues_nom++;
    }
    fclose(f);
}

/* « Prendre ? » d'un objet Archipelago : nom de l'objet de ce lieu (sinon « Objet Archipelago ») + point d'arrêt. */
static void ap_preparer_nom(DWORD piece, DWORD empreinte0, DWORD ancien, DWORD empreinte3)
{
    char chemin[MAX_PATH], ligne[2048];
    FILE *f;
    int j;
    charger_noms_defaut();
    for (j = 0; j < NB_LANGUES_NOM; j++) g_nom_courant[j][0] = 0;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_noms_lieux.txt", g_dossier);
    if ((f = fopen(chemin, "rb")) != NULL) {
        while (fgets(ligne, sizeof ligne, f)) {
            unsigned long p, e, a, e3 = 0;
            char *c;
            if (sscanf(ligne, "%lx %lx", &p, &e) != 2 || p != piece || e != empreinte0) continue;
            /* « piece empreinte0/ancien » (12/12/2026) : zone partagée (symboles de la tombe de droite, 312) */
            c = strchr(ligne, '/');
            if (c && c < strchr(strchr(ligne, ' ') + 1, ' ') && sscanf(c + 1, "%lu/%lx", &a, &e3) >= 1 &&
                ((ancien && a != ancien) || (e3 && empreinte3 && e3 != empreinte3))) continue;      /* « /empreinte3 » : herbes en rang */
            c = strchr(ligne, ' ');
            c = c ? strchr(c + 1, ' ') : NULL;
            for (j = 0; c && j < NB_LANGUES_NOM; j++) {
                c++;
                if (*c != '-') hex_vers_texte(c, g_nom_courant[j], 128);
                c = strchr(c, ' ');
            }
            break;
        }
        fclose(f);
    }
    poser_int3(ADR_NOM_RET, g_nom_ret_attendu, sizeof g_nom_ret_attendu, &g_nom_ret_pose, 1, "bhd.exe+3A066D");
}

static void ap_finir_nom(void)
{
    poser_int3(ADR_NOM_RET, g_nom_ret_attendu, sizeof g_nom_ret_attendu, &g_nom_ret_pose, 0, "");
}

/* Texte renvoyé par la fonction des textes : remplacé si c'est le nom de l'objet emprunté (ou déjà redirigé). */
static DWORD ap_filtrer_nom(DWORD texte)
{
    int j;
    if (!texte || !lisible((void *)texte, 2, 0)) return texte;
    for (j = 0; j < g_nb_langues_nom; j++) {
        const char *t = (const char *)texte;
        if ((t[0] == g_nom_ancien[j][0] && lstrcmpA(t, g_nom_ancien[j]) == 0) ||
            (t[0] == g_nom_defaut[j][0] && lstrcmpA(t, g_nom_defaut[j]) == 0))
            return (DWORD)(g_nom_courant[j][0] ? g_nom_courant[j] : g_nom_defaut[j]);
    }
    return texte;
}
static int ecran_objet_ap(DWORD ecran);

/* Jojo (10/12/2026) : un objet de ce jeu refusé au « Prendre ? » était quand même signalé (« Tu as trouvé … ») :
 * tous les lieux attendent maintenant la vraie prise. */
static void ap_attendre_prise(DWORD evt, int i, int logo)
{
    int k, libre = -1;
    for (k = 0; k < MAX_PRISES; k++) {
        if (g_prise_evt[k] == evt) return;
        if (!g_prise_evt[k] && libre < 0) libre = k;
    }
    if (libre < 0) libre = 0;
    for (k = 0; k < MAX_PRISES; k++) g_prise_passee[k] = k != libre;
    g_prise_fermee[libre] = 0;
    if (logo) InterlockedExchange(&g_prise_ap_vue, 0);   /* pas de reste d'une prise d'avant (scène…) */
    g_prise_emp[libre] = i;
    g_prise_logo[libre] = logo;
    g_prise_evt[libre] = evt;
}

/* TestArsenal=1 (relevé, 09/12/2026) : où le jeu range l'« Arsenal tactique » (objets de défense) ? À chaque
 * « Prendre ? », copie de la partie (randomizer_partie_avant.bin), puis 20 s plus tard (randomizer_partie_apres.bin) :
 * on compare hors du jeu avant / après le ramassage d'une vraie grenade. */
static int g_test_arsenal;
static volatile LONG g_arsenal_etape;
static DWORD g_arsenal_depuis;
static BYTE *g_arsenal_copie, *g_arsenal_copie_joueur;
#define TAILLE_JOUEUR 0x8000u
static DWORD adresse_joueur(void);
static void ecrire_fichier(const char *nom, const void *donnees, DWORD taille)
{
    char chemin[MAX_PATH];
    HANDLE h;
    DWORD ecrit;
    _snprintf(chemin, MAX_PATH, "%s%s", g_dossier, nom);
    h = CreateFileA(chemin, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (h == INVALID_HANDLE_VALUE) return;
    WriteFile(h, donnees, taille, &ecrit, NULL);
    CloseHandle(h);
}

/* Événement -> emplacement de la seed, noté à son placement (12/12/2026) : dans une zone partagée (symboles de la
 * tombe de droite, 312) deux emplacements peuvent recevoir le même objet ; au ramassage, l'id ne suffit plus. */
#define MAX_EVT_EMP 64
static volatile DWORD g_evt_adr[MAX_EVT_EMP];
static volatile LONG g_evt_idx[MAX_EVT_EMP], g_evt_n;
static void noter_evt_emp(DWORD evt, int idx)
{
    LONG k;
    for (k = 0; k < MAX_EVT_EMP; k++) if (g_evt_adr[k] == evt) { g_evt_idx[k] = idx; return; }
    k = InterlockedIncrement(&g_evt_n) % MAX_EVT_EMP;
    g_evt_idx[k] = idx;
    g_evt_adr[k] = evt;
}
/* emplacement noté pour cet événement, s'il correspond toujours (pièce + zone), sinon -1 */
static int evt_emp(DWORD evt, DWORD piece, const DWORD *valeurs, DWORD obj)
{
    int k;
    for (k = 0; k < MAX_EVT_EMP; k++)
        if (g_evt_adr[k] == evt) {
            LONG i = g_evt_idx[k];
            return (i >= 0 && i < g_nb && correspond(&g_seed[i], piece, valeurs, obj)) ? (int)i : -1;
        }
    return -1;
}

static void traiter_objet(DWORD structure)
{
    if (g_test_arsenal && g_arsenal_etape == 0) InterlockedExchange(&g_arsenal_etape, 1);
    DWORD piece, valeurs[8], maintenant = GetTickCount();
    int i, n, premier, zone_vue = 0;

    /* garde-fou repris du script Lua : plus de 30 déclenchements en 2 s = quelque chose cloche */
    if (maintenant - g_fenetre_debut > 2000) { g_fenetre_debut = maintenant; g_fenetre_compte = 0; }
    if (++g_fenetre_compte > 30) {
        if (!g_coupe) {
            InterlockedExchange(&g_coupe, 1);
            journal("GARDE-FOU : trop de declenchements, randomizer coupe. Recharge ta sauvegarde.");
        }
        return;
    }

    if (!piece_actuelle(&piece)) return;
    if (!lisible((void *)(structure + 0x10), 0x28, 0)) return;
    memcpy(valeurs, (void *)(structure + 0x10), sizeof valeurs);

    /* objet de la salle de la Plante 42 ramassé (elle est donc morte) sans l'objet du chien : secours */
    if (g_secours_id && piece == g_secours_piece && !etat_a(ETAT_CHIEN_PRIS) && !etat_a(ETAT_SECOURS_DONNE))
        InterlockedExchange(&g_secours_a_donner, 1);

    /* emplacement noté au placement de cet événement : essayé en premier */
    premier = evt_emp(structure, piece, valeurs, *(DWORD *)(structure + 0x30) >> 16);
    for (n = (premier >= 0 ? -1 : 0); n < g_nb; n++) {
        const Emplacement *e;
        i = n < 0 ? premier : n;
        if (n >= 0 && n == premier) continue;
        e = &g_seed[i];
        if (correspond(e, piece, valeurs, *(DWORD *)(structure + 0x30) >> 16)) {
            if (e->ancien && lisible((void *)(structure + 0x34), 4, 0)) {
                /* objet d'origine, ou déjà remplacé à son apparition (id de la seed ou du modèle emprunté) ; un objet
                 * posé là par le joueur (fausse clé…) n'est pas touché. Zone partagée (symboles de la tombe de droite,
                 * 312, 12/12/2026) : l'emplacement suivant de la même zone peut être le bon */
                DWORD actuel = *(DWORD *)(structure + 0x34) >> 16;
                if (actuel != e->ancien && actuel != e->id && actuel != g_id_modele[i]) { zone_vue = 1; continue; }
            }
            if (e->obj && e->piece == PIECE_CHIEN && !etat_a(ETAT_CHIEN_PRIS)) {
                etat_noter(ETAT_CHIEN_PRIS);
                journal("Objet du chien du balcon ramasse : note dans l'etat de la partie.");
            }
            if (g_ap) {
                /* lieu envoyé seulement si l'objet est vraiment pris (voir ap_suivre_prises), pas à l'ouverture du
                 * « Prendre ? » (annuler l'envoyait quand même : logo, Jojo 09/12/2026 ; objets de ce jeu, 10/12) */
                ap_attendre_prise(structure, i, !e->id && g_id_modele[i]);
                if (!e->id && g_id_modele[i]) ap_preparer_nom(e->piece, e->empreinte[0], e->ancien, e->empreinte[3]);   /* vrai nom */
            }
            /* objet Archipelago : l'événement garde la classe du logo pendant le « Prendre ? » (le jeu en tire
             * l'aperçu, i200v, et le nom) ; s'il est pris, la DLL retire l'objet de l'inventaire (ap_suivre_prises) */
            if (g_ap && !e->id && g_id_modele[i]) return;
            if (lisible((void *)(structure + 0x34), 4, 1)) {
                *(volatile DWORD *)(structure + 0x34) = (e->id << 16) | (e->qte & 0xFFFF);
                {   /* toujours noté (22/12/2026) : la limite commune de 500 cachait les ramassages d'une longue partie */
                    journal("Piece %X : objet remplace par id %lu (quantite %lu)",
                            piece, (unsigned long)e->id, (unsigned long)e->qte);
                }
            }
            return;
        }
    }

    if (!zone_vue) {
        DWORD courant = lisible((void *)(structure + 0x34), 4, 0) ? *(DWORD *)(structure + 0x34) : 0;
        journal("Non repertorie\tpiece=%X\tid=%lu\tqte=%lu\tvaleurs=%X:%08X,%08X,%08X,%08X,%08X,%08X,%08X,%08X",
                piece, (unsigned long)(courant >> 16), (unsigned long)(courant & 0xFFFF), piece,
                valeurs[0], valeurs[1], valeurs[2], valeurs[3],
                valeurs[4], valeurs[5], valeurs[6], valeurs[7]);
    }
}

/* ----------------------------------------- objets visibles (Visible=1 dans randomizer.ini)
 *
 * Trouvé le 17/11/2026 dans le code du jeu : chaque pièce place ses objets en appelant
 * bhd.exe+819E0 (« SpawnItem ») avec, sur la pile : +4 = id, +8 = position, +0C = angle, +10 = quantité,
 * +18 = numéro de l'événement de la pièce (room\aev). Cette fonction crée le modèle 3D posé par terre à partir
 * de l'id (bhd.exe+E77F0), puis écrit id et quantité dans l'événement (bhd.exe+802E0). En remplaçant l'id et
 * la quantité À L'ENTRÉE de la fonction, le jeu crée lui-même le bon modèle et le bon objet à ramasser.
 * L'emplacement est reconnu comme au ramassage : pièce + zone de ramassage de l'événement (+0x10..+0x2C). */
#ifndef ADR_SPAWN
#define ADR_SPAWN       (BASE_JEU + 0x819E0u)
#endif
/* Deuxième fonction de placement, pour les objets « spéciaux » (ex. le fusil accroché au mur du salon, 116 :
 * test du 18/11/2026, le modèle et l'aperçu restaient ceux du fusil). Mêmes arguments que SpawnItem
 * (+4 id, +10 quantité, +18 n° d'événement) ; modèle créé avec le type 0x13. Appelée par 3 endroits du jeu. */
#ifndef ADR_SPAWN2
#define ADR_SPAWN2      (BASE_JEU + 0x81830u)
#endif
/* Troisième fonction : crée seulement un MODÈLE décoratif à partir d'un id (+4 sur la pile), sans objet à
 * ramasser. Appelée par 77 endroits, dont le fusil accroché au mur du salon (116) : le ramassage donnait bien
 * le nouvel objet, mais le mur montrait le fusil et l'aperçu restait noir (aucun modèle du nouvel objet). */
#ifndef ADR_DECOR
#define ADR_DECOR       (BASE_JEU + 0x81F10u)
#endif
#ifndef ADR_SCENE
#define ADR_SCENE       (BASE_JEU + 0x8F2FC8u)   /* objet « scène » ; +0x3A0 = liste des événements */
#endif
static int g_visible;

/* id = objet que le jeu place : dans une zone partagée (symboles de la tombe de droite, 312), l'emplacement dont c'est
 * l'objet d'origine ; sinon le premier de la zone (le contrôle de l'objet d'origine se fait ensuite) */
static const Emplacement *chercher_emplacement(DWORD piece, const DWORD *valeurs, DWORD obj, DWORD id)
{
    const Emplacement *premier = NULL;
    int i;
    for (i = 0; i < g_nb; i++)
        if (correspond(&g_seed[i], piece, valeurs, obj)) {
            if (!g_seed[i].ancien || g_seed[i].ancien == id) return &g_seed[i];
            if (!premier) premier = &g_seed[i];
        }
    return premier;
}

/* Le modèle 3D d'un objet posé (arc\model\item\iNNNp.arc, NNN = id sur 3 chiffres) n'est chargé que s'il
 * figure dans la liste de ressources de la pièce. Ces listes sont dans une table modifiable du jeu : une
 * table par zone (1 à 5), une entrée par pièce, qui pointe vers une liste de noms terminée par 0
 * (ex. pièce 105 : pl02, wep03, em15, i015p, i069p, i068p…). Sans le modèle, le jeu plante en cherchant
 * nativePC\model\item\iNNN\iNNNp.mod (test du 17/11/2026). Au lancement, on ajoute donc à chaque pièce les
 * modèles des objets que la seed y place ; un objet sans fichier de modèle n'est pas remplacé par terre
 * (seulement au ramassage, comme avant). */
static const struct { DWORD table, dernier; } g_tables_pieces[5] = {
    { BASE_JEU + 0x8B7718u, 0x1C }, { BASE_JEU + 0x8B7A00u, 0x1C }, { BASE_JEU + 0x8B7C90u, 0x1A },
    { BASE_JEU + 0x8B7E48u, 0x12 }, { BASE_JEU + 0x8B8090u, 0x15 } };
static char g_noms_modeles[MAX_EMPLACEMENTS][8];
static BYTE g_modele_ok[MAX_EMPLACEMENTS];
/* Objets sans modèle au sol (les couteaux : seulement l'aperçu i001v / i002v / i066v) : on affiche par terre le
 * modèle d'un objet qui leur ressemble (le poignard, 112 ; idée du joueur, 21/11/2026). L'objet reçu au ramassage
 * reste le bon (bhd.exe+1512ED). 0 = pas de substitution. */
static DWORD g_id_modele[MAX_EMPLACEMENTS];
static float g_positions_perso[MAX_EMPLACEMENTS][3];   /* positions remontées (modèles faits maison) */

static int modele_existe(DWORD id, char *nom, int taille);

/* Modèles au sol faits maison (25/11/2026, idée du joueur) : le jeu ne crée un objet posé que pour les ids qui ont
 * une classe (bhd.exe+E77F0) et chaque classe a son chemin de modèle écrit en dur (ex. « model\\item\\i112\\i112p »,
 * utilisé aussi par le couteau 66). Couteaux, Samurai Edge infini et lance-roquettes infini n'ont pas de classe. On
 * emprunte donc la classe d'une arme de Jill que Chris ne voit jamais, on réécrit en mémoire son chemin de modèle vers
 * une archive installée par l'application (modèle tenu en main, arc\\wep, refait en arc\\model\\item\\iNNNp.arc,
 * version 7), et on fait apparaître l'objet sous l'id de cette classe (l'objet reçu au ramassage reste le bon). */
typedef struct { DWORD classe, rva; const char *ancien, *nouveau, *arc; float y; volatile LONG actif; } ModelePerso;
#define NB_MODELES_PERSO 5
static ModelePerso g_modeles_perso[NB_MODELES_PERSO] = {
    { 19, 0x853258u, "model\\item\\i019\\i019p", "model\\item\\i001\\i001p", "i001p", 2.0f, 0 },  /* couteau : origine à la poignée, remonté */
    { 20, 0x853324u, "model\\item\\i020\\i020p", "model\\item\\i005\\i005p", "i005p", 0.0f, 0 },  /* Samurai Edge */
    {  7, 0x852B44u, "model\\item\\i007\\i007p", "model\\item\\i014\\i014p", "i014p", 0.0f, 0 },  /* lance-roquettes */
    /* Objet Archipelago (09/12/2026) : objets des autres joueurs (id 0 dans la seed) ; pièce au logo d'Archipelago
     * (arc\\model\\item\\i200p.arc, fabriquée par l'application depuis le médaillon de l'aigle) sous la classe de
     * l'objet 89 (« Elle n'a pas été utilisée. », reste inutilisé du jeu, avec modèle et aperçu). Seed Archipelago de
     * Chris seulement. Essais : 121 (batterie de Jill) -> tuto des objets de défense ; 80 (bouteille vide) -> Rebecca
     * prépare le V-JOLT avec Chris : de vraies bouteilles auraient pris le logo (Jojo et Nefer, 09/12/2026).
     * Puis 121 (batterie au lithium) : objet de défense pour Jill -> tuto des objets de défense à la prise.
     * D'abord la classe 89 (objet jamais utilisé par le jeu) : logo affiché mais impossible à ramasser (Jojo, 09/12). */
    { 89, 0x8557B4u, "model\\item\\i089\\i089p", "model\\item\\i200\\i200p", "i200p", 0.0f, 0 },
    /* Clé de la salle des costumes (25/12/2026) : jamais par terre dans le jeu ; i062p fabriqué par l'application depuis
     * l'aperçu i062v (idée de Jojo). Classe de la clé de la salle 001 (49), échangée au placement de CETTE clé seulement :
     * la vraie 49 (et la 30 et la 50, qui lui ressemblent) garde son modèle. */
    { 49, 0x854230u, "model\\item\\i049\\i049p", "model\\item\\i062\\i062p", "i062p", 0.0f, 0 },
};

/* Objet Archipelago (logo) dont le « Prendre ? » est ouvert : l'événement de l'écran (classe empruntée). */
static int ecran_objet_ap(DWORD ecran)
{
    if (!g_ap || !g_modeles_perso[3].actif || !lisible((void *)(ecran + 0x6244), 4, 0)) return 0;
    return *(DWORD *)(ecran + 0x6244) == g_modeles_perso[3].classe;
}

static int modele_perso(DWORD id)            /* index dans g_modeles_perso, ou -1 */
{
    int k = (id == 1 || id == 2 || id == 66) ? 0 : id == 5 ? 1 : id == 14 ? 2 : (id == 0 && g_ap) ? 3 : id == 62 ? 4 : -1;
    return (k >= 0 && g_modeles_perso[k].actif) ? k : -1;
}

/* Au lancement (Chris seulement : ces classes servent aux armes de Jill ; seed Jill = « perso = 1 », rien n'est
 * emprunté) : réécrit le chemin de modèle des classes empruntées si l'archive est installée et que le texte d'origine
 * est bien là. */
static void preparer_modeles_perso(void)
{
    int k;
    if (g_perso == 1) {
        /* Seed Jill (04/12/2026) : les classes 19, 20, 7 sont ses armes. Couteaux : son couteau (le Black Tiger,
         * arc\\wep\\wep11.arc -> i001j.arc, fabriqué par l'application) sous la classe de la grenade aveuglante
         * (113, objet de Chris que Jill ne voit jamais). Samurai Edge infini (Jojo, 06/12/2026 : même arme que pour
         * Chris) : même modèle i005p, sous la classe du lance-flammes (12, Chris seulement). Pas la vieille clé (44) :
         * le jeu ne place jamais d'objet 44 avec Jill (bhd.exe+81A44). Lance-roquettes infini : même modèle i014p, sous
         * la classe de l'objet 89 (« Elle n'a pas été utilisée », jamais utilisé par le jeu) ; le substitut 14 -> 10
         * (lance-roquettes de fin) n'apparaissait pas (test de Jojo, 06/12/2026, seed 5314, chambre 209). */
        g_modeles_perso[0].classe = 113;
        g_modeles_perso[0].rva = 0x856938u;
        g_modeles_perso[0].ancien = "model\\item\\i113\\i113p";
        g_modeles_perso[0].nouveau = "model\\item\\i001\\i001j";
        g_modeles_perso[0].arc = "i001j";
        g_modeles_perso[1].classe = 12;
        g_modeles_perso[1].rva = 0x852DA8u;
        g_modeles_perso[1].ancien = "model\\item\\i012\\i012p";
        g_modeles_perso[2].classe = 89;
        g_modeles_perso[2].rva = 0x8557B4u;
        g_modeles_perso[2].ancien = "model\\item\\i089\\i089p";
    }
    for (k = 0; k < NB_MODELES_PERSO; k++) {
        ModelePerso *m = &g_modeles_perso[k];
        char chemin[MAX_PATH];
        if (k == 3 && !g_ap) continue;                    /* logo Archipelago : seed Archipelago seulement */
        /* Jill (10/12/2026) : la 89 sert à son lance-roquettes infini (arme bonus) ; en Archipelago, pas d'armes
         * bonus : la 89 va au logo */
        if (k == 2 && g_perso == 1 && g_ap) continue;
        char *s = (char *)(BASE_JEU + m->rva);
        _snprintf(chemin, MAX_PATH, "%snativePC\\arc\\model\\item\\%s.arc", g_dossier, m->arc);
        if (GetFileAttributesA(chemin) == INVALID_FILE_ATTRIBUTES) continue;
        if (!lisible(s, 24, 0) || lstrcmpA(s, m->ancien) != 0) {
            journal("Modele %s : texte inattendu en bhd.exe+%lX, rien n'est change.", m->arc, (unsigned long)m->rva);
            continue;
        }
        /* Le chemin n'est PAS réécrit ici : basculer_modeles_perso le fait seulement quand la partie correspond à la
         * seed (crash de Jojo, 07/12/2026 : seed Jill Débutant, partie en Normal, grenade aveuglante 113 d'origine
         * créée avec le modèle i001j, dont l'archive n'est ajoutée qu'aux pièces de la seed -> « Failed open file
         * ...i001j.mod »). */
        InterlockedExchange(&m->actif, 1);
        journal("Modele au sol %s : classe de l'objet %lu empruntee (seulement dans la partie de la seed).", m->arc,
                (unsigned long)m->classe);
    }
}

/* Met le chemin emprunté (voulu = 1) ou celui d'origine (voulu = 0) dans les classes empruntées. Appelé juste avant
 * chaque création d'objet posé (point d'arrêt bhd.exe+819E0) et 4 fois par seconde : un objet d'origine de la classe
 * (grenade aveuglante, lance-flammes…) créé hors de la partie de la seed garde toujours son vrai modèle. */
/* Chemin du modèle d'une classe empruntée (même longueur que l'original). */
static void ecrire_chemin_modele(ModelePerso *m, int nouveau)
{
    char *s = (char *)(BASE_JEU + m->rva);
    const char *texte = nouveau ? m->nouveau : m->ancien;
    DWORD ancienne, inutile;
    if (!m->actif || !lisible(s, 24, 0) || lstrcmpA(s, texte) == 0) return;
    if (!VirtualProtect(s, 24, PAGE_READWRITE, &ancienne)) return;
    lstrcpyA(s, texte);
    VirtualProtect(s, 24, ancienne, &inutile);
}

/* Jill : la classe 12 (lance-flammes) prête son modèle au Samurai Edge infini. Mais le jeu crée aussi un vrai
 * lance-flammes avec Jill (Barry, cinématique du souterrain sinueux 317) : avec le chemin échangé, il cherchait
 * i005p.mod, absent de la pièce -> « Failed open file … i005p.mod » (crash de Nefer, 10/12/2026). Le chemin n'est
 * donc échangé que le temps de créer NOTRE objet (placement remplacé par la classe 12), jamais ailleurs. */
/* Classe 89 (16/12/2026) : PAS un reste inutilisé du jeu. C'est le modèle du document posé entre deux livres rouges
 * dans la salle 003 de la résidence (40A, seule pièce qui charge i089p ; Jojo). Échangée pour toute la partie, le
 * document prenait le chemin du logo (i200p, absent de la pièce) -> « Failed open file …i200p.mod » (crash de Jojo,
 * Archipelago, 13/12/2026). Logo Archipelago (Chris) et lance-roquettes infini (Jill) : échange au placement seulement. */
static int classe_par_placement(int k)
{
    return (g_perso == 1 && (k == 1 || k == 2)) || k >= 3;
}
static volatile DWORD g_objet_place;         /* objet de la seed du dernier placement remplacé (id réel, pas sa classe) */
static volatile DWORD g_echange_depuis;      /* chemin échangé pour un placement : remis par le fil de surveillance */

/* Fil de surveillance : un chemin échangé pour un placement est remis à l'origine une demi-seconde après (l'objet est
 * créé tout de suite après le placement ; un vrai lance-flammes créé ensuite, par une scène, aura le bon modèle). */
static void remettre_modeles_placement(void)
{
    int k;
    if (!g_echange_depuis || GetTickCount() - g_echange_depuis < 500) return;
    g_echange_depuis = 0;
    for (k = 0; k < NB_MODELES_PERSO; k++)
        if (classe_par_placement(k)) ecrire_chemin_modele(&g_modeles_perso[k], 0);
}

static void basculer_modeles_perso(int voulu)
{
    static volatile LONG etat = 0;            /* 0 : chemins d'origine (au lancement) */
    int k;
    if (InterlockedExchange(&etat, voulu) == voulu) return;
    for (k = 0; k < NB_MODELES_PERSO; k++) {
        ModelePerso *m = &g_modeles_perso[k];
        char *s = (char *)(BASE_JEU + m->rva);
        const char *texte = voulu ? m->nouveau : m->ancien;
        DWORD ancienne, inutile;
        if (!m->actif || !lisible(s, 24, 0)) continue;
        if (k == 3) {
            /* objet Archipelago : nom de la table des objets (aperçu arc\itemv\<nom>v) : i089 -> i200 (classe empruntée) */
            char *nom = (char *)(ADR_TABLE_OBJETS + m->classe * 0x90u + 0x0C), origine[8];
            const char *voulu_nom;
            _snprintf(origine, sizeof origine, "i%03lu", (unsigned long)m->classe);
            voulu_nom = voulu ? "i200" : origine;
            if (lisible(nom, 5, 0) && (lstrcmpA(nom, origine) == 0 || lstrcmpA(nom, "i200") == 0) &&
                lstrcmpA(nom, voulu_nom) != 0 && VirtualProtect(nom, 5, PAGE_READWRITE, &ancienne)) {
                lstrcpyA(nom, voulu_nom);
                VirtualProtect(nom, 5, ancienne, &inutile);
            }
        }
        if (classe_par_placement(k)) continue;       /* chemin réglé à chaque placement (remplacer_au_placement) */
        if (lstrcmpA(s, texte) == 0) continue;
        if (!VirtualProtect(s, 24, PAGE_READWRITE, &ancienne)) continue;
        lstrcpyA(s, texte);                   /* même longueur */
        VirtualProtect(s, 24, ancienne, &inutile);
    }
}

/* Éclat des objets (26/11/2026) : 55 des 102 modèles d'objets posés du jeu n'ont pas l'éclat qui aide à les repérer
 * (herbes, masques, manivelles…) ; une fois mélangés, ils deviennent presque invisibles. L'application fabrique, à
 * partir des fichiers du jeu, une version qui brille de ces modèles (arc\model\item\iNNNg.arc : sommets de 20 octets
 * convertis au format de 32 octets des objets qui brillent, matériau avec EmiUV). Au lancement, la DLL réécrit le
 * chemin de modèle de leur classe (« model\item\iNNN\iNNNp », une seule fois dans le jeu) en « …iNNNg », puis ajoute
 * « iNNNg » à chaque pièce qui charge « iNNNp ». */
#define MAX_ECLATS 160
static int liste_contient(const DWORD *liste, int n, const char *nom);
static char g_eclats_p[MAX_ECLATS][8], g_eclats_g[MAX_ECLATS][8];
static int  g_nb_eclats;

static char *chercher_texte(const char *texte)
{
    /* page par page : la zone traverse plusieurs sections du programme (test du 26/11/2026 : une seule vérification
     * de toute la zone échouait, « chemin du modele introuvable ») */
    BYTE *debut = (BYTE *)(BASE_JEU + 0x800000u), *fin = (BYTE *)(BASE_JEU + 0x8A0000u), *page, *p;
    size_t n = strlen(texte) + 1;
    for (page = debut; page < fin; page += 0x1000) {
        BYTE *fin_page = page + 0x1000;
        if (!lisible(page, 0x1000, 0)) continue;
        if (fin_page < fin && lisible(fin_page, 0x1000, 0)) fin_page += n - 1;   /* texte à cheval sur deux pages */
        for (p = page; p + n <= fin_page && p < page + 0x1000; p++)
            if (*p == (BYTE)texte[0] && memcmp(p, texte, n) == 0) return (char *)p;
    }
    return NULL;
}

static void preparer_eclats(void)
{
    int id;
    for (id = 1; id < 140 && g_nb_eclats < MAX_ECLATS; id++) {
        char chemin[MAX_PATH], texte[32], *s;
        DWORD ancienne, inutile;
        _snprintf(chemin, MAX_PATH, "%snativePC\\arc\\model\\item\\i%03dg.arc", g_dossier, id);
        if (GetFileAttributesA(chemin) == INVALID_FILE_ATTRIBUTES) continue;
        _snprintf(texte, sizeof texte, "model\\item\\i%03d\\i%03dp", id, id);
        s = chercher_texte(texte);
        if (!s) { journal("Eclat i%03dg : chemin du modele introuvable, rien n'est change.", id); continue; }
        if (!VirtualProtect(s, 24, PAGE_READWRITE, &ancienne)) continue;
        s[strlen(s) - 1] = 'g';
        VirtualProtect(s, 24, ancienne, &inutile);
        _snprintf(g_eclats_p[g_nb_eclats], 8, "i%03dp", id);
        _snprintf(g_eclats_g[g_nb_eclats], 8, "i%03dg", id);
        g_nb_eclats++;
    }
    if (g_nb_eclats) journal("Eclat : %d modele(s) d'objet avec eclat (versions iNNNg).", g_nb_eclats);
}

/* Ajoute « iNNNg » à chaque liste de ressources de pièce qui contient « iNNNp » (après ajouter_modeles). */
static void ajouter_eclats_pieces(void)
{
    int zone, salle, total = 0;
    if (!g_nb_eclats) return;
    for (zone = 0; zone < 5; zone++) {
        for (salle = 0; salle <= (int)g_tables_pieces[zone].dernier; salle++) {
            DWORD *case_table = (DWORD *)(g_tables_pieces[zone].table + salle * 4), *ancienne, *neuve;
            int n = 0, k, ajouts = 0;
            if (!lisible(case_table, 4, 1) || !(ancienne = (DWORD *)*case_table)) continue;
            while (n < 256 && lisible(&ancienne[n], 4, 0) && ancienne[n]) n++;
            for (k = 0; k < g_nb_eclats; k++)
                if (liste_contient(ancienne, n, g_eclats_p[k]) && !liste_contient(ancienne, n, g_eclats_g[k])) ajouts++;
            if (!ajouts) continue;
            neuve = (DWORD *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, (n + ajouts + 1) * sizeof(DWORD));
            if (!neuve) continue;
            memcpy(neuve, ancienne, n * sizeof(DWORD));
            ajouts = 0;
            for (k = 0; k < g_nb_eclats; k++)
                if (liste_contient(ancienne, n, g_eclats_p[k]) && !liste_contient(ancienne, n, g_eclats_g[k]))
                    neuve[n + ajouts++] = (DWORD)g_eclats_g[k];
            *case_table = (DWORD)neuve;
            total += ajouts;
        }
    }
    journal("Eclat : %d ajout(s) dans les listes de modeles des pieces.", total);
}

/* Modèles au sol de remplacement (25/11/2026, idée du joueur) :
 * - couteaux (1, 2, 66) : modèle « i001p » fabriqué à partir du couteau tenu en main (arc\wep\wep01.arc, installé par
 *   l'application dans arc\model\item) ; sinon le poignard (112) ;
 * - Samurai Edge infini (5) : le pistolet au sol (3) ; lance-roquettes infini (14) : celui de la fin du jeu (10). */
static DWORD substitut_modele(DWORD id)
{
    /* Le jeu ne crée un objet posé que pour les ids qui ont une classe (bhd.exe+E77F0 : rien pour 1, 2, 5, 14) ; le
     * couteau 66 partage la classe du poignard (112). Couteaux 1 et 2 : on fait apparaître un 66. */
    if (id == 1 || id == 2 || id == 66) return 112u;   /* la classe du 66 / 112 charge toujours i112p (test 25/11) */
    if (id == 5) return 3u;
    if (id == 14) return 10u;
    if (id == 50) return 49u;
    /* clé de la galerie (30) : pas de i030p ; le modèle d'origine (ex. cylindre de 306) restait affiché (Nefer,
     * 29/11/2026). Modèle de la clé de la salle 001, comme pour la 50. Capsule vide (111) : celui de la pleine (31). */
    if (id == 30) return 49u;
    if (id == 62) return 49u;   /* clé du placard (portes aléatoires, 25/12/2026) : pas de i062p, jamais par terre dans le jeu */
    if (id == 111) return 31u;
    if (id == 129) return 32u;  /* musique, pages du milieu : pas de i129p ; modèle des notes manquantes (partition) */   /* clé de la salle 003 : pas de i050p (27/11/2026) ; celle de la salle 001 lui ressemble */
    return 0u;
}

static int liste_contient(const DWORD *liste, int n, const char *nom)
{
    int k;
    for (k = 0; k < n; k++)
        if (lisible((void *)liste[k], 8, 0) && lstrcmpiA((const char *)liste[k], nom) == 0) return 1;
    return 0;
}

/* Noms des modèles des objets examinés (v0.9.3) : sans eux, l'aperçu de « Prendre … ? » reste noir (test du
 * 20/11/2026 : capsule de la 50F remplacée par des munitions pour pistolet). */
static char g_noms_examens[MAX_EXAMENS][8];

/* Modèle iNNNp de l'objet « id » : écrit son nom dans « nom » et renvoie 1 si le fichier existe. */
/* Table des objets du jeu (trouvée le 20/11/2026, bhd.exe+F5A50) : 0x85 entrées de 0x90 octets en bhd.exe+8C11D0,
 * nom du modèle en +0x0C (« i104 »…). Certains objets n'ont pas de modèle à leur nom et prennent celui d'un autre :
 * trousses 131 et 132 -> i104, disques MO 94 et 95 -> i093. Sans la table, on suppose « iNNN ». */
#define ADR_TABLE_OBJETS (BASE_JEU + 0x8C11D0u)

static void nom_modele(DWORD id, char *nom, int taille, const char *suffixe)
{
    const char *n = (const char *)(ADR_TABLE_OBJETS + id * 0x90u + 0x0C);
    if (id < 0x85 && lisible(n, 8, 0) && n[0] == 'i' && n[1] >= '0' && n[1] <= '9' && n[4] == 0)
        _snprintf(nom, taille, "%.4s%s", n, suffixe);
    else
        _snprintf(nom, taille, "i%03lu%s", (unsigned long)id, suffixe);
}

static int modele_existe(DWORD id, char *nom, int taille)
{
    char chemin[MAX_PATH];
    nom_modele(id, nom, taille, "p");
    _snprintf(chemin, MAX_PATH, "%snativePC\\arc\\model\\item\\%s.arc", g_dossier, nom);
    return GetFileAttributesA(chemin) != INVALID_FILE_ATTRIBUTES;
}

static int piece_traitee(DWORD piece, int jusqu_seed, int jusqu_examen)
{
    int j;
    if (g_visible) for (j = 0; j < jusqu_seed; j++) if (g_seed[j].piece == piece) return 1;
    for (j = 0; j < jusqu_examen; j++) if (g_examens[j].piece == piece) return 1;
    return 0;
}

/* Ajoute à la liste de ressources de « piece » les modèles des objets que la seed y fait apparaître : objets posés
 * (si les objets visibles sont actifs) et objets examinés. Renvoie le nombre de modèles ajoutés. */
static int ajouter_modeles_piece(DWORD piece, int *sans_modele)
{
    DWORD zone = piece >> 8, salle = piece & 0xFF, *case_table, *ancienne, *neuve;
    int j, n = 0, nouveaux = 0;
    if (zone < 1 || zone > 5 || salle > g_tables_pieces[zone - 1].dernier) return 0;
    case_table = (DWORD *)(g_tables_pieces[zone - 1].table + salle * 4);
    if (!lisible(case_table, 4, 1)) return 0;
    ancienne = (DWORD *)*case_table;
    if (ancienne) while (n < 256 && lisible(&ancienne[n], 4, 0) && ancienne[n]) n++;
    neuve = (DWORD *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, (n + 64 + 1) * sizeof(DWORD));
    if (!neuve) return 0;
    if (n) memcpy(neuve, ancienne, n * sizeof(DWORD));
    for (j = 0; g_visible && j < g_nb; j++) {           /* objets posés de cette pièce */
        if (g_seed[j].piece != piece) continue;
        g_id_modele[j] = g_seed[j].id;
        if (modele_perso(g_seed[j].id) >= 0) {          /* modèle fait maison : classe empruntée + son archive */
            int k = modele_perso(g_seed[j].id);
            lstrcpynA(g_noms_modeles[j], g_modeles_perso[k].arc, sizeof g_noms_modeles[j]);
            g_id_modele[j] = g_modeles_perso[k].classe;
        } else if (!modele_existe(g_seed[j].id, g_noms_modeles[j], sizeof g_noms_modeles[j])) {
            DWORD sub = substitut_modele(g_seed[j].id);
            if (!sub || !modele_existe(sub, g_noms_modeles[j], sizeof g_noms_modeles[j])) {
                (*sans_modele)++;
                journal("Piece %X : pas de modele au sol pour l'id %lu (%s introuvable)", piece,
                        (unsigned long)g_seed[j].id, g_noms_modeles[j]);
                continue;
            }
            g_id_modele[j] = sub;                       /* modèle d'un autre objet, l'objet reçu reste le bon */
        }
        g_modele_ok[j] = 1;
        if (liste_contient(neuve, n + nouveaux, g_noms_modeles[j]) || nouveaux >= 64) continue;
        neuve[n + nouveaux++] = (DWORD)g_noms_modeles[j];
    }
    for (j = 0; j < g_nb_examens; j++) {                /* objets examinés de cette pièce */
        if (g_examens[j].piece != piece) continue;
        if (g_ap && !g_examens[j].id && modele_perso(0) >= 0)       /* objet d'un autre joueur : logo (cheminée 105) */
            lstrcpynA(g_noms_examens[j], g_modeles_perso[modele_perso(0)].arc, sizeof g_noms_examens[j]);
        else if (!modele_existe(g_examens[j].id, g_noms_examens[j], sizeof g_noms_examens[j])) { (*sans_modele)++; continue; }
        if (liste_contient(neuve, n + nouveaux, g_noms_examens[j]) || nouveaux >= 64) continue;
        neuve[n + nouveaux++] = (DWORD)g_noms_examens[j];
    }
    if (nouveaux) {
        *case_table = (DWORD)neuve;                     /* la table est dans .data : modifiable */
        return nouveaux;
    }
    HeapFree(GetProcessHeap(), 0, neuve);
    return 0;
}

/* Animations du couteau de Jill (05/12/2026, plantage de Nefer « Failed open file motion\pl\pl01\pl01_2w01.lmt ») :
 * à mains nues, le personnage utilise les animations du couteau (pl0X_2w01). Chris commence couteau en main, elles
 * sont chargées ; Jill commence pistolet en main ([partie]+0xE4714 = 2) et elles ne le sont pas : la passer à mains nues
 * (arme garantie qui remplace son pistolet) faisait planter le jeu. Elles sont dans arc\wep\wep11.arc (son couteau) :
 * on ajoute « wep11 » à la liste des archives de chaque pièce (les listes contiennent déjà des wepNN). */
static int ajouter_arc_partout(const char *nom)
{
    int z, s, ajouts = 0;
    for (z = 0; z < 5; z++)
        for (s = 0; s <= (int)g_tables_pieces[z].dernier; s++) {
            DWORD *case_table = (DWORD *)(g_tables_pieces[z].table + s * 4), *ancienne, *neuve;
            int n = 0;
            if (!lisible(case_table, 4, 1) || !(ancienne = (DWORD *)*case_table)) continue;
            while (n < 256 && lisible(&ancienne[n], 4, 0) && ancienne[n]) n++;
            if (liste_contient(ancienne, n, nom)) continue;
            neuve = (DWORD *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, (n + 2) * sizeof(DWORD));
            if (!neuve) continue;
            memcpy(neuve, ancienne, n * sizeof(DWORD));
            neuve[n] = (DWORD)nom;
            *case_table = (DWORD)neuve;
            ajouts++;
        }
    return ajouts;
}

/* Ajoute « nom » à la liste de chaque pièce qui charge déjà « si » (renvoie le nombre de pièces). */
static int ajouter_arc_si(const char *si, const char *nom)
{
    int z, s, ajouts = 0;
    for (z = 0; z < 5; z++)
        for (s = 0; s <= (int)g_tables_pieces[z].dernier; s++) {
            DWORD *case_table = (DWORD *)(g_tables_pieces[z].table + s * 4), *ancienne, *neuve;
            int n = 0;
            if (!lisible(case_table, 4, 1) || !(ancienne = (DWORD *)*case_table)) continue;
            while (n < 256 && lisible(&ancienne[n], 4, 0) && ancienne[n]) n++;
            if (!liste_contient(ancienne, n, si) || liste_contient(ancienne, n, nom)) continue;
            neuve = (DWORD *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, (n + 2) * sizeof(DWORD));
            if (!neuve) continue;
            memcpy(neuve, ancienne, n * sizeof(DWORD));
            neuve[n] = (DWORD)nom;
            *case_table = (DWORD)neuve;
            ajouts++;
        }
    return ajouts;
}

/* Crash de Jojo (Archipelago, Chris, 13/12/2026) : « Failed open file …model\item\i200\i200p.mod » en entrant dans
 * la salle 003 de la résidence (40A). La 40A est la SEULE pièce dont la liste d'origine charge « i089p » : le jeu y crée
 * un vrai objet de la classe 89 (pas toujours). Classe empruntée par le logo Archipelago (Chris) et par le
 * lance-roquettes infini (Jill) : chemin réécrit pour toute la partie -> le jeu cherchait i200p, absent de la pièce.
 * Corrigé par l'échange au placement (classe_par_placement). Sécurité en plus pour les classes encore échangées pour
 * toute la partie (19/20/7 avec Chris, 113 avec Jill) : leur archive est ajoutée aux pièces qui chargent le modèle
 * d'origine (un vrai objet de la classe aurait le modèle emprunté au lieu de faire planter le jeu). */
static void ajouter_modeles_classes_empruntees(void)
{
    static char origines[NB_MODELES_PERSO][8];
    int k, n;
    for (k = 0; k < NB_MODELES_PERSO; k++) {
        ModelePerso *m = &g_modeles_perso[k];
        if (!m->actif || classe_par_placement(k)) continue;
        _snprintf(origines[k], sizeof origines[k], "i%03lup", (unsigned long)m->classe);
        if ((n = ajouter_arc_si(origines[k], m->arc)) > 0)
            journal("Modele au sol %s : ajoute aux %d piece(s) qui chargent %s (objet d'origine de la classe).",
                    m->arc, n, origines[k]);
    }
}

static void ajouter_modeles(void)
{
    int i, j, k, pieces = 0, ajouts = 0, sans_modele = 0, n;
    for (i = 0; g_visible && i < g_nb; i++) {
        if (piece_traitee(g_seed[i].piece, i, 0)) continue;           /* une seule fois par pièce */
        if ((n = ajouter_modeles_piece(g_seed[i].piece, &sans_modele)) > 0) { pieces++; ajouts += n; }
    }
    for (i = 0; i < g_nb_examens; i++) {
        if (piece_traitee(g_examens[i].piece, g_nb, i)) continue;
        if ((n = ajouter_modeles_piece(g_examens[i].piece, &sans_modele)) > 0) { pieces++; ajouts += n; }
    }
    for (i = 0; g_visible && i < g_nb_decors; i++) {   /* décor : le modèle du nouvel objet doit exister */
        char nom[16], chemin[MAX_PATH];
        Decor *d = &g_decors[i];
        d->ok = 0;
        d->modele = d->nouveau;
        /* chargé dans la pièce (objet de la seed) : on reprend le modèle que la seed y pose (classe empruntée d'un
         * modèle fait maison, logo Archipelago pour l'objet d'un autre joueur, ou modèle de substitution) */
        for (j = 0; j < g_nb && !d->ok; j++)
            if (g_seed[j].piece == d->piece && g_seed[j].id == d->nouveau && g_modele_ok[j]) {
                _snprintf(chemin, MAX_PATH, "%snativePC\\arc\\model\\item\\%s.arc", g_dossier, g_noms_modeles[j]);
                if (GetFileAttributesA(chemin) != INVALID_FILE_ATTRIBUTES) {
                    d->modele = g_id_modele[j] ? g_id_modele[j] : d->nouveau;
                    d->ok = 1;
                }
            }
        for (k = 0; k < g_nb_examens && !d->ok; k++)   /* ou objet examiné de la pièce (aquarium, 27/11/2026) */
            if (g_examens[k].piece == d->piece && g_examens[k].id == d->nouveau) {
                int logo = g_ap && !d->nouveau ? modele_perso(0) : -1;     /* objet d'un autre joueur : logo */
                if (logo >= 0) {
                    lstrcpynA(nom, g_modeles_perso[logo].arc, sizeof nom);
                    d->modele = g_modeles_perso[logo].classe;
                } else nom_modele(d->nouveau, nom, sizeof nom, "p");
                _snprintf(chemin, MAX_PATH, "%snativePC\\arc\\model\\item\\%s.arc", g_dossier, nom);
                d->ok = GetFileAttributesA(chemin) != INVALID_FILE_ATTRIBUTES;
            }
        if (d->modele == d->ancien) d->ok = 0;
    }
    journal("Modeles : %d ajoute(s) dans %d piece(s) (objets visibles : %s, objets examines : %d) ; "
            "%d objet(s) sans modele (remplaces seulement au ramassage, sans apercu).",
            ajouts, pieces, g_visible ? "oui" : "non", g_nb_examens, sans_modele);
}

/* Appelée à l'entrée de la fonction des modèles décoratifs (ESP = adresse de retour, +4 = id). */
static void remplacer_decor(CONTEXT *c)
{
    DWORD esp = c->Esp, piece, id;
    int i;
    if (!lisible((void *)esp, 8, 1) || !piece_actuelle(&piece)) return;
    id = *(DWORD *)(esp + 4);
    for (i = 0; i < g_nb_decors; i++)
        if (g_decors[i].piece == piece && g_decors[i].ancien == id && g_decors[i].ok) {
            *(DWORD *)(esp + 4) = g_decors[i].modele;
            {                                   /* classe échangée au placement seulement (logo du fusil 116) */
                int k;
                for (k = 0; k < NB_MODELES_PERSO; k++)
                    if (classe_par_placement(k) && g_modeles_perso[k].classe == g_decors[i].modele) {
                        ecrire_chemin_modele(&g_modeles_perso[k], k != 4 || g_decors[i].nouveau == 62);
                        g_echange_depuis = GetTickCount() | 1;
                    }
            }
            if (g_messages < 500) {
                g_messages++;
                journal("Piece %X : modele decoratif remplace : id %lu -> id %lu", piece,
                        (unsigned long)id, (unsigned long)g_decors[i].modele);
            }
            return;
        }
}

/* Appelée à l'entrée de SpawnItem (ESP = adresse de retour). */
/* TestPlacement=1 (10/12/2026, objet géant à la place du joyau bleu de la statue, salle à manger 105, Jill) : chaque
 * appel de SpawnItem / SpawnItem2 est noté avec ses 9 arguments (entiers et flottants) et le contenu des pointeurs
 * +8 (position) et +0C (angle). On compare l'événement du joyau aux autres objets de la pièce. */
static int g_test_placement;
/* TestPlacement : après la création du modèle (bhd.exe+81A89 : mov esi,eax), son adresse est notée ; le fil de
 * surveillance en copie 0x800 octets 3 s plus tard (randomizer_modele_<pièce>_<événement>.bin), pour comparer. */
#define ADR_SPAWN_OBJ   (BASE_JEU + 0x81A89u)
static const BYTE g_spawn_obj_attendu[2] = { 0x8B, 0xF0 };
static volatile LONG g_spawn_obj_pose;
/* Grimoire de l'autel de la crypte (10B, Nefer, partie AP du 13/12/2026 : logo couché dans la cavité, immobile) :
 * posé par SpawnItem2 (bhd.exe+81830, objets « spéciaux »), qui crée son modèle par son propre appel à bhd.exe+4E77F0
 * (type 0x13) : bhd.exe+8191B (mov [esp+0xC],eax) juste après, ESI = id de l'objet créé. Ce modèle n'était jamais vu
 * par le fil des logos. Un logo créé là est retenu directement (16/12/2026). */
#define ADR_SPAWN2_OBJ  (BASE_JEU + 0x8191Bu)
static const BYTE g_spawn2_obj_attendu[4] = { 0x89, 0x44, 0x24, 0x0C };
static volatile LONG g_spawn2_obj_pose;
#define MAX_MODELES_NOTES 32
static volatile DWORD g_modele_adr[MAX_MODELES_NOTES], g_modele_piece[MAX_MODELES_NOTES], g_modele_evt[MAX_MODELES_NOTES],
                      g_modele_quand[MAX_MODELES_NOTES];
static volatile LONG g_nb_modeles_notes;

/* Taille des modèles remplacés (10/12/2026) : à l'emplacement du joyau bleu de la statue (salle à manger 105), le jeu
 * agrandit le modèle 2,5 fois ([modèle+0x60/+0x64/+0x68], relevé TestPlacement : 1,0 partout ailleurs) ; l'objet qui
 * le remplace était géant. Un modèle d'objet remplacé reprend la taille 1 (surveillé 5 s après sa création, si le
 * jeu applique la taille un peu plus tard). */
#define MAX_TAILLES 16
static volatile DWORD g_taille_adr[MAX_TAILLES], g_taille_quand[MAX_TAILLES];
static volatile LONG g_placement_remplace;      /* 1 : le placement en cours vient d'être remplacé par la DLL */

static void noter_modele_remplace(DWORD modele)
{
    int k;
    for (k = 0; k < MAX_TAILLES; k++)
        if (!g_taille_adr[k] || GetTickCount() - g_taille_quand[k] > 5000) {
            g_taille_quand[k] = GetTickCount();
            g_taille_adr[k] = modele;
            return;
        }
}

/* Tombe de droite (Small Headstone Area 312 ; Nefer, 28/11 et 22/12/2026) : les objets mis à la place des symboles de
 * la lune, du soleil et de l'étoile restaient affichés une fois ramassés (impossibles à reprendre), jusqu'à la sortie de
 * la pièce. Leur modèle est noté à sa création (bhd.exe+81A89) ; dès que le jeu note l'objet comme pris (drapeau
 * (3, 0x6E à 0x70)), son affichage est coupé : bit 8 de [modèle+0x10], celui que le jeu éteint lui-même
 * (bhd.exe+76149) pour cacher le personnage pendant un gros plan. Rien n'est détruit. */
#define PIECE_TOMBE 0x312
typedef struct { volatile DWORD modele; DWORD obj, id, evt; int note; } ModeleTombe;
static ModeleTombe g_tombe[3];

static void noter_modele_tombe(DWORD modele, DWORD id, DWORD obj, DWORD evt)     /* gestionnaire d'exceptions */
{
    ModeleTombe *t;
    if (obj < 0x6E || obj > 0x70) return;
    t = &g_tombe[obj - 0x6E];
    t->modele = 0;
    t->obj = obj; t->id = id; t->evt = evt; t->note = 0;
    t->modele = modele;
}

static void cacher_modeles_tombe(DWORD piece, DWORD scene)
{
    DWORD g3;
    int k;
    if (piece != PIECE_TOMBE) { for (k = 0; k < 3; k++) g_tombe[k].modele = 0; return; }
    if (!scene || !lisible((void *)(scene + 0x1F8 + 0xF0), 4, 0)) return;
    g3 = *(DWORD *)(scene + 0x1F8 + 0xF0);                   /* drapeaux (3, 0x60) à (3, 0x7F) */
    for (k = 0; k < 3; k++) {
        ModeleTombe *t = &g_tombe[k];
        DWORD m = t->modele;
        if (!m || !(g3 & (1u << (t->obj & 31)))) continue;
        /* toujours ce modèle-là ? (mémoire rendue ou réutilisée : on l'oublie) */
        if (!lisible((void *)m, 0x14C0, 1) || *(DWORD *)(m + 0x14B0) != t->id || *(DWORD *)(m + 0x14B8) != t->obj) {
            t->modele = 0;
            continue;
        }
        if (!(*(volatile DWORD *)(m + 0x10) & 8u)) continue;
        *(volatile DWORD *)(m + 0x10) &= ~8u;
        if (!t->note) {
            t->note = 1;
            journal("Piece 312 : modele de l'objet pris (evenement %lu, id %lu) encore la, cache (etat %lX).",
                    (unsigned long)t->evt, (unsigned long)t->id, (unsigned long)*(DWORD *)(m + 0x0C));
        }
    }
}

static void remettre_tailles(void)
{
    int k;
    for (k = 0; k < MAX_TAILLES; k++) {
        DWORD m = g_taille_adr[k];
        float *t;
        if (!m) continue;
        if (GetTickCount() - g_taille_quand[k] > 5000) { g_taille_adr[k] = 0; continue; }
        if (!lisible((void *)(m + 0x60), 12, 1)) { g_taille_adr[k] = 0; continue; }
        t = (float *)(m + 0x60);
        if (t[0] > 1.01f && t[0] < 20.0f && t[0] == t[1] && t[1] == t[2]) {
            journal("Modele remplace en %08lX : taille %.2f remise a 1.", (unsigned long)m, (double)t[0]);
            t[0] = t[1] = t[2] = 1.0f;
        }
    }
}

/* Logo Archipelago qui tourne (10/12/2026, idée de Jojo) : le modèle du logo (objet d'un autre joueur) tourne sur
 * lui-même, comme les objets des jeux de plateforme ; vu de profil, la pièce était presque invisible. À sa création
 * (bhd.exe+81A89), son adresse est retenue ; un fil à part augmente son angle 60 fois par seconde. Rotation du modèle
 * : quaternion (x, y, z, w) en [modèle+0x50..+0x5C] (relevé du logo : 0 0 0 1 ; 1er essai en y écrit comme un angle :
 * logo étiré sur les côtés, test de Jojo du 11/12/2026) ; axe vertical supposé = y (LogoTourneAxe=0/1/2 = x/y/z,
 * LogoTourneVitesse en degrés par seconde,
 * LogoTourne=0 pour couper). Un modèle est oublié au changement de pièce, ou dès que sa mémoire ne ressemble plus à
 * ce qu'on y a vu (classe en +0, taille 1 en +0x60, dernier angle écrit) : objet ramassé, modèle détruit. */
#define MAX_TOURNE 16
static volatile DWORD g_tourne_adr[MAX_TOURNE];
static DWORD g_tourne_classe[MAX_TOURNE], g_tourne_piece[MAX_TOURNE];
static float g_tourne_angle[MAX_TOURNE], g_tourne_q0[MAX_TOURNE][4], g_tourne_q[MAX_TOURNE][4];
static BYTE g_tourne_vu[MAX_TOURNE];
static volatile LONG g_placement_ap;            /* GetTickCount() | 1 : le placement en cours est un logo Archipelago */
static int g_logo_tourne = 1, g_logo_axe = 1, g_logo_vitesse = 90;
static volatile LONG g_logos_places, g_logos_crees, g_logo_special;   /* compteurs pour le journal (diagnostic) */
/* 3e test (Jojo, 11/12/2026) : placement du logo reconnu mais pas son modèle (le jeu ne crée pas toujours le modèle
 * juste après le placement : un autre placement passait entre les deux). Le modèle est donc retrouvé par sa position
 * : on retient où chaque logo est posé, et tout modèle créé dans les 5 s qui suit est un candidat ; le fil garde
 * celui dont la position ([modèle+0x40..+0x48]) est celle d'un logo. */
#define MAX_LOGO_POS 8
#define MAX_CANDIDATS 48
static float g_logo_pos[MAX_LOGO_POS][4];       /* zone du logo : x min, x max, z min, z max */
/* Un seul modèle par logo (11/12/2026, Nefer : une plante bleue du Outside Boiler tournait avec le logo, elle était
 * dans la zone) : une zone prise est fermée ; parmi les candidats d'une zone, le plus proche du centre. */
static volatile LONG g_logo_zone_prise[MAX_LOGO_POS];
static volatile LONG g_logo_pos_n;
static volatile DWORD g_logo_pos_quand;
static volatile DWORD g_candidat[MAX_CANDIDATS], g_candidat_quand[MAX_CANDIDATS];
static volatile LONG g_candidat_n;
static int g_messages_logo;
/* Logo accroché à un autre objet (11/12/2026, journal de Nefer : la dalle de la fausse clé, 'Death' Passage 217) : sa
 * position est relative à la dalle, 0 0 0, donc hors de toute zone. Un modèle resté en 0 0 0 est pris quand même s'il
 * est de la même sorte que les logos déjà vus ([modèle+0] identique) et qu'un logo de la pièce n'a pas encore son
 * modèle. */
static DWORD g_sorte_logo;
static volatile LONG g_logos_piece;      /* modèles retenus depuis le premier placement de la pièce */

static void noter_position_logo(const float *zone)   /* depuis le gestionnaire d'exceptions : 4 coins (x, z) */
{
    LONG n;
    int i;
    float *b;
    if (GetTickCount() - g_logo_pos_quand > 5000) { g_logo_pos_n = 0; g_logos_piece = 0; }   /* nouvelle pièce */
    n = g_logo_pos_n;
    if (n >= MAX_LOGO_POS) return;
    b = g_logo_pos[n];
    b[0] = b[1] = zone[0];
    b[2] = b[3] = zone[1];
    for (i = 1; i < 4; i++) {
        if (zone[2 * i] < b[0]) b[0] = zone[2 * i];
        if (zone[2 * i] > b[1]) b[1] = zone[2 * i];
        if (zone[2 * i + 1] < b[2]) b[2] = zone[2 * i + 1];
        if (zone[2 * i + 1] > b[3]) b[3] = zone[2 * i + 1];
    }
    g_logo_pos_quand = GetTickCount();
    g_logo_zone_prise[n] = 0;
    g_logo_pos_n = n + 1;
}

static void noter_candidat(DWORD modele)        /* depuis le gestionnaire d'exceptions */
{
    LONG k;
    if (!g_logo_pos_n || GetTickCount() - g_logo_pos_quand > 5000) return;
    k = InterlockedIncrement(&g_candidat_n) - 1;
    k %= MAX_CANDIDATS;
    g_candidat_quand[k] = GetTickCount();
    g_candidat[k] = modele;
}

static void noter_logo(DWORD modele)
{
    int k;
    for (k = 0; k < MAX_TOURNE; k++) if (g_tourne_adr[k] == modele) return;
    for (k = 0; k < MAX_TOURNE; k++)
        if (!g_tourne_adr[k]) {
            g_tourne_vu[k] = 0;
            g_tourne_adr[k] = modele;
            InterlockedIncrement(&g_logos_crees);
            InterlockedIncrement(&g_logos_piece);
            if (lisible((void *)modele, 4, 0)) g_sorte_logo = *(DWORD *)modele;
            return;
        }
}

static DWORD WINAPI tourner_logos(LPVOID inutile)
{
    DWORD avant = GetTickCount();
    LONG places_vus = 0, crees_vus = 0;
    (void)inutile;
    for (;;) {
        DWORD maintenant, piece = 0;
        float pas;
        int k, a_piece;
        Sleep(16);
        maintenant = GetTickCount();
        pas = (float)(maintenant - avant) * (float)g_logo_vitesse * 3.14159265f / 180000.0f;
        avant = maintenant;
        a_piece = piece_actuelle(&piece);
        if (g_logos_places != places_vus || g_logos_crees != crees_vus) {
            places_vus = g_logos_places;
            crees_vus = g_logos_crees;
            journal("Logo Archipelago : %ld placement(s) reconnu(s), %ld modele(s) retenu(s) depuis le lancement ; "
                    "zone du dernier : x %.1f a %.1f, z %.1f a %.1f.", (long)places_vus, (long)crees_vus,
                    g_logo_pos_n ? (double)g_logo_pos[g_logo_pos_n - 1][0] : 0.0,
                    g_logo_pos_n ? (double)g_logo_pos[g_logo_pos_n - 1][1] : 0.0,
                    g_logo_pos_n ? (double)g_logo_pos[g_logo_pos_n - 1][2] : 0.0,
                    g_logo_pos_n ? (double)g_logo_pos[g_logo_pos_n - 1][3] : 0.0);
        }
        {   /* pour chaque logo de la pièce sans modèle : le candidat de sa zone le plus proche du centre */
            LONG j, n = g_logo_pos_n;
            for (j = 0; a_piece && j < n && j < MAX_LOGO_POS; j++) {
                const float *b = g_logo_pos[j];
                float cx = (b[0] + b[1]) * 0.5f, cz = (b[2] + b[3]) * 0.5f, meilleur = 1e30f;
                int choix = -1;
                if (g_logo_zone_prise[j]) continue;
                for (k = 0; k < MAX_CANDIDATS; k++) {
                    DWORD m = g_candidat[k];
                    const float *p;
                    float d;
                    if (!m || maintenant - g_candidat_quand[k] < 500 || !lisible((void *)(m + 0x40), 12, 0)) continue;
                    p = (const float *)(m + 0x40);
                    if (p[0] == 0.0f && p[1] == 0.0f && p[2] == 0.0f) continue;
                    if (p[0] < b[0] - 30.0f || p[0] > b[1] + 30.0f || p[2] < b[2] - 30.0f || p[2] > b[3] + 30.0f) continue;
                    d = (p[0] - cx) * (p[0] - cx) + (p[2] - cz) * (p[2] - cz);
                    if (d < meilleur) { meilleur = d; choix = k; }
                }
                if (choix >= 0) {
                    noter_logo(g_candidat[choix]);
                    g_candidat[choix] = 0;
                    g_logo_zone_prise[j] = 1;
                }
            }
        }
        for (k = 0; k < MAX_CANDIDATS; k++) {          /* candidats restants : accrochés (0 0 0) ou trop vieux */
            DWORD m = g_candidat[k];
            LONG j, n = g_logo_pos_n;
            if (!m) continue;
            if (maintenant - g_candidat_quand[k] > 5000) {
                if (g_messages_logo < 40 && lisible((void *)(m + 0x40), 12, 0)) {
                    const float *p = (const float *)(m + 0x40);
                    g_messages_logo++;
                    journal("Logo Archipelago : modele %08lX en %.1f %.1f %.1f, hors de la zone du logo.",
                            (unsigned long)m, (double)p[0], (double)p[1], (double)p[2]);
                }
                g_candidat[k] = 0;
                continue;
            }
            if (!a_piece || !lisible((void *)(m + 0x40), 12, 0)) continue;
            {
                const float *p = (const float *)(m + 0x40);
                if (p[0] == 0.0f && p[1] == 0.0f && p[2] == 0.0f && maintenant - g_candidat_quand[k] > 2000 &&
                    g_sorte_logo && lisible((void *)m, 4, 0) && *(DWORD *)m == g_sorte_logo) {
                    for (j = 0; j < n && j < MAX_LOGO_POS; j++)
                        if (!g_logo_zone_prise[j]) break;
                    if (j < n && j < MAX_LOGO_POS) {   /* un logo de la pièce n'a toujours pas de modèle */
                        journal("Logo Archipelago : modele %08lX en 0 0 0 (accroche a un autre objet), pris comme logo.",
                                (unsigned long)m);
                        noter_logo(m);
                        g_candidat[k] = 0;
                        g_logo_zone_prise[j] = 1;
                    }
                }
            }
        }
        for (k = 0; k < MAX_TOURNE; k++) {
            DWORD m = g_tourne_adr[k];
            float *q, *t, rot[4], dc, ds;
            if (!m) continue;
            /* Pas de pièce pendant le chargement (le modèle est créé pendant le chargement de la pièce : le logo
             * était oublié tout de suite, test de Jojo du 11/12/2026, Generator Room 309) : on attend. */
            if (!a_piece) continue;
            if (!lisible((void *)m, 0x70, 1)) {
                if (!g_tourne_vu[k]) journal("Logo Archipelago en %08lX : memoire illisible, oublie.", (unsigned long)m);
                g_tourne_adr[k] = 0;
                continue;
            }
            q = (float *)(m + 0x50);
            t = (float *)(m + 0x60);
            if (!g_tourne_vu[k]) {                      /* première fois : ce qu'on retient du modèle */
                const float *f = (const float *)(m + 0x30);
                g_tourne_classe[k] = *(DWORD *)m;
                g_tourne_piece[k] = piece;
                memcpy(g_tourne_q0[k], q, 16);
                memcpy(g_tourne_q[k], q, 16);
                g_tourne_angle[k] = 0.0f;
                g_tourne_vu[k] = 1;
                journal("Logo Archipelago en %08lX (piece %lX) : +30 %.2f %.2f %.2f %.2f | +40 %.2f %.2f %.2f %.2f | "
                        "+50 %.3f %.3f %.3f %.3f | +60 %.2f %.2f %.2f %.2f ; rotation autour de %c.", (unsigned long)m,
                        (unsigned long)piece, f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[9], f[10],
                        f[11], f[12], f[13], f[14], f[15], "xyz"[g_logo_axe]);
                if (fabsf(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3] - 1.0f) > 0.01f) {
                    journal("Logo Archipelago en %08lX : +50 n'est pas un quaternion, il ne tournera pas.",
                            (unsigned long)m);
                    g_tourne_adr[k] = 0;
                }
                continue;
            }
            if (piece != g_tourne_piece[k] || *(DWORD *)m != g_tourne_classe[k]) {
                journal("Logo Archipelago en %08lX : %s, oublie.", (unsigned long)m,
                        piece != g_tourne_piece[k] ? "piece changee" : "modele detruit ou remplace");
                g_tourne_adr[k] = 0;
                continue;
            }
            if (t[0] != t[1] || t[1] != t[2] || t[0] < 0.5f || t[0] > 3.0f) {
                journal("Logo Archipelago en %08lX : taille %.2f %.2f %.2f inattendue, oublie.", (unsigned long)m,
                        (double)t[0], (double)t[1], (double)t[2]);
                g_tourne_adr[k] = 0;
                continue;
            }
            if (memcmp(q, g_tourne_q[k], 16) != 0) {    /* quelqu'un d'autre a écrit : le jeu, ou ce n'est plus lui */
                journal("Logo Archipelago en %08lX : orientation changee par le jeu (%.3f %.3f %.3f %.3f), on arrete.",
                        (unsigned long)m, (double)q[0], (double)q[1], (double)q[2], (double)q[3]);
                g_tourne_adr[k] = 0;
                continue;
            }
            g_tourne_angle[k] += pas;
            if (g_tourne_angle[k] > 6.2831853f) g_tourne_angle[k] -= 6.2831853f;
            /* rotation autour de l'axe choisi, appliquée par-dessus l'orientation d'origine : rot * q0 */
            dc = cosf(g_tourne_angle[k] * 0.5f);
            ds = sinf(g_tourne_angle[k] * 0.5f);
            {
                const float *a = g_tourne_q0[k];
                float r3[3] = { 0.0f, 0.0f, 0.0f };
                r3[g_logo_axe] = ds;
                rot[0] = dc * a[0] + a[3] * r3[0] + (r3[1] * a[2] - r3[2] * a[1]);
                rot[1] = dc * a[1] + a[3] * r3[1] + (r3[2] * a[0] - r3[0] * a[2]);
                rot[2] = dc * a[2] + a[3] * r3[2] + (r3[0] * a[1] - r3[1] * a[0]);
                rot[3] = dc * a[3] - (r3[0] * a[0] + r3[1] * a[1] + r3[2] * a[2]);
            }
            memcpy(q, rot, 16);
            memcpy(g_tourne_q[k], rot, 16);
        }
    }
    return 0;
}

static void copier_modeles_notes(void)
{
    LONG k;
    for (k = 0; k < g_nb_modeles_notes && k < MAX_MODELES_NOTES; k++) {
        static BYTE copie[0x800];
        char nom[64];
        SIZE_T lu = 0;
        if (!g_modele_adr[k] || GetTickCount() - g_modele_quand[k] < 3000) continue;
        if (ReadProcessMemory(GetCurrentProcess(), (void *)g_modele_adr[k], copie, sizeof copie, &lu) && lu) {
            _snprintf(nom, sizeof nom, "randomizer_modele_%lX_%lu.bin", (unsigned long)g_modele_piece[k],
                      (unsigned long)g_modele_evt[k]);
            ecrire_fichier(nom, copie, (DWORD)lu);
            journal("TestPlacement : modele de l'evenement %lu (piece %lX) en %08lX copie dans %s",
                    (unsigned long)g_modele_evt[k], (unsigned long)g_modele_piece[k], (unsigned long)g_modele_adr[k], nom);
        }
        g_modele_adr[k] = 0;
    }
}
static void noter_placement(const CONTEXT *c)
{
    static int notes;
    const DWORD *a = (const DWORD *)c->Esp;
    DWORD piece = 0;
    char txt[900];
    int k, pos = 0;
    if (notes > 300 || !lisible(a, 0x28, 0)) return;
    notes++;
    piece_actuelle(&piece);
    pos += _snprintf(txt + pos, sizeof txt - pos, "TestPlacement\t%s piece=%lX", c->Eip == ADR_SPAWN ? "Spawn" : "Spawn2",
                     (unsigned long)piece);
    for (k = 1; k <= 9; k++)
        pos += _snprintf(txt + pos, sizeof txt - pos, "  +%X=%08lX(%g)", k * 4, (unsigned long)a[k], (double)*(const float *)&a[k]);
    for (k = 2; k <= 3; k++)
        if (lisible((void *)a[k], 0x30, 0)) {
            const float *f = (const float *)a[k];
            int m;
            pos += _snprintf(txt + pos, sizeof txt - pos, "  [+%X] :", k * 4);
            for (m = 0; m < 12; m++) pos += _snprintf(txt + pos, sizeof txt - pos, " %g", (double)f[m]);
        }
    txt[sizeof txt - 1] = 0;
    journal("%s", txt);
}

static float g_derniere_zone[8];    /* zone (4 coins x, z) du dernier placement remplacé : retrouver le logo */
static void remplacer_au_placement(CONTEXT *c)
{
    DWORD esp = c->Esp, scene, liste, nb, tableau, evt, piece, valeurs[8], ancien_id, ancienne_qte, idx;
    const Emplacement *e;

    if (!lisible((void *)esp, 0x24, 1) || !lisible((void *)ADR_SCENE, 4, 0)) return;
    scene = *(DWORD *)ADR_SCENE;
    if (!scene || !lisible((void *)(scene + 0x3A0 + 0xD4), 0x10, 0)) return;
    liste = scene + 0x3A0;
    nb = *(DWORD *)(liste + 0xD4);
    tableau = *(DWORD *)(liste + 0xE0);
    idx = *(DWORD *)(esp + 0x18);
    if (idx >= nb || !lisible((void *)(tableau + idx * 4), 4, 0)) return;
    evt = *(DWORD *)(tableau + idx * 4);
    if (!lisible((void *)(evt + 0x10), 0x28, 0) || !piece_actuelle(&piece)) return;
    memcpy(valeurs, (void *)(evt + 0x10), sizeof valeurs);
    memcpy(g_derniere_zone, valeurs, sizeof g_derniere_zone);
    e = chercher_emplacement(piece, valeurs, *(DWORD *)(evt + 0x30) >> 16, *(DWORD *)(esp + 0x04));
    if (!e) {
        /* objet mobile (27/11/2026) : le collier lâché par le chien est créé par SpawnItem avec un événement encore
         * vide (identifiant d'objet 0, zone pas encore écrite) : on le reconnaît par la pièce et l'id d'origine */
        DWORD id_spawn = *(DWORD *)(esp + 0x04);
        int k;
        for (k = 0; k < g_nb; k++)
            if (g_seed[k].obj && g_seed[k].piece == piece && g_seed[k].ancien == id_spawn) { e = &g_seed[k]; break; }
        if (!e && !valeurs[0] && !valeurs[1] && !valeurs[2] && !valeurs[3]) {
            /* objet qui apparaît pendant une scène (28/11/2026 : insecticide sur le cadavre de la galerie 408, tué
             * par les abeilles) : même repli, si un seul emplacement de la pièce a cet objet d'origine. Seulement
             * pour un événement sans zone : un objet qui a sa propre zone et n'est pas dans la seed reste lui-même
             * (12/12/2026, Nefer : les chargeurs ajoutés plus tard dans la East Wing Storeroom 118 prenaient
             * l'objet de l'emplacement « chargeur » de la pièce : deux herbes vertes en plus) */
            int trouves = 0;
            for (k = 0; k < g_nb; k++)
                if (g_seed[k].piece == piece && g_seed[k].ancien == id_spawn) { if (!trouves++) e = &g_seed[k]; }
            if (trouves != 1) e = NULL;
        }
        if (g_messages < 500) {
            g_messages++;
            journal("Placement non reconnu	piece=%X	id=%lu	evenement=%lu	obj=%lX	zone=%08X,%08X	%s", piece,
                    (unsigned long)id_spawn, (unsigned long)idx, (unsigned long)(*(DWORD *)(evt + 0x30) >> 16),
                    valeurs[0], valeurs[1], e ? "repli : emplacement unique de la piece" : "laisse tel quel");
        }
    }
    if (!e || !g_modele_ok[e - g_seed]) return;        /* pas de modèle chargé : on laisse l'objet d'origine */
    ancien_id = *(DWORD *)(esp + 0x04);
    ancienne_qte = *(DWORD *)(esp + 0x10);
    /* Seulement l'objet d'origine : un objet que le joueur pose au même endroit (fausse clé sur la dalle du passage
     * de la Mort, test du 25/11/2026) est recréé là et ne doit pas redevenir l'objet de la seed. */
    if (e->ancien && ancien_id != e->ancien) return;
    noter_evt_emp(evt, (int)(e - g_seed));
    g_objet_place = e->id;
    *(DWORD *)(esp + 0x04) = g_id_modele[e - g_seed] ? g_id_modele[e - g_seed] : e->id;
    *(DWORD *)(esp + 0x10) = e->qte ? e->qte : 1;   /* objet Archipelago (id 0, quantité 0) : posé x1 */
    /* +1C : drapeaux du placement (relevé TestPlacement, 10/12/2026). Joyau bleu de la statue (salle à manger 105) :
     * 0x0D (objets ordinaires : 0x10, 0x18). Le bit 1, propre au joyau, agrandit sans doute le modèle (le joyau est
     * minuscule) : l'objet qui le remplace était géant. On l'enlève quand l'objet change (essai). */
    if (*(DWORD *)(esp + 0x04) != ancien_id && (*(DWORD *)(esp + 0x1C) & 1u)) {
        journal("Piece %X : drapeaux de placement %lX -> %lX (objet remplace, taille d'origine)", piece,
                (unsigned long)*(DWORD *)(esp + 0x1C), (unsigned long)(*(DWORD *)(esp + 0x1C) & ~1u));
        *(DWORD *)(esp + 0x1C) &= ~1u;
    }
    {   /* +8 = pointeur vers la position (x, y, z) : objet remonté si la seed le demande */
        int k;
        DWORD pos = *(DWORD *)(esp + 0x08);
        float *copie = g_positions_perso[e - g_seed];   /* une par emplacement : deux herbes dans la Pillar Room */
        for (k = 0; k < g_nb_decalages; k++) {
            if (g_decalages[k].piece != piece || g_decalages[k].ancien != ancien_id || e->id == ancien_id) continue;
            /* herbe à la place d'une herbe : déjà à la bonne hauteur dans son pot, remontée elle flotterait */
            if (ancien_id >= 34 && ancien_id <= 36 && e->id >= 34 && e->id <= 36) continue;
            if (!lisible((void *)pos, 12, 0)) break;
            memcpy(copie, (void *)pos, 12);
            /* +20 (octet) = 0 : le jeu ignore la position et pose l'objet au centre de la zone, au sol (bhd.exe+81F79 ;
             * herbes en pot de la Pillar Room 20D : la hauteur ne changeait rien, 23/12/2026). Mis à 1, il ajoute
             * notre décalage à ce même centre. */
            if (!*(BYTE *)(esp + 0x20)) {
                copie[0] = copie[1] = copie[2] = 0.0f;
                *(DWORD *)(esp + 0x20) |= 1u;
                *(DWORD *)(esp + 0x1C) &= ~4u;          /* bit 4 = position absolue */
            }
            journal("Piece %X : position d'origine %.1f %.1f %.1f, objet remonte de %.0f", piece,
                    (double)copie[0], (double)copie[1], (double)copie[2],
                    (double)g_decalages[k].y);
            if (g_test_hauteurs) {
                static const float hauteurs[6] = { 15, 25, 35, 45, 60, 80 };
                static int visites[MAX_EMPLACEMENTS];                 /* un compte par emplacement */
                int v = visites[e - g_seed]++ % 6;
                journal("TestHauteurs : piece %X, id %lu, essai %d sur 6, objet remonte de %.0f", piece,
                        (unsigned long)e->id, v + 1, (double)hauteurs[v]);
                copie[1] += hauteurs[v];
                *(DWORD *)(esp + 0x08) = (DWORD)copie;
                break;
            }
            copie[1] += g_decalages[k].y;
            *(DWORD *)(esp + 0x08) = (DWORD)copie;
            break;
        }
        /* Règle générale (Jojo, 23/12/2026) : à la place d'une herbe, le jeu ignore la position et pose l'objet au sol
         * (octet +20 = 0) ; un objet plat (clé, manivelle) y est caché. Remonté de 5, hauteur vérifiée en jeu en 20D et
         * 208. Pas une herbe (elle flotterait), ni le logo Archipelago (id 0, déjà visible).
         * Sauf la 209 (Bedroom) : objet caché derrière le livre dans le jeu d'origine aussi, laissé tel quel. */
        if (k == g_nb_decalages && ancien_id >= 34 && ancien_id <= 36 && e->id && !(e->id >= 34 && e->id <= 36) &&
            piece != 0x209 && !*(BYTE *)(esp + 0x20)) {
            int m = modele_perso(e->id);
            copie[0] = copie[2] = 0.0f;
            copie[1] = 5.0f + (m >= 0 ? g_modeles_perso[m].y : 0.0f);
            *(DWORD *)(esp + 0x08) = (DWORD)copie;
            *(DWORD *)(esp + 0x20) |= 1u;
            *(DWORD *)(esp + 0x1C) &= ~4u;
            journal("Piece %X : objet a la place d'une herbe, remonte de %.0f", piece, (double)copie[1]);
        } else if (k == g_nb_decalages && modele_perso(e->id) >= 0 && g_modeles_perso[modele_perso(e->id)].y != 0.0f &&
            lisible((void *)pos, 12, 0)) {
            memcpy(g_positions_perso[e - g_seed], (void *)pos, 12);
            g_positions_perso[e - g_seed][1] += g_modeles_perso[modele_perso(e->id)].y;
            *(DWORD *)(esp + 0x08) = (DWORD)g_positions_perso[e - g_seed];
        }
    }
    if (g_messages < 500) {
        g_messages++;
        journal("Piece %X : objet pose remplace (evenement %lu) : id %lu x%lu -> id %lu x%lu", piece,
                (unsigned long)idx, (unsigned long)ancien_id, (unsigned long)ancienne_qte,
                (unsigned long)e->id, (unsigned long)e->qte);
    }
}

/* ------------------------------------------------ mode diagnostic (relevés) */

/* Activé par Diagnostic=1 dans randomizer.ini. À chaque objet examiné ou ramassé, écrit dans
 * randomizer_diagnostic.txt de quoi retrouver le tableau des objets de la pièce : adresse de la
 * structure (et sa position dans la structure de partie), registres, haut de la pile et mémoire
 * autour de l'objet. Aucun effet sur le jeu. */
static int  g_diagnostic;
static char g_fichier_diag[MAX_PATH];
static int  g_nb_diag;
#define MAX_DIAG       60
#define DIAG_AVANT     0x100
#define DIAG_APRES     0x400

static void diag_ajouter(char *tampon, int *n, int taille, const char *fmt, ...)
{
    va_list ap;
    int k;
    if (*n >= taille - 1) return;
    va_start(ap, fmt);
    k = _vsnprintf(tampon + *n, taille - 1 - *n, fmt, ap);
    va_end(ap);
    *n = (k < 0 || *n + k > taille - 1) ? taille - 1 : *n + k;
}

static void diagnostiquer(const CONTEXT *c)
{
    static char t[24576];
    int n = 0, i;
    DWORD piece = 0, partie = 0, s = c->Eax, adr, ecrit;
    SYSTEMTIME h;
    HANDLE f;

    if (g_nb_diag >= MAX_DIAG) return;
    g_nb_diag++;
    GetLocalTime(&h);
    piece_actuelle(&piece);
    if (lisible((void *)ADR_PTR_PARTIE, 4, 0)) partie = *(DWORD *)ADR_PTR_PARTIE;

    diag_ajouter(t, &n, sizeof t, "==== releve %d  %02d:%02d:%02d  piece=%X\r\n", g_nb_diag,
                 h.wHour, h.wMinute, h.wSecond, piece);
    diag_ajouter(t, &n, sizeof t, "struct(EAX)=%08X  partie=%08X  struct-partie=%s%X\r\n", s, partie,
                 s >= partie ? "+" : "-", s >= partie ? s - partie : partie - s);
    if (lisible((void *)(s + 0x34), 4, 0))
        diag_ajouter(t, &n, sizeof t, "id=%u qte=%u\r\n", *(DWORD *)(s + 0x34) >> 16, *(DWORD *)(s + 0x34) & 0xFFFF);
    diag_ajouter(t, &n, sizeof t, "EBX=%08X ECX=%08X EDX=%08X ESI=%08X EDI=%08X EBP=%08X ESP=%08X\r\n",
                 c->Ebx, c->Ecx, c->Edx, c->Esi, c->Edi, c->Ebp, c->Esp);
    diag_ajouter(t, &n, sizeof t, "pile:");
    for (i = 0; i < 16; i++) {
        adr = c->Esp + 4 * i;
        if (lisible((void *)adr, 4, 0)) diag_ajouter(t, &n, sizeof t, " %08X", *(DWORD *)adr);
    }
    diag_ajouter(t, &n, sizeof t, "\r\nmemoire (decalage par rapport a la structure) :\r\n");
    for (adr = s > DIAG_AVANT ? s - DIAG_AVANT : 0; adr < s + DIAG_APRES; adr += 16) {
        const BYTE *o = (const BYTE *)adr;
        diag_ajouter(t, &n, sizeof t, "%c%04X ", adr >= s ? '+' : '-', adr >= s ? adr - s : s - adr);
        if (!lisible(o, 16, 0)) { diag_ajouter(t, &n, sizeof t, " (illisible)\r\n"); continue; }
        for (i = 0; i < 16; i += 4)
            diag_ajouter(t, &n, sizeof t, " %08X", *(const DWORD *)(o + i));
        diag_ajouter(t, &n, sizeof t, "\r\n");
    }
    diag_ajouter(t, &n, sizeof t, "\r\n");

    f = CreateFileA(g_fichier_diag, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL,
                    OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f != INVALID_HANDLE_VALUE) {
        WriteFile(f, t, (DWORD)n, &ecrit, NULL);
        CloseHandle(f);
    }
}

/* ------------------------------- diagnostic : recherches dans la mémoire */

/* Signature des objets posés ramassables (adresses dans les données de bhd.exe, fixes car pas d'ASLR) :
 * +0x00 = 00C233F4 et +0x08 = 00C2286C. +0x10..+0x2C = zone de ramassage (4 coins x,z) = empreinte,
 * +0x34 = (id << 16) | quantité, +0x3C = numéro de l'objet dans la pièce. */
#define SIGNATURE_OBJET   0x00C233F4u
#define SIGNATURE_OBJET2  0x00C2286Cu
#define MAX_TROUVES       128
#define MAX_SCANS         40

static HINSTANCE g_inst;                 /* notre DLL : exclue des recherches */
static int g_nb_scans;

/* Copie la mémoire avec ReadProcessMemory : une zone qui disparaît pendant la lecture donne un échec,
 * pas un plantage du jeu. */
static int copier(DWORD adr, void *dest, DWORD taille)
{
    SIZE_T lu = 0;
    return ReadProcessMemory(GetCurrentProcess(), (LPCVOID)adr, dest, taille, &lu) && lu == taille;
}

typedef void (*Visiteur)(DWORD base, const BYTE *tampon, DWORD taille, void *ctx);

static void parcourir_memoire(Visiteur visiter, void *ctx)
{
    static BYTE tampon[65536];
    MEMORY_BASIC_INFORMATION mbi;
    DWORD adr = 0x10000;
    const DWORD ecriture = PAGE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY;

    while (adr < 0xFFFE0000u && VirtualQuery((LPCVOID)adr, &mbi, sizeof mbi)) {
        DWORD base = (DWORD)mbi.BaseAddress, fin = base + (DWORD)mbi.RegionSize, a;
        if (fin <= adr) break;                                 /* fin de l'espace d'adressage */
        if (mbi.State == MEM_COMMIT && (mbi.Protect & ecriture) && !(mbi.Protect & PAGE_GUARD)
            && mbi.AllocationBase != (PVOID)g_inst) {
            for (a = base; a < fin; a += sizeof tampon) {
                DWORD n = fin - a < sizeof tampon ? fin - a : sizeof tampon;
                if (copier(a, tampon, n)) visiter(a, tampon, n, ctx);
            }
        }
        adr = fin;
    }
}

typedef struct { DWORD adr[MAX_TROUVES]; int nb; DWORD cible; } Trouves;

static void visiter_signature(DWORD base, const BYTE *t, DWORD n, void *ctx)
{
    Trouves *r = (Trouves *)ctx;
    DWORD i;
    for (i = 0; i + 12 <= n; i += 16)
        if (*(const DWORD *)(t + i) == SIGNATURE_OBJET && *(const DWORD *)(t + i + 8) == SIGNATURE_OBJET2
            && r->nb < MAX_TROUVES)
            r->adr[r->nb++] = base + i;
}

static void visiter_pointeur(DWORD base, const BYTE *t, DWORD n, void *ctx)
{
    Trouves *r = (Trouves *)ctx;
    DWORD i;
    for (i = 0; i + 4 <= n; i += 4)
        if (*(const DWORD *)(t + i) == r->cible && r->nb < MAX_TROUVES)
            r->adr[r->nb++] = base + i;
}

static void ecrire_diag(const char *t, int n)
{
    DWORD ecrit;
    HANDLE f = CreateFileA(g_fichier_diag, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL,
                           OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f != INVALID_HANDLE_VALUE) {
        WriteFile(f, t, (DWORD)n, &ecrit, NULL);
        CloseHandle(f);
    }
}

/* Pieges=1 dans randomizer.ini : pièges en écriture (désactivés par défaut). Résultat du 17/11/2026 : les
 * objets d'une pièce sont LIBÉRÉS quand on la quitte (leur mémoire sert ensuite à décompresser sons et
 * textures) ; ils ne sont pas réutilisés, donc les pièges posés sur eux n'attrapent pas leur création. */
static int g_pieges;

/* Liste tous les objets posés présents en mémoire (appelé peu après un changement de pièce). */
static void scanner_piece(DWORD piece)
{
    DWORD reels[3];
    int nb_reels = 0;
    static Trouves r;
    static char t[65536];
    int n = 0, k, i;
    SYSTEMTIME h;
    DWORD debut = GetTickCount();

    if (g_nb_scans >= MAX_SCANS) return;
    g_nb_scans++;
    r.nb = 0;
    parcourir_memoire(visiter_signature, &r);
    GetLocalTime(&h);
    diag_ajouter(t, &n, sizeof t, "==== scan %d  %02d:%02d:%02d  piece=%X : %d objet(s) a la signature (%lu ms)\r\n",
                 g_nb_scans, h.wHour, h.wMinute, h.wSecond, piece, r.nb, (unsigned long)(GetTickCount() - debut));
    for (k = 0; k < r.nb; k++) {
        DWORD o[0x70 / 4];                     /* -0x30 .. +0x40 */
        if (!copier(r.adr[k] - 0x30, o, sizeof o)) {
            diag_ajouter(t, &n, sizeof t, "obj %08X  (illisible)\r\n", r.adr[k]);
            continue;
        }
        diag_ajouter(t, &n, sizeof t, "obj %08X  id=%u qte=%u num=%u  +30=%08X +0C=%08X  valeurs=%X:",
                     r.adr[k], o[(0x30 + 0x34) / 4] >> 16, o[(0x30 + 0x34) / 4] & 0xFFFF, o[(0x30 + 0x3C) / 4],
                     o[(0x30 + 0x30) / 4], o[(0x30 + 0x0C) / 4], piece);
        for (i = 0; i < 8; i++)
            diag_ajouter(t, &n, sizeof t, i ? ",%08X" : "%08X", o[(0x30 + 0x10) / 4 + i]);
        diag_ajouter(t, &n, sizeof t, "\r\n    entete:");
        for (i = 0; i < 12; i++) diag_ajouter(t, &n, sizeof t, " %08X", o[i]);
        diag_ajouter(t, &n, sizeof t, "\r\n    +40..4F:");
        for (i = 0; i < 4; i++) diag_ajouter(t, &n, sizeof t, " %08X", o[(0x30 + 0x30) / 4 + i]);
        diag_ajouter(t, &n, sizeof t, "\r\n");
        /* vrai objet (même test que le mode relevé) : candidat pour les pièges en écriture */
        if ((o[(0x30 + 0x30) / 4] & 0xFF) == 0x04 && (o[(0x30 + 0x30) / 4] >> 16) != 0
            && (o[(0x30 + 0x34) / 4] >> 16) != 0 && nb_reels < 3)
            reels[nb_reels++] = r.adr[k];
    }
    if (nb_reels) {
        diag_ajouter(t, &n, sizeof t, "vrais objets :");
        for (i = 0; i < nb_reels; i++) diag_ajouter(t, &n, sizeof t, " %08X+34", reels[i]);
        diag_ajouter(t, &n, sizeof t, "\r\n");
    }
    diag_ajouter(t, &n, sizeof t, "\r\n");
    ecrire_diag(t, n);
}

/* Cherche qui pointe vers l'objet ramassé (pour trouver la liste des objets de la pièce). */
typedef struct { DWORD s, partie, ebx, ecx, esi, edi, piece, zone[8], id_qte, num; } Ramassage;
static Ramassage g_file[16];
static volatile LONG g_file_ecrit, g_file_lu;

static const char *repere(DWORD a, const Ramassage *p, DWORD *decalage)
{
    struct { const char *nom; DWORD v; } refs[] = {
        { "partie", p->partie }, { "ECX", p->ecx }, { "ESI", p->esi }, { "EBX", p->ebx }, { "EDI", p->edi } };
    int i;
    for (i = 0; i < 5; i++)
        if (refs[i].v && a >= refs[i].v && a - refs[i].v < 0x200000) { *decalage = a - refs[i].v; return refs[i].nom; }
    return NULL;
}

static void chercher_pointeurs(const Ramassage *p)
{
    static Trouves r;
    static char t[32768];
    int n = 0, k, i;
    DWORD debut = GetTickCount();

    r.nb = 0;
    r.cible = p->s;
    parcourir_memoire(visiter_pointeur, &r);
    diag_ajouter(t, &n, sizeof t, "==== pointeurs vers l'objet %08X (piece %X) : %d trouve(s) (%lu ms)\r\n",
                 p->s, p->piece, r.nb, (unsigned long)(GetTickCount() - debut));
    for (k = 0; k < r.nb; k++) {
        DWORD v[16], dec = 0;
        const char *nom = repere(r.adr[k], p, &dec);
        diag_ajouter(t, &n, sizeof t, "a %08X", r.adr[k]);
        if (nom) diag_ajouter(t, &n, sizeof t, " (= %s+%X)", nom, dec);
        if (copier(r.adr[k] - 0x20, v, sizeof v)) {
            diag_ajouter(t, &n, sizeof t, "\r\n   -20:");
            for (i = 0; i < 16; i++) diag_ajouter(t, &n, sizeof t, i == 8 ? " |%08X" : " %08X", v[i]);
        }
        diag_ajouter(t, &n, sizeof t, "\r\n");
    }
    diag_ajouter(t, &n, sizeof t, "\r\n");
    ecrire_diag(t, n);
}

static void noter_ramassage(const CONTEXT *c)
{
    LONG i = InterlockedIncrement(&g_file_ecrit) - 1;
    Ramassage *p;
    if (i - g_file_lu >= 16) return;                 /* file pleine : tant pis pour ce relevé */
    p = &g_file[i & 15];
    p->s = c->Eax; p->ebx = c->Ebx; p->ecx = c->Ecx; p->esi = c->Esi; p->edi = c->Edi;
    p->partie = lisible((void *)ADR_PTR_PARTIE, 4, 0) ? *(DWORD *)ADR_PTR_PARTIE : 0;
    p->piece = 0;
    piece_actuelle(&p->piece);
    memset(p->zone, 0, sizeof p->zone);
    p->id_qte = p->num = 0;
    if (lisible((void *)(c->Eax + 0x10), 0x30, 0)) {
        memcpy(p->zone, (void *)(c->Eax + 0x10), sizeof p->zone);
        p->num = *(DWORD *)(c->Eax + 0x30);
        p->id_qte = *(DWORD *)(c->Eax + 0x34);
    }
}

/* ------------------------------------------- diagnostic : origine de l'objet ramassé */

/* D'où le jeu tire-t-il l'objet posé ? On cherche dans toute la mémoire les autres copies de sa zone de
 * ramassage : en flottants (x1, z1 consécutifs, comme dans l'objet) et en entiers 16 bits arrondis (format
 * des scripts de pièce du Resident Evil d'origine). Une copie hors du tas, ou dans une zone qui contient
 * aussi l'id et la quantité, est sans doute le « script » de la pièce : en le modifiant avant la création
 * des objets, le jeu afficherait le nouvel objet par terre et dans l'aperçu. */
typedef struct { DWORD adr[48]; BYTE type[48]; int nb; DWORD f1, f2, objet; WORD e1, e2; } Origines;

static void visiter_origine(DWORD base, const BYTE *t, DWORD n, void *ctx)
{
    Origines *r = (Origines *)ctx;
    DWORD i;
    for (i = 0; i + 8 <= n && r->nb < 48; i += 2) {
        DWORD a = base + i;
        if (a >= r->objet && a < r->objet + 0x40) continue;          /* l'objet lui-même */
        if ((i & 3) == 0 && *(const DWORD *)(t + i) == r->f1 && *(const DWORD *)(t + i + 4) == r->f2) {
            r->adr[r->nb] = a; r->type[r->nb++] = 'f';
        } else if (*(const WORD *)(t + i) == r->e1 && *(const WORD *)(t + i + 2) == r->e2 && r->nb < 40) {
            r->adr[r->nb] = a; r->type[r->nb++] = 'e';
        }
    }
}

static WORD flottant_vers_entier(DWORD bits)
{
    union { DWORD d; float f; } u;
    u.d = bits;
    return (WORD)(short)(u.f < 0 ? u.f - 0.5f : u.f + 0.5f);
}

static void chercher_origine(const Ramassage *p)
{
    static Origines r;
    static char t[49152];
    int n = 0, k, i;
    DWORD debut = GetTickCount();

    if (!p->zone[0] && !p->zone[1]) return;
    memset(&r, 0, sizeof r);
    r.f1 = p->zone[0]; r.f2 = p->zone[1]; r.objet = p->s;
    r.e1 = flottant_vers_entier(p->zone[0]); r.e2 = flottant_vers_entier(p->zone[1]);
    parcourir_memoire(visiter_origine, &r);
    diag_ajouter(t, &n, sizeof t, "==== origine de l'objet %08X (piece %X, id=%u qte=%u, +30=%08X) : %d copie(s) "
                 "de la zone (x1=%08X z1=%08X ; entiers %d, %d) (%lu ms)\r\n", p->s, p->piece, p->id_qte >> 16,
                 p->id_qte & 0xFFFF, p->num, r.nb, r.f1, r.f2, (short)r.e1, (short)r.e2,
                 (unsigned long)(GetTickCount() - debut));
    for (k = 0; k < r.nb; k++) {
        MEMORY_BASIC_INFORMATION mbi;
        BYTE v[0xA0];
        const char *sorte = "?";
        if (VirtualQuery((LPCVOID)r.adr[k], &mbi, sizeof mbi))
            sorte = mbi.Type == MEM_IMAGE ? "image" : mbi.Type == MEM_MAPPED ? "fichier" : "tas";
        diag_ajouter(t, &n, sizeof t, "%c %08X  [%s, base %08X]", r.type[k], r.adr[k], sorte,
                     (DWORD)mbi.AllocationBase);
        if (copier(r.adr[k] - 0x40, v, sizeof v)) {
            for (i = 0; i < (int)sizeof v; i += 4) {
                if (i % 32 == 0) diag_ajouter(t, &n, sizeof t, "\r\n   %c%02X:", i < 0x40 ? '-' : '+',
                                              i < 0x40 ? 0x40 - i : i - 0x40);
                diag_ajouter(t, &n, sizeof t, i == 0x40 ? " |%08X" : " %08X", *(DWORD *)(v + i));
            }
        }
        diag_ajouter(t, &n, sizeof t, "\r\n");
    }
    diag_ajouter(t, &n, sizeof t, "\r\n");
    ecrire_diag(t, n);
}

/* ------------------------------------------- diagnostic : pièges en écriture (Diagnostic=1)
 *
 * Constat du 17/11/2026 : la zone de ramassage n'existe nulle part ailleurs en mémoire (ni script de pièce
 * en flottants, ni en entiers). En revanche, les objets posés sont RÉUTILISÉS d'une pièce à l'autre : le
 * même objet 1C23D3A0 portait le chargeur de la pièce 112, puis celui de la pièce 214. Le jeu les remplit
 * donc à chaque entrée dans une pièce. On pose des points d'arrêt matériels « en écriture » (DR1 à DR3) sur
 * l'id/quantité (+0x34) de trois objets de la pièce : à la pièce suivante, le processeur s'arrête juste
 * après l'écriture et on note l'instruction (EIP), les registres et la mémoire qu'ils désignent. Les
 * registres doivent montrer d'où viennent l'id et la quantité (le vrai « script » de la pièce), et le code
 * trouvé est l'endroit où l'on pourra changer l'objet AVANT que son modèle 3D soit chargé. */
#define MAX_PIEGES        40      /* écritures notées au plus (sur toute la partie) */
#define MAX_PAR_EIP       3       /* au plus 3 notes pour une même instruction */
#define MAX_DECLENCHEMENTS 20000  /* garde-fou : au-delà, on retire les pièges */

static volatile DWORD g_veille[3];            /* DR1..DR3 : adresses surveillées, 0 = libre */
static volatile DWORD g_veille_cond[3];       /* 0 = exécution, 0xD = écriture de 4 octets */

/* v0.7.3-dev : point d'arrêt en EXÉCUTION (DR1) dans la boucle qui crée les objets de la pièce à partir de
 * room\aev\r<pièce> (bhd.exe+8026B : ESI = l'objet tout juste copié, id/quantité encore à 0). Pour chaque
 * objet de type 4 (objet à ramasser), on pose un piège en écriture (DR2 ou DR3) sur son +0x34 : on voit
 * alors QUI écrit l'id et la quantité, et d'où il les tire. */
#ifndef ADR_AEV
#define ADR_AEV        (BASE_JEU + 0x8026Bu)
#endif
#define MAX_AEV_NOTES  64
static DWORD g_aev_notes[MAX_AEV_NOTES][4];    /* objet, +30, +34, pièce */
static volatile LONG g_nb_aev, g_aev_lu, g_aev_items;
static volatile LONG  g_veille_changee;        /* 1 : réarmer tous les threads */
static volatile LONG  g_declenchements;

typedef struct {
    DWORD tick, piece, eip, slot, adr, valeur, regs[8];   /* EAX EBX ECX EDX ESI EDI EBP ESP */
    BYTE  code[0x40];                                   /* 0x30 octets avant EIP, 0x10 après */
    DWORD pile[16];
    DWORD objet[0x40 / 4];                              /* l'objet entier (adr - 0x34) */
    DWORD autour[8][0x60 / 4];                          /* -0x20..+0x40 autour de chaque registre */
    BYTE  autour_ok[8];
} Ecriture;
static Ecriture g_ecritures[MAX_PIEGES];
static volatile LONG g_ecr_ecrit, g_ecr_lu;
static DWORD g_eip_vus[64], g_eip_compte[64];
static int   g_nb_eip;

static int compter_eip(DWORD eip)                    /* nombre de fois déjà noté (puis +1) */
{
    int i;
    for (i = 0; i < g_nb_eip; i++) if (g_eip_vus[i] == eip) return (int)g_eip_compte[i]++;
    if (g_nb_eip < 64) { g_eip_vus[g_nb_eip] = eip; g_eip_compte[g_nb_eip++] = 1; }
    return 0;
}

static DWORD taille_dll(void)                        /* taille de notre DLL en mémoire */
{
    const IMAGE_DOS_HEADER *d = (const IMAGE_DOS_HEADER *)g_inst;
    return ((const IMAGE_NT_HEADERS *)((const BYTE *)d + d->e_lfanew))->OptionalHeader.SizeOfImage;
}

/* Appelée par le gestionnaire d'exceptions, dans le thread du jeu : copie seulement, rien d'écrit sur disque. */
/* TestPlacard=1 (recherche, 22/11/2026) : la porte de la salle des costumes (11C) refuse la clé du placard dans une
 * partie normale. On surveille avec DR3 (lecture/écriture) l'indicateur « jeu terminé » ([partie]+0x5124 : bits 8/9
 * Chris, 11/12 Jill) et on note dans le journal chaque nouvel endroit du jeu qui le lit (adresse de l'instruction
 * suivante, pièce, valeur). L'endroit qui apparaît quand on essaie la porte est la vérification à contourner. */
static int   g_test_placard;
static DWORD g_test_placard_ofs = 0x5124;      /* TestPlacardOfs (décimal) : autre adresse de la partie à surveiller
                                                * (09/12/2026 : 136 = 0x88, case 1 de la malle -> menu de la malle) */
static DWORD g_adr_fini;                       /* [partie]+ofs une fois la partie connue */
#define MAX_LECTEURS 128
static DWORD g_lecteurs[MAX_LECTEURS];
static volatile LONG g_nb_lecteurs;

static void noter_lecture_fini(const CONTEXT *c)
{
    DWORD piece = 0, rva = c->Eip - BASE_JEU;
    LONG i, n = g_nb_lecteurs;
    for (i = 0; i < n; i++) if (g_lecteurs[i] == c->Eip) return;
    if (n >= MAX_LECTEURS) return;
    g_lecteurs[n] = c->Eip;
    InterlockedIncrement(&g_nb_lecteurs);
    piece_actuelle(&piece);
    journal("TestPlacard\tlecteur %ld\tbhd.exe+%lX\tpiece=%lX\tvaleur=%08lX\teax=%08lX ecx=%08lX",
            n + 1, (unsigned long)rva, (unsigned long)piece, (unsigned long)*(DWORD *)g_adr_fini,
            (unsigned long)c->Eax, (unsigned long)c->Ecx);
    {   /* appelants probables : valeurs de la pile qui pointent dans le code de bhd.exe */
        const DWORD *pile = (const DWORD *)c->Esp;
        char texte[400];
        int k, pos = 0, trouves = 0;
        if (lisible(pile, 0x200, 0)) {
            for (k = 0; k < 0x80 && trouves < 10; k++) {
                DWORD v = pile[k];
                if (v > BASE_JEU + 0x1000u && v < BASE_JEU + 0x880000u) {
                    pos += _snprintf(texte + pos, sizeof texte - pos, " +%lX", (unsigned long)(v - BASE_JEU));
                    trouves++;
                }
            }
            texte[sizeof texte - 1] = 0;
            journal("TestPlacard\tpile du lecteur %ld :%s", n + 1, trouves ? texte : " (rien)");
        }
    }
}

static void noter_ecriture(const CONTEXT *c, int slot)
{
    Ecriture *e;
    LONG i;
    int k;
    DWORD adr = g_veille[slot - 1], regs[8];

    if (c->Eip - (DWORD)g_inst < taille_dll()) return;  /* nos propres écritures (remplacement) */

    if (InterlockedIncrement(&g_declenchements) > MAX_DECLENCHEMENTS) {
        g_veille[0] = g_veille[1] = g_veille[2] = 0;
        InterlockedExchange(&g_veille_changee, 1);
        return;
    }
    if (g_ecr_ecrit >= MAX_PIEGES || compter_eip(c->Eip) >= MAX_PAR_EIP) return;
    i = InterlockedIncrement(&g_ecr_ecrit) - 1;
    if (i >= MAX_PIEGES) return;
    e = &g_ecritures[i];
    memset(e, 0, sizeof *e);
    e->tick = GetTickCount();
    piece_actuelle(&e->piece);
    e->eip = c->Eip; e->slot = (DWORD)slot; e->adr = adr;
    regs[0] = c->Eax; regs[1] = c->Ebx; regs[2] = c->Ecx; regs[3] = c->Edx;
    regs[4] = c->Esi; regs[5] = c->Edi; regs[6] = c->Ebp; regs[7] = c->Esp;
    memcpy(e->regs, regs, sizeof regs);
    if (lisible((void *)adr, 4, 0)) e->valeur = *(DWORD *)adr;
    if (lisible((void *)(c->Eip - 0x30), sizeof e->code, 0)) memcpy(e->code, (void *)(c->Eip - 0x30), sizeof e->code);
    if (lisible((void *)c->Esp, sizeof e->pile, 0)) memcpy(e->pile, (void *)c->Esp, sizeof e->pile);
    if (lisible((void *)(adr - 0x34), sizeof e->objet, 0)) memcpy(e->objet, (void *)(adr - 0x34), sizeof e->objet);
    for (k = 0; k < 8; k++)
        if (regs[k] >= 0x10000 && lisible((void *)(regs[k] - 0x20), sizeof e->autour[k], 0)) {
            memcpy(e->autour[k], (void *)(regs[k] - 0x20), sizeof e->autour[k]);
            e->autour_ok[k] = 1;
        }
}

/* Appelée quand le jeu vient de créer un objet de la pièce (ESI). Objet à ramasser (type 4) : piège en
 * écriture sur son +0x34, posé tout de suite dans ce thread et ensuite dans tous les autres. */
static void nouvel_objet_aev(CONTEXT *c)
{
    DWORD o = c->Esi, slot, idx;
    LONG i = InterlockedIncrement(&g_nb_aev) - 1;
    if (!lisible((void *)o, 0x40, 0)) return;
    if (i < MAX_AEV_NOTES) {
        g_aev_notes[i][0] = o;
        g_aev_notes[i][1] = *(DWORD *)(o + 0x30);
        g_aev_notes[i][2] = *(DWORD *)(o + 0x34);
        g_aev_notes[i][3] = 0;
        piece_actuelle(&g_aev_notes[i][3]);
    }
    if ((*(DWORD *)(o + 0x30) & 0xFF) != 4 || g_ecr_ecrit >= MAX_PIEGES) return;
    idx = 1 + ((DWORD)InterlockedIncrement(&g_aev_items) & 1);   /* g_veille[1] ou [2] : DR2 ou DR3 */
    slot = idx + 1;
    g_veille[idx] = o + 0x34;
    g_veille_cond[idx] = 0xD;
    (&c->Dr0)[slot] = o + 0x34;
    c->Dr7 = (c->Dr7 & ~((3u << (2 * slot)) | (0xFu << (16 + 4 * slot))))
             | (1u << (2 * slot)) | (0xDu << (16 + 4 * slot));
    InterlockedExchange(&g_veille_changee, 1);
}

/* Écrit les écritures notées dans randomizer_diagnostic.txt (thread de surveillance). */
static void ecrire_pieges(void)
{
    static const char *noms[8] = { "EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP", "ESP" };
    static char t[24576];
    while (g_aev_lu < g_nb_aev && g_aev_lu < MAX_AEV_NOTES) {
        const DWORD *a = g_aev_notes[g_aev_lu];
        int n = 0;
        diag_ajouter(t, &n, sizeof t, "creation objet %ld : %08X  piece=%X  +30=%08X  +34=%08X%s\r\n",
                     g_aev_lu + 1, a[0], a[3], a[1], a[2], (a[1] & 0xFF) == 4 ? "  (objet a ramasser : piege pose)" : "");
        ecrire_diag(t, n);
        InterlockedIncrement(&g_aev_lu);
    }
    while (g_ecr_lu < g_ecr_ecrit && g_ecr_lu < MAX_PIEGES) {
        const Ecriture *e = &g_ecritures[g_ecr_lu];
        int n = 0, i, k;
        SYSTEMTIME h;
        GetLocalTime(&h);
        diag_ajouter(t, &n, sizeof t, "==== ecriture %ld  %02d:%02d:%02d  piece=%X  DR%lu  objet %08X+34 <- %08X "
                     "(id=%u qte=%u)  EIP=bhd.exe+%X\r\n", g_ecr_lu + 1, h.wHour, h.wMinute, h.wSecond, e->piece,
                     e->slot, e->adr - 0x34, e->valeur, e->valeur >> 16, e->valeur & 0xFFFF, e->eip - BASE_JEU);
        diag_ajouter(t, &n, sizeof t, "regs:");
        for (k = 0; k < 8; k++) diag_ajouter(t, &n, sizeof t, " %s=%08X", noms[k], e->regs[k]);
        diag_ajouter(t, &n, sizeof t, "\r\ncode (EIP-30 .. EIP+10):");
        for (i = 0; i < (int)sizeof e->code; i++)
            diag_ajouter(t, &n, sizeof t, i == 0x30 ? " |%02X" : (i % 16 == 0 ? "\r\n   %02X" : " %02X"), e->code[i]);
        diag_ajouter(t, &n, sizeof t, "\r\npile:");
        for (i = 0; i < 16; i++) {
            DWORD v = e->pile[i];
            if (v >= BASE_JEU && v < BASE_JEU + 0x1000000u) diag_ajouter(t, &n, sizeof t, " [bhd+%X]", v - BASE_JEU);
            else diag_ajouter(t, &n, sizeof t, " %08X", v);
        }
        diag_ajouter(t, &n, sizeof t, "\r\nobjet:");
        for (i = 0; i < 0x40 / 4; i++) {
            if (i % 8 == 0) diag_ajouter(t, &n, sizeof t, "\r\n   +%02X:", i * 4);
            diag_ajouter(t, &n, sizeof t, " %08X", e->objet[i]);
        }
        for (k = 0; k < 8; k++) {
            if (!e->autour_ok[k]) continue;
            diag_ajouter(t, &n, sizeof t, "\r\n%s (%08X) -20..+40:", noms[k], e->regs[k]);
            for (i = 0; i < 0x60 / 4; i++) {
                if (i % 8 == 0) diag_ajouter(t, &n, sizeof t, "\r\n   %c%02X:", i < 8 ? '-' : '+',
                                             i < 8 ? 0x20 - i * 4 : i * 4 - 0x20);
                diag_ajouter(t, &n, sizeof t, i == 8 ? " |%08X" : " %08X", e->autour[k][i]);
            }
        }
        diag_ajouter(t, &n, sizeof t, "\r\n\r\n");
        ecrire_diag(t, n);
        InterlockedIncrement(&g_ecr_lu);
    }
}

/* Objets visibles : mise à jour directe des événements de la pièce (thread de surveillance, toutes les 250 ms).
 * Certains objets ne passent par aucune des fonctions de placement surveillées (ex. le fusil au mur du salon) :
 * leur id n'était changé qu'au ramassage, trop tard pour l'aperçu, que le jeu prépare d'après l'id de
 * l'événement (vue arc\itemv\iNNNv chargée pour l'ANCIEN objet → aperçu noir, test du 19/11/2026). On met
 * donc à jour l'id et la quantité de chaque événement de la pièce dont la zone est dans la seed (et dont le
 * modèle du nouvel objet est chargé), dès l'entrée dans la pièce. */
static int evenements_piece(DWORD *adresses);

/* TestEvtAP=1 (relevé, 09/12/2026) : événement de ramassage d'un objet Archipelago noté à chaque changement (annuler
 * ou prendre l'objet : qu'est-ce qui change ?), ainsi que le nombre d'événements de la pièce et le genre d'écran. */
static int g_test_evt_ap;

static DWORD genre_ecran(void)
{
    DWORD x, ecran;
    if (!lisible((void *)(BASE_JEU + 0x8F30D8u), 4, 0) || !(x = *(DWORD *)(BASE_JEU + 0x8F30D8u))) return 0;
    if (!lisible((void *)(x + 0x40), 4, 0) || !(ecran = *(DWORD *)(x + 0x40))) return 0;
    return lisible((void *)(ecran + 0x60A0), 4, 0) ? *(DWORD *)(ecran + 0x60A0) : 0;
}

static void noter_evt_ap(DWORD o, int n)
{
    static DWORD adr[16];
    static BYTE vu[16][0x60];
    static int nb, notes, dernier_n = -1;
    int j, k;
    char hex[0x60 * 3 + 1];
    DWORD ecran = 0, genre = 0;
    if (notes > 120) return;
    if (lisible((void *)(BASE_JEU + 0x8F30D8u), 4, 0) && *(DWORD *)(BASE_JEU + 0x8F30D8u)) {
        DWORD x = *(DWORD *)(BASE_JEU + 0x8F30D8u);
        if (lisible((void *)(x + 0x40), 4, 0) && (ecran = *(DWORD *)(x + 0x40)) && lisible((void *)(ecran + 0x60A0), 4, 0))
            genre = *(DWORD *)(ecran + 0x60A0);
    }
    if (n != dernier_n) { dernier_n = n; notes++; journal("TestEvtAP : %d evenements dans la piece (ecran genre %lu)", n, (unsigned long)genre); }
    if (!lisible((void *)o, 0x60, 0)) return;
    for (j = 0; j < nb && adr[j] != o; j++) {}
    if (j == nb) { if (nb == 16) return; adr[nb++] = o; memset(vu[j], 0xEE, 0x60); }
    if (memcmp(vu[j], (void *)o, 0x60) == 0) return;
    memcpy(vu[j], (void *)o, 0x60);
    for (k = 0; k < 0x60; k++) sprintf(hex + k * 3, "%02X ", vu[j][k]);
    notes++;
    journal("TestEvtAP : evenement %08lX (ecran genre %lu) : %s", (unsigned long)o, (unsigned long)genre, hex);
}

/* Objets Archipelago en attente : pris (bit 0 de +0x0C à 0) -> lieu envoyé ; « Prendre ? » refermé et objet encore
 * là -> annulé : l'événement redevient le logo (seulement ceux vidés par nous : pas un objet caché pas encore apparu). */
static int retirer_inventaire(DWORD id);

/* Nom de l'objet Archipelago (09/12/2026) : le « Prendre ? » affiche le nom de la classe empruntée (bouteille vide).
 * Le client écrit randomizer_ap_noms.txt : pour chaque langue du jeu, « ancien<TAB>nouveau » en hexadécimal (octets
 * des textes du jeu du joueur). On cherche l'ancien nom (entre deux zéros) dans la mémoire du jeu, puis les pointeurs
 * vers lui, qu'on redirige vers le nouveau nom (pas de limite de longueur). Une fois réussi : fini. Tout est noté. */
static volatile LONG g_nom_ap_fait;
/* Zones à ignorer (relevé du 09/12/2026 : la première « table » redirigée était la pile de la DLL) : la pile du fil
 * de surveillance et l'image de la DLL elle-même. */
static int zone_a_nous(const BYTE *adr)
{
    MEMORY_BASIC_INFORMATION nous, z;
    NT_TIB *tib = (NT_TIB *)NtCurrentTeb();
    if (adr >= (const BYTE *)tib->StackLimit && adr < (const BYTE *)tib->StackBase) return 1;
    if (!VirtualQuery((void *)zone_a_nous, &nous, sizeof nous) || !VirtualQuery(adr, &z, sizeof z)) return 0;
    return z.AllocationBase == nous.AllocationBase;
}
static DWORD g_nom_dernier;
static DWORD g_rediriges[16], g_rediriges_vers[16];
static int g_nb_rediriges;
#define MORCEAU 0x100000u
static BYTE g_tampon_nom[MORCEAU + 128];

static int lire_hex(const char *h, char *sortie, int taille)
{
    int n = 0;
    while (h[0] && h[1] && n < taille - 1) {
        unsigned v;
        if (sscanf(h, "%2x", &v) != 1) break;
        sortie[n++] = (char)v;
        h += 2;
    }
    sortie[n] = 0;
    return n;
}


static void ap_renommer(void)
{
    static char anciens[12][64], nouveaux[12][96];
    static int nb = -1, essais;
    char chemin[MAX_PATH], ligne[512];
    FILE *f;
    MEMORY_BASIC_INFORMATION mbi;
    BYTE *p;
    DWORD trouves[16];
    int langue[16];
    int nt = 0, j, redirige = 0;
    /* Redirigé : on vérifie seulement nos pointeurs (chaque seconde, presque rien) ; si le jeu les a remplacés
     * (textes rechargés, autre langue), nouvelle recherche complète. Sinon : recherche toutes les 5 s (la table des
     * textes n'existe qu'une vingtaine de secondes après le début de la partie, relevé du 09/12/2026). */
    if (g_nom_ap_fait) {
        int t, intacts = 0;
        for (t = 0; t < g_nb_rediriges; t++) {
            DWORD v = 0;
            SIZE_T lu = 0;
            if (ReadProcessMemory(GetCurrentProcess(), (void *)g_rediriges[t], &v, 4, &lu) && lu == 4 &&
                v == g_rediriges_vers[t]) intacts++;
        }
        if (intacts == g_nb_rediriges) return;
        journal("Nom Archipelago : pointeurs remplaces par le jeu (%d sur %d intacts) : nouvelle recherche.", intacts,
                g_nb_rediriges);
        g_nom_ap_fait = 0;
        g_nb_rediriges = 0;
    }
    if (GetTickCount() - g_nom_dernier < 5000u) return;
    g_nom_dernier = GetTickCount();
    essais++;
    if (nb < 0) {
        nb = 0;
        _snprintf(chemin, MAX_PATH, "%srandomizer_ap_noms.txt", g_dossier);
        if ((f = fopen(chemin, "rb")) != NULL) {
            while (nb < 12 && fgets(ligne, sizeof ligne, f)) {
                char *tab = strchr(ligne, '\t');
                if (!tab) continue;
                *tab = 0;
                if (lire_hex(ligne, anciens[nb], sizeof anciens[nb]) > 0 &&
                    lire_hex(tab + 1, nouveaux[nb], sizeof nouveaux[nb]) > 0) nb++;
            }
            fclose(f);
        }
        journal("Nom Archipelago : %d langue(s) dans randomizer_ap_noms.txt.", nb);
    }
    if (!nb) return;
    /* Lecture par copies (ReadProcessMemory sur le jeu lui-même) : une zone libérée entre VirtualQuery et la lecture
     * renvoie une erreur au lieu de planter (crash de Jojo, 09/12/2026, en entrant dans la salle à manger : lecture
     * directe pendant que le jeu chargeait la partie). Morceaux de 1 Mo, avec 128 octets de recouvrement. */
    /* 1) l'ancien nom (zéro, nom, zéro) dans la mémoire privée lisible du jeu */
    for (p = (BYTE *)0x10000; p < (BYTE *)0x7FFE0000 && VirtualQuery(p, &mbi, sizeof mbi); p = (BYTE *)mbi.BaseAddress + mbi.RegionSize) {
        BYTE *base, *fin_region;
        if (mbi.State != MEM_COMMIT || mbi.Type != MEM_PRIVATE || (mbi.Protect & (PAGE_GUARD | PAGE_NOACCESS)) ||
            !(mbi.Protect & (PAGE_READWRITE | PAGE_READONLY))) continue;
        fin_region = (BYTE *)mbi.BaseAddress + mbi.RegionSize;
        for (base = (BYTE *)mbi.BaseAddress; base < fin_region && nt < 16; base += MORCEAU) {
            SIZE_T lu = 0, voulu = (SIZE_T)(fin_region - base);
            DWORD k;
            if (voulu > MORCEAU + 128) voulu = MORCEAU + 128;
            if (!ReadProcessMemory(GetCurrentProcess(), base, g_tampon_nom, voulu, &lu) || lu < 2) continue;
            for (j = 0; j < nb; j++) {
                size_t n = strlen(anciens[j]);
                for (k = 1; k + n + 1 <= lu && k <= MORCEAU && nt < 16; k++) {
                    if (g_tampon_nom[k] == (BYTE)anciens[j][0] && g_tampon_nom[k - 1] == 0 && g_tampon_nom[k + n] == 0 &&
                        memcmp(g_tampon_nom + k, anciens[j], n) == 0 && !zone_a_nous(base + k)) {
                        trouves[nt] = (DWORD)(base + k);
                        langue[nt] = j;
                        nt++;
                        if (essais <= 5)
                            journal("Nom Archipelago : « %s » trouve en %08lX", anciens[j], (unsigned long)(base + k));
                    }
                }
            }
        }
    }
    if (!nt) {
        if (essais <= 5) journal("Nom Archipelago : ancien nom introuvable en memoire (essai %d).", essais);
        return;
    }
    /* 2) les pointeurs vers ces textes : redirigés vers le nouveau nom de la même langue */
    for (p = (BYTE *)0x10000; p < (BYTE *)0x7FFE0000 && VirtualQuery(p, &mbi, sizeof mbi); p = (BYTE *)mbi.BaseAddress + mbi.RegionSize) {
        BYTE *base, *fin_region;
        if (mbi.State != MEM_COMMIT || (mbi.Protect & (PAGE_GUARD | PAGE_NOACCESS)) ||
            !(mbi.Protect & (PAGE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_READWRITE))) continue;
        fin_region = (BYTE *)mbi.BaseAddress + mbi.RegionSize;
        for (base = (BYTE *)mbi.BaseAddress; base < fin_region; base += MORCEAU) {
            SIZE_T lu = 0, voulu = (SIZE_T)(fin_region - base);
            DWORD k;
            if (voulu > MORCEAU) voulu = MORCEAU;
            if (!ReadProcessMemory(GetCurrentProcess(), base, g_tampon_nom, voulu, &lu)) continue;
            for (k = 0; k + 4 <= lu; k += 4) {
                DWORD v = *(DWORD *)(g_tampon_nom + k);
                int t;
                for (t = 0; t < nt; t++) {
                    if (v != trouves[t] || zone_a_nous(base + k)) continue;
                    {
                        DWORD nv = (DWORD)nouveaux[langue[t]];
                        SIZE_T ecrit = 0;
                        if (WriteProcessMemory(GetCurrentProcess(), base + k, &nv, 4, &ecrit) && ecrit == 4) {
                            if (g_nb_rediriges < 16) {
                                g_rediriges[g_nb_rediriges] = (DWORD)(base + k);
                                g_rediriges_vers[g_nb_rediriges++] = nv;
                            }
                            journal("Nom Archipelago : pointeur en %08lX vers %08lX -> « %s »", (unsigned long)(base + k),
                                    (unsigned long)trouves[t], nouveaux[langue[t]]);
                            redirige++;
                        }
                    }
                }
            }
        }
    }
    if (redirige || essais <= 5)
        journal("Nom Archipelago : %d texte(s) trouve(s), %d pointeur(s) redirige(s) (essai %d).", nt, redirige, essais);
    if (redirige) g_nom_ap_fait = 1;
}

/* Lieu Archipelago donné par une scène (« objet examiné », 12/12/2026) : le « Prendre ? » peut être refusé, et il n'y a
 * pas d'événement à surveiller. On compte l'objet donné dans l'inventaire au moment de l'examen ; s'il augmente dans
 * la minute, l'objet est pris : lieu envoyé (et logo retiré de l'inventaire). */
static volatile LONG g_exa_attente;
/* Logo donné par une scène (corps d'Enrico 30A, Nefer et Jojo, partie AP du 13/12/2026) : le « Prendre ? » de la
 * scène montre la classe du logo, donc ADR_PRISE_AP l'empêche d'entrer dans l'inventaire (comme un logo ramassé) ;
 * le compte de l'inventaire n'augmentait jamais -> lieu jamais envoyé (seul l'objet resté au sol l'envoyait). La
 * prise interceptée est notée ici (gestionnaire d'exceptions) et compte comme prise (16/12/2026). */
static volatile LONG g_exa_pris;
static DWORD g_exa_piece, g_exa_lieu, g_exa_ancien, g_exa_id, g_exa_avant, g_exa_quand, g_exa_logo;
static DWORD compte_inventaire(DWORD id)        /* somme (quantité + 1) des cases de cet objet ; -1 si illisible */
{
    DWORD partie, nb_cases, i, n = 0;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return (DWORD)-1;
    if (!lisible((void *)(partie + 0x38), 10 * 8, 0) || !lisible((void *)(partie + 0x5110), 4, 0)) return (DWORD)-1;
    nb_cases = *(DWORD *)(partie + 0x5110) == 1 ? 8 : 6;
    for (i = 0; i < nb_cases; i++)
        if (*(DWORD *)(partie + 0x38 + i * 8) == id) n += *(DWORD *)(partie + 0x3C + i * 8) + 1;
    return n;
}
static void ap_examen_attendre(DWORD piece, const Examen *e, DWORD donne, int logo)
{
    DWORD n = compte_inventaire(donne);
    if (n == (DWORD)-1) return;
    g_exa_piece = piece; g_exa_lieu = e->lieu; g_exa_ancien = e->ancien; g_exa_id = donne; g_exa_avant = n;
    g_exa_logo = logo; g_exa_quand = GetTickCount();
    InterlockedExchange(&g_exa_attente, 1);
}

static void ap_suivre_prises(void)
{
    static DWORD a_retirer, depuis;
    int k;
    if (a_retirer) {                                    /* l'objet arrive dans l'inventaire juste après la prise */
        if (retirer_inventaire(a_retirer) >= 0 || GetTickCount() - depuis > 5000) a_retirer = 0;
    }
    if (g_exa_attente) {
        DWORD n = compte_inventaire(g_exa_id);
        int intercepte = InterlockedExchange(&g_exa_pris, 0) != 0;
        if (intercepte || (n != (DWORD)-1 && n > g_exa_avant)) {
            InterlockedExchange(&g_exa_attente, 0);
            if (g_exa_logo) ap_finir_nom();
            if (g_ap_ecrit - g_ap_lu < AP_FILE) {
                LONG q = g_ap_ecrit % AP_FILE;
                g_ap_piece[q] = g_exa_piece;
                g_ap_emp[q] = g_exa_lieu;
                g_ap_ancien[q] = g_exa_ancien;
                g_ap_emp3[q] = 0;
                InterlockedIncrement(&g_ap_ecrit);
            }
            journal("Archipelago : objet donne par une scene pris (piece %X) : lieu envoye%s.", g_exa_piece,
                    intercepte ? " (logo pas ajoute a l'inventaire)" : g_exa_logo ? " (logo retire de l'inventaire)" : "");
            if (g_exa_logo && !intercepte) {
                a_retirer = g_exa_id;
                depuis = GetTickCount();
                if (retirer_inventaire(a_retirer) >= 0) a_retirer = 0;
            }
        } else if (GetTickCount() - g_exa_quand > 180000) {    /* 3 min : scènes longues (Enrico) */
            InterlockedExchange(&g_exa_attente, 0);
            if (g_exa_logo) ap_finir_nom();
            journal("Archipelago : objet donne par une scene non pris (piece %X) : rien n'est envoye.", g_exa_piece);
        }
    }
    for (k = 0; k < MAX_PRISES; k++) {
        DWORD o = g_prise_evt[k];
        const Emplacement *e;
        if (!o) continue;
        e = &g_seed[g_prise_emp[k]];
        if (!lisible((void *)(o + 0x0C), 4, 0)) { g_prise_evt[k] = 0; continue; }
        /* Plaque de la fausse clé ('Death' Passage 217, Nefer, partie AP du 13/12/2026) : « Prendre ? » ANNULÉ, mais
         * l'événement a été désactivé un moment par le jeu (piège du plafond) -> pris pour une prise, lieu envoyé ;
         * l'objet était encore là. Un logo n'est pris que si la prise a vraiment eu lieu (ADR_PRISE_AP vue) ;
         * sinon : annulé (16/12/2026).
         * Tombe de droite (Courtyard 1F - Small Headstone Area 312, Nefer, partie AP du 01/01/2027) : l'événement est
         * désactivé dès le « Prendre ? », une à deux secondes AVANT la prise -> pris pour une annulation (nom
         * « Objet Archipelago », lieu jamais envoyé). On ne conclut plus qu'une fois l'écran refermé (1,5 s). */
        if (!(*(volatile BYTE *)(o + 0x0C) & 1) && g_prise_logo[k] && !g_prise_ap_vue) {
            if (!g_prise_passee[k]) {
                if (genre_ecran() != 0) { g_prise_fermee[k] = 0; continue; }
                if (!g_prise_fermee[k]) { g_prise_fermee[k] = GetTickCount() | 1; continue; }
                if (GetTickCount() - g_prise_fermee[k] < 1500) continue;
            }
            g_prise_evt[k] = 0;
            if (lisible((void *)(o + 0x34), 4, 1) && *(volatile DWORD *)(o + 0x34) == 0)
                *(volatile DWORD *)(o + 0x34) = (g_id_modele[g_prise_emp[k]] << 16) | 1;   /* redevient ramassable */
            journal("Archipelago : ramassage annule (piece %X, evenement desactive sans prise) : rien n'est envoye.",
                    e->piece);
            if (!g_prise_passee[k]) ap_finir_nom();     /* sinon : le nom affiché est celui du « Prendre ? » suivant */
        } else if (!(*(volatile BYTE *)(o + 0x0C) & 1)) {
            g_prise_evt[k] = 0;
            if (g_ap_ecrit - g_ap_lu < AP_FILE) {
                LONG n = g_ap_ecrit % AP_FILE;
                g_ap_piece[n] = e->piece;
                g_ap_emp[n] = e->empreinte[0];
                g_ap_ancien[n] = e->ancien;
                g_ap_emp3[n] = e->empreinte[3];
                InterlockedIncrement(&g_ap_ecrit);
            }
            journal("Archipelago : objet pris (piece %X) : lieu envoye%s.", e->piece,
                    g_prise_logo[k] && InterlockedExchange(&g_prise_ap_vue, 0) ? " (pas ajoute a l'inventaire)" : "");
            if (g_prise_logo[k]) ap_finir_nom();
            if (g_prise_logo[k]) {             /* logo : l'objet emprunté arrive dans l'inventaire, on le retire */
                a_retirer = g_id_modele[g_prise_emp[k]];
                depuis = GetTickCount();
                if (retirer_inventaire(a_retirer) >= 0) a_retirer = 0;
            }
        } else if (genre_ecran() == 0) {
            /* annulé : rien n'est envoyé ; un logo (événement vidé au « Prendre ? ») redevient ramassable */
            g_prise_evt[k] = 0;
            if (g_prise_logo[k] && lisible((void *)(o + 0x34), 4, 1) && *(volatile DWORD *)(o + 0x34) == 0)
                *(volatile DWORD *)(o + 0x34) = (g_id_modele[g_prise_emp[k]] << 16) | 1;
            journal("Archipelago : ramassage annule (piece %X) : rien n'est envoye.", e->piece);
            if (g_prise_logo[k]) ap_finir_nom();
        }
    }
}

static void maj_evenements_piece(void);
static void mettre_a_jour_evenements(void)
{
    if (g_ap) ap_suivre_prises();
    maj_evenements_piece();
}

/* Aussi appelée juste avant l'aperçu du « Prendre ? » d'un objet posé (16/12/2026) : le fusil du mur du salon (116)
 * est remis à « fusil x6 » par le jeu quand on s'en approche (mécanisme du piège) ; mis à jour 4 fois par seconde
 * seulement, l'aperçu montrait le fusil à pompe au lieu du logo (Jojo, partie AP du 13/12/2026). Un seul passage à la
 * fois (fil de surveillance / gestionnaire d'exceptions). */
static volatile LONG g_maj_evts_occupe;
static void maj_evenements_piece(void)
{
    static DWORD evts[512];
    DWORD piece, valeurs[8], voulu;
    int n, k, i, m, premier;
    if (InterlockedExchange(&g_maj_evts_occupe, 1)) return;
    if (!piece_actuelle(&piece) || piece == 0) { InterlockedExchange(&g_maj_evts_occupe, 0); return; }
    for (i = 0; i < g_nb && g_seed[i].piece != piece; i++) {}
    if (i == g_nb) { InterlockedExchange(&g_maj_evts_occupe, 0); return; }   /* aucun emplacement de la seed ici */
    n = evenements_piece(evts);
    for (k = 0; k < n; k++) {
        DWORD o = evts[k];
        if (!lisible((void *)(o + 0x10), 0x28, 1)) continue;
        if ((*(DWORD *)(o + 0x30) & 0xFF) != 4) continue;           /* objet à ramasser seulement */
        memcpy(valeurs, (void *)(o + 0x10), sizeof valeurs);
        premier = evt_emp(o, piece, valeurs, *(DWORD *)(o + 0x30) >> 16);   /* noté au placement : d'abord */
        for (m = (premier >= 0 ? -1 : 0); m < g_nb; m++) {
            const Emplacement *e;
            i = m < 0 ? premier : m;
            if (m >= 0 && m == premier) continue;
            e = &g_seed[i];
            if (!g_modele_ok[i] || !correspond(e, piece, valeurs, *(DWORD *)(o + 0x30) >> 16)) continue;
            /* seulement l'objet d'origine (ou déjà remplacé), comme au ramassage : les symboles du soleil et de
             * l'étoile de la tombe de droite (Small Headstone Area 312) ont la même zone que celui de la lune ; ils
             * devenaient eux aussi des objets Archipelago au ramassage et étaient perdus (Nefer, 11/12/2026) */
            if (e->ancien) {
                DWORD actuel = *(volatile DWORD *)(o + 0x34) >> 16;
                if (actuel != e->ancien && actuel != e->id && actuel != g_id_modele[i]) continue;
            }
            voulu = (e->id << 16) | (e->qte & 0xFFFF);
            /* objet Archipelago (id 0, quantité 0) : l'événement garde la classe du logo x1, sinon le jeu le croit
             * vide et ne propose plus de le ramasser (Jojo, 09/12/2026 : on examinait la bougie à côté) ; il devient
             * « rien » au ramassage (bhd.exe+1512ED) */
            if (!e->id && g_id_modele[i]) voulu = (g_id_modele[i] << 16) | 1;
            if (g_test_evt_ap && !e->id) noter_evt_ap(o, n);
            if (*(volatile DWORD *)(o + 0x34) != voulu && (*(DWORD *)(o + 0x34) >> 16) != 0) {
                DWORD avant = *(volatile DWORD *)(o + 0x34);
                *(volatile DWORD *)(o + 0x34) = voulu;
                if (g_messages < 500) {
                    g_messages++;
                    journal("Piece %X : evenement mis a jour : id %lu x%lu -> id %lu x%lu", piece,
                            (unsigned long)(avant >> 16), (unsigned long)(avant & 0xFFFF),
                            (unsigned long)e->id, (unsigned long)e->qte);
                }
            }
            break;
        }
    }
    InterlockedExchange(&g_maj_evts_occupe, 0);
}

/* --------------------------------------------- mode relevé (Releve=1) */

/* À chaque nouvelle pièce, note dans le journal les objets posés encore présents, sans rien ramasser.
 * Seuls les vrais objets sont gardés : type 4 en +0x30 (octet bas), numéro d'objet de la pièce non nul
 * (+0x30, 16 bits hauts) et id non nul. Les « jumeaux » (+0x30 = 00000004) et autres zones sont écartés.
 * Validé le 17/11/2026 : 112 → 3 objets, 214 → 4 objets, retour en 112 → 3 objets, sans objet fantôme. */
static int g_releve;
#define MAX_DEJA_NOTES 4096
static DWORD g_deja_notes[MAX_DEJA_NOTES];
static int   g_nb_deja_notes;

static int est_objet_reel(const DWORD *o)        /* o = les 0x40 premiers octets de l'objet */
{
    return (o[0x30 / 4] & 0xFF) == 0x04 && (o[0x30 / 4] >> 16) != 0 && (o[0x34 / 4] >> 16) != 0;
}

static DWORD empreinte_cle(DWORD piece, const DWORD *zone)
{
    DWORD h = 2166136261u ^ piece;                  /* FNV-1a sur la pièce et les 8 valeurs */
    int i;
    for (i = 0; i < 8; i++) { h ^= zone[i]; h *= 16777619u; }
    return h ? h : 1;
}

static int deja_note(DWORD cle)
{
    int i;
    for (i = 0; i < g_nb_deja_notes; i++) if (g_deja_notes[i] == cle) return 1;
    if (g_nb_deja_notes < MAX_DEJA_NOTES) g_deja_notes[g_nb_deja_notes++] = cle;
    return 0;
}

/* Événements de la pièce courante (liste [scène]+0x3A0 : nombre en +0xD4, tableau en +0xE0). Seuls ces
 * objets appartiennent vraiment à la pièce : les autres sont des « fantômes » de la pièce précédente, encore
 * en mémoire au moment du relevé (constaté le 18/11/2026 : l'herbe de l'escalier est notée en 118, 204, 20B).
 * Renvoie le nombre d'adresses lues, ou -1 si la liste est illisible (on ne filtre pas alors). */
#define MAX_EVENEMENTS 512
static int evenements_piece(DWORD *adresses)
{
    DWORD scene, liste, nb, tableau;
    if (!lisible((void *)ADR_SCENE, 4, 0)) return -1;
    scene = *(DWORD *)ADR_SCENE;
    if (!scene || !lisible((void *)(scene + 0x3A0 + 0xD4), 0x10, 0)) return -1;
    liste = scene + 0x3A0;
    nb = *(DWORD *)(liste + 0xD4);
    tableau = *(DWORD *)(liste + 0xE0);
    if (nb == 0 || nb > MAX_EVENEMENTS || !lisible((void *)tableau, nb * 4, 0)) return -1;
    memcpy(adresses, (void *)tableau, nb * 4);
    return (int)nb;
}

static int dans_liste(DWORD adresse, const DWORD *liste, int nb)
{
    int i;
    for (i = 0; i < nb; i++) if (liste[i] == adresse) return 1;
    return 0;
}

static void releve_piece(DWORD piece)
{
    static Trouves r;
    static DWORD evts[MAX_EVENEMENTS];
    int k, reels = 0, nouveaux = 0, fantomes = 0, nb_evts;
    DWORD debut = GetTickCount();

    r.nb = 0;
    parcourir_memoire(visiter_signature, &r);
    nb_evts = evenements_piece(evts);
    for (k = 0; k < r.nb; k++) {
        DWORD o[0x40 / 4];
        if (!copier(r.adr[k], o, sizeof o) || !est_objet_reel(o)) continue;
        if (nb_evts >= 0 && !dans_liste(r.adr[k], evts, nb_evts)) { fantomes++; continue; }
        reels++;
        /* + id : plusieurs objets peuvent partager une zone (ex. les 3 symboles de la même tombe, 312). Pas le
         * n° d'objet (+0x3C) : il change quand on ramasse d'autres objets de la pièce. */
        if (deja_note(empreinte_cle(piece, &o[0x10 / 4]) ^ ((o[0x34 / 4] >> 16) * 0x9E3779B1u))) continue;
        nouveaux++;
        journal("Releve auto\tpiece=%X\tid=%u\tqte=%u\tnum=%u\tobj=%X\tvaleurs=%X:%08X,%08X,%08X,%08X,%08X,%08X,%08X,%08X",
                piece, o[0x34 / 4] >> 16, o[0x34 / 4] & 0xFFFF, o[0x3C / 4], o[0x30 / 4] >> 16, piece,
                o[4], o[5], o[6], o[7], o[8], o[9], o[10], o[11]);
    }
    journal("Releve piece %X : %d objet(s) present(s), %d nouveau(x)%s (%lu ms)", piece, reels, nouveaux,
            nb_evts < 0 ? ", liste des evenements illisible" :
            fantomes ? ", fantome(s) ecarte(s)" : "", (unsigned long)(GetTickCount() - debut));
    if (fantomes) journal("Releve piece %X : %d objet(s) d'une autre piece ignore(s).", piece, fantomes);
}

/* Personnage et difficulté de la partie, pour que l'import des relevés les reconnaisse seul (19/11/2026).
 * Repérés dans le code du jeu : [partie]+0x5110 décide si les vieilles clés (Chris seulement) sont placées
 * (bhd.exe+81A44 : valeur 1 et id 0x2C → pas de vieille clé) → 0 = Chris, 1 = Jill (hypothèse) ;
 * [partie]+0x24 = 3 double les rubans encreurs (bhd.exe+5130C) → sans doute la difficulté. On note aussi les
 * valeurs voisines, le temps de confirmer. Une ligne « Partie » à chaque changement de ces valeurs. */
static void noter_partie(void)
{
    static DWORD derniere[6] = { 0xFFFFFFFF };
    DWORD p, v[6];
    static const DWORD decalages[6] = { 0x20, 0x24, 0x28, 0x510C, 0x5110, 0x5114 };
    int i;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0)) return;
    p = *(DWORD *)ADR_PTR_PARTIE;
    if (!p || !lisible((void *)(p + 0x20), 0x10, 0) || !lisible((void *)(p + 0x510C), 0x0C, 0)) return;
    for (i = 0; i < 6; i++) v[i] = *(DWORD *)(p + decalages[i]);
    if (memcmp(v, derniere, sizeof v) == 0) return;
    memcpy(derniere, v, sizeof v);
    journal("Partie\tperso=%lu\tdiff=%lu\tbrut=+20:%08lX +24:%08lX +28:%08lX +510C:%08lX +5110:%08lX +5114:%08lX",
            (unsigned long)v[4], (unsigned long)v[1], (unsigned long)v[0], (unsigned long)v[1], (unsigned long)v[2],
            (unsigned long)v[3], (unsigned long)v[4], (unsigned long)v[5]);
}

/* Appelée régulièrement par le thread de surveillance (modes diagnostic et relevé). */
/* ------------------------------------------------- donner un objet dans l'inventaire (recherche, 21/11/2026)
 *
 * Inventaire : structure de partie ([bhd.exe+8F2F28]) + 0x38, 10 cases de 8 octets (id, quantité) ; le jeu en utilise
 * 6 avec Chris et 8 avec Jill ([partie+0x5110] == 1 : Jill). Le jeu remplit une case avec bhd.exe+EF2D0
 * (__thiscall, ecx = partie ; case, id, quantité, drapeau « objet obtenu »), appelée par 42 endroits du jeu.
 * TestDonner=id,quantité dans randomizer.ini : donne l'objet une fois, quelques secondes après l'arrivée dans une pièce. */
#define ADR_POSER_CASE  (BASE_JEU + 0xEF2D0u)
static const BYTE g_poser_case_attendu[9] = { 0x53, 0x56, 0x8B, 0xF1, 0x57, 0x80, 0x7E, 0x1C, 0x00 };
typedef void (__attribute__((thiscall)) *PoserCase)(void *partie, DWORD numero, DWORD id, DWORD qte, DWORD obtenu);
static DWORD g_test_donner_id, g_test_donner_qte;
static int   g_test_donne;

/* Renvoie le numéro de la case remplie, -1 si l'inventaire est plein ou si le code n'est pas celui attendu. */
static int donner_objet(DWORD id, DWORD qte)
{
    DWORD partie, nb_cases, i;
    if (!lisible((void *)ADR_POSER_CASE, sizeof g_poser_case_attendu, 0) ||
        memcmp((void *)ADR_POSER_CASE, g_poser_case_attendu, sizeof g_poser_case_attendu) != 0) {
        journal("Donner un objet : code inattendu en bhd.exe+EF2D0, rien n'est fait.");
        return -1;
    }
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0)) return -1;
    partie = *(DWORD *)ADR_PTR_PARTIE;
    if (!partie || !lisible((void *)(partie + 0x38), 10 * 8, 1) || !lisible((void *)(partie + 0x5110), 4, 0)) return -1;
    nb_cases = *(DWORD *)(partie + 0x5110) == 1 ? 8 : 6;
    for (i = 0; i < nb_cases; i++) {
        if (*(DWORD *)(partie + 0x38 + i * 8) == 0) {
            ((PoserCase)ADR_POSER_CASE)((void *)partie, i, id, qte, 1);
            journal("Objet donne dans l'inventaire : id %lu x%lu (case %lu sur %lu)", (unsigned long)id,
                    (unsigned long)qte, (unsigned long)i + 1, (unsigned long)nb_cases);
            return (int)i;
        }
    }
    journal("Objet NON donne (inventaire plein) : id %lu x%lu", (unsigned long)id, (unsigned long)qte);
    return -1;
}

/* Objet Archipelago pris : le jeu a donné la classe du logo (121) ; on vide sa case de l'inventaire. Renvoie la case,
 * ou -1 si l'objet n'y est pas (encore). */
static int retirer_inventaire(DWORD id)
{
    DWORD partie, nb_cases, i;
    if (!lisible((void *)ADR_POSER_CASE, sizeof g_poser_case_attendu, 0) ||
        memcmp((void *)ADR_POSER_CASE, g_poser_case_attendu, sizeof g_poser_case_attendu) != 0) return -1;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return -1;
    if (!lisible((void *)(partie + 0x38), 10 * 8, 1) || !lisible((void *)(partie + 0x5110), 4, 0)) return -1;
    nb_cases = *(DWORD *)(partie + 0x5110) == 1 ? 8 : 6;
    for (i = 0; i < nb_cases; i++) {
        if (*(DWORD *)(partie + 0x38 + i * 8) == id) {
            ((PoserCase)ADR_POSER_CASE)((void *)partie, i, 0, 0, 1);
            journal("Archipelago : objet du logo (id %lu) retire de l'inventaire (case %lu).", (unsigned long)id,
                    (unsigned long)i + 1);
            return (int)i;
        }
    }
    return -1;
}

/* TestMalle=1 (recherche de la malle, 21/11/2026) : au début d'une partie, copie la structure de partie
 * ([bhd.exe+8F2F28], 0xE6000 octets, lecture seule) dans randomizer_partie.bin, pour y chercher hors du jeu le contenu
 * connu de la malle de départ. Fichier personnel, jamais publié. */
static int g_test_malle, g_malle_faite;

static void copier_partie_vers(const char *nom);
static void copier_partie(void) { copier_partie_vers("randomizer_partie.bin"); }

static void copier_partie_vers(const char *nom)
{
    static BYTE tampon[4096];
    char chemin[MAX_PATH];
    DWORD partie, a, ecrit, illisibles = 0, taille = 0xE6000;
    HANDLE f;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    _snprintf(chemin, MAX_PATH, "%s%s", g_dossier, nom);
    f = CreateFileA(chemin, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) return;
    for (a = 0; a < taille; a += sizeof tampon) {
        if (!copier(partie + a, tampon, sizeof tampon)) { memset(tampon, 0, sizeof tampon); illisibles++; }
        WriteFile(f, tampon, sizeof tampon, &ecrit, NULL);
    }
    CloseHandle(f);
    journal("Structure de partie (adresse %08lX) copiee dans %s (%lu page(s) illisible(s)).",
            (unsigned long)partie, nom, (unsigned long)illisibles);
}

/* Malle (trouvée le 21/11/2026) : partie + 0x88, 256 cases de 8 octets (id, quantité) ; la fonction de nouvelle
 * partie (bhd.exe+EEB00 environ) y écrit le contenu de départ en prenant le verrou de la partie (+0x04) quand
 * [partie+0x1C] ou [bhd.exe+95978C] est vrai, comme bhd.exe+EF2D0 pour l'inventaire.
 * TestMalleDonner=id,quantité : met l'objet dans la première case vide de la malle (recherche). */
#define NB_CASES_MALLE 256
static DWORD g_test_malle_id, g_test_malle_qte;
static int   g_test_malle_donne;

/* Objets empilés dans la malle (11/12/2026, idée de Nefer) : un objet reçu qui s'empile (munitions, rubans encreurs)
 * s'ajoute à une case de la malle qui a déjà le même objet, au lieu de faire plusieurs petits tas ; une case ne
 * dépasse jamais PileMalle (randomizer.ini, 255 par défaut ; 0 = jamais empiler). Testé par Jojo le 11/12/2026
 * (TestPiles) : 200, 255, 256 et 300 de chaque objet bien affichés ; 300 balles prises, rechargement -> 285, sauvegarde
 * et rechargement de la partie -> 285 : le jeu supporte plus. Mais quand le joueur combine des munitions, le jeu
 * s'arrête à 255 par tas (Jojo, même jour ; la limite dont parlait Nefer) : on suit la règle du jeu. Le reste éventuel va dans une case
 * vide. Armes (quantité = balles chargées), clés et objets uniques : toujours une case à eux. */
static int g_pile_malle = 255;
static int empilable(DWORD id)
{
    switch (id) {
    case 16: case 17: case 18: case 19: case 20: case 25:   /* grenades, balles de pistolet, cartouches, acides,
                                                               incendiaires, balles de Magnum */
    case 68:                                                /* ruban encreur */
        return 1;
    default:
        return 0;
    }
}

/* TestPiles=1 (recherche, 11/12/2026) : au début de la partie, met dans des cases vides de la malle chaque objet
 * empilable en 200, 255, 256 et 300, sans limite, pour voir jusqu'où le jeu suit (affichage, inventaire, sauvegarde). */
static int g_test_piles, g_test_piles_fait;
static void tester_piles(void)
{
    static const DWORD ids[] = { 17, 18, 25, 16, 19, 20, 68 }, qtes[] = { 200, 255, 256, 300 };
    DWORD partie, i;
    int k, q, verrou, mis = 0;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    if (!lisible((void *)(partie + 0x88), NB_CASES_MALLE * 8, 1) || !lisible((void *)partie, 0x20, 0)) return;
    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    i = 0;
    for (k = 0; k < (int)(sizeof ids / sizeof ids[0]); k++)
        for (q = 0; q < (int)(sizeof qtes / sizeof qtes[0]); q++) {
            DWORD *c;
            while (i < NB_CASES_MALLE && *(DWORD *)(partie + 0x88 + i * 8)) i++;
            if (i >= NB_CASES_MALLE) break;
            c = (DWORD *)(partie + 0x88 + i * 8);
            c[1] = qtes[q];
            c[0] = ids[k];
            mis++;
        }
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    journal("TestPiles : %d case(s) de la malle remplie(s) (ids 17 18 25 16 19 20 68, quantites 200 255 256 300).", mis);
}

static int donner_malle(DWORD id, DWORD qte)
{
    DWORD partie, i, place = 0, reste, premiere = NB_CASES_MALLE, vide = NB_CASES_MALLE;
    int verrou, pile;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return -1;
    if (!lisible((void *)(partie + 0x88), NB_CASES_MALLE * 8, 1) || !lisible((void *)partie, 0x20, 0)) return -1;
    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    pile = g_pile_malle > 0 && qte > 0 && empilable(id);
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    /* place libre sur les cases du même objet, et première case vide */
    for (i = 0; i < NB_CASES_MALLE; i++) {
        DWORD *c = (DWORD *)(partie + 0x88 + i * 8);
        if (c[0] == 0) { if (vide == NB_CASES_MALLE) vide = i; }
        else if (pile && c[0] == id && c[1] < (DWORD)g_pile_malle) {
            if (premiere == NB_CASES_MALLE) premiere = i;
            place += (DWORD)g_pile_malle - c[1];
        }
    }
    reste = qte;
    if (pile && premiere < NB_CASES_MALLE && (place >= qte || vide < NB_CASES_MALLE)) {
        for (i = premiere; i < NB_CASES_MALLE && reste; i++) {    /* sur les tas existants */
            DWORD *c = (DWORD *)(partie + 0x88 + i * 8), ajout;
            if (c[0] != id || c[1] >= (DWORD)g_pile_malle) continue;
            ajout = (DWORD)g_pile_malle - c[1] < reste ? (DWORD)g_pile_malle - c[1] : reste;
            c[1] += ajout;
            reste -= ajout;
        }
    }
    i = premiere;
    if (reste && vide < NB_CASES_MALLE) {                         /* le reste (ou tout) dans une case vide */
        DWORD *c = (DWORD *)(partie + 0x88 + vide * 8);
        c[1] = reste;
        c[0] = id;
        i = vide;
        reste = 0;
    }
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    if (!reste && qte && i != vide && i < NB_CASES_MALLE) {
        journal("Objet empile dans la malle : id %lu x%lu ajoute a la case %lu (maximum %d par case)",
                (unsigned long)id, (unsigned long)qte, (unsigned long)i + 1, g_pile_malle);
        return (int)i;
    }
    if (!reste && i < NB_CASES_MALLE)
        journal("Objet mis dans la malle : id %lu x%lu (case %lu sur %d)", (unsigned long)id, (unsigned long)qte,
                (unsigned long)i + 1, NB_CASES_MALLE);
    else
        journal("Objet NON mis dans la malle (pleine) : id %lu x%lu", (unsigned long)id, (unsigned long)qte);
    return (!reste && i < NB_CASES_MALLE) ? (int)i : -1;
}

/* ------------------------------------------------- Archipelago (version de test, 09/12/2026) */

static void lieu_connu(DWORD piece, DWORD emp0, DWORD ancien, DWORD emp3);
static void ap_ecrire_lieux(void)
{
    char chemin[MAX_PATH], ligne[64];
    FILE *f;
    if (g_ap_lu == g_ap_ecrit) return;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_lieux.txt", g_dossier);
    f = fopen(chemin, "ab");
    if (!f) return;
    while (g_ap_lu != g_ap_ecrit) {
        LONG n = g_ap_lu % AP_FILE;
        _snprintf(ligne, sizeof ligne, g_ap_emp3[n] ? "%03lX %08lX %lu %08lX\r\n" : "%03lX %08lX %lu\r\n", (unsigned long)g_ap_piece[n],
                  (unsigned long)g_ap_emp[n], (unsigned long)g_ap_ancien[n], (unsigned long)g_ap_emp3[n]);
        lieu_connu(g_ap_piece[n], g_ap_emp[n], g_ap_ancien[n], g_ap_emp3[n]);
        fputs(ligne, f);
        journal("Archipelago : lieu ramasse (piece %03lX, empreinte %08lX), envoye a l'appli.",
                (unsigned long)g_ap_piece[n], (unsigned long)g_ap_emp[n]);
        InterlockedIncrement(&g_ap_lu);
    }
    fclose(f);
}

/* Objets reçus : donnés quand le joueur est dans une pièce depuis 3 s (pas sur l'écran titre : on attend un premier
 * changement de pièce après le lancement), 3 au plus par passage, dans l'ordre. Lignes « index id qte important ».
 * Tri (Jojo, 09/12/2026) : un objet IMPORTANT (clé, objet d'énigme : drapeau « progression » d'Archipelago) va
 * TOUJOURS dans l'inventaire ; s'il est plein, il attend qu'une case se libère (jamais dans la malle : une clé de la
 * malle enfermée dedans bloquerait la partie). Les objets ordinaires vont dans la malle (ils ne remplissent jamais
 * l'inventaire, qui reste libre pour ramasser les clés), ou dans l'inventaire si la malle est pleine. */
/* Arsenal tactique (relevé en jeu le 09/12/2026) : compteurs dans la partie, [partie+0x5088] = poignards,
 * [partie+0x508C] = grenades aveuglantes (Chris) ou batteries au lithium (Jill) ; « Actuel » = [personnage+0x15DC]
 * (0 rien, 1 poignard, 2 grenade, 3 pistolet à impulsion). Pour équiper, on fait comme le jeu : [personnage+0x1D48]
 * = type, puis bit 0x20 de [personnage+0x1530] ; la mise à jour du personnage appelle bhd.exe+2AC0D0 sur son fil.
 * Retourne 0 si donné, -1 si ce n'est pas un objet de l'arsenal pour ce personnage. */
static int donner_arsenal(DWORD id, DWORD qte)
{
    DWORD partie, joueur, decalage, type, *compteur;
    int jill, verrou;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return -1;
    if (!lisible((void *)partie, 0x20, 0) || !lisible((void *)(partie + 0x5088), 8, 1) ||
        !lisible((void *)(partie + 0x5110), 4, 0)) return -1;
    jill = *(DWORD *)(partie + 0x5110) == 1;
    if (id == 112) { decalage = 0x5088; type = 1; }
    else if (id == 113 && !jill) { decalage = 0x508C; type = 2; }
    else if (id == 121 && jill) { decalage = 0x508C; type = 3; }
    else return -1;
    if (qte == 0) qte = 1;
    compteur = (DWORD *)(partie + decalage);
    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    *compteur = *compteur + qte > 999 ? 999 : *compteur + qte;
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    joueur = adresse_joueur();
    if (joueur && lisible((void *)(joueur + 0x15DC), 4, 0) && lisible((void *)(joueur + 0x1530), 4, 1) &&
        lisible((void *)(joueur + 0x1D48), 4, 1) && *(DWORD *)(joueur + 0x15DC) == 0) {
        *(DWORD *)(joueur + 0x1D48) = type;
        InterlockedOr((LONG *)(joueur + 0x1530), 0x20);
    }
    journal("Arsenal tactique : id %lu x%lu ajoute (compteur +0x%lX = %lu).", (unsigned long)id, (unsigned long)qte,
            (unsigned long)decalage, (unsigned long)*compteur);
    return 0;
}

/* Début d'une nouvelle partie (Jojo, 31/12/2026 : malle ouverte tout de suite, objets pas encore là) : les objets déjà reçus sont donnés
 * d'un coup, dès que la malle de départ est en place, sans attendre les 3 secondes dans la pièce (faites pour les chargements). */
static DWORD g_np_ap;                       /* heure de la nouvelle partie, 0 : rien à presser */
static DWORD g_malle_remplacee;               /* heure du remplacement de la malle de départ */
static void ap_donner(void)
{
    static DWORD piece_vue = 0xFFFFFFFF, premiere = 0xFFFFFFFF, depuis, dernier, attente;
    char chemin[MAX_PATH], ligne[128];
    DWORD piece, v[5];
    EtatPartie *e;
    FILE *f;
    int donnes = 0;
    if (!piece_actuelle(&piece) || piece == 0) return;
    if (premiere == 0xFFFFFFFF) premiere = piece;
    if (g_np_ap && GetTickCount() - g_np_ap > 20000) g_np_ap = 0;
    if (g_np_ap && (!g_nb_malle || (g_malle_remplacee && GetTickCount() - g_malle_remplacee < 20000))) {
        g_np_ap = 0;
        piece_vue = piece;
        depuis = GetTickCount() - 3000;
    } else {
        if (piece == premiere && piece_vue == 0xFFFFFFFF) return;
        if (piece != piece_vue) { piece_vue = piece; depuis = GetTickCount(); return; }
        if (GetTickCount() - depuis < 3000 || GetTickCount() - dernier < 1000) return;
    }
    dernier = GetTickCount();
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_objets.txt", g_dossier);
    f = fopen(chemin, "rb");
    if (!f) return;
    e = NULL;
    while (donnes < 64 && fgets(ligne, sizeof ligne, f)) {
        int n = lire_nombres(ligne, v, 5), important, defense;
        if ((n != 3 && n != 4) || v[0] == 0 || v[1] == 0 || v[1] >= 0x100) continue;
        important = n == 4 && v[3];
        if (!e && !(e = etat_partie(1))) break;
        if (v[0] != e->ap_recus + 1) continue;
        /* Tout va dans la malle (09/12/2026) : elle s'ouvre n'importe où (malle à distance) tant qu'aucune vraie
         * malle n'est trouvée ; l'inventaire seulement si la malle est pleine. « important » ne sert plus qu'au
         * journal. Rien de donné si les deux sont pleins : on réessaie plus tard. */
        /* objets de défense (poignard, grenade aveuglante, pistolet à impulsion, batterie au lithium) : dans
         * l'inventaire d'abord (Jojo, 09/12/2026 : sortis de la malle, ils ne se déclenchaient pas, pas placés dans
         * « Actuel » ; la fonction du jeu qui pose l'objet doit faire comme au ramassage), la malle si plein */
        /* 09/12/2026 : ils vont maintenant dans l'Arsenal tactique, comme au ramassage (donner_arsenal) */
        defense = v[1] == 112 || v[1] == 113 || v[1] == 114 || v[1] == 121;
        if (defense ? (donner_arsenal(v[1], v[2]) < 0 && donner_objet(v[1], v[2]) < 0 && donner_malle(v[1], v[2]) < 0)
                    : (donner_malle(v[1], v[2]) < 0 && donner_objet(v[1], v[2]) < 0)) {
            if (attente != v[0]) {
                attente = v[0];
                journal("Archipelago : objet recu n. %lu (id %lu) en attente : malle et inventaire pleins.",
                        (unsigned long)v[0], (unsigned long)v[1]);
                messages_ajouter(texte_jeu("malle_pleine",
                                           "{piege}Malle et inventaire pleins{} : un objet reçu attend une place libre"));
            }
            break;
        }
        attente = 0;
        e->ap_recus = v[0];
        donnes++;
        {   /* le client annonce en jeu les objets redonnés (rechargement, nouvelle partie : 11/12/2026, Nefer) */
            char chemin_d[MAX_PATH], ligne_d[48];
            HANDLE h;
            DWORD ecrit;
            _snprintf(chemin_d, MAX_PATH, "%srandomizer_ap_donnes.txt", g_dossier);
            h = CreateFileA(chemin_d, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_ALWAYS,
                            FILE_ATTRIBUTE_NORMAL, NULL);
            if (h != INVALID_HANDLE_VALUE) {
                _snprintf(ligne_d, sizeof ligne_d, "%lu\r\n", (unsigned long)v[0]);
                WriteFile(h, ligne_d, (DWORD)strlen(ligne_d), &ecrit, NULL);
                CloseHandle(h);
            }
        }
        journal("Archipelago : objet recu n. %lu donne (id %lu x%lu, %s).", (unsigned long)v[0], (unsigned long)v[1],
                (unsigned long)v[2], important ? "important" : "normal");
    }
    fclose(f);
}

/* Objets de défense dans la malle (11/12/2026, partie Archipelago de Nefer : grenade aveuglante tirée pour la malle
 * de départ mélangée, inutilisable dans la malle). Le jeu ne laisse jamais ranger un objet de défense dans la malle :
 * s'il y en a un, c'est le randomizer (malle de départ aléatoire, solo comme Archipelago). Il passe dans l'Arsenal
 * tactique (donner_arsenal), et sa case est retirée (les suivantes remontent d'une case). Un objet par passage. */
static void defense_hors_malle(void)
{
    DWORD partie, i, id = 0, qte = 0, *c;
    int verrou;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    if (!lisible((void *)(partie + 0x88), NB_CASES_MALLE * 8, 1) || !lisible((void *)partie, 0x20, 0)) return;
    for (i = 0; i < NB_CASES_MALLE; i++) {
        c = (DWORD *)(partie + 0x88 + i * 8);
        if (c[0] == 112 || c[0] == 113 || c[0] == 121) { id = c[0]; qte = c[1]; break; }
    }
    if (!id || donner_arsenal(id, qte ? qte : 1) < 0) return;     /* pas un objet de défense de ce personnage */
    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    c = (DWORD *)(partie + 0x88 + i * 8);
    if (c[0] == id) {
        memmove(c, c + 2, (NB_CASES_MALLE - 1 - i) * 8);
        c = (DWORD *)(partie + 0x88 + (NB_CASES_MALLE - 1) * 8);
        c[0] = c[1] = 0;
    }
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    journal("Objet de defense trouve dans la malle (case %lu, id %lu x%lu) : mis dans l'Arsenal tactique.",
            (unsigned long)i + 1, (unsigned long)id, (unsigned long)qte);
}

/* Malle de départ : vérifiée à chaque arrivée dans une pièce (sauvegarde chargée puis nouvelle partie : test du
 * 21/11/2026). Remplacée seulement si CHAQUE case prévue contient son objet d'origine et que la malle ne contient
 * rien d'autre (nouvelle partie). Sinon (partie commencée, objets déplacés par le joueur) on ne touche à rien. Une
 * fois remplacée, la malle ne correspond plus au contenu d'origine : jamais deux fois. */
/* Décalage (28/11/2026, Nefer, seed 429666 en « Une fois de plus ») : la malle de sa nouvelle partie ne
 * correspondait pas aux cases prévues, rien n'a été mis (collier perdu). On cherche donc le contenu d'origine
 * (sans la clé du placard, que le jeu met lui-même en tête en « Une fois de plus ») à un décalage de 0 à 3 cases,
 * et si rien ne correspond, le contenu réel est noté une fois par lancement dans le journal (aussi le cas, normal,
 * d'une partie déjà commencée). */
#define CLE_PLACARD 62
static int g_malle_signalee;

/* Clé du placard mise par le jeu dans la malle en « Une fois de plus » : retirée au début de la partie (les cases suivantes
 * remontent), une seule fois. Jamais celle que le joueur a trouvée : on arrête dès qu'une clé est dans l'inventaire, 30 s
 * après la nouvelle partie, et le drapeau est gardé dans la sauvegarde. */
static void cle_hors_malle(void)
{
    DWORD partie, i, *c;
    int verrou, trouvee = 0;
    if (!g_malle_sans_cle || !g_cle_malle_depuis) return;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    if (!lisible((void *)(partie + 0x88), NB_CASES_MALLE * 8, 1) || !lisible((void *)partie, 0x20, 0) ||
        !lisible((void *)(partie + 0x38), 10 * 8, 0)) return;
    if (etat_a(ETAT_CLE_MALLE_VUE)) { InterlockedExchange(&g_cle_malle_depuis, 0); return; }
    for (i = 0; i < 10; i++)
        if (*(DWORD *)(partie + 0x38 + i * 8) == CLE_PLACARD) break;
    if (i == 10) {
        verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
        if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
        for (i = 0; i < NB_CASES_MALLE && !trouvee; i++) {
            c = (DWORD *)(partie + 0x88 + i * 8);
            if (c[0] != CLE_PLACARD) continue;
            trouvee = 1;
            memmove(c, c + 2, (NB_CASES_MALLE - 1 - i) * 8);
            c = (DWORD *)(partie + 0x88 + (NB_CASES_MALLE - 1) * 8);
            c[0] = c[1] = 0;
        }
        if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
        if (!trouvee && GetTickCount() - (DWORD)g_cle_malle_depuis < 30000) return;     /* malle pas encore remplie ? */
    }
    etat_noter(ETAT_CLE_MALLE_VUE);
    InterlockedExchange(&g_cle_malle_depuis, 0);
    journal(trouvee ? "Cle du placard retiree de la malle de depart : elle est a trouver dans le jeu."
                    : "Cle du placard : rien a retirer de la malle de depart.");
}

static int malle_correspond(DWORD partie, int decalage, DWORD *plus_haute)
{
    int k, vus = 0;
    DWORD i, haut = 0;
    for (k = 0; k < g_nb_malle; k++) {
        long n = (long)g_malle[k].caseno + (g_malle[k].ancien == CLE_PLACARD ? 0 : decalage);
        const DWORD *c;
        if (n < 0 || n >= NB_CASES_MALLE) return 0;
        c = (const DWORD *)(partie + 0x88 + (DWORD)n * 8);
        if (c[0] != g_malle[k].ancien) {
            /* la clé du placard notée par la seed peut manquer (ou être ailleurs) : elle est alors ignorée */
            if (g_malle[k].ancien == CLE_PLACARD && g_malle[k].id == CLE_PLACARD) continue;
            return 0;
        }
        if (g_malle[k].ancien) vus++;
        if ((DWORD)n > haut) haut = (DWORD)n;
    }
    for (i = haut + 1; i < NB_CASES_MALLE; i++) {
        DWORD id = *(DWORD *)(partie + 0x88 + i * 8);
        if (id != 0 && id != CLE_PLACARD) return 0;
    }
    *plus_haute = haut;
    return vus > 0 || decalage == 0;
}

static void remplacer_malle_depart(void)
{
    DWORD partie, haut = 0;
    int k, verrou, d, decalage = -99;
    if (g_nb_malle == 0) return;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    if (!lisible((void *)(partie + 0x88), NB_CASES_MALLE * 8, 1) || !lisible((void *)partie, 0x20, 0)) return;
    /* -1 : la seed « Une fois de plus » attend la clé du placard en case 1, mais avec le départ normal de Jill le jeu
     * ne la met pas : le contenu est remonté d'une case (Nefer, 19/12/2026, seed 553174 : malle « 33 68 », rien changé) */
    for (d = -1; d <= 3 && decalage == -99; d++)
        if (malle_correspond(partie, d, &haut)) decalage = d;
    if (decalage == -99) {
        if (!g_malle_signalee) {
            /* une seule fois par lancement : contenu des 8 premières cases, pour comprendre le décalage */
            const DWORD *c = (const DWORD *)(partie + 0x88);
            int vide = 1;
            for (k = 0; k < 8; k++) if (c[k * 2]) vide = 0;
            if (!vide) {
                g_malle_signalee = 1;
                journal("Malle de depart non reconnue (partie deja commencee ?), rien n'est change : %lu %lu %lu %lu %lu %lu %lu %lu",
                        (unsigned long)c[0], (unsigned long)c[2], (unsigned long)c[4], (unsigned long)c[6],
                        (unsigned long)c[8], (unsigned long)c[10], (unsigned long)c[12], (unsigned long)c[14]);
            }
        }
        return;
    }
    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    for (k = 0; k < g_nb_malle; k++) {
        DWORD n = g_malle[k].caseno + (g_malle[k].ancien == CLE_PLACARD ? 0 : (DWORD)decalage);
        DWORD *c = (DWORD *)(partie + 0x88 + n * 8);
        if (g_malle[k].ancien == CLE_PLACARD && c[0] != CLE_PLACARD) continue;
        c[0] = g_malle[k].id;
        c[1] = g_malle[k].qte;
    }
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    g_malle_remplacee = GetTickCount() | 1;
    g_malle_signalee = 1;                       /* remplacée : elle ne correspondra plus, rien à signaler */
    if (decalage) journal("Malle de depart : contenu trouve decale de %d case(s).", decalage);
    for (k = 0; k < g_nb_malle; k++)
        journal("Malle de depart : case %lu, id %lu -> id %lu x%lu", (unsigned long)g_malle[k].caseno + 1,
                (unsigned long)g_malle[k].ancien, (unsigned long)g_malle[k].id, (unsigned long)g_malle[k].qte);
}

/* Inventaire de départ de Chris (fonction de nouvelle partie, bhd.exe+EEB00 environ) : case 1 = couteau (id 2),
 * case 7 (cachée) = briquet (77), case 8 (cachée) = arme équipée (id 2, le couteau). « Nouvelle partie » = cases 2 à 6
 * vides et couteau en case 1 et 8. Vérifié à chaque arrivée dans une pièce ; une fois modifié, l'inventaire ne
 * correspond plus : jamais deux fois. Une partie déjà commencée n'est pas touchée. */
#define ID_COUTEAU_CHRIS 2u
/* Jill (relevé de Nefer, TestMalle, 04/12/2026) : case 1 = pistolet (3) x15, case 2 = couteau (id 1), cases 3 à 8
 * vides, case 10 (cachée) = arme équipée (le pistolet). Le couteau n'est pas en main : le remplacer ne demande aucun
 * changement d'arme. */
#define ID_COUTEAU_JILL 1u
#define ID_PISTOLET 3u

/* Arme en main (trouvé le 21/11/2026) : le personnage est créé avec le couteau en main, quel que soit l'inventaire
 * ([personnage+0x15D0] = 1 : numéro d'arme du couteau, relevé en jeu). Pour l'enlever proprement, on fait comme le jeu
 * (bhd.exe+2AA710, « demander un changement d'arme ») : [personnage+0x1D40] = numéro d'arme (0 = mains nues),
 * [+0x1D44] = munitions, puis bit 0x10 de [+0x1530]. La mise à jour du personnage, sur le fil du jeu, appelle alors
 * bhd.exe+2AC140 (changer d'arme) et baisse le bit. Personnage : bhd.exe+EC600 (__thiscall, ecx = [bhd.exe+8F2E84]). */
#define ARME_COUTEAU     1u        /* numéro d'arme du couteau en main (relevé en jeu le 21/11/2026 : +0x15D0 = 1) */
#define ADR_GEST_JOUEUR  (BASE_JEU + 0x8F2E84u)
#define ADR_GET_JOUEUR   (BASE_JEU + 0xEC600u)
static const BYTE g_get_joueur_attendu[7] = { 0xFF, 0x71, 0x24, 0xFF, 0x71, 0x20, 0xE8 };
typedef DWORD (__attribute__((thiscall)) *GetJoueur)(void *gestionnaire);
static DWORD adresse_joueur(void)
{
    DWORD gest;
    if (!lisible((void *)ADR_GET_JOUEUR, sizeof g_get_joueur_attendu, 0) ||
        memcmp((void *)ADR_GET_JOUEUR, g_get_joueur_attendu, sizeof g_get_joueur_attendu) != 0) return 0;
    if (!lisible((void *)ADR_GEST_JOUEUR, 4, 0) || !(gest = *(DWORD *)ADR_GEST_JOUEUR)) return 0;
    return ((GetJoueur)ADR_GET_JOUEUR)((void *)gest);
}
static int   g_retirer_couteau;            /* 1 : demander l'arme g_arme_cible dès que le personnage existe */
static DWORD g_retirer_depuis;
static DWORD g_arme_cible;                 /* 0 : mains nues (couteau mélangé) ; ARME_COUTEAU : couteau (« + ») */

/* Case cachée de l'arme équipée (case 8 pour Chris, case 10 pour Jill) : vidée quand on passe le personnage à mains
 * nues. */
static void vider_case_arme_equipee(void)
{
    DWORD partie, n;
    int verrou;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    if (!lisible((void *)(partie + 0x38), 10 * 8, 1) || !lisible((void *)partie, 0x20, 0) ||
        !lisible((void *)(partie + 0x5110), 4, 0)) return;
    n = *(DWORD *)(partie + 0x5110) == 1 ? 9 : 7;
    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    ((DWORD *)(partie + 0x38))[n * 2] = 0;
    ((DWORD *)(partie + 0x38))[n * 2 + 1] = 0;
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
}

static void retirer_couteau_en_main(void)
{
    DWORD gest, joueur;
    if (!g_retirer_couteau) return;
    if (GetTickCount() - g_retirer_depuis > 60000) {            /* personnage jamais trouvé : on abandonne */
        g_retirer_couteau = 0;
        journal("Couteau en main : personnage introuvable, rien n'est fait.");
        return;
    }
    if (!lisible((void *)ADR_GET_JOUEUR, sizeof g_get_joueur_attendu, 0) ||
        memcmp((void *)ADR_GET_JOUEUR, g_get_joueur_attendu, sizeof g_get_joueur_attendu) != 0) {
        g_retirer_couteau = 0;
        journal("Couteau en main : code inattendu en bhd.exe+EC600, rien n'est fait.");
        return;
    }
    if (!lisible((void *)ADR_GEST_JOUEUR, 4, 0) || !(gest = *(DWORD *)ADR_GEST_JOUEUR)) return;
    joueur = ((GetJoueur)ADR_GET_JOUEUR)((void *)gest);
    if (!joueur || !lisible((void *)(joueur + 0x1530), 4, 1) || !lisible((void *)(joueur + 0x15D0), 4, 0) ||
        !lisible((void *)(joueur + 0x1D40), 8, 1)) return;           /* pas encore créé : on réessaie */
    if (g_arme_cible == 0 && *(DWORD *)(joueur + 0x15D0) == 0) return;   /* pas encore d'arme en main : on attend */
    if (g_arme_cible != 0 && *(DWORD *)(joueur + 0x15D0) == g_arme_cible) {      /* déjà la bonne arme */
        g_retirer_couteau = 0;
        return;
    }
    if (g_arme_cible == 0) vider_case_arme_equipee();                /* rien d'équipé dans l'inventaire */
    *(volatile DWORD *)(joueur + 0x1D40) = g_arme_cible;            /* 0 : mains nues ; 1 : couteau */
    *(volatile DWORD *)(joueur + 0x1D44) = 0;
    InterlockedOr((volatile LONG *)(joueur + 0x1530), 0x10);        /* le jeu fera le changement lui-même */
    g_retirer_couteau = 0;
    journal("Arme en main : changement demande (%s).", g_arme_cible ? "couteau" : "mains nues");
}

static void preparer_inventaire_depart(void)
{
    DWORD partie, *c, i;
    int k, verrou, change_couteau = 0, jill;
    if (g_nb_inv == 0 && g_depart_id == 0) return;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    if (!lisible((void *)(partie + 0x38), 10 * 8, 1) || !lisible((void *)partie, 0x20, 0) ||
        !lisible((void *)(partie + 0x5110), 4, 0)) return;
    jill = *(DWORD *)(partie + 0x5110) == 1;
    c = (DWORD *)(partie + 0x38);
    if (jill) {                                     /* « nouvelle partie » de Jill : voir ID_COUTEAU_JILL */
        if (c[0] != ID_PISTOLET || c[1 * 2] != ID_COUTEAU_JILL || c[9 * 2] != ID_PISTOLET) return;
        for (i = 2; i < 8; i++) if (c[i * 2] != 0) return;
    } else {
        if (c[0] != ID_COUTEAU_CHRIS || c[7 * 2] != ID_COUTEAU_CHRIS) return;
        for (i = 1; i < 6; i++) if (c[i * 2] != 0) return;
    }
    for (k = 0; k < g_nb_inv; k++) if (c[g_inv[k].caseno * 2] != g_inv[k].ancien) return;

    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    for (k = 0; k < g_nb_inv; k++) {
        if (!jill && g_inv[k].caseno == 0 && g_inv[k].ancien == ID_COUTEAU_CHRIS && g_inv[k].id != ID_COUTEAU_CHRIS)
            change_couteau = 1;
        /* Jill : arme garantie = le pistolet de départ (en main) remplacé par une autre arme (05/12/2026) */
        if (jill && g_inv[k].caseno == 0 && g_inv[k].ancien == ID_PISTOLET && g_inv[k].id != ID_PISTOLET)
            change_couteau = 1;
        c[g_inv[k].caseno * 2] = g_inv[k].id;
        c[g_inv[k].caseno * 2 + 1] = g_inv[k].qte;
    }
    if (change_couteau) {                       /* plus d'arme équipée : le couteau (Chris) / pistolet (Jill) est parti */
        DWORD n = jill ? 9 : 7;
        c[n * 2] = 0; c[n * 2 + 1] = 0;
    }
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    for (k = 0; k < g_nb_inv; k++)
        journal("Inventaire de depart : case %lu, id %lu -> id %lu x%lu%s", (unsigned long)g_inv[k].caseno + 1,
                (unsigned long)g_inv[k].ancien, (unsigned long)g_inv[k].id, (unsigned long)g_inv[k].qte,
                change_couteau && g_inv[k].caseno == 0 ? " (arme equipee retiree)" : "");
    if (g_depart_id) donner_objet(g_depart_id, g_depart_qte);
    if (change_couteau) { g_arme_cible = 0; g_retirer_couteau = 1; g_retirer_depuis = GetTickCount(); }
}

/* TestMarque=1 (recherche, 09/12/2026) : la sauvegarde (biodata.bin, Blowfish) contient les 0x5088 premiers octets de
 * la structure de partie, au même endroit ; de 0x885 à 0x5088, toujours des zéros (7 emplacements + 5 copies). Pour
 * vérifier qu'un état du randomizer y survit à une sauvegarde puis un chargement : à chaque arrivée dans une pièce,
 * lit [partie+0x5000] = "RNDZ" + compteur ; l'écrit (compteur 1) s'il manque, sinon ajoute 1, et le note au journal. */
#define OFS_MARQUE 0x4F00u               /* (0x5000 : état de la partie) */
static int g_test_marque;

static void test_marque(void)
{
    static DWORD piece_vue = 0xFFFFFFFF;
    DWORD piece, partie, *m;
    if (!piece_actuelle(&piece) || piece == 0 || piece == piece_vue) return;
    piece_vue = piece;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    m = (DWORD *)(partie + OFS_MARQUE);
    if (!lisible(m, 8, 1)) return;
    if (m[0] != 0x5A444E52u) {               /* "RNDZ" */
        journal("TestMarque : piece %03lX, pas de marque (%08lX %08lX) : ecrite, compteur 1.", (unsigned long)piece,
                (unsigned long)m[0], (unsigned long)m[1]);
        m[1] = 1;
        m[0] = 0x5A444E52u;
    } else {
        journal("TestMarque : piece %03lX, marque trouvee, compteur %lu -> %lu.", (unsigned long)piece,
                (unsigned long)m[1], (unsigned long)m[1] + 1);
        m[1]++;
    }
}

static void test_donner(void)
{
    /* L'écran-titre affiche une pièce (106) en arrière-plan : on attend un CHANGEMENT de pièce (début de partie ou
     * chargement), sinon l'objet est donné à l'écran-titre puis effacé par la nouvelle partie (test du 21/11/2026). */
    static DWORD piece_vue = 0xFFFFFFFF, premiere = 0xFFFFFFFF, depuis;
    static int deja;
    DWORD piece;
    if ((g_test_donne || !g_test_donner_id) && ((g_malle_faite && g_test_malle != 2) || !g_test_malle) &&
        (g_test_malle_donne || !g_test_malle_id) && (g_test_piles_fait || !g_test_piles)) return;
    if (!piece_actuelle(&piece) || piece == 0) return;
    if (premiere == 0xFFFFFFFF) premiere = piece;
    if (piece == premiere && piece_vue == 0xFFFFFFFF) return;
    if (piece != piece_vue) { piece_vue = piece; depuis = GetTickCount(); deja = 0; return; }
    if (GetTickCount() - depuis < 4000 || deja) return;  /* pièce stable depuis 4 s : le joueur a la main */
    deja = 1;                                            /* une fois par arrivée dans une pièce */
    /* TestMalle=1 : une copie au début ; TestMalle=2 : à chaque arrivée dans une pièce (relevés en cours de partie) */
    if (g_test_malle && (!g_malle_faite || g_test_malle == 2)) {
        /* TestMalle=2 : une copie numérotée par arrivée (recherche des drapeaux de l'introduction, 18/12/2026) */
        static int n_copies;
        char nom[64];
        g_malle_faite = 1;
        if (g_test_malle == 2 && n_copies < 60) {
            _snprintf(nom, sizeof nom, "randomizer_partie_%03d_%X.bin", ++n_copies, (unsigned)piece);
            copier_partie_vers(nom);
        } else if (g_test_malle != 2) copier_partie();
    }
    /* (inventaire et malle de départ : vérifiés en continu dans la boucle de surveillance) */
    if (g_test_donner_id && !g_test_donne) { g_test_donne = 1; donner_objet(g_test_donner_id, g_test_donner_qte); }
    if (g_test_malle_id && !g_test_malle_donne) { g_test_malle_donne = 1; donner_malle(g_test_malle_id, g_test_malle_qte); }
    if (g_test_piles && !g_test_piles_fait) { g_test_piles_fait = 1; tester_piles(); }
}

static void diagnostic_periodique(void)
{
    static DWORD derniere_piece = 0xFFFFFFFF, piece_stable, depuis;
    DWORD piece;

    if (g_diagnostic) ecrire_pieges();
    while (g_diagnostic && g_file_lu < g_file_ecrit) {
        chercher_pointeurs(&g_file[g_file_lu & 15]);
        chercher_origine(&g_file[g_file_lu & 15]);
        InterlockedIncrement(&g_file_lu);
    }
    if (!piece_actuelle(&piece) || piece == 0) return;   /* 0 : chargement ou menu */
    if (piece != piece_stable) { piece_stable = piece; depuis = GetTickCount(); return; }
    /* pièce stable depuis 1,5 s et différente de la dernière traitée */
    if (piece != derniere_piece && GetTickCount() - depuis >= 1500) {
        derniere_piece = piece;
        noter_partie();
        if (g_releve) releve_piece(piece);
        if (g_diagnostic) scanner_piece(piece);
    }
}

/* ------------------------------------------------------ objets examinés (v0.9.3)
 *
 * Trouvé le 20/11/2026 (et utilisé de la même façon par le randomizer de Benn Powell sur une version plus ancienne
 * du jeu) : la fonction qui donne un objet au joueur (bhd.exe+151260) a deux chemins. Objet posé : bhd.exe+1512ED
 * (point d'arrêt DR0 ci-dessus). Objet donné sans objet posé ([esi+0x6864] == -1 : joyaux des trophées, document
 * sur le corps de Wesker…) : bhd.exe+151284 lit l'id en [esi+0x624C] et la quantité en [esi+0x6254].
 *
 * Les 4 registres de débogage sont déjà pris (ramassage + objets visibles) : on remplace donc, en mémoire seulement
 * et après le déchiffrement par la protection Steam, le premier octet de l'instruction de bhd.exe+151284
 * (mov eax,[esi+0x624C], 6 octets) par INT3. Le gestionnaire remplace l'objet si la seed le prévoit, exécute
 * lui-même l'instruction (EAX = [esi+0x624C]) et reprend juste après. Rien n'est posé si les octets ne sont pas
 * ceux attendus (autre version du jeu, autre mod). */
#define ADR_EXAMEN      (BASE_JEU + 0x151284u)
/* Aperçu (test du 20/11/2026 : objet remplacé mais aperçu noir) : au début de l'examen, bhd.exe+148ECC lit
 * [esi+0x6864] et, s'il vaut -1, bhd.exe+148ED7 appelle bhd.exe+145180 avec l'id [esi+0x624C], qui charge
 * l'aperçu arc\itemv\iNNNv.arc. Cela se passe AVANT bhd.exe+151284 : on remplace donc l'objet dès bhd.exe+148ECC
 * (mov eax,[esi+0x6864], 6 octets), sinon l'aperçu chargé est celui de l'objet d'origine et la fenêtre reste noire. */
#define ADR_APERCU      (BASE_JEU + 0x148ECCu)
static const BYTE g_examen_attendu[12] = { 0x8B, 0x86, 0x4C, 0x62, 0x00, 0x00, 0x89, 0x86, 0x44, 0x62, 0x00, 0x00 };
static const BYTE g_apercu_attendu[17] = { 0x8B, 0x86, 0x64, 0x68, 0x00, 0x00, 0x83, 0xF8, 0xFF, 0x75, 0x1F,
                                           0xFF, 0xB6, 0x4C, 0x62, 0x00, 0x00 };
static int  g_examens_voulus;               /* 1 : poser le point d'arrêt des objets examinés */
static volatile LONG g_examen_pose, g_apercu_pose;
static DWORD g_examen_fenetre, g_examen_compte;
/* Remplacement fait en avance (aperçu) : la structure, l'id d'origine et le nouvel id, pour le journal. */
static DWORD g_tot_esi, g_tot_ancien, g_tot_qte, g_tot_id;

/* Remplace (poser = 1) ou rend (poser = 0) le premier octet de l'instruction en « adr » par INT3, si les octets
 * suivants sont bien ceux attendus. */
static int poser_int3(DWORD adr, const BYTE *attendu, DWORD taille, volatile LONG *pose, int poser, const char *nom)
{
    BYTE *p = (BYTE *)adr;
    DWORD ancienne, inutile;
    BYTE voulu = poser ? 0xCC : attendu[0];
    if (!lisible(p, taille, 0)) return 0;
    if (memcmp(p + 1, attendu + 1, taille - 1) != 0 || (p[0] != 0xCC && p[0] != attendu[0])) {
        if (poser) {
            char octets[3 * 16 + 1];
            DWORD k;
            for (k = 0; k < taille && k < 16; k++) sprintf(octets + 3 * k, "%02X ", p[k]);
            octets[3 * k] = 0;
            journal("Code inattendu en %s, rien n'est pose (octets trouves : %s).", nom, octets);
        }
        return 0;
    }
    if (p[0] == voulu) { InterlockedExchange(pose, poser); return 1; }
    if (!VirtualProtect(p, 1, PAGE_EXECUTE_READWRITE, &ancienne)) return 0;
    if (poser) InterlockedExchange(pose, 1);    /* avant l'écriture : le gestionnaire doit le savoir */
    p[0] = voulu;
    VirtualProtect(p, 1, ancienne, &inutile);
    FlushInstructionCache(GetCurrentProcess(), p, 1);
    if (!poser) InterlockedExchange(pose, 0);
    return 1;
}

/* Salle des costumes (22/11/2026, DLL TestPlacard) : en entrant dans la pièce 107, le jeu (bhd.exe+A48EE) n'active
 * la porte du placard (événement 7 de la pièce, et l'objet 0xCEDCC8 en état 2) que si le personnage a déjà fini le
 * jeu ([partie]+0x5124 : bit 8 ou 9 pour Chris, 11 ou 12 pour Jill). Avec l'option, on remplace la lecture
 * (bhd.exe+A48FB : mov ecx,[ecx+0x5124]) par la valeur avec ces bits : la porte s'ouvre avec la clé, comme en
 * « Une fois de plus ». Rien n'est écrit dans la partie ni dans les données du jeu. */
/* TestRamassage=1 (recherche, 10/12/2026 : vrai nom des objets Archipelago, ramassage sans case libre) :
 * 1) chaque appel de PoserCase (bhd.exe+EF2D0, pose d'un objet dans une case) est noté une fois par endroit appelant,
 *    avec ses arguments et la pile ; 2) une fois le nom « Objet Archipelago » redirigé, DR3 surveille la lecture du
 *    pointeur redirigé (code qui lit le nom de l'objet ; même relevé que TestPlacard). */
#define ADR_POSER_CASE  (BASE_JEU + 0xEF2D0u)
/* g_poser_case_attendu : défini plus haut (PoserCase) */
static volatile LONG g_poser_case_pose;
static int g_test_ramassage;
#define MAX_POSEURS 64
static DWORD g_poseurs[MAX_POSEURS];
static volatile LONG g_nb_poseurs;

static void noter_poser_case(const CONTEXT *c)
{
    const DWORD *pile = (const DWORD *)c->Esp;
    DWORD retour, piece = 0;
    LONG i, n = g_nb_poseurs;
    char texte[400];
    int k, pos = 0, trouves = 0;
    if (!lisible(pile, 0x200, 0)) return;
    retour = pile[0];
    for (i = 0; i < n; i++) if (g_poseurs[i] == retour) return;
    if (n >= MAX_POSEURS) return;
    g_poseurs[n] = retour;
    InterlockedIncrement(&g_nb_poseurs);
    piece_actuelle(&piece);
    for (k = 5; k < 0x80 && trouves < 10; k++) {
        DWORD v = pile[k];
        if (v > BASE_JEU + 0x1000u && v < BASE_JEU + 0x880000u) {
            pos += _snprintf(texte + pos, sizeof texte - pos, " +%lX", (unsigned long)(v - BASE_JEU));
            trouves++;
        }
    }
    texte[sizeof texte - 1] = 0;
    journal("TestRamassage	PoserCase appelee depuis bhd.exe+%lX	piece=%lX	case=%lu id=%lu qte=%lu obtenu=%lu	pile :%s",
            (unsigned long)(retour - BASE_JEU), (unsigned long)piece, (unsigned long)pile[1], (unsigned long)pile[2],
            (unsigned long)pile[3], (unsigned long)pile[4], trouves ? texte : " (rien)");
}

/* TestRamassage : un accès surveillé (lecture du nom, écriture dans une case vide) -> endroit du code + pile,
 * une fois par endroit. */
#define MAX_ACCES 96
static DWORD g_acces_eip[MAX_ACCES];
static volatile LONG g_nb_acces;
static volatile LONG g_case_surveillee = -1;   /* TestRamassage=2 : case de l'inventaire surveillée (-1 : aucune) */

static void noter_acces(const CONTEXT *c, const char *quoi, DWORD adr)
{
    const DWORD *pile = (const DWORD *)c->Esp;
    DWORD piece = 0, valeur = 0;
    LONG i, n = g_nb_acces;
    char texte[400];
    int k, pos = 0, trouves = 0;
    for (i = 0; i < n; i++) if (g_acces_eip[i] == c->Eip) return;
    if (n >= MAX_ACCES) return;
    g_acces_eip[n] = c->Eip;
    InterlockedIncrement(&g_nb_acces);
    piece_actuelle(&piece);
    if (lisible((void *)adr, 4, 0)) valeur = *(DWORD *)adr;
    if (lisible(pile, 0x200, 0))
        for (k = 0; k < 0x80 && trouves < 12; k++) {
            DWORD v = pile[k];
            if (v > BASE_JEU + 0x1000u && v < BASE_JEU + 0x880000u) {
                pos += _snprintf(texte + pos, sizeof texte - pos, " +%lX", (unsigned long)(v - BASE_JEU));
                trouves++;
            }
        }
    texte[sizeof texte - 1] = 0;
    journal("TestRamassage	%s en %08lX par bhd.exe+%lX	piece=%lX	valeur=%08lX	eax=%08lX ecx=%08lX edx=%08lX esi=%08lX "
            "edi=%08lX	pile :%s", quoi, (unsigned long)adr, (unsigned long)(c->Eip - BASE_JEU), (unsigned long)piece,
            (unsigned long)valeur, (unsigned long)c->Eax, (unsigned long)c->Ecx, (unsigned long)c->Edx,
            (unsigned long)c->Esi, (unsigned long)c->Edi, trouves ? texte : " (rien)");
}

#define ADR_PLACARD     (BASE_JEU + 0xA48FBu)
static const BYTE g_placard_attendu[6] = { 0x8B, 0x89, 0x24, 0x51, 0x00, 0x00 };
static volatile LONG g_placard_pose;

/* Digicode de la Gallery (408), porte vers la Medical Room (409) : au chargement de la pièce, le jeu (bhd.exe+C1C40) teste
 * le drapeau (1, 0xA9), allumé quand le bon code est tapé (+24BD8C / +24BEEE, seuls endroits). Allumé : porte n.1 active
 * et digicode retiré ; éteint : porte coupée, digicode en place. Avec l'option, on répond « allumé » à ce test (test al,al).
 * Rien n'est écrit dans la partie : sans la seed, le digicode est comme avant. */
#define ADR_DIGICODE    (BASE_JEU + 0xC1C50u)
static const BYTE g_digicode_attendu[8] = { 0x84, 0xC0, 0x74, 0x2B, 0xE8, 0xE7, 0x13, 0x01 };
static volatile LONG g_digicode_pose;

/* Sauvetage de Rebecca (Chris) : la scène de la Courtyard Study (119) allume le drapeau (0, 0x4C) et met 9000 dans
 * [partie+0x494], qui descend ensuite. Ce temps n'est lu qu'à la première entrée dans la Small Library (206),
 * bhd.exe+AFEE1 : 3600 ou plus = scène normale (3, 0x64), moins = (3, 0x67), 0 = Rebecca morte. Avec l'option, on part
 * toujours dans la scène normale : ecx = partie, CF = 1, saut en +AFF07 (push 0 ; jbe pris). Le compteur n'est pas
 * modifié : une autre scène s'en sert aussi (+2204AE).
 * Deuxième piège, bhd.exe+A3E41 : passer de la Main Hall (106) à la Stairway Passage (31A) sans avoir vu la scène
 * déclare Rebecca morte ; avec les portes mélangées cela peut arriver très tôt : on saute ce passage. */
#define ADR_REBECCA     (BASE_JEU + 0xAFEE1u)
#define ADR_REBECCA_106 (BASE_JEU + 0xA3E41u)
static const BYTE g_rebecca_attendu[16] = { 0x8B, 0x0D, 0xC8, 0x2F, 0xCF, 0x00, 0xF3, 0x0F, 0x10, 0x89, 0x94, 0x04,
                                            0x00, 0x00, 0x0F, 0x2E };
static const BYTE g_rebecca_106_attendu[14] = { 0xA1, 0x28, 0x2F, 0xCF, 0x00, 0x83, 0xB8, 0x10, 0x51, 0x00, 0x00, 0x01,
                                                0x74, 0x67 };
static volatile LONG g_rebecca_pose, g_rebecca_106_pose;

/* « Une fois de plus » (22/11/2026) : la fonction de nouvelle partie (bhd.exe+EE840) donne à Chris, si elles sont
 * débloquées ([partie]+0x5124 bit 3 : lance-roquettes infini ; bit 4 : Samurai Edge infini), l'arme infinie en main,
 * le couteau et le Samurai Edge dans la malle, et note l'arme de départ en [partie]+0xE4714 (7 lance-roquettes,
 * 0xD Samurai Edge, 1 couteau) : le jeu ne charge que ses animations (arc\wep). Remettre le couteau après coup fait
 * planter le jeu (« Failed open file … pl00_2w01.lmt »). Avec une seed « ufp = 1 », on fait donc prendre au jeu son
 * propre chemin « couteau » (bhd.exe+EEBC6) dès bhd.exe+EEAF8 (test $0x14,[edi+0x28] : modes Survie/Invisible) :
 * départ normal, clé du placard en case 1 de la malle puis le contenu de départ. Chris seulement (Jill : EE861). */
#define ADR_NP_ARMES    (BASE_JEU + 0xEEAF8u)
#define ADR_NP_COUTEAU  (BASE_JEU + 0xEEBC6u)
#define ADR_NP_SUITE    (BASE_JEU + 0xEEB02u)   /* après « test ; jne » quand le mode est normal */
#define ADR_NP_SAUT     (BASE_JEU + 0xEEBE9u)   /* cible du jne (modes spéciaux) */
static const BYTE g_np_armes_attendu[10] = { 0xF6, 0x47, 0x28, 0x14, 0x0F, 0x85, 0xE7, 0x00, 0x00, 0x00 };
static volatile LONG g_np_armes_pose;
/* Jill (05/12/2026, relevé avec les 2 armes infinies débloquées : lance-roquettes en main, pistolet en case 2, couteau
 * et Samurai Edge dans la malle) : même fonction, chemin de Jill en bhd.exe+EE861 (même test du mode, puis bits 3 et 4
 * de [partie]+0x5124). Départ normal de Jill en EE951 (pistolet x15 en case 1, couteau en case 2, pistolet en main),
 * atteint naturellement après « push 1 » (EE876), « mov ecx,edi » (EE8EB) et « push 0xF » (EE8ED) : on fait pareil. */
#define ADR_NP_ARMES_JILL    (BASE_JEU + 0xEE861u)
#define ADR_NP_PISTOLET_JILL (BASE_JEU + 0xEE951u)
#define ADR_NP_SUITE_JILL    (BASE_JEU + 0xEE86Bu)
#define ADR_NP_SAUT_JILL     (BASE_JEU + 0xEE985u)
static const BYTE g_np_armes_jill_attendu[10] = { 0xF6, 0x47, 0x28, 0x14, 0x0F, 0x85, 0x1A, 0x01, 0x00, 0x00 };
static volatile LONG g_np_armes_jill_pose;
/* Nouvelle partie (11/12/2026, partie Archipelago de Nefer : game over sans sauvegarde, nouvelle partie, AUCUN objet
 * reçu redonné, clé de l'armure perdue). La fonction de nouvelle partie (bhd.exe+EE840, ecx = partie) remet
 * l'inventaire et la malle à neuf mais pas [partie+0x5000] : l'état du randomizer de la partie d'avant restait là
 * (ap_recus = objets déjà donnés). À son entrée, on efface donc cet état ; un chargement de sauvegarde réécrit ensuite
 * le sien. Instruction remplacée : push ebx (1 octet). */
#define ADR_NOUVELLE_PARTIE (BASE_JEU + 0xEE840u)
static const BYTE g_nouvelle_partie_attendu[7] = { 0x53, 0x8B, 0x1D, 0x90, 0x91, 0xC1, 0x00 };
static volatile LONG g_nouvelle_partie_pose, g_nouvelle_partie_vue;

/* Cachette du bar (10F, emblème doré ; Nefer, 22/12/2026, seed 553174) : poser l'emblème doré sur la cheminée de la
 * salle à manger (105) allume le drapeau (1, 0x40) (bhd.exe+1FB0B9), et l'événement de la cachette (bhd.exe+20B780)
 * ne fait alors plus rien : l'énigme est finie. Emblème doré mélangé : on peut l'avoir trouvé ailleurs et posé AVANT
 * d'ouvrir la cachette, dont l'objet restait visible mais impossible à prendre. Point d'arrêt sur le test du drapeau
 * (bhd.exe+20B798 : test al,al ; je +20B7A4) : ignoré tant que la cachette n'est pas finie, c'est-à-dire tant que
 * l'objet n'est pas pris (3, 0x87) ou que l'emblème n'y est pas posé ((3, 0x86) éteint = posé). Sans ce 2e cas, on
 * serait enfermé : la pose de l'emblème, qui rouvre le mur, passe par le même test. */
#define ADR_CACHETTE       (BASE_JEU + 0x20B798u)
#define ADR_CACHETTE_FINIE (BASE_JEU + 0x20B79Cu)
#define ADR_CACHETTE_SUITE (BASE_JEU + 0x20B7A4u)
static const BYTE g_cachette_attendu[8] = { 0x84, 0xC0, 0x74, 0x08, 0x8B, 0x06, 0x8B, 0xCE };
static volatile LONG g_cachette_pose, g_cachette_vue;

static int cachette_a_finir(void)
{
    DWORD scene, g3;
    if (!lisible((void *)ADR_SCENE, 4, 0) || !(scene = *(DWORD *)ADR_SCENE)) return 0;
    if (!lisible((void *)(scene + 0x1F8 + 0xF4), 4, 0)) return 0;
    g3 = *(DWORD *)(scene + 0x1F8 + 0xF4);                   /* drapeaux (3, 0x80) à (3, 0x9F) */
    return !(g3 & 0x80u) || (g3 & 0x40u);
}

static const Examen *chercher_examen(DWORD piece, DWORD id);
static int poser_examen(int poser)
{
    int ok = poser_int3(ADR_EXAMEN, g_examen_attendu, sizeof g_examen_attendu, &g_examen_pose, poser,
                        "bhd.exe+151284");
    /* l'aperçu ne sert qu'aux remplacements : inutile en simple relevé */
    if (!poser || (ok && g_nb_examens > 0))
        poser_int3(ADR_APERCU, g_apercu_attendu, sizeof g_apercu_attendu, &g_apercu_pose, poser, "bhd.exe+148ECC");
    if (!poser || (ok && chercher_examen(0x10F, 70)))
        poser_int3(ADR_CACHETTE, g_cachette_attendu, sizeof g_cachette_attendu, &g_cachette_pose, poser,
                   "bhd.exe+20B798");
    return ok;
}

static const Examen *chercher_examen(DWORD piece, DWORD id)
{
    int i;
    for (i = 0; i < g_nb_examens; i++)
        if (g_examens[i].piece == piece && g_examens[i].ancien == id) return &g_examens[i];
    return NULL;
}

/* Écrit l'objet de la seed à la place de l'objet examiné. Archipelago : objet d'un autre joueur (id 0) = classe du
 * logo x1 (nom « Objet Archipelago », aperçu du logo), retirée de l'inventaire une fois prise ; lieu envoyé à la prise. */
static void donner_examen(DWORD esi, DWORD piece, const Examen *e)
{
    DWORD id = e->id, qte = e->qte;
    int logo = 0;
    if (g_ap && !id) { id = g_modeles_perso[3].classe; qte = 1; logo = 1; }
    *(volatile DWORD *)(esi + 0x624C) = id;
    *(volatile DWORD *)(esi + 0x6254) = qte;
    if (g_ap && e->lieu) ap_examen_attendre(piece, e, id, logo);
    if (logo && e->lieu) ap_preparer_nom(piece, e->lieu, e->ancien, 0);     /* vrai nom de l'objet (31/12/2026) */
}

/* bhd.exe+148ECC : objet donné sans objet posé ([esi+0x6864] == -1), avant le chargement de son aperçu. */
static void remplacer_avant_apercu(DWORD esi)
{
    DWORD piece = 0, id;
    const Examen *e;
    if (!lisible((void *)(esi + 0x624C), 12, 1)) return;
    id = *(DWORD *)(esi + 0x624C);
    if (esi == g_tot_esi && id == g_tot_id) return;          /* déjà remplacé (pas deux fois : échanges A <-> B) */
    piece_actuelle(&piece);
    e = chercher_examen(piece, id);
    if (!e) return;
    g_tot_esi = esi;
    g_tot_ancien = id;
    g_tot_qte = *(DWORD *)(esi + 0x6254);
    donner_examen(esi, piece, e);
    g_tot_id = *(DWORD *)(esi + 0x624C);
}

static void traiter_examen(DWORD esi)
{
    DWORD piece = 0, id, qte, maintenant = GetTickCount();
    const Examen *e;
    if (!lisible((void *)(esi + 0x624C), 12, 1)) return;
    if (maintenant - g_examen_fenetre > 2000) { g_examen_fenetre = maintenant; g_examen_compte = 0; }
    if (++g_examen_compte > 30) {                        /* même garde-fou que pour le ramassage */
        if (!g_coupe) {
            InterlockedExchange(&g_coupe, 1);
            journal("GARDE-FOU : trop d'objets examines, randomizer coupe. Recharge ta sauvegarde.");
        }
        return;
    }
    id = *(DWORD *)(esi + 0x624C);
    qte = *(DWORD *)(esi + 0x6254);
    piece_actuelle(&piece);
    if (esi == g_tot_esi && id == g_tot_id) {             /* remplacé dès le début de l'examen (aperçu) */
        g_tot_esi = 0;
        journal("Objet examine\tpiece=%X\tid=%lu\tqte=%lu\tremplace par id %lu (quantite %lu)",
                piece, (unsigned long)g_tot_ancien, (unsigned long)g_tot_qte, (unsigned long)id, (unsigned long)qte);
        return;
    }
    e = chercher_examen(piece, id);
    if (e) {
        donner_examen(esi, piece, e);
        journal("Objet examine\tpiece=%X\tid=%lu\tqte=%lu\tremplace par id %lu (quantite %lu, sans apercu)",
                piece, (unsigned long)id, (unsigned long)qte, (unsigned long)e->id, (unsigned long)e->qte);
        return;
    }
    if (g_messages < 500) {
        g_messages++;
        journal("Objet examine\tpiece=%X\tid=%lu\tqte=%lu", piece, (unsigned long)id, (unsigned long)qte);
    }
}

/* ------------------------------------------------ malle à distance (Archipelago, 09/12/2026)
 *
 * Les objets reçus vont dans la malle ; sans clé, aucune pièce à malle n'est accessible au début (100 et 118 sont
 * fermées). En mode Archipelago, une touche dédiée ouvre donc la malle n'importe où, jusqu'à la première pièce qui
 * contient une vraie malle : coupé alors pour toute la partie (drapeau de l'état de la partie, sauvegardé).
 * Relevés du 09/12/2026 (TestPlacard / TestMenuMalle) :
 *  - bhd.exe+144DA0 ouvre l'écran d'état ; arg1 = genre (1 inventaire, 4 carte, 5 malle). Une vraie malle l'appelle
 *    via bhd.exe+F6F60 avec ecx = [0xCF30D8] et (5, 0, 0, 0, 0, 1) (bhd.exe+294765) ; essai : l'inventaire changé
 *    en malle partout, dépôt et retrait corrects.
 *  - bhd.exe+8AA80 = machine d'états du jeu ([edi+0x2CC], 4 = jeu normal). En bhd.exe+8B128, toutes les conditions
 *    des menus sont passées et aucun bouton de menu n'est pressé ; la carte s'ouvre en bhd.exe+8B232 : push
 *    (1,0,0,0,0,4), puis bhd.exe+8B23E : appel, état 6 (écran ouvert, retour à l'état précédent à la fermeture).
 *    On fait pareil avec le genre 5 : INT3 en bhd.exe+8B128 (mov esi,[0xCF2F28]) posé seulement à la demande.
 *  - bhd.exe+2947D0 = mise à jour de l'objet malle (vtable 0xC5AA14 + 0x90, puis bhd.exe+294840) : appelée à chaque
 *    image dans une pièce qui a une malle, et seulement là. INT3 sur son « push esi ». */
#define ADR_MALLE_ETAT4   (BASE_JEU + 0x8B128u)
#define ADR_MALLE_APPEL   (BASE_JEU + 0x8B23Eu)
#define ADR_MALLE_OBJET   (BASE_JEU + 0x2947D0u)
#define ETAT_MALLE_COUPEE 0x4u          /* malle à distance coupée : une vraie malle a été trouvée */
#define ETAT_MALLE_DITE   0x10u         /* touche de la malle à distance déjà rappelée dans cette partie (portes aléatoires) */
static const BYTE g_malle_etat4_attendu[6] = { 0x8B, 0x35, 0x28, 0x2F, 0xCF, 0x00 };
static const BYTE g_malle_objet_attendu[8] = { 0x56, 0x8B, 0xF1, 0xE8, 0x98, 0xE4, 0xDC, 0xFF };
static volatile LONG g_malle_etat4_pose, g_malle_objet_pose;
static volatile LONG g_malle_demande;   /* GetTickCount() de la demande, 0 sinon */
static volatile LONG g_malle_vue;       /* une vraie malle a été vue (gestionnaire -> surveillance) */
static volatile LONG g_malle_ouverte;   /* la malle a été ouverte (pour le journal) */
int g_touche_malle = 0x42;       /* B (ToucheMalle, code de touche Windows ; F5 est pris par BHD Tool) */
static int g_boutons_malle = 0xC0;      /* L3 + R3 (BoutonsMalle, masque XInput) */
/* MalleDev=1 (tests, 18/12/2026) : la malle à distance marche partout et tout le temps, en solo comme en Archipelago,
 * avec ou sans seed, jamais coupée. */
static int g_malle_dev;

/* Ouverte seulement après le premier objet Archipelago reçu (idée de Jojo, 09/12/2026 : pas de malle à distance pour
 * « tricher » avant d'en avoir besoin), et jusqu'à la première vraie malle. */
/* Fin de partie (Archipelago, 09/12/2026) : bhd.exe+132650 prépare l'écran des résultats (uBhdGUI_Result, vtable
 * bhd.exe+8385B4 -> +132340 -> +132650), qui n'apparaît qu'après une fin du jeu ; c'est là que le jeu marque la
 * partie finie pour Chris / Jill (bhd.exe+63FE0, bits de [partie]+0x5124) et débloque les récompenses. INT3 sur son
 * « push ebp » (seed Archipelago seulement) : on écrit randomizer_ap_fin.txt (la graine), le client prévient le
 * serveur (but atteint). */
#define ADR_RESULTATS (BASE_JEU + 0x132650u)
static const BYTE g_resultats_attendu[9] = { 0x55, 0x8B, 0xEC, 0x83, 0xE4, 0xF0, 0x83, 0xEC, 0x18 };
static volatile LONG g_resultats_pose, g_fin_vue;

static void ap_noter_fin(void)
{
    char chemin[MAX_PATH];
    FILE *f;
    if (!InterlockedExchange(&g_fin_vue, 0)) return;
    if (!g_ap || g_coupe || !bonne_difficulte()) return;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_fin.txt", g_dossier);
    f = fopen(chemin, "wb");
    if (f) {
        fprintf(f, "%ld\n", g_graine);
        fclose(f);
    }
    journal("Archipelago : fin du jeu (ecran des resultats) : but atteint, note pour le client.");
}

static int malle_distance_possible(void)
{
    EtatPartie *e;
    if (g_malle_dev) return !g_coupe;
    if (!(g_ap || g_malle_partout) || g_coupe || !bonne_difficulte()) return 0;
    e = etat_partie(0);
    if (!g_ap) return !e || !(e->drapeaux & ETAT_MALLE_COUPEE);        /* portes aléatoires, en solo */
    return e && e->ap_recus > 0 && !(e->drapeaux & ETAT_MALLE_COUPEE);
}

/* Appelé à chaque lecture de la manette par le jeu (et 4 fois par seconde en secours) : front montant de la touche. */
static void vie_touche(void);
static void malle_touche(WORD boutons, int manette)
{
    static int avant_clavier, avant_manette;
    int clavier = 0, appui = 0;
    DWORD pid = 0;
    if (manette) vie_touche();
    if (!g_ap && !g_malle_dev && !g_malle_partout) return;
    if (interface_clavier_bloque()) return;          /* menu de réglages ouvert */
    if (manette) {
        int b = g_boutons_malle && (boutons & g_boutons_malle) == g_boutons_malle;
        if (b && !avant_manette) appui = 1;
        avant_manette = b;
    }
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    if (pid == GetCurrentProcessId() && g_touche_malle)
        clavier = (GetAsyncKeyState(g_touche_malle) & 0x8000) != 0;
    if (clavier && !avant_clavier) appui = 1;
    avant_clavier = clavier;
    if (!appui || g_malle_demande) return;
    if (!malle_distance_possible()) return;
    InterlockedExchange(&g_malle_demande, (LONG)(GetTickCount() | 1));
    poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 1,
               "bhd.exe+8B128");
}

/* ------------------------------------------------ sauvegarder n'importe où (Jojo, 31/12/2026)
 *
 * Méthode du BhdTool d'Eleval (github.com/eleval/BhdTool, GPL v3, SaveTool.cpp) : lancer l'événement de la machine à écrire (15, 0x42)
 * sans machine à écrire. Ici, à partir du menu en jeu, au même endroit que la malle à distance (ADR_MALLE_ETAT4 : jeu normal,
 * aucun écran ouvert, ni porte ni scène), et sans ruban encreur : son retrait, puis son retour si le joueur annule, sont sautés.
 *   Vidage : appel de l'événement +6B5FB..+6B624 ; ruban retiré +9088D -> +908DC, rendu +9084A -> +90869 ; nom de la pièce dans la
 *   liste des sauvegardes +90D02 (0xD = « pas de données » hors des pièces à machine : 1, la salle à manger, comme le BhdTool).
 * Tout est cherché par motif et vérifié ; un seul endroit inattendu, et le bouton répond « impossible ». Les points d'arrêt ne
 * sont posés que pendant notre sauvegarde. */
static DWORD chercher_code(const BYTE *motif, DWORD n);
static const BYTE g_sv_evt_motif[15] = { 0x8B, 0x0D, 0xC8, 0x2F, 0xCF, 0x00, 0x6A, 0x00, 0x6A, 0x01, 0x6A, 0x42, 0x6A, 0x0F, 0xE8 };
static const BYTE g_sv_fin_motif[9] = { 0x8B, 0x0D, 0x28, 0x2F, 0xCF, 0x00, 0x6A, 0x05, 0xE8 };
static const BYTE g_sv_ruban_motif[18] = { 0x83, 0x7C, 0x24, 0x08, 0x09, 0x74, 0x64, 0x8B, 0x0D, 0x28, 0x2F, 0xCF, 0x00, 0x6A, 0x00, 0x6A, 0x44, 0xE8 };
static const BYTE g_sv_ruban_apres[9] = { 0x8B, 0x0D, 0x28, 0x2F, 0xCF, 0x00, 0x6A, 0x01, 0xE8 };
static const BYTE g_sv_rendu_motif[17] = { 0x83, 0x7C, 0x24, 0x0C, 0x03, 0x74, 0x2C, 0x8B, 0x0D, 0x28, 0x2F, 0xCF, 0x00, 0x6A, 0x01, 0xFF, 0xB6 };
static const BYTE g_sv_rendu_apres[9] = { 0x8B, 0x0D, 0x28, 0x2F, 0xCF, 0x00, 0x6A, 0xFF, 0xE8 };
static const BYTE g_sv_nom_motif[10] = { 0x8D, 0x0C, 0x8D, 0x09, 0x00, 0x00, 0x00, 0x0F, 0x44, 0xC8 };
static DWORD g_sv_evt, g_sv_drapeau, g_sv_ruban, g_sv_rendu, g_sv_nom;  /* adresses dans le jeu ; g_sv_nom = 0 : le BhdTool s'en charge */
static BYTE g_sv_nom_octets[9];
static volatile LONG g_sv_ruban_pose, g_sv_rendu_pose, g_sv_nom_pose;
static volatile LONG g_sv_demande;                    /* heure de la demande ; 0 : aucune */
static volatile LONG g_sv_lancee;                     /* heure du lancement ; 0 : pas de sauvegarde à nous en cours */
static volatile LONG g_sv_ruban_vu;
static volatile LONG g_sv_finie;                      /* heure du retour au jeu normal après la sauvegarde ; 0 : pas encore */

static int sauver_preparer(void)                      /* une fois ; 1 : tout est là */
{
    static int etat;
    DWORD a, b;
    if (etat) return etat > 0;
    etat = -1;
    a = chercher_code(g_sv_evt_motif, sizeof g_sv_evt_motif);
    if (!a || memcmp((void *)(a + 0x1C), g_sv_fin_motif, sizeof g_sv_fin_motif) != 0) { journal("Sauvegarde partout : evenement introuvable."); return 0; }
    g_sv_evt = a + 19 + *(DWORD *)(a + 15);
    g_sv_drapeau = a + 0x1C + 13 + *(DWORD *)(a + 0x1C + 9);
    a = chercher_code(g_sv_ruban_motif, sizeof g_sv_ruban_motif);
    b = chercher_code(g_sv_rendu_motif, sizeof g_sv_rendu_motif);
    if (!a || !b || memcmp((void *)(a + 7 + 0x4F), g_sv_ruban_apres, sizeof g_sv_ruban_apres) != 0 ||
        memcmp((void *)(b + 7 + 0x1F), g_sv_rendu_apres, sizeof g_sv_rendu_apres) != 0) { journal("Sauvegarde partout : code du ruban introuvable."); return 0; }
    g_sv_ruban = a + 7;
    g_sv_rendu = b + 7;
    a = chercher_code(g_sv_nom_motif, sizeof g_sv_nom_motif);
    if (!a || !lisible((void *)(a + 10), 16, 0)) { journal("Sauvegarde partout : nom de la piece introuvable."); return 0; }
    a += 10;
    memcpy(g_sv_nom_octets, (void *)a, 9);
    if (g_sv_nom_octets[0] == 0xE9) g_sv_nom = 0;     /* correction du BhdTool déjà en place */
    else if (g_sv_nom_octets[0] == 0x89 && g_sv_nom_octets[1] == 0x4E && g_sv_nom_octets[3] == 0x8B) g_sv_nom = a;      /* mov [esi+n],ecx */
    else {
        journal("Sauvegarde partout : code inattendu au nom de la piece (%02X %02X %02X %02X).", g_sv_nom_octets[0], g_sv_nom_octets[1],
                g_sv_nom_octets[2], g_sv_nom_octets[3]);
        return 0;
    }
    journal("Sauvegarde partout : prete (evenement bhd.exe+%lX, ruban +%lX, nom %s).", (unsigned long)(g_sv_evt - BASE_JEU),
            (unsigned long)(g_sv_ruban - BASE_JEU), g_sv_nom ? "corrige ici" : "corrige par le BhdTool");
    etat = 1;
    return 1;
}

static int sauver_points(int poser)
{
    int ok = poser_int3(g_sv_ruban, g_sv_ruban_motif + 7, 6, &g_sv_ruban_pose, poser, "ruban encreur");
    ok &= poser_int3(g_sv_rendu, g_sv_rendu_motif + 7, 6, &g_sv_rendu_pose, poser, "retour du ruban");
    if (g_sv_nom) ok &= poser_int3(g_sv_nom, g_sv_nom_octets, 9, &g_sv_nom_pose, poser, "nom de la sauvegarde");
    return ok;
}

static int sauver_demander(void)                      /* menu en jeu, fil du dessin */
{
    DWORD piece = 0;
    if (g_coupe || hors_partie() || !piece_actuelle(&piece) || !piece || !adresse_joueur()) return 1;
    if (g_sv_demande) return 0;
    if (!sauver_preparer()) return 1;
    if (!poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 1, "bhd.exe+8B128")) return 1;
    InterlockedExchange(&g_sv_demande, (LONG)(GetTickCount() | 1));
    return 0;
}

DWORD g_sv_suite;
void __attribute__((used, cdecl)) sauver_lancer(void)     /* fil du jeu, à la place de l'instruction bhd.exe+8B128 */
{
    typedef int (__attribute__((thiscall)) *Evenement)(DWORD, DWORD, DWORD, DWORD, DWORD);
    typedef void (__attribute__((thiscall)) *Drapeau)(DWORD, DWORD);
    ((Evenement)g_sv_evt)(*(DWORD *)ADR_SCENE, 15, 0x42, 1, 0);
    ((Drapeau)g_sv_drapeau)(*(DWORD *)ADR_PTR_PARTIE, 5);
}
void sauver_entree(void);
__asm__(".globl _sauver_entree\n_sauver_entree:\n\tpushal\n\tcall _sauver_lancer\n\tpopal\n\tmovl 0xCF2F28, %esi\n\tjmp *_g_sv_suite\n");

static void sauver_tour(void)                         /* surveillance, 4 fois par seconde */
{
    static int dit;
    DWORD t = GetTickCount();
    if (g_sv_demande && t - (DWORD)g_sv_demande > 10000) {
        InterlockedExchange(&g_sv_demande, 0);
        journal("Sauvegarde partout : jeu occupe pendant 10 secondes, demande annulee.");
        interface_message("sauver_attente");
    } else if (g_sv_demande && !g_malle_etat4_pose)     /* retiré par une demande de malle abandonnée */
        poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 1, "bhd.exe+8B128");
    if (!g_sv_lancee) { dit = 0; return; }
    if (!dit) { dit = 1; journal("Sauvegarde partout : menu de sauvegarde demande."); }
    /* Fini : le jeu est revenu à l'état normal depuis 2 secondes (le retour du ruban, à l'annulation, est passé). Tant que l'endroit du
     * ruban n'a pas été vu, le jeu attend peut-être encore la réponse à sa question : on laisse 2 minutes. */
    if (g_sv_finie) {
        if (t - (DWORD)g_sv_finie < 2000) return;
        sauver_points(0);
        InterlockedExchange(&g_sv_lancee, 0);
        InterlockedExchange(&g_sv_finie, 0);
        journal("Sauvegarde partout : terminee (%s).", g_sv_ruban_vu ? "aucun ruban utilise" : "menu jamais arrive au ruban");
    } else if (t - (DWORD)g_sv_lancee > 3000 && !g_malle_etat4_pose)
        poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 1, "bhd.exe+8B128");
}

/* TestVie=1 (recherche DeathLink, 11/12/2026) : à chaque appui sur F7 (jeu au premier plan), copie la structure du
 * personnage (0x8000 octets) et la structure de partie dans randomizer_joueur_N.bin / randomizer_partie_N.bin, pour
 * trouver hors du jeu où est la vie (pleine santé, après un coup, après une herbe). Fichiers personnels, jamais
 * publiés. */
static int g_test_vie;
static volatile LONG g_vie_demande;      /* F7 vu (à chaque lecture des touches) : copie faite par la surveillance */
static volatile LONG g_tuer_demande;     /* F8 vu (TestVie) : vie mise à 0 par la surveillance (essai DeathLink) */
static volatile LONG g_suicide_demande;  /* F9 vu (TestVie) : mort comme tué par un ennemi (envoyée en DeathLink) */
static void vie_touche(void)
{
    static int avant, avant8, avant9;
    DWORD pid = 0;
    int appui, appui8, appui9;
    if (!g_test_vie) return;
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    appui = pid == GetCurrentProcessId() && (GetAsyncKeyState(VK_F7) & 0x8000);
    appui8 = pid == GetCurrentProcessId() && (GetAsyncKeyState(VK_F8) & 0x8000);
    if (appui && !avant) InterlockedExchange(&g_vie_demande, 1);
    appui9 = pid == GetCurrentProcessId() && (GetAsyncKeyState(VK_F9) & 0x8000);
    if (appui8 && !avant8) InterlockedExchange(&g_tuer_demande, 1);
    if (appui9 && !avant9) InterlockedExchange(&g_suicide_demande, 1);
    avant = appui;
    avant8 = appui8;
    avant9 = appui9;
}

/* Vie du personnage (relevé TestVie de Jojo, 11/12/2026, Jill : 960 -> 472 après des coups -> 712 après une herbe
 * verte) : [personnage+0x13BC] = vie actuelle, [personnage+0x13C0] = vie maximale (960 pour Jill). Surveillance 4 fois
 * par seconde : la vie qui passe de plus de 0 à 0 ou moins, sur le même personnage, = mort du joueur. */
#define VIE_ACTUELLE 0x13BC
#define VIE_MAX      0x13C0
/* État du personnage (bhd.exe+281190 = « changer d'état » : [+0x1430] état, [+0x1434..+0x143C] détails). Après un
 * coup, le jeu fait : vie > 0 -> état (1, 0xA, 4, 0) (retour à la normale), sinon état (3, 0, 0, 0) = MORT, avec
 * l'animation (bhd.exe+177D22, 178366, 1785AF…). 1 = normal (le joueur a la main). */
#define ETAT_PERSO   0x1430
static volatile LONG g_tuer_attente;    /* mort demandée, en attente que le personnage soit dans l'état normal */
/* Mort reçue dans un menu, une malle ou une porte (Jojo, 31/12/2026) : la vie tombait à 0 sans l'animation, et le joueur
 * bougeait encore. La mort est maintenant donnée par le jeu lui-même, au même endroit que la malle à distance
 * (ADR_MALLE_ETAT4) : jeu normal, aucun écran ouvert, pas de porte ni de scène ; et après TUER_CALME ms de suite dans
 * cet état, dans la même pièce. */
#define TUER_CALME 1000
static volatile LONG g_tuer_fait;       /* mort donnée (gestionnaire -> surveillance) */
static DWORD g_tuer_depuis, g_tuer_vu, g_tuer_piece;
static int tuer_joueur(DWORD j);
static void tuer_si_calme(void)                       /* gestionnaire d'exceptions, une fois par image */
{
    DWORD j = adresse_joueur(), piece = 0, t = GetTickCount();
    piece_actuelle(&piece);
    if (!g_tuer_depuis || piece != g_tuer_piece || t - g_tuer_vu > 250) { g_tuer_depuis = t | 1; g_tuer_piece = piece; }
    g_tuer_vu = t;
    if (t - g_tuer_depuis < TUER_CALME || g_coupe || !j || !lisible((void *)(j + VIE_ACTUELLE), 8, 1)) return;
    if (*(LONG *)(j + VIE_ACTUELLE) <= 0) return;
    InterlockedExchange(&g_tuer_fait, 1);             /* avant : la surveillance ne doit pas y voir une mort à envoyer */
    if (!tuer_joueur(j)) { InterlockedExchange(&g_tuer_fait, 0); return; }
    InterlockedExchange(&g_tuer_attente, 0);
    g_tuer_depuis = 0;
}
static int tuer_joueur(DWORD j)
{
    DWORD *e = (DWORD *)(j + ETAT_PERSO);
    if (!lisible(e, 16, 1) || e[0] != 1) return 0;        /* pas pendant une porte, une scène, un coup… */
    *(LONG *)(j + VIE_ACTUELLE) = 0;
    e[1] = 0;
    e[2] = 0;
    e[3] = 0;
    InterlockedExchange((LONG *)&e[0], 3);
    return 1;
}
static DWORD g_vie_adr;
static LONG  g_vie_avant;
/* DeathLink (11/12/2026), échange avec le client Archipelago de l'appli par deux fichiers du dossier du jeu :
 *   - randomizer_ap_morts.txt (écrit ici) : une ligne par mort du joueur ; le client prévient les autres joueurs ;
 *   - randomizer_ap_tuer.txt (écrit par le client) : une ligne par mort d'un autre joueur (son nom) ; le personnage
 *     meurt dès qu'il est dans l'état normal. Les lignes déjà là au lancement du jeu sont ignorées. */
static LONG g_pos_tuer = -1;
static void deathlink_lire(void)
{
    char chemin[MAX_PATH], tampon[512];
    HANDLE f;
    DWORD taille, lu = 0;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_tuer.txt", g_dossier);
    f = CreateFileA(chemin, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL, OPEN_EXISTING,
                    FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) { if (g_pos_tuer < 0) g_pos_tuer = 0; return; }
    taille = GetFileSize(f, NULL);
    if (g_pos_tuer < 0 || taille < (DWORD)g_pos_tuer) g_pos_tuer = (LONG)taille;   /* anciennes : ignorées */
    else if (taille > (DWORD)g_pos_tuer) {
        DWORD a_lire = taille - (DWORD)g_pos_tuer;
        if (a_lire >= sizeof tampon) {            /* beaucoup d'un coup : seule la fin compte */
            g_pos_tuer = (LONG)(taille - (sizeof tampon - 1));
            a_lire = sizeof tampon - 1;
        }
        SetFilePointer(f, g_pos_tuer, NULL, FILE_BEGIN);
        if (ReadFile(f, tampon, a_lire, &lu, NULL) && lu) {
            char *fin, *debut;
            tampon[lu] = 0;
            g_pos_tuer += (LONG)lu;
            fin = tampon + lu;
            while (fin > tampon && (fin[-1] == '\n' || fin[-1] == '\r')) *--fin = 0;
            debut = fin;
            while (debut > tampon && debut[-1] != '\n') debut--;
            journal("DeathLink recu (%s) : le personnage va mourir.", debut);
            InterlockedExchange(&g_tuer_attente, (LONG)(GetTickCount() | 1));
        }
    }
    CloseHandle(f);
}

static void deathlink_noter_mort(void)
{
    char chemin[MAX_PATH], ligne[32];
    HANDLE f;
    DWORD ecrit;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_morts.txt", g_dossier);
    f = CreateFileA(chemin, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_ALWAYS,
                    FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) return;
    _snprintf(ligne, sizeof ligne, "mort %lu\r\n", (unsigned long)GetTickCount());
    WriteFile(f, ligne, (DWORD)strlen(ligne), &ecrit, NULL);
    CloseHandle(f);
}

static void surveiller_vie(void)
{
    DWORD j;
    LONG vie, max;
    if (g_coupe || !bonne_difficulte()) { g_vie_adr = 0; return; }
    if (g_ap) deathlink_lire();
    j = adresse_joueur();
    if (!j || !lisible((void *)(j + VIE_ACTUELLE), 8, 1)) { g_vie_adr = 0; return; }
    vie = *(LONG *)(j + VIE_ACTUELLE);
    max = *(LONG *)(j + VIE_MAX);
    if (max <= 0 || max > 10000) { g_vie_adr = 0; return; }
    if (InterlockedExchange(&g_tuer_demande, 0)) {
        journal("TestVie : F8, vie %ld/%ld, etat %lu %lu %lu %lu : mort demandee.", (long)vie, (long)max,
                (unsigned long)((DWORD *)(j + ETAT_PERSO))[0], (unsigned long)((DWORD *)(j + ETAT_PERSO))[1],
                (unsigned long)((DWORD *)(j + ETAT_PERSO))[2], (unsigned long)((DWORD *)(j + ETAT_PERSO))[3]);
        InterlockedExchange(&g_tuer_attente, (LONG)(GetTickCount() | 1));
    }
    if (InterlockedExchange(&g_suicide_demande, 0) && tuer_joueur(j)) {
        journal("TestVie : F9, mort comme tuee par un ennemi.");
        return;                              /* g_vie_avant garde la vie d'avant : la mort sera détectée */
    }
    if (vie <= 0 && g_tuer_fait) {
        InterlockedExchange(&g_tuer_fait, 0);
        journal("Mort envoyee au personnage (vie 0, etat 3).");
        g_vie_avant = 0;                         /* pas de « mort du joueur detectee » pour une mort reçue */
        g_vie_adr = j;
        return;
    }
    if (g_tuer_attente && vie <= 0) InterlockedExchange(&g_tuer_attente, 0);   /* déjà mort : rien à faire */
    if (g_tuer_attente && !g_malle_etat4_pose)
        poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 1,
                   "bhd.exe+8B128");
    if (j == g_vie_adr && g_vie_avant > 0 && vie <= 0) {
        journal("Mort du joueur detectee (vie %ld -> %ld sur %ld)%s.", (long)g_vie_avant, (long)vie, (long)max,
                g_ap ? " : envoyee au client Archipelago (DeathLink)" : "");
        if (g_ap) deathlink_noter_mort();
    }
    g_vie_adr = j;
    g_vie_avant = vie;
}
static void copier_zone(DWORD adr, DWORD taille, const char *nom)
{
    static BYTE tampon[4096];
    char chemin[MAX_PATH];
    DWORD a, ecrit, illisibles = 0;
    HANDLE f;
    _snprintf(chemin, MAX_PATH, "%s%s", g_dossier, nom);
    f = CreateFileA(chemin, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) return;
    for (a = 0; a < taille; a += sizeof tampon) {
        if (!copier(adr + a, tampon, sizeof tampon)) { memset(tampon, 0, sizeof tampon); illisibles++; }
        WriteFile(f, tampon, sizeof tampon, &ecrit, NULL);
    }
    CloseHandle(f);
    journal("Copie : %08lX copie dans %s (%lu page(s) illisible(s)).", (unsigned long)adr, nom,
            (unsigned long)illisibles);
}
static void test_vie_touche(void)
{
    static int n;
    DWORD joueur;
    char nom[64];
    if (!g_test_vie) return;
    vie_touche();
    if (InterlockedExchange(&g_vie_demande, 0) && n < 9) {
        n++;
        joueur = adresse_joueur();
        journal("TestVie : releve %d, personnage en %08lX.", n, (unsigned long)joueur);
        if (joueur) {
            _snprintf(nom, sizeof nom, "randomizer_joueur_%d.bin", n);
            copier_zone(joueur, 0x8000, nom);
        }
        _snprintf(nom, sizeof nom, "randomizer_partie_%d.bin", n);
        copier_partie_vers(nom);
    }
}

/* TestEnnemis=1 (recherche, 17/12/2026) : préparer la randomisation des ennemis et des portes. Rien n'est modifié dans
 * le jeu, tout va dans le journal :
 *   - « Passage » à chaque changement de pièce (pièce de départ -> pièce d'arrivée) : les liaisons entre les pièces ;
 *   - à chaque arrivée (pièce stable 1,5 s) : la table des « unités » du gestionnaire du personnage
 *     ([bhd.exe+8F2E84]+0x8B0 : 64 cases de 24 octets, +0 = objet, +4 = poignée ; c'est là que bhd.exe+EC610 trouve
 *     le joueur). Hypothèse à vérifier : les ennemis y sont aussi. Chaque unité est copiée (0x2000 octets) dans
 *     randomizer_rech_NNN_PIECE_CC.bin pour chercher hors du jeu le type d'ennemi et la position ;
 *   - les entrées de la liste des événements de la pièce qui ne sont pas des objets (le relevé des objets les écarte). */
static int g_test_ennemis;
/* Début (TestEnnemis, 19/12/2026 ; d'abord F6) : « photo » de toutes les unités de la pièce (0x2000 octets chacune) dans
 * randomizer_photo_NN_PIECE_CC.bin. But : comparer le corps de Crimson couché avant l'essence, pendant qu'il se relève
 * et une fois debout, pour trouver ce qui le réveille et le faire nous-mêmes. */
static volatile LONG g_photo_auto;   /* photos demandées par le réveil (Inser), prises au tour suivant */
static void photo_unites(void)
{
    static int avant, n;
    static BYTE table[0x40 * 24];
    DWORD pid = 0, piece = 0, gest = 0, joueur;
    int appui, i, nb = 0;
    char nom[64];
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    appui = pid == GetCurrentProcessId() && (GetAsyncKeyState(VK_HOME) & 0x8001);
    if (!appui && g_photo_auto > 0 && InterlockedDecrement(&g_photo_auto) >= 0) appui = 2, avant = 0;
    if (appui && !avant && n < 40 && piece_actuelle(&piece) && copier(ADR_GEST_JOUEUR, &gest, 4) && gest &&
        copier(gest + 0x8B0, table, sizeof table)) {
        n++;
        joueur = adresse_joueur();
        for (i = 0; i < 0x40; i++) {
            const DWORD *c = (const DWORD *)(table + i * 24);
            LONG vie[2] = { 0, 0 };
            if (!c[0] || c[0] == joueur) continue;
            copier(c[0] + VIE_ACTUELLE, vie, sizeof vie);
            if (vie[1] == 100) continue;               /* x/100 : pas un ennemi (décor, porte…) */
            _snprintf(nom, sizeof nom, "randomizer_photo_%02d_%X_%02d.bin", n, (unsigned)piece, i);
            journal("Photo %d\tpiece=%X\tcase=%d\tobj=%08lX\tvie=%ld/%ld", n, (unsigned)piece, i, (unsigned long)c[0],
                    (long)vie[0], (long)vie[1]);
            copier_zone(c[0], 0x2000, nom);
            nb++;
        }
        journal("Photo %d : %d ennemi(s) copie(s) dans la piece %X.", n, nb, (unsigned)piece);
    }
    avant = appui != 0;
}

/* Réveil d'un corps de Crimson couché (recette validée en jeu le 19/12/2026, touche Inser) : il se relève, on peut le
 * viser, le blesser et le tuer. Renvoie 0 si l'unité n'est pas un corps en attente. */
static int reveiller_corps(DWORD unite)
{
    DWORD *etat = (DWORD *)(unite + 0x1430);
    if (!lisible(etat, 0x18, 1) || etat[0] != 1 || etat[1] != 7 || !(etat[5] & 0x2000)) return 0;
    etat[2] = 0;
    etat[3] = 0;
    /* essai 1 (19/12) : état 8 seul -> se relève mais invincible, le drapeau 0x2000 restait ; l'essence l'efface tout
     * de suite (photo 2 : 0x2010 -> 0x10) */
    InterlockedAnd((LONG *)&etat[5], ~0x2000L);
    /* essais 2 et 3 (19/12) : [+0x13B0] = mode de collision DEMANDÉ, [+0x13B8] = mode ACTUEL ; le jeu (bhd.exe+2815AA,
     * 281C39) charge la collision (sous-objet [+0xFC8], visée et coups) quand ils diffèrent, puis recopie. Mettre les
     * deux à 0 faisait croire au jeu que c'était déjà fait : plus jamais touchable. On ne change que le mode demandé,
     * comme l'essence (0x80000000 -> 0). [+0x1684..+0x168C] : -1, 2, 1 en flottants -> 0, comme l'essence. */
    if (lisible((void *)(unite + 0x13B0), 4, 1)) *(DWORD *)(unite + 0x13B0) = 0;
    if (lisible((void *)(unite + 0x1684), 0x0C, 1)) memset((void *)(unite + 0x1684), 0, 0x0C);
    InterlockedExchange((LONG *)&etat[1], 8);
    return 1;
}

/* ReveilCrimson=N (22/12/2026) : les corps de Crimson couchés posés par le randomizer se relèvent quand le joueur passe
 * près d'eux. N = chance sur 100, tirée à chaque visite de la pièce : un corps resté couché peut se relever la fois
 * suivante. La distance et le petit délai sont tirés aussi, pour surprendre. Jamais pendant une porte, une scène ou un
 * coup reçu (état du joueur différent de 1), ni dans les 1,5 s après l'arrivée. Le corps d'origine du Mirror Corridor
 * (214) n'est pas touché : seuls comptent les corps notés par noter_corps_pose, reconnus à leur position. */
#define MAX_CORPS_POSES 64
typedef struct { DWORD piece; float pos[3]; int tire, actif, rayon; DWORD delai, declenche; } CorpsPose;
static CorpsPose g_corps_poses[MAX_CORPS_POSES];
static volatile LONG g_nb_corps_poses;
static int g_reveil_crimson;

static void noter_corps_pose(DWORD piece, const float *pos)      /* gestionnaire d'exceptions */
{
    LONG i, n = g_nb_corps_poses;
    for (i = 0; i < n; i++)
        if (g_corps_poses[i].piece == piece && !memcmp(g_corps_poses[i].pos, pos, sizeof g_corps_poses[i].pos)) return;
    if (n >= MAX_CORPS_POSES) return;
    memset(&g_corps_poses[n], 0, sizeof g_corps_poses[n]);
    g_corps_poses[n].piece = piece;
    memcpy(g_corps_poses[n].pos, pos, sizeof g_corps_poses[n].pos);
    InterlockedExchange(&g_nb_corps_poses, n + 1);
}

static DWORD tirage(DWORD n)                          /* 0 à n - 1 */
{
    static DWORD x;
    if (!x) { LARGE_INTEGER q; QueryPerformanceCounter(&q); x = q.LowPart | 1; }
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x % n;
}

static void reveil_passage(void)
{
    static DWORD piece_vue = 0xFFFFFFFF, depuis;
    static BYTE table[0x40 * 24];
    DWORD piece, gest = 0, joueur, etat_j = 0, t = GetTickCount();
    float pj[3];
    int i, k, reste = 0;
    if (!g_reveil_crimson || !piece_actuelle(&piece)) return;
    if (piece != piece_vue) {                         /* nouvelle visite : nouveau tirage */
        piece_vue = piece;
        depuis = t;
        for (k = 0; k < g_nb_corps_poses; k++) g_corps_poses[k].tire = 0, g_corps_poses[k].declenche = 0;
        return;
    }
    for (k = 0; k < g_nb_corps_poses; k++) reste |= g_corps_poses[k].piece == piece;
    if (!reste || t - depuis < 1500) return;
    joueur = adresse_joueur();
    if (!joueur || !copier(joueur + ETAT_PERSO, &etat_j, 4) || etat_j != 1 || !copier(joueur + 0x40, pj, sizeof pj)) return;
    if (!copier(ADR_GEST_JOUEUR, &gest, 4) || !gest || !copier(gest + 0x8B0, table, sizeof table)) return;
    for (i = 0; i < 0x40; i++) {
        DWORD u = *(const DWORD *)(table + i * 24), etat[6];
        LONG vie = 0;
        float p[3], dx, dz;
        if (!u || u == joueur || !copier(u + ETAT_PERSO, etat, sizeof etat) || etat[0] != 1 || etat[1] != 7 ||
            !(etat[5] & 0x2000) || !copier(u + VIE_ACTUELLE, &vie, 4) || vie <= 0 || !copier(u + 0x40, p, sizeof p)) continue;
        for (k = 0; k < g_nb_corps_poses; k++) {
            CorpsPose *c = &g_corps_poses[k];
            if (c->piece != piece) continue;
            dx = p[0] - c->pos[0];
            dz = p[2] - c->pos[2];
            if (dx * dx + dz * dz > 50.0f * 50.0f) continue;     /* pas ce corps */
            if (!c->tire) {
                c->tire = 1;
                c->actif = (int)tirage(100) < g_reveil_crimson;
                c->rayon = 150 + (int)tirage(151);               /* 150 à 300 : le corps mesure environ 180 */
                c->delai = tirage(1500);
                journal("Crimson couche, piece %X : %s (distance %d, delai %lu ms).", (unsigned)piece,
                        c->actif ? "se relevera au passage du joueur" : "reste couche cette fois", c->rayon,
                        (unsigned long)c->delai);
            }
            if (!c->actif) break;
            dx = pj[0] - p[0];
            dz = pj[2] - p[2];
            if (!c->declenche) {
                float dy = pj[1] - p[1];
                if (dx * dx + dz * dz > (float)c->rayon * (float)c->rayon || dy > 100.0f || dy < -100.0f) break;
                c->declenche = t | 1;                            /* passé assez près : le délai commence */
            }
            if ((LONG)(t - c->declenche) < (LONG)c->delai) break;
            if (reveiller_corps(u))
                journal("Crimson couche, piece %X : reveille par le passage du joueur.", (unsigned)piece);
            break;
        }
    }
}

/* Inser (TestEnnemis, 19/12/2026 ; d'abord F5, mais F5 ouvre le BhdTool) : réveille les corps de Crimson couchés de la pièce. Photos du corps de l'Elevator
 * Corridor (lot 7) : couché = état [+0x1430..] (1, 7, 1, 0) avec le drapeau 0x2000 de [+0x1444] ; à l'essence le jeu
 * le passe à (1, 8, 0, 0) (bhd.exe+179B15 : appel de « changer d'état » bhd.exe+281190) puis il se relève (le
 * drapeau 0x2000 tombe) et poursuit le joueur (1, 0xB). On écrit le même état que le jeu. */
static void reveil_touche(void)
{
    static int avant;
    static BYTE table[0x40 * 24];
    DWORD pid = 0, piece = 0, gest = 0, joueur;
    int appui, i, nb = 0;
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    appui = pid == GetCurrentProcessId() && (GetAsyncKeyState(VK_INSERT) & 0x8001);
    if (appui && !avant && piece_actuelle(&piece) && copier(ADR_GEST_JOUEUR, &gest, 4) && gest &&
        copier(gest + 0x8B0, table, sizeof table)) {
        joueur = adresse_joueur();
        for (i = 0; i < 0x40; i++) {
            const DWORD *c = (const DWORD *)(table + i * 24);
            DWORD *etat;
            LONG vie[2] = { 0, 0 };
            if (!c[0] || c[0] == joueur || !copier(c[0] + VIE_ACTUELLE, vie, sizeof vie) || vie[0] <= 0) continue;
            etat = (DWORD *)(c[0] + 0x1430);
            if (!lisible(etat, 0x18, 1)) continue;
            journal("Reveil : piece %X, case %d, etat %lX,%lX,%lX,%lX, drapeaux %08lX%s", (unsigned)piece, i,
                    (unsigned long)etat[0], (unsigned long)etat[1], (unsigned long)etat[2], (unsigned long)etat[3],
                    (unsigned long)etat[5], etat[0] == 1 && etat[1] == 7 && (etat[5] & 0x2000) ? " -> reveille" : "");
            if (reveiller_corps(c[0])) {
                nb++;
            }
        }
        journal("Reveil (Inser) : %d corps reveille(s) dans la piece %X.", nb, (unsigned)piece);
        if (nb) InterlockedExchange(&g_photo_auto, 1);   /* photo juste après, pour comparer avec l'essence */
    }
    avant = appui != 0;
}

static void recherche_periodique(void)
{
    static DWORD piece_vue = 0xFFFFFFFF, piece_stable = 0xFFFFFFFF, depuis, derniere = 0xFFFFFFFF;
    static int arrivees, copies;
    static BYTE table[0x40 * 24];
    static DWORD evts[MAX_EVENEMENTS];
    DWORD piece, gest = 0, joueur;
    int i, n, nb_evts, autres = 0;
    char nom[64];

    if (!piece_actuelle(&piece) || piece == 0) return;    /* 0 : chargement ou menu */
    if (piece != piece_vue) piece_vue = piece;            /* passages de portes : releve_portes_tour() */
    if (piece != piece_stable) { piece_stable = piece; depuis = GetTickCount(); return; }
    if (piece == derniere || GetTickCount() - depuis < 1500) return;
    derniere = piece;
    arrivees++;

    joueur = adresse_joueur();
    if (!copier(ADR_GEST_JOUEUR, &gest, 4) || !gest || !copier(gest + 0x8B0, table, sizeof table)) {
        journal("Recherche piece %X : table des unites illisible (gestionnaire %08lX).", piece, (unsigned long)gest);
    } else {
        for (i = 0, n = 0; i < 0x40; i++) {
            const DWORD *c = (const DWORD *)(table + i * 24);
            DWORD o[16], vie[2] = { 0, 0 };
            if (!c[0]) continue;
            n++;
            if (!copier(c[0], o, sizeof o)) {
                journal("Recherche unite\tpiece=%X\tcase=%d\tobj=%08lX illisible", piece, i, (unsigned long)c[0]);
                continue;
            }
            copier(c[0] + VIE_ACTUELLE, vie, sizeof vie);
            journal("Recherche unite\tpiece=%X\tcase=%d\tjoueur=%d\tobj=%08lX\tcase_table=%08lX,%08lX,%08lX,%08lX,%08lX"
                    "\tvie=%ld/%ld\tdebut=%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,"
                    "%08lX,%08lX,%08lX,%08lX", piece, i, c[0] == joueur, (unsigned long)c[0],
                    (unsigned long)c[1], (unsigned long)c[2], (unsigned long)c[3], (unsigned long)c[4],
                    (unsigned long)c[5], (long)vie[0], (long)vie[1],
                    (unsigned long)o[0], (unsigned long)o[1], (unsigned long)o[2], (unsigned long)o[3],
                    (unsigned long)o[4], (unsigned long)o[5], (unsigned long)o[6], (unsigned long)o[7],
                    (unsigned long)o[8], (unsigned long)o[9], (unsigned long)o[10], (unsigned long)o[11],
                    (unsigned long)o[12], (unsigned long)o[13], (unsigned long)o[14], (unsigned long)o[15]);
            if (copies < 150) {
                copies++;
                _snprintf(nom, sizeof nom, "randomizer_rech_%03d_%X_%02d.bin", arrivees, (unsigned)piece, i);
                copier_zone(c[0], 0x2000, nom);
            }
        }
        journal("Recherche piece %X : %d unite(s) dans la table (arrivee %d).", piece, n, arrivees);
    }

    nb_evts = evenements_piece(evts);
    for (i = 0; i < nb_evts; i++) {
        DWORD o[0x40 / 4];
        if (!copier(evts[i], o, sizeof o) || est_objet_reel(o)) continue;
        autres++;
        journal("Recherche evenement\tpiece=%X\tn=%d\tadr=%08lX\tvaleurs=%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,"
                "%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX", piece, i, (unsigned long)evts[i],
                (unsigned long)o[0], (unsigned long)o[1], (unsigned long)o[2], (unsigned long)o[3],
                (unsigned long)o[4], (unsigned long)o[5], (unsigned long)o[6], (unsigned long)o[7],
                (unsigned long)o[8], (unsigned long)o[9], (unsigned long)o[10], (unsigned long)o[11],
                (unsigned long)o[12], (unsigned long)o[13], (unsigned long)o[14], (unsigned long)o[15]);
    }
    journal("Recherche piece %X : %d evenement(s), dont %d autre(s) que des objets.", piece, nb_evts, autres);
}

/* ------------------------------------------ relevé des ennemis et des portes (17/12/2026, mode relevé ou TestEnnemis)
 *
 * Création des ennemis (trouvée le 17/12/2026 ; bhd.exe+3D3F3 du randomizer de Benn sur la version 2021) : trois
 * fonctions parcourent un « groupe » d'ennemis (+6 = premier numéro, +8 = nombre, +0xC..+0x18 = 4 types) :
 * bhd.exe+7EFE0 (groupe EBP, entrée ESI, compteur [esp+0x1C]), +7F180 (groupe [esp+0x14], entrée EDI, compteur EBX)
 * et +7F340 (groupe EBP, entrée EDI, compteur [esp+0x14]) ; test du 17/12 : la 1re crée les ennemis à la 1re visite
 * ou par une scène, d'autres servent quand on revient. Entrée : +0x30 = laquelle des 4 cases de type (sinon la
 * 1re), +0x31 = variante, +0x32 = numéro du drapeau « tué », +0x33 = animation de départ ; type 0xFF = aucun.
 * Points d'arrêt, sans rien modifier :
 *   +7F056 / +7F206 / +7F3A4 (movsx eax,byte [entrée+0x32]) : chaque entrée lue, même tuée -> « Releve ennemi » ;
 *   +7EF00 (début de la fonction appelée juste avant la création, par les trois) -> « Ennemi cree » (type,
 *   variante, animation). Une entrée lue sans « Ennemi cree » (même adresse d'entrée) = ennemi déjà tué.
 * Le gestionnaire range tout dans une file ; la surveillance l'écrit dans le journal. */
#define ADR_ENNEMI_E1   (BASE_JEU + 0x7F056u)
#define ADR_ENNEMI_E2   (BASE_JEU + 0x7F206u)
#define ADR_ENNEMI_E3   (BASE_JEU + 0x7F3A4u)
#define ADR_ENNEMI_CREE (BASE_JEU + 0x7EF00u)
static const BYTE g_ennemi_e1_attendu[6] = { 0x0F, 0xBE, 0x46, 0x32, 0x33, 0xDB };
static const BYTE g_ennemi_e2_attendu[6] = { 0x0F, 0xBE, 0x47, 0x32, 0x33, 0xF6 };
static const BYTE g_ennemi_e3_attendu[6] = { 0x0F, 0xBE, 0x47, 0x32, 0x8B, 0x0D };
static const BYTE g_ennemi_cree_attendu[9] = { 0x8B, 0x44, 0x24, 0x04, 0xB9, 0x0F, 0x00, 0x00, 0x00 };
static volatile LONG g_ennemi_e1_pose, g_ennemi_e2_pose, g_ennemi_e3_pose, g_ennemi_cree_pose;
typedef struct {
    int genre;                       /* 1..3 : entrée lue (par la fonction 1, 2 ou 3) ; 0 : ennemi créé */
    DWORD piece, adr, groupe, indice, type, variante, anim, retour, etat, avant;
    WORD premier, nombre;
    DWORD types[4];
    DWORD entree[0x40 / 4];
} EnnemiVu;
#define MAX_ENNEMIS_VUS 128
static EnnemiVu g_ennemis_vus[MAX_ENNEMIS_VUS];
static volatile LONG g_ev_ecrit, g_ev_lu;

static EnnemiVu *ennemi_libre(void)
{
    EnnemiVu *v;
    if (g_ev_ecrit - g_ev_lu >= MAX_ENNEMIS_VUS) return NULL;   /* file pleine : tant pis pour celui-ci */
    v = &g_ennemis_vus[g_ev_ecrit % MAX_ENNEMIS_VUS];
    memset(v, 0, sizeof *v);
    if (!piece_actuelle(&v->piece)) v->piece = 0;
    return v;
}

/* TestEnnemi (essai de remplacement, 17/12/2026) : TestEnnemi=PIECE:NUMERO:TYPE[,…] dans randomizer.ini, en hexadécimal
 * (ex. 112:9:F = l'ennemi n° 9 de la West Wing Outer Stairway devient un Hunter) ; * = toutes les pièces ou tous les
 * numéros. Le type est changé juste avant la création, dans les 3 fonctions : argument de bhd.exe+7EF00 et registre
 * qui le garde pour la création de l'unité (EDI pour la fonction 1, EBP pour les fonctions 2 et 3). La variante et
 * l'animation de départ sont remises à 0 (comme le randomizer de Benn pour l'animation). Position facultative :
 * PIECE:NUMERO:TYPE@X,Y,Z (entrées alors séparées par « ; ») : écrite dans la fiche ([entrée+0x10/+0x14/+0x18], relevé
 * du 17/12/2026) pour un ennemi d'origine qui arrivait en sautant (chiens de l'Outside Boiler) ou par une fenêtre.
 * NUMERO précédé de « d » (ex. 114:d0:14) = numéro du DRAPEAU de l'ennemi ([entrée+0x32]) : essai de Jojo du 17/12, un
 * même ennemi passe par d'autres fiches quand on revient dans la pièce (chien n° 1, puis n° 2, puis n° 13), mais garde
 * son drapeau (et sa variante). TYPE suivi de « v » + variante (ex. 14v1) : variante choisie au lieu de 0 (sons du
 * zombie faux avec la variante 0 à la place d'un chien, essai de Jojo du 17/12). */
#define MAX_TEST_ENNEMIS 24
#define SANS_VARIANTE 0xFFFFFFFFu   /* « v » absent : variante d'origine si même type, sinon 0 */
/* TYPE…n + animation (ex. 14n10) : animation de départ choisie au lieu de 0 (essai du Crimson Head d'emblée, 19/12/2026 :
 * le Crimson qui se relève est un zombie 0x14 avec l'animation 10). « n » parce que « a » est un chiffre hexadécimal. */
/* « o » + octet en hexadécimal (ex. o20) : octet +0x35 de la fiche. Corps couché du Mirror Corridor (n8) : 0x20 ;
 * zombie ordinaire : 0x04 (19/12/2026, pour poser un corps de Crimson ailleurs). */
#define SANS_OCTET 0xFFFFFFFFu
typedef struct { DWORD piece, indice, type, variante, anim, octet35; int toutes_pieces, tous_numeros, avec_pos, par_drapeau; float pos[3]; } TestEnnemi;
static TestEnnemi g_test_ennemi[MAX_TEST_ENNEMIS];
static int g_nb_test_ennemi;
static volatile DWORD g_der_entree, g_der_indice, g_der_drapeau;   /* dernière entrée lue (juste avant la création) */

/* Ennemi de la seed pour cette pièce, ce drapeau et ce type d'origine. Animation de départ ordinaire seulement (0 ou
 * 3) : une autre vient d'une scène ou d'un Crimson Head du jeu. Celle qu'on a déjà écrite dans la fiche à une visite
 * précédente compte aussi. Jamais pendant un relevé (il note les ennemis d'origine). */
static int ennemi_de_la_seed(DWORD piece, DWORD type, DWORD anim, TestEnnemi *t)
{
    int k;
    if (!g_nb_ennemis_seed || g_releve || g_coupe || !bonne_difficulte()) return 0;
    for (k = 0; k < g_nb_ennemis_seed; k++) {
        const EnnemiSeed *e = &g_ennemis_seed[k];
        if (e->piece != piece || e->drapeau != g_der_drapeau || e->ancien != type) continue;
        if (anim != 0 && anim != 3 && anim != e->anim) return 0;
        memset(t, 0, sizeof *t);
        t->type = e->type;
        t->variante = e->variante;
        t->anim = e->anim;
        t->octet35 = e->octet > 0xFF ? SANS_OCTET : e->octet;
        return 1;
    }
    return 0;
}

static DWORD remplacer_ennemi(CONTEXT *c)              /* gestionnaire d'exceptions ; renvoie l'ancien type */
{
    DWORD retour = 0, type = 0, anim = 0, piece = 0, entree;
    TestEnnemi de_seed;
    int k, n;
    if ((!g_nb_test_ennemi && !g_nb_ennemis_seed) || !copier(c->Esp + 0xC, &anim, 4) || !copier(c->Esp, &retour, 4) || !copier(c->Esp + 4, &type, 4)) return 0xFFFFFFFFu;
    entree = retour == BASE_JEU + 0x7F108u ? c->Esi : c->Edi;
    if (entree != g_der_entree || !piece_actuelle(&piece)) return 0xFFFFFFFFu;
    n = ennemi_de_la_seed(piece, type, anim, &de_seed);
    for (k = 0; k < g_nb_test_ennemi + n; k++) {       /* les essais de randomizer.ini passent avant la seed */
        const TestEnnemi *t = k < g_nb_test_ennemi ? &g_test_ennemi[k] : &de_seed;
        if (k >= g_nb_test_ennemi) goto trouve;
        if (!t->toutes_pieces && t->piece != piece) continue;
        if (!t->tous_numeros && t->indice != (t->par_drapeau ? g_der_drapeau : g_der_indice)) continue;
        /* même type : rien à faire, sauf si une animation est demandée (essai 20 du 19/12/2026 : zombie -> zombie qui
         * se relève, ignoré parce que le type ne changeait pas) */
        if (t->type == type && !t->anim && t->octet35 == SANS_OCTET) return 0xFFFFFFFFu;
    trouve:
        *(DWORD *)(c->Esp + 4) = t->type;              /* type, variante, animation (arguments de +7EF00) */
        /* variante non donnée : on garde celle d'origine si le type ne change pas (essai 32 du 19/12/2026 : zombie
         * changé d'apparence parce que la variante passait à 0), sinon 0 */
        {
            int garder = t->variante == SANS_VARIANTE && t->type == type;
            DWORD var = t->variante == SANS_VARIANTE ? 0 : t->variante;
            if (!garder) *(DWORD *)(c->Esp + 8) = var;
            *(DWORD *)(c->Esp + 0xC) = t->anim;
            if (lisible((void *)(entree + 0x30), 4, 1)) {   /* relues à l'initialisation de l'ennemi */
                if (!garder) *(BYTE *)(entree + 0x31) = (BYTE)var;
                *(BYTE *)(entree + 0x33) = (BYTE)t->anim;
                if (t->octet35 != SANS_OCTET) *(BYTE *)(entree + 0x35) = (BYTE)t->octet35;
            }
        }
        if (t->avec_pos && lisible((void *)(entree + 0x10), 12, 1)) memcpy((void *)(entree + 0x10), t->pos, 12);
        if (t->anim == 15 && t->octet35 == 0x20 && lisible((void *)(entree + 0x10), 12, 0))
            noter_corps_pose(piece, (const float *)(entree + 0x10));
        if (retour == BASE_JEU + 0x7F108u) c->Edi = t->type; else c->Ebp = t->type;
        return type;
    }
    return 0xFFFFFFFFu;
}

/* TestEnnemiSons (17/12/2026) : chaque pièce ne charge qu'UNE banque de sons d'ennemis, celle de son type principal
 * (bhd.exe+4E2F20 : type rendu par bhd.exe+4EAE80(0) ; bhd.exe+4E2E70 : type en argument ; banque
 * sound\se\em\emXX\emXX, table type -> em en 0xC2F17C). Les zombies (em10..em1F) jouent leurs sons dans cette banque :
 * dans une pièce à chiens (em00), un zombie mis par le randomizer est muet ou joue des sons de chien (essais de Jojo,
 * Outside Boiler et Roofed Passage). TestEnnemiSons=PIECE:TYPE[;…] (hexa) force le type principal de ces pièces.
 *   +4E2F3A (cmp eax,0xFF après l'appel à +4EAE80) : EAX remplacé, ZF recalculé (seul le je suivant le lit) ;
 *   +4E2E70 (mov eax,[esp+4]) : argument remplacé. */
/* Adresses du vidage (bhd_memoire.bin) : +4E2F3A et +4E2E70 ; dans le jeu (essai du 17/12), le code n'y est pas : les
 * deux endroits sont donc cherchés par leur motif dans le code du jeu au lancement (uniques dans le vidage). */
static DWORD g_adr_sons_piece, g_adr_sons_type;
#define ADR_SONS_PIECE  g_adr_sons_piece
#define ADR_SONS_TYPE   g_adr_sons_type
static const BYTE g_sons_piece_attendu[7] = { 0x3D, 0xFF, 0x00, 0x00, 0x00, 0x0F, 0x84 };
static const BYTE g_sons_type_attendu[7] = { 0x8B, 0x44, 0x24, 0x04, 0x83, 0xEC, 0x44 };
static const BYTE g_sons_piece_motif[21] = { 0x3D, 0xFF, 0x00, 0x00, 0x00, 0x0F, 0x84, 0x9A, 0x00, 0x00, 0x00, 0x83, 0xF8,
                                             0x33, 0xC6, 0x86, 0x04, 0xC7, 0x05, 0x00, 0x00 };
static const BYTE g_sons_type_motif[13] = { 0x8B, 0x44, 0x24, 0x04, 0x83, 0xEC, 0x44, 0x83, 0xF8, 0x33, 0x53, 0x56, 0x57 };

static DWORD chercher_code(const BYTE *motif, DWORD n)   /* première occurrence dans le code de bhd.exe, sinon 0 */
{
    DWORD a, fin = BASE_JEU + 0x900000u;
    for (a = BASE_JEU + 0x1000u; a + n < fin; a += 0x1000u) {
        const BYTE *p = (const BYTE *)a;
        DWORD k, lim;
        if (!lisible(p, 0x1000, 0)) continue;
        lim = lisible(p + 0x1000, n, 0) ? 0x1000 : 0x1000 - n;
        for (k = 0; k < lim; k++)
            if (p[k] == motif[0] && memcmp(p + k, motif, n) == 0) return a + k;
    }
    return 0;
}
static volatile LONG g_sons_piece_pose, g_sons_type_pose;

/* Forest muet (essai de Jojo, Small Dinning Room, 22/12/2026). Pour un zombie, le jeu (bhd.exe+4E0E7A du vidage) prend
 * le cri n° N ou N + 0x40 selon que le numéro de l'ennemi [+0x156C] est pair ou impair : deux jeux de cris. La banque
 * de Forest (em17, type 0x21) n'a que le premier : un Forest sur deux était muet. L'instruction (test octet [edi+0x156C],1)
 * est refaite avec « pair » quand la banque chargée ([ecx+0x5C700]) est celle de Forest. */
static const BYTE g_sons_cri_motif[18] = { 0x83, 0xB9, 0x00, 0xC7, 0x05, 0x00, 0x17, 0x74, 0x09, 0xF6, 0x87, 0x6C, 0x15, 0x00,
                                           0x00, 0x01, 0xEB, 0x18 };
static const BYTE g_sons_cri_attendu[7] = { 0xF6, 0x87, 0x6C, 0x15, 0x00, 0x00, 0x01 };
static DWORD g_adr_sons_cri;
static volatile LONG g_sons_cri_pose;

static int cri_impair(DWORD gestion, DWORD ennemi)     /* gestionnaire d'exceptions */
{
    return *(DWORD *)(gestion + 0x5C700) != 0x21 && (*(BYTE *)(ennemi + 0x156C) & 1);
}
#define MAX_TEST_SONS 24
static DWORD g_sons_piece[MAX_TEST_SONS], g_sons_type[MAX_TEST_SONS];
static int g_nb_sons;
static volatile LONG g_sons_force_n;                 /* nombre de forçages (écrit dans le journal par la surveillance) */
static volatile DWORD g_sons_force_de, g_sons_force_vers, g_sons_force_piece;

static int sons_forces(DWORD *type)                  /* gestionnaire d'exceptions */
{
    DWORD piece;
    int k;
    if ((!g_nb_sons && !g_nb_sons_seed) || !piece_actuelle(&piece)) return 0;
    for (k = 0; k < g_nb_sons + g_nb_sons_seed; k++) {
        int essai = k < g_nb_sons, i = k - g_nb_sons;
        DWORD vers = essai ? g_sons_type[k] : g_sons_seed[i].type;
        if ((essai ? g_sons_piece[k] : g_sons_seed[i].piece) != piece) continue;
        if (!essai && (g_releve || g_coupe || !bonne_difficulte())) return 0;
        g_sons_force_de = *type;
        g_sons_force_vers = vers;
        g_sons_force_piece = piece;
        *type = vers;
        InterlockedIncrement(&g_sons_force_n);
        return 1;
    }
    return 0;
}

/* Fichiers des ennemis (bouton « Extraire » de l'application) : sans eux, une pièce qui charge un ennemi qui n'y est pas
 * d'origine ferait planter le jeu. S'il en manque, les ennemis de la seed sont ignorés. */
static void verifier_ennemis_seed(void)
{
    static const char *temoins[] = { "em00\\em00", "em01\\em01", "em06\\em06a", "em07\\em07", "em10\\em10",
                                     "em15\\em15", "em20\\em20", "em02\\em02a", "em03\\em03", "em0a\\em0a", "em11\\em11",
                                     "em16\\em16", "em17\\em17" };
    char chemin[MAX_PATH + 64];
    int i;
    for (i = 0; i < (int)(sizeof temoins / sizeof temoins[0]); i++) {
        _snprintf(chemin, sizeof chemin, "%snativePC\\model\\em\\%s.mod", g_dossier, temoins[i]);
        if (GetFileAttributesA(chemin) == INVALID_FILE_ATTRIBUTES) {
            journal("Ennemis aleatoires ignores : fichiers des ennemis absents du jeu (%s).", temoins[i]);
            g_nb_ennemis_seed = g_nb_sons_seed = 0;
            return;
        }
    }
    journal("Ennemis aleatoires : %d ennemi(s) a remplacer, sons de %d piece(s), reveil des Crimson couches : %d sur 100.",
            g_nb_ennemis_seed, g_nb_sons_seed, g_seed_reveil);
}

static void lire_test_sons(const char *texte)
{
    char copie[512], *morceau, *suite;
    _snprintf(copie, sizeof copie, "%s", texte);
    for (morceau = strtok_r(copie, ";,", &suite); morceau && g_nb_sons < MAX_TEST_SONS;
         morceau = strtok_r(NULL, ";,", &suite)) {
        char *deux = strchr(morceau, ':');
        if (!deux) continue;
        g_sons_piece[g_nb_sons] = strtoul(morceau, NULL, 16);
        g_sons_type[g_nb_sons] = strtoul(deux + 1, NULL, 16);
        journal("TestEnnemiSons : piece %lX, sons des ennemis du type %lX.", (unsigned long)g_sons_piece[g_nb_sons],
                (unsigned long)g_sons_type[g_nb_sons]);
        g_nb_sons++;
    }
}

static void lire_test_ennemis(const char *texte)
{
    char copie[512], *morceau, *suite;
    const char *sep = strchr(texte, ';') || strchr(texte, '@') ? ";" : ",";   /* « , » dans les positions */
    _snprintf(copie, sizeof copie, "%s", texte);
    for (morceau = strtok_r(copie, sep, &suite); morceau && g_nb_test_ennemi < MAX_TEST_ENNEMIS;
         morceau = strtok_r(NULL, sep, &suite)) {
        TestEnnemi *t = &g_test_ennemi[g_nb_test_ennemi];
        char *a = morceau, *b, *c2, *arobase;
        while (*a == ' ') a++;
        if (!(b = strchr(a, ':')) || !(c2 = strchr(b + 1, ':'))) continue;
        *b++ = 0; *c2++ = 0;
        memset(t, 0, sizeof *t);
        if ((arobase = strchr(c2, '@'))) {
            *arobase++ = 0;
            t->avec_pos = sscanf(arobase, "%f,%f,%f", &t->pos[0], &t->pos[1], &t->pos[2]) == 3;
        }
        t->toutes_pieces = a[0] == '*';
        t->tous_numeros = b[0] == '*';
        t->par_drapeau = b[0] == 'd' || b[0] == 'D';
        t->piece = strtoul(a, NULL, 16);
        /* en décimal, comme dans les lignes « Releve ennemi » (essai 27 du 19/12/2026 : « 12 » lu 0x12 = 18, rien remplacé) */
        t->indice = strtoul(t->par_drapeau ? b + 1 : b, NULL, 10);
        {
            char *v = strpbrk(c2, "vV"), *n = strpbrk(c2, "nN");
            t->type = strtoul(c2, NULL, 16);
            t->variante = v ? strtoul(v + 1, NULL, 10) : SANS_VARIANTE;
            t->anim = n ? strtoul(n + 1, NULL, 10) : 0;
            {
                char *o = strpbrk(c2, "oO");
                t->octet35 = o ? strtoul(o + 1, NULL, 16) & 0xFF : SANS_OCTET;
            }
        }
        journal("TestEnnemi : piece %s, ennemi %s %s -> type %lX variante %lu animation %lu%s (position %.0f, %.0f, %.0f).",
                t->toutes_pieces ? "toutes" : a, t->par_drapeau ? "au drapeau" : "n", t->tous_numeros ? "tous" :
                t->par_drapeau ? b + 1 : b, (unsigned long)t->type, (unsigned long)t->variante, (unsigned long)t->anim,
                t->avec_pos ? "" : ", position d'origine", (double)t->pos[0], (double)t->pos[1], (double)t->pos[2]);
        g_nb_test_ennemi++;
    }
}

static void noter_entree_ennemi(int fonction, DWORD entree, DWORD groupe, DWORD i)   /* gestionnaire d'exceptions */
{
    EnnemiVu *v = ennemi_libre();
    if (!v) return;
    v->genre = fonction;
    v->adr = entree;
    v->groupe = groupe;
    copier(groupe + 6, &v->premier, 2);
    copier(groupe + 8, &v->nombre, 2);
    copier(groupe + 0xC, v->types, sizeof v->types);
    copier(entree, v->entree, sizeof v->entree);
    v->indice = v->premier + i;
    InterlockedIncrement(&g_ev_ecrit);
}

static void noter_ennemi_cree(CONTEXT *c)
{
    DWORD pile[4] = { 0, 0, 0, 0 };
    EnnemiVu *v = ennemi_libre();
    if (!v) return;
    copier(c->Esp, pile, sizeof pile);          /* retour, type, variante, animation */
    v->genre = 0;
    v->retour = pile[0];
    v->type = pile[1];
    v->variante = pile[2];
    v->anim = pile[3];
    v->adr = pile[0] == BASE_JEU + 0x7F108u ? c->Esi : c->Edi;   /* entrée : ESI pour la fonction 1, EDI sinon */
    /* état rendu par bhd.exe+4EA3A0 (drapeau de l'ennemi) : 2 = pas créé ; sinon 1 (0) ou 2 (autre valeur), passé à
     * l'initialisation de l'ennemi. Fonctions 1 et 3 : EBX ; fonction 2 : ESI. Hypothèse : 2 = déjà tué une fois
     * (Crimson Head ?), à vérifier. */
    v->etat = pile[0] == BASE_JEU + 0x7F2C6u ? c->Esi : c->Ebx & 0xFF;
    v->avant = 0xFFFFFFFFu;
    InterlockedIncrement(&g_ev_ecrit);
}

/* Bilan des ennemis (31/12/2026 : Jojo et Nefer n'en voyaient plus dans leur partie Archipelago) : une ligne par pièce, avec les
 * fiches que le jeu a lues et les ennemis qu'il a créés. Fiche sans ennemi : déjà mort, ou écarté par le jeu. */
static volatile LONG g_be_fiches, g_be_types[64];
static void bilan_ennemis(void)                       /* surveillance, 4 fois par seconde */
{
    static DWORD piece_avant, depuis;
    static LONG fiches_avant, total_avant;
    static int dit = 1;
    DWORD piece = 0, t = GetTickCount();
    LONG total = 0, n[64];
    char types[200] = "";
    int i;
    if (!g_ennemi_cree_pose || hors_partie() || !piece_actuelle(&piece) || !piece) { piece_avant = 0; return; }
    for (i = 0; i < 64; i++) total += g_be_types[i];
    if (piece != piece_avant || g_be_fiches != fiches_avant || total != total_avant) {
        if (piece != piece_avant || g_be_fiches || total) dit = 0;
        piece_avant = piece;
        fiches_avant = g_be_fiches;
        total_avant = total;
        depuis = t;
        return;
    }
    if (dit || t - depuis < 2000) return;             /* plus rien de nouveau depuis 2 secondes */
    dit = 1;
    total = 0;
    for (i = 0; i < 64; i++) {
        n[i] = InterlockedExchange(&g_be_types[i], 0);
        if (n[i]) { size_t k = strlen(types); _snprintf(types + k, sizeof types - k - 1, "%s%Xx%ld", k ? ", " : "", i, (long)n[i]); total += n[i]; }
    }
    journal("Ennemis : piece %lX, %ld fiche(s) lue(s), %ld cree(s)%s%s%s, Forest %s, difficulte %ld.", (unsigned long)piece,
            (long)InterlockedExchange(&g_be_fiches, 0), (long)total, types[0] ? " (type x nombre : " : "", types, types[0] ? ")" : "",
            g_forest ? "active" : "retire", (long)difficulte_jeu());
    fiches_avant = total_avant = 0;
}

static void ecrire_ennemis_vus(void)
{
    while (g_ev_lu < g_ev_ecrit) {
        const EnnemiVu *v = &g_ennemis_vus[g_ev_lu % MAX_ENNEMIS_VUS];
        const BYTE *b = (const BYTE *)v->entree;
        if (v->genre) {
            DWORD choix = b[0x30] < 4 ? b[0x30] : 0;
            journal("Releve ennemi\tpiece=%X\tfonction=%d\tindice=%lu\tentree_adr=%08lX\tgroupe=%08lX\tpremier=%u"
                    "\tnombre=%u\ttypes=%lX,%lX,%lX,%lX\tcase=%u\ttype=%lX\tvariante=%u\tdrapeau=%d\tanim=%u"
                    "\tentree=%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,%08lX,"
                    "%08lX,%08lX",
                    v->piece, v->genre, (unsigned long)v->indice, (unsigned long)v->adr, (unsigned long)v->groupe,
                    v->premier, v->nombre, (unsigned long)v->types[0], (unsigned long)v->types[1],
                    (unsigned long)v->types[2], (unsigned long)v->types[3], b[0x30], (unsigned long)v->types[choix],
                    b[0x31], (int)(signed char)b[0x32], b[0x33],
                    (unsigned long)v->entree[0], (unsigned long)v->entree[1], (unsigned long)v->entree[2],
                    (unsigned long)v->entree[3], (unsigned long)v->entree[4], (unsigned long)v->entree[5],
                    (unsigned long)v->entree[6], (unsigned long)v->entree[7], (unsigned long)v->entree[8],
                    (unsigned long)v->entree[9], (unsigned long)v->entree[10], (unsigned long)v->entree[11],
                    (unsigned long)v->entree[12], (unsigned long)v->entree[13], (unsigned long)v->entree[14],
                    (unsigned long)v->entree[15]);
        } else {
            journal("Ennemi cree\tpiece=%X\tentree_adr=%08lX\ttype=%lX\tvariante=%lu\tanim=%lu\tetat=%lu\tappel=bhd.exe+%lX%s",
                    v->piece, (unsigned long)v->adr, (unsigned long)v->type, (unsigned long)v->variante,
                    (unsigned long)v->anim, (unsigned long)v->etat, (unsigned long)(v->retour - BASE_JEU),
                    v->avant != 0xFFFFFFFFu ? "\tREMPLACE" : "");
            if (v->avant != 0xFFFFFFFFu)
                journal("Ennemi : piece %X, ennemi de type %lX remplace par le type %lX.", v->piece,
                        (unsigned long)v->avant, (unsigned long)v->type);
        }
        InterlockedIncrement(&g_ev_lu);
    }
}

/* ------------------------------------------------ tracker : objets restants sur la carte (27/12/2026)
 *
 * Réglé dans le menu en jeu (menu_jeu.h) : caché, points, importance, icônes et noms. Quand la carte du jeu est affichée, un point sur chaque objet pas encore ramassé, mélangé
 * ou resté à sa place (sauf documents et cartes), dans les pièces déjà visitées de l'étage affiché ; touche T (ToucheTracker) pour cacher ou montrer. Idée venue de
 * PopTracker et d'un mod de carte annotée ; aucun code repris.
 *
 * L'écran de carte appelle à chaque image, pour dessiner les pièces, une fonction du jeu (bhd.exe+153D98 du vidage : mov ecx,ebx ;
 * call, ECX = l'écran). Cet appel passe par carte_entree, qui note l'étage affiché puis continue vers la fonction du
 * jeu. Écran : +0x6268 zone, +0x626C étage, +0x629C 0 = carte (1 et 2 : malle), +0x6090/+0x6094 décalage de l'image.
 * Drapeaux de la partie ([0xCF2FC8]+0x1F8, enregistrés avec la sauvegarde) : objets ramassés en +0xE4, pièces visitées en
 * +0x144 ; le drapeau de chaque lieu est dans lieux_carte.h. */
typedef struct {
    WORD  piece;
    DWORD empreinte0, empreinte3;
    WORD  ancien, drapeau;
    short x, y;
    BYTE  zone, etage, case1, case2, scenarios;
} LieuCarte;
#include "lieux_carte.h"
#define NB_LIEUX_CARTE ((int)(sizeof g_lieux_carte / sizeof *g_lieux_carte))
#define DRAPEAUX_RAMASSES 0xE4u
#define DRAPEAUX_VISITES  0x144u
static volatile LONG g_carte_vue;                     /* images à dessiner encore après le dernier passage dans la carte */
static volatile LONG g_carte_cachee;
static volatile DWORD g_carte_zone, g_carte_etage;
static volatile float g_carte_dx, g_carte_dy;
DWORD g_carte_suite;                                  /* fonction du jeu appelée ensuite */

/* Objets qu'on repose plus tard (symboles, joyaux, fusil du mur, emblèmes…) : le jeu éteint alors leur drapeau. Une fois vus
 * ramassés, ils sont retenus dans l'état de la partie (reserve[0], un bit chacun, dans cet ordre :
 * ajouter à la fin). 132 : emblème de la cheminée (105) ; 134 : le même, posé dans la cachette du bar (10F), plus utilisé (29/12/2026). */
static const WORD g_drapeaux_reposes[] = { 110, 111, 112, 134, 135, 142, 143, 144, 207, 341, 343, 392, 393, 132 };

void __attribute__((used, fastcall)) carte_affichee(const BYTE *ecran)
{
    if (*(DWORD *)(ecran + 0x629C) != 0) { g_carte_vue = 0; return; }        /* écran de la malle */
    g_carte_zone = *(DWORD *)(ecran + 0x6268);
    g_carte_etage = *(DWORD *)(ecran + 0x626C);
    g_carte_dx = *(float *)(ecran + 0x6090);
    g_carte_dy = *(float *)(ecran + 0x6094);
    g_carte_vue = 3;
}

void carte_entree(void);
__asm__(".globl _carte_entree\n_carte_entree:\n\tpushal\n\tcall @carte_affichee@4\n\tpopal\n\tjmp *_g_carte_suite\n");

static int drapeau_carte(DWORD bloc, DWORD groupe, int n)
{
    return *(DWORD *)(bloc + groupe + (n >> 5) * 4) >> (n & 31) & 1;
}

static DWORD bloc_drapeaux(void)
{
    DWORD o = lisible((void *)ADR_SCENE, 4, 0) ? *(DWORD *)ADR_SCENE : 0;
    return o && lisible((void *)(o + 0x1F8), 0x1C0, 0) ? o + 0x1F8 : 0;
}

static int rang_repose(int drapeau)
{
    int k;
    for (k = 0; k < (int)(sizeof g_drapeaux_reposes / sizeof *g_drapeaux_reposes); k++)
        if (g_drapeaux_reposes[k] == drapeau) return k;
    return -1;
}

/* Ce qu'il y a vraiment dans chaque lieu (niveaux 2 et 3) : objet de la seed, sinon celui du jeu ; dans Archipelago, objet, joueur
 * et importance viennent de randomizer_ap_tracker.txt, écrit par le client à la connexion (les pièges y portent le nom et l'importance
 * d'un vrai objet, comme au « Prendre ? »). Rempli une fois, au lancement. */
static struct { WCHAR nom[80], joueur[32]; short id; BYTE importance; } g_contenu[NB_LIEUX_CARTE];

static void remplir_contenu(void)
{
    char chemin[MAX_PATH], ligne[512];
    FILE *f;
    int i, j;
    for (i = 0; i < NB_LIEUX_CARTE; i++) {
        const LieuCarte *l = &g_lieux_carte[i];
        DWORD id = l->ancien, qte = 0;
        int importance;
        for (j = 0; j < g_nb; j++)
            if (g_seed[j].piece == l->piece && g_seed[j].ancien == l->ancien &&
                (g_seed[j].obj ? g_seed[j].obj == l->drapeau : g_seed[j].empreinte[0] == l->empreinte0 && g_seed[j].empreinte[3] == l->empreinte3)) break;
        if (j < g_nb) { id = g_seed[j].id; qte = g_seed[j].qte; }
        else
            for (j = 0; j < g_nb_examens; j++)
                if (g_examens[j].piece == l->piece && g_examens[j].ancien == l->ancien) { id = g_examens[j].id; qte = g_examens[j].qte; break; }
        if (!id) {
            g_contenu[i].id = ID_AUTRE_JOUEUR;
            lstrcpynW(g_contenu[i].nom, interface_texte("autre_joueur"), 80);
            continue;
        }
        g_contenu[i].id = (short)id;
        lstrcpynW(g_contenu[i].nom, interface_objet((int)id, &importance), 60);
        g_contenu[i].importance = (BYTE)importance;
        if (importance == O_ORDINAIRE && qte > 1)
            _snwprintf(g_contenu[i].nom + wcslen(g_contenu[i].nom), 16, L" x%lu", (unsigned long)qte);
    }
    if (!g_ap) return;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_tracker.txt", g_dossier);
    if ((f = fopen(chemin, "rb")) == NULL) return;
    if (!fgets(ligne, sizeof ligne, f) || atol(ligne) != g_graine) { fclose(f); return; }        /* 1re ligne : la seed */
    while (fgets(ligne, sizeof ligne, f)) {
        unsigned long piece, e0, e3, ancien, importance, autre;
        char *nom = strchr(ligne, '\t'), *joueur = nom ? strchr(nom + 1, '\t') : NULL, *fin = strpbrk(ligne, "\r\n");
        if (fin) *fin = 0;
        if (!joueur || sscanf(ligne, "%lX %lX:%lX/%lu %lu %lu", &piece, &e0, &e3, &ancien, &importance, &autre) != 6) continue;
        *joueur++ = 0;
        for (i = 0; i < NB_LIEUX_CARTE; i++) {
            const LieuCarte *l = &g_lieux_carte[i];
            if (l->piece != piece || l->ancien != ancien || (e0 && l->empreinte0 && (l->empreinte0 != e0 || l->empreinte3 != e3))) continue;
            g_contenu[i].importance = (BYTE)(importance % 3);
            if (!autre) continue;
            g_contenu[i].id = ID_AUTRE_JOUEUR;
            g_contenu[i].nom[0] = g_contenu[i].joueur[0] = 0;
            MultiByteToWideChar(CP_UTF8, 0, nom + 1, -1, g_contenu[i].nom, 79);
            MultiByteToWideChar(CP_UTF8, 0, joueur, -1, g_contenu[i].joueur, 31);
        }
    }
    fclose(f);
}

/* Lieux encore à ramasser : numéros dans g_lieux_carte. piece = 0 : tous ceux de l'étage affiché, dans les pièces visitées. */
static int lieux_restants(int *t, int max, DWORD piece)
{
    EtatPartie *e;
    DWORD bloc, reposes;
    LONG perso, difficulte;
    int i, n = 0;
    if (g_coupe || !bonne_difficulte() || !(bloc = bloc_drapeaux())) return 0;
    perso = perso_jeu();
    difficulte = difficulte_jeu();
    if (perso < 0 || perso > 1 || difficulte < 0 || difficulte > 3) return 0;
    e = etat_partie(0);
    reposes = e ? e->reserve[0] : 0;
    for (i = 0; i < NB_LIEUX_CARTE && n < max; i++) {
        const LieuCarte *l = &g_lieux_carte[i];
        int r;
        if (!(l->scenarios >> (perso * 4 + difficulte) & 1) || drapeau_carte(bloc, DRAPEAUX_RAMASSES, l->drapeau)) continue;
        if (piece ? l->piece != piece : l->zone != g_carte_zone || l->etage != g_carte_etage ||
            !(drapeau_carte(bloc, DRAPEAUX_VISITES, l->case1) || drapeau_carte(bloc, DRAPEAUX_VISITES, l->case2))) continue;
        r = rang_repose(l->drapeau);
        if (r >= 0 && (reposes >> r & 1)) continue;
        t[n++] = i;
    }
    return n;
}

static int acces_lieu(int i);
static int case_carte(DWORD piece);
static void acces_calculer(const BYTE *pris, int perso, DWORD bloc);

/* Points à dessiner maintenant (appelée par le dessin, à chaque image). */
static int points_carte(PointCarte *p, int max)
{
    int t[128], i, n;
    if (g_carte_vue <= 0) return 0;
    InterlockedDecrement(&g_carte_vue);
    if (g_carte_cachee || g_reglages[R_TRACKER] == T_CACHE) return 0;
    n = lieux_restants(t, max < 128 ? max : 128, 0);
    for (i = 0; i < n; i++) {
        const LieuCarte *l = &g_lieux_carte[t[i]];
        p[i].x = l->x / 10.0f + g_carte_dx;
        p[i].y = l->y / 10.0f + g_carte_dy;
        p[i].nb = 1;
        p[i].piece = l->piece;
        p[i].id = g_contenu[t[i]].id;
        p[i].importance = g_contenu[t[i]].importance;
        p[i].acces = acces_lieu(t[i]);
    }
    return reunir_points(p, n);
}

/* Liste des noms, carte ouverte (niveau 3) : les plus importants d'abord, objets identiques réunis. -1 : pas de liste. */
static int liste_carte(LigneListe *s, int max, WCHAR *titre, int taille)
{
    int t[128], i, j, k, n, nb = 0;
    DWORD piece = 0;
    if (g_carte_vue <= 0 || g_carte_cachee || g_reglages[R_TRACKER] != T_ICONES || g_reglages[R_LISTE] == L_AUCUNE ||
        !bonne_difficulte()) return -1;
    if (g_reglages[R_LISTE] == L_PIECE) {
        const char *nom;
        if (!piece_actuelle(&piece) || !piece) return -1;
        nom = nom_de_piece(piece);
        if (nom) MultiByteToWideChar(CP_UTF8, 0, nom, -1, titre, taille);
        else _snwprintf(titre, taille, L"%lX", (unsigned long)piece);
    } else lstrcpynW(titre, interface_texte("etage"), taille);
    n = lieux_restants(t, 128, piece);
    for (k = O_IMPORTANT; k >= 0; k--)
        for (i = 0; i < n; i++) {
            if (g_contenu[t[i]].importance != k) continue;
            for (j = 0; j < nb; j++)
                if (s[j].id == g_contenu[t[i]].id && !wcscmp(s[j].nom, g_contenu[t[i]].nom) && !wcscmp(s[j].joueur, g_contenu[t[i]].joueur)) break;
            if (j < nb) { s[j].nb++; if (acces_lieu(t[i]) < s[j].acces) s[j].acces = acces_lieu(t[i]); continue; }
            if (nb >= max) return nb;
            wcscpy(s[nb].nom, g_contenu[t[i]].nom);
            wcscpy(s[nb].joueur, g_contenu[t[i]].joueur);
            s[nb].importance = k;
            s[nb].acces = acces_lieu(t[i]);
            s[nb].id = g_contenu[t[i]].id;
            s[nb++].nb = 1;
        }
    return nb;
}

/* ---- pendant la partie : grille des objets (récupérés ou non) et plan de la pièce (idée de Jojo, 27/12/2026)
 *
 * Grille : clés, énigmes et armes de la partie. Récupéré = pris un jour (lieu ramassé, inventaire ou malle de départ, reçu
 * d'Archipelago), même s'il a servi depuis. Dans Archipelago, la DLL ne sait pas où sont ses objets chez les autres : la
 * liste est celle du jeu d'origine, plus ce qui a été obtenu. Calculée 4 fois par seconde, dessinée à chaque image. */
#define CAPSULE_VIDE 111
#define CAPSULE_PLEINE 31
static CaseGrille g_grille[256];
static volatile LONG g_nb_grille = -1;
static volatile LONG g_grille_cachee;                 /* touche T hors de la carte */
static volatile DWORD g_joueur_plan;

/* Le joueur, comme adresse_joueur() (bhd.exe+EC600 : case [gest+26] de la table +8B0, contrôlée par son numéro), mais lu sans
 * appeler le jeu : demandé tout le temps, donc aussi pendant les chargements. */
static DWORD joueur_lu(void)
{
    DWORD gest, cle[2], c[2], etat;
    if (!copier(ADR_GEST_JOUEUR, &gest, 4) || !gest || !copier(gest + 0x20, cle, 8) || (cle[1] >> 16) >= 0x40 ||
        !copier(gest + 0x8B0 + (cle[1] >> 16) * 24, c, 8) || !c[0] || c[1] != cle[0] || !copier(c[0] + 0x0C, &etat, 4)) return 0;
    return (etat & 7) == 1 || (etat & 7) == 2 ? c[0] : 0;
}

static void grille_ap(BYTE *pris, DWORD donnes)
{
    static BYTE recus[256];
    static DWORD lu = 0xFFFFFFFF;
    int i;
    if (lu != donnes) {
        char chemin[MAX_PATH], ligne[128];
        DWORD v[5];
        FILE *f = NULL;
        memset(recus, 0, sizeof recus);
        _snprintf(chemin, MAX_PATH, "%srandomizer_ap_objets.txt", g_dossier);
        if (donnes && (f = fopen(chemin, "rb")) == NULL) return;
        while (f && fgets(ligne, sizeof ligne, f)) {
            int n = lire_nombres(ligne, v, 5);
            if ((n == 3 || n == 4) && v[0] && v[0] <= donnes && v[1] < 256 && recus[v[1]] < 99) recus[v[1]]++;
        }
        if (f) fclose(f);
        lu = donnes;
    }
    for (i = 0; i < 256; i++) pris[i] += recus[i];
}

/* Clés à compter : la quantité d'une clé est le nombre de serrures qu'elle peut encore ouvrir (bhd.exe+EF7A0 la baisse à chaque porte ;
 * 7 pour l'armure, 4 pour le casque…). Somme des exemplaires de l'inventaire et de la malle ; -1 : aucun (pas encore trouvée, ou jetée).
 * Le crochet de Jill (43) ne s'use pas. */
static int usages_cle(int id)
{
    static const BYTE cles[] = { 44, 45, 46, 47, 48, 49, 50, 54, 55, 110, 30 };
    DWORD partie, cases[10][2], malle[NB_CASES_MALLE][2], n = 0;
    int i, nb, vue = 0;
    if (!memchr(cles, id, sizeof cles) || !copier(ADR_PTR_PARTIE, &partie, 4) || !partie || !copier(partie + 0x38, cases, sizeof cases) ||
        !copier(partie + 0x88, malle, sizeof malle) || !copier(partie + 0x5110, &nb, 4)) return -1;
    nb = nb == 1 ? 8 : 6;
    for (i = 0; i < nb; i++) if ((int)cases[i][0] == id && cases[i][1] < 100) { n += cases[i][1]; vue = 1; }
    for (i = 0; i < NB_CASES_MALLE; i++) if ((int)malle[i][0] == id && malle[i][1] < 100) { n += malle[i][1]; vue = 1; }
    return vue ? (n > 99 ? 99 : (int)n) : -1;
}

#include "acces_tracker.h"

static void grille_tour(void)
{
    CaseGrille t[256];
    BYTE pris[256] = { 0 }, total[256] = { 0 };
    int dehors = hors_partie(), i, k, n = 0;
    LONG perso = dehors ? g_perso : perso_jeu(), difficulte = dehors ? g_difficulte : difficulte_jeu();
    DWORD bloc = dehors ? 0 : bloc_drapeaux(), reposes;
    EtatPartie *e = dehors ? NULL : etat_partie(0);
    g_joueur_plan = dehors ? 0 : joueur_lu();
    if (g_coupe || (!dehors && (!bonne_difficulte() || !bloc)) || perso < 0 || perso > 1 || difficulte < 0 || difficulte > 3) {
        g_nb_grille = -1;
        return;
    }
    reposes = e ? e->reserve[0] : 0;
    for (i = 0; i < NB_LIEUX_CARTE; i++) {
        const LieuCarte *l = &g_lieux_carte[i];
        int id = g_contenu[i].id, r = rang_repose(l->drapeau);
        if (!(l->scenarios >> (perso * 4 + difficulte) & 1)) continue;
        if (g_ap) total[l->ancien & 255]++;
        else if (id > 0) total[id & 255]++;
        if (id > 0 && bloc && (drapeau_carte(bloc, DRAPEAUX_RAMASSES, l->drapeau) || (r >= 0 && (reposes >> r & 1)))) pris[id & 255]++;
    }
    /* objets de départ : ceux que la seed a mis dans l'inventaire et la malle */
    for (i = 0; i < g_nb_inv; i++) { pris[g_inv[i].id & 255]++; if (!g_ap) total[g_inv[i].id & 255]++; }
    for (i = 0; i < g_nb_malle; i++) { pris[g_malle[i].id & 255]++; if (!g_ap) total[g_malle[i].id & 255]++; }
    if (g_depart_id) { pris[g_depart_id & 255]++; if (!g_ap) total[g_depart_id & 255]++; }
    if (g_ap && e) grille_ap(pris, e->ap_recus);
    if (!dehors) acces_calculer(pris, (int)perso, bloc);
    if (g_ap && total[CAPSULE_VIDE] && pris[CAPSULE_PLEINE] > total[CAPSULE_PLEINE]) {      /* option « capsule pleine » */
        pris[CAPSULE_VIDE] += pris[CAPSULE_PLEINE];
        pris[CAPSULE_PLEINE] = 0;
    }
    for (k = O_IMPORTANT; k >= O_UTILE; k--)
        for (i = 1; i < 256; i++) {
            int importance;
            interface_objet(i, &importance);
            if (importance != k || !(total[i] || pris[i])) continue;
            t[n].id = (BYTE)i;
            t[n].importance = (BYTE)k;
            t[n].pris = pris[i];
            t[n].usages = (signed char)(dehors || !pris[i] ? -1 : usages_cle(i));
            t[n++].total = total[i] > pris[i] ? total[i] : pris[i];
        }
    memcpy(g_grille, t, n * sizeof *t);
    g_nb_grille = n;
}

/* Montrer quelque chose pendant la partie ? Pas sur la carte (elle a ses points et sa liste) ; toujours quand on le règle. */
static int en_jeu_visible(void)
{
    if (interface_regle_tracker()) return 1;
    return g_carte_vue <= 0 && !g_grille_cachee && g_joueur_plan;
}

static int grille_objets(CaseGrille *t, int max)
{
    int i, n = 0, nb = g_nb_grille;
    if (nb <= 0 || !g_reglages[R_GRILLE] || !en_jeu_visible()) return -1;
    for (i = 0; i < nb && n < max; i++)
        if (g_grille[i].importance == O_IMPORTANT || g_reglages[R_GRILLE_QUOI]) t[n++] = g_grille[i];
    return n;
}

/* Tables de la carte du jeu, lues en mémoire. 154 cases de 96 octets (bhd.exe+8C8E00) : +0/+4 place, +8/+C origine, +10/+14
 * échelle, +18 zone, +1C étage, +48 page, +50 u, v, largeur, hauteur. Choix de la case comme le jeu (bhd.exe+F5740) : pièces
 * réunies une fois l'autre partie vue, puis hauteur du joueur. */
#define ADR_CASES     (BASE_JEU + 0x8C8E00u)
#define ADR_REUNIES   (BASE_JEU + 0x830868u)          /* 3 fois : pièce, pièce, pièce réunie */
#define ADR_AGRANDIES (BASE_JEU + 0x830820u)          /* 9 fois : pièce, pièce agrandie */
#define ADR_NIVEAUX   (BASE_JEU + 0x8306D8u)          /* 27 fois : pièce, nombre, adresse de (hauteur, pièce) */
static const BYTE g_premiere_case[6] = { 0, 37, 72, 104, 129, 154 };
static int case_carte(DWORD piece)
{
    DWORD z = piece >> 8, n = piece & 255;
    return z < 1 || z > 5 || g_premiere_case[z - 1] + n >= g_premiere_case[z] ? -1 : (int)(g_premiere_case[z - 1] + n);
}

/* Comme lisible(), mais page par page : Windows coupe les données du jeu en morceaux (pages déjà écrites ou non), et une table à
 * cheval sur deux morceaux était refusée (plan de la pièce absent chez Nefer, 27/12/2026). */
static int zone_lisible(DWORD adr, DWORD taille)
{
    DWORD fin = adr + taille, a = adr, b;
    if (!taille) return 1;
    for (; a < fin; a = b) {
        b = (a & ~0xFFFu) + 0x1000;
        if (!lisible((void *)a, (b < fin ? b : fin) - a, 0)) return 0;
    }
    return 1;
}

static int tables_verifiees(void)                         /* le jeu a-t-il bien ces tables à ces endroits ? */
{
    const DWORD *r = (const DWORD *)ADR_REUNIES, *a = (const DWORD *)ADR_AGRANDIES, *v = (const DWORD *)ADR_NIVEAUX;
    int i;
    if (!zone_lisible(ADR_CASES, 154 * 96) || !zone_lisible((DWORD)r, 36) || !zone_lisible((DWORD)a, 72) || !zone_lisible((DWORD)v, 27 * 12)) return 0;
    if (r[0] != 0x103 || r[1] != 0x104 || r[2] != 0x122 || a[0] != 0x10F || a[1] != 0x11E || v[0] != 0x101) return 0;
    for (i = 0; i < 154; i++) {
        const int *c = (const int *)(ADR_CASES + 96 * i);
        if (c[18] < 0 || c[18] > 1 || c[20] < 0 || c[21] < 0 || c[22] < 0 || c[23] < 0 || c[20] + c[22] > 1024 || c[21] + c[23] > 1024) return 0;
    }
    for (i = 0; i < 27; i++) if (v[3 * i + 1] > 8 || !zone_lisible(v[3 * i + 2], v[3 * i + 1] * 8)) return 0;
    return 1;
}

static int tables_carte(void)                         /* vérifiées une fois */
{
    static volatile LONG etat, dit;
    if (!etat) etat = tables_verifiees() ? 1 : -1;
    if (etat < 0 && !InterlockedExchange(&dit, 1)) journal("Plan de la piece : tables de la carte du jeu non reconnues, pas de plan.");
    return etat > 0;
}

static DWORD piece_du_plan(DWORD piece, float y, DWORD bloc)
{
    const DWORD *t;
    DWORD i, k;
    int c;
    #define VUE(p) ((c = case_carte(p)) >= 0 && drapeau_carte(bloc, DRAPEAUX_VISITES, c))
    for (i = 0, t = (const DWORD *)ADR_REUNIES; i < 3; i++, t += 3)
        if ((piece == t[0] || piece == t[1]) && VUE(t[2])) { piece = t[2]; break; }
    for (i = 0, t = (const DWORD *)ADR_AGRANDIES; i < 9; i++, t += 2)
        if (piece == t[0] && VUE(t[1])) { piece = t[1]; break; }
    for (i = 0, t = (const DWORD *)ADR_NIVEAUX; i < 27; i++, t += 3)
        if (piece == t[0]) {
            const DWORD *n = (const DWORD *)t[2];
            for (k = 0; k < t[1]; k++) if (y >= *(const float *)&n[2 * k]) { piece = n[2 * k + 1]; break; }
            break;
        }
    if (piece == 0x104 && VUE(0x122)) piece = 0x122;
    if (piece == 0x103 && y < 395) piece = 0x221;     /* Northern Corridor & Tea Room : escalier vers la cuisine */
    if (piece == 0x40D && y < 700) piece = 0x415;     /* Aqua Ring Entry : 200 en bas, 800 et plus en haut (relevés des portes) */
    #undef VUE
    return piece;
}

static int plan_piece(PlanPiece *p)
{
    /* pièces en deux parties, pas encore réunies par le jeu : les deux moitiés */
    static const WORD moities[4][2] = { { 0x103, 0x104 }, { 0x109, 0x113 }, { 0x111, 0x11D }, { 0x40D, 0x417 } };
    static const short pages[5][2][2] = { { { 0, 0 } }, { { 1024, 0 } }, { { 0, 1024 }, { 1024, 2048 } }, { { 1024, 1024 } }, { { 0, 2048 } } };
    DWORD piece, bloc = bloc_drapeaux(), choix[2] = { 0, 0 };
    float pos[3] = { 0, 0, 0 };
    int t[128], i, n;
    memset(p, 0, sizeof *p);
    if (!g_reglages[R_PLAN] || !en_jeu_visible() || !g_joueur_plan || !bloc || !tables_carte() || !piece_actuelle(&piece) || !piece ||
        !copier(g_joueur_plan + 0x40, pos, sizeof pos)) return 0;
    choix[0] = piece_du_plan(piece, pos[1], bloc);
    for (i = 0; i < 4; i++) if (choix[0] == moities[i][0] || choix[0] == moities[i][1]) choix[1] = moities[i][choix[0] == moities[i][0]];
    for (i = 0; i < 2; i++) {
        int c = choix[i] ? case_carte(choix[i]) : -1, stade = (int)(choix[i] >> 8) - 1;
        const int *r = (const int *)(ADR_CASES + 96 * c), *r0 = (const int *)(ADR_CASES + 96 * case_carte(choix[0]));
        if (c < 0 || r[22] <= 0 || r[23] <= 0) continue;
        if (i && (!p->nb || r[6] != r0[6] || r[7] != r0[7])) continue;              /* l'autre moitié : au même étage seulement */
        p->morceaux[p->nb].x = 48 + 0.9f * r[0];
        p->morceaux[p->nb].y = 36 + 0.9f * r[1];
        p->morceaux[p->nb].l = r[22] * 0.9375f * 0.9f;
        p->morceaux[p->nb].h = r[23] * 0.8035f * 0.9f;
        p->morceaux[p->nb].u = r[20] + pages[stade][r[18]][0];
        p->morceaux[p->nb].v = r[21] + pages[stade][r[18]][1];
        p->morceaux[p->nb].lt = r[22];
        p->morceaux[p->nb++].ht = r[23];
        if (!i) {
            const float *f = (const float *)r;
            p->jx = 48 + 0.9f * (r[0] + r[2] + pos[0] * f[4] * 0.015f);
            p->jy = 36 + 0.9f * (r[1] - r[3] + pos[2] * f[5] * 0.015f);
            p->joueur = 1;
        }
    }
    if (!p->nb) return 0;
    if (g_reglages[R_TRACKER] != T_CACHE) {
        const int *r0 = (const int *)(ADR_CASES + 96 * case_carte(choix[0]));
        n = lieux_restants(t, 128, piece);
        for (i = 0; i < n && p->nb_points < 32; i++) {
            const LieuCarte *l = &g_lieux_carte[t[i]];
            PointCarte *q = &p->points[p->nb_points];
            if (l->zone != r0[6] || l->etage != r0[7]) continue;                       /* à l'autre niveau de la pièce */
            q->x = l->x / 10.0f;
            q->y = l->y / 10.0f;
            q->nb = 1;
            q->piece = l->piece;
            q->id = g_contenu[t[i]].id;
            q->importance = g_contenu[t[i]].importance;
            q->acces = acces_lieu(t[i]);
            p->nb_points++;
        }
    }
    return 1;
}

/* 4 fois par seconde (surveillance) : retient les objets ramassés que le jeu fait reposer plus tard. */
static void tracker_tour(void)
{
    DWORD bloc, vus = 0;
    EtatPartie *e;
    int k;
    if (hors_partie() || !bonne_difficulte() || !(bloc = bloc_drapeaux())) return;
    for (k = 0; k < (int)(sizeof g_drapeaux_reposes / sizeof *g_drapeaux_reposes); k++)
        if (drapeau_carte(bloc, DRAPEAUX_RAMASSES, g_drapeaux_reposes[k])) vus |= 1u << k;
    if (!vus) return;
    e = etat_partie(1);
    if (e && (e->reserve[0] & vus) != vus) e->reserve[0] |= vus;
}

/* Lieux Archipelago ramassés mais jamais envoyés (Nefer, 01/01/2027 : quatre objets de 312 pris sans nom et sans envoi, perdus
 * pour les autres joueurs). La sauvegarde dit ce qui a été pris (drapeaux (3, n), allumés par la prise elle-même, bhd.exe+151C47) : une
 * fois par seconde, tout lieu pris depuis 8 s et absent de randomizer_ap_lieux.txt y est ajouté. Le client l'envoie, ou l'enverra
 * à sa prochaine connexion. Un envoi ne s'annule pas, donc :
 * - la sauvegarde doit être née dans cette seed (ETAT_NEE_ICI), ou, si elle date d'avant, être déjà connue aux trois quarts ;
 * - les deux drapeaux que le jeu allume aussi lui-même sont laissés de côté (20 : bhd.exe+B3EE3 ; 207 : bhd.exe+AB7E3). */
#define ETAT_NEE_ICI 0x20u
static BYTE g_lieu_connu[NB_LIEUX_CARTE], g_lieu_depuis[NB_LIEUX_CARTE];
static volatile LONG g_np_marquer;

static void lieu_connu(DWORD piece, DWORD emp0, DWORD ancien, DWORD emp3)
{
    int i, trouve = -1, nb = 0;
    for (i = 0; i < NB_LIEUX_CARTE; i++) {
        const LieuCarte *l = &g_lieux_carte[i];
        if (l->piece != piece || l->empreinte0 != emp0 || l->ancien != ancien || (emp3 && l->empreinte3 != emp3)) continue;
        trouve = i;
        nb++;
    }
    if (nb == 1) g_lieu_connu[trouve] = 1;      /* plusieurs (ancienne ligne sans empreinte3) : on ne sait pas lequel, il sera renvoyé */
}

static void ap_rattraper(void)
{
    static int lu;
    char chemin[MAX_PATH], ligne[64];
    DWORD bloc, reposes, piece = 0;
    LONG perso, difficulte;
    EtatPartie *e;
    FILE *f;
    int i, pris = 0, manquants = 0, prets = 0;
    _snprintf(chemin, MAX_PATH, "%srandomizer_ap_lieux.txt", g_dossier);
    if (!lu) {
        lu = 1;
        if ((f = fopen(chemin, "rb")) != NULL) {
            while (fgets(ligne, sizeof ligne, f)) {
                unsigned long p, e0, a, e3 = 0;
                if (sscanf(ligne, "%lX %lX %lu %lX", &p, &e0, &a, &e3) >= 3) lieu_connu(p, e0, a, e3);
            }
            fclose(f);
        }
    }
    perso = perso_jeu();
    difficulte = difficulte_jeu();
    if (hors_partie() || g_coupe || !bonne_difficulte() || !piece_actuelle(&piece) || !piece || !(bloc = bloc_drapeaux()) ||
        perso < 0 || perso > 1 || difficulte < 0 || difficulte > 3) {
        memset(g_lieu_depuis, 0, sizeof g_lieu_depuis);
        return;
    }
    if (g_exa_attente || g_ap_lu != g_ap_ecrit) return;                    /* une prise est en cours : son envoi normal va suivre */
    for (i = 0; i < MAX_PRISES; i++) if (g_prise_evt[i]) return;
    e = etat_partie(0);
    reposes = e ? e->reserve[0] : 0;
    for (i = 0; i < NB_LIEUX_CARTE; i++) {
        const LieuCarte *l = &g_lieux_carte[i];
        int r = rang_repose(l->drapeau);
        if (!(l->scenarios >> (perso * 4 + difficulte) & 1) || !l->empreinte0 || l->drapeau == 20 || l->drapeau == 207) continue;
        if (!drapeau_carte(bloc, DRAPEAUX_RAMASSES, l->drapeau) && !(r >= 0 && (reposes >> r & 1))) { g_lieu_depuis[i] = 0; continue; }
        pris++;
        if (g_lieu_connu[i]) continue;
        manquants++;
        if (g_lieu_depuis[i] < 8) g_lieu_depuis[i]++;
        if (g_lieu_depuis[i] >= 8) prets++;
    }
    if (InterlockedExchange(&g_np_marquer, 0) && pris <= 3) { etat_noter(ETAT_NEE_ICI); e = etat_partie(0); }
    if (!prets || !e) return;
    if (!(e->drapeaux & ETAT_NEE_ICI) && manquants * 4 > pris) {
        static int dit;
        if (!dit++) journal("Archipelago : %d lieu(x) pris sur %d absents de la liste, sauvegarde peut-etre d'une autre partie : rien n'est envoye.",
                            manquants, pris);
        return;
    }
    if (!(f = fopen(chemin, "ab"))) return;
    for (i = 0; i < NB_LIEUX_CARTE; i++) {
        const LieuCarte *l = &g_lieux_carte[i];
        if (g_lieu_connu[i] || g_lieu_depuis[i] < 8) continue;
        fprintf(f, "%03lX %08lX %lu %08lX\r\n", (unsigned long)l->piece, (unsigned long)l->empreinte0, (unsigned long)l->ancien,
                (unsigned long)l->empreinte3);
        g_lieu_connu[i] = 1;
        journal("Archipelago : lieu pris mais jamais envoye (piece %03lX, objet d'origine %lu), rattrape.", (unsigned long)l->piece,
                (unsigned long)l->ancien);
    }
    fclose(f);
}

/* Touche du clavier, lue à chaque image : sur la carte, ses points ; pendant la partie, la grille et le plan de la pièce. */
static int points_et_touche(PointCarte *p, int max)
{
    static int avant;
    int appui = 0;
    DWORD pid = 0;
    if ((g_carte_vue > 0 || ((g_reglages[R_GRILLE] || g_reglages[R_PLAN]) && g_joueur_plan)) && g_touche_tracker && g_reglages[R_TOUCHE]) {
        GetWindowThreadProcessId(GetForegroundWindow(), &pid);
        appui = pid == GetCurrentProcessId() && !interface_clavier_bloque() && (GetAsyncKeyState(g_touche_tracker) & 0x8000) != 0;
        if (appui && !avant) {
            volatile LONG *c = g_carte_vue > 0 ? &g_carte_cachee : &g_grille_cachee;
            InterlockedExchange(c, !*c);
        }
        avant = appui;
    }
    return points_carte(p, max);
}

static void demarrer_tracker(void)
{
    static const BYTE motif[11] = { 0x8B, 0x83, 0xAC, 0x60, 0x00, 0x00, 0x83, 0xF8, 0x03, 0x0F, 0x84 };
    static const BYTE debut[16] = { 0x81, 0xEC, 0x94, 0x00, 0x00, 0x00, 0x55, 0x8B, 0xE9, 0x56, 0x8B, 0x8D, 0x68, 0x62, 0x00, 0x00 };
    DWORD m = chercher_code(motif, sizeof motif), ancienne, inutile;
    BYTE *a = (BYTE *)(m + 0x18);                     /* 8B CB E8 ........ : mov ecx,ebx ; call */
    if (!m || !lisible(a, 7, 0) || a[0] != 0x8B || a[1] != 0xCB || a[2] != 0xE8 ||
        (g_carte_suite = (DWORD)a + 7 + *(DWORD *)(a + 3), !lisible((void *)g_carte_suite, sizeof debut, 0)) ||
        memcmp((void *)g_carte_suite, debut, sizeof debut) != 0) {
        journal("Tracker : ecran de carte introuvable dans le code du jeu, rien n'est affiche.");
        return;
    }
    if (!VirtualProtect(a + 3, 4, PAGE_EXECUTE_READWRITE, &ancienne)) return;
    InterlockedExchange((LONG *)(a + 3), (LONG)((DWORD)carte_entree - ((DWORD)a + 7)));
    VirtualProtect(a + 3, 4, ancienne, &inutile);
    FlushInstructionCache(GetCurrentProcess(), a, 7);
    remplir_contenu();
    messages_points(points_et_touche, liste_carte);
    messages_grille(grille_objets, plan_piece);
    journal("Tracker actif : %d lieux connus (bhd.exe+%lX).", NB_LIEUX_CARTE, (unsigned long)((DWORD)a - BASE_JEU));
}

/* « F1 : réglages de l'interface », une fois par lancement en arrivant dans une partie, tant que le menu n'a jamais été ouvert. */
static void annoncer_interface(void)
{
    static int fait, tours;
    DWORD piece;
    if (fait) return;
    if (hors_partie() || !piece_actuelle(&piece) || !piece) { tours = 0; return; }
    if (++tours < 20) return;                         /* 5 secondes dans la partie */
    fait = 1;
    interface_annonce();
}

/* « Malle n'importe où : B ou L3 + R3 », une fois par partie à portes aléatoires (noté dans la sauvegarde), sauf si une vraie
 * malle a déjà été trouvée. */
static void annoncer_malle(void)
{
    static int fait, tours;                           /* fait : l'état de la partie ne peut pas être écrit, une fois par lancement */
    DWORD piece;
    if (!g_malle_partout || g_ap || fait) return;
    if (hors_partie() || !piece_actuelle(&piece) || !piece || !malle_distance_possible() || etat_a(ETAT_MALLE_DITE)) { tours = 0; return; }
    if (++tours < 20) return;                         /* 5 secondes dans la partie */
    tours = 0;
    etat_noter(ETAT_MALLE_DITE);
    if (!etat_a(ETAT_MALLE_DITE)) fait = 1;
    interface_annonce_malle(g_boutons_malle);
    journal("Malle a distance : touche rappelee au joueur.");
}

/* Menu de réglages ouvert : le jeu ne lit pas le clavier. Sa lecture (DirectInput et GetAsyncKeyState, bhd.exe+386AA0 du vidage,
 * __thiscall, 1 argument) n'est appelée que d'un endroit, avec un état des touches remis à zéro juste avant : il suffit de ne pas
 * l'appeler. Seul l'appel est détourné, pas la fonction : le BhdTool peut garder la sienne. */
DWORD g_clavier_suite;
int __attribute__((used, cdecl)) clavier_cache(void) { return interface_clavier_bloque(); }
void clavier_entree(void);
__asm__(".globl _clavier_entree\n_clavier_entree:\n\tpushal\n\tcall _clavier_cache\n\ttestl %eax, %eax\n\tpopal\n\tjnz 1f\n"
        "\tjmp *_g_clavier_suite\n1:\tret $4\n");

static void demarrer_menu(void)
{
    static const BYTE motif[20] = { 0x80, 0xB8, 0x51, 0x25, 0x00, 0x00, 0x00, 0x74, 0x0F, 0x80, 0xBF, 0x00, 0x0A, 0x00, 0x00, 0x00, 0x74, 0x06,
                                    0x53, 0xE8 };
    DWORD m = chercher_code(motif, sizeof motif), ancienne, inutile;
    BYTE *a = (BYTE *)(m + 20);
    if (!m || !lisible(a, 4, 0) || (g_clavier_suite = (DWORD)a + 4 + *(DWORD *)a, !lisible((void *)g_clavier_suite, 8, 0)) ||
        !VirtualProtect(a, 4, PAGE_EXECUTE_READWRITE, &ancienne)) {
        journal("Menu en jeu : lecture du clavier introuvable, le jeu lira aussi les touches pendant le menu.");
        return;
    }
    InterlockedExchange((LONG *)a, (LONG)((DWORD)clavier_entree - ((DWORD)a + 4)));
    VirtualProtect(a, 4, ancienne, &inutile);
    FlushInstructionCache(GetCurrentProcess(), a, 4);
    journal("Menu en jeu pret (clavier : bhd.exe+%lX).", (unsigned long)((DWORD)a - 1 - BASE_JEU));
}

/* ------------------------------------------------ musiques (27/12/2026)
 *
 * Chaque pièce a une fiche de musiques (STQR, version 2) : +0x08 nombre de musiques, +0x20 position du tableau, 36 octets par
 * musique : position du chemin, taille du fichier, échantillons, canaux, fréquence, début et fin de boucle, type, 3. INT3 en
 * bhd.exe+47345B du vidage (mov ebx,[ecx+8] ; ECX = la fiche, relue du disque à chaque fois), cherché par motif au
 * lancement (le code du jeu a bougé par endroits depuis le vidage), juste après le contrôle de l'en-tête :
 * la fiche est corrigée en mémoire d'après randomizer_musiques.txt (écrit par l'appli, musiques_jeu.py). Les noms ont tous
 * 4 lettres (sg65, zr00) : le chemin « sound\bgm\wav\sg65\sg65 » est changé sur place. */
static DWORD g_adr_musiques;                          /* 0 : pas trouvé */
static const BYTE g_musiques_attendu[9] = { 0x8B, 0x59, 0x08, 0x89, 0x9E, 0x90, 0x00, 0x00, 0x00 };
static volatile LONG g_musiques_pose;
typedef struct { char nom[5], autre[5]; DWORD v[6]; volatile LONG vue, ici, refusee; LONG notee; } Musique;    /* ici : dans la dernière fiche lue */
#define MAX_MUSIQUES 128
static Musique g_musiques[MAX_MUSIQUES];
static int g_nb_musiques;

static void lire_musiques(void)
{
    char chemin[MAX_PATH], ligne[256];
    int absentes = 0;
    FILE *f;
    _snprintf(chemin, MAX_PATH, "%srandomizer_musiques.txt", g_dossier);
    if ((f = fopen(chemin, "rb")) == NULL) return;
    while (g_nb_musiques < MAX_MUSIQUES && fgets(ligne, sizeof ligne, f)) {
        Musique *m = &g_musiques[g_nb_musiques];
        WIN32_FILE_ATTRIBUTE_DATA a;
        if (ligne[0] == '#') continue;
        if (sscanf(ligne, "%4s %4s %lu %lu %lu %lu %ld %ld", m->nom, m->autre, &m->v[0], &m->v[1], &m->v[2], &m->v[3],
                   (long *)&m->v[4], (long *)&m->v[5]) != 8 || strlen(m->nom) != 4 || strlen(m->autre) != 4) continue;
        /* le fichier doit être là, avec la bonne taille : sinon le jeu garde sa musique */
        _snprintf(chemin, MAX_PATH, "%snativePC\\sound\\bgm\\wav\\%s\\%s.sngw", g_dossier, m->autre, m->autre);
        if (!GetFileAttributesExA(chemin, GetFileExInfoStandard, &a) || a.nFileSizeLow != m->v[0]) { absentes++; continue; }
        g_nb_musiques++;
    }
    fclose(f);
    journal("Musiques : %d changee(s) (randomizer_musiques.txt)%s", g_nb_musiques,
            absentes ? ", des fichiers manquent ou n'ont pas la bonne taille : ces musiques restent celles du jeu." : ".");
}

static void changer_musiques(BYTE *fiche)             /* gestionnaire d'exceptions */
{
    static const char debut[] = "sound\\bgm\\wav\\";
    const DWORD n = sizeof debut - 1;
    DWORD i, nb, table;
    static DWORD derniere;
    if (GetTickCount() - derniere > 5000)              /* une pièce peut lire plusieurs fiches de suite */
        for (i = 0; i < MAX_MUSIQUES; i++) g_musiques[i].ici = 0;
    derniere = GetTickCount();
    if (g_interface && !g_reglages[R_MUSIQUES]) return;                    /* coupées dans le menu en jeu */
    if (!lisible(fiche, 0x38, 1)) return;
    nb = *(DWORD *)(fiche + 8);
    table = *(DWORD *)(fiche + 0x20);
    if (nb > 64 || table > 0x10000 || !lisible(fiche + table, nb * 36, 1)) return;
    for (i = 0; i < nb; i++) {
        DWORD *e = (DWORD *)(fiche + table + i * 36);
        char *c = (char *)fiche + e[0];
        int k;
        if (e[0] > 0x10000 || !lisible(c, n + 10, 1)) continue;
        if (memcmp(c, debut, n) != 0 || c[n + 4] != '\\' || memcmp(c + n, c + n + 5, 4) != 0) continue;
        /* sg51_J, annonces de la version japonaise : comme sg51 */
        if (c[n + 9] != 0 && (!lisible(c, n + 12, 1) || memcmp(c + n + 9, "_J", 3) != 0)) continue;
        for (k = 0; k < g_nb_musiques; k++) {
            Musique *m = &g_musiques[k];
            if (memcmp(c + n, m->nom, 4) != 0) continue;
            if (m->refusee) break;
            m->ici = 1;
            memcpy(c + n, m->autre, 4);
            memcpy(c + n + 5, m->autre, 4);
            c[n + 9] = 0;
            memcpy(e + 1, m->v, sizeof m->v);
            InterlockedIncrement(&m->vue);
            break;                                     /* une seule fois : jamais sg65 -> sg0e -> autre chose */
        }
    }
}

/* « Musique d'origine ici » (menu en jeu, Jojo, 31/12/2026) : les musiques changées de la dernière fiche lue sont refusées, gardées dans
 * randomizer_musiques_refusees.txt (« musique remplaçante », donc un nouveau tirage n'est pas concerné). */
static void musiques_refusees(void)                   /* au lancement */
{
    char chemin[MAX_PATH], ligne[64], a[8], b[8];
    FILE *f;
    int k;
    _snprintf(chemin, MAX_PATH, "%srandomizer_musiques_refusees.txt", g_dossier);
    if ((f = fopen(chemin, "rb")) == NULL) return;
    while (fgets(ligne, sizeof ligne, f))
        if (sscanf(ligne, "%4s %4s", a, b) == 2)
            for (k = 0; k < g_nb_musiques; k++)
                if (!strcmp(g_musiques[k].nom, a) && !strcmp(g_musiques[k].autre, b)) g_musiques[k].refusee = 1;
    fclose(f);
}

static int refuser_musique(void)
{
    char chemin[MAX_PATH];
    FILE *f;
    int k, n = 0;
    _snprintf(chemin, MAX_PATH, "%srandomizer_musiques_refusees.txt", g_dossier);
    for (k = 0; k < g_nb_musiques; k++) {
        if (!g_musiques[k].ici || g_musiques[k].refusee) continue;
        g_musiques[k].refusee = 1;
        n++;
        if ((f = fopen(chemin, "ab")) != NULL) { fprintf(f, "%s %s\r\n", g_musiques[k].nom, g_musiques[k].autre); fclose(f); }
        journal("Musique : %s refusee par le joueur, %s revient.", g_musiques[k].autre, g_musiques[k].nom);
    }
    return n;
}

static void ecrire_musiques_vues(void)
{
    int k;
    for (k = 0; k < g_nb_musiques; k++)
        if (g_musiques[k].vue && !g_musiques[k].notee) {
            g_musiques[k].notee = 1;
            journal("Musique : %s jouee a la place de %s.", g_musiques[k].autre, g_musiques[k].nom);
        }
}

/* ------------------------------------------------ bruitages (27/12/2026)
 *
 * En chargeant une banque de sons (SBKR, bhd.exe+4B8AD0 du vidage), le jeu lit le chemin de chaque son dans un tampon de 64
 * octets sur la pile ([esp+0x44]), puis le demande. INT3 entre les deux (lea eax,[esp+0x44], cherché par motif) : on change
 * le chemin d'après randomizer_sons.txt (écrit par l'appli, sons_jeu.py) : « em\\em00\\wav\\19 0123 » charge
 * sound\\se\\zr\\wav\\0123 (nativePC, copie faite par l'appli) à la place de sound\\se\\em\\em00\\wav\\19. */
static const BYTE g_bruitages_motif[21] = { 0x8A, 0x08, 0x40, 0x84, 0xC9, 0x75, 0xF9, 0x2B, 0xC2, 0x74, 0x35,
                                            0x8B, 0x4C, 0x24, 0x14, 0x8D, 0x44, 0x24, 0x44, 0x8B, 0x3D };
static DWORD g_adr_bruitages;                         /* 0 : pas trouvé */
static volatile LONG g_bruitages_pose, g_bruitages_changes;
typedef struct { char nom[36], autre[6]; } Bruitage;
#define MAX_BRUITAGES 6000
static Bruitage *g_bruitages;                         /* triés par nom */
static int g_nb_bruitages;

static int comparer_bruitages(const void *a, const void *b)
{
    return strcmp(((const Bruitage *)a)->nom, ((const Bruitage *)b)->nom);
}

static void lire_bruitages(void)
{
    char chemin[MAX_PATH], ligne[128];
    int absents = 0;
    FILE *f;
    _snprintf(chemin, MAX_PATH, "%srandomizer_sons.txt", g_dossier);
    if ((f = fopen(chemin, "rb")) == NULL) return;
    g_bruitages = calloc(MAX_BRUITAGES, sizeof *g_bruitages);
    while (g_bruitages && g_nb_bruitages < MAX_BRUITAGES && fgets(ligne, sizeof ligne, f)) {
        Bruitage *b = &g_bruitages[g_nb_bruitages];
        if (ligne[0] == '#' || sscanf(ligne, "%35s %4s", b->nom, b->autre) != 2 || strlen(b->autre) != 4) continue;
        _snprintf(chemin, MAX_PATH, "%snativePC\\sound\\se\\zr\\wav\\%s.xsew", g_dossier, b->autre);
        if (GetFileAttributesA(chemin) == INVALID_FILE_ATTRIBUTES) { absents++; continue; }
        g_nb_bruitages++;
    }
    fclose(f);
    if (g_nb_bruitages) qsort(g_bruitages, g_nb_bruitages, sizeof *g_bruitages, comparer_bruitages);
    journal("Bruitages : %d change(s) (randomizer_sons.txt), %d fichier(s) absent(s) : ces sons restent ceux du jeu.",
            g_nb_bruitages, absents);
}

static void changer_bruitage(char *chemin)            /* gestionnaire d'exceptions ; tampon de 64 octets */
{
    static const char debut[] = "sound\\se\\";
    const size_t n = sizeof debut - 1;
    Bruitage cle, *b;
    if (g_interface && !g_reglages[R_BRUITAGES]) return;                   /* coupés dans le menu en jeu */
    if (!lisible(chemin, 64, 1) || memcmp(chemin, debut, n) != 0) return;
    memcpy(cle.nom, chemin + n, sizeof cle.nom - 1);
    cle.nom[sizeof cle.nom - 1] = 0;
    b = bsearch(&cle, g_bruitages, g_nb_bruitages, sizeof *g_bruitages, comparer_bruitages);
    if (!b) return;
    memcpy(chemin + n, "zr\\wav\\", 7);
    memcpy(chemin + n + 7, b->autre, 5);
    InterlockedIncrement(&g_bruitages_changes);
}

static void ecrire_bruitages_vus(void)                /* quand le compte ne bouge plus : une ligne par chargement */
{
    static LONG avant, note;
    LONG n = g_bruitages_changes;
    if (n == avant && n != note) {
        journal("Bruitages : %ld son(s) change(s) pour cette piece ou cet ennemi (%ld en tout).", (long)(n - note), (long)n);
        note = n;
    }
    avant = n;
}

/* ------------------------------------------------ portes (18/12/2026)
 *
 * Au chargement d'une pièce, bhd.exe+47DE70.. copie chaque fiche de porte des données de la pièce (ECX, tableau
 * [[ebp+0x60]+0x78], numéro EBX) dans un objet porte (ESI, vtable 0xC23408), 0x4C octets : +0x10..+0x2C zone
 * (4 coins x, z ?), +0x30/+0x34/+0x38 position d'arrivée, +0x40 stage, +0x41 pièce, +0x42 caméra, +0x43 serrure,
 * +0x48 angle (mêmes champs que le randomizer de Benn, setDoorByID). INT3 en +47DF7B (mov eax,[edi+8], juste après
 * la copie) : relevé exact (lignes « Porte ») et essai TestPorte=PIECE:N=DEST:CAMERA@X,Y,Z,ANGLE[;…] (hexa pour
 * PIECE, N, DEST et CAMERA ; DEST = stage et pièce, ex. 105) : la porte n° N de PIECE mène à DEST. */
#define ADR_PORTE_COPIE (BASE_JEU + 0x7DF7Bu)
static const BYTE g_porte_copie_attendu[6] = { 0x8B, 0x47, 0x08, 0x8B, 0x4F, 0x04 };
static volatile LONG g_porte_copie_pose;
typedef struct { DWORD piece, n; BYTE o[0x4C]; int modifiee; } PorteVue;
#define MAX_PORTES_VUES 64
static PorteVue g_portes_vues[MAX_PORTES_VUES];
static volatile LONG g_pv_ecrit, g_pv_lu;
#define MAX_TEST_PORTES 16
typedef struct { DWORD piece, n, dest, camera; float pos[3], angle; } TestPorte;
static TestPorte g_test_porte[MAX_TEST_PORTES];
static int g_nb_test_porte;

/* Fusil du mur de Mansion 1F - Living Room (116), portes aléatoires (Nefer, 27/12/2026 : mur vide, sortie bloquée). Le fusil n'est
 * « en place » (g1 n.0x6D) que depuis la première visite de Mansion 1F - Marble Room (115) : son code (bhd.exe+4AB31C) allume
 * g1 n.0x6C (pièce déjà vue) et n.0x6D. Arrivé au salon par une autre porte, le jeu croyait le fusil déjà pris. On allume les deux
 * d'avance, dès la première pièce ; n.0x6C déjà allumé : plus rien à faire, le jeu suit seul la suite (fusil pris, fusil cassé). */
static volatile LONG g_fusil_mur_pose;

/* Serrures de la seed dans le journal (Nefer, 27/12/2026 : Residence 1F - Room 002 (406) -> Mansion - Main Hall (106), clé de l'armure,
 * franchie sans la clé puis fermée au retour) : à l'entrée d'une pièce, ses portes à clé et l'état de leur drapeau ; puis chaque
 * drapeau qui s'allume (groupe 4, n. 0x80 et suivants, bloc + 0x124). */
/* Porte à clé franchie sans la clé (Nefer : 406 -> 106) : bhd.exe+47D706 fait passer le personnage par une porte demandée par une
 * scène ([scène+0x680]) sans regarder la serrure ; au retour, elle était fermée. Drapeau à allumer pour le passage avant -> piece,
 * ou 0 : rien si une porte sans clé y mène aussi, si l'une des serrures est déjà ouverte, ou s'il y en a plusieurs. */
static DWORD serrure_franchie(DWORD avant, DWORD piece, const DWORD *mots)
{
    DWORD drapeau = 0;
    int k;
    for (k = 0; k < g_nb_portes_seed; k++) {
        const PorteSeed *p = &g_portes_seed[k];
        if (p->piece != avant || p->dest != piece) continue;
        if (p->drapeau < 128 || p->drapeau > 255 || p->serrure == 255 || (drapeau && drapeau != p->drapeau)) return 0;
        if (mots[(p->drapeau - 128) >> 5] >> (p->drapeau & 31) & 1) return 0;
        drapeau = p->drapeau;
    }
    return drapeau;
}

static void noter_serrures(void)                      /* fil de surveillance */
{
    static DWORD piece_avant, avant[4];
    static int nb, connu;
    DWORD piece = 0, bloc = bloc_drapeaux(), mots[4];
    int i, k;
    if (!g_nb_portes_seed || g_coupe || !bloc || hors_partie() || !bonne_difficulte() || !piece_actuelle(&piece) || !piece) { connu = 0; piece_avant = 0; return; }
    if (!copier(bloc + 0x124 + 0x10, mots, sizeof mots)) return;
    for (i = 0; i < 128 && connu && nb < 400; i++)
        if ((mots[i >> 5] & ~avant[i >> 5]) >> (i & 31) & 1) {
            nb++;
            journal("Serrure ouverte : drapeau %d (piece %lX).", 128 + i, (unsigned long)piece);
        }
    memcpy(avant, mots, sizeof avant);
    connu = 1;
    if (piece == piece_avant) return;
    if (piece_avant && (i = (int)serrure_franchie(piece_avant, piece, mots)) != 0 && lisible((void *)(bloc + 0x124 + (i >> 5) * 4), 4, 1)) {
        InterlockedOr((volatile LONG *)(bloc + 0x124 + (i >> 5) * 4), (LONG)(1u << (i & 31)));
        mots[(i - 128) >> 5] |= 1u << (i & 31);
        memcpy(avant, mots, sizeof avant);
        journal("Porte a cle franchie sans la cle : %lX -> %lX, drapeau %d allume pour pouvoir revenir.", (unsigned long)piece_avant, (unsigned long)piece, i);
    }
    piece_avant = piece;
    for (k = 0; k < g_nb_portes_seed && nb < 400; k++) {
        const PorteSeed *p = &g_portes_seed[k];
        if (p->piece != piece || p->drapeau < 128 || p->serrure == 255) continue;
        nb++;
        journal("Porte a cle : piece %lX n %lu -> %lX, serrure %lu, drapeau %lu %s.", (unsigned long)piece, (unsigned long)p->n,
                (unsigned long)p->dest, (unsigned long)p->serrure, (unsigned long)p->drapeau,
                mots[(p->drapeau - 128) >> 5] >> (p->drapeau & 31) & 1 ? "allume (ouverte)" : "eteint (fermee)");
    }
}
static void poser_fusil_mur(void)                     /* gestionnaire d'exceptions */
{
    DWORD bloc = bloc_drapeaux(), *mot = (DWORD *)(bloc + 0x24 + (0x6C >> 5) * 4);
    if (!bloc || !lisible(mot, 4, 1) || (*mot & 1u << (0x6C & 31))) return;
    *mot |= 1u << (0x6C & 31) | 1u << (0x6D & 31);
    InterlockedExchange(&g_fusil_mur_pose, 1);
}

/* Piège du fusil (Marble Room 115 / Living Room 116 ; Nefer, partie AP du 31/12/2026, enfermé dans le salon) : un autre
 * objet pris au mur laisse le râtelier vide, donc le piège part et ferme les portes. Quand la seed met autre chose que
 * le fusil au mur, le piège est coupé, comme si le fusil cassé était posé : le jeu ne le lance que si le mur est vide, à
 * deux endroits (115 : bhd.exe+AB3EB ; 116 : bhd.exe+ABB43), « jne » -> « jmp ». Rétabli hors de la partie de la seed. */
static void regler_piege_fusil(void)
{
    static const struct { DWORD rva; BYTE saut; } endroits[2] = { { 0xAB3EBu, 0x22 }, { 0xABB43u, 0x65 } };
    static int seed_autre = -1, refuse, coupe;
    int i, voulu;
    if (seed_autre < 0)
        for (seed_autre = 0, i = 0; i < g_nb; i++)
            if (g_seed[i].piece == 0x116 && g_seed[i].ancien == 6 && g_seed[i].id != 6) seed_autre = 1;
    voulu = seed_autre && !g_coupe && bonne_difficulte();
    if (refuse || voulu == coupe) return;
    for (i = 0; i < 2; i++) {
        BYTE *p = (BYTE *)(BASE_JEU + endroits[i].rva);
        if (!lisible(p, 2, 0) || p[0] != (coupe ? 0xEB : 0x75) || p[1] != endroits[i].saut) {
            refuse = 1;
            journal("Piege du fusil : code inattendu en bhd.exe+%lX, rien n'est change.", (unsigned long)endroits[i].rva);
            return;
        }
    }
    for (i = 0; i < 2; i++) {
        BYTE *p = (BYTE *)(BASE_JEU + endroits[i].rva);
        DWORD ancienne, inutile;
        if (!VirtualProtect(p, 1, PAGE_EXECUTE_READWRITE, &ancienne)) { refuse = 1; return; }
        *p = voulu ? 0xEB : 0x75;
        VirtualProtect(p, 1, ancienne, &inutile);
        FlushInstructionCache(GetCurrentProcess(), p, 1);
    }
    coupe = voulu;
    journal("Piege du fusil (115 / 116) %s.", voulu ? "coupe : la seed met un autre objet au mur" : "retabli");
}

/* Portes que le jeu referme selon l'histoire (Nico, 29/12/2026), gênantes seulement quand les portes sont mélangées : on peut y
 * arriver dans n'importe quel ordre, sans pouvoir remplir la condition. Tout se passe à l'entrée de la pièce ou à une prise :
 * - Laboratory B1 - Entrance (500), ascenseur (porte n° 2) : coupé une fois le Tyrant battu (drapeau 1, 0xD7), et tant que l'on
 *   porte la capsule pleine (1, 0x153 sans 0x10E). bhd.exe+C7100 va droit au cas « allumée » (+C7243) ; +C7068 et +C7378 sautent la coupure.
 * - Laborartory B3 - Cell Entrance (50B), porte de la cellule : coupée tant qu'elle n'a pas été examinée (1, 0xE0). +CAD78 : retour.
 * - Boulder Passage 1 (30B), porte n° 1 : verrouillée quand on prend le lance-flammes, jusqu'à ce qu'on le repose (1, 0x5C).
 *   +236FE3 : prise sans piège, comme avec un autre objet ; +2369DA : la porte s'ouvre même dans une partie où il est déjà parti.
 * - Straight Passage (30D), porte n° 1 : ouverte seulement avec le lance-flammes au mur (1, 0x57). +BB1E1 : toujours ;
 *   +2385E1 : reprendre le lance-flammes ne la coupe plus.
 * Rien n'est écrit dans la partie ; rétabli hors de la partie de la seed. */
static void regler_portes_histoire(void)
{
    static const struct { DWORD rva; BYTE n, jeu[8], nous[8]; } e[8] = {
        { 0xC7100u, 8, { 0x8B, 0x0D, 0xC8, 0x2F, 0xCF, 0x00, 0x68, 0xD7 }, { 0xE9, 0x3E, 0x01, 0x00, 0x00, 0x00, 0x68, 0xD7 } },
        { 0xC7068u, 2, { 0x8B, 0x0D }, { 0xEB, 0x5C } },
        { 0xC7378u, 2, { 0x8B, 0x0D }, { 0xEB, 0x5C } },
        { 0xCAD78u, 2, { 0x8B, 0x0D }, { 0xC3, 0x0D } },
        { 0x236FE3u, 2, { 0x0F, 0x85 }, { 0x90, 0xE9 } },
        { 0x2369DAu, 2, { 0x74, 0x2A }, { 0xEB, 0x2A } },
        { 0xBB1E1u, 2, { 0x74, 0x34 }, { 0x90, 0x90 } },
        { 0x2385E1u, 2, { 0x74, 0x0D }, { 0xEB, 0x20 } } };
    static int refuse, ouvert;
    int i, voulu = g_nb_portes_seed && !g_coupe && bonne_difficulte();
    if (refuse || voulu == ouvert) return;
    for (i = 0; i < 8; i++) {
        BYTE *p = (BYTE *)(BASE_JEU + e[i].rva);
        if (!lisible(p, 8, 0) || memcmp(p, ouvert ? e[i].nous : e[i].jeu, e[i].n)) {
            refuse = 1;
            journal("Portes de l'histoire : code inattendu en bhd.exe+%lX, rien n'est change.", (unsigned long)e[i].rva);
            return;
        }
    }
    for (i = 0; i < 8; i++) {
        BYTE *p = (BYTE *)(BASE_JEU + e[i].rva);
        const BYTE *b = voulu ? e[i].nous : e[i].jeu;
        DWORD ancienne, inutile;
        if (!VirtualProtect(p, 8, PAGE_EXECUTE_READWRITE, &ancienne)) { refuse = 1; return; }
        if (e[i].n == 8) {                            /* d'un coup : le jeu peut être en train de lire ce code */
            LONG64 nouveau, avant;
            memcpy(&nouveau, b, 8);
            memcpy(&avant, p, 8);
            InterlockedCompareExchange64((volatile LONG64 *)p, nouveau, avant);
        } else
            *(volatile WORD *)p = (WORD)(b[0] | b[1] << 8);
        VirtualProtect(p, 8, ancienne, &inutile);
        FlushInstructionCache(GetCurrentProcess(), p, 8);
    }
    ouvert = voulu;
    journal("Portes de l'histoire (500, 50B, 30B, 30D) %s.", voulu ? "laissees ouvertes : portes melangees" : "retablies");
}

static void porte_copiee(CONTEXT *c)                  /* gestionnaire d'exceptions */
{
    DWORD piece = 0;
    int k, modifiee = 0;
    BYTE *o = (BYTE *)c->Esi;
    if (!lisible(o, 0x4C, 1)) return;
    piece_actuelle(&piece);
    if (g_nb_portes_seed && !g_coupe && bonne_difficulte()) {
        if (piece != 0x115) poser_fusil_mur();
        for (k = 0; k < g_nb_portes_seed; k++) {
            const PorteSeed *p = &g_portes_seed[k];
            if (p->piece != piece || p->n != c->Ebx) continue;
            o[0x40] = (BYTE)(p->dest >> 8);
            o[0x41] = (BYTE)(p->dest & 0xFF);
            o[0x42] = (BYTE)p->camera;
            if (p->serrure != 255) o[0x43] = (BYTE)p->serrure;
            if (p->drapeau) *(DWORD *)(o + 0x44) = p->drapeau;
            memcpy(o + 0x30, p->pos, 12);
            memcpy(o + 0x48, &p->angle, 4);
            modifiee = 2;
        }
    }
    for (k = 0; k < g_nb_test_porte; k++) {
        const TestPorte *t = &g_test_porte[k];
        if (t->piece != piece || t->n != c->Ebx) continue;
        o[0x40] = (BYTE)(t->dest >> 8);
        o[0x41] = (BYTE)(t->dest & 0xFF);
        o[0x42] = (BYTE)t->camera;
        memcpy(o + 0x30, t->pos, 12);
        memcpy(o + 0x48, &t->angle, 4);
        modifiee = 1;
    }
    if ((g_releve || g_test_ennemis || modifiee == 1) && g_pv_ecrit - g_pv_lu < MAX_PORTES_VUES) {
        PorteVue *v = &g_portes_vues[g_pv_ecrit % MAX_PORTES_VUES];
        v->piece = piece;
        v->n = c->Ebx;
        memcpy(v->o, o, 0x4C);
        v->modifiee = modifiee;
        InterlockedIncrement(&g_pv_ecrit);
    }
}

/* Ascenseurs avec les portes aléatoires (Nico et Nefer, 27/12/2026 : la cabine ramène à son point de départ). Le code de ces pièces
 * choisit le sens d'après la pièce d'avant ([partie+0xE4720] stage, +0xE4724 pièce) : Mansion - Kitchen Elevator (200) ne monte que si
 * l'on vient de Mansion B1 - Kitchen (21C), Laboratory - Elevator to Main Laboratory (515) ne descend que si l'on vient de
 * Laboratory B3 - Elevator Entry (50C) ; sinon, c'est l'autre sens. Juste après que le jeu a noté la pièce d'avant
 * (bhd.exe+8B308, avant le chargement), on y met la pièce d'origine de ce côté de la cabine, reconnue à la position d'arrivée
 * ([edi+0x250] position, +0x264 stage, +0x268 pièce). Sans portes mélangées, la valeur est déjà la bonne. */
#define ADR_PIECE_AVANT (BASE_JEU + 0x8B30Du)
static const BYTE g_piece_avant_attendu[6] = { 0x8B, 0x0D, 0x28, 0x2F, 0xCF, 0x00 };
static volatile LONG g_piece_avant_pose, g_ascenseur_note;
static const struct { DWORD piece, origine; float x, z; } g_cabines[] = {
    { 0x200, 0x21C, 108.36f, -111.52f }, { 0x200, 0x213, 113.56f, -104.96f },
    { 0x515, 0x50C, -13.35f, 32.78f },   { 0x515, 0x514, -8.58f, 35.44f } };

static DWORD origine_cabine(DWORD piece, float x, float z)     /* 0 : pas une cabine, ou position inconnue */
{
    int k;
    for (k = 0; k < (int)(sizeof g_cabines / sizeof *g_cabines); k++) {
        float dx = x - g_cabines[k].x, dz = z - g_cabines[k].z;
        if (g_cabines[k].piece == piece && dx * dx + dz * dz < 1.0f) return g_cabines[k].origine;
    }
    return 0;
}

static void piece_avant_notee(const CONTEXT *c)       /* gestionnaire d'exceptions */
{
    DWORD partie, origine, *avant;
    const BYTE *o = (const BYTE *)c->Edi;
    if (!g_nb_portes_seed || g_coupe || !bonne_difficulte() || !lisible((void *)(o + 0x250), 0x1C, 0)) return;
    origine = origine_cabine(*(const DWORD *)(o + 0x264) * 256u + *(const DWORD *)(o + 0x268), *(const float *)(o + 0x250),
                             *(const float *)(o + 0x258));
    partie = *(DWORD *)ADR_PTR_PARTIE;
    avant = (DWORD *)(partie + 0xE4720u);
    if (!origine || !partie || !lisible(avant, 8, 1)) return;
    avant[0] = origine >> 8;
    avant[1] = origine & 0xFF;
    InterlockedExchange(&g_ascenseur_note, (LONG)origine);
}

/* Portes du milieu d'une pièce (Nico, Nefer et Jojo, 28/12/2026 : on passe la porte et on se retrouve du même côté, il faut
 * recommencer). Ces portes mènent dans la même pièce : une fiche par côté, dont l'arrivée est dans sa propre zone. Le jeu cherche
 * la première fiche dont la zone contient un point à 55 devant le personnage ([esp+0x30]) ; les zones se chevauchent, et ce point
 * peut être encore dans celle du côté où l'on est. En bhd.exe+7DC8F (passage accepté, ESI = objet porte, [ebp+8] = personnage),
 * on met l'arrivée du côté vers lequel il regarde. Regard le long de la porte : choix du jeu. Portes de la seed seulement. */
#define ADR_PORTE_MILIEU (BASE_JEU + 0x7DC8Fu)
#define MILIEU_ECART_MAX 150.0f                       /* entre les deux arrivées ; plus loin : pas une simple porte (207) */
static const BYTE g_porte_milieu_attendu[7] = { 0x8B, 0x4D, 0x0C, 0x8B, 0x44, 0x24, 0x18 };
static volatile LONG g_porte_milieu_pose, g_porte_milieu_note;

/* 0 : on laisse a ; 1 : on prend b. pos et devant : x, z du personnage et du point devant lui. */
static int milieu_autre_cote(const float *a, const float *b, float px, float pz, float dx, float dz)
{
    float ex = b[0] - a[0], ez = b[2] - a[2], regard;
    if (ex * ex + ez * ez > MILIEU_ECART_MAX * MILIEU_ECART_MAX) return 0;
    if (ex * ex >= ez * ez) regard = ex > 0 ? dx - px : px - dx;
    else regard = ez > 0 ? dz - pz : pz - dz;
    return regard > 15.0f;                            /* sur 55 : regarde nettement vers b */
}

static void porte_milieu(const CONTEXT *c)            /* gestionnaire d'exceptions */
{
    const PorteSeed *ici = NULL, *autre = NULL, *p;
    const float *perso, *devant = (const float *)(c->Esp + 0x30);
    BYTE *o = (BYTE *)c->Esi;
    DWORD piece = 0, n;
    int k, nb = 0;
    if (!g_nb_portes_seed || g_coupe || !bonne_difficulte() || !piece_actuelle(&piece) || !piece) return;
    if (!lisible(o, 0x4C, 1) || o[0x40] * 256u + o[0x41] != piece || !lisible((void *)(c->Ebp + 8), 4, 0)) return;
    perso = (const float *)(*(DWORD *)(c->Ebp + 8) + 0x40);
    n = *(DWORD *)(c->Esp + 0x18);                    /* numéro de la porte, comme en +7DC92 */
    if (!lisible((void *)perso, 12, 0) || !lisible((void *)devant, 12, 0)) return;
    for (k = 0; k < g_nb_portes_seed; k++) {
        p = &g_portes_seed[k];
        if (p->piece != piece || p->dest != piece) continue;
        nb++;
        if (p->n == n) ici = p; else autre = p;
    }
    if (nb != 2 || !ici || !autre) return;
    p = milieu_autre_cote(ici->pos, autre->pos, perso[0], perso[2], devant[0], devant[2]) ? autre : ici;
    o[0x42] = (BYTE)p->camera;                        /* remis aussi quand on garde « ici » : déjà changé au passage d'avant */
    memcpy(o + 0x30, p->pos, 12);
    memcpy(o + 0x48, &p->angle, 4);
    InterlockedExchange(&g_porte_milieu_note, (LONG)(piece << 8 | (n & 15) << 1 | (p == autre)));
}

static void ecrire_portes_vues(void)
{
    DWORD milieu = (DWORD)InterlockedExchange(&g_porte_milieu_note, 0);
    DWORD origine = (DWORD)InterlockedExchange(&g_ascenseur_note, 0);
    if (origine) journal("Ascenseur : le jeu croit venir de %lX (sens de la cabine, portes melangees).", (unsigned long)origine);
    if (milieu) journal("Porte du milieu : piece %lX n %lu, %s.", (unsigned long)(milieu >> 8), (unsigned long)(milieu >> 1 & 15),
                        milieu & 1 ? "arrivee de l'autre cote mise (le jeu ramenait du meme cote)" : "arrivee du jeu gardee");
    while (g_pv_lu < g_pv_ecrit) {
        const PorteVue *v = &g_portes_vues[g_pv_lu % MAX_PORTES_VUES];
        const BYTE *o = v->o;
        const float *f = (const float *)o;
        journal("Porte\tpiece=%X\tn=%lu\tvers=%X%02X\tcamera=%X\tserrure=%X\tpos=%.2f,%.2f,%.2f\tangle=%.4f"
                "\tzone=%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f\toctets=%02X%02X%02X%02X,%08lX%s",
                v->piece, (unsigned long)v->n, o[0x40], o[0x41], o[0x42], o[0x43],
                (double)f[0x30 / 4], (double)f[0x34 / 4], (double)f[0x38 / 4], (double)f[0x48 / 4],
                (double)f[4], (double)f[5], (double)f[6], (double)f[7], (double)f[8], (double)f[9],
                (double)f[10], (double)f[11], o[0xC], o[0xD], o[0xE], o[0xF], (unsigned long)*(const DWORD *)(o + 0x44),
                v->modifiee == 2 ? "\tMODIFIEE (seed)" : v->modifiee ? "\tMODIFIEE (TestPorte)" : "");
        InterlockedIncrement(&g_pv_lu);
    }
}

static void lire_test_portes(const char *texte)
{
    char copie[512], *morceau, *suite;
    _snprintf(copie, sizeof copie, "%s", texte);
    for (morceau = strtok_r(copie, ";", &suite); morceau && g_nb_test_porte < MAX_TEST_PORTES;
         morceau = strtok_r(NULL, ";", &suite)) {
        TestPorte *t = &g_test_porte[g_nb_test_porte];
        unsigned piece, n, dest, cam;
        if (sscanf(morceau, " %x:%x=%x:%x@%f,%f,%f,%f", &piece, &n, &dest, &cam, &t->pos[0], &t->pos[1], &t->pos[2],
                   &t->angle) != 8) {
            journal("TestPorte : entree illisible : %s", morceau);
            continue;
        }
        t->piece = piece; t->n = n; t->dest = dest; t->camera = cam;
        journal("TestPorte : piece %X, porte n %X -> piece %X, camera %X, position %.1f %.1f %.1f, angle %.3f.", piece, n,
                dest, cam, (double)t->pos[0], (double)t->pos[1], (double)t->pos[2], (double)t->angle);
        g_nb_test_porte++;
    }
}

/* Portes : à chaque changement de pièce, la pièce de départ, la pièce d'arrivée et la position du personnage
 * ([joueur+0x40..+0x48] = x, y, z ; [+0x54] et [+0x5C] = rotation (quaternion y, w) ; relevé TestEnnemis du 17/12 :
 * la même porte donne exactement la même position). Position notée dès que le personnage est dans la nouvelle pièce
 * (pos) et 1,5 s plus tard (pos2) : si elles diffèrent, le joueur avançait déjà. */
static void releve_portes_tour(void)
{
    static DWORD vue = 0xFFFFFFFF, de = 0xFFFFFFFF, depuis;
    static float p0[8];
    static int etape;                 /* 0 : rien ; 1 : première position à prendre ; 2 : seconde à prendre */
    DWORD piece, joueur;
    float f[8];
    if (!piece_actuelle(&piece) || piece == 0) return;
    if (piece != vue) {
        if (vue != 0xFFFFFFFF) { de = vue; etape = 1; }
        vue = piece;
        depuis = GetTickCount();
    }
    if (!etape) return;
    joueur = adresse_joueur();
    if (!joueur || !copier(joueur + 0x40, f, sizeof f)) return;
    if (etape == 1) { memcpy(p0, f, sizeof p0); etape = 2; return; }
    if (GetTickCount() - depuis < 1500) return;
    etape = 0;
    journal("Releve porte\tde=%X\tvers=%X\tpos=%.2f,%.2f,%.2f\trot=%.4f,%.4f\tpos2=%.2f,%.2f,%.2f\trot2=%.4f,%.4f",
            de, piece, (double)p0[0], (double)p0[1], (double)p0[2], (double)p0[5], (double)p0[7],
            (double)f[0], (double)f[1], (double)f[2], (double)f[5], (double)f[7]);
}

/* Forest (One Dangerous Zombie) : bit 0 de [partie+0x28] remis comme la seed le veut (retiré sauf « forest = 1 »),
 * dans une partie de la seed seulement. Vérifié à chaque tour : le jeu le recopie des options à la nouvelle partie. */
static void regler_forest(void)
{
    static int dernier = -1;
    DWORD partie;
    BYTE *b;
    if (g_coupe || !bonne_difficulte() || !lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE))
        return;
    b = (BYTE *)(partie + 0x28);
    if (!lisible(b, 1, 1) || (*b & 1) == (g_forest ? 1 : 0)) return;
    if (g_forest) *b |= 1; else *b &= (BYTE)~1u;
    if (dernier != g_forest) {
        dernier = g_forest;
        journal("Forest (One Dangerous Zombie) : %s pour cette partie (bit 0 de [partie+0x28]).",
                g_forest ? "active (option Pour les fous)" : "retire");
    }
}

/* TestPasserIntro=1 (essai du 18/12/2026, Jill) : à une nouvelle partie, met d'avance les drapeaux d'histoire de
 * l'introduction dans l'état de fin d'intro (copie TestMalle=2 de Jojo, Dining Room après le crochet) et donne le
 * crochet de serrurier que Barry donne à la fin. Bloc des drapeaux = [0xCF2FC8]+0x1F8 = partie+0xE4D28 (adresse fixe
 * 0xC2660C en +0) ; groupe g, numéro n : bit n&31 du mot [bloc + debut(g) + (n>>5)*4] (bhd.exe+4916A0).
 * 1er essai (allumés 7 s après, une fois dans la Dining Room) : trop tard, le code de la pièce teste ces drapeaux à
 * son chargement (bhd.exe+4A3A2A : (0,0x41), (0,0x42), (0,0x44), (1,3)…) et les scènes étaient déjà lancées.
 * 2e essai : dès que la nouvelle partie a rempli le bloc (g0 n.2 allumé), pendant la 1re cinématique, et répété
 * pendant 30 s (le jeu pourrait les remettre à zéro). */
static int g_passer_intro;
static volatile LONG g_passer_intro_arme;
static const DWORD g_intro_jill[][2] = {          /* (décalage dans le bloc, bits) : fin d'intro moins le départ */
    {0x04, 0x0C}, {0x0C, 0x19E}, {0x24, 0x08}, {0xE4, 0x02}, {0x144, 0x70}, {0x184, 0x50} };
/* Chris (intro jouée par Jojo le 18/12/2026, copies 105 -> 103 -> 105 -> 106) : g1 n.3, g5 n.4, g7 n.4. Rien de
 * nouveau à l'arrivée dans le hall (copie faite 3 s après : scène de Wesker peut-être pas finie, à vérifier). */
static const DWORD g_intro_chris[][2] = { {0x04, 0x08}, {0x24, 0x08}, {0x144, 0x10}, {0x184, 0x50} };
/* + g0 n.3 et g7 n.6 (essai 2, 18/12/2026 : la scène de Wesker du hall se jouait encore). g0 n.3 = allumé par la fin
 * des scènes du hall (bhd.exe+5FFA45 pour Chris, +5FFCC1 pour Jill) et testé par le code du hall (+4A4106, +4A446D) ;
 * g7 n.6 = allumé à l'arrivée dans le hall dans l'intro de Jill (supposé commun). */

/* Pose les drapeaux de fin d'intro dans le bloc de la partie ; renvoie 1 (Jill), 2 (Chris), 0 (bloc pas prêt).
 * Appelée aussi depuis le gestionnaire d'exceptions (point d'arrêt de la Dining Room) : pas de journal ici. */
static int poser_drapeaux_intro(DWORD partie)
{
    DWORD *bloc = (DWORD *)(partie + 0xE4D28u);
    size_t i;
    int jill;
    if (!lisible(bloc, 0x1A4, 1) || bloc[0] != BASE_JEU + 0x82660Cu || !lisible((void *)(partie + 0x5110), 1, 0))
        return 0;
    jill = *(BYTE *)(partie + 0x5110) == 1;
    if (jill)
        for (i = 0; i < sizeof g_intro_jill / sizeof g_intro_jill[0]; i++) bloc[g_intro_jill[i][0] / 4] |= g_intro_jill[i][1];
    else
        for (i = 0; i < sizeof g_intro_chris / sizeof g_intro_chris[0]; i++)
            bloc[g_intro_chris[i][0] / 4] |= g_intro_chris[i][1];
    return jill ? 1 : 2;
}

/* Scène d'entrée de Jill dans la Dining Room (Barry) : le code de la pièce (bhd.exe+4A3A10, appelé à son
 * chargement) teste (0,0x41) en +4A3A2A pour la lancer ; les drapeaux posés par la boucle arrivaient une fraction
 * de seconde trop tard (essai 2 de Jojo). Point d'arrêt posé à la nouvelle partie, retiré au premier passage :
 * on pose les drapeaux juste avant le test. Instruction remplacée : push esi (0x56). */
#define ADR_SALLE_105 (BASE_JEU + 0xA3A10u)
static const BYTE g_salle_105_attendu[8] = { 0x56, 0x8B, 0xF1, 0xE8, 0x58, 0xF5, 0xFF, 0xFF };
static volatile LONG g_salle_105_pose, g_salle_105_vue;

/* Cinématiques de la nouvelle partie (18/12/2026) : machine à états bhd.exe+464EE0 ([objet+0x458]).
 * État 0 (+464F19) : si [partie+0xE477C] (reprise) -> état 5 sans vidéo, sinon +464F43 lance la vidéo n.1 (« 01 »,
 * l'arrivée au manoir) avec 488D40. On saute de +464F43 à +464F33 (état 5, comme la reprise) : pas de vidéo.
 * État 20 (+4650BE) : faux chargement (phrase selon la difficulté) tant que le minuteur [objet+0x454] > 0 et que
 * les 3 chargements (482530) ne sont pas finis. On met le minuteur à 0 : il ne reste que le vrai chargement. */
#define ADR_VIDEO_INTRO     (BASE_JEU + 0x64F43u)
#define ADR_VIDEO_INTRO_SUITE (BASE_JEU + 0x64F33u)
#define ADR_FAUX_CHARGEMENT (BASE_JEU + 0x650BEu)
static const BYTE g_video_intro_attendu[6] = { 0x8B, 0x0D, 0x48, 0x94, 0xD5, 0x00 };
static const BYTE g_faux_chargement_attendu[5] = { 0xA1, 0x04, 0x94, 0xD5, 0x00 };
static volatile LONG g_video_intro_pose, g_faux_chargement_pose, g_video_intro_sautee, g_faux_chargement_coupe;
/* Scènes du hall (porte d'entrée, arrivée des personnages) : l'initialisation de la nouvelle partie (bhd.exe+4EE71F)
 * met la pièce de départ en [partie+0xE4750/54/58] = 1, 6, 0 (Main Hall, caméra 0) ; l'état 20 la charge ensuite
 * (+465166 -> 48C2B0, position [partie+0xE46F0/F4/F8], angle [+0xE4700]). À la fin des scènes, le jeu envoie le
 * personnage dans la Dining Room par la porte n.0 du hall (arrivée 930, 0, -4.94, angle -7.854, caméra 0) et allume
 * g0 n.1 (Chris) ou n.2 (Jill). On fait pareil d'avance, à l'état 10 (+46504E, une fois par nouvelle partie),
 * avant que 48C9E0 prépare la pièce de départ. Instruction remplacée : mov eax,[0xCF2F28]. */
#define ADR_ETAT_10 (BASE_JEU + 0x6504Eu)
static const BYTE g_etat_10_attendu[5] = { 0xA1, 0x28, 0x2F, 0xCF, 0x00 };
static volatile LONG g_depart_arme, g_depart_fait, g_etat_10_pose;

/* PasserOuverture=1 (option Qualité de vie, 18/12/2026) : au lancement du jeu, la scène « AaLogo » (vtable 0xC21A08)
 * enchaîne ses phases [objet+0xA4] = table 0xCB6328[[objet+0xA8]] : 0 = logos (bhd.exe+4661A0 : Capcom, etc.),
 * 1 = vidéo n.0 (« 14 », le zombie de la morgue, +4663A0), 2 = passage à l'écran titre (+463EC0). Point d'arrêt au
 * début de la phase 0 : on passe directement à la phase 2 et on sort (instruction remplacée : push esi). */
#define ADR_LOGOS (BASE_JEU + 0x661A0u)
static const BYTE g_logos_attendu[9] = { 0x56, 0x8B, 0xF1, 0x8B, 0x86, 0xB0, 0x00, 0x00, 0x00 };
static int g_passer_ouverture;
static volatile LONG g_logos_pose, g_logos_sautes, g_logos_sautes_deja;

static int couper_intro_voulu(void)
{
    return g_passer_intro || (g_seed_passer_intro && bonne_difficulte());
}

static void passer_intro_tour(void)
{
    static DWORD depuis, debut_pose;
    DWORD partie, piece = 0, *bloc;
    int jill;
    if (!g_passer_intro_arme || g_coupe || !lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE))
        return;
    if (!depuis) depuis = GetTickCount();
    if (debut_pose && GetTickCount() - debut_pose > 30000) {          /* fini : 30 s de pose */
        InterlockedExchange(&g_passer_intro_arme, 0);
        if (g_salle_105_pose)
            poser_int3(ADR_SALLE_105, g_salle_105_attendu, sizeof g_salle_105_attendu, &g_salle_105_pose, 0, "");
        depuis = debut_pose = 0;
        journal("PasserIntro : fin de la pose des drapeaux.");
        return;
    }
    if (!debut_pose && GetTickCount() - depuis > 120000) {
        InterlockedExchange(&g_passer_intro_arme, 0);
        depuis = 0;
        journal("PasserIntro : bloc des drapeaux pas pret apres 2 minutes, rien n'est fait.");
        return;
    }
    bloc = (DWORD *)(partie + 0xE4D28u);
    if (!lisible(bloc, 0x1A4, 1) || bloc[0] != BASE_JEU + 0x82660Cu || !lisible((void *)(partie + 0x5110), 1, 0))
        return;
    if (!g_passer_intro && !bonne_difficulte()) {   /* imposé par la seed seulement : pas dans une autre partie */
        if (GetTickCount() - depuis > 20000) {
            InterlockedExchange(&g_passer_intro_arme, 0);
            depuis = 0;
            journal("PasserIntro (seed) : partie qui n'est pas celle de la seed, introduction normale.");
        }
        return;
    }
    jill = *(BYTE *)(partie + 0x5110) == 1;
    if (InterlockedExchange(&g_salle_105_vue, 0))
        journal("PasserIntro : drapeaux poses au chargement de la Dining Room (point d'arret bhd.exe+4A3A10, %s).",
                jill ? "Jill" : "Chris");
    if (!(bloc[1] & (jill ? 4u : 2u))) return;     /* g0 n.2 (Jill) / n.1 (Chris) : nouvelle partie pas encore remplie */
    poser_drapeaux_intro(partie);
    if (!debut_pose) {
        debut_pose = GetTickCount();
        piece_actuelle(&piece);
        journal("PasserIntro : drapeaux de fin d'introduction de %s poses (piece %03lX, %lu ms apres la nouvelle "
                "partie).", jill ? "Jill" : "Chris", (unsigned long)piece, (unsigned long)(debut_pose - depuis));
        /* le crochet a sa case cachée (case 9, partie+0x78, quantité 0) comme le briquet de Chris ; dans une case
         * normale il est inutilisable (essai 2 de Jojo, 18/12/2026) */
        if (lisible((void *)ADR_POSER_CASE, sizeof g_poser_case_attendu, 0) &&
            memcmp((void *)ADR_POSER_CASE, g_poser_case_attendu, sizeof g_poser_case_attendu) == 0 &&
            jill && lisible((void *)(partie + 0x78), 8, 1) && *(DWORD *)(partie + 0x78) == 0) {
            ((PoserCase)ADR_POSER_CASE)((void *)partie, 8, 0x2B, 0, 1);
            journal("PasserIntro : crochet de serrurier mis dans sa case cachee (case 9).");
        }
    }
}

/* Surveillance (4 fois par seconde) : demande trop ancienne, malle vue, point d'arrêt de détection des malles. */
/* Sans Archipelago : seulement la touche, l'abandon d'une demande trop ancienne et le journal. */
static void malle_dev_tour(void)
{
    LONG d = g_malle_demande;
    malle_touche(0, 0);
    if (d && GetTickCount() - (DWORD)d > 1500) {
        InterlockedExchange(&g_malle_demande, 0);
        poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 0, "");
    }
    if (InterlockedExchange(&g_malle_ouverte, 0))
        journal("Malle a distance (mode developpeur) : ouverte.");
}

static void malle_distance_tour(void)
{
    LONG d = g_malle_demande;
    int voulu;
    if (g_ap) {
        test_vie_touche();
        surveiller_vie();                /* DeathLink : mort du joueur, mort reçue */
    }
    malle_touche(0, 0);
    if (d && GetTickCount() - (DWORD)d > 1500) {          /* menus interdits (cinématique, porte…) : abandon */
        InterlockedExchange(&g_malle_demande, 0);
        poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 0, "");
    }
    if (InterlockedExchange(&g_malle_ouverte, 0))
        journal("Malle a distance : ouverte.");
    if (InterlockedExchange(&g_malle_vue, 0) && !g_coupe && bonne_difficulte() && !etat_a(ETAT_MALLE_COUPEE)) {
        DWORD piece = 0;
        piece_actuelle(&piece);
        etat_noter(ETAT_MALLE_COUPEE);
        if (etat_a(ETAT_MALLE_COUPEE)) {
            journal("Malle a distance : coupee pour cette partie (vraie malle trouvee, piece %X).", piece);
            if (g_ap)
                messages_ajouter(texte_jeu("malle_coupee", "{piege}Malle à distance désactivée{} : tu as trouvé une vraie malle."));
            else {                                   /* solo : le fichier de textes d'Archipelago n'existe pas */
                char texte[512];
                if (WideCharToMultiByte(CP_UTF8, 0, interface_texte("malle_coupee"), -1, texte, sizeof texte, NULL, NULL))
                    messages_ajouter(texte);
            }
        }
    }
    voulu = !g_coupe && bonne_difficulte() && !etat_a(ETAT_MALLE_COUPEE);
    if (voulu != (g_malle_objet_pose != 0))
        poser_int3(ADR_MALLE_OBJET, g_malle_objet_attendu, sizeof g_malle_objet_attendu, &g_malle_objet_pose, voulu,
                   "bhd.exe+2947D0");
}

/* Plantages (11/12/2026 : crash de Jojo en changeant la résolution dans les options, sans rapport Windows) : toute
 * exception grave est notée au journal (adresse, module, adresse lue ou écrite), 8 fois au plus. Rien n'est changé :
 * l'exception continue son chemin. Appelé en dernier, après notre gestionnaire des points d'arrêt. */
/* Nom court du module qui contient adr (« ? » sinon) et décalage. Plantage chez Arver (19/12/2026) : on ne savait
 * pas qui avait appelé le code fautif ; on note donc aussi la zone mémoire, les octets et les adresses de retour. */
static const char *module_de(DWORD adr, DWORD *decalage)
{
    static char nom[MAX_PATH];
    HMODULE mod = NULL;
    *decalage = adr;
    strcpy(nom, "?");
    if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                           (LPCSTR)adr, &mod) && mod) {
        GetModuleFileNameA(mod, nom, sizeof nom);
        *decalage = adr - (DWORD)mod;
    }
    return strrchr(nom, '\\') ? strrchr(nom, '\\') + 1 : nom;
}

static void detailler_plantage(EXCEPTION_POINTERS *ep)
{
    DWORD eip = (DWORD)ep->ExceptionRecord->ExceptionAddress, esp = ep->ContextRecord->Esp, dec, i;
    MEMORY_BASIC_INFORMATION mbi;
    char t[1024];
    int n = 0;
    if (VirtualQuery((void *)eip, &mbi, sizeof mbi))
        journal("PLANTAGE detail : zone du code fautif base %08lX (allouee en %08lX, taille %lX, protection %lX, "
                "type %lX).", (unsigned long)mbi.BaseAddress, (unsigned long)mbi.AllocationBase,
                (unsigned long)mbi.RegionSize, (unsigned long)mbi.Protect, (unsigned long)mbi.Type);
    if (lisible((void *)(eip - 3), 19, 0)) {
        const BYTE *o = (const BYTE *)(eip - 3);
        for (i = 0; i < 19; i++) n += _snprintf(t + n, sizeof t - n, i == 3 ? " |%02X" : " %02X", o[i]);
        journal("PLANTAGE detail : octets (EIP-3 ..) :%s", t);
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_ACCESS_VIOLATION) {
        DWORD lu = (DWORD)ep->ExceptionRecord->ExceptionInformation[1];
        const char *m = module_de(lu, &dec);
        journal("PLANTAGE detail : adresse lue %08lX dans %s+%lX.", (unsigned long)lu, m, (unsigned long)dec);
    }
    n = 0;
    t[0] = 0;
    for (i = 0; i < 96 && n < (int)sizeof t - 80; i++) {
        DWORD v, a = esp + 4 * i;
        const char *m;
        if (!lisible((void *)a, 4, 0)) break;
        v = *(DWORD *)a;
        if (v < 0x10000) continue;
        m = module_de(v, &dec);
        if (m[0] == '?') continue;
        n += _snprintf(t + n, sizeof t - n, " [esp+%lX] %s+%lX", (unsigned long)(4 * i), m, (unsigned long)dec);
    }
    journal("PLANTAGE detail : pile (adresses dans un module) :%s", n ? t : " aucune");
}

/* Liste des modules chargés : pour voir ce qui tourne dans le jeu (mods, overlays). */
static void lister_modules(void)
{
    HANDLE s = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, GetCurrentProcessId());
    MODULEENTRY32 me;
    int nb = 0;
    if (s == INVALID_HANDLE_VALUE) return;
    me.dwSize = sizeof me;
    if (Module32First(s, &me))
        do {
            journal("Module charge : %s en %08lX (taille %lX) : %s", me.szModule, (unsigned long)me.modBaseAddr,
                    (unsigned long)me.modBaseSize, me.szExePath);
            nb++;
        } while (Module32Next(s, &me));
    CloseHandle(s);
    journal("Modules charges : %d.", nb);
}

static LONG CALLBACK noter_plantage(EXCEPTION_POINTERS *ep)
{
    static volatile LONG nb;
    DWORD code = ep->ExceptionRecord->ExceptionCode;
    HMODULE mod = NULL;
    char nom[MAX_PATH] = "?";
    const char *court;
    DWORD adr = (DWORD)ep->ExceptionRecord->ExceptionAddress;
    if (code != EXCEPTION_ACCESS_VIOLATION && code != EXCEPTION_ILLEGAL_INSTRUCTION &&
        code != EXCEPTION_INT_DIVIDE_BY_ZERO && code != EXCEPTION_STACK_OVERFLOW && code != 0xC0000409u &&
        code != EXCEPTION_PRIV_INSTRUCTION && code != EXCEPTION_IN_PAGE_ERROR)
        return EXCEPTION_CONTINUE_SEARCH;
    if (InterlockedIncrement(&nb) > 8) return EXCEPTION_CONTINUE_SEARCH;
    if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                           (LPCSTR)adr, &mod) && mod)
        GetModuleFileNameA(mod, nom, sizeof nom);
    court = strrchr(nom, '\\') ? strrchr(nom, '\\') + 1 : nom;
    journal("PLANTAGE ? exception %08lX en %08lX (%s+%lX), fil %lu%s%s %08lX ; eax=%08lX ecx=%08lX edx=%08lX esi=%08lX "
            "edi=%08lX esp=%08lX.", (unsigned long)code, (unsigned long)adr, court,
            (unsigned long)(adr - (DWORD)mod), (unsigned long)GetCurrentThreadId(),
            code == EXCEPTION_ACCESS_VIOLATION ? " ; " : "",
            code == EXCEPTION_ACCESS_VIOLATION ? (ep->ExceptionRecord->ExceptionInformation[0] ? "ecriture en" :
                                                  "lecture en") : "",
            code == EXCEPTION_ACCESS_VIOLATION ? (unsigned long)ep->ExceptionRecord->ExceptionInformation[1] : 0ul,
            (unsigned long)ep->ContextRecord->Eax, (unsigned long)ep->ContextRecord->Ecx,
            (unsigned long)ep->ContextRecord->Edx, (unsigned long)ep->ContextRecord->Esi,
            (unsigned long)ep->ContextRecord->Edi, (unsigned long)ep->ContextRecord->Esp);
    detailler_plantage(ep);
    return EXCEPTION_CONTINUE_SEARCH;
}

static volatile DWORD g_fil_jeu;               /* fil du jeu qui place et ramasse les objets */
static LONG CALLBACK gestionnaire(EXCEPTION_POINTERS *ep)
{
    CONTEXT *c = ep->ContextRecord;
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_APERCU) {
        DWORD esi = c->Esi;
        if (!g_apercu_pose || !lisible((void *)(esi + 0x6864), 4, 0)) {
            poser_int3(ADR_APERCU, g_apercu_attendu, sizeof g_apercu_attendu, &g_apercu_pose, 0, "");
            c->Eip = ADR_APERCU;               /* instruction d'origine rendue : on la laisse s'exécuter */
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        if (!g_coupe && *(DWORD *)(esi + 0x6864) == 0xFFFFFFFFu && bonne_difficulte()) remplacer_avant_apercu(esi);
        else if (!g_coupe && g_visible && bonne_difficulte()) maj_evenements_piece();   /* objet posé : à jour */
        c->Eax = *(DWORD *)(esi + 0x6864);     /* l'instruction remplacée : mov eax,[esi+0x6864] */
        c->Eip = ADR_APERCU + 6;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_NOUVELLE_PARTIE) {
        /* sans condition : de 0x885 à 0x5088 la partie ne contient que des zéros (sauvegardes relevées) */
        if (g_nouvelle_partie_pose && lisible((void *)(c->Ecx + OFS_ETAT), sizeof(EtatPartie), 1)) {
            memset((void *)(c->Ecx + OFS_ETAT), 0, sizeof(EtatPartie));
            InterlockedExchange(&g_nouvelle_partie_vue, 1);
            InterlockedExchange(&g_cle_malle_depuis, (LONG)(GetTickCount() | 1u));
        }
        if (g_passer_intro || g_seed_passer_intro) InterlockedExchange(&g_depart_arme, 1);   /* départ en 105 */
        if ((g_passer_intro || g_seed_passer_intro) && !g_salle_105_pose)   /* scène de Barry : voir ADR_SALLE_105 */
            poser_int3(ADR_SALLE_105, g_salle_105_attendu, sizeof g_salle_105_attendu, &g_salle_105_pose, 1,
                       "bhd.exe+4A3A10");
        c->Esp -= 4;                           /* l'instruction remplacée : push ebx */
        *(DWORD *)c->Esp = c->Ebx;
        c->Eip = ADR_NOUVELLE_PARTIE + 1;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_LOGOS) {
        if (g_passer_ouverture && lisible((void *)(c->Ecx + 0xA4), 8, 1) && lisible((void *)c->Esp, 4, 0)) {
            *(DWORD *)(c->Ecx + 0xA4) = BASE_JEU + 0x63EC0u;   /* phase 2 : écran titre */
            *(DWORD *)(c->Ecx + 0xA8) = 2;
            c->Eip = *(DWORD *)c->Esp;                    /* ret : la phase 0 ne fait rien ce tour-ci */
            c->Esp += 4;
            poser_int3(ADR_LOGOS, g_logos_attendu, sizeof g_logos_attendu, &g_logos_pose, 0, "");
            InterlockedExchange(&g_logos_sautes, 1);
            InterlockedExchange(&g_logos_sautes_deja, 1);
        } else {
            c->Esp -= 4;                                  /* l'instruction remplacée : push esi */
            *(DWORD *)c->Esp = c->Esi;
            c->Eip = ADR_LOGOS + 1;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_VIDEO_INTRO) {
        if (couper_intro_voulu()) {
            InterlockedExchange(&g_video_intro_sautee, 1);
            c->Eip = ADR_VIDEO_INTRO_SUITE;            /* état 5, comme une reprise : pas de vidéo */
        } else {
            c->Ecx = *(DWORD *)(BASE_JEU + 0x959448u); /* l'instruction remplacée : mov ecx,[0xD59448] */
            c->Eip = ADR_VIDEO_INTRO + 6;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_ETAT_10) {
        if (g_depart_arme && couper_intro_voulu()) {
            DWORD partie = lisible((void *)ADR_PTR_PARTIE, 4, 0) ? *(DWORD *)ADR_PTR_PARTIE : 0;
            InterlockedExchange(&g_depart_arme, 0);
            if (partie && lisible((void *)(partie + 0xE46F0), 0x70, 1) && lisible((void *)(partie + 0x5110), 1, 0) &&
                *(DWORD *)(partie + 0xE4750) == 1 && *(DWORD *)(partie + 0xE4754) == 6) {
                DWORD *bloc = (DWORD *)(partie + 0xE4D28u);
                PorteSeed d = { 0, 0, 0x105, 0, 0, { 930.0f, 0.0f, -4.94f }, -7.854f };   /* Dining Room */
                if (g_commencer.dest && bonne_difficulte()) d = g_commencer;
                *(DWORD *)(partie + 0xE4750) = d.dest >> 8;
                *(DWORD *)(partie + 0xE4754) = d.dest & 0xFF;
                *(DWORD *)(partie + 0xE4758) = d.camera;
                /* pièce courante aussi (essai 1 de Jojo : plantage « effect\prov\rst\r106.epv » : le code de la
                 * Dining Room charge ses effets d'après la pièce courante [partie+0xE472C/30], restée sur le hall de
                 * l'écran titre ; bhd.exe+4A2F94 -> 4D6BA0) ; pièce d'avant = hall, comme après la porte n.0. */
                *(DWORD *)(partie + 0xE472C) = d.dest >> 8;
                *(DWORD *)(partie + 0xE4730) = d.dest & 0xFF;
                *(DWORD *)(partie + 0xE4734) = d.camera;
                *(DWORD *)(partie + 0xE4720) = 1;
                *(DWORD *)(partie + 0xE4724) = 6;
                *(DWORD *)(partie + 0xE4728) = 0;
                *(float *)(partie + 0xE46F0) = d.pos[0];
                *(float *)(partie + 0xE46F4) = d.pos[1];
                *(float *)(partie + 0xE46F8) = d.pos[2];
                *(float *)(partie + 0xE4700) = d.angle;
                if (lisible(bloc, 8, 1) && bloc[0] == BASE_JEU + 0x82660Cu)
                    bloc[1] |= *(BYTE *)(partie + 0x5110) == 1 ? 4u : 2u;   /* scène du hall vue */
                InterlockedExchange(&g_depart_fait, 1);
            } else if (partie && lisible((void *)(partie + 0xE4750), 8, 0))
                InterlockedExchange(&g_depart_fait, 0x10000 | (*(DWORD *)(partie + 0xE4750) & 0xFF) << 8 |
                                                    (*(DWORD *)(partie + 0xE4754) & 0xFF));
        }
        c->Eax = *(DWORD *)ADR_PTR_PARTIE;           /* l'instruction remplacée : mov eax,[0xCF2F28] */
        c->Eip = ADR_ETAT_10 + 5;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_FAUX_CHARGEMENT) {
        if (couper_intro_voulu() && lisible((void *)(c->Edi + 0x454), 4, 1) && *(float *)(c->Edi + 0x454) > 0.0f) {
            *(float *)(c->Edi + 0x454) = 0.0f;
            InterlockedExchange(&g_faux_chargement_coupe, 1);
        }
        c->Eax = *(DWORD *)(BASE_JEU + 0x959404u);   /* l'instruction remplacée : mov eax,[0xD59404] */
        c->Eip = ADR_FAUX_CHARGEMENT + 5;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_SALLE_105) {
        DWORD partie;
        if (g_salle_105_pose && (g_passer_intro || bonne_difficulte()) && lisible((void *)ADR_PTR_PARTIE, 4, 0) &&
            (partie = *(DWORD *)ADR_PTR_PARTIE) && poser_drapeaux_intro(partie))
            InterlockedExchange(&g_salle_105_vue, 1);
        poser_int3(ADR_SALLE_105, g_salle_105_attendu, sizeof g_salle_105_attendu, &g_salle_105_pose, 0, "");
        c->Esp -= 4;                           /* l'instruction remplacée : push esi */
        *(DWORD *)c->Esp = c->Esi;
        c->Eip = ADR_SALLE_105 + 1;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_NP_ARMES) {
        DWORD edi = c->Edi;
        BYTE mode;
        if (!g_np_armes_pose || !lisible((void *)(edi + 0x28), 1, 0)) {
            poser_int3(ADR_NP_ARMES, g_np_armes_attendu, sizeof g_np_armes_attendu, &g_np_armes_pose, 0, "");
            c->Eip = ADR_NP_ARMES;             /* instruction d'origine rendue : on la laisse s'exécuter */
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        mode = *(BYTE *)(edi + 0x28) & 0x14;   /* test $0x14,[edi+0x28] ; jne EEBE9 */
        if (mode) {
            c->Eip = ADR_NP_SAUT;
        } else if (!g_coupe && bonne_difficulte()) {
            /* le chemin naturel passe par EEB0D (push 1 : 4e argument du premier appel, les trois autres sont
             * poussés en EEBC6) puis EEB73 (mov ecx,edi) : on fait pareil */
            c->Esp -= 4;
            *(DWORD *)c->Esp = 1;
            c->Ecx = edi;
            c->Eip = ADR_NP_COUTEAU;
            journal("Une fois de plus : depart normal (couteau), armes infinies non donnees.");
        } else {
            c->Eip = ADR_NP_SUITE;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_NP_ARMES_JILL) {
        DWORD edi = c->Edi;
        if (!g_np_armes_jill_pose || !lisible((void *)(edi + 0x28), 1, 0)) {
            poser_int3(ADR_NP_ARMES_JILL, g_np_armes_jill_attendu, sizeof g_np_armes_jill_attendu,
                       &g_np_armes_jill_pose, 0, "");
            c->Eip = ADR_NP_ARMES_JILL;        /* instruction d'origine rendue : on la laisse s'exécuter */
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        if (*(BYTE *)(edi + 0x28) & 0x14) {    /* test $0x14,[edi+0x28] ; jne EE985 */
            c->Eip = ADR_NP_SAUT_JILL;
        } else if (!g_coupe && bonne_difficulte()) {
            c->Esp -= 4;
            *(DWORD *)c->Esp = 1;              /* EE876 : push 1 */
            c->Esp -= 4;
            *(DWORD *)c->Esp = 0xF;            /* EE8ED : push 0xF (15 balles) */
            c->Ecx = edi;                      /* EE8EB : mov ecx,edi */
            c->Eip = ADR_NP_PISTOLET_JILL;
            journal("Une fois de plus (Jill) : depart normal (pistolet), armes infinies non donnees.");
        } else {
            c->Eip = ADR_NP_SUITE_JILL;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_PLACARD) {
        DWORD ecx = c->Ecx;
        if (!g_placard_pose || !lisible((void *)(ecx + 0x5124), 4, 0)) {
            poser_int3(ADR_PLACARD, g_placard_attendu, sizeof g_placard_attendu, &g_placard_pose, 0, "");
            c->Eip = ADR_PLACARD;              /* instruction d'origine rendue : on la laisse s'exécuter */
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        c->Ecx = *(DWORD *)(ecx + 0x5124);     /* l'instruction remplacée : mov ecx,[ecx+0x5124] */
        if (!g_coupe && bonne_difficulte()) {
            c->Ecx |= 0x100u | 0x800u;         /* « déjà fini » avec Chris et avec Jill, pour cette pièce seulement */
            journal("Salle des costumes : porte du placard activee (piece 107).");
        }
        c->Eip = ADR_PLACARD + 6;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_REBECCA) {
        c->Ecx = *(DWORD *)(BASE_JEU + 0x8F2FC8u);        /* l'instruction remplacée : mov ecx, [partie] */
        if (!g_coupe && bonne_difficulte()) {
            c->EFlags |= 1u;
            c->Eip = BASE_JEU + 0xAFF07u;
            journal("Rebecca : compte a rebours ignore (piece 206).");
        } else {
            c->Eip = ADR_REBECCA + 6;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_REBECCA_106) {
        c->Eax = *(DWORD *)(BASE_JEU + 0x8F2F28u);        /* l'instruction remplacée : mov eax, [joueur] */
        c->Eip = !g_coupe && bonne_difficulte() ? BASE_JEU + 0xA3EB6u : ADR_REBECCA_106 + 5;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_DIGICODE) {
        if (!g_coupe && bonne_difficulte() && !(c->Eax & 0xFFu)) {
            c->Eax |= 1u;
            journal("Digicode : porte de la Medical Room ouverte (piece 408).");
        }
        c->EFlags &= ~0x8C5u;                  /* l'instruction remplacée : test al,al (seul ZF est lu) */
        if (!(c->Eax & 0xFFu)) c->EFlags |= 0x44u;
        c->Eip = ADR_DIGICODE + 2;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT && g_sv_ruban &&
        ((DWORD)ep->ExceptionRecord->ExceptionAddress == g_sv_ruban || (DWORD)ep->ExceptionRecord->ExceptionAddress == g_sv_rendu ||
         (DWORD)ep->ExceptionRecord->ExceptionAddress == g_sv_nom)) {
        DWORD a = (DWORD)ep->ExceptionRecord->ExceptionAddress;
        if (a == g_sv_nom) {                           /* l'instruction remplacée : mov [esi+n],ecx */
            if (g_sv_lancee && c->Ecx == 0x0D) c->Ecx = 1;
            *(DWORD *)(c->Esi + (signed char)g_sv_nom_octets[2]) = c->Ecx;
            c->Eip = a + 3;
        } else if (g_sv_lancee) {                      /* ni retrait, ni retour du ruban */
            if (a == g_sv_ruban) InterlockedExchange(&g_sv_ruban_vu, 1);
            c->Eip = a + (a == g_sv_ruban ? 0x4F : 0x1F);
        } else {
            c->Ecx = *(DWORD *)ADR_PTR_PARTIE;         /* l'instruction remplacée : mov ecx,[0xCF2F28] */
            c->Eip = a + 6;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_MALLE_ETAT4) {
        LONG d = g_malle_demande;
        if (g_sv_lancee && !g_sv_finie && GetTickCount() - (DWORD)g_sv_lancee > (g_sv_ruban_vu ? 3000 : 120000))
            InterlockedExchange(&g_sv_finie, (LONG)(GetTickCount() | 1));      /* retour au jeu normal */
        if (g_malle_etat4_pose && g_sv_demande && !d) {    /* sauvegarder n'importe où */
            InterlockedExchange(&g_sv_demande, 0);
            poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 0, "");
            if (sauver_points(1)) {
                InterlockedExchange(&g_sv_ruban_vu, 0);
                InterlockedExchange(&g_sv_finie, 0);
                InterlockedExchange(&g_sv_lancee, (LONG)(GetTickCount() | 1));
                g_sv_suite = ADR_MALLE_ETAT4 + 6;
                c->Eip = (DWORD)sauver_entree;
            } else {
                sauver_points(0);
                c->Eip = ADR_MALLE_ETAT4;
            }
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        if (g_malle_etat4_pose && !d && g_tuer_attente) {      /* DeathLink : on reste posé jusqu'à la mort */
            tuer_si_calme();
            c->Esi = *(DWORD *)ADR_PTR_PARTIE;                 /* l'instruction remplacée : mov esi,[0xCF2F28] */
            c->Eip = ADR_MALLE_ETAT4 + 6;
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        if (!g_malle_etat4_pose) {
            poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 0, "");
            c->Eip = ADR_MALLE_ETAT4;          /* instruction d'origine rendue : on la laisse s'exécuter */
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        InterlockedExchange(&g_malle_demande, 0);
        poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 0, "");
        if (d && lisible((void *)(c->Esp - 0x18), 0x18, 1)) {
            DWORD *pile;
            c->Esp -= 0x18;                    /* comme bhd.exe+8B232, avec le genre 5 (malle) au lieu de 4 (carte) */
            pile = (DWORD *)c->Esp;
            pile[0] = 5; pile[1] = 0; pile[2] = 0; pile[3] = 0; pile[4] = 0; pile[5] = 1;
            c->Eip = ADR_MALLE_APPEL;          /* appel de bhd.exe+F6F60, état 6, retour */
            InterlockedExchange(&g_malle_ouverte, 1);
        } else {
            c->Esi = *(DWORD *)ADR_PTR_PARTIE; /* l'instruction remplacée : mov esi,[0xCF2F28] */
            c->Eip = ADR_MALLE_ETAT4 + 6;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        ((DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_ENNEMI_E1 ||
         (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_ENNEMI_E2 ||
         (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_ENNEMI_E3)) {
        DWORD a = (DWORD)ep->ExceptionRecord->ExceptionAddress, i = 0, groupe = 0, entree;
        if (a == ADR_ENNEMI_E1) { entree = c->Esi; groupe = c->Ebp; copier(c->Esp + 0x1C, &i, 4); }
        else if (a == ADR_ENNEMI_E2) { entree = c->Edi; copier(c->Esp + 0x14, &groupe, 4); i = c->Ebx; }
        else { entree = c->Edi; groupe = c->Ebp; copier(c->Esp + 0x14, &i, 4); }
        {
            WORD premier = 0;
            copier(groupe + 6, &premier, 2);
            g_der_indice = premier + i;
            g_der_drapeau = *(BYTE *)(entree + 0x32);
            g_der_entree = entree;
        }
        InterlockedIncrement(&g_be_fiches);
        if (g_releve || g_test_ennemis)
            noter_entree_ennemi(a == ADR_ENNEMI_E1 ? 1 : a == ADR_ENNEMI_E2 ? 2 : 3, entree, groupe, i);
        c->Eax = (DWORD)(LONG)*(signed char *)(entree + 0x32);   /* l'instruction remplacée : movsx eax,byte [..+0x32] */
        c->Eip = a + 4;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_ENNEMI_CREE) {
        DWORD avant = remplacer_ennemi(c), type_cree = *(DWORD *)(c->Esp + 4);
        if (type_cree < 64) InterlockedIncrement(&g_be_types[type_cree]);
        if (g_releve || g_test_ennemis || avant != 0xFFFFFFFFu) {
            noter_ennemi_cree(c);
            if (g_ev_ecrit > 0) g_ennemis_vus[(g_ev_ecrit - 1) % MAX_ENNEMIS_VUS].avant = avant;
        }
        c->Eax = *(DWORD *)(c->Esp + 4);       /* l'instruction remplacée : mov eax,[esp+4] */
        c->Eip = ADR_ENNEMI_CREE + 4;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_SONS_PIECE) {
        DWORD t = c->Eax;
        if (g_sons_piece_pose && sons_forces(&t)) c->Eax = t;
        c->EFlags &= ~0x41u;                     /* l'instruction remplacée : cmp eax,0xFF (ZF et CF) */
        if (c->Eax == 0xFF) c->EFlags |= 0x40u;
        else if (c->Eax < 0xFF) c->EFlags |= 0x01u;
        c->Eip = ADR_SONS_PIECE + 5;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_SONS_TYPE) {
        DWORD t = *(DWORD *)(c->Esp + 4);
        if (g_sons_type_pose && sons_forces(&t)) *(DWORD *)(c->Esp + 4) = t;
        c->Eax = *(DWORD *)(c->Esp + 4);         /* l'instruction remplacée : mov eax,[esp+4] */
        c->Eip = ADR_SONS_TYPE + 4;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT && g_adr_sons_cri &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == g_adr_sons_cri) {
        c->EFlags &= ~0x8C5u;                    /* l'instruction remplacée : test (OF, SF, ZF, PF, CF ; seul ZF est lu) */
        if (!cri_impair(c->Ecx, c->Edi)) c->EFlags |= 0x44u;
        c->Eip = g_adr_sons_cri + 7;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_PIECE_AVANT) {
        if (g_piece_avant_pose) piece_avant_notee(c);
        c->Ecx = *(DWORD *)ADR_PTR_PARTIE;     /* l'instruction remplacée : mov ecx,[0xCF2F28] */
        c->Eip = ADR_PIECE_AVANT + 6;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_PORTE_MILIEU) {
        if (g_porte_milieu_pose) porte_milieu(c);
        c->Ecx = *(DWORD *)(c->Ebp + 0xC);     /* l'instruction remplacée : mov ecx,[ebp+0xC] */
        c->Eip = ADR_PORTE_MILIEU + 3;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_PORTE_COPIE) {
        if (g_porte_copie_pose) porte_copiee(c);
        c->Eax = *(DWORD *)(c->Edi + 8);       /* l'instruction remplacée : mov eax,[edi+8] */
        c->Eip = ADR_PORTE_COPIE + 3;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_RESULTATS) {
        if (g_resultats_pose) InterlockedExchange(&g_fin_vue, 1);
        c->Esp -= 4;                           /* l'instruction remplacée : push ebp */
        *(DWORD *)c->Esp = c->Ebp;
        c->Eip = ADR_RESULTATS + 1;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_SPAWN2_OBJ) {
        if (g_spawn2_obj_pose && c->Eax && g_ap && g_logo_tourne && g_modeles_perso[3].actif &&
            c->Esi == g_modeles_perso[3].classe) {
            LONG n = g_logo_pos_n;
            noter_logo(c->Eax);                /* logo d'un objet spécial (Grimoire de l'autel…) */
            if (n > 0 && n <= MAX_LOGO_POS) g_logo_zone_prise[n - 1] = 1;
            InterlockedExchange(&g_logo_special, (LONG)c->Eax);
        }
        *(DWORD *)(c->Esp + 0x0C) = c->Eax;    /* l'instruction remplacée : mov [esp+0xC],eax */
        c->Eip = ADR_SPAWN2_OBJ + 4;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_SPAWN_OBJ) {
        if (g_spawn_obj_pose && c->Eax && InterlockedExchange(&g_placement_remplace, 0)) noter_modele_remplace(c->Eax);
        if (g_spawn_obj_pose && c->Eax && lisible((void *)(c->Ebp + 0x18), 8, 0)) {   /* tombe de droite (312) */
            DWORD piece = 0;
            if (piece_actuelle(&piece) && piece == PIECE_TOMBE)
                noter_modele_tombe(c->Eax, c->Edi, *(DWORD *)(c->Ebp + 0x18), *(DWORD *)(c->Ebp + 0x1C));
        }
        {
            /* Objets qui tournaient comme les logos (plante verte, gourde : Jojo, partie AP du 13/12/2026) : tout modèle
             * créé dans les 5 s près d'un logo était candidat. Ici (bhd.exe+81A89, dans SpawnItem), EDI = id de
             * l'objet créé ([ebp+8], déjà remplacé par la classe empruntée pour un logo) : seuls les modèles de la
             * classe du logo sont candidats (16/12/2026). */
            if (g_spawn_obj_pose && c->Eax && g_modeles_perso[3].actif && c->Edi == g_modeles_perso[3].classe)
                noter_candidat(c->Eax);         /* logo Archipelago ? (le fil vérifie la position) */
        }
        if (g_test_placement && g_spawn_obj_pose && c->Eax && g_nb_modeles_notes < MAX_MODELES_NOTES &&
            lisible((void *)(c->Ebp + 0x1C), 4, 0)) {
            LONG k = InterlockedIncrement(&g_nb_modeles_notes) - 1;
            DWORD piece = 0;
            piece_actuelle(&piece);
            g_modele_piece[k] = piece;
            g_modele_evt[k] = *(DWORD *)(c->Ebp + 0x1C);
            g_modele_quand[k] = GetTickCount();
            g_modele_adr[k] = c->Eax;
        }
        c->Esi = c->Eax;                       /* l'instruction remplacée : mov esi,eax */
        c->Eip = ADR_SPAWN_OBJ + 2;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_NOM_RET) {
        if (g_nom_ret_pose) c->Eax = ap_filtrer_nom(c->Eax);
        c->Eip = *(DWORD *)c->Esp;             /* l'instruction remplacée : ret 4 */
        c->Esp += 8;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_PLACE) {
        if (g_place_pose && ecran_objet_ap(c->Ecx)) {
            c->Eax = (c->Eax & ~0xFFu) | 1u;   /* « il reste de la place » : l'objet n'ira pas dans l'inventaire */
            c->Esp += 8;                       /* les deux arguments déjà empilés (ret 8 de l'appelé) */
            c->Eip = ADR_PLACE + 5;
        } else {                               /* l'instruction remplacée : call bhd.exe+149520 */
            c->Esp -= 4;
            *(DWORD *)c->Esp = ADR_PLACE + 5;
            c->Eip = ADR_PLACE_FN;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_PRISE_AP) {
        if (g_prise_ap_pose && ecran_objet_ap(c->Esi)) {
            InterlockedExchange(&g_prise_ap_vue, 1);
            if (g_exa_attente && g_exa_logo) InterlockedExchange(&g_exa_pris, 1);   /* logo donné par une scène */
            /* Cheminée de la salle à manger (105 ; Jojo, 31/12/2026 : scène sans fin en examinant l'emblème une 2e fois) :
             * la scène lit [partie+0x50F4] (id de l'objet qu'on vient de prendre) pour savoir s'il a été pris ; le jeu
             * l'écrit juste après l'instruction remplacée (bhd.exe+1515D4), que ce saut évitait. Resté à 0, la scène de
             * prise restait active, puis attendait pour toujours un objet déjà pris (bhd.exe+2AEF72). */
            if (lisible((void *)ADR_PTR_PARTIE, 4, 0) && *(DWORD *)ADR_PTR_PARTIE &&
                lisible((void *)(*(DWORD *)ADR_PTR_PARTIE + 0x50F4), 4, 1) && lisible((void *)(c->Esi + 0x6244), 4, 0))
                *(DWORD *)(*(DWORD *)ADR_PTR_PARTIE + 0x50F4) = *(DWORD *)(c->Esi + 0x6244);
            c->Eip = ADR_PRISE_FIN;            /* pas d'ajout à l'inventaire : fin normale de la prise */
        } else {                               /* l'instruction remplacée : call bhd.exe+149290 */
            c->Esp -= 4;
            *(DWORD *)c->Esp = ADR_PRISE_AP + 5;
            c->Eip = ADR_PRISE_FN;
        }
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_POSER_CASE) {
        if (g_poser_case_pose && g_test_ramassage) noter_poser_case(c);
        c->Esp -= 4;                           /* l'instruction remplacée : push ebx */
        *(DWORD *)c->Esp = c->Ebx;
        c->Eip = ADR_POSER_CASE + 1;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_MALLE_OBJET) {
        if (g_malle_objet_pose) InterlockedExchange(&g_malle_vue, 1);
        c->Esp -= 4;                           /* l'instruction remplacée : push esi */
        *(DWORD *)c->Esp = c->Esi;
        c->Eip = ADR_MALLE_OBJET + 1;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        g_adr_musiques && (DWORD)ep->ExceptionRecord->ExceptionAddress == g_adr_musiques) {
        if (g_musiques_pose && !g_coupe) changer_musiques((BYTE *)c->Ecx);
        c->Ebx = *(DWORD *)(c->Ecx + 8);       /* l'instruction remplacée : mov ebx,[ecx+8] */
        c->Eip = g_adr_musiques + 3;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        g_adr_bruitages && (DWORD)ep->ExceptionRecord->ExceptionAddress == g_adr_bruitages) {
        if (g_bruitages_pose && !g_coupe) changer_bruitage((char *)(c->Esp + 0x44));
        c->Eax = c->Esp + 0x44;                /* l'instruction remplacée : lea eax,[esp+0x44] */
        c->Eip = g_adr_bruitages + 4;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_CACHETTE) {
        int finie = (c->Eax & 0xFF) != 0;      /* les instructions remplacées : test al,al ; je bhd.exe+20B7A4 */
        if (finie && !g_coupe && bonne_difficulte() && cachette_a_finir()) {
            finie = 0;
            if (InterlockedExchange(&g_cachette_vue, 1) == 0)
                journal("Cachette du bar : embleme dore deja pose sur la cheminee, la cachette reste utilisable.");
        }
        c->Eip = finie ? ADR_CACHETTE_FINIE : ADR_CACHETTE_SUITE;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode == EXCEPTION_BREAKPOINT &&
        (DWORD)ep->ExceptionRecord->ExceptionAddress == ADR_EXAMEN) {
        DWORD esi = c->Esi;
        if (!g_examen_pose || !lisible((void *)(esi + 0x624C), 4, 0)) {
            poser_int3(ADR_EXAMEN, g_examen_attendu, sizeof g_examen_attendu, &g_examen_pose, 0, "");
            c->Eip = ADR_EXAMEN;               /* instruction d'origine rendue : on la laisse s'exécuter */
            return EXCEPTION_CONTINUE_EXECUTION;
        }
        if (!g_coupe && bonne_difficulte()) traiter_examen(esi);
        c->Eax = *(DWORD *)(esi + 0x624C);     /* l'instruction remplacée : mov eax,[esi+0x624C] */
        c->Eip = ADR_EXAMEN + 6;
        if (g_coupe) poser_examen(0);
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (ep->ExceptionRecord->ExceptionCode != EXCEPTION_SINGLE_STEP)
        return EXCEPTION_CONTINUE_SEARCH;
    if (c->Eip == ADR_DECOR && g_veille[2] == ADR_DECOR) {   /* modèle décoratif (Visible=1) */
        c->Dr6 = 0;
        if (!g_coupe && bonne_difficulte()) remplacer_decor(c);
        c->EFlags |= 0x10000;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if ((c->Eip == ADR_SPAWN && g_veille[0] == ADR_SPAWN)    /* placement d'un objet (Visible=1) */
        || (c->Eip == ADR_SPAWN2 && g_veille[1] == ADR_SPAWN2)) {
        c->Dr6 = 0;
        g_fil_jeu = GetCurrentThreadId();
        basculer_modeles_perso(!g_coupe && bonne_difficulte());    /* avant la création : bon modèle de la classe */
        if (g_test_placement) noter_placement(c);
        {
            DWORD avant = lisible((void *)(c->Esp + 4), 4, 0) ? *(DWORD *)(c->Esp + 4) : 0, apres;
            int k;
            g_objet_place = 0;
            if (!g_coupe && bonne_difficulte()) remplacer_au_placement(c);
            apres = lisible((void *)(c->Esp + 4), 4, 0) ? *(DWORD *)(c->Esp + 4) : 0;
            InterlockedExchange(&g_placement_remplace, apres != avant);    /* modèle à remettre à la taille 1 */
            InterlockedExchange(&g_placement_ap, (g_ap && g_logo_tourne && g_modeles_perso[3].actif && apres != avant
                                                  && apres == g_modeles_perso[3].classe) ? (LONG)(GetTickCount() | 1) : 0);
            if (g_placement_ap) {
                InterlockedIncrement(&g_logos_places);
                noter_position_logo(g_derniere_zone);
            }
            for (k = 0; k < NB_MODELES_PERSO; k++)
                if (classe_par_placement(k)) {  /* modèle échangé seulement pour notre objet de cette classe */
                    int notre = k == 4 ? g_objet_place == 62 && apres == g_modeles_perso[k].classe
                                       : apres != avant && apres == g_modeles_perso[k].classe;
                    ecrire_chemin_modele(&g_modeles_perso[k], notre);
                    if (notre) g_echange_depuis = GetTickCount() | 1;
                }
        }
        c->EFlags |= 0x10000;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (c->Eip == ADR_AEV && g_veille[0] == ADR_AEV) {   /* création d'un objet de la pièce (diagnostic) */
        c->Dr6 = 0;
        nouvel_objet_aev(c);
        c->EFlags |= 0x10000;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (g_test_ramassage == 1 && (c->Dr6 & 0xEu) && g_nom_ap_fait) {    /* lecture d'un des pointeurs du nom */
        DWORD dr6 = c->Dr6;
        int b;
        c->Dr6 = 0;
        for (b = 1; b <= 3; b++)
            if ((dr6 & (1u << b)) && g_veille[b - 1]) noter_acces(c, "lecture du nom", g_veille[b - 1]);
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (g_test_ramassage == 2 && (c->Dr6 & 8u) && g_case_surveillee >= 0) {   /* écriture dans la case vide */
        c->Dr6 = 0;
        noter_acces(c, "ecriture dans la case vide", g_veille[2]);
        g_veille[2] = 0;                          /* une fois : la case suivante sera surveillée ensuite */
        InterlockedExchange(&g_case_surveillee, -1);
        InterlockedExchange(&g_veille_changee, 1);
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (g_test_placard && (c->Dr6 & 8u) && g_veille[2] == g_adr_fini) {   /* TestPlacard : lecture de +0x5124 */
        c->Dr6 = 0;
        noter_lecture_fini(c);
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if ((c->Dr6 & 0xCu) && c->Eip != ADR_LECTURE) {     /* piège en écriture DR2/DR3 (diagnostic) */
        DWORD dr6 = c->Dr6;
        c->Dr6 = 0;
        if (dr6 & 4u) noter_ecriture(c, 2);
        if (dr6 & 8u) noter_ecriture(c, 3);
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (c->Eip != ADR_LECTURE)
        return EXCEPTION_CONTINUE_SEARCH;
    g_fil_jeu = GetCurrentThreadId();
    if (g_diagnostic && !g_coupe) {                    /* avant tout remplacement */
        diagnostiquer(c);
        noter_ramassage(c);                            /* recherche faite plus tard, hors du jeu */
    }
    if (!g_coupe && bonne_difficulte()) traiter_objet(c->Eax);
    if (g_coupe) {                         /* on retire le point d'arrêt de ce thread tout de suite */
        c->Dr0 = 0;
        c->Dr7 &= ~3u;
    }
    c->EFlags |= 0x10000;                  /* RF : exécuter l'instruction sans redéclencher */
    return EXCEPTION_CONTINUE_EXECUTION;
}

/* ------------------------------------------- armement des threads du jeu */

static DWORD g_threads_armes[MAX_THREADS];
static int   g_nb_threads;

static int deja_arme(DWORD tid)
{
    int i;
    for (i = 0; i < g_nb_threads; i++) if (g_threads_armes[i] == tid) return 1;
    return 0;
}

static void regler_thread(DWORD tid, int armer)
{
    HANDLE h = OpenThread(THREAD_GET_CONTEXT | THREAD_SET_CONTEXT | THREAD_SUSPEND_RESUME, FALSE, tid);
    CONTEXT c;
    if (!h) return;
    if (SuspendThread(h) != (DWORD)-1) {
        memset(&c, 0, sizeof c);
        c.ContextFlags = CONTEXT_DEBUG_REGISTERS;
        if (GetThreadContext(h, &c)) {
            if (armer) {
                int i;
                c.Dr0 = ADR_LECTURE;
                c.Dr7 = (c.Dr7 & ~0x000F0003u) | 1u;   /* L0 = 1, exécution, longueur 1 */
                /* pièges en écriture (diagnostic) : DRi = adresse, Li = 1, RWi = 01 (écriture), LENi = 11 (4 o) */
                c.Dr7 &= ~0xFFF000FCu;
                for (i = 1; i <= 3; i++) {
                    DWORD a = g_veille[i - 1];
                    (&c.Dr0)[i] = a;
                    if (a) c.Dr7 |= (1u << (2 * i)) | (g_veille_cond[i - 1] << (16 + 4 * i));
                }
            } else {
                if (c.Dr0 == ADR_LECTURE) { c.Dr0 = 0; c.Dr7 &= ~3u; }
                c.Dr1 = c.Dr2 = c.Dr3 = 0;
                c.Dr7 &= ~0xFFF000FCu;
            }
            SetThreadContext(h, &c);
        }
        ResumeThread(h);
    }
    CloseHandle(h);
}

/* Les registres de débogage du fil du jeu ont-ils été effacés (autre programme) ? Sans eux, un objet pris n'est plus vu : ni vrai nom
 * ni envoi (02/01/2027). Contrôlés chaque seconde, remis au besoin. */
static int fil_jeu_desarme(void)
{
    HANDLE h;
    CONTEXT c;
    int mal = 0, i;
    if (!g_fil_jeu || !(h = OpenThread(THREAD_GET_CONTEXT | THREAD_SUSPEND_RESUME, FALSE, g_fil_jeu))) return 0;
    if (SuspendThread(h) != (DWORD)-1) {
        memset(&c, 0, sizeof c);
        c.ContextFlags = CONTEXT_DEBUG_REGISTERS;
        if (GetThreadContext(h, &c)) {
            mal = c.Dr0 != ADR_LECTURE || !(c.Dr7 & 3u);
            for (i = 1; i <= 3; i++) if (g_veille[i - 1] && ((&c.Dr0)[i] != g_veille[i - 1] || !(c.Dr7 & (3u << (2 * i))))) mal = 1;
        }
        ResumeThread(h);
    }
    CloseHandle(h);
    return mal;
}

static void verifier_fil_jeu(void)
{
    static int dits;
    if (g_coupe || !fil_jeu_desarme()) return;
    regler_thread(g_fil_jeu, 1);
    if (dits < 50) { dits++; journal("Point d'arret efface sur le fil du jeu (autre programme ?) : remis."); }
}

static void parcourir_threads(int armer)
{
    DWORD moi = GetCurrentThreadId(), pid = GetCurrentProcessId();
    THREADENTRY32 te;
    HANDLE s = CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
    if (s == INVALID_HANDLE_VALUE) return;
    te.dwSize = sizeof te;
    if (armer && Thread32First(s, &te)) {       /* fils finis oubliés : Windows redonne leur numéro à un nouveau fil, qui n'était pas armé */
        static BYTE la[MAX_THREADS];
        int i, n = 0;
        memset(la, 0, sizeof la);
        do {
            if (te.th32OwnerProcessID == pid)
                for (i = 0; i < g_nb_threads; i++) if (g_threads_armes[i] == te.th32ThreadID) la[i] = 1;
        } while (Thread32Next(s, &te));
        for (i = 0; i < g_nb_threads; i++) if (la[i]) g_threads_armes[n++] = g_threads_armes[i];
        g_nb_threads = n;
    }
    if (Thread32First(s, &te)) {
        do {
            if (te.th32OwnerProcessID != pid || te.th32ThreadID == moi) continue;
            if (armer) {
                if (armer == 1 && deja_arme(te.th32ThreadID)) continue;
                if (deja_arme(te.th32ThreadID)) { regler_thread(te.th32ThreadID, 1); continue; }
                regler_thread(te.th32ThreadID, 1);
                if (g_nb_threads < MAX_THREADS) g_threads_armes[g_nb_threads++] = te.th32ThreadID;
            } else {
                regler_thread(te.th32ThreadID, 0);
            }
        } while (Thread32Next(s, &te));
    }
    CloseHandle(s);
}

/* Diagnostic : copie unique du code de bhd.exe tel qu'il est en mémoire (déchiffré par la protection
 * Steam) dans bhd_memoire.bin, pour l'étudier hors du jeu : trouver le code qui crée les objets posés et
 * celui qui charge leur modèle 3D. Fichier personnel, jamais publié. */
static void vider_image(void)
{
    static BYTE tampon[65536];
    char chemin[MAX_PATH];
    const IMAGE_DOS_HEADER *d = (const IMAGE_DOS_HEADER *)BASE_JEU;
    DWORD taille, a, ecrit, illisibles = 0;
    HANDLE f;

    _snprintf(chemin, MAX_PATH, "%sbhd_memoire.bin", g_dossier);
    if (GetFileAttributesA(chemin) != INVALID_FILE_ATTRIBUTES) return;      /* déjà fait */
    if (!lisible(d, sizeof *d, 0) || !lisible((const BYTE *)d + d->e_lfanew, sizeof(IMAGE_NT_HEADERS), 0)) return;
    taille = ((const IMAGE_NT_HEADERS *)((const BYTE *)d + d->e_lfanew))->OptionalHeader.SizeOfImage;
    f = CreateFileA(chemin, GENERIC_WRITE, 0, NULL, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) return;
    for (a = 0; a < taille; a += sizeof tampon) {
        DWORD n = taille - a < sizeof tampon ? taille - a : sizeof tampon, p;
        for (p = 0; p < n; p += 4096) {                     /* page par page : une page illisible = zéros */
            DWORD m = n - p < 4096 ? n - p : 4096;
            if (!copier(BASE_JEU + a + p, tampon + p, m)) { memset(tampon + p, 0, m); illisibles++; }
        }
        WriteFile(f, tampon, n, &ecrit, NULL);
    }
    CloseHandle(f);
    journal("Image de bhd.exe copiee dans bhd_memoire.bin : %lu octets (%lu page(s) illisible(s)).",
            (unsigned long)taille, (unsigned long)illisibles);
}

static BOOL CALLBACK chercher_fenetre(HWND w, LPARAM trouve)
{
    DWORD pid;
    GetWindowThreadProcessId(w, &pid);
    if (pid == GetCurrentProcessId() && IsWindowVisible(w)) { *(int *)trouve = 1; return FALSE; }
    return TRUE;
}

/* Client Archipelago invisible (09/12/2026) : « Activer » dans l'onglet Archipelago de l'application écrit dans
 * randomizer.ini la ligne ClientArchipelago=<commande> (l'exe de l'appli avec --archipelago). Avec une seed
 * Archipelago, on la lance au démarrage du jeu : elle se connecte au serveur et s'arrête toute seule quand le jeu se
 * ferme. Fichier lu en UTF-8 (chemins avec accents), lancement en UTF-16. Pas sous Wine / Proton : là, c'est
 * l'option de lancement Steam qui démarre le client (une commande Linux ne se lance pas d'ici). */
static int lancer_client(const char *cle)            /* 0 : lancé */
{
    char chemin[MAX_PATH], *texte, *ligne;
    wchar_t commande[2048];
    HANDLE h;
    DWORD taille, lu = 0;
    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    HMODULE ntdll = GetModuleHandleA("ntdll.dll");
    int echec = 1;
    if (ntdll && GetProcAddress(ntdll, "wine_get_version")) return 1;
    _snprintf(chemin, MAX_PATH, "%srandomizer.ini", g_dossier);
    h = CreateFileA(chemin, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING, 0, NULL);
    if (h == INVALID_HANDLE_VALUE) return 1;
    taille = GetFileSize(h, NULL);
    texte = (taille != INVALID_FILE_SIZE && taille < 65536) ? (char *)malloc(taille + 1) : NULL;
    if (texte && ReadFile(h, texte, taille, &lu, NULL)) texte[lu] = 0;
    CloseHandle(h);
    if (!texte) return 1;
    for (ligne = texte; ligne && *ligne; ) {
        char *fin = strpbrk(ligne, "\r\n");
        if (fin) *fin = 0;
        while (*ligne == ' ' || *ligne == '\t') ligne++;
        if (_strnicmp(ligne, cle, strlen(cle)) == 0) {
            char *v = strchr(ligne, '=');
            if (v && v[1] && MultiByteToWideChar(CP_UTF8, 0, v + 1, -1, commande, 2048) > 0) {
                memset(&si, 0, sizeof si);
                si.cb = sizeof si;
                if (CreateProcessW(NULL, commande, NULL, NULL, FALSE, CREATE_NO_WINDOW | DETACHED_PROCESS, NULL,
                                   NULL, &si, &pi)) {
                    CloseHandle(pi.hThread);
                    CloseHandle(pi.hProcess);
                    echec = 0;
                    journal("Archipelago : client lance (%s).", v + 1);
                } else {
                    journal("Archipelago : client non lance (erreur %lu) : %s", (unsigned long)GetLastError(), v + 1);
                }
            }
            break;
        }
        ligne = fin ? fin + 1 : NULL;
    }
    free(texte);
    return echec;
}

/* « Se connecter » dans le menu en jeu, sans client : l'appli écrit CommandeArchipelago dès qu'on l'ouvre. */
static int client_depuis_menu(void) { return lancer_client("CommandeArchipelago"); }

static void lancer_client_archipelago(void)
{
    static const char *const vieux[] = { "randomizer_ap_ordre.txt", "randomizer_ap_etat.txt" };
    char f[MAX_PATH];
    int i;
    for (i = 0; i < 2; i++) { _snprintf(f, MAX_PATH, "%s%s", g_dossier, vieux[i]); DeleteFileA(f); }      /* lancement précédent */
    messages_preparer(g_dossier);
    if (g_ap) lancer_client("ClientArchipelago");
}

/* PasserOuverture (essai 2, 18/12/2026 : le logo Capcom passait encore) : le point d'arrêt des logos est posé dès
 * que le code est déchiffré (octets attendus présents), sans attendre la fenêtre + 3 s comme le reste. */
static volatile LONG g_veh_ajoute;
static void ouverture_tot(void)
{
    if (!g_passer_ouverture || g_logos_pose || !lisible((void *)ADR_LOGOS, sizeof g_logos_attendu, 0) ||
        memcmp((void *)ADR_LOGOS, g_logos_attendu, sizeof g_logos_attendu) != 0) return;
    if (!InterlockedExchange(&g_veh_ajoute, 1)) AddVectoredExceptionHandler(1, gestionnaire);
    poser_int3(ADR_LOGOS, g_logos_attendu, sizeof g_logos_attendu, &g_logos_pose, 1, "bhd.exe+4661A0");
}

static DWORD WINAPI surveillance(LPVOID inutile)
{
    int fenetre = 0;
    unsigned tour;
    (void)inutile;

    lancer_client_archipelago();

    /* On attend que le jeu soit vraiment lancé (fenêtre visible) : avant, la protection Steam
     * déchiffre encore le code et n'aime pas forcément les registres de débogage. */
    while (!fenetre) {
        int k;
        for (k = 0; k < 10; k++) { ouverture_tot(); Sleep(50); }
        EnumWindows(chercher_fenetre, (LPARAM)&fenetre);
    }
    {
        int k;
        for (k = 0; k < 60; k++) { ouverture_tot(); Sleep(50); }   /* 3 s */
    }

    if (g_diagnostic) vider_image();
    if (g_visible) preparer_modeles_perso();          /* avant les listes de modèles des pièces */
    preparer_eclats();                                 /* avant les listes : les noms iNNNp restent ceux du jeu */
    if (g_visible || g_nb_examens) ajouter_modeles();   /* écran titre : aucune pièce n'est encore chargée */
    if (g_visible) ajouter_modeles_classes_empruntees();
    ajouter_eclats_pieces();
    if (g_perso == 1) {                                /* seed Jill : pistolet de départ remplacé -> mains nues */
        int k, pistolet = 0;
        for (k = 0; k < g_nb_inv; k++) if (g_inv[k].caseno == 0 && g_inv[k].ancien == 3 && g_inv[k].id != 3) pistolet = 1;
        if (pistolet)
            journal("Mains nues de Jill : animations du couteau (wep11) ajoutees a %d piece(s).",
                    ajouter_arc_partout("wep11"));
    }
    /* Pas de message d'accueil : c'est le client Archipelago qui annoncera la connexion (07/12/2026). */
    lister_modules();
    if (g_messages_jeu) messages_demarrer(g_dossier, journal);
    if (g_discord) demarrer_discord();
    if (!InterlockedExchange(&g_veh_ajoute, 1)) AddVectoredExceptionHandler(1, gestionnaire);
    InterlockedExchange(&g_actif, 1);
    journal("Point d'arret pose en bhd.exe+1512ED.");
    if (poser_int3(ADR_NOUVELLE_PARTIE, g_nouvelle_partie_attendu, sizeof g_nouvelle_partie_attendu,
                   &g_nouvelle_partie_pose, 1, "bhd.exe+EE840"))
        journal("Nouvelle partie : point d'arret pose en bhd.exe+EE840 (etat du randomizer remis a zero).");
    if (g_passer_ouverture && g_logos_pose)
        journal("PasserOuverture : point d'arret des logos pose des le dechiffrement du code (bhd.exe+4661A0).");
    else if (g_passer_ouverture && !g_logos_sautes_deja &&
             poser_int3(ADR_LOGOS, g_logos_attendu, sizeof g_logos_attendu, &g_logos_pose, 1, "bhd.exe+4661A0"))
        journal("PasserOuverture : point d'arret pose (logos, bhd.exe+4661A0).");
    if ((g_passer_intro || g_seed_passer_intro) &&
        poser_int3(ADR_VIDEO_INTRO, g_video_intro_attendu, sizeof g_video_intro_attendu, &g_video_intro_pose, 1,
                   "bhd.exe+464F43") &&
        poser_int3(ADR_FAUX_CHARGEMENT, g_faux_chargement_attendu, sizeof g_faux_chargement_attendu,
                   &g_faux_chargement_pose, 1, "bhd.exe+4650BE") &&
        poser_int3(ADR_ETAT_10, g_etat_10_attendu, sizeof g_etat_10_attendu, &g_etat_10_pose, 1, "bhd.exe+46504E"))
        journal("PasserIntro : points d'arret poses (video d'arrivee bhd.exe+464F43, faux chargement +4650BE, depart +46504E).");
    /* Jill (05/12/2026) : son propre point d'arrêt (ADR_NP_ARMES_JILL) : départ normal comme sans armes infinies */
    if (g_ufp && g_perso == 1 && poser_int3(ADR_NP_ARMES_JILL, g_np_armes_jill_attendu, sizeof g_np_armes_jill_attendu,
                                            &g_np_armes_jill_pose, 1, "bhd.exe+EE861"))
        journal("Une fois de plus (Jill) : point d'arret pose en bhd.exe+EE861 (armes infinies du depart).");
    if (g_ufp && g_perso != 1 && poser_int3(ADR_NP_ARMES, g_np_armes_attendu, sizeof g_np_armes_attendu, &g_np_armes_pose, 1,
                            "bhd.exe+EEAF8"))
        journal("Une fois de plus : point d'arret pose en bhd.exe+EEAF8 (armes infinies du depart).");
    if (g_placard && poser_int3(ADR_PLACARD, g_placard_attendu, sizeof g_placard_attendu, &g_placard_pose, 1,
                                "bhd.exe+A48FB"))
        journal("Cle du placard : point d'arret pose en bhd.exe+A48FB (porte de la salle des costumes).");
    if (g_rebecca && poser_int3(ADR_REBECCA, g_rebecca_attendu, sizeof g_rebecca_attendu, &g_rebecca_pose, 1,
                                "bhd.exe+AFEE1")
        && poser_int3(ADR_REBECCA_106, g_rebecca_106_attendu, sizeof g_rebecca_106_attendu, &g_rebecca_106_pose, 1,
                      "bhd.exe+A3E41"))
        journal("Rebecca : points d'arret poses en bhd.exe+AFEE1 et +A3E41 (sauvetage sans compte a rebours).");
    if (g_digicode && poser_int3(ADR_DIGICODE, g_digicode_attendu, sizeof g_digicode_attendu, &g_digicode_pose, 1,
                                 "bhd.exe+C1C50"))
        journal("Digicode : point d'arret pose en bhd.exe+C1C50 (porte de la Medical Room).");
    if (g_releve || g_test_ennemis || g_nb_test_ennemi || g_nb_ennemis_seed || g_nb || g_ap) {      /* seed : bilan des ennemis */
        int n = poser_int3(ADR_ENNEMI_E1, g_ennemi_e1_attendu, sizeof g_ennemi_e1_attendu, &g_ennemi_e1_pose, 1,
                           "bhd.exe+7F056")
              + poser_int3(ADR_ENNEMI_E2, g_ennemi_e2_attendu, sizeof g_ennemi_e2_attendu, &g_ennemi_e2_pose, 1,
                           "bhd.exe+7F206")
              + poser_int3(ADR_ENNEMI_E3, g_ennemi_e3_attendu, sizeof g_ennemi_e3_attendu, &g_ennemi_e3_pose, 1,
                           "bhd.exe+7F3A4")
              + poser_int3(ADR_ENNEMI_CREE, g_ennemi_cree_attendu, sizeof g_ennemi_cree_attendu, &g_ennemi_cree_pose,
                           1, "bhd.exe+7EF00");
        journal("Ennemis : %d point(s) d'arret pose(s) sur 4 (bhd.exe+7F056, +7F206, +7F3A4, +7EF00).", n);
    }
    if (g_nb_sons || g_nb_sons_seed) {
        int a, b;
        g_adr_sons_piece = chercher_code(g_sons_piece_motif, sizeof g_sons_piece_motif);
        g_adr_sons_type = chercher_code(g_sons_type_motif, sizeof g_sons_type_motif);
        journal("TestEnnemiSons : code trouve en bhd.exe+%lX et bhd.exe+%lX (vidage : +4E2F3A et +4E2E70).",
                (unsigned long)(g_adr_sons_piece ? g_adr_sons_piece - BASE_JEU : 0),
                (unsigned long)(g_adr_sons_type ? g_adr_sons_type - BASE_JEU : 0));
        a = g_adr_sons_piece && poser_int3(ADR_SONS_PIECE, g_sons_piece_attendu, sizeof g_sons_piece_attendu, &g_sons_piece_pose, 1,
                           "bhd.exe+4E2F3A");
        b = g_adr_sons_type && poser_int3(ADR_SONS_TYPE, g_sons_type_attendu, sizeof g_sons_type_attendu, &g_sons_type_pose, 1,
                           "bhd.exe+4E2E70");
        journal("TestEnnemiSons : point d'arret bhd.exe+4E2F3A %s, bhd.exe+4E2E70 %s.", a ? "pose" : "NON pose",
                b ? "pose" : "NON pose");
        for (a = 0, b = 0; a < g_nb_sons; a++) b |= g_sons_type[a] == 0x21;
        for (a = 0; a < g_nb_sons_seed; a++) b |= g_sons_seed[a].type == 0x21;
        if (b) {                                       /* seulement si Forest est dans la seed ou dans un essai */
            DWORD m = chercher_code(g_sons_cri_motif, sizeof g_sons_cri_motif);
            g_adr_sons_cri = m ? m + 9 : 0;
            a = m && poser_int3(g_adr_sons_cri, g_sons_cri_attendu, sizeof g_sons_cri_attendu, &g_sons_cri_pose, 1,
                                "bhd.exe+4E0E7A");
            journal("Cris de Forest : point d'arret bhd.exe+%lX %s.", (unsigned long)(m ? g_adr_sons_cri - BASE_JEU : 0),
                    a ? "pose" : "NON pose");
        }
    }
    if ((g_releve || g_test_ennemis || g_nb_test_porte || g_nb_portes_seed) &&
        poser_int3(ADR_PORTE_COPIE, g_porte_copie_attendu, sizeof g_porte_copie_attendu, &g_porte_copie_pose, 1,
                   "bhd.exe+7DF7B"))
        journal("Releve des portes : point d'arret pose en bhd.exe+7DF7B (fiches des portes au chargement d'une piece).");
    if (g_nb_portes_seed) {
        poser_int3(ADR_PIECE_AVANT, g_piece_avant_attendu, sizeof g_piece_avant_attendu, &g_piece_avant_pose, 1, "bhd.exe+8B30D");
        journal("Portes du milieu d'une piece : point d'arret %s en bhd.exe+7DC8F.",
                poser_int3(ADR_PORTE_MILIEU, g_porte_milieu_attendu, sizeof g_porte_milieu_attendu, &g_porte_milieu_pose, 1,
                           "bhd.exe+7DC8F") ? "pose" : "NON pose");
    }
    lire_musiques();
    musiques_refusees();
    if (g_nb_musiques) {
        g_adr_musiques = chercher_code(g_musiques_attendu, sizeof g_musiques_attendu);
        journal("Musiques : point d'arret %s (bhd.exe+%lX, vidage : +47345B).",
                g_adr_musiques && poser_int3(g_adr_musiques, g_musiques_attendu, sizeof g_musiques_attendu, &g_musiques_pose, 1,
                                             "musiques") ? "pose" : "NON pose",
                (unsigned long)(g_adr_musiques ? g_adr_musiques - BASE_JEU : 0));
    }
    lire_bruitages();
    if (g_nb_bruitages) {
        DWORD m = chercher_code(g_bruitages_motif, sizeof g_bruitages_motif);
        g_adr_bruitages = m ? m + 15 : 0;
        journal("Bruitages : point d'arret %s (bhd.exe+%lX, vidage : +4B8C31).",
                m && poser_int3(g_adr_bruitages, g_bruitages_motif + 15, 6, &g_bruitages_pose, 1, "bruitages") ? "pose" : "NON pose",
                (unsigned long)(m ? g_adr_bruitages - BASE_JEU : 0));
    }
    if (g_interface) { demarrer_tracker(); demarrer_menu(); g_action_sauver = sauver_demander; g_action_musique = refuser_musique; g_action_client = client_depuis_menu; }
    if (g_examens_voulus && poser_examen(1))
        journal("Objets examines : point d'arret pose en bhd.exe+151284 (%d remplacement(s) prevu(s)).", g_nb_examens);

    for (tour = 0;; tour++) {
        if (g_coupe) {
            if (g_nb) regler_piege_fusil();
            if (g_nb_portes_seed) regler_portes_histoire();
            if (g_examen_pose) poser_examen(0);
            if (g_resultats_pose)
                poser_int3(ADR_RESULTATS, g_resultats_attendu, sizeof g_resultats_attendu, &g_resultats_pose, 0, "");
            if (g_malle_objet_pose)
                poser_int3(ADR_MALLE_OBJET, g_malle_objet_attendu, sizeof g_malle_objet_attendu, &g_malle_objet_pose, 0, "");
            if (g_malle_etat4_pose)
                poser_int3(ADR_MALLE_ETAT4, g_malle_etat4_attendu, sizeof g_malle_etat4_attendu, &g_malle_etat4_pose, 0, "");
            if (g_sv_ruban) sauver_points(0);
            if (g_musiques_pose)
                poser_int3(g_adr_musiques, g_musiques_attendu, sizeof g_musiques_attendu, &g_musiques_pose, 0, "");
            if (g_bruitages_pose)
                poser_int3(g_adr_bruitages, g_bruitages_motif + 15, 6, &g_bruitages_pose, 0, "");
            if (g_placard_pose)
                poser_int3(ADR_PLACARD, g_placard_attendu, sizeof g_placard_attendu, &g_placard_pose, 0, "");
            if (g_piece_avant_pose)
                poser_int3(ADR_PIECE_AVANT, g_piece_avant_attendu, sizeof g_piece_avant_attendu, &g_piece_avant_pose, 0, "");
            if (g_porte_milieu_pose)
                poser_int3(ADR_PORTE_MILIEU, g_porte_milieu_attendu, sizeof g_porte_milieu_attendu, &g_porte_milieu_pose, 0, "");
            if (g_porte_copie_pose)
                poser_int3(ADR_PORTE_COPIE, g_porte_copie_attendu, sizeof g_porte_copie_attendu, &g_porte_copie_pose, 0,
                           "");
            if (g_sons_piece_pose)
                poser_int3(ADR_SONS_PIECE, g_sons_piece_attendu, sizeof g_sons_piece_attendu, &g_sons_piece_pose, 0, "");
            if (g_sons_type_pose)
                poser_int3(ADR_SONS_TYPE, g_sons_type_attendu, sizeof g_sons_type_attendu, &g_sons_type_pose, 0, "");
            if (g_sons_cri_pose)
                poser_int3(g_adr_sons_cri, g_sons_cri_attendu, sizeof g_sons_cri_attendu, &g_sons_cri_pose, 0, "");
            if (g_ennemi_e1_pose)
                poser_int3(ADR_ENNEMI_E1, g_ennemi_e1_attendu, sizeof g_ennemi_e1_attendu, &g_ennemi_e1_pose, 0, "");
            if (g_ennemi_e2_pose)
                poser_int3(ADR_ENNEMI_E2, g_ennemi_e2_attendu, sizeof g_ennemi_e2_attendu, &g_ennemi_e2_pose, 0, "");
            if (g_ennemi_e3_pose)
                poser_int3(ADR_ENNEMI_E3, g_ennemi_e3_attendu, sizeof g_ennemi_e3_attendu, &g_ennemi_e3_pose, 0, "");
            if (g_ennemi_cree_pose)
                poser_int3(ADR_ENNEMI_CREE, g_ennemi_cree_attendu, sizeof g_ennemi_cree_attendu, &g_ennemi_cree_pose,
                           0, "");
            if (g_np_armes_pose)
                poser_int3(ADR_NP_ARMES, g_np_armes_attendu, sizeof g_np_armes_attendu, &g_np_armes_pose, 0, "");
            if (g_np_armes_jill_pose)
                poser_int3(ADR_NP_ARMES_JILL, g_np_armes_jill_attendu, sizeof g_np_armes_jill_attendu,
                           &g_np_armes_jill_pose, 0, "");
            if (g_video_intro_pose)
                poser_int3(ADR_VIDEO_INTRO, g_video_intro_attendu, sizeof g_video_intro_attendu, &g_video_intro_pose,
                           0, "");
            if (g_faux_chargement_pose)
                poser_int3(ADR_FAUX_CHARGEMENT, g_faux_chargement_attendu, sizeof g_faux_chargement_attendu,
                           &g_faux_chargement_pose, 0, "");
            if (g_salle_105_pose)
                poser_int3(ADR_SALLE_105, g_salle_105_attendu, sizeof g_salle_105_attendu, &g_salle_105_pose, 0, "");
            if (g_logos_pose)
                poser_int3(ADR_LOGOS, g_logos_attendu, sizeof g_logos_attendu, &g_logos_pose, 0, "");
            if (g_etat_10_pose)
                poser_int3(ADR_ETAT_10, g_etat_10_attendu, sizeof g_etat_10_attendu, &g_etat_10_pose, 0, "");
            parcourir_threads(0);
            journal("Points d'arret retires de tous les threads.");
            return 0;
        }
        if (InterlockedExchange(&g_veille_changee, 0)) parcourir_threads(2);   /* pièges déplacés */
        else if (tour % 4 == 2) verifier_fil_jeu();
        else if (tour % 4 == 0) parcourir_threads(1);   /* arme les threads créés depuis le dernier passage */
        if (g_diagnostic || g_releve) diagnostic_periodique();
        if (g_malle_dev && !g_ap) malle_dev_tour();
        else if (g_malle_partout && !g_ap) malle_distance_tour();
        if (g_nb || g_ap) regler_forest();
        if (g_nb) regler_piege_fusil();
        if (g_nb_portes_seed) regler_portes_histoire();
        if (g_releve || g_test_ennemis || g_nb_test_porte || g_nb_portes_seed) ecrire_portes_vues();
        noter_serrures();
        if (InterlockedExchange(&g_fusil_mur_pose, 0)) journal("Portes aleatoires : fusil du mur (116) mis en place.");
        ecrire_musiques_vues();
        ecrire_bruitages_vus();
        bilan_ennemis();
        sauver_tour();
        if (g_releve || g_test_ennemis || g_nb_test_ennemi || g_nb_ennemis_seed) ecrire_ennemis_vus();
        {
            static LONG vus;
            if (g_sons_force_n != vus) {
                vus = g_sons_force_n;
                journal("Sons des ennemis : piece %lX, sons du type %lX charges a la place du type %lX.",
                        (unsigned long)g_sons_force_piece, (unsigned long)g_sons_force_vers,
                        (unsigned long)g_sons_force_de);
            }
        }
        if (g_releve || g_test_ennemis) releve_portes_tour();
        reveil_passage();
        if (g_test_ennemis) { recherche_periodique(); photo_unites(); reveil_touche(); }
        /* Inventaire et malle de départ : vérifiés à chaque tour (4 fois par seconde), pour modifier la nouvelle partie
         * pendant son chargement, AVANT l'apparition du joueur (test du 21/11/2026 : après 4 s, Chris tenait déjà le
         * couteau). Les deux ne s'appliquent qu'au contenu exact de départ : jamais deux fois. */
        noter_difficulte();
        if (g_test_placard && !g_adr_fini && lisible((void *)ADR_PTR_PARTIE, 4, 0) && *(DWORD *)ADR_PTR_PARTIE) {
            g_adr_fini = *(DWORD *)ADR_PTR_PARTIE + g_test_placard_ofs;
            g_veille[2] = g_adr_fini;
            g_veille_cond[2] = 0xF;               /* lecture ou écriture, 4 octets */
            InterlockedExchange(&g_veille_changee, 1);
            journal("TestPlacard : surveillance de %08lX (valeur %08lX).", (unsigned long)g_adr_fini,
                    (unsigned long)*(DWORD *)g_adr_fini);
        }
        /* TestRamassage=1 : les trois pointeurs du nom (DR1 à DR3 : placements et décors non remplacés pendant le
         * test) ; =2 : la première case vide de l'inventaire (DR3), en écriture */
        if (g_test_ramassage == 1 && g_nom_ap_fait && g_nb_rediriges > 0 && g_veille[0] != g_rediriges[0]) {
            int b;
            for (b = 0; b < 3; b++) {
                g_veille[b] = b < g_nb_rediriges ? g_rediriges[b] : 0;
                g_veille_cond[b] = 0xF;
            }
            InterlockedExchange(&g_veille_changee, 1);
            journal("TestRamassage : surveillance des %d pointeur(s) du nom (%08lX %08lX %08lX).", g_nb_rediriges,
                    (unsigned long)g_veille[0], (unsigned long)g_veille[1], (unsigned long)g_veille[2]);
        }
        if (g_test_ramassage == 2 && g_case_surveillee < 0 && lisible((void *)ADR_PTR_PARTIE, 4, 0) &&
            *(DWORD *)ADR_PTR_PARTIE && bonne_difficulte()) {
            DWORD partie = *(DWORD *)ADR_PTR_PARTIE;
            int k, n = lisible((void *)(partie + 0x5110), 4, 0) && *(DWORD *)(partie + 0x5110) == 1 ? 8 : 6;
            for (k = 0; k < n; k++)
                if (lisible((void *)(partie + 0x38 + 8 * k), 8, 0) && *(DWORD *)(partie + 0x38 + 8 * k) == 0) break;
            if (k < n) {
                g_veille[2] = partie + 0x38 + 8 * k;
                g_veille_cond[2] = 0xD;               /* écriture, 4 octets */
                InterlockedExchange(&g_case_surveillee, k);
                InterlockedExchange(&g_veille_changee, 1);
                journal("TestRamassage : case %d de l'inventaire surveillee en ecriture (%08lX).", k + 1,
                        (unsigned long)g_veille[2]);
            }
        }
        if ((g_nb_inv || g_depart_id) && !g_coupe && bonne_difficulte()) preparer_inventaire_depart();
        if (g_retirer_couteau && !g_coupe && bonne_difficulte()) retirer_couteau_en_main();
        if (g_malle_sans_cle && !g_coupe && bonne_difficulte()) cle_hors_malle();
        if (g_nb_malle && !g_coupe && bonne_difficulte()) remplacer_malle_depart();
        if (g_secours_a_donner && !g_coupe) {
            InterlockedExchange(&g_secours_a_donner, 0);
            if (!etat_a(ETAT_SECOURS_DONNE) && !etat_a(ETAT_CHIEN_PRIS)) {
                etat_noter(ETAT_SECOURS_DONNE);
                journal("Plante 42 tuee sans l'objet du chien du balcon (le chien ne viendra plus) : il est mis dans la malle.");
                donner_malle(g_secours_id, g_secours_qte);
            }
        }
        if ((g_test_donner_id || g_test_malle || g_test_malle_id || g_test_piles) && !g_coupe)
            test_donner();
        if (g_test_marque && !g_coupe) test_marque();
        if (g_test_arsenal && g_arsenal_etape == 0 && tour % 4 == 0) {
            /* copie de la partie gardée en mémoire, chaque seconde : celle d'AVANT la prise (le déclencheur,
             * bhd.exe+1512ED, arrive à la prise elle-même) */
            static BYTE *copie;
            DWORD partie;
            if (!copie) copie = (BYTE *)VirtualAlloc(NULL, 0xE6000, MEM_COMMIT, PAGE_READWRITE);
            if (copie && lisible((void *)ADR_PTR_PARTIE, 4, 0) && (partie = *(DWORD *)ADR_PTR_PARTIE)) {
                SIZE_T lu = 0;
                ReadProcessMemory(GetCurrentProcess(), (void *)partie, copie, 0xE6000, &lu);
                g_arsenal_copie = copie;
            }
            {   /* objet du personnage */
                static BYTE *cj;
                DWORD j = adresse_joueur();
                SIZE_T lu = 0;
                if (!cj) cj = (BYTE *)VirtualAlloc(NULL, TAILLE_JOUEUR, MEM_COMMIT, PAGE_READWRITE);
                if (cj && j && ReadProcessMemory(GetCurrentProcess(), (void *)j, cj, TAILLE_JOUEUR, &lu))
                    g_arsenal_copie_joueur = cj;
            }
        }
        if (g_test_arsenal && g_arsenal_etape == 1) {
            char chemin[MAX_PATH];
            HANDLE h;
            DWORD ecrit;
            _snprintf(chemin, MAX_PATH, "%srandomizer_partie_avant.bin", g_dossier);
            h = CreateFileA(chemin, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
            if (h != INVALID_HANDLE_VALUE && g_arsenal_copie) {
                WriteFile(h, g_arsenal_copie, 0xE6000, &ecrit, NULL);
                journal("TestArsenal : copie d'avant la prise ecrite (randomizer_partie_avant.bin).");
            }
            if (h != INVALID_HANDLE_VALUE) CloseHandle(h);
            if (g_arsenal_copie_joueur) ecrire_fichier("randomizer_joueur_avant.bin", g_arsenal_copie_joueur, TAILLE_JOUEUR);
            g_arsenal_depuis = GetTickCount();
            InterlockedExchange(&g_arsenal_etape, 2);
        } else if (g_test_arsenal && g_arsenal_etape == 2 && GetTickCount() - g_arsenal_depuis > 20000) {
            copier_partie_vers("randomizer_partie_apres.bin");
            {
                static BYTE cj[TAILLE_JOUEUR];
                DWORD j = adresse_joueur();
                SIZE_T lu = 0;
                if (j && ReadProcessMemory(GetCurrentProcess(), (void *)j, cj, TAILLE_JOUEUR, &lu)) {
                    ecrire_fichier("randomizer_joueur_apres.bin", cj, TAILLE_JOUEUR);
                    journal("TestArsenal : personnage en %08lX copie (avant / apres).", (unsigned long)j);
                }
            }
            InterlockedExchange(&g_arsenal_etape, 0);
        }
        if (g_passer_intro || g_seed_passer_intro) passer_intro_tour();
        if (InterlockedExchange(&g_logos_sautes, 0))
            journal("PasserOuverture : logos et video d'ouverture sautes, ecran titre direct (bhd.exe+4661A0).");
        if (InterlockedExchange(&g_video_intro_sautee, 0))
            journal("PasserIntro : video d'arrivee au manoir sautee (bhd.exe+464F43).");
        {
            LONG f = InterlockedExchange(&g_depart_fait, 0);
            if (f == 1) journal("PasserIntro : depart directement dans la Dining Room (scenes du hall sautees).");
            else if (f) journal("PasserIntro : piece de depart inattendue (%X%02X), rien n'est change.",
                                (unsigned)((f >> 8) & 0xFF), (unsigned)(f & 0xFF));
        }
        if (InterlockedExchange(&g_faux_chargement_coupe, 0))
            journal("PasserIntro : faux chargement coupe (minuteur mis a 0, bhd.exe+4650BE).");
        if (InterlockedExchange(&g_nouvelle_partie_vue, 0) &&
            (g_np_ap = GetTickCount() | 1, g_np_marquer = 1, g_passer_intro_arme = g_passer_intro || g_seed_passer_intro, 1))
            journal("Nouvelle partie : etat du randomizer de la partie d'avant efface (objets Archipelago recus "
                    "redonnes, secours du chien remis a zero).");
        if (tour % 4 == 1 && !g_coupe && bonne_difficulte()) {   /* chaque seconde, solo comme Archipelago */
            DWORD piece_ici = 0;
            int k;
            for (k = 0; k < 4 && piece_actuelle(&piece_ici) && piece_ici; k++) defense_hors_malle();
        }
        if (g_ap) {
            if (tour % 4 == 2 && !g_coupe && bonne_difficulte() && g_visible) ap_renommer();   /* chaque seconde */
            if (!g_resultats_pose && !g_coupe)
                poser_int3(ADR_RESULTATS, g_resultats_attendu, sizeof g_resultats_attendu, &g_resultats_pose, 1,
                           "bhd.exe+132650");
            ap_noter_fin();
            if (g_modeles_perso[3].actif && !g_coupe) {      /* (voir aussi TestPlacement plus bas) */        /* objet Archipelago : place et prise */
                if (!g_place_pose) poser_int3(ADR_PLACE, g_place_attendu, sizeof g_place_attendu, &g_place_pose, 1,
                                              "bhd.exe+1513CF");
                if (!g_prise_ap_pose) poser_int3(ADR_PRISE_AP, g_prise_ap_attendu, sizeof g_prise_ap_attendu,
                                                 &g_prise_ap_pose, 1, "bhd.exe+1515A4");
            }
            malle_distance_tour();
            ap_ecrire_lieux();
            if (tour % 4 == 3) { tracker_tour(); ap_rattraper(); }          /* chaque seconde */
            if (!g_coupe && bonne_difficulte()) ap_donner();
        }
        if (g_visible) basculer_modeles_perso(!g_coupe && bonne_difficulte());
        if (g_visible) remettre_modeles_placement();
        if (g_visible && g_ap && !g_spawn2_obj_pose && g_actif && g_modeles_perso[3].actif)   /* logos « spéciaux » */
            poser_int3(ADR_SPAWN2_OBJ, g_spawn2_obj_attendu, sizeof g_spawn2_obj_attendu, &g_spawn2_obj_pose, 1,
                       "bhd.exe+8191B");
        if (InterlockedExchange(&g_logo_special, 0))
            journal("Logo Archipelago : modele d'un objet special (SpawnItem2) retenu.");
        if (g_visible && !g_spawn_obj_pose && g_actif)       /* création des modèles posés (taille, relevé) */
            poser_int3(ADR_SPAWN_OBJ, g_spawn_obj_attendu, sizeof g_spawn_obj_attendu, &g_spawn_obj_pose, 1,
                       "bhd.exe+81A89");
        if (g_visible) remettre_tailles();
        if (g_visible) {                                    /* tombe de droite (312) : objets pris encore affichés */
            DWORD piece = 0, scene = lisible((void *)ADR_SCENE, 4, 0) ? *(DWORD *)ADR_SCENE : 0;
            if (piece_actuelle(&piece)) cacher_modeles_tombe(piece, scene);
        }
        if (g_test_placement) copier_modeles_notes();
        if (g_visible && !g_coupe && bonne_difficulte()) mettre_a_jour_evenements();
        if (g_discord) discord_tour();
        if (g_messages_jeu) {
            messages_lire_fichier();
            if (g_nom_piece || g_interface) afficher_nom_piece();
            if (g_interface && !g_coupe) { tracker_tour(); grille_tour(); annoncer_interface(); annoncer_malle(); }
            static int mesures_fps;
            if (tour % 40 == 0 && mesures_fps < 8) {   /* ~10 s : images par seconde, première minute seulement */
                static LONG avant_p = -1;
                static DWORD avant_t;
                LONG p, pc, fs;
                DWORD t = GetTickCount();
                messages_bilan(&p, &pc, &fs);
                if (avant_p >= 0 && t > avant_t && p != avant_p) {
                    journal("Images par seconde : %.1f (%ld images en %lu ms).", (p - avant_p) * 1000.0 / (t - avant_t),
                            p - avant_p, (unsigned long)(t - avant_t));
                    mesures_fps++;
                }
                avant_p = p;
                avant_t = t;
            }
        }
        Sleep(250);
    }
}

/* ------------------------------------------------------------ démarrage */

/* ------------------------------------------------------- qualité de vie */

/* Door skip (onglet Qualité de vie, 07/12/2026) : les animations de portes sont sautées. Repris du BhdTool d'Eleval
 * (github.com/eleval/BhdTool, GPL v3, OptionsTool.cpp, adresses « September 2026 build ») ; correctif du son de
 * l'ascenseur du labo : mod Door Skip de FluffyQuack. Octets d'origine relevés en jeu (door skip du BhdTool décoché).
 * Les 5 endroits sont vérifiés AVANT d'écrire : tous d'origine ou déjà modifiés (BhdTool avec son door skip), sinon
 * rien n'est touché. Indépendant de la seed : marche aussi sans seed installée. DoorSkip=1 dans randomizer.ini. */
typedef struct {
    DWORD rva;
    DWORD taille;
    BYTE  origine[6];
    BYTE  remplace[6];
    const char *role;
} Retouche;

static const Retouche g_door_skip_code[] = {
    { 0x7C8DD, 3, { 0x83, 0xF8, 0x01 }, { 0xEB, 0x0E, 0x90 }, "animation de la porte" },
    { 0x7C8ED, 5, { 0x83, 0x7F, 0x1C, 0x03, 0x8B }, { 0xE9, 0x2D, 0x00, 0x00, 0x00 }, "sons de la porte" },
    { 0x8B8B8, 6, { 0x0F, 0x82, 0x51, 0x07, 0x00, 0x00 }, { 0x90, 0x90, 0x90, 0x90, 0x90, 0x90 },
      "porte affichee 5 images" },
    { 0x8B5BE, 6, { 0x0F, 0x84, 0x4B, 0x0A, 0x00, 0x00 }, { 0x90, 0x90, 0x90, 0x90, 0x90, 0x90 },
      "debut de l'animation" },
    { 0x268A9A, 1, { 0xFB }, { 0xFA }, "son de l'ascenseur du labo (sans boucle)" },
};
#define NB_DOOR_SKIP (int)(sizeof g_door_skip_code / sizeof *g_door_skip_code)
static int g_door_skip;

static void appliquer_door_skip(void)
{
    int i, deja = 0;
    for (i = 0; i < NB_DOOR_SKIP; i++) {
        const Retouche *r = &g_door_skip_code[i];
        BYTE *p = (BYTE *)(BASE_JEU + r->rva);
        if (!lisible(p, r->taille, 0)) {
            journal("Door skip : bhd.exe+%lX illisible, rien n'est change.", (unsigned long)r->rva);
            return;
        }
        if (memcmp(p, r->remplace, r->taille) == 0) deja++;
        else if (memcmp(p, r->origine, r->taille) != 0) {
            journal("Door skip : code inattendu en bhd.exe+%lX (%s), rien n'est change.", (unsigned long)r->rva,
                    r->role);
            return;
        }
    }
    if (deja == NB_DOOR_SKIP) {
        journal("Door skip : deja actif (door skip du BhdTool ?), rien a faire.");
        return;
    }
    for (i = 0; i < NB_DOOR_SKIP; i++) {
        const Retouche *r = &g_door_skip_code[i];
        BYTE *p = (BYTE *)(BASE_JEU + r->rva);
        DWORD ancienne, inutile;
        if (memcmp(p, r->remplace, r->taille) == 0) continue;
        if (!VirtualProtect(p, r->taille, PAGE_EXECUTE_READWRITE, &ancienne)) {
            journal("Door skip : bhd.exe+%lX non modifiable (%s).", (unsigned long)r->rva, r->role);
            continue;
        }
        memcpy(p, r->remplace, r->taille);
        VirtualProtect(p, r->taille, ancienne, &inutile);
        FlushInstructionCache(GetCurrentProcess(), p, r->taille);
    }
    journal("Door skip actif : animations de portes sautees (%d endroit(s) du code, %d deja modifie(s)).",
            NB_DOOR_SKIP, deja);
}

/* Curseur caché et fenêtre sans bordure (onglet Qualité de vie, 07/12/2026). Rien dans le code du jeu : on ajoute
 * notre traitement des messages Windows de sa fenêtre, avant le sien (sous-classement), et on règle son style.
 *   - CurseurCache=1 : après 2 s sans bouger la souris au-dessus du jeu, le curseur disparaît ; il revient dès qu'elle
 *     bouge (toujours là pour les menus).
 *   - SansBordure=1 : jeu en mode fenêtré seulement (FullScreen=OFF dans config.ini) : plus de cadre ni de barre de
 *     titre, fenêtre à la taille de l'écran ; si le jeu ou Windows remet le cadre ou change la taille, on l'en empêche.
 *     En plein écran, rien n'est touché. SansBordureTaille=1280x720 (17/12/2026, demande de Jojo) : fenêtre sans
 *     bordure de cette taille, en haut à gauche de l'écran, au lieu de tout l'écran. */
#define DELAI_CURSEUR_MS  2000
#define WM_CACHER_CURSEUR (WM_APP + 0x52D)
#define STYLE_CADRE       (WS_CAPTION | WS_THICKFRAME | WS_SYSMENU | WS_MINIMIZEBOX | WS_MAXIMIZEBOX | WS_BORDER | \
                           WS_DLGFRAME)
#define STYLE_EX_CADRE    (WS_EX_DLGMODALFRAME | WS_EX_CLIENTEDGE | WS_EX_STATICEDGE | WS_EX_WINDOWEDGE)
static int  g_curseur_cache, g_sans_bordure, g_sb_largeur, g_sb_hauteur;
static HWND g_fenetre_jeu;
static WNDPROC g_proc_jeu;
static volatile LONG g_curseur_masque, g_sans_bordure_actif;
static volatile DWORD g_derniere_souris;

static BOOL CALLBACK chercher_hwnd(HWND w, LPARAM sortie)
{
    DWORD pid;
    GetWindowThreadProcessId(w, &pid);
    if (pid == GetCurrentProcessId() && IsWindowVisible(w) && !GetWindow(w, GW_OWNER)) {
        *(HWND *)sortie = w;
        return FALSE;
    }
    return TRUE;
}

static int rect_ecran(HWND w, RECT *r)
{
    MONITORINFO mi;
    mi.cbSize = sizeof mi;
    if (!GetMonitorInfoA(MonitorFromWindow(w, MONITOR_DEFAULTTONEAREST), &mi)) return 0;
    *r = mi.rcMonitor;
    if (g_sb_largeur > 0 && g_sb_hauteur > 0 && g_sb_largeur <= r->right - r->left &&
        g_sb_hauteur <= r->bottom - r->top) {       /* SansBordureTaille : en haut à gauche de l'écran */
        r->right = r->left + g_sb_largeur;
        r->bottom = r->top + g_sb_hauteur;
    }
    return 1;
}

/* Montre ou cache le curseur par le compteur d'affichage de Windows (ShowCursor), dans le fil de la fenêtre du jeu :
 * 1er essai du 07/12/2026 avec SetCursor(NULL) : le jeu remettait son curseur lui-même. Compteur négatif = caché,
 * même si le jeu rappelle SetCursor. */
static void compteur_curseur(int montrer)
{
    int i;
    if (montrer) { for (i = 0; i < 64 && ShowCursor(TRUE) < 0; i++) {} }
    else         { for (i = 0; i < 64 && ShowCursor(FALSE) >= 0; i++) {} }
}

static LRESULT CALLBACK proc_confort(HWND w, UINT msg, WPARAM wp, LPARAM lp)
{
    if (g_curseur_cache) {
        if (msg == WM_CACHER_CURSEUR) {                  /* envoyés par le fil confort (position de la souris) */
            if (wp) { if (InterlockedExchange(&g_curseur_masque, 0)) compteur_curseur(1); }
            else if (!InterlockedExchange(&g_curseur_masque, 1)) compteur_curseur(0);
            return 0;
        }
        if (msg == WM_SETCURSOR && LOWORD(lp) == HTCLIENT && g_curseur_masque) {
            SetCursor(NULL);
            return TRUE;
        }
    }
    if (g_sans_bordure_actif) {
        if (msg == WM_STYLECHANGING && (int)wp == GWL_STYLE) {
            STYLESTRUCT *s = (STYLESTRUCT *)lp;
            s->styleNew = (s->styleNew & ~STYLE_CADRE) | WS_POPUP;
        } else if (msg == WM_STYLECHANGING && (int)wp == GWL_EXSTYLE) {
            STYLESTRUCT *s = (STYLESTRUCT *)lp;
            s->styleNew &= ~STYLE_EX_CADRE;
        } else if (msg == WM_WINDOWPOSCHANGING && !IsIconic(w)) {
            WINDOWPOS *p = (WINDOWPOS *)lp;
            RECT e;
            if (rect_ecran(w, &e)) {
                if (!(p->flags & SWP_NOMOVE)) { p->x = e.left; p->y = e.top; }
                if (!(p->flags & SWP_NOSIZE)) { p->cx = e.right - e.left; p->cy = e.bottom - e.top; }
            }
        }
    }
    return CallWindowProcA(g_proc_jeu, w, msg, wp, lp);
}

static void appliquer_sans_bordure(HWND w)
{
    LONG style = GetWindowLongA(w, GWL_STYLE);
    RECT e;
    if (!(style & WS_CAPTION)) {
        journal("Fenetre sans bordure : le jeu est en plein ecran (FullScreen=ON), rien n'est change.");
        return;
    }
    if (!rect_ecran(w, &e)) return;
    {
        RECT f, cl;
        if (GetWindowRect(w, &f) && GetClientRect(w, &cl))
            journal("Fenetre du jeu avant sans bordure : %ldx%ld (zone de dessin %ldx%ld).", f.right - f.left,
                    f.bottom - f.top, cl.right, cl.bottom);
    }
    InterlockedExchange(&g_sans_bordure_actif, 1);
    SetWindowLongA(w, GWL_STYLE, (style & ~STYLE_CADRE) | WS_POPUP);
    SetWindowLongA(w, GWL_EXSTYLE, GetWindowLongA(w, GWL_EXSTYLE) & ~STYLE_EX_CADRE);
    SetWindowPos(w, HWND_TOP, e.left, e.top, e.right - e.left, e.bottom - e.top,
                 SWP_FRAMECHANGED | SWP_NOOWNERZORDER | SWP_SHOWWINDOW);
    journal("Fenetre sans bordure : %ldx%ld a la position %ld,%ld.", e.right - e.left, e.bottom - e.top, e.left, e.top);
}

/* Fil des options de confort : il attend la fenêtre du jeu (code déchiffré par la protection Steam), comme
 * surveillance, mais ne dépend pas de la seed. */
static DWORD WINAPI confort(LPVOID inutile)
{
    HWND w = NULL;
    (void)inutile;
    while (!w) {
        Sleep(500);
        EnumWindows(chercher_hwnd, (LPARAM)&w);
    }
    Sleep(3000);                                       /* même délai que surveillance : code bien déchiffré */
    if (g_door_skip) appliquer_door_skip();
    if (!g_curseur_cache && !g_sans_bordure) return 0;

    g_fenetre_jeu = w;
    g_derniere_souris = GetTickCount();
    /* notre traitement des messages passe avant celui du jeu (qui reste appelé ensuite) */
    g_proc_jeu = (WNDPROC)GetWindowLongPtrA(w, GWLP_WNDPROC);
    if (!g_proc_jeu || !SetWindowLongPtrA(w, GWLP_WNDPROC, (LONG_PTR)proc_confort)) {
        journal("Confort : fenetre du jeu introuvable ou non modifiable, curseur et bordure inchanges.");
        return 0;
    }
    if (g_curseur_cache) journal("Curseur cache : il disparait apres %d s sans bouger la souris.", DELAI_CURSEUR_MS / 1000);
    if (g_sans_bordure) appliquer_sans_bordure(w);
    {
        POINT avant = { 0, 0 }, maintenant;
        GetCursorPos(&avant);
        for (;;) {
            Sleep(250);
            if (!IsWindow(w)) return 0;
            if (!g_curseur_cache) continue;
            /* la souris a bougé : le curseur revient (message traité dans le fil de la fenêtre) */
            if (GetCursorPos(&maintenant) && (maintenant.x != avant.x || maintenant.y != avant.y)) {
                avant = maintenant;
                g_derniere_souris = GetTickCount();
                if (g_curseur_masque) PostMessageA(w, WM_CACHER_CURSEUR, 1, 0);
            } else if (!g_curseur_masque && GetForegroundWindow() == w &&
                       GetTickCount() - g_derniere_souris > DELAI_CURSEUR_MS) {
                RECT r;                                   /* seulement si la souris est au-dessus du jeu */
                if (GetWindowRect(w, &r) && PtInRect(&r, maintenant)) PostMessageA(w, WM_CACHER_CURSEUR, 0, 0);
            } else if (g_curseur_masque && GetForegroundWindow() != w) {
                PostMessageA(w, WM_CACHER_CURSEUR, 1, 0); /* alt-tab : le curseur revient pour le bureau */
            }
        }
    }
}

static void demarrer(void)
{
    char ini[MAX_PATH], seed[MAX_PATH], chemin_seed[MAX_PATH], *barre;

    GetModuleFileNameA(NULL, g_dossier, MAX_PATH);
    barre = strrchr(g_dossier, '\\');
    if (barre) barre[1] = 0;
    _snprintf(g_journal, MAX_PATH, "%srandomizer_journal.txt", g_dossier);
    _snprintf(ini, MAX_PATH, "%srandomizer.ini", g_dossier);

    journal("---- Resident Evil HD Remaster Randomizer v0.9.15.4 : demarrage");
    AddVectoredExceptionHandler(0, noter_plantage);  /* en dernier : nos points d'arrêt passent avant */
    {
        /* Les adresses ne valent que pour une version précise de bhd.exe : sur une autre version,
         * on ne pose rien (le jeu tourne normalement, XInput reste transmis). */
        char exe[MAX_PATH];
        WIN32_FILE_ATTRIBUTE_DATA infos;
        GetModuleFileNameA(NULL, exe, MAX_PATH);
        if (!GetFileAttributesExA(exe, GetFileExInfoStandard, &infos) ||
            infos.nFileSizeHigh != 0 || infos.nFileSizeLow != TAILLE_BHD_EXE) {
            journal("Version du jeu non prise en charge (%s, %lu octets au lieu de %lu) : randomizer inactif.",
                    exe, (unsigned long)infos.nFileSizeLow, (unsigned long)TAILLE_BHD_EXE);
            return;
        }
    }
    if (!GetPrivateProfileIntA("Randomizer", "Actif", 1, ini)) {
        journal("Desactive dans randomizer.ini (Actif=0).");
        return;
    }
    /* Options de confort (onglet Qualité de vie) : avant la seed, elles marchent aussi sans elle */
    g_door_skip = GetPrivateProfileIntA("Randomizer", "DoorSkip", 0, ini);
    g_curseur_cache = GetPrivateProfileIntA("Randomizer", "CurseurCache", 0, ini);
    g_sans_bordure = GetPrivateProfileIntA("Randomizer", "SansBordure", 0, ini);
    {
        char taille[32];
        GetPrivateProfileStringA("Randomizer", "SansBordureTaille", "", taille, sizeof taille, ini);
        if (sscanf(taille, "%dx%d", &g_sb_largeur, &g_sb_hauteur) != 2) g_sb_largeur = g_sb_hauteur = 0;
    }
    if (g_door_skip) journal("DoorSkip actif : les animations de portes seront sautees.");
    if (g_door_skip || g_curseur_cache || g_sans_bordure)
        CloseHandle(CreateThread(NULL, 0, confort, NULL, 0, NULL));
    GetPrivateProfileStringA("Randomizer", "Seed", "randomizer_seed.lua", seed, MAX_PATH, ini);
    if (seed[0] && (seed[1] == ':' || seed[0] == '\\'))
        lstrcpynA(chemin_seed, seed, MAX_PATH);
    else
        _snprintf(chemin_seed, MAX_PATH, "%s%s", g_dossier, seed);

    g_diagnostic = GetPrivateProfileIntA("Randomizer", "Diagnostic", 0, ini);
    if (g_diagnostic) {
        _snprintf(g_fichier_diag, MAX_PATH, "%srandomizer_diagnostic.txt", g_dossier);
        journal("Mode diagnostic actif : details dans randomizer_diagnostic.txt (%d releves au plus).", MAX_DIAG);
    }
    g_pieges = g_diagnostic && GetPrivateProfileIntA("Randomizer", "Pieges", 0, ini);
    g_releve = GetPrivateProfileIntA("Randomizer", "Releve", 0, ini);
    g_test_ennemis = GetPrivateProfileIntA("Randomizer", "TestEnnemis", 0, ini);
    g_test_hauteurs = GetPrivateProfileIntA("Randomizer", "TestHauteurs", 0, ini);
    g_malle_dev = GetPrivateProfileIntA("Randomizer", "MalleDev", 0, ini);
    g_reveil_crimson = GetPrivateProfileIntA("Randomizer", "ReveilCrimson", -1, ini);
    /* PasserIntro=1 : option Qualité de vie de l'appli (18/12/2026) ; TestPasserIntro = ancien nom de l'essai */
    g_passer_intro = GetPrivateProfileIntA("Randomizer", "PasserIntro", 0, ini) ||
                     GetPrivateProfileIntA("Randomizer", "TestPasserIntro", 0, ini);
    g_passer_ouverture = GetPrivateProfileIntA("Randomizer", "PasserOuverture", 0, ini);
    if (g_passer_ouverture)
        journal("PasserOuverture actif : logos et video d'ouverture sautes au lancement du jeu.");
    if (g_passer_intro)
        journal("PasserIntro actif : a chaque nouvelle partie, les scenes de l'introduction sont marquees comme vues.");
    if (g_malle_dev)
        journal("MalleDev actif (mode developpeur) : malle a distance partout et tout le temps (touche B, ou L3 + R3).");
    {
        char te[512];
        GetPrivateProfileStringA("Randomizer", "TestEnnemi", "", te, sizeof te, ini);
        if (te[0]) lire_test_ennemis(te);
        GetPrivateProfileStringA("Randomizer", "TestEnnemiSons", "", te, sizeof te, ini);
        if (te[0]) lire_test_sons(te);
        GetPrivateProfileStringA("Randomizer", "TestPorte", "", te, sizeof te, ini);
        if (te[0]) lire_test_portes(te);
    }
    if (g_test_ennemis)
        journal("TestEnnemis actif : passages de portes, unites et evenements de chaque piece notes ici (rien n'est modifie).");
    /* actifs par défaut (11/12/2026 : l'appli n'écrivait jamais MessagesJeu=1, aucun message chez Nefer) ;
     * MessagesJeu=0 pour les couper */
    g_messages_jeu = GetPrivateProfileIntA("Randomizer", "MessagesJeu", 1, ini);
    if (g_messages_jeu) journal("MessagesJeu actif : messages lus dans randomizer_messages.txt.");
    /* Limite d'images par seconde (onglet Qualité de vie) : passe par le même branchement que les messages */
    g_limite_images = GetPrivateProfileIntA("Randomizer", "LimiteImages", 0, ini);
    if (g_limite_images < 20 || g_limite_images > 500) g_limite_images = 0;
    if (g_limite_images) {
        g_messages_jeu = 1;
        messages_limiter_images(g_limite_images);
        journal("LimiteImages actif : %d images par seconde au plus.", g_limite_images);
    }
    g_discord = GetPrivateProfileIntA("Randomizer", "Discord", 1, ini);
    g_discord_seed = GetPrivateProfileIntA("Randomizer", "DiscordSeed", 0, ini);
    g_nom_piece = GetPrivateProfileIntA("Randomizer", "NomPiece", 0, ini);
    if (g_nom_piece) {
        g_messages_jeu = 1;
        journal("NomPiece actif : nom de la piece affiche en haut a droite.");
    }
    /* MenuJeu (onglet Qualité de vie, 27/12/2026) : interface en jeu (tracker, messages, menu de réglages), active par défaut ;
     * MenuJeu=0 : plus rien n'est affiché. */
    g_interface = GetPrivateProfileIntA("Randomizer", "MenuJeu", 1, ini) != 0;
    g_touche_tracker = GetPrivateProfileIntA("Randomizer", "ToucheTracker", 0x54, ini);      /* avant le choix fait dans le menu */
    interface_demarrer(g_dossier, g_nom_piece);
    if (g_interface) g_messages_jeu = 1;
    else {
        g_reglages[R_MESSAGES] = g_reglages[R_TRACKER] = 0;
        if (!g_limite_images && !g_nom_piece) g_messages_jeu = 0;
        journal("Interface en jeu coupee (MenuJeu=0).");
    }
    g_test_malle = GetPrivateProfileIntA("Randomizer", "TestMalle", 0, ini);
    if (g_test_malle) journal("TestMalle : la structure de partie sera copiee au debut de la partie.");
    g_test_marque = GetPrivateProfileIntA("Randomizer", "TestMarque", 0, ini);
    if (g_test_marque) journal("TestMarque : marque RNDZ + compteur en [partie+0x5000] (recherche sauvegardes).");
    {   /* TestMalleDonner=id,quantité (recherche : mettre un objet dans la malle) */
        char texte[64];
        DWORD v[3];
        GetPrivateProfileStringA("Randomizer", "TestMalleDonner", "", texte, sizeof texte, ini);
        if (lire_nombres(texte, v, 3) == 2 && v[0] > 0 && v[0] < 0x85) {
            g_test_malle_id = v[0];
            g_test_malle_qte = v[1];
            journal("TestMalleDonner : l'objet id %lu x%lu sera mis dans la malle au debut de la partie.",
                    (unsigned long)v[0], (unsigned long)v[1]);
        }
    }
    {   /* TestDonner=id,quantité (recherche : donner un objet dans l'inventaire) */
        char texte[64];
        DWORD v[3];
        GetPrivateProfileStringA("Randomizer", "TestDonner", "", texte, sizeof texte, ini);
        if (lire_nombres(texte, v, 3) == 2 && v[0] > 0 && v[0] < 0x85) {
            g_test_donner_id = v[0];
            g_test_donner_qte = v[1];
            journal("TestDonner : l'objet id %lu x%lu sera donne 4 s apres l'arrivee dans une piece.",
                    (unsigned long)v[0], (unsigned long)v[1]);
        }
    }
    if (g_releve)
        journal("Mode releve actif : les objets de chaque nouvelle piece sont notes ici (lignes Releve auto).");

    if (!charger_seed(chemin_seed)) {
        g_discord = 0;                                  /* pas de randomizer : rien à montrer */
        journal("Seed introuvable : %s. Le jeu tourne sans randomizer%s.", chemin_seed,
                g_diagnostic || g_releve ? " (releve ou diagnostic seul)" : "");
        if (!g_diagnostic && !g_releve && !g_test_ennemis && !g_nb_test_ennemi && !g_nb_sons && !g_malle_dev && !g_nb_test_porte && !g_passer_intro && !g_passer_ouverture && !g_limite_images && !g_nom_piece) return;
    } else {
        journal("Seed %ld chargee : %d emplacements, %d objet(s) examine(s), %d case(s) de malle, armes aleatoires : %s. "
                "Fichier : %s", g_graine, g_nb, g_nb_examens, g_nb_malle,
                g_armes == 1 ? "OUI" : g_armes == 0 ? "non" : "inconnu", chemin_seed);
        if (g_difficulte >= 0)
            journal("Seed faite pour la difficulte %s (%ld) : elle ne s'applique que dans cette difficulte.",
                    g_noms_difficulte[g_difficulte], g_difficulte);
        if (g_nb_ennemis_seed) verifier_ennemis_seed();
        if (g_nb_portes_seed) journal("Seed : %d porte(s) melangee(s).", g_nb_portes_seed);
        if (g_malle_partout) journal("Seed : malle a distance des le debut, jusqu'a la premiere vraie malle.");
        if (g_commencer.dest) journal("Seed : depart dans la piece %lX.", (unsigned long)g_commencer.dest);
        if (g_seed_passer_intro)
            journal("Seed : introduction passee (portes aleatoires) dans les parties de la seed.");
    }
    if (g_reveil_crimson < 0) g_reveil_crimson = g_nb_ennemis_seed ? g_seed_reveil : 0;   /* ReveilCrimson absent */
    if (g_nb == 0 && g_nb_examens == 0 && g_nb_malle == 0 && g_nb_inv == 0 && g_depart_id == 0 &&
        !g_diagnostic && !g_releve && !g_test_ennemis && !g_nb_test_ennemi && !g_nb_sons && !g_malle_dev && !g_nb_test_porte && !g_passer_intro && !g_passer_ouverture && !g_limite_images && !g_nom_piece) return;
    /* Objets examinés : relevé (pour connaître leurs ids), diagnostic, ou seed qui en remplace. Examens=0 dans
     * randomizer.ini désactive ce point d'arrêt. */
    g_examens_voulus = GetPrivateProfileIntA("Randomizer", "Examens", 1, ini)
                       && (g_releve || g_diagnostic || g_nb_examens > 0);

    /* Objets visibles : option choisie à la génération (dans la seed) ; Visible=0/1 dans randomizer.ini
     * la remplace. Le mode relevé doit voir les objets d'origine : il la désactive. */
    g_visible = GetPrivateProfileIntA("Randomizer", "Visible", -1, ini);
    if (g_visible < 0) g_visible = g_visible_seed;
    if (g_visible && g_releve) {
        g_visible = 0;
        journal("Objets visibles desactives pendant le mode releve (les objets d'origine doivent etre notes).");
    }
    if (g_visible && g_nb == 0) g_visible = 0;
    if (g_visible) {                              /* prioritaire sur les pièges du diagnostic (même DR1) */
        g_pieges = 0;
        g_veille[0] = ADR_SPAWN;                  /* DR1 : exécution */
        g_veille_cond[0] = 0;
        g_veille[1] = ADR_SPAWN2;                 /* DR2 : exécution (objets spéciaux) */
        g_veille_cond[1] = 0;
        g_veille[2] = ADR_DECOR;                  /* DR3 : exécution (modèles décoratifs) */
        g_veille_cond[2] = 0;
        journal("Objets visibles : les objets poses sont remplaces avant la creation de leur modele.");
    }
    g_test_placard = GetPrivateProfileIntA("Randomizer", "TestPlacard", 0, ini);
    g_test_placard_ofs = GetPrivateProfileIntA("Randomizer", "TestPlacardOfs", 0x5124, ini);
    g_touche_malle = GetPrivateProfileIntA("Randomizer", "ToucheMalle", 0x42, ini);
    g_pile_malle = GetPrivateProfileIntA("Randomizer", "PileMalle", 255, ini);
    g_test_piles = GetPrivateProfileIntA("Randomizer", "TestPiles", 0, ini);
    g_test_vie = GetPrivateProfileIntA("Randomizer", "TestVie", 0, ini);
    if (g_pile_malle > 999) g_pile_malle = 999;   /* l'affichage du jeu a 3 chiffres */
    g_test_evt_ap = GetPrivateProfileIntA("Randomizer", "TestEvtAP", 0, ini);
    g_test_arsenal = GetPrivateProfileIntA("Randomizer", "TestArsenal", 0, ini);
    g_test_ramassage = GetPrivateProfileIntA("Randomizer", "TestRamassage", 0, ini);
    g_test_placement = GetPrivateProfileIntA("Randomizer", "TestPlacement", 0, ini);
    g_boutons_malle = GetPrivateProfileIntA("Randomizer", "BoutonsMalle", 0xC0, ini);
    if (g_test_placard) {                         /* DR3 pris : les modèles décoratifs ne sont plus remplacés */
        g_pieges = 0;
        g_veille[2] = 0;
        journal("TestPlacard actif : chaque nouvel endroit qui lit l'indicateur de fin de jeu ([partie]+0x5124) "
                "est note ici (modeles decoratifs non remplaces pendant ce test).");
    }
    if (g_pieges) {
        g_veille[0] = ADR_AEV;                    /* DR1 : exécution */
        g_veille_cond[0] = 0;
        journal("Pieges actifs : creation des objets de piece (bhd.exe+8026B) puis ecriture de leur id.");
    }

    g_logo_tourne = GetPrivateProfileIntA("Randomizer", "LogoTourne", 1, ini);
    g_logo_axe = GetPrivateProfileIntA("Randomizer", "LogoTourneAxe", 1, ini);
    if (g_logo_axe < 0 || g_logo_axe > 2) g_logo_axe = 1;
    g_logo_vitesse = GetPrivateProfileIntA("Randomizer", "LogoTourneVitesse", 90, ini);
    if (g_ap && g_visible && g_logo_tourne) {
        journal("Logo Archipelago qui tourne : axe %c, %d degres par seconde.", "xyz"[g_logo_axe], g_logo_vitesse);
        CloseHandle(CreateThread(NULL, 0, tourner_logos, NULL, 0, NULL));
    }
    CloseHandle(CreateThread(NULL, 0, surveillance, NULL, 0, NULL));
}

/* -------------------------------------- transmission vers le vrai XInput */

static HMODULE g_xinput;

static FARPROC vraie(const char *nom)
{
    if (!g_xinput) {
        char chemin[MAX_PATH];
        UINT n = GetSystemDirectoryA(chemin, MAX_PATH);   /* SysWOW64 pour un jeu 32 bits */
        lstrcpynA(chemin + n, "\\xinput1_4.dll", MAX_PATH - n);
        g_xinput = LoadLibraryA(chemin);
        if (!g_xinput) return NULL;
    }
    return GetProcAddress(g_xinput, nom);
}

#define TRANSMETTRE(nom_export, cle, type_ret, defaut, params, args)          \
    typedef type_ret (WINAPI *T_##nom_export) params;                        \
    type_ret WINAPI nom_export params                  \
    {                                                                        \
        static T_##nom_export f;                                             \
        if (!f) f = (T_##nom_export)vraie(cle);                              \
        return f ? f args : defaut;                                          \
    }

typedef DWORD (WINAPI *T_XInputGetState)(DWORD, void *);
DWORD WINAPI XInputGetState(DWORD a, void *b)
{
    static T_XInputGetState f;
    DWORD r;
    if (!f) f = (T_XInputGetState)vraie("XInputGetState");
    r = f ? f(a, b) : ERROR_DEVICE_NOT_CONNECTED;
    if (g_interface && r == ERROR_SUCCESS && b) {        /* menu de réglages ouvert : le jeu voit une manette au repos */
        BYTE *m = (BYTE *)b + 4;                         /* boutons, 2 gâchettes, 4 axes */
        if (interface_manette(a, *(WORD *)m, *(SHORT *)(m + 4), *(SHORT *)(m + 6), m[2] > 30 || m[3] > 30)) memset(m, 0, 12);
        else *(WORD *)m = interface_boutons(a, *(WORD *)m);
    }
    if (a == 0 && (g_ap || g_malle_dev || g_malle_partout)) malle_touche(r == ERROR_SUCCESS && b ? *(WORD *)((BYTE *)b + 4) : 0, 1);
    return r;
}
TRANSMETTRE(XInputSetState,              "XInputSetState",              DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, void *b), (a, b))
TRANSMETTRE(XInputGetCapabilities,       "XInputGetCapabilities",       DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, DWORD b, void *c), (a, b, c))
TRANSMETTRE(XInputGetBatteryInformation, "XInputGetBatteryInformation", DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, BYTE b, void *c), (a, b, c))
TRANSMETTRE(XInputGetKeystroke,          "XInputGetKeystroke",          DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, DWORD b, void *c), (a, b, c))
TRANSMETTRE(XInputGetAudioDeviceIds,     "XInputGetAudioDeviceIds",     DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, void *b, void *c, void *d, void *e), (a, b, c, d, e))
/* fonctions non documentées, exportées seulement par numéro */
TRANSMETTRE(XInputGetStateEx,            (const char *)100,             DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, void *b), (a, b))
TRANSMETTRE(XInputWaitForGuideButton,    (const char *)101,             DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, DWORD b, void *c), (a, b, c))
TRANSMETTRE(XInputCancelGuideButtonWait, (const char *)102,             DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a), (a))
TRANSMETTRE(XInputPowerOffController,    (const char *)103,             DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a), (a))
TRANSMETTRE(XInputGetBaseBusInformation, (const char *)104,             DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, void *b), (a, b))
TRANSMETTRE(XInputGetCapabilitiesEx,     (const char *)108,             DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, DWORD b, DWORD c, void *d), (a, b, c, d))

typedef void (WINAPI *T_XInputEnable)(BOOL);
void WINAPI XInputEnable(BOOL actif)
{
    static T_XInputEnable f;
    if (!f) f = (T_XInputEnable)vraie("XInputEnable");
    if (f) f(actif);
}

/* ------------------------------------------------------------------ DllMain */

BOOL WINAPI DllMain(HINSTANCE inst, DWORD raison, LPVOID reserve)
{
    (void)reserve;
    if (raison == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(inst);
        g_inst = inst;
        InitializeCriticalSection(&g_verrou_journal);
        demarrer();
    }
    return TRUE;
}
