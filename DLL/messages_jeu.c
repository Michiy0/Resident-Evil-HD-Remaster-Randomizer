/*
 * messages_jeu.c : messages affichés PAR-DESSUS l'image du jeu (Archipelago : objets reçus et envoyés).
 *
 * Principe (07/12/2026) :
 *   - le jeu dessine avec Direct3D 9 (d3d9.dll) et charge déjà d3dx9_43.dll : on s'en sert pour la police ;
 *   - on lit l'appareil Direct3D du jeu là où le jeu le garde (bhd.exe+C0B714), puis on remplace Present, Reset et
 *     EndScene dans SA table de fonctions (chaque appareil a sa propre copie sous Windows 11). Le code du jeu et
 *     celui de d3d9.dll ne sont pas touchés ;
 *   - à chaque image, juste avant Present, on dessine les messages en cours (cadre sombre + texte en couleurs),
 *     en sauvegardant puis en restaurant tout l'état de Direct3D : le jeu ne voit rien ;
 *   - Reset (changement de résolution, alt-tab en plein écran) : la police est relâchée puis recréée.
 *
 * Les messages arrivent par messages_ajouter() (UTF-8) : depuis le fichier randomizer_messages.txt (une ligne =
 * un message, lu 4 fois par seconde) en attendant la liaison directe avec l'appli.
 *
 * Couleurs (celles du client texte d'Archipelago) : balises {moi} {joueur} {prog} {utile} {piege} {objet} {lieu} {mort},
 * {} revient au blanc. {#N} place l'icône de l'objet N du jeu (planche randomizer_icones.png, fabriquée par l'appli
 * depuis le jeu du joueur : icones_jeu.py). Exemple :  {joueur}Nefer{} t'envoie {#46}{prog}Clé de l'armure{}
 */
#define COBJMACROS
#include <windows.h>
#include <d3d9.h>
#include <d3dx9core.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include "interface_jeu.h"

typedef void (*FonctionJournal)(const char *fmt, ...);
static FonctionJournal g_noter;

/* ------------------------------------------------------------ réglages */

#define MAX_SEGMENTS    12
#define MAX_TEXTE       96      /* caractères par segment */
#define MAX_VISIBLES    8       /* au plus ; nombre voulu : R_NOMBRE */
#define MAX_ATTENTE     64
#define ENTREE_MS       250
#define SORTIE_MS       450
#define MIN_AFFICHE_MS  1500    /* un message n'est poussé dehors qu'après ce temps */

enum { C_TEXTE, C_MOI, C_JOUEUR, C_PROG, C_UTILE, C_PIEGE, C_OBJET, C_LIEU, C_MORT, NB_COULEURS };
static const char *const g_balises[NB_COULEURS] = { "", "moi", "joueur", "prog", "utile", "piege", "objet", "lieu",
                                                    "mort" };
static const DWORD g_couleurs[NB_COULEURS] = {
    0xFFFFFF,   /* texte */
    0xEE00EE,   /* moi : magenta */
    0xFAFAD2,   /* autre joueur : jaune pâle */
    0xAF99EF,   /* objet de progression : prune */
    0x6D8BE8,   /* objet utile : bleu */
    0xFA8072,   /* piège : saumon */
    0x00EEEE,   /* objet ordinaire : cyan */
    0x00FF7F,   /* emplacement : vert */
    0xFF3B30,   /* DeathLink : rouge (11/12/2026, demande de Jojo) */
};

typedef struct {
    WCHAR texte[MAX_TEXTE];
    int   couleur;
    int   icone;                /* numéro d'objet (balise {#N}) : segment sans texte, dessiné avec son icône */
    int   largeur;
} Segment;

/* sorte de message, devinée d'après ses balises (réglages « Messages » du menu) */
enum { G_INFO, G_RECU, G_ENVOYE, G_TROUVE, G_JOUEURS, G_MORT };

typedef struct {
    Segment brut[MAX_SEGMENTS]; /* tel que reçu */
    int     nb_brut, genre;
    Segment seg[MAX_SEGMENTS];  /* tel qu'affiché, selon les réglages (habiller) */
    int     nb;
    int     accent;             /* couleur de la barre de gauche */
    int     largeur;            /* -1 : pas encore mesuré */
    DWORD   debut;              /* 0 : pas encore affiché */
    DWORD   fin;                /* heure de début de la sortie */
    float   y;                  /* position actuelle (glisse vers sa place) */
} Message;

/* --------------------------------------------- file d'attente (multi-threads) */

static CRITICAL_SECTION g_verrou;
static Message g_attente[MAX_ATTENTE];
static int     g_debut_attente, g_nb_attente;

static void lire_balises(const WCHAR *ligne, Message *m)
{
    int couleur = C_TEXTE, n = 0, i;
    Segment *s = NULL;

    memset(m, 0, sizeof *m);
    m->largeur = -1;
    m->accent = -1;
    while (*ligne && m->nb_brut <= MAX_SEGMENTS) {
        if (*ligne == L'{') {
            const WCHAR *fin = wcschr(ligne, L'}');
            if (fin && fin - ligne <= 8) {
                char nom[9];
                int k, trouve = -1;
                for (k = 0; k < fin - ligne - 1; k++) nom[k] = (char)ligne[1 + k];
                nom[k] = 0;
                for (i = 0; i < NB_COULEURS; i++) if (strcmp(nom, g_balises[i]) == 0) trouve = i;
                if (nom[0] == '#' && nom[1] >= '0' && nom[1] <= '9') {     /* {#N} : icône de l'objet N */
                    int numero = atoi(nom + 1);
                    if (numero > 0 && numero < 256 && m->nb_brut < MAX_SEGMENTS) {
                        Segment *icone = &m->brut[m->nb_brut++];
                        icone->icone = numero;
                        icone->couleur = couleur;
                    }
                    s = NULL;
                    ligne = fin + 1;
                    continue;
                }
                if (trouve >= 0) {
                    couleur = trouve;
                    if (m->accent < 0 && ((trouve >= C_PROG && trouve <= C_OBJET) || trouve == C_MORT))
                        m->accent = trouve;
                    s = NULL;
                    ligne = fin + 1;
                    continue;
                }
            }
        }
        if (!s || n >= MAX_TEXTE - 1) {
            if (m->nb_brut == MAX_SEGMENTS) break;
            s = &m->brut[m->nb_brut++];
            s->couleur = couleur;
            n = 0;
        }
        s->texte[n++] = *ligne++;
        s->texte[n] = 0;
    }
    if (m->accent < 0) m->accent = C_TEXTE;
    {   /* « X t'envoie O », « tu as envoyé O à X (lieu) », « tu as trouvé O (lieu) », « X a rejoint » */
        int vu[NB_COULEURS] = { 0 }, objet;
        for (i = 0; i < m->nb_brut; i++) vu[m->brut[i].couleur] = 1;
        objet = vu[C_PROG] || vu[C_UTILE] || vu[C_PIEGE] || vu[C_OBJET];
        m->genre = vu[C_MORT] ? G_MORT : vu[C_LIEU] ? (vu[C_JOUEUR] ? G_ENVOYE : G_TROUVE) :
                   vu[C_JOUEUR] ? (objet ? G_RECU : G_JOUEURS) :
                   (vu[C_PROG] || vu[C_OBJET]) ? G_RECU : G_INFO;
    }
}

/* Le message est-il voulu (menu) ? */
static int message_voulu(const Message *m)
{
    static const int reglage[] = { R_MESSAGES, R_RECUS, R_ENVOYES, R_TROUVES, R_JOUEURS, R_MORTS };
    return g_reglages[R_MESSAGES] && g_reglages[reglage[m->genre]];
}

static void ajouter_segment(Message *m, const Segment *s)
{
    if (m->nb < MAX_SEGMENTS) m->seg[m->nb++] = *s;
}

static void ajouter_mot(Message *m, const WCHAR *mot)
{
    Segment s = { { 0 }, C_TEXTE, 0, 0 };
    wcscpy(s.texte, mot);
    ajouter_segment(m, &s);
}

/* Forme voulue dans le menu : phrase entière, court (« objet ← joueur · lieu ») ou objet seul ; avec ou sans lieu et icônes. */
static void habiller(Message *m)
{
    int style = m->genre == G_RECU || m->genre == G_ENVOYE || m->genre == G_TROUVE ? g_reglages[R_STYLE] : 0, i, objet = -1;
    m->nb = 0;
    for (i = 0; i < m->nb_brut && objet < 0; i++)
        if (!m->brut[i].icone && m->brut[i].couleur >= C_PROG && m->brut[i].couleur <= C_OBJET) objet = i;
    if (style && objet >= 0) {
        for (i = 0; i < m->nb_brut; i++) if (m->brut[i].icone && g_reglages[R_ICONES]) ajouter_segment(m, &m->brut[i]);
        ajouter_segment(m, &m->brut[objet]);
        if (style == 2) return;
        for (i = 0; i < m->nb_brut; i++)
            if (m->brut[i].couleur == C_JOUEUR) {
                ajouter_mot(m, m->genre == G_RECU ? L"  \x2190  " : L"  \x2192  ");
                ajouter_segment(m, &m->brut[i]);
            }
        for (i = 0; i < m->nb_brut; i++)
            if (m->brut[i].couleur == C_LIEU && g_reglages[R_LIEU]) {
                ajouter_mot(m, L"  \x00B7  ");
                ajouter_segment(m, &m->brut[i]);
            }
        return;
    }
    for (i = 0; i < m->nb_brut; i++) {
        Segment s = m->brut[i];
        if (s.icone && !g_reglages[R_ICONES]) continue;
        if (!g_reglages[R_LIEU] && !s.icone) {              /* « … ({lieu}…{}) » : les parenthèses partent avec le lieu */
            size_t n = wcslen(s.texte);
            if (s.couleur == C_LIEU) continue;
            if (i + 1 < m->nb_brut && m->brut[i + 1].couleur == C_LIEU)
                while (n && (s.texte[n - 1] == L'(' || s.texte[n - 1] == 0xFF08 || s.texte[n - 1] == L' ')) s.texte[--n] = 0;
            if (i && m->brut[i - 1].couleur == C_LIEU && (s.texte[0] == L')' || s.texte[0] == 0xFF09))
                memmove(s.texte, s.texte + 1, n * sizeof *s.texte);
            if (!s.texte[0]) continue;
        }
        ajouter_segment(m, &s);
    }
}

static int g_pret;                                  /* verrou créé */


void messages_ajouter(const char *utf8)
{
    WCHAR large[MAX_SEGMENTS * MAX_TEXTE];
    Message *m;
    int n = !g_pret ? 0 : MultiByteToWideChar(CP_UTF8, 0, utf8, -1, large, (int)(sizeof large / sizeof *large) - 1);
    if (n <= 1) return;
    large[n - 1] = 0;
    EnterCriticalSection(&g_verrou);
    if (g_nb_attente == MAX_ATTENTE) {                  /* trop de messages : on oublie le plus ancien */
        g_debut_attente = (g_debut_attente + 1) % MAX_ATTENTE;
        g_nb_attente--;
    }
    m = &g_attente[(g_debut_attente + g_nb_attente) % MAX_ATTENTE];
    lire_balises(large, m);
    if (m->nb_brut) g_nb_attente++;
    LeaveCriticalSection(&g_verrou);
}

static int prendre_message(Message *m)
{
    int ok = 0;
    EnterCriticalSection(&g_verrou);
    while (g_nb_attente && !ok) {
        *m = g_attente[g_debut_attente];
        g_debut_attente = (g_debut_attente + 1) % MAX_ATTENTE;
        g_nb_attente--;
        ok = message_voulu(m);
    }
    LeaveCriticalSection(&g_verrou);
    return ok;
}

static int messages_en_attente(void)
{
    return g_nb_attente;            /* lecture d'un entier : pas besoin du verrou pour un simple test */
}

/* ------------------------------------------------------- lecture du fichier */

static char  g_fichier[MAX_PATH];
static LONGLONG g_lu = -1;          /* -1 : premier passage (on ignore ce qui est déjà dans le fichier) */
static char  g_reste[1024];
static int   g_nb_reste;

static void brancher_jeu(void);
static HMODULE g_d3d9;

/* Tout ce qui sera écrit à partir de maintenant est nouveau (31/12/2026, Jojo et Nefer) : la première lecture vient plusieurs
 * secondes après le lancement du client, qui avait parfois déjà écrit « connecté » : le message était pris pour un ancien. */
void messages_preparer(const char *dossier)
{
    WIN32_FILE_ATTRIBUTE_DATA d;
    _snprintf(g_fichier, MAX_PATH, "%srandomizer_messages.txt", dossier);
    g_lu = GetFileAttributesExA(g_fichier, GetFileExInfoStandard, &d) ? (LONGLONG)d.nFileSizeHigh << 32 | d.nFileSizeLow : 0;
}

void messages_lire_fichier(void)
{
    HANDLE f;
    LARGE_INTEGER taille, pos;
    char tampon[4096];
    DWORD lus;

    if (!g_fichier[0]) return;
    if (g_d3d9) brancher_jeu();
    f = CreateFileA(g_fichier, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL,
                    OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) {
        if (g_lu < 0) g_lu = 0;     /* le fichier n'existe pas encore : tout ce qui y sera écrit est nouveau */
        return;
    }
    if (!GetFileSizeEx(f, &taille)) { CloseHandle(f); return; }
    if (g_lu < 0 || taille.QuadPart < g_lu) {           /* premier passage, ou fichier vidé / recréé */
        g_lu = g_lu < 0 ? taille.QuadPart : 0;
        g_nb_reste = 0;
    }
    while (g_lu < taille.QuadPart) {
        int i, debut = 0;
        pos.QuadPart = g_lu;
        SetFilePointerEx(f, pos, NULL, FILE_BEGIN);
        if (!ReadFile(f, tampon, sizeof tampon, &lus, NULL) || !lus) break;
        g_lu += lus;
        for (i = 0; i < (int)lus; i++) {
            if (tampon[i] != '\n') continue;
            {
                int n = i - debut;
                if (g_nb_reste + n >= (int)sizeof g_reste) n = (int)sizeof g_reste - 1 - g_nb_reste;
                memcpy(g_reste + g_nb_reste, tampon + debut, n);
                g_nb_reste += n;
                g_reste[g_nb_reste] = 0;
                if (g_nb_reste && g_reste[g_nb_reste - 1] == '\r') g_reste[--g_nb_reste] = 0;
                /* marque d'ordre des octets UTF-8 en tête de fichier */
                if (memcmp(g_reste, "\xEF\xBB\xBF", 3) == 0) memmove(g_reste, g_reste + 3, g_nb_reste - 2);
                if (g_reste[0]) messages_ajouter(g_reste);
                g_nb_reste = 0;
            }
            debut = i + 1;
        }
        if (debut < (int)lus) {                          /* ligne pas encore terminée : on la garde */
            int n = (int)lus - debut;
            if (g_nb_reste + n >= (int)sizeof g_reste) n = (int)sizeof g_reste - 1 - g_nb_reste;
            memcpy(g_reste + g_nb_reste, tampon + debut, n);
            g_nb_reste += n;
        }
    }
    CloseHandle(f);
}

/* ------------------------------------------------------------- dessin */

typedef HRESULT (WINAPI *T_CreerPolice)(IDirect3DDevice9 *, INT, UINT, UINT, UINT, BOOL, DWORD, DWORD, DWORD, DWORD,
                                        LPCWSTR, ID3DXFont **);
typedef HRESULT (WINAPI *T_CreerSprite)(IDirect3DDevice9 *, ID3DXSprite **);
static T_CreerPolice g_creer_police;
static T_CreerSprite g_creer_sprite;
typedef HRESULT (WINAPI *T_CreerTexture)(IDirect3DDevice9 *, LPCWSTR, UINT, UINT, UINT, DWORD, D3DFORMAT, D3DPOOL,
                                         DWORD, DWORD, D3DCOLOR, void *, PALETTEENTRY *, IDirect3DTexture9 **);
static T_CreerTexture g_creer_texture;
static WCHAR g_chemin_icones[MAX_PATH];     /* randomizer_icones.png, fabriquée par l'appli depuis le jeu du joueur */
#define CASE_ICONE    64                    /* planche : 16 x 16 cases de 64 px, case N = objet N */
#define COLONNES_ICONES 16

static IDirect3DDevice9    *g_appareil;     /* appareil pour lequel les objets ci-dessous ont été créés */
static ID3DXFont           *g_police;
static ID3DXFont           *g_police_menu, *g_police_petite;       /* menu de réglages, liste du tracker */
static ID3DXFont           *g_police_points;     /* nombre d'objets dans un point du tracker */
static ID3DXSprite         *g_sprite;
static IDirect3DStateBlock9 *g_etat;
static WCHAR g_chemin_plans[MAX_PATH];       /* randomizer_plans.dds : formes des pièces, prises par l'appli dans le jeu du joueur */
static IDirect3DTexture9   *g_plans;
static IDirect3DTexture9   *g_icones;       /* NULL : pas de planche, les balises {#N} sont ignorées */
static int    g_taille_icone;
static UINT   g_hauteur_ecran;
static int    g_hauteur_ligne;
static Message g_visibles[MAX_VISIBLES];
static int    g_nb_visibles;

/* Nom de la pièce (NomPiece=1) : en haut à droite, affiché en permanence, à part des messages de gauche. */
static WCHAR  g_piece_nom[MAX_TEXTE], g_piece_num[16];      /* écrits par messages_piece (g_verrou) */
static volatile LONG g_piece_version;
static Message g_piece;                                     /* copie du dessin ; nb = 0 : rien à afficher */
static LONG   g_piece_lue;
static DWORD  g_derniere_image;
static int    g_premier_dessin;

static void liberer(void)
{
    if (g_sprite) { ID3DXSprite_Release(g_sprite); g_sprite = NULL; }
    if (g_police) { ID3DXFont_Release(g_police); g_police = NULL; }
    if (g_police_menu) { ID3DXFont_Release(g_police_menu); g_police_menu = NULL; }
    if (g_police_petite) { ID3DXFont_Release(g_police_petite); g_police_petite = NULL; }
    if (g_police_points) { ID3DXFont_Release(g_police_points); g_police_points = NULL; }
    if (g_etat)   { IDirect3DStateBlock9_Release(g_etat); g_etat = NULL; }
    if (g_icones) { IDirect3DTexture9_Release(g_icones); g_icones = NULL; }
    if (g_plans) { IDirect3DTexture9_Release(g_plans); g_plans = NULL; }
    g_appareil = NULL;
}

static const float g_tailles[6];                 /* menu_jeu.h */
static int g_taille_faite = -1;

static ID3DXFont *police(IDirect3DDevice9 *dev, int taille, int gras)
{
    ID3DXFont *p = NULL;
    return FAILED(g_creer_police(dev, taille, 0, gras, 1, FALSE, DEFAULT_CHARSET, OUT_DEFAULT_PRECIS, ANTIALIASED_QUALITY,
                                 DEFAULT_PITCH | FF_DONTCARE, L"Segoe UI", &p)) ? NULL : p;
}

static int preparer(IDirect3DDevice9 *dev, UINT hauteur)
{
    int taille;
    if (dev != g_appareil || hauteur != g_hauteur_ecran || g_taille_faite != g_reglages[R_TAILLE]) {
        liberer();
        g_hauteur_ecran = hauteur;
        taille = (int)(hauteur * 0.027f * g_tailles[g_reglages[R_TAILLE]]);               /* ~29 pixels en 1080p */
        if (taille < 9) taille = 9;
        g_taille_faite = g_reglages[R_TAILLE];
        if (!(g_police = police(dev, taille, FW_SEMIBOLD)) ||
            !(g_police_menu = police(dev, (int)(hauteur / 720.0f * 18 + 0.5f), FW_SEMIBOLD)) ||
            !(g_police_petite = police(dev, (int)(hauteur / 720.0f * 15 + 0.5f), FW_SEMIBOLD)) ||
            !(g_police_points = police(dev, (int)(hauteur / 720.0f * 13 + 0.5f), FW_BOLD)) ||
            FAILED(g_creer_sprite(dev, &g_sprite)) ||
            FAILED(IDirect3DDevice9_CreateStateBlock(dev, D3DSBT_ALL, &g_etat))) {
            liberer();
            return 0;
        }
        g_hauteur_ligne = taille;
        g_taille_icone = (int)(taille * 1.45f);
        /* planche d'icônes : facultative ; niveaux réduits calculés par D3DX (icônes nettes à toute taille) */
        if (g_creer_texture && GetFileAttributesW(g_chemin_icones) != INVALID_FILE_ATTRIBUTES &&
            FAILED(g_creer_texture(dev, g_chemin_icones, D3DX_DEFAULT, D3DX_DEFAULT, D3DX_DEFAULT, 0, D3DFMT_A8R8G8B8,
                                   D3DPOOL_MANAGED, D3DX_FILTER_NONE, D3DX_FILTER_BOX, 0, NULL, NULL, &g_icones))) {
            g_icones = NULL;
            if (g_noter) g_noter("Messages en jeu : planche d'icones illisible (randomizer_icones.png).");
        }
        if (g_creer_texture && GetFileAttributesW(g_chemin_plans) != INVALID_FILE_ATTRIBUTES &&
            FAILED(g_creer_texture(dev, g_chemin_plans, D3DX_DEFAULT_NONPOW2, D3DX_DEFAULT_NONPOW2, 1, 0, D3DFMT_DXT5,
                                   D3DPOOL_MANAGED, D3DX_FILTER_NONE, D3DX_FILTER_NONE, 0, NULL, NULL, &g_plans))) {
            g_plans = NULL;
            if (g_noter) g_noter("Plan de la piece : randomizer_plans.dds illisible.");
        }
        if (g_noter && GetFileAttributesW(g_chemin_plans) == INVALID_FILE_ATTRIBUTES)
            g_noter("Plan de la piece : randomizer_plans.dds absent, pas de plan (ouvrir l'appli une fois, jeu ferme).");
        g_appareil = dev;
        for (taille = 0; taille < g_nb_visibles; taille++) g_visibles[taille].largeur = -1;  /* à remesurer */
        g_piece.largeur = -1;
    }
    return 1;
}

static void mesurer(Message *m)
{
    HDC dc = ID3DXFont_GetDC(g_police);
    int i;
    SIZE t;
    habiller(m);
    m->largeur = 0;
    for (i = 0; i < m->nb; i++) {
        t.cx = 0;
        if (m->seg[i].icone) t.cx = g_icones ? g_taille_icone + g_hauteur_ligne / 4 : 0;
        else GetTextExtentPoint32W(dc, m->seg[i].texte, (int)wcslen(m->seg[i].texte), &t);
        m->seg[i].largeur = t.cx;
        m->largeur += t.cx;
    }
}

typedef struct { float x, y, z, rhw; DWORD couleur; } Sommet;

static void rectangle(IDirect3DDevice9 *dev, float x, float y, float l, float h, DWORD argb)
{
    Sommet v[4] = {
        { x - 0.5f,     y - 0.5f,     0, 1, argb },
        { x + l - 0.5f, y - 0.5f,     0, 1, argb },
        { x - 0.5f,     y + h - 0.5f, 0, 1, argb },
        { x + l - 0.5f, y + h - 0.5f, 0, 1, argb },
    };
    IDirect3DDevice9_DrawPrimitiveUP(dev, D3DPT_TRIANGLESTRIP, 2, v, sizeof *v);
}

static void etat_pour_rectangles(IDirect3DDevice9 *dev)
{
    IDirect3DDevice9_SetVertexShader(dev, NULL);
    IDirect3DDevice9_SetPixelShader(dev, NULL);
    IDirect3DDevice9_SetFVF(dev, D3DFVF_XYZRHW | D3DFVF_DIFFUSE);
    IDirect3DDevice9_SetTexture(dev, 0, NULL);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_ZENABLE, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_ZWRITEENABLE, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_STENCILENABLE, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_ALPHATESTENABLE, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_ALPHABLENDENABLE, TRUE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_BLENDOP, D3DBLENDOP_ADD);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_CULLMODE, D3DCULL_NONE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_LIGHTING, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_FOGENABLE, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_SCISSORTESTENABLE, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_SRGBWRITEENABLE, FALSE);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_COLORWRITEENABLE, 0xF);
    IDirect3DDevice9_SetRenderState(dev, D3DRS_FILLMODE, D3DFILL_SOLID);
    IDirect3DDevice9_SetTextureStageState(dev, 0, D3DTSS_COLOROP, D3DTOP_SELECTARG1);
    IDirect3DDevice9_SetTextureStageState(dev, 0, D3DTSS_COLORARG1, D3DTA_DIFFUSE);
    IDirect3DDevice9_SetTextureStageState(dev, 0, D3DTSS_ALPHAOP, D3DTOP_SELECTARG1);
    IDirect3DDevice9_SetTextureStageState(dev, 0, D3DTSS_ALPHAARG1, D3DTA_DIFFUSE);
    IDirect3DDevice9_SetTextureStageState(dev, 1, D3DTSS_COLOROP, D3DTOP_DISABLE);
}

static float lisser(float t) { if (t < 0) t = 0; if (t > 1) t = 1; return t * t * (3 - 2 * t); }

/* Avance les messages dans le temps. Renvoie 0 s'il n'y a rien à dessiner. */
static const DWORD g_durees[5];
static const int g_nombres[3];
static int animer(DWORD maintenant)
{
    int i, j, max = g_nombres[g_reglages[R_NOMBRE]];
    /* retire les messages sortis */
    for (i = j = 0; i < g_nb_visibles; i++)
        if (!(g_visibles[i].fin && maintenant - g_visibles[i].fin >= SORTIE_MS)) g_visibles[j++] = g_visibles[i];
    g_nb_visibles = j;
    /* fin naturelle */
    for (i = 0; i < g_nb_visibles; i++)
        if (!g_visibles[i].fin && maintenant - g_visibles[i].debut >= g_durees[g_reglages[R_DUREE]]) g_visibles[i].fin = maintenant;
    /* place pour les messages en attente : le plus ancien sort plus tôt */
    if (messages_en_attente() && g_nb_visibles >= max) {
        for (i = 0; i < g_nb_visibles; i++) if (!g_visibles[i].fin) break;
        if (i < g_nb_visibles && maintenant - g_visibles[i].debut >= MIN_AFFICHE_MS) g_visibles[i].fin = maintenant;
    }
    while (g_nb_visibles < max && prendre_message(&g_visibles[g_nb_visibles])) {
        Message *m = &g_visibles[g_nb_visibles];
        m->debut = maintenant;
        m->fin = 0;
        m->y = g_nb_visibles ? g_visibles[g_nb_visibles - 1].y + 1.0f : 0.0f;
        g_nb_visibles++;
    }
    return g_nb_visibles;
}

/* Nom de la pièce à afficher (UTF-8) et son numéro ; numero = NULL : plus rien (menu, chargement). */
void messages_piece(const char *nom, const char *numero)
{
    if (!g_pret) return;
    EnterCriticalSection(&g_verrou);
    g_piece_nom[0] = g_piece_num[0] = 0;
    if (nom) MultiByteToWideChar(CP_UTF8, 0, nom, -1, g_piece_nom, MAX_TEXTE - 1);
    if (numero) MultiByteToWideChar(CP_UTF8, 0, numero, -1, g_piece_num, 15);
    InterlockedIncrement(&g_piece_version);
    LeaveCriticalSection(&g_verrou);
}

/* Reprend le dernier nom donné. Renvoie 1 s'il y a un nom à dessiner. */
static int lire_piece(DWORD maintenant)
{
    if (g_piece_lue != g_piece_version) {
        EnterCriticalSection(&g_verrou);
        g_piece_lue = g_piece_version;
        memset(&g_piece, 0, sizeof g_piece);
        if (g_piece_nom[0]) wcscpy(g_piece.brut[g_piece.nb_brut++].texte, g_piece_nom);
        if (g_piece_num[0]) {
            g_piece.brut[g_piece.nb_brut].couleur = C_OBJET;
            wcscpy(g_piece.brut[g_piece.nb_brut++].texte, g_piece_num);
        }
        LeaveCriticalSection(&g_verrou);
        g_piece.accent = C_LIEU;
        g_piece.largeur = -1;
        g_piece.debut = maintenant;
    }
    return g_piece.nb_brut > 0;
}

/* Tracker : points des objets restants sur la carte (randomizer.c, 27/12/2026). */
#define MAX_POINTS 128
#define MAX_LIGNES 22
static int (*g_points)(PointCarte *, int);
static int (*g_liste)(LigneListe *, int, WCHAR *, int);
void messages_points(int (*points)(PointCarte *, int), int (*liste)(LigneListe *, int, WCHAR *, int))
{
    g_liste = liste;
    g_points = points;
}

/* Disque au bord adouci : plein jusqu'à r, puis transparent en un pixel et demi. cotes = 4 : losange. */
/* Opacité de tout ce qui suit (points, icônes, nombres) : 1, sauf pendant le dessin de la grille et du plan de la pièce. */
static float g_voile = 1;
static DWORD voile(DWORD argb, float a) { return ((DWORD)((argb >> 24) * a) << 24) | (argb & 0xFFFFFF); }

static void forme(IDirect3DDevice9 *dev, float x, float y, float r, DWORD argb, int cotes)
{
    enum { N = 24 };
    Sommet plein[N + 2], bord[2 * N + 2];
    int i;
    argb = voile(argb, g_voile);
    plein[0].x = x; plein[0].y = y; plein[0].z = 0; plein[0].rhw = 1; plein[0].couleur = argb;
    for (i = 0; i <= cotes; i++) {
        float a = i * 6.2831853f / cotes, c = cosf(a), s = sinf(a);
        Sommet v = { x + c * r, y + s * r, 0, 1, argb }, w = { x + c * (r + 1.5f), y + s * (r + 1.5f), 0, 1, argb & 0xFFFFFF };
        plein[i + 1] = v;
        bord[2 * i] = v;
        bord[2 * i + 1] = w;
    }
    IDirect3DDevice9_DrawPrimitiveUP(dev, D3DPT_TRIANGLEFAN, cotes, plein, sizeof *plein);
    IDirect3DDevice9_DrawPrimitiveUP(dev, D3DPT_TRIANGLESTRIP, 2 * cotes, bord, sizeof *bord);
}
static void disque(IDirect3DDevice9 *dev, float x, float y, float r, DWORD argb) { forme(dev, x, y, r, argb, 24); }

/* Couleurs choisies par le joueur (31/12/2026), dans l'ordre de COULEUR (menu_jeu.h). */
static const DWORD g_palette[10] = { 0xFFE4E4E0, 0xFFFFD228, 0xFFFF9030, 0xFFF04038, 0xFFFF84C0, 0xFFA878F0, 0xFF5AB4FF, 0xFF40D8C8, 0xFF60D060, 0xFF888890 };
static DWORD couleur_de(int reglage) { return g_palette[g_reglages[reglage]]; }
static DWORD couleur_type(int importance) { return couleur_de(importance == O_IMPORTANT ? R_C_CLE : importance == O_UTILE ? R_C_ARME : R_C_AUTRE); }
/* Objet restant : selon l'accès, sinon (réglage du joueur, ou accès inconnu) selon son type. */
static DWORD couleur_objet(int acces, int importance)
{
    return g_reglages[R_COULEURS] || acces < A_OUI || acces > A_NON ? couleur_type(importance) : couleur_de(R_C_OUI + acces);
}

/* Forme selon l'importance : losange (clé, énigme) ou rond. */
static void symbole(IDirect3DDevice9 *dev, float x, float y, float r, int importance, DWORD couleur)
{
    int losange = importance == O_IMPORTANT;
    if (losange) r *= 1.35f;
    forme(dev, x, y, r, 0xE0000000, losange ? 4 : 24);
    forme(dev, x, y, r * (losange ? 0.70f : 0.74f), couleur, losange ? 4 : 24);
}

/* Objet d'un autre joueur : six petits ronds de couleur en fleur, dessinés ici. */
static void fleur(IDirect3DDevice9 *dev, float x, float y, float r)
{
    static const DWORD c[6] = { 0xFFC97682, 0xFF75C275, 0xFFCA94C2, 0xFFD9A07D, 0xFF767EBD, 0xFFEEE391 };
    int i;
    for (i = 0; i < 6; i++) disque(dev, x + r * 0.58f * cosf(i * 1.0472f - 1.5708f), y + r * 0.58f * sinf(i * 1.0472f - 1.5708f), r * 0.36f, c[i]);
}

static int debut_textes(IDirect3DDevice9 *dev)
{
    if (FAILED(ID3DXSprite_Begin(g_sprite, D3DXSPRITE_ALPHABLEND))) return 0;
    IDirect3DDevice9_SetSamplerState(dev, 0, D3DSAMP_MINFILTER, D3DTEXF_LINEAR);   /* icônes réduites */
    IDirect3DDevice9_SetSamplerState(dev, 0, D3DSAMP_MAGFILTER, D3DTEXF_LINEAR);
    IDirect3DDevice9_SetSamplerState(dev, 0, D3DSAMP_MIPFILTER, D3DTEXF_LINEAR);
    return 1;
}

static void icone(float x, float y, float taille, int n, DWORD teinte)       /* x, y : coin en haut à gauche */
{
    if (n == 66) n = 2;              /* couteau pris sur l'araignée : son image dans le jeu est une boîte */
    RECT source = { (n % COLONNES_ICONES) * CASE_ICONE, (n / COLONNES_ICONES) * CASE_ICONE,
                    (n % COLONNES_ICONES + 1) * CASE_ICONE, (n / COLONNES_ICONES + 1) * CASE_ICONE };
    D3DXMATRIX t;
    memset(&t, 0, sizeof t);
    t._11 = t._22 = taille / CASE_ICONE;
    t._33 = t._44 = 1;
    t._41 = (float)(int)x;
    t._42 = (float)(int)y;
    ID3DXSprite_SetTransform(g_sprite, &t);
    ID3DXSprite_Draw(g_sprite, g_icones, &source, NULL, NULL, voile(teinte, g_voile));
    memset(&t, 0, sizeof t);
    t._11 = t._22 = t._33 = t._44 = 1;
    ID3DXSprite_SetTransform(g_sprite, &t);      /* le texte n'est pas agrandi */
}

/* D3DX ne connaît ni DT_NOPREFIX ni les points de suspension : un texte d'une ligne trop long est coupé ici. */
static void ecrire(ID3DXFont *f, float x, float y, float l, float h, DWORD format, DWORD argb, const WCHAR *texte)
{
    RECT r = { (LONG)x, (LONG)y, (LONG)(x + l), (LONG)(y + h) };
    WCHAR t[200];
    SIZE m;
    int n = (int)wcslen(texte);
    if (format & DT_SINGLELINE) {
        HDC dc = ID3DXFont_GetDC(f);
        if (GetTextExtentPoint32W(dc, texte, n, &m) && m.cx > r.right - r.left) {
            if (n > 198) n = 198;
            while (n > 1) {
                memcpy(t, texte, --n * sizeof *t);
                t[n] = 0x2026;
                if (GetTextExtentPoint32W(dc, t, n + 1, &m) && m.cx <= r.right - r.left) break;
            }
            t[n + 1] = 0;
            texte = t;
        }
        format |= DT_NOCLIP;
    }
    ID3DXFont_DrawTextW(f, g_sprite, texte, -1, &r, format, argb);
}

/* Texte sur plusieurs lignes, coupé aux espaces (n'importe où en japonais et en chinois) : D3DX coupait après une apostrophe. */
static void ecrire_lignes(ID3DXFont *f, float x, float y, float l, float pas, DWORD argb, const WCHAR *texte)
{
    HDC dc = ID3DXFont_GetDC(f);
    while (*texte) {
        WCHAR t[200];
        SIZE m;
        int n = 0, coupe = 0;
        while (texte[n] && n < 199) {
            if (texte[n] == L' ' || (n && texte[n] > 0x2E80 && !wcschr(L"、。，！？）」：”", texte[n]))) coupe = n;
            if (GetTextExtentPoint32W(dc, texte, n + 1, &m) && m.cx > l) break;
            n++;
        }
        if (texte[n] && coupe) n = coupe;
        if (!n) n = 1;
        memcpy(t, texte, n * sizeof *t);
        t[n] = 0;
        ecrire(f, x, y, l + 40, pas, DT_LEFT | DT_TOP | DT_SINGLELINE, argb, t);
        texte += n;
        while (*texte == L' ') texte++;
        y += pas;
    }
}

/* Objets d'une même pièce trop proches pour deux ronds : un seul point, avec leur nombre (27/12/2026, Jojo : les herbes de
 * la serre, écartées une par une, débordaient sur le bar). Les deux points les plus proches d'abord, jusqu'à ce que plus rien
 * ne se touche ; le point réuni reste sur la place du plus gros des deux, donc toujours dans la pièce. */
#define ECART_POINTS 15.0f
int reunir_points(PointCarte *p, int n)
{
    for (;;) {
        static const float tailles[3] = { 0.8f, 1.0f, 1.3f };
        float min = (g_reglages[R_TRACKER] == T_ICONES ? 25.0f : ECART_POINTS) * tailles[g_reglages[R_POINTS]];
        int i, j, a = -1, b = -1;
        min *= min;
        for (i = 1; i < n; i++)
            for (j = 0; j < i; j++) {
                float dx = p[i].x - p[j].x, dy = p[i].y - p[j].y, d = dx * dx + dy * dy;
                if (p[i].piece == p[j].piece && d < min) { min = d; a = j; b = i; }
            }
        if (a < 0) return n;
        if (p[b].nb > p[a].nb) { p[a].x = p[b].x; p[a].y = p[b].y; }
        if (p[b].importance > p[a].importance) { p[a].importance = p[b].importance; p[a].id = p[b].id; }
        if (p[b].acces < p[a].acces) p[a].acces = p[b].acces;       /* un seul accessible suffit */
        p[a].nb += p[b].nb;
        p[b] = p[--n];
    }
}

/* La carte du jeu est dessinée sur une image de 1280 x 720 : la même, centrée dans la fenêtre. */
typedef struct { float e, x0, y0; } RepereCarte;
static RepereCarte repere_carte(const D3DSURFACE_DESC *d)
{
    RepereCarte r = { d->Width / 1280.0f, 0, 0 };
    if (d->Height / 720.0f < r.e) r.e = d->Height / 720.0f;
    r.x0 = (d->Width - 1280 * r.e) / 2;
    r.y0 = (d->Height - 720 * r.e) / 2;
    return r;
}

static const float g_tailles_points[3] = { 0.8f, 1.0f, 1.3f };

/* Couleur : accès ou type, au choix du joueur. Niveau 1 : un rond par point. Niveau 2 : forme selon l'importance. Niveau 3 : l'icône de l'objet sur un rond
 * sombre, cerclé de cette couleur. Plusieurs objets : leur nombre. nombres = 1 : pendant le dessin des textes. */
static void dessiner_points(IDirect3DDevice9 *dev, const D3DSURFACE_DESC *d, const PointCarte *p, int n, int nombres)
{
    RepereCarte c = repere_carte(d);
    int i, niveau = g_reglages[R_TRACKER];
    float e = c.e * g_tailles_points[g_reglages[R_POINTS]];
    for (i = 0; i < n; i++) {
        float x = c.x0 + p[i].x * c.e, y = c.y0 + p[i].y * c.e, r = (p[i].nb > 1 ? 7.0f : 6.0f) * e;
        int image = niveau == T_ICONES && (p[i].id == ID_AUTRE_JOUEUR || (g_icones && p[i].id > 0));
        float bx = x + 8.5f * e, by = y + 8.5f * e;             /* pastille du nombre, sur une icône */
        if (!nombres) {
            if (image) {
                disque(dev, x, y, 12.5f * e, 0xE0000000);
                disque(dev, x, y, 11.6f * e, couleur_objet(p[i].acces, p[i].importance));
                disque(dev, x, y, 10.2f * e, 0xFF17171C);
                if (p[i].id == ID_AUTRE_JOUEUR) fleur(dev, x, y, 9.0f * e);
            } else if (niveau >= T_IMPORTANCE) {
                symbole(dev, x, y, r, p[i].importance, couleur_objet(p[i].acces, p[i].importance));
            } else {
                disque(dev, x, y, r, 0xE0000000);
                disque(dev, x, y, r - 1.6f * e, g_reglages[R_COULEURS] || p[i].acces > A_NON ? 0xFFFFD228 : couleur_objet(p[i].acces, 0));
            }
            continue;
        }
        if (image && p[i].id > 0) icone(x - 9.5f * e, y - 9.5f * e, 19 * e, p[i].id, 0xFFFFFFFF);
        if (p[i].nb > 1) {
            WCHAR t[8];
            _snwprintf(t, 8, L"%d", p[i].nb);
            t[7] = 0;
            if (image) {
                ID3DXSprite_Flush(g_sprite);                    /* pastille par-dessus l'icône, sous le nombre */
                etat_pour_rectangles(dev);
                disque(dev, bx, by, 6.6f * e, 0xFF000000);
                disque(dev, bx, by, 5.6f * e, 0xFFF4F4F4);
                ID3DXSprite_End(g_sprite);
                debut_textes(dev);
            } else { bx = x; by = y; }
            {
                RECT z = { (LONG)(bx - 20 * e), (LONG)(by - 20 * e + 0.5f), (LONG)(bx + 20 * e + 0.5f), (LONG)(by + 20 * e) };
                ID3DXFont_DrawTextW(g_police_points, g_sprite, t, -1, &z, DT_CENTER | DT_VCENTER | DT_NOCLIP | DT_SINGLELINE,
                                    voile(0xFF101010, g_voile));
            }
        }
    }
}

/* Liste des noms (niveau 3) : cadre à droite de la carte (aucun étage ne va jusque-là) ou à gauche. n = 0 : il ne reste rien. */
static void dessiner_liste(IDirect3DDevice9 *dev, const D3DSURFACE_DESC *d, const LigneListe *t, int n, const WCHAR *titre, float haut, int textes)
{
    RepereCarte c = repere_carte(d);
    int vues = n > MAX_LIGNES - 1 ? MAX_LIGNES - 1 : n, lignes = vues < n ? vues + 1 : vues ? vues : 1, i;
    float e = c.e, l = 330 * e, pas = 21 * e, h = 34 * e + lignes * pas, x = c.x0 + (g_reglages[R_COTE] ? 16 : 934) * e, y = c.y0 + 96 * e;
    if (y < haut) y = haut;                       /* sous les messages du même côté */
    if (y > d->Height - h - 8 * e) y = d->Height - h - 8 * e;
    if (!textes) {
        rectangle(dev, x, y, l, h, 0xD80A0A0E);
        rectangle(dev, x, y, 3 * e, h, 0xFFFFD228);
        for (i = 0; i < vues; i++) {
            float cx = x + 20 * e, cy = y + 28 * e + (i + 0.5f) * pas;
            if (t[i].id == ID_AUTRE_JOUEUR) fleur(dev, cx, cy, 8 * e);
            else if (!g_icones) symbole(dev, cx, cy, 5 * e, t[i].importance, couleur_objet(t[i].acces, t[i].importance));
        }
        return;
    }
    ecrire(g_police_petite, x + 12 * e, y + 4 * e, l - 20 * e, 22 * e, DT_LEFT | DT_VCENTER | DT_SINGLELINE, 0xFFFFFFFF, titre);
    for (i = 0; i < lignes; i++) {
        WCHAR s[160];
        DWORD teinte = 0xFFB4B4BC;
        if (!n) wcscpy(s, L""), wcsncat(s, interface_texte("liste_vide"), 100);
        else if (i == vues) _snwprintf(s, 159, interface_texte("liste_plus"), n - vues);
        else {
            WCHAR nb[12] = L"";
            if (t[i].nb > 1) _snwprintf(nb, 11, L"  (%d)", t[i].nb);
            _snwprintf(s, 159, t[i].joueur[0] ? L"%ls \x2014 %ls%ls" : L"%ls%ls%ls", t[i].nom, t[i].joueur[0] ? t[i].joueur : nb,
                       t[i].joueur[0] ? nb : L"");
            teinte = couleur_objet(t[i].acces, t[i].importance);
            if (t[i].id > 0 && g_icones) icone(x + 10 * e, y + 28 * e + i * pas, 20 * e, t[i].id, 0xFFFFFFFF);
        }
        s[159] = 0;
        ecrire(g_police_petite, x + (n && i < vues ? 36 : 12) * e, y + 28 * e + i * pas, l - (n && i < vues ? 42 : 20) * e, pas,
               DT_LEFT | DT_VCENTER | DT_SINGLELINE, teinte, s);
    }
}

static int (*g_grille_objets)(CaseGrille *, int);
static int (*g_plan_piece)(PlanPiece *);
void messages_grille(int (*grille)(CaseGrille *, int), int (*plan)(PlanPiece *)) { g_grille_objets = grille; g_plan_piece = plan; }

#include "menu_jeu.h"

/* Un morceau de la planche des pièces, agrandi ou réduit. */
static void morceau_plan(float x, float y, float l, float h, int u, int v, int lt, int ht, DWORD teinte)
{
    RECT source = { u, v, u + lt, v + ht };
    D3DXMATRIX t;
    memset(&t, 0, sizeof t);
    t._11 = l / lt;
    t._22 = h / ht;
    t._33 = t._44 = 1;
    t._41 = x;
    t._42 = y;
    ID3DXSprite_SetTransform(g_sprite, &t);
    ID3DXSprite_Draw(g_sprite, g_plans, &source, NULL, NULL, teinte);
    memset(&t, 0, sizeof t);
    t._11 = t._22 = t._33 = t._44 = 1;
    ID3DXSprite_SetTransform(g_sprite, &t);
}

/* Grille des objets et, dessous, plan de la pièce : une colonne sur un côté de l'écran, au milieu de la hauteur ; ou chacun
 * à l'endroit choisi par le joueur. */
#define COLONNES_GRILLE 6
#define MAX_GRILLE 160
static void dessiner_grille(IDirect3DDevice9 *dev, const D3DSURFACE_DESC *d, const CaseGrille *t, int n, PlanPiece *p)
{
    RepereCarte c = repere_carte(d);
    float a = g_opacites[g_reglages[R_GRILLE_FOND]], b = g_opacites[g_reglages[R_GRILLE_ICONES]],
          r = g_opacites[g_reglages[R_GRILLE_PRIS]], e = c.e * g_tailles_grille[g_reglages[R_GRILLE_TAILLE]];
    int lignes = n > 0 ? (n + COLONNES_GRILLE - 1) / COLONNES_GRILLE : 0, i;
    float hg = lignes ? lignes * 32 + 8.0f : g_placement && g_reglages[R_GRILLE] ? 300.0f : 0, l = COLONNES_GRILLE * 32 + 8.0f, h, x, y, plx, ply;
    float hp = p || (g_placement && g_reglages[R_PLAN]) ? 150.0f : 0;         /* en mode placement, un cadre même sans rien à montrer */
    int separe = g_reglages[R_PLAN_COTE] && hp > 0;
    h = hg + (separe ? 0 : hp + (hg > 0 && hp > 0 ? 6 : 0));
    if (h > 0 && h * e > d->Height - 16 * c.e) e = (d->Height - 16 * c.e) / h;
    for (i = 0; i < 2; i++) {
        float hb = i ? hp : h;
        g_boites[i].l = i ? (hp > 0 ? l * e : 0) : hg > 0 ? l * e : 0;
        g_boites[i].h = hb * e;
        g_boites[i].ecran_l = d->Width;
        g_boites[i].ecran_h = d->Height;
        g_boites[i].libre_x = d->Width - l * e - 20 * c.e;
        g_boites[i].libre_y = d->Height - hb * e - 16 * c.e;
    }
    x = 10 * c.e + g_boites[0].libre_x * (g_reglages[R_GRILLE_COTE] == 2 ? g_pos[B_GRILLE][0] / 1000 : !g_reglages[R_GRILLE_COTE]);
    y = 8 * c.e + g_boites[0].libre_y * (g_reglages[R_GRILLE_COTE] == 2 ? g_pos[B_GRILLE][1] / 1000 : 0.5f);
    plx = separe ? 10 * c.e + g_boites[1].libre_x * g_pos[B_PLAN][0] / 1000 : x;
    ply = separe ? 8 * c.e + g_boites[1].libre_y * g_pos[B_PLAN][1] / 1000 : y + (h - hp) * e;
    g_boites[0].x = x;
    g_boites[0].y = y;
    g_boites[1].x = plx;
    g_boites[1].y = ply;
    g_voile = b;
    etat_pour_rectangles(dev);
    if (lignes) rectangle(dev, x, y, l * e, hg * e, voile(0xD00A0A0E, a));
    for (i = 0; i < n && g_icones; i++)            /* récupéré : case claire, soulignée de la couleur de l'importance */
        if (t[i].pris) {
            float cx = x + (5 + i % COLONNES_GRILLE * 32) * e, cy = y + (5 + i / COLONNES_GRILLE * 32) * e;
            rectangle(dev, cx, cy, 30 * e, 30 * e, voile(0xD0626672, r));
            rectangle(dev, cx, cy + 28 * e, 30 * e, 2 * e, voile(couleur_type(t[i].importance), r));
        }
    if (lignes && !g_icones) {                     /* sans la planche d'icônes : les symboles d'importance */
        for (i = 0; i < n; i++) {
            float sx = x + (20 + i % COLONNES_GRILLE * 32) * e, sy = y + (20 + i / COLONNES_GRILLE * 32) * e;
            g_voile = t[i].pris ? r : b;
            if (t[i].pris) symbole(dev, sx, sy, 8 * e, t[i].importance, couleur_type(t[i].importance));
            else forme(dev, sx, sy, 8 * e, 0x80606068, 24);
        }
    }
    g_voile = b;
    if (p) rectangle(dev, plx, ply, l * e, hp * e, voile(0xD00A0A0E, a));
    if (lignes && debut_textes(dev)) {
        for (i = 0; i < n; i++) {
            float ix = x + (5 + i % COLONNES_GRILLE * 32) * e, iy = y + (5 + i / COLONNES_GRILLE * 32) * e;
            int tout = t[i].pris >= t[i].total;
            float o_ = t[i].pris ? r : b;          /* ramassé ou non : chacun sa transparence */
            g_voile = o_;
            if (g_icones) icone(ix, iy, 30 * e, t[i].id, t[i].pris ? 0xFFFFFFFF : 0xC0787880);
            if (t[i].usages >= 0) {                /* clé portée : serrures qu'elle peut encore ouvrir, en haut à droite */
                WCHAR s[8];
                RECT z = { (LONG)(ix - 20 * e), (LONG)(iy - 2 * e), (LONG)(ix + 31 * e), (LONG)(iy + 16 * e) }, o;
                _snwprintf(s, 7, L"\x00D7%d", t[i].usages);
                s[7] = 0;
                o = z;
                OffsetRect(&o, 1, 1);
                ID3DXFont_DrawTextW(g_police_points, g_sprite, s, -1, &o, DT_RIGHT | DT_TOP | DT_NOCLIP | DT_SINGLELINE, voile(0xFF000000, o_));
                ID3DXFont_DrawTextW(g_police_points, g_sprite, s, -1, &z, DT_RIGHT | DT_TOP | DT_NOCLIP | DT_SINGLELINE,
                                    voile(t[i].usages ? 0xFFFFD228 : 0xFFFF8A78, o_));
            }
            if (t[i].total > 1) {
                WCHAR s[12];
                RECT z = { (LONG)(ix - 20 * e), (LONG)(iy + 14 * e), (LONG)(ix + 31 * e), (LONG)(iy + 32 * e) }, o;
                _snwprintf(s, 11, L"%d/%d", t[i].pris, t[i].total);
                s[11] = 0;
                o = z;
                OffsetRect(&o, 1, 1);
                ID3DXFont_DrawTextW(g_police_points, g_sprite, s, -1, &o, DT_RIGHT | DT_BOTTOM | DT_NOCLIP | DT_SINGLELINE, voile(0xFF000000, o_));
                ID3DXFont_DrawTextW(g_police_points, g_sprite, s, -1, &z, DT_RIGHT | DT_BOTTOM | DT_NOCLIP | DT_SINGLELINE,
                                    voile(tout ? 0xFF7CE07C : t[i].pris ? 0xFFFFFFFF : 0xFFA0A0A8, o_));
            }
        }
        ID3DXSprite_End(g_sprite);
    }
    g_voile = b;
    if (p) {
        /* la pièce entière tient dans le cadre ; jamais plus grande que 1,5 fois la carte du jeu */
        float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f, k, px, py, marge = 14;
        for (i = 0; i < p->nb; i++) {
            if (p->morceaux[i].x < x0) x0 = p->morceaux[i].x;
            if (p->morceaux[i].y < y0) y0 = p->morceaux[i].y;
            if (p->morceaux[i].x + p->morceaux[i].l > x1) x1 = p->morceaux[i].x + p->morceaux[i].l;
            if (p->morceaux[i].y + p->morceaux[i].h > y1) y1 = p->morceaux[i].y + p->morceaux[i].h;
        }
        k = (l - 2 * marge) / (x1 - x0);
        if ((hp - 2 * marge) / (y1 - y0) < k) k = (hp - 2 * marge) / (y1 - y0);
        if (k > 1.5f) k = 1.5f;
        k *= e;
        px = plx + (l * e - (x1 - x0) * k) / 2;
        py = ply + hp / 2 * e - (y1 - y0) * k / 2;
        if (debut_textes(dev)) {
            for (i = 0; i < p->nb; i++)
                morceau_plan(px + (p->morceaux[i].x - x0) * k, py + (p->morceaux[i].y - y0) * k, p->morceaux[i].l * k, p->morceaux[i].h * k,
                             p->morceaux[i].u, p->morceaux[i].v, p->morceaux[i].lt, p->morceaux[i].ht, voile(0xFF5E8E8A, b));
            ID3DXSprite_End(g_sprite);
        }
        etat_pour_rectangles(dev);
        for (i = 0; i < p->nb_points; i++) {           /* dans l'image de 1280 x 720 de dessiner_points */
            p->points[i].x = (px + (p->points[i].x - x0) * k - c.x0) / c.e;
            p->points[i].y = (py + (p->points[i].y - y0) * k - c.y0) / c.e;
        }
        p->nb_points = reunir_points(p->points, p->nb_points);
        dessiner_points(dev, d, p->points, p->nb_points, 0);
        if (p->joueur && p->jx > x0 - 12 && p->jx < x1 + 12 && p->jy > y0 - 12 && p->jy < y1 + 12) {
            float jx = px + (p->jx - x0) * k, jy = py + (p->jy - y0) * k;
            disque(dev, jx, jy, 6.8f * e, 0xFF000000);
            disque(dev, jx, jy, 5.6f * e, 0xFFFFFFFF);       /* rouge cerclé de blanc : aucun objet n'est dessiné ainsi */
            disque(dev, jx, jy, 3.8f * e, 0xFFFF2018);
        }
        if (debut_textes(dev)) {
            dessiner_points(dev, d, p->points, p->nb_points, 1);
            ID3DXSprite_End(g_sprite);
        }
    }
    g_voile = 1;
}

/* Messages d'exemple pendant qu'on règle les messages : un de chaque sorte, moins ceux que le joueur a coupés. */
static Message g_exemples[MAX_VISIBLES];
static int g_nb_exemples;
static void preparer_exemples(DWORD maintenant)
{
    static const char *const cles[5] = { "ex_recu", "ex_envoye", "ex_trouve", "ex_joueur", "ex_mort" };
    int i;
    g_nb_exemples = 0;
    for (i = 0; i < 5 && g_nb_exemples < g_nombres[g_reglages[R_NOMBRE]]; i++) {
        Message *m = &g_exemples[g_nb_exemples];
        lire_balises(interface_texte(cles[i]), m);
        if (!m->nb_brut || !message_voulu(m)) continue;
        m->debut = maintenant - 10000;                       /* déjà en place, sans glisser */
        m->y = (float)g_nb_exemples++;
    }
}
/* Place et transparence d'un message (ou du nom de la pièce) à cet instant. */
typedef struct { float x, y, l, h, a; } Place;
static Place place_message(const D3DSURFACE_DESC *d, const Message *m, DWORD maintenant, int avec_piece)
{
    float marge = d->Height * 0.035f, rembourrage = g_hauteur_ligne * 0.45f;
    float pas = g_hauteur_ligne + rembourrage * 2 + g_hauteur_ligne * 0.25f;
    float entree = lisser((maintenant - m->debut) / (float)ENTREE_MS), glisse = (1 - entree) * g_hauteur_ligne * 1.5f;
    int coin = m == &g_piece ? 1 : g_reglages[R_COIN];
    Place p;
    p.l = m->largeur + rembourrage * 2.6f;
    p.h = g_hauteur_ligne + rembourrage * 2;
    p.a = entree * (m->fin ? 1 - lisser((maintenant - m->fin) / (float)SORTIE_MS) : 1);
    p.x = m == &g_piece ? d->Width - marge - p.l : coin & 1 ? d->Width - marge - p.l + glisse : marge - glisse;
    p.y = coin & 2 ? d->Height - marge - p.h - m->y * pas : marge + (m->y + (coin == 1 && m != &g_piece && avec_piece)) * pas;
    return p;
}

static void dessiner(IDirect3DDevice9 *dev)
{
    PointCarte points[MAX_POINTS];
    static LigneListe liste[MAX_POINTS];
    WCHAR titre[96] = L"";
    int nb_points = g_points ? g_points(points, MAX_POINTS) : 0;
    int nb_liste = g_liste ? g_liste(liste, MAX_POINTS, titre, 95) : -1;
    static CaseGrille grille[MAX_GRILLE];
    static PlanPiece plan;
    int nb_grille = -1, nb_plan = 0;
    IDirect3DSurface9 *arriere = NULL, *ancienne = NULL;
    D3DSURFACE_DESC desc;
    DWORD maintenant = GetTickCount(), dt;
    Message *gauche = g_visibles;
    float rembourrage, haut = 0;
    int i, nb, nb_messages, piece, exemples;

    dt = g_derniere_image ? maintenant - g_derniere_image : 16;
    g_derniere_image = maintenant;
    menu_tour(maintenant);
    exemples = menu_exemples();
    if (g_menu_ouvert && !g_placement && menu_a_gauche() == g_reglages[R_COTE]) nb_liste = -1;      /* elle dépasserait sous le panneau */
    {                                                /* placement « à droite » ou « à gauche » : pas sous le panneau */
        int cache = g_menu_ouvert && !g_placement && menu_a_gauche() == g_reglages[R_GRILLE_COTE];
        if (g_grille_objets && !cache) nb_grille = g_grille_objets(grille, MAX_GRILLE);
        if (g_plan_piece && (!cache || g_reglages[R_PLAN_COTE])) nb_plan = g_plan_piece(&plan);
    }
    if (exemples) {                                  /* les vrais messages attendent la fin des réglages */
        for (i = 0; i < g_nb_visibles; i++) {
            g_visibles[i].debut += dt;
            if (g_visibles[i].fin) g_visibles[i].fin += dt;
        }
        preparer_exemples(maintenant);
        gauche = g_exemples;
        nb_messages = g_nb_exemples;
    } else nb_messages = animer(maintenant);
    if (g_menu_refait) {
        g_menu_refait = 0;
        for (i = 0; i < g_nb_visibles; i++) g_visibles[i].largeur = -1;
        g_piece.largeur = -1;
    }
    if (dt > 100) dt = 100;
    piece = lire_piece(maintenant);
    nb = nb_messages + piece;            /* messages, plus le nom de la pièce s'il y en a un (le dernier) */
    if (!nb && !nb_points && nb_liste < 0 && nb_grille <= 0 && !nb_plan && !g_menu_ouvert) return;

    if (FAILED(IDirect3DDevice9_GetBackBuffer(dev, 0, 0, D3DBACKBUFFER_TYPE_MONO, &arriere))) return;
    IDirect3DSurface9_GetDesc(arriere, &desc);
    if (!preparer(dev, desc.Height)) {
        IDirect3DSurface9_Release(arriere);
        return;
    }
    if (!g_premier_dessin) {
        g_premier_dessin = 1;
        if (g_noter) g_noter("Messages en jeu : premier affichage (%ux%u, police %d px).", desc.Width, desc.Height,
                             g_hauteur_ligne);
    }

    IDirect3DStateBlock9_Capture(g_etat);
    IDirect3DDevice9_GetRenderTarget(dev, 0, &ancienne);
    IDirect3DDevice9_SetRenderTarget(dev, 0, arriere);       /* remet aussi la zone d'affichage à tout l'écran */
    rembourrage = g_hauteur_ligne * 0.45f;

    if (SUCCEEDED(IDirect3DDevice9_BeginScene(dev))) {
        /* positions : chaque message glisse vers son rang */
        for (i = 0; i < nb_messages; i++) {
            float k = dt * 0.012f;
            if (k > 1) k = 1;
            gauche[i].y += ((float)i - gauche[i].y) * k;
            if (gauche[i].largeur < 0) mesurer(&gauche[i]);
        }
        if (piece && g_piece.largeur < 0) mesurer(&g_piece);
        for (i = 0; i < nb; i++) {
            Message *m = i < nb_messages ? &gauche[i] : &g_piece;
            Place p = place_message(&desc, m, maintenant, piece);
            int droite = m == &g_piece || (g_reglages[R_COIN] & 1), bas = m != &g_piece && (g_reglages[R_COIN] & 2);
            if (!bas && droite == !g_reglages[R_COTE] && p.y + p.h * 1.15f > haut) haut = p.y + p.h * 1.15f;
        }
        nb_plan = nb_plan && g_plans;
        if (nb_grille > 0 || nb_plan || g_placement) dessiner_grille(dev, &desc, grille, nb_grille, nb_plan ? &plan : NULL);
        /* cadres */
        etat_pour_rectangles(dev);
        dessiner_points(dev, &desc, points, nb_points, 0);
        if (nb_liste >= 0) dessiner_liste(dev, &desc, liste, nb_liste, titre, haut, 0);
        for (i = 0; i < nb && g_reglages[R_FOND]; i++) {
            Message *m = i < nb_messages ? &gauche[i] : &g_piece;
            Place p = place_message(&desc, m, maintenant, piece);
            rectangle(dev, p.x, p.y, p.l, p.h, ((DWORD)(p.a * g_fonds[g_reglages[R_FOND]]) << 24) | 0x0A0A0E);
            rectangle(dev, p.x, p.y, g_hauteur_ligne * 0.16f, p.h, ((DWORD)(p.a * 0xFF) << 24) | g_couleurs[m->accent]);
        }
        /* textes */
        if (debut_textes(dev)) {
            dessiner_points(dev, &desc, points, nb_points, 1);
            if (nb_liste >= 0) dessiner_liste(dev, &desc, liste, nb_liste, titre, haut, 1);
            for (i = 0; i < nb; i++) {
                Message *m = i < nb_messages ? &gauche[i] : &g_piece;
                Place p = place_message(&desc, m, maintenant, piece);
                float x = p.x + rembourrage * 1.6f, y = p.y + rembourrage;
                int s, ombre = g_hauteur_ligne / 14 + 1;
                for (s = 0; s < m->nb; s++) {
                    if (m->seg[s].icone) {
                        if (g_icones) icone(x, y + (g_hauteur_ligne - g_taille_icone) / 2.0f, (float)g_taille_icone, m->seg[s].icone,
                                            ((DWORD)(p.a * 0xFF) << 24) | 0xFFFFFF);
                    } else {
                        RECT r = { (LONG)x, (LONG)y, (LONG)x + m->seg[s].largeur + 50, (LONG)y + g_hauteur_ligne * 2 };
                        RECT o = { r.left + ombre, r.top + ombre, r.right + ombre, r.bottom + ombre };
                        ID3DXFont_DrawTextW(g_police, g_sprite, m->seg[s].texte, -1, &o, DT_LEFT | DT_TOP | DT_NOCLIP |
                                            DT_SINGLELINE, (DWORD)(p.a * 0xC0) << 24);
                        ID3DXFont_DrawTextW(g_police, g_sprite, m->seg[s].texte, -1, &r, DT_LEFT | DT_TOP | DT_NOCLIP |
                                            DT_SINGLELINE, ((DWORD)(p.a * 0xFF) << 24) | g_couleurs[m->seg[s].couleur]);
                    }
                    x += m->seg[s].largeur;
                }
            }
            ID3DXSprite_End(g_sprite);
        }
        if (g_menu_ouvert) {                         /* le menu, par-dessus tout */
            etat_pour_rectangles(dev);
            if (g_placement) placement_dessiner(dev, &desc, 0);
            else menu_dessiner(dev, &desc, maintenant, 0);
            if (debut_textes(dev)) {
                if (g_placement) placement_dessiner(dev, &desc, 1);
                else menu_dessiner(dev, &desc, maintenant, 1);
                ID3DXSprite_End(g_sprite);
            }
        }
        IDirect3DDevice9_EndScene(dev);
    }

    IDirect3DDevice9_SetRenderTarget(dev, 0, ancienne);
    IDirect3DStateBlock9_Apply(g_etat);
    if (ancienne) IDirect3DSurface9_Release(ancienne);
    IDirect3DSurface9_Release(arriere);
}

/* ------------------------------------------------- remplacement de Present / Reset */

/* Sous Windows, d3d9.dll n'a pas UNE table de fonctions mais plusieurs, selon la façon dont l'appareil a été créé
 * (multi-thread, « pur », traitement des sommets…) : 1er essai du 07/12/2026, branché sur la table d'un appareil
 * simple, 0 appel du jeu. On crée donc un appareil jetable de chaque sorte et on branche chaque table trouvée ; chaque
 * table garde sa propre fonction d'origine. */
/* Plantage chez Arver (19/12/2026) : le BhdTool (dinput8.dll) détourne EndScene en réécrivant le début de la fonction
 * que donne la table de l'appareil, et il en recopie TOUJOURS 7 octets, même au milieu d'une instruction (fait pour le
 * début d'EndScene de d3d9.dll : mov edi,edi ; push ebp ; mov ebp,esp ; push xx). Quand notre DLL s'est branchée
 * avant lui (selon la vitesse du PC), il détournait notre mon_fin_scene et coupait « mov ecx,[adresse] » -> plantage
 * au premier EndScene. Corrections : on ne touche plus à EndScene (il ne servait qu'à compter) ; Present et Reset
 * passent par une entrée dont les 7 premiers octets sont des instructions entières sans adresse, puis un saut vers la
 * vraie fonction : n'importe quel outil de détournement peut les recopier. */
#define ENTREE(nom, octets) \
    __asm__(".text\n\t.p2align 4\n_" #nom "_entree@" #octets ":\n\t" \
            "movl %edi, %edi\n\tpushl %ebp\n\tmovl %esp, %ebp\n\tpopl %ebp\n\tnop\n\tjmp _" #nom "@" #octets "\n")
typedef HRESULT (WINAPI *T_Present)(IDirect3DDevice9 *, const RECT *, const RECT *, HWND, const RGNDATA *);
typedef HRESULT (WINAPI *T_Reset)(IDirect3DDevice9 *, D3DPRESENT_PARAMETERS *);
typedef HRESULT (WINAPI *T_EndScene)(IDirect3DDevice9 *);
#define MAX_TABLES 8
typedef struct {
    void          **table;
    T_Present       present;
    T_Reset         reset;
    T_EndScene      fin_scene;
} TableAppareil;
static TableAppareil g_tables[MAX_TABLES];
static int           g_nb_tables;
static volatile LONG g_nb_present, g_nb_fin_scene;
static IDirect3DDevice9 *volatile g_appareil_jeu;   /* appareil du jeu (seul endroit où l'on dessine) */

static TableAppareil *table_de(void *objet)
{
    void **t = *(void ***)objet;
    int i;
    for (i = 0; i < g_nb_tables; i++) if (g_tables[i].table == t) return &g_tables[i];
    /* table inconnue : copie faite par d3d9.dll APRÈS notre branchement (nouvel appareil). Toutes les tables
     * branchées ont les mêmes fonctions d'origine (vérifié au branchement) : la première convient. */
    return g_nb_tables ? &g_tables[0] : NULL;
}

/* Limite d'images par seconde (LimiteImages dans randomizer.ini, 22/12/2026 : 90 pour l'écran du Steam Deck OLED). Le jeu
 * ne connaît que 30, 60 et « variable » (120 au plus) : en « variable », on attend ici, juste avant chaque Present, l'heure
 * de l'image suivante. Attente en deux temps : Sleep tant qu'il reste plus de 2 ms, puis boucle courte (Sleep seul
 * n'est pas assez précis). Un retard de plus d'une image n'est jamais rattrapé (pas de rafale après un chargement). */
static volatile LONG g_limite_ips;

static void attendre_image(void)
{
    static LARGE_INTEGER freq;
    static LONGLONG prochaine;
    LARGE_INTEGER t;
    LONGLONG duree;
    LONG ips = g_limite_ips;
    if (ips <= 0) return;
    if (!freq.QuadPart) QueryPerformanceFrequency(&freq);
    duree = freq.QuadPart / ips;
    QueryPerformanceCounter(&t);
    if (!prochaine || t.QuadPart - prochaine > duree || prochaine - t.QuadPart > 2 * duree) prochaine = t.QuadPart;
    while (t.QuadPart < prochaine) {
        LONGLONG ms = (prochaine - t.QuadPart) * 1000 / freq.QuadPart;
        if (ms > 2) Sleep((DWORD)(ms - 2));
        else YieldProcessor();
        QueryPerformanceCounter(&t);
    }
    prochaine += duree;
}

/* ips : 0 = pas de limite. À appeler une fois, avant messages_demarrer. */
void messages_limiter_images(int ips)
{
    HMODULE winmm = ips > 0 ? LoadLibraryA("winmm.dll") : NULL;
    if (winmm) {                                    /* Sleep précis à 1 ms (15 ms sinon) */
        UINT (WINAPI *debut)(UINT) = (UINT (WINAPI *)(UINT))GetProcAddress(winmm, "timeBeginPeriod");
        if (debut) debut(1);
    }
    g_limite_ips = ips;
}

/* Saccades (Jojo, 31/12/2026) : temps entre deux images, pour savoir si elles viennent du jeu, de notre dessin ou de l'écran.
 * Une ligne par minute au plus dans le journal, seulement s'il y a eu des arrêts. Au-delà de 1,5 s : un chargement, pas compté. */
static struct { DWORD images, longs, gros, pire, dessin; } g_fluidite;     /* pire, dessin : microsecondes */
static LARGE_INTEGER g_qpc_freq, g_qpc_image;
static DWORD microsecondes(LONGLONG t) { return (DWORD)(t * 1000000 / g_qpc_freq.QuadPart); }
static void mesurer_image(LARGE_INTEGER debut, LARGE_INTEGER fin)
{
    static DWORD depuis;
    DWORD t = GetTickCount(), n, d = microsecondes(fin.QuadPart - debut.QuadPart);
    if (g_qpc_image.QuadPart && debut.QuadPart - g_qpc_image.QuadPart < g_qpc_freq.QuadPart * 3 / 2) {
        n = microsecondes(debut.QuadPart - g_qpc_image.QuadPart);
        g_fluidite.images++;
        if (n > 25000) g_fluidite.longs++;
        if (n > 60000) g_fluidite.gros++;
        if (n > g_fluidite.pire) g_fluidite.pire = n;
    }
    if (d > g_fluidite.dessin) g_fluidite.dessin = d;
    g_qpc_image = debut;
    if (!depuis) depuis = t;
    if (t - depuis < 60000) return;
    if (g_fluidite.longs && g_noter)
        g_noter("Fluidite : %lu images en %lu s ; %lu de plus de 25 ms, dont %lu de plus de 60 ms ; la plus longue %.1f ms ; notre dessin : %.1f ms au plus.",
                (unsigned long)g_fluidite.images, (unsigned long)(t - depuis) / 1000, (unsigned long)g_fluidite.longs,
                (unsigned long)g_fluidite.gros, g_fluidite.pire / 1000.0, g_fluidite.dessin / 1000.0);
    memset(&g_fluidite, 0, sizeof g_fluidite);
    depuis = t;
}

static HRESULT WINAPI __attribute__((used, noinline)) mon_present(IDirect3DDevice9 *dev, const RECT *a, const RECT *b, HWND c, const RGNDATA *d)
{
    TableAppareil *t = table_de(dev);
    HRESULT r;
    if (!t) return D3DERR_INVALIDCALL;      /* impossible : la fonction n'est branchée que dans nos tables */
    InterlockedIncrement(&g_nb_present);
    if (dev == g_appareil_jeu) {
        static UINT largeur_notee, hauteur_notee;   /* taille de l'image du jeu, notée à chaque changement */
        IDirect3DSurface9 *arriere = NULL;
        D3DSURFACE_DESC desc;
        LARGE_INTEGER avant, apres;
        if (SUCCEEDED(IDirect3DDevice9_GetBackBuffer(dev, 0, 0, D3DBACKBUFFER_TYPE_MONO, &arriere)) && arriere) {
            if (SUCCEEDED(IDirect3DSurface9_GetDesc(arriere, &desc)) &&
                (desc.Width != largeur_notee || desc.Height != hauteur_notee)) {
                largeur_notee = desc.Width;
                hauteur_notee = desc.Height;
                if (g_noter) g_noter("Image du jeu : %ux%u.", desc.Width, desc.Height);
            }
            IDirect3DSurface9_Release(arriere);
        }
        if (!g_qpc_freq.QuadPart) QueryPerformanceFrequency(&g_qpc_freq);
        QueryPerformanceCounter(&avant);
        dessiner(dev);                               /* le modèle branché sert aussi aux autres appareils : pas chez eux */
        QueryPerformanceCounter(&apres);
        mesurer_image(avant, apres);
        attendre_image();
    }
    r = t->present(dev, a, b, c, d);
    return r;
}

static HRESULT WINAPI __attribute__((used, noinline)) mon_reset(IDirect3DDevice9 *dev, D3DPRESENT_PARAMETERS *pp)
{
    TableAppareil *t = table_de(dev);
    HRESULT r;
    if (!t) return D3DERR_INVALIDCALL;
    if (dev == g_appareil) liberer();   /* la police et l'état sauvegardé ne survivent pas à Reset */
    r = t->reset(dev, pp);
    if (g_noter) g_noter("Messages en jeu : Reset de l'appareil (%ux%u) -> %08lX.", pp ? pp->BackBufferWidth : 0,
                         pp ? pp->BackBufferHeight : 0, (unsigned long)r);
    return r;
}

/* entrées détournables (voir plus haut) : ce sont elles qu'on met dans les tables */
ENTREE(mon_present, 20);
ENTREE(mon_reset, 8);
HRESULT WINAPI mon_present_entree(IDirect3DDevice9 *, const RECT *, const RECT *, HWND, const RGNDATA *);
HRESULT WINAPI mon_reset_entree(IDirect3DDevice9 *, D3DPRESENT_PARAMETERS *);

static void *remplacer(void **table, int index, void *nouvelle)
{
    DWORD protection, inutile;
    void *ancienne;
    if (!VirtualProtect(&table[index], sizeof(void *), PAGE_READWRITE, &protection)) return NULL;
    ancienne = InterlockedExchangePointer(&table[index], nouvelle);
    VirtualProtect(&table[index], sizeof(void *), protection, &inutile);
    return ancienne;
}

/* Où trouver l'appareil du jeu (essais du 07/12/2026).
 *   1. Branchement sur la table d'appareils d'essai : 0 appel. Sous Windows 11, chaque appareil reçoit sa PROPRE copie
 *      de la table (bloc du tas : [table d'origine de d3d9.dll] puis les fonctions copiées) ; on branchait des copies
 *      jetables.
 *   2. L'overlay Steam modifie le code de Present / Reset (et le BHD tool celui de EndScene), pas les tables : on peut
 *      donc brancher la table de l'appareil du jeu sans rien casser, chacun reste appelé dans l'ordre.
 *   3. L'objet de rendu du jeu est en [bhd.exe+95A048] (lu à 396 endroits du code) et son appareil Direct3D en
 *      [objet+0x98] (le jeu appelle Present sur [esi+0x98] en bhd.exe+3BC5A9 et 3C19F1). On lit l'appareil là et on ne
 *      branche QUE sa table. Adresses valables pour le bhd.exe Steam de 9 640 360 octets.
 *      (Essai précédent, raté : des adresses trouvées dans le tas, pas dans bhd.exe.) */
#define ADR_RENDU        (0x400000u + 0x95A048u)
#define DECALAGE_APPAREIL 0x98u

static int lisible_ici(const void *adr, SIZE_T taille, int ecriture)
{
    MEMORY_BASIC_INFORMATION mbi;
    DWORD prot;
    if (!VirtualQuery(adr, &mbi, sizeof mbi) || mbi.State != MEM_COMMIT) return 0;
    if ((BYTE *)adr + taille > (BYTE *)mbi.BaseAddress + mbi.RegionSize) return 0;
    prot = mbi.Protect & 0xFF;
    if (ecriture) return prot == PAGE_READWRITE || prot == PAGE_EXECUTE_READWRITE;
    return prot == PAGE_READONLY || prot == PAGE_READWRITE || prot == PAGE_EXECUTE_READ ||
           prot == PAGE_EXECUTE_READWRITE || prot == PAGE_WRITECOPY;
}

static int dans_d3d9(const void *f)
{
    BYTE *debut = (BYTE *)g_d3d9;
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(debut + ((IMAGE_DOS_HEADER *)debut)->e_lfanew);
    return (BYTE *)f >= debut && (BYTE *)f < debut + nt->OptionalHeader.SizeOfImage;
}

/* Met nos fonctions dans la table (si elles n'y sont pas déjà). Les fonctions d'origine sont gardées par table. */
static void brancher_table(void **table, const char *nom)
{
    static const int indices[2] = { 16, 17 };
    void *notres[2];
    TableAppareil *t = NULL;
    int i, faits = 0;
    static int rebranchements;

    notres[0] = (void *)mon_reset_entree;
    notres[1] = (void *)mon_present_entree;
    for (i = 0; i < g_nb_tables; i++) if (g_tables[i].table == table) t = &g_tables[i];
    if (t && table[16] == notres[0] && table[17] == notres[1]) return;   /* cas courant */
    if (!t) {
        if (g_nb_tables == MAX_TABLES) return;
        t = &g_tables[g_nb_tables];
        t->table = table;
        /* fonctions d'origine ; si la table contient déjà les nôtres (recopie d'un modèle branché), celles du modèle */
        t->reset = table[16] != notres[0] ? (T_Reset)table[16] : g_nb_tables ? g_tables[0].reset : NULL;
        t->present = table[17] != notres[1] ? (T_Present)table[17] : g_nb_tables ? g_tables[0].present : NULL;
        if (!t->reset || !t->present) return;
        g_nb_tables++;                  /* visible AVANT le branchement : nos fonctions la trouvent toujours */
    } else {
        /* table remise d'origine par quelqu'un : on reprend ses valeurs actuelles comme fonctions d'origine */
        if (table[16] != notres[0]) t->reset = (T_Reset)table[16];
        if (table[17] != notres[1]) t->present = (T_Present)table[17];
    }
    for (i = 0; i < 2; i++)
        if (table[indices[i]] != notres[i] && remplacer(table, indices[i], notres[i])) faits++;
    if (faits && g_noter) {
        if (t == &g_tables[g_nb_tables - 1] && rebranchements == 0 && faits == 2)
            g_noter("Messages en jeu : %s %p branchee (Present / Reset).", nom, (void *)table);
        else if (++rebranchements <= 5)
            g_noter("Messages en jeu : %s %p rebranchee (%d fonction(s) remise(s) d'origine).", nom, (void *)table,
                    faits);
    }
}

/* Appelé 4 fois par seconde : trouve l'appareil du jeu et vérifie que nos fonctions sont toujours en place. */
static void brancher_jeu(void)
{
    IDirect3DDevice9 *dev = NULL;
    void **table;
    if (lisible_ici((void *)ADR_RENDU, 4, 0)) {
        BYTE *rendu = *(BYTE **)ADR_RENDU;
        IDirect3DDevice9 *candidat;
        if (rendu && lisible_ici(rendu + DECALAGE_APPAREIL, 4, 0) &&
            (candidat = *(IDirect3DDevice9 **)(rendu + DECALAGE_APPAREIL)) != NULL && lisible_ici(candidat, 4, 0)) {
            table = *(void ***)candidat;
            /* une vraie table d'appareil : Reset, Present et EndScene sont dans d3d9.dll (ou déjà à nous) */
            if (lisible_ici(table, 43 * sizeof(void *), 0) &&
                (dans_d3d9(table[16]) || table[16] == (void *)mon_reset_entree) &&
                (dans_d3d9(table[17]) || table[17] == (void *)mon_present_entree) &&
                dans_d3d9(table[42]))
                dev = candidat;
        }
    }
    if (!dev) return;
    table = *(void ***)dev;
    if (dev != g_appareil_jeu) {
        g_appareil_jeu = dev;
        if (g_noter) g_noter("Messages en jeu : appareil du jeu %p (table %p).", (void *)dev, (void *)table);
    }
    brancher_table(table, "copie de l'appareil");
    /* d3d9.dll recopie la table de l'appareil depuis son modèle (rangé juste avant la copie, essai du 07/12/2026 :
     * branchement effacé après une image) : on branche aussi le modèle, pour que chaque recopie garde nos fonctions. */
    if (lisible_ici(table - 1, 4, 0)) {
        void **modele = (void **)table[-1];
        if (dans_d3d9(modele) && lisible_ici(modele, 43 * sizeof(void *), 0) &&
            (dans_d3d9(modele[16]) || modele[16] == (void *)mon_reset_entree) &&
            (dans_d3d9(modele[17]) || modele[17] == (void *)mon_present_entree) &&
            dans_d3d9(modele[42]))
            brancher_table(modele, "modele dans d3d9.dll");
    }
}

/* Appelé une fois, quand la fenêtre du jeu existe. dossier = dossier du jeu (avec la barre finale). */
int messages_demarrer(const char *dossier, FonctionJournal noter)
{
    HMODULE d3dx;

    g_noter = noter;
    InitializeCriticalSection(&g_verrou);
    g_pret = 1;
    _snprintf(g_fichier, MAX_PATH, "%srandomizer_messages.txt", dossier);

    g_d3d9 = GetModuleHandleA("d3d9.dll");
    d3dx = GetModuleHandleA("d3dx9_43.dll");
    if (!d3dx) d3dx = LoadLibraryA("d3dx9_43.dll");
    if (!g_d3d9 || !d3dx) {
        noter("Messages en jeu : d3d9.dll ou d3dx9_43.dll introuvable, pas d'affichage.");
        return 0;
    }
    g_creer_police = (T_CreerPolice)GetProcAddress(d3dx, "D3DXCreateFontW");
    g_creer_sprite = (T_CreerSprite)GetProcAddress(d3dx, "D3DXCreateSprite");
    g_creer_texture = (T_CreerTexture)GetProcAddress(d3dx, "D3DXCreateTextureFromFileExW");
    MultiByteToWideChar(CP_ACP, 0, dossier, -1, g_chemin_icones, MAX_PATH - 24);
    wcscat(g_chemin_icones, L"randomizer_icones.png");
    MultiByteToWideChar(CP_ACP, 0, dossier, -1, g_chemin_plans, MAX_PATH - 24);
    wcscat(g_chemin_plans, L"randomizer_plans.dds");
    if (!g_creer_police || !g_creer_sprite) {
        noter("Messages en jeu : fonctions de d3dx9_43.dll introuvables, pas d'affichage.");
        g_d3d9 = NULL;
        return 0;
    }
    brancher_jeu();
    if (!g_appareil_jeu) noter("Messages en jeu : appareil du jeu pas encore cree, nouvel essai 4 fois par seconde.");
    return 1;
}

/* Pour le journal : le jeu passe-t-il bien par nos fonctions ? */
void messages_bilan(LONG *present, LONG *present_chaine, LONG *fin_scene)
{
    *present = g_nb_present;
    *present_chaine = 0;
    *fin_scene = g_nb_fin_scene;
}
