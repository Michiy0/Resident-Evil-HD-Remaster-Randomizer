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

#define TAILLE_BHD_EXE  9640360u             /* seule version prise en charge */
#define BASE_JEU        0x400000u            /* bhd.exe n'utilise pas l'ASLR */
#define ADR_LECTURE     (BASE_JEU + 0x1512EDu)
#ifndef ADR_PTR_PARTIE
#define ADR_PTR_PARTIE  (BASE_JEU + 0x8F2F28u)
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
typedef struct { DWORD piece, ancien, nouveau; BYTE ok; } Decor;
static Decor g_decors[MAX_DECORS];
static int   g_nb_decors;

/* Objets « examinés » (donnés sans objet posé dans la pièce : joyaux des têtes de trophées, document sur le corps
 * de Wesker…) : dans la pièce « examen », l'objet d'id « ancien » devient id / qte
 * (lignes « examen = …, ancien = …, id = …, qte = … » de la seed, v0.9.3+). */
#define MAX_EXAMENS 256
typedef struct { DWORD piece, ancien, id, qte; } Examen;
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
/* « ufp = 1 » : seed pour une partie « Une fois de plus » (v0.9.7.3), voir ADR_NP_ARMES */
static int     g_ufp;
/* Secours du chien du balcon (v0.9.8.4, ligne « secours = 0x40C, id, qte ») : une fois la Plante 42 tuée, le chien
 * (appelé avec le sifflet) ne vient plus. Si on ramasse l'objet de la salle de la Plante 42 sans avoir eu celui du
 * chien, il est mis dans la malle (par la boucle de surveillance, pas pendant le ramassage). Version simple : le
 * chien ramassé n'est retenu que jusqu'à la fermeture du jeu (un double est possible après une relance). */
#define PIECE_CHIEN 0x203
static DWORD   g_secours_piece, g_secours_id, g_secours_qte;
static volatile LONG g_chien_pris, g_secours_a_donner, g_secours_donne;

#define MAX_MALLE 32
typedef struct { DWORD caseno, ancien, id, qte; } CaseMalle;
static CaseMalle g_malle[MAX_MALLE];
static int       g_nb_malle;

#define MAX_DECALAGES 64
typedef struct { DWORD piece, ancien; float y; } Decalage;
static Decalage g_decalages[MAX_DECALAGES];
static int      g_nb_decalages;
static float    g_positions[MAX_DECALAGES][4];   /* copies de position remontées, données à la fonction de placement */

static char  g_dossier[MAX_PATH];        /* dossier du jeu, avec la barre oblique finale */
static char  g_journal[MAX_PATH];
static CRITICAL_SECTION g_verrou_journal;

static volatile LONG g_actif;            /* 1 : point d'arrêt armé */
static volatile LONG g_coupe;            /* 1 : garde-fou déclenché, on désarme tout */
static DWORD g_fenetre_debut, g_fenetre_compte, g_messages;

/* Messages affichés par-dessus l'image du jeu (messages_jeu.c, Archipelago, 07/12/2026). */
typedef void (*FonctionJournal)(const char *fmt, ...);
int  messages_demarrer(const char *dossier, FonctionJournal noter);
void messages_ajouter(const char *utf8);
void messages_lire_fichier(void);
void messages_bilan(LONG *present, LONG *present_chaine, LONG *fin_scene);
static int g_messages_jeu;               /* MessagesJeu=1 dans randomizer.ini */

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
        } else if (strstr(ligne, "ufp =")) {
            DWORD v[2];
            if (lire_nombres(ligne, v, 2) == 1) g_ufp = v[0] != 0;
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
            if (lire_nombres(ligne, v, 5) == 4 && g_nb_examens < MAX_EXAMENS) {
                g_examens[g_nb_examens].piece = v[0];
                g_examens[g_nb_examens].ancien = v[1];
                g_examens[g_nb_examens].id = v[2];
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

static void traiter_objet(DWORD structure)
{
    DWORD piece, valeurs[8], maintenant = GetTickCount();
    int i;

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
    if (g_secours_id && piece == g_secours_piece && !g_chien_pris && !g_secours_donne)
        InterlockedExchange(&g_secours_a_donner, 1);

    for (i = 0; i < g_nb; i++) {
        const Emplacement *e = &g_seed[i];
        if (correspond(e, piece, valeurs, *(DWORD *)(structure + 0x30) >> 16)) {
            if (e->ancien && lisible((void *)(structure + 0x34), 4, 0)) {
                /* objet d'origine, ou déjà remplacé à son apparition (id de la seed ou du modèle emprunté) ; un objet
                 * posé là par le joueur (fausse clé…) n'est pas touché */
                DWORD actuel = *(DWORD *)(structure + 0x34) >> 16;
                if (actuel != e->ancien && actuel != e->id && actuel != g_id_modele[i]) return;
            }
            if (e->obj && e->piece == PIECE_CHIEN) InterlockedExchange(&g_chien_pris, 1);
            if (lisible((void *)(structure + 0x34), 4, 1)) {
                *(volatile DWORD *)(structure + 0x34) = (e->id << 16) | (e->qte & 0xFFFF);
                if (g_messages < 500) {
                    g_messages++;
                    journal("Piece %X : objet remplace par id %lu (quantite %lu)",
                            piece, (unsigned long)e->id, (unsigned long)e->qte);
                }
            }
            return;
        }
    }

    {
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

static const Emplacement *chercher_emplacement(DWORD piece, const DWORD *valeurs, DWORD obj)
{
    int i;
    for (i = 0; i < g_nb; i++)
        if (correspond(&g_seed[i], piece, valeurs, obj))
            return &g_seed[i];
    return NULL;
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
static ModelePerso g_modeles_perso[3] = {
    { 19, 0x853258u, "model\\item\\i019\\i019p", "model\\item\\i001\\i001p", "i001p", 2.0f, 0 },  /* couteau : origine à la poignée, remonté */
    { 20, 0x853324u, "model\\item\\i020\\i020p", "model\\item\\i005\\i005p", "i005p", 0.0f, 0 },  /* Samurai Edge */
    {  7, 0x852B44u, "model\\item\\i007\\i007p", "model\\item\\i014\\i014p", "i014p", 0.0f, 0 },  /* lance-roquettes */
};

static int modele_perso(DWORD id)            /* index dans g_modeles_perso, ou -1 */
{
    int k = (id == 1 || id == 2 || id == 66) ? 0 : id == 5 ? 1 : id == 14 ? 2 : -1;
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
    for (k = 0; k < 3; k++) {
        ModelePerso *m = &g_modeles_perso[k];
        char chemin[MAX_PATH];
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
static void basculer_modeles_perso(int voulu)
{
    static volatile LONG etat = 0;            /* 0 : chemins d'origine (au lancement) */
    int k;
    if (InterlockedExchange(&etat, voulu) == voulu) return;
    for (k = 0; k < 3; k++) {
        ModelePerso *m = &g_modeles_perso[k];
        char *s = (char *)(BASE_JEU + m->rva);
        const char *texte = voulu ? m->nouveau : m->ancien;
        DWORD ancienne, inutile;
        if (!m->actif || !lisible(s, 24, 0) || lstrcmpA(s, texte) == 0) continue;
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
        if (!modele_existe(g_examens[j].id, g_noms_examens[j], sizeof g_noms_examens[j])) { (*sans_modele)++; continue; }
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

static void ajouter_modeles(void)
{
    int i, j, k, charge, pieces = 0, ajouts = 0, sans_modele = 0, n;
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
        nom_modele(g_decors[i].nouveau, nom, sizeof nom, "p");
        _snprintf(chemin, MAX_PATH, "%snativePC\\arc\\model\\item\\%s.arc", g_dossier, nom);
        charge = 0;
        for (j = 0; j < g_nb && !charge; j++)           /* et être chargé dans la pièce (objet de la seed) */
            if (g_seed[j].piece == g_decors[i].piece && g_seed[j].id == g_decors[i].nouveau && g_modele_ok[j]) charge = 1;
        for (k = 0; k < g_nb_examens && !charge; k++)   /* ou objet examiné de la pièce (aquarium, 27/11/2026) */
            if (g_examens[k].piece == g_decors[i].piece && g_examens[k].id == g_decors[i].nouveau) charge = 1;
        g_decors[i].ok = charge && GetFileAttributesA(chemin) != INVALID_FILE_ATTRIBUTES;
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
            *(DWORD *)(esp + 4) = g_decors[i].nouveau;
            if (g_messages < 500) {
                g_messages++;
                journal("Piece %X : modele decoratif remplace : id %lu -> id %lu", piece,
                        (unsigned long)id, (unsigned long)g_decors[i].nouveau);
            }
            return;
        }
}

/* Appelée à l'entrée de SpawnItem (ESP = adresse de retour). */
static void remplacer_au_placement(CONTEXT *c)
{
    DWORD esp = c->Esp, scene, liste, nb, tableau, evt, piece, valeurs[8], ancien_id, ancienne_qte, idx;
    const Emplacement *e;

    if (!lisible((void *)esp, 0x20, 1) || !lisible((void *)ADR_SCENE, 4, 0)) return;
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
    e = chercher_emplacement(piece, valeurs, *(DWORD *)(evt + 0x30) >> 16);
    if (!e) {
        /* objet mobile (27/11/2026) : le collier lâché par le chien est créé par SpawnItem avec un événement encore
         * vide (identifiant d'objet 0, zone pas encore écrite) : on le reconnaît par la pièce et l'id d'origine */
        DWORD id_spawn = *(DWORD *)(esp + 0x04);
        int k;
        for (k = 0; k < g_nb; k++)
            if (g_seed[k].obj && g_seed[k].piece == piece && g_seed[k].ancien == id_spawn) { e = &g_seed[k]; break; }
        if (!e) {
            /* objet qui apparaît pendant une scène (28/11/2026 : insecticide sur le cadavre de la galerie 408, tué
             * par les abeilles) : même repli, si un seul emplacement de la pièce a cet objet d'origine */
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
    *(DWORD *)(esp + 0x04) = g_id_modele[e - g_seed] ? g_id_modele[e - g_seed] : e->id;
    *(DWORD *)(esp + 0x10) = e->qte;
    {   /* +8 = pointeur vers la position (x, y, z) : objet remonté si la seed le demande */
        int k;
        DWORD pos = *(DWORD *)(esp + 0x08);
        for (k = 0; k < g_nb_decalages; k++) {
            if (g_decalages[k].piece != piece || g_decalages[k].ancien != ancien_id) continue;
            if (!lisible((void *)pos, 12, 0)) break;
            memcpy(g_positions[k], (void *)pos, 12);
            journal("Piece %X : position d'origine %.1f %.1f %.1f, objet remonte de %.0f", piece,
                    (double)g_positions[k][0], (double)g_positions[k][1], (double)g_positions[k][2],
                    (double)g_decalages[k].y);
            g_positions[k][1] += g_decalages[k].y;
            *(DWORD *)(esp + 0x08) = (DWORD)g_positions[k];
            break;
        }
        /* modèle fait maison dont l'origine n'est pas sous l'objet (couteau : à la poignée) : un peu plus haut */
        if (k == g_nb_decalages && modele_perso(e->id) >= 0 && g_modeles_perso[modele_perso(e->id)].y != 0.0f &&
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
static DWORD g_adr_fini;                       /* [partie]+0x5124 une fois la partie connue */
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

static void mettre_a_jour_evenements(void)
{
    static DWORD evts[512];
    DWORD piece, valeurs[8], voulu;
    int n, k, i;
    if (!piece_actuelle(&piece) || piece == 0) return;
    for (i = 0; i < g_nb && g_seed[i].piece != piece; i++) {}
    if (i == g_nb) return;                              /* aucun emplacement de la seed dans cette pièce */
    n = evenements_piece(evts);
    for (k = 0; k < n; k++) {
        DWORD o = evts[k];
        if (!lisible((void *)(o + 0x10), 0x28, 1)) continue;
        if ((*(DWORD *)(o + 0x30) & 0xFF) != 4) continue;           /* objet à ramasser seulement */
        memcpy(valeurs, (void *)(o + 0x10), sizeof valeurs);
        for (i = 0; i < g_nb; i++) {
            const Emplacement *e = &g_seed[i];
            if (!g_modele_ok[i] || !correspond(e, piece, valeurs, *(DWORD *)(o + 0x30) >> 16)) continue;
            voulu = (e->id << 16) | (e->qte & 0xFFFF);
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

/* TestMalle=1 (recherche de la malle, 21/11/2026) : au début d'une partie, copie la structure de partie
 * ([bhd.exe+8F2F28], 0xE6000 octets, lecture seule) dans randomizer_partie.bin, pour y chercher hors du jeu le contenu
 * connu de la malle de départ. Fichier personnel, jamais publié. */
static int g_test_malle, g_malle_faite;

static void copier_partie(void)
{
    static BYTE tampon[4096];
    char chemin[MAX_PATH];
    DWORD partie, a, ecrit, illisibles = 0, taille = 0xE6000;
    HANDLE f;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    _snprintf(chemin, MAX_PATH, "%srandomizer_partie.bin", g_dossier);
    f = CreateFileA(chemin, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) return;
    for (a = 0; a < taille; a += sizeof tampon) {
        if (!copier(partie + a, tampon, sizeof tampon)) { memset(tampon, 0, sizeof tampon); illisibles++; }
        WriteFile(f, tampon, sizeof tampon, &ecrit, NULL);
    }
    CloseHandle(f);
    journal("TestMalle : structure de partie (adresse %08lX) copiee dans randomizer_partie.bin (%lu page(s) illisible(s)).",
            (unsigned long)partie, (unsigned long)illisibles);
}

/* Malle (trouvée le 21/11/2026) : partie + 0x88, 256 cases de 8 octets (id, quantité) ; la fonction de nouvelle
 * partie (bhd.exe+EEB00 environ) y écrit le contenu de départ en prenant le verrou de la partie (+0x04) quand
 * [partie+0x1C] ou [bhd.exe+95978C] est vrai, comme bhd.exe+EF2D0 pour l'inventaire.
 * TestMalleDonner=id,quantité : met l'objet dans la première case vide de la malle (recherche). */
#define NB_CASES_MALLE 256
static DWORD g_test_malle_id, g_test_malle_qte;
static int   g_test_malle_donne;

static int donner_malle(DWORD id, DWORD qte)
{
    DWORD partie, i;
    int verrou;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return -1;
    if (!lisible((void *)(partie + 0x88), NB_CASES_MALLE * 8, 1) || !lisible((void *)partie, 0x20, 0)) return -1;
    verrou = *(BYTE *)(partie + 0x1C) || (lisible((void *)(BASE_JEU + 0x95978Cu), 1, 0) && *(BYTE *)(BASE_JEU + 0x95978Cu));
    if (verrou) EnterCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    for (i = 0; i < NB_CASES_MALLE; i++) {
        DWORD *c = (DWORD *)(partie + 0x88 + i * 8);
        if (c[0] == 0) {
            c[1] = qte;
            c[0] = id;
            break;
        }
    }
    if (verrou) LeaveCriticalSection((CRITICAL_SECTION *)(partie + 0x04));
    if (i < NB_CASES_MALLE)
        journal("Objet mis dans la malle : id %lu x%lu (case %lu sur %d)", (unsigned long)id, (unsigned long)qte,
                (unsigned long)i + 1, NB_CASES_MALLE);
    else
        journal("Objet NON mis dans la malle (pleine) : id %lu x%lu", (unsigned long)id, (unsigned long)qte);
    return i < NB_CASES_MALLE ? (int)i : -1;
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
    int k, verrou, d, decalage = -1;
    if (g_nb_malle == 0) return;
    if (!lisible((void *)ADR_PTR_PARTIE, 4, 0) || !(partie = *(DWORD *)ADR_PTR_PARTIE)) return;
    if (!lisible((void *)(partie + 0x88), NB_CASES_MALLE * 8, 1) || !lisible((void *)partie, 0x20, 0)) return;
    for (d = 0; d <= 3 && decalage < 0; d++)
        if (malle_correspond(partie, d, &haut)) decalage = d;
    if (decalage < 0) {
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

static void test_donner(void)
{
    /* L'écran-titre affiche une pièce (106) en arrière-plan : on attend un CHANGEMENT de pièce (début de partie ou
     * chargement), sinon l'objet est donné à l'écran-titre puis effacé par la nouvelle partie (test du 21/11/2026). */
    static DWORD piece_vue = 0xFFFFFFFF, premiere = 0xFFFFFFFF, depuis;
    static int deja;
    DWORD piece;
    if ((g_test_donne || !g_test_donner_id) && ((g_malle_faite && g_test_malle != 2) || !g_test_malle) &&
        (g_test_malle_donne || !g_test_malle_id)) return;
    if (!piece_actuelle(&piece) || piece == 0) return;
    if (premiere == 0xFFFFFFFF) premiere = piece;
    if (piece == premiere && piece_vue == 0xFFFFFFFF) return;
    if (piece != piece_vue) { piece_vue = piece; depuis = GetTickCount(); deja = 0; return; }
    if (GetTickCount() - depuis < 4000 || deja) return;  /* pièce stable depuis 4 s : le joueur a la main */
    deja = 1;                                            /* une fois par arrivée dans une pièce */
    /* TestMalle=1 : une copie au début ; TestMalle=2 : à chaque arrivée dans une pièce (relevés en cours de partie) */
    if (g_test_malle && (!g_malle_faite || g_test_malle == 2)) { g_malle_faite = 1; copier_partie(); }
    /* (inventaire et malle de départ : vérifiés en continu dans la boucle de surveillance) */
    if (g_test_donner_id && !g_test_donne) { g_test_donne = 1; donner_objet(g_test_donner_id, g_test_donner_qte); }
    if (g_test_malle_id && !g_test_malle_donne) { g_test_malle_donne = 1; donner_malle(g_test_malle_id, g_test_malle_qte); }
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
        if (poser) journal("Code inattendu en %s, rien n'est pose.", nom);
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
#define ADR_PLACARD     (BASE_JEU + 0xA48FBu)
static const BYTE g_placard_attendu[6] = { 0x8B, 0x89, 0x24, 0x51, 0x00, 0x00 };
static volatile LONG g_placard_pose;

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

static int poser_examen(int poser)
{
    int ok = poser_int3(ADR_EXAMEN, g_examen_attendu, sizeof g_examen_attendu, &g_examen_pose, poser,
                        "bhd.exe+151284");
    /* l'aperçu ne sert qu'aux remplacements : inutile en simple relevé */
    if (!poser || (ok && g_nb_examens > 0))
        poser_int3(ADR_APERCU, g_apercu_attendu, sizeof g_apercu_attendu, &g_apercu_pose, poser, "bhd.exe+148ECC");
    return ok;
}

static const Examen *chercher_examen(DWORD piece, DWORD id)
{
    int i;
    for (i = 0; i < g_nb_examens; i++)
        if (g_examens[i].piece == piece && g_examens[i].ancien == id) return &g_examens[i];
    return NULL;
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
    g_tot_id = e->id;
    *(volatile DWORD *)(esi + 0x624C) = e->id;
    *(volatile DWORD *)(esi + 0x6254) = e->qte;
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
        *(volatile DWORD *)(esi + 0x624C) = e->id;
        *(volatile DWORD *)(esi + 0x6254) = e->qte;
        journal("Objet examine\tpiece=%X\tid=%lu\tqte=%lu\tremplace par id %lu (quantite %lu, sans apercu)",
                piece, (unsigned long)id, (unsigned long)qte, (unsigned long)e->id, (unsigned long)e->qte);
        return;
    }
    if (g_messages < 500) {
        g_messages++;
        journal("Objet examine\tpiece=%X\tid=%lu\tqte=%lu", piece, (unsigned long)id, (unsigned long)qte);
    }
}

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
        c->Eax = *(DWORD *)(esi + 0x6864);     /* l'instruction remplacée : mov eax,[esi+0x6864] */
        c->Eip = ADR_APERCU + 6;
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
        basculer_modeles_perso(!g_coupe && bonne_difficulte());    /* avant la création : bon modèle de la classe */
        if (!g_coupe && bonne_difficulte()) remplacer_au_placement(c);
        c->EFlags |= 0x10000;
        return EXCEPTION_CONTINUE_EXECUTION;
    }
    if (c->Eip == ADR_AEV && g_veille[0] == ADR_AEV) {   /* création d'un objet de la pièce (diagnostic) */
        c->Dr6 = 0;
        nouvel_objet_aev(c);
        c->EFlags |= 0x10000;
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

static void parcourir_threads(int armer)
{
    DWORD moi = GetCurrentThreadId(), pid = GetCurrentProcessId();
    THREADENTRY32 te;
    HANDLE s = CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
    if (s == INVALID_HANDLE_VALUE) return;
    te.dwSize = sizeof te;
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

static DWORD WINAPI surveillance(LPVOID inutile)
{
    int fenetre = 0;
    unsigned tour;
    (void)inutile;

    /* On attend que le jeu soit vraiment lancé (fenêtre visible) : avant, la protection Steam
     * déchiffre encore le code et n'aime pas forcément les registres de débogage. */
    while (!fenetre) {
        Sleep(500);
        EnumWindows(chercher_fenetre, (LPARAM)&fenetre);
    }
    Sleep(3000);

    if (g_diagnostic) vider_image();
    if (g_visible) preparer_modeles_perso();          /* avant les listes de modèles des pièces */
    preparer_eclats();                                 /* avant les listes : les noms iNNNp restent ceux du jeu */
    if (g_visible || g_nb_examens) ajouter_modeles();   /* écran titre : aucune pièce n'est encore chargée */
    ajouter_eclats_pieces();
    if (g_perso == 1) {                                /* seed Jill : pistolet de départ remplacé -> mains nues */
        int k, pistolet = 0;
        for (k = 0; k < g_nb_inv; k++) if (g_inv[k].caseno == 0 && g_inv[k].ancien == 3 && g_inv[k].id != 3) pistolet = 1;
        if (pistolet)
            journal("Mains nues de Jill : animations du couteau (wep11) ajoutees a %d piece(s).",
                    ajouter_arc_partout("wep11"));
    }
    /* Pas de message d'accueil : c'est le client Archipelago qui annoncera la connexion (07/12/2026). */
    if (g_messages_jeu) messages_demarrer(g_dossier, journal);
    AddVectoredExceptionHandler(1, gestionnaire);
    InterlockedExchange(&g_actif, 1);
    journal("Point d'arret pose en bhd.exe+1512ED.");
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
    if (g_examens_voulus && poser_examen(1))
        journal("Objets examines : point d'arret pose en bhd.exe+151284 (%d remplacement(s) prevu(s)).", g_nb_examens);

    for (tour = 0;; tour++) {
        if (g_coupe) {
            if (g_examen_pose) poser_examen(0);
            if (g_placard_pose)
                poser_int3(ADR_PLACARD, g_placard_attendu, sizeof g_placard_attendu, &g_placard_pose, 0, "");
            if (g_np_armes_pose)
                poser_int3(ADR_NP_ARMES, g_np_armes_attendu, sizeof g_np_armes_attendu, &g_np_armes_pose, 0, "");
            if (g_np_armes_jill_pose)
                poser_int3(ADR_NP_ARMES_JILL, g_np_armes_jill_attendu, sizeof g_np_armes_jill_attendu,
                           &g_np_armes_jill_pose, 0, "");
            parcourir_threads(0);
            journal("Points d'arret retires de tous les threads.");
            return 0;
        }
        if (InterlockedExchange(&g_veille_changee, 0)) parcourir_threads(2);   /* pièges déplacés */
        else if (tour % 4 == 0) parcourir_threads(1);   /* arme les threads créés depuis le dernier passage */
        if (g_diagnostic || g_releve) diagnostic_periodique();
        /* Inventaire et malle de départ : vérifiés à chaque tour (4 fois par seconde), pour modifier la nouvelle partie
         * pendant son chargement, AVANT l'apparition du joueur (test du 21/11/2026 : après 4 s, Chris tenait déjà le
         * couteau). Les deux ne s'appliquent qu'au contenu exact de départ : jamais deux fois. */
        noter_difficulte();
        if (g_test_placard && !g_adr_fini && lisible((void *)ADR_PTR_PARTIE, 4, 0) && *(DWORD *)ADR_PTR_PARTIE) {
            g_adr_fini = *(DWORD *)ADR_PTR_PARTIE + 0x5124u;
            g_veille[2] = g_adr_fini;
            g_veille_cond[2] = 0xF;               /* lecture ou écriture, 4 octets */
            InterlockedExchange(&g_veille_changee, 1);
            journal("TestPlacard : surveillance de %08lX (valeur %08lX).", (unsigned long)g_adr_fini,
                    (unsigned long)*(DWORD *)g_adr_fini);
        }
        if ((g_nb_inv || g_depart_id) && !g_coupe && bonne_difficulte()) preparer_inventaire_depart();
        if (g_retirer_couteau && !g_coupe && bonne_difficulte()) retirer_couteau_en_main();
        if (g_nb_malle && !g_coupe && bonne_difficulte()) remplacer_malle_depart();
        if (g_secours_a_donner && !g_secours_donne && !g_coupe) {
            InterlockedExchange(&g_secours_donne, 1);
            journal("Plante 42 tuee sans l'objet du chien du balcon (le chien ne viendra plus) : il est mis dans la malle.");
            donner_malle(g_secours_id, g_secours_qte);
        }
        if ((g_test_donner_id || g_test_malle || g_test_malle_id) && !g_coupe)
            test_donner();
        if (g_visible) basculer_modeles_perso(!g_coupe && bonne_difficulte());
        if (g_visible && !g_coupe && bonne_difficulte()) mettre_a_jour_evenements();
        if (g_messages_jeu) {
            messages_lire_fichier();
            if (tour % 40 == 0) {   /* toutes les ~10 s : images par seconde mesurées (étude du + de 60 i/s) */
                static LONG avant_p = -1;
                static DWORD avant_t;
                LONG p, pc, fs;
                DWORD t = GetTickCount();
                messages_bilan(&p, &pc, &fs);
                if (avant_p >= 0 && t > avant_t && p != avant_p)
                    journal("Images par seconde : %.1f (%ld images en %lu ms).", (p - avant_p) * 1000.0 / (t - avant_t),
                            p - avant_p, (unsigned long)(t - avant_t));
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
 *     En plein écran, rien n'est touché. */
#define DELAI_CURSEUR_MS  2000
#define WM_CACHER_CURSEUR (WM_APP + 0x52D)
#define STYLE_CADRE       (WS_CAPTION | WS_THICKFRAME | WS_SYSMENU | WS_MINIMIZEBOX | WS_MAXIMIZEBOX | WS_BORDER | \
                           WS_DLGFRAME)
#define STYLE_EX_CADRE    (WS_EX_DLGMODALFRAME | WS_EX_CLIENTEDGE | WS_EX_STATICEDGE | WS_EX_WINDOWEDGE)
static int  g_curseur_cache, g_sans_bordure;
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

    journal("---- Resident Evil HD Remaster Randomizer v0.9.8.8 : demarrage");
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
    g_messages_jeu = GetPrivateProfileIntA("Randomizer", "MessagesJeu", 0, ini);
    if (g_messages_jeu) journal("MessagesJeu actif : messages lus dans randomizer_messages.txt.");
    g_test_malle = GetPrivateProfileIntA("Randomizer", "TestMalle", 0, ini);
    if (g_test_malle) journal("TestMalle : la structure de partie sera copiee au debut de la partie.");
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
        journal("Seed introuvable : %s. Le jeu tourne sans randomizer%s.", chemin_seed,
                g_diagnostic || g_releve ? " (releve ou diagnostic seul)" : "");
        if (!g_diagnostic && !g_releve) return;
    } else {
        journal("Seed %ld chargee : %d emplacements, %d objet(s) examine(s), %d case(s) de malle, armes aleatoires : %s. "
                "Fichier : %s", g_graine, g_nb, g_nb_examens, g_nb_malle,
                g_armes == 1 ? "OUI" : g_armes == 0 ? "non" : "inconnu", chemin_seed);
        if (g_difficulte >= 0)
            journal("Seed faite pour la difficulte %s (%ld) : elle ne s'applique que dans cette difficulte.",
                    g_noms_difficulte[g_difficulte], g_difficulte);
    }
    if (g_nb == 0 && g_nb_examens == 0 && g_nb_malle == 0 && g_nb_inv == 0 && g_depart_id == 0 &&
        !g_diagnostic && !g_releve) return;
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

TRANSMETTRE(XInputGetState,              "XInputGetState",              DWORD, ERROR_DEVICE_NOT_CONNECTED, (DWORD a, void *b), (a, b))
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
