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

typedef void (*FonctionJournal)(const char *fmt, ...);
static FonctionJournal g_noter;

/* ------------------------------------------------------------ réglages */

#define MAX_SEGMENTS    12
#define MAX_TEXTE       96      /* caractères par segment */
#define MAX_VISIBLES    5
#define MAX_ATTENTE     64
#define DUREE_MS        7000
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

typedef struct {
    Segment seg[MAX_SEGMENTS];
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
    while (*ligne && m->nb <= MAX_SEGMENTS) {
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
                    if (numero > 0 && numero < 256 && m->nb < MAX_SEGMENTS) {
                        Segment *icone = &m->seg[m->nb++];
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
            if (m->nb == MAX_SEGMENTS) break;
            s = &m->seg[m->nb++];
            s->couleur = couleur;
            n = 0;
        }
        s->texte[n++] = *ligne++;
        s->texte[n] = 0;
    }
    if (m->accent < 0) m->accent = C_TEXTE;
}

void messages_ajouter(const char *utf8)
{
    WCHAR large[MAX_SEGMENTS * MAX_TEXTE];
    Message *m;
    int n = MultiByteToWideChar(CP_UTF8, 0, utf8, -1, large, (int)(sizeof large / sizeof *large) - 1);
    if (n <= 1) return;
    large[n - 1] = 0;
    EnterCriticalSection(&g_verrou);
    if (g_nb_attente == MAX_ATTENTE) {                  /* trop de messages : on oublie le plus ancien */
        g_debut_attente = (g_debut_attente + 1) % MAX_ATTENTE;
        g_nb_attente--;
    }
    m = &g_attente[(g_debut_attente + g_nb_attente) % MAX_ATTENTE];
    lire_balises(large, m);
    if (m->nb) g_nb_attente++;
    LeaveCriticalSection(&g_verrou);
}

static int prendre_message(Message *m)
{
    int ok = 0;
    EnterCriticalSection(&g_verrou);
    if (g_nb_attente) {
        *m = g_attente[g_debut_attente];
        g_debut_attente = (g_debut_attente + 1) % MAX_ATTENTE;
        g_nb_attente--;
        ok = 1;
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
static ID3DXSprite         *g_sprite;
static IDirect3DStateBlock9 *g_etat;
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
    if (g_etat)   { IDirect3DStateBlock9_Release(g_etat); g_etat = NULL; }
    if (g_icones) { IDirect3DTexture9_Release(g_icones); g_icones = NULL; }
    g_appareil = NULL;
}

static int preparer(IDirect3DDevice9 *dev, UINT hauteur)
{
    int taille;
    if (dev != g_appareil || hauteur != g_hauteur_ecran) {
        liberer();
        g_hauteur_ecran = hauteur;
        taille = (int)(hauteur * 0.027f);               /* ~29 pixels en 1080p */
        if (taille < 14) taille = 14;
        if (FAILED(g_creer_police(dev, taille, 0, FW_SEMIBOLD, 1, FALSE, DEFAULT_CHARSET, OUT_DEFAULT_PRECIS,
                                  ANTIALIASED_QUALITY, DEFAULT_PITCH | FF_DONTCARE, L"Segoe UI", &g_police)) ||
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
static int animer(DWORD maintenant)
{
    int i, j;
    /* retire les messages sortis */
    for (i = j = 0; i < g_nb_visibles; i++)
        if (!(g_visibles[i].fin && maintenant - g_visibles[i].fin >= SORTIE_MS)) g_visibles[j++] = g_visibles[i];
    g_nb_visibles = j;
    /* fin naturelle */
    for (i = 0; i < g_nb_visibles; i++)
        if (!g_visibles[i].fin && maintenant - g_visibles[i].debut >= DUREE_MS) g_visibles[i].fin = maintenant;
    /* place pour les messages en attente : le plus ancien sort plus tôt */
    if (messages_en_attente() && g_nb_visibles == MAX_VISIBLES) {
        for (i = 0; i < g_nb_visibles; i++) if (!g_visibles[i].fin) break;
        if (i < g_nb_visibles && maintenant - g_visibles[i].debut >= MIN_AFFICHE_MS) g_visibles[i].fin = maintenant;
    }
    while (g_nb_visibles < MAX_VISIBLES && prendre_message(&g_visibles[g_nb_visibles])) {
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
    if (!g_d3d9) return;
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
        if (g_piece_nom[0]) wcscpy(g_piece.seg[g_piece.nb++].texte, g_piece_nom);
        if (g_piece_num[0]) {
            g_piece.seg[g_piece.nb].couleur = C_OBJET;
            wcscpy(g_piece.seg[g_piece.nb++].texte, g_piece_num);
        }
        LeaveCriticalSection(&g_verrou);
        g_piece.accent = C_LIEU;
        g_piece.largeur = -1;
        g_piece.debut = maintenant;
    }
    return g_piece.nb > 0;
}

static void dessiner(IDirect3DDevice9 *dev)
{
    IDirect3DSurface9 *arriere = NULL, *ancienne = NULL;
    D3DSURFACE_DESC desc;
    DWORD maintenant = GetTickCount(), dt;
    float marge, pas, rembourrage;
    int i, rang, nb;         /* nb : messages de gauche, plus le nom de la pièce s'il y en a un (le dernier) */

    dt = g_derniere_image ? maintenant - g_derniere_image : 16;
    if (dt > 100) dt = 100;
    g_derniere_image = maintenant;
    animer(maintenant);
    nb = g_nb_visibles + lire_piece(maintenant);
    if (!nb) return;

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

    marge = desc.Height * 0.035f;
    rembourrage = g_hauteur_ligne * 0.45f;
    pas = g_hauteur_ligne + rembourrage * 2 + g_hauteur_ligne * 0.25f;

    if (SUCCEEDED(IDirect3DDevice9_BeginScene(dev))) {
        /* positions : chaque message glisse vers son rang */
        for (i = 0, rang = 0; i < g_nb_visibles; i++) {
            Message *m = &g_visibles[i];
            float k = dt * 0.012f;
            if (k > 1) k = 1;
            m->y += ((float)rang - m->y) * k;
            rang++;
            if (m->largeur < 0) mesurer(m);
        }
        if (nb > g_nb_visibles && g_piece.largeur < 0) mesurer(&g_piece);
        /* cadres */
        etat_pour_rectangles(dev);
        for (i = 0; i < nb; i++) {
            Message *m = i < g_nb_visibles ? &g_visibles[i] : &g_piece;
            float entree = lisser((maintenant - m->debut) / (float)ENTREE_MS);
            float a = entree * (m->fin ? 1 - lisser((maintenant - m->fin) / (float)SORTIE_MS) : 1);
            float x = marge - (1 - entree) * g_hauteur_ligne * 1.5f, y = marge + m->y * pas;
            float l = m->largeur + rembourrage * 2.6f, h = g_hauteur_ligne + rembourrage * 2;
            float barre = g_hauteur_ligne * 0.16f;
            if (m == &g_piece) x = desc.Width - marge - l;
            rectangle(dev, x, y, l, h, ((DWORD)(a * 0xB4) << 24) | 0x0A0A0E);
            rectangle(dev, x, y, barre, h, ((DWORD)(a * 0xFF) << 24) | g_couleurs[m->accent]);
        }
        /* textes */
        if (SUCCEEDED(ID3DXSprite_Begin(g_sprite, D3DXSPRITE_ALPHABLEND))) {
            IDirect3DDevice9_SetSamplerState(dev, 0, D3DSAMP_MINFILTER, D3DTEXF_LINEAR);   /* icônes réduites */
            IDirect3DDevice9_SetSamplerState(dev, 0, D3DSAMP_MAGFILTER, D3DTEXF_LINEAR);
            IDirect3DDevice9_SetSamplerState(dev, 0, D3DSAMP_MIPFILTER, D3DTEXF_LINEAR);
            for (i = 0; i < nb; i++) {
                Message *m = i < g_nb_visibles ? &g_visibles[i] : &g_piece;
                float entree = lisser((maintenant - m->debut) / (float)ENTREE_MS);
                float a = entree * (m->fin ? 1 - lisser((maintenant - m->fin) / (float)SORTIE_MS) : 1);
                float x = marge - (1 - entree) * g_hauteur_ligne * 1.5f + rembourrage * 1.6f;
                float y = marge + m->y * pas + rembourrage;
                int s, ombre = g_hauteur_ligne / 14 + 1;
                if (m == &g_piece) x = desc.Width - marge - m->largeur - rembourrage;     /* cadre + 1,6 rembourrage */
                for (s = 0; s < m->nb; s++) {
                    if (m->seg[s].icone) {
                        if (g_icones) {
                            int n = m->seg[s].icone;
                            RECT source = { (n % COLONNES_ICONES) * CASE_ICONE, (n / COLONNES_ICONES) * CASE_ICONE,
                                            (n % COLONNES_ICONES + 1) * CASE_ICONE, (n / COLONNES_ICONES + 1) * CASE_ICONE };
                            float echelle = g_taille_icone / (float)CASE_ICONE;
                            D3DXMATRIX t;
                            memset(&t, 0, sizeof t);
                            t._11 = t._22 = echelle;
                            t._33 = t._44 = 1;
                            t._41 = (float)(int)x;
                            t._42 = (float)(int)(y + (g_hauteur_ligne - g_taille_icone) / 2.0f);
                            ID3DXSprite_SetTransform(g_sprite, &t);
                            ID3DXSprite_Draw(g_sprite, g_icones, &source, NULL, NULL, ((DWORD)(a * 0xFF) << 24) | 0xFFFFFF);
                            memset(&t, 0, sizeof t);
                            t._11 = t._22 = t._33 = t._44 = 1;
                            ID3DXSprite_SetTransform(g_sprite, &t);      /* le texte n'est pas agrandi */
                        }
                        x += m->seg[s].largeur;
                        continue;
                    }
                    {
                    RECT r = { (LONG)x, (LONG)y, (LONG)x + m->seg[s].largeur + 50, (LONG)y + g_hauteur_ligne * 2 };
                    RECT o = { r.left + ombre, r.top + ombre, r.right + ombre, r.bottom + ombre };
                    ID3DXFont_DrawTextW(g_police, g_sprite, m->seg[s].texte, -1, &o, DT_LEFT | DT_TOP | DT_NOCLIP |
                                        DT_SINGLELINE, (DWORD)(a * 0xC0) << 24);
                    ID3DXFont_DrawTextW(g_police, g_sprite, m->seg[s].texte, -1, &r, DT_LEFT | DT_TOP | DT_NOCLIP |
                                        DT_SINGLELINE, ((DWORD)(a * 0xFF) << 24) | g_couleurs[m->seg[s].couleur]);
                    x += m->seg[s].largeur;
                    }
                }
            }
            ID3DXSprite_End(g_sprite);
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
        if (SUCCEEDED(IDirect3DDevice9_GetBackBuffer(dev, 0, 0, D3DBACKBUFFER_TYPE_MONO, &arriere)) && arriere) {
            if (SUCCEEDED(IDirect3DSurface9_GetDesc(arriere, &desc)) &&
                (desc.Width != largeur_notee || desc.Height != hauteur_notee)) {
                largeur_notee = desc.Width;
                hauteur_notee = desc.Height;
                if (g_noter) g_noter("Image du jeu : %ux%u.", desc.Width, desc.Height);
            }
            IDirect3DSurface9_Release(arriere);
        }
        dessiner(dev);                               /* le modèle branché sert aussi aux autres appareils : pas chez eux */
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
