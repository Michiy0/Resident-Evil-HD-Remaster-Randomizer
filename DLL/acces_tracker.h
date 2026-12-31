/* acces_tracker.h : accès aux lieux, pour les couleurs du tracker (31/12/2026, idée de Jojo). Inclus par randomizer.c.
 *
 * Peut-on atteindre ce lieu maintenant, avec ce qui a déjà été trouvé ? Même logique que le générateur, dans le petit format
 * expliqué dans Randomizer/acces_tracker.py : tables de la DLL (acces_carte.h, portes d'origine) ou lignes « acces = » de la seed
 * (portes mélangées). Recalculé 4 fois par seconde dans la surveillance ; le dessin ne fait que lire g_acces_lieu.
 * Une pièce déjà visitée compte comme atteinte ; une vieille clé ne compte que si on en porte encore une. */
#include "acces_carte.h"

#define ACC_NOMS   500                      /* pièces et jetons qui ne sont pas des numéros d'objet */
#define ACC_ALT    4
#define ACC_BESOIN 10
typedef struct { short jeton[ACC_ALT][ACC_BESOIN]; BYTE nombre[ACC_ALT][ACC_BESOIN], nb[ACC_ALT], nb_alt; } Forme;     /* nb_alt = 0 : rien */
typedef struct { char genre; short a, b; Forme f; } Acces;                  /* P : a -> b ; J : en a, jeton b */
static char   g_acc_noms[ACC_NOMS][20];
static int    g_acc_nb_noms, g_acc_nb, g_acc_depart = -1;
static Acces *g_acc;
static struct { short region; BYTE risque, connu; Forme f; } *g_acc_lieux;      /* un par lieu de g_lieux_carte */
static BYTE   g_acces_lieu[NB_LIEUX_CARTE];
static volatile LONG g_acces_pret;

static int acces_lieu(int i) { return g_acces_pret ? g_acces_lieu[i] : A_INCONNU; }

/* Numéro d'un jeton ou d'une pièce : 1 à 255 = objet du jeu, 256 et plus = nom. -1 : trop de noms. */
static int acc_nom(const char *s)
{
    int i;
    for (i = 0; i < g_acc_nb_noms; i++) if (!strcmp(g_acc_noms[i], s)) return 256 + i;
    if (i >= ACC_NOMS) return -1;
    lstrcpynA(g_acc_noms[i], s, sizeof g_acc_noms[i]);
    g_acc_nb_noms++;
    return 256 + i;
}

static int acc_jeton(const char *s)
{
    int n = atoi(s);
    if (!strncmp(s, "vu_", 3)) return acc_nom(s + 3);
    if (strspn(s, "0123456789") == strlen(s) && n > 0) {
        char nom[12];
        if (n < 256) return n;
        _snprintf(nom, sizeof nom, "#%d", n);         /* jeton 302 (casier) : pas la pièce 302 */
        return acc_nom(nom);
    }
    return acc_nom(s);
}

static int acc_forme(char *s, Forme *f)               /* 0 : illisible */
{
    char *alt, *suite_a, *b, *suite_b;
    memset(f, 0, sizeof *f);
    if (!strcmp(s, "-")) return 1;
    for (alt = strtok_r(s, "|", &suite_a); alt; alt = strtok_r(NULL, "|", &suite_a)) {
        int k = f->nb_alt, j;
        if (k >= ACC_ALT) return 0;
        for (b = strtok_r(alt, "&", &suite_b); b; b = strtok_r(NULL, "&", &suite_b)) {
            char *fois = strchr(b, '*');
            if (f->nb[k] >= ACC_BESOIN) return 0;
            if (fois) *fois++ = 0;
            if ((j = acc_jeton(b)) < 0) return 0;
            f->jeton[k][f->nb[k]] = (short)j;
            f->nombre[k][f->nb[k]++] = (BYTE)(fois ? atoi(fois) : 1);
        }
        f->nb_alt++;
    }
    return f->nb_alt > 0;
}

static int acc_ligne(const char *texte)
{
    char l[400], *m[8], *suite, *p;
    int n = 0, i;
    lstrcpynA(l, texte, sizeof l);
    for (p = strtok_r(l, " ", &suite); p && n < 8; p = strtok_r(NULL, " ", &suite)) m[n++] = p;
    if (n == 2 && m[0][0] == 'D') return (g_acc_depart = acc_nom(m[1])) > 0;
    if (n == 4 && (m[0][0] == 'P' || m[0][0] == 'J')) {
        Acces *a = &g_acc[g_acc_nb];
        int x = acc_nom(m[1]), y = m[0][0] == 'P' ? acc_nom(m[2]) : acc_jeton(m[2]);
        if (x < 0 || y < 0 || !acc_forme(m[3], &a->f)) return 0;
        a->genre = m[0][0];
        a->a = (short)x;
        a->b = (short)y;
        g_acc_nb++;
        return 1;
    }
    if (n == 7 && m[0][0] == 'L') {
        DWORD piece = strtoul(m[1], NULL, 16), e = strtoul(m[2], NULL, 16), objet = strtoul(m[3], NULL, 10);
        int region = acc_nom(m[4]);
        Forme f;
        if (region < 0 || !acc_forme(m[6], &f)) return 0;
        for (i = 0; i < NB_LIEUX_CARTE; i++) {
            const LieuCarte *c = &g_lieux_carte[i];
            if (c->piece != piece || c->ancien != objet || (e && c->empreinte0 && c->empreinte0 != e)) continue;
            g_acc_lieux[i].region = (short)region;
            g_acc_lieux[i].risque = m[5][0] == '1';
            g_acc_lieux[i].connu = 1;
            g_acc_lieux[i].f = f;
        }
        return 1;
    }
    return 0;
}

static void acces_charger(int perso)
{
    const char *const *t = g_nb_acces_seed ? (const char *const *)g_acces_seed : perso ? g_acces_jill : g_acces_chris;
    int i, mauvaises = 0, connus = 0;
    g_acces_pret = 0;
    g_acc_nb = g_acc_nb_noms = 0;
    g_acc_depart = -1;
    if (g_nb_portes_seed && !g_nb_acces_seed) {
        journal("Tracker : seed a portes melangees sans la logique d'acces (ancienne appli) : couleurs selon le type d'objet.");
        return;
    }
    if (!g_acc) g_acc = calloc(MAX_LOGIQUE, sizeof *g_acc);
    if (!g_acc_lieux) g_acc_lieux = calloc(NB_LIEUX_CARTE, sizeof *g_acc_lieux);
    if (!g_acc || !g_acc_lieux) return;
    memset(g_acc_lieux, 0, NB_LIEUX_CARTE * sizeof *g_acc_lieux);
    for (; *t && g_acc_nb < MAX_LOGIQUE; t++) if (!acc_ligne(*t)) mauvaises++;
    for (i = 0; i < NB_LIEUX_CARTE; i++) {
        char nom[8];
        if (g_acc_lieux[i].connu) { connus++; continue; }
        _snprintf(nom, sizeof nom, "%x", g_lieux_carte[i].piece);           /* pas dans nos relevés : dès que la pièce est atteinte */
        g_acc_lieux[i].region = (short)acc_nom(nom);
    }
    journal("Tracker : acces des lieux, %d passage(s) et enigme(s), %d lieu(x) connu(s) sur %d, %d ligne(s) illisible(s)%s.", g_acc_nb, connus,
            NB_LIEUX_CARTE, mauvaises, g_nb_acces_seed ? " (portes de la seed)" : "");
    if (g_acc_depart < 0) g_acc_nb = 0;
}

static int acc_remplie(const Forme *f, const BYTE *a)
{
    int k, j;
    if (!f->nb_alt) return 1;
    for (k = 0; k < f->nb_alt; k++) {
        for (j = 0; j < f->nb[k] && a[f->jeton[k][j]] >= f->nombre[k][j]; j++) ;
        if (j == f->nb[k]) return 1;
    }
    return 0;
}

/* pris : exemplaires obtenus de chaque objet (grille_tour), 256 cases. */
static void acces_calculer(const BYTE *pris, int perso, DWORD bloc)
{
    static int charge = -1, couteau;
    static BYTE a[256 + ACC_NOMS], fait[MAX_LOGIQUE];
    DWORD partie, cases[10][2], malle[NB_CASES_MALLE][2];
    int i, encore;
    if (charge != perso) { charge = perso; acces_charger(perso); couteau = acc_nom("couteau"); }
    if (!g_acc_nb || g_acc_depart < 0) return;
    memset(a, 0, sizeof a);
    memset(fait, 0, sizeof fait);
    memcpy(a, pris, 256);
    if (copier(ADR_PTR_PARTIE, &partie, 4) && partie && copier(partie + 0x38, cases, sizeof cases) && copier(partie + 0x88, malle, sizeof malle)) {
        for (i = 0; i < 10; i++) if (cases[i][0] < 256 && !a[cases[i][0]]) a[cases[i][0]] = 1;             /* donné autrement : départ, BhdTool… */
        for (i = 0; i < NB_CASES_MALLE; i++) if (malle[i][0] < 256 && !a[malle[i][0]]) a[malle[i][0]] = 1;
    }
    a[0] = 0;
    a[44] = usages_cle(44) > 0;
    if (couteau > 0) a[couteau] = a[1] || a[2] || a[66];
    a[g_acc_depart] = 1;
    for (i = 0; i < g_acc_nb_noms; i++) {             /* pièces déjà visitées, sauf celles coupées en deux (103 et 103b) */
        const char *n = g_acc_noms[i];
        int j, c;
        if (strlen(n) != 3 || strspn(n, "0123456789abcdef") != 3 || (c = case_carte(strtoul(n, NULL, 16))) < 0) continue;
        if (!drapeau_carte(bloc, DRAPEAUX_VISITES, c)) continue;
        for (j = 0; j < g_acc_nb_noms; j++) if (strlen(g_acc_noms[j]) > 3 && !strncmp(g_acc_noms[j], n, 3)) break;
        if (j == g_acc_nb_noms) a[256 + i] = 1;
    }
    do {
        encore = 0;
        for (i = 0; i < g_acc_nb; i++) {
            const Acces *x = &g_acc[i];
            if (fait[i] || !a[x->a] || (x->genre == 'P' && a[x->b]) || !acc_remplie(&x->f, a)) continue;
            fait[i] = 1;
            if (a[x->b] < 200) a[x->b]++;
            encore = 1;
        }
    } while (encore);
    for (i = 0; i < NB_LIEUX_CARTE; i++) {
        int r = g_acc_lieux[i].region;
        g_acces_lieu[i] = r > 0 && a[r] && acc_remplie(&g_acc_lieux[i].f, a) ? (g_acc_lieux[i].risque ? A_RISQUE : A_OUI) : A_NON;
    }
    g_acces_pret = 1;
}
