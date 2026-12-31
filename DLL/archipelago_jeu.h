/* archipelago_jeu.h : page « Archipelago » du menu en jeu (31/12/2026, idée de Jojo et Nefer) : voir l'état, changer l'adresse,
 * le nom ou le mot de passe, se connecter et se déconnecter sans quitter le jeu. Inclus par menu_jeu.h.
 *
 * La connexion est faite par le client de l'appli (client_archipelago.py). On lui écrit un ordre (randomizer_ap_ordre.txt) et on lit
 * son état (randomizer_ap_etat.txt, touché toutes les 3 s : plus vieux que 15 s, il n'y a pas de client). « clé=valeur » par
 * ligne, UTF-8. Pas de client : g_action_client le lance (Windows seulement ; sous Proton, c'est l'option de lancement Steam). */

enum { CH_SERVEUR, CH_JOUEUR, CH_MDP, NB_CHAMPS };
#define MAX_CHAMP 100
static const int g_champ_max[NB_CHAMPS] = { 100 - 1, 32, 64 };
static WCHAR g_champs[NB_CHAMPS][MAX_CHAMP], g_ap_detail[160];
static int   g_champ_change[NB_CHAMPS], g_ap_mdp_connu;
static char  g_ap_statut[24];                   /* vide : pas de client */
static char  g_ap_f_etat[MAX_PATH], g_ap_f_ordre[MAX_PATH];
static DWORD g_ap_envoye;                       /* ordre donné : on attend la réponse du client */
static const char *g_ap_reponse;
static DWORD g_ap_reponse_vue;
int (*g_action_client)(void);

static void ap_demarrer(const char *dossier)
{
    _snprintf(g_ap_f_etat, MAX_PATH - 1, "%srandomizer_ap_etat.txt", dossier);
    _snprintf(g_ap_f_ordre, MAX_PATH - 1, "%srandomizer_ap_ordre.txt", dossier);
}

static void ap_lire_etat(void)
{
    char texte[1200], *l, *fin;
    DWORD lus = 0;
    FILETIME ecrit, ici;
    ULARGE_INTEGER a, b;
    HANDLE f = CreateFileA(g_ap_f_etat, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL, OPEN_EXISTING, 0, NULL);
    int recent = 0;
    if (f != INVALID_HANDLE_VALUE) {
        if (GetFileTime(f, NULL, NULL, &ecrit) && ReadFile(f, texte, sizeof texte - 1, &lus, NULL)) {
            GetSystemTimeAsFileTime(&ici);
            a.LowPart = ecrit.dwLowDateTime; a.HighPart = ecrit.dwHighDateTime;
            b.LowPart = ici.dwLowDateTime; b.HighPart = ici.dwHighDateTime;
            recent = b.QuadPart < a.QuadPart + 150000000ULL;
        }
        CloseHandle(f);
    }
    if (!recent) { g_ap_statut[0] = 0; return; }
    texte[lus] = 0;
    for (l = texte; *l; l = fin) {
        char *v;
        fin = strpbrk(l, "\r\n");
        if (fin) while (*fin == '\r' || *fin == '\n') *fin++ = 0;
        else fin = l + strlen(l);
        if (!(v = strchr(l, '='))) continue;
        *v++ = 0;
        if (!strcmp(l, "etat")) lstrcpynA(g_ap_statut, v, sizeof g_ap_statut);
        else if (!strcmp(l, "mdp")) g_ap_mdp_connu = *v == '1';
        else if (!strcmp(l, "detail")) { g_ap_detail[0] = 0; MultiByteToWideChar(CP_UTF8, 0, v, -1, g_ap_detail, 160); g_ap_detail[159] = 0; }
        else {
            int k = !strcmp(l, "serveur") ? CH_SERVEUR : !strcmp(l, "joueur") ? CH_JOUEUR : -1;
            if (k >= 0 && !g_champ_change[k]) { g_champs[k][0] = 0; MultiByteToWideChar(CP_UTF8, 0, v, -1, g_champs[k], MAX_CHAMP); g_champs[k][MAX_CHAMP - 1] = 0; }
        }
    }
}

static int ap_ordonner(int connecter)
{
    static const char *const cles[NB_CHAMPS] = { "serveur", "joueur", "mdp" };
    char texte[1200], tmp[MAX_PATH + 8];
    int n = _snprintf(texte, 64, "action=%s\n", connecter ? "connecter" : "deconnecter"), k;
    DWORD ecrits = 0;
    HANDLE f;
    for (k = 0; connecter && k < NB_CHAMPS; k++) {
        char v[MAX_CHAMP * 3 + 1];
        if (k == CH_MDP && !g_champ_change[k]) continue;                /* pas touché : le client garde le sien */
        if (!WideCharToMultiByte(CP_UTF8, 0, g_champs[k], -1, v, sizeof v, NULL, NULL)) v[0] = 0;
        n += _snprintf(texte + n, sizeof texte - n - 8, "%s=%s\n", cles[k], v);
    }
    n += _snprintf(texte + n, 8, "fin=1\n");
    _snprintf(tmp, sizeof tmp, "%s.tmp", g_ap_f_ordre);
    f = CreateFileA(tmp, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) return 0;
    k = WriteFile(f, texte, n, &ecrits, NULL) && ecrits == (DWORD)n;
    CloseHandle(f);
    return k && MoveFileExA(tmp, g_ap_f_ordre, MOVEFILE_REPLACE_EXISTING);
}

static int ap_client_occupe(void) { return g_ap_statut[0] && strcmp(g_ap_statut, "attente") && strcmp(g_ap_statut, "refuse"); }

static void ap_repondre(const char *cle, DWORD maintenant) { g_ap_reponse = cle; g_ap_reponse_vue = maintenant | 1; }

static void ap_agir(int connecter, DWORD maintenant)
{
    ap_lire_etat();
    g_ap_reponse_vue = 0;
    if (connecter && (!g_champs[CH_SERVEUR][0] || !g_champs[CH_JOUEUR][0])) { ap_repondre("ap_vide", maintenant); return; }
    if (!connecter && !ap_client_occupe()) return;
    if (!ap_ordonner(connecter)) { ap_repondre("ap_erreur", maintenant); return; }
    if (!g_ap_statut[0] && (!g_action_client || g_action_client())) {
        DeleteFileA(g_ap_f_ordre);
        ap_repondre("ap_sans_client", maintenant);
        return;
    }
    g_ap_envoye = maintenant | 1;
}

/* Clé du texte d'état ; couleur du point. */
static const char *ap_etat(DWORD maintenant, DWORD *couleur)
{
    if (g_ap_envoye && maintenant - g_ap_envoye < 2000) { *couleur = 0xFFFFD228; return "ap_e_envoi"; }      /* le client lit l'ordre */
    if (!g_ap_statut[0] && g_ap_envoye && maintenant - g_ap_envoye < 20000) { *couleur = 0xFFFFD228; return "ap_e_envoi"; }
    if (!strcmp(g_ap_statut, "connecte")) { *couleur = 0xFF3DD68C; return "ap_e_connecte"; }
    if (!strcmp(g_ap_statut, "seed")) { *couleur = 0xFFFFD228; return "ap_e_seed"; }
    if (!strcmp(g_ap_statut, "connexion")) { *couleur = 0xFFFFD228; return "ap_e_connexion"; }
    if (!strcmp(g_ap_statut, "injoignable")) { *couleur = 0xFFF04038; return "ap_e_injoignable"; }
    if (!strcmp(g_ap_statut, "refuse")) { *couleur = 0xFFF04038; return "ap_e_refuse"; }
    *couleur = 0xFF8A8A94;
    return "ap_e_non";
}

/* ------------------------------------------------------------ saisie d'un texte
 * Clavier : on tape, Ctrl + V colle, Entrée valide, Échap annule. Manette : haut et bas changent le caractère, gauche et droite
 * déplacent, LB efface, RB insère, A valide, B annule. */
static int   g_ecrit;                           /* 0 : non ; 1 : on attend que tout soit relâché ; 2 : on écrit */
static int   g_ecrit_champ, g_ecrit_pos, g_ecrit_manette;
static WCHAR g_ecrit_texte[MAX_CHAMP];
static const WCHAR g_roue[] = L"0123456789.:-_abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ@!?#+*/&%$=()";

static void ecrit_commencer(int champ, int manette)
{
    g_ecrit_champ = champ;
    lstrcpynW(g_ecrit_texte, champ == CH_MDP && !g_champ_change[champ] ? L"" : g_champs[champ], MAX_CHAMP);
    g_ecrit_pos = lstrlenW(g_ecrit_texte);
    g_ecrit_manette = manette;
    g_ecrit = 1;
}

static void ecrit_inserer(WCHAR c)
{
    int n = lstrlenW(g_ecrit_texte);
    if (c < 32 || c == 127 || n >= g_champ_max[g_ecrit_champ] || (c == L' ' && g_ecrit_champ == CH_SERVEUR)) return;
    memmove(g_ecrit_texte + g_ecrit_pos + 1, g_ecrit_texte + g_ecrit_pos, (n - g_ecrit_pos + 1) * sizeof(WCHAR));
    g_ecrit_texte[g_ecrit_pos++] = c;
}

static void ecrit_effacer(int avant)            /* 1 : caractère avant le curseur, 0 : dessous */
{
    int n = lstrlenW(g_ecrit_texte), p = g_ecrit_pos - avant;
    if (p < 0 || p >= n) return;
    memmove(g_ecrit_texte + p, g_ecrit_texte + p + 1, (n - p) * sizeof(WCHAR));
    g_ecrit_pos = p;
}

static void ecrit_coller(void)
{
    HANDLE h;
    const WCHAR *t, *p, *fin;
    if (!OpenClipboard(NULL)) return;
    if ((h = GetClipboardData(CF_UNICODETEXT)) != NULL && (t = (const WCHAR *)GlobalLock(h)) != NULL) {
        while (*t == L' ' || *t == L'\t' || *t == L'\r' || *t == L'\n') t++;
        fin = t + wcscspn(t, L"\r\n");                                  /* première ligne seulement */
        while (fin > t && (fin[-1] == L' ' || fin[-1] == L'\t')) fin--;
        if (g_ecrit_champ == CH_SERVEUR) for (p = t; p < fin; p++) if (*p == L' ') t = p + 1;    /* « /connect adresse:port » */
        for (; t < fin; t++) ecrit_inserer(*t);
        GlobalUnlock(h);
    }
    CloseClipboard();
}

static void ecrit_roue(int sens)
{
    const int n = (int)(sizeof g_roue / sizeof *g_roue) - 1;
    const WCHAR *p;
    WCHAR c = g_ecrit_texte[g_ecrit_pos];
    if (!c) { ecrit_inserer(g_roue[0]); if (g_ecrit_pos) g_ecrit_pos--; return; }
    p = wcschr(g_roue, c);
    g_ecrit_texte[g_ecrit_pos] = g_roue[((p ? (int)(p - g_roue) : 0) + sens + n) % n];
}

/* 1 : fini (validé ou annulé) */
static int ecrit_tour(DWORD maintenant)
{
    static BYTE avant[256];
    static LONG avant_m;
    static DWORD repete, repete_m;
    static int tenue_v;
    BYTE etat[256] = { 0 };
    DWORD pid = 0, fil = GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    LONG m = 0, neuf;
    int v, tenue = 0, n;
    for (v = 0; v < 4; v++) m |= g_manette_lue[v];
    if (pid != GetCurrentProcessId()) { memset(avant, 1, sizeof avant); m = 0; }
    else {
        for (v = 8; v < 255; v++) if (GetAsyncKeyState(v) & 0x8000) { etat[v] = 0x80; tenue = 1; }
        if (GetKeyState(VK_CAPITAL) & 1) etat[VK_CAPITAL] |= 1;
        etat[VK_NUMLOCK] |= 1;
    }
    if (g_ecrit == 1) {
        if (!tenue && !m) g_ecrit = 2;
        for (v = 0; v < 256; v++) avant[v] = etat[v] & 0x80;
        avant_m = m;
        tenue_v = 0;
        return 0;
    }
    for (v = 8; v < 255 && pid == GetCurrentProcessId(); v++) {
        WCHAR c[8];
        int neuve = (etat[v] & 0x80) && !avant[v];
        avant[v] = etat[v] & 0x80;
        if (neuve) { tenue_v = v; repete = maintenant + 400; }
        else if (v != tenue_v || !(etat[v] & 0x80) || (int)(maintenant - repete) < 0) continue;     /* tenue : se répète */
        else repete = maintenant + 45;
        if (v == VK_RETURN || v == VK_ESCAPE) {
            if (!neuve) continue;
            if (v == VK_ESCAPE) return 1;
            goto valider;
        }
        g_ecrit_manette = 0;
        n = lstrlenW(g_ecrit_texte);
        if (v == VK_BACK) ecrit_effacer(1);
        else if (v == VK_DELETE) ecrit_effacer(0);
        else if (v == VK_LEFT) { if (g_ecrit_pos) g_ecrit_pos--; }
        else if (v == VK_RIGHT) { if (g_ecrit_pos < n) g_ecrit_pos++; }
        else if (v == VK_HOME) g_ecrit_pos = 0;
        else if (v == VK_END) g_ecrit_pos = n;
        else if (v == VK_TAB || v == VK_UP || v == VK_DOWN || v == VK_PRIOR || v == VK_NEXT) continue;
        else if ((etat[VK_CONTROL] & 0x80) && !(etat[VK_MENU] & 0x80)) { if (v == 'V' && neuve) ecrit_coller(); }
        else if ((n = ToUnicodeEx(v, MapVirtualKeyW(v, 0), etat, c, 8, 4, GetKeyboardLayout(fil))) > 0) {      /* 4 : accents en attente gardés */
            int i;
            for (i = 0; i < n; i++) ecrit_inserer(c[i]);
        }
    }
    neuf = m & ~avant_m;
    if (neuf) repete_m = maintenant + 400;
    else if ((m & 15) && (int)(maintenant - repete_m) >= 0) { neuf = m & 15; repete_m = maintenant + 90; }
    avant_m = m;
    if (!neuf) return 0;
    if (neuf & M_RETOUR) return 1;
    if (neuf & M_OK) goto valider;
    g_ecrit_manette = 1;
    if (neuf & M_HAUT) ecrit_roue(1);
    else if (neuf & M_BAS) ecrit_roue(-1);
    else if (neuf & M_GAUCHE) { if (g_ecrit_pos) g_ecrit_pos--; }
    else if (neuf & M_DROITE) { if (g_ecrit_texte[g_ecrit_pos]) g_ecrit_pos++; }
    else if (neuf & M_PAGE_G) ecrit_effacer(g_ecrit_texte[g_ecrit_pos] ? 0 : 1);
    else if (neuf & M_PAGE_D) { int p = g_ecrit_pos; ecrit_inserer(g_roue[0]); g_ecrit_pos = p; }
    return 0;
valider:
    n = lstrlenW(g_ecrit_texte);
    while (n && g_ecrit_texte[n - 1] == L' ' && g_ecrit_champ != CH_MDP) g_ecrit_texte[--n] = 0;
    lstrcpynW(g_champs[g_ecrit_champ], g_ecrit_texte, MAX_CHAMP);
    g_champ_change[g_ecrit_champ] = 1;
    return 1;
}

/* Valeur montrée à droite d'un champ : le texte, des points pour le mot de passe, le curseur pendant la saisie. */
static void champ_montrer(int champ, int ecrit, WCHAR *v, int max)
{
    WCHAR t[MAX_CHAMP];
    int n, i, debut;
    lstrcpynW(t, ecrit ? g_ecrit_texte : g_champs[champ], MAX_CHAMP);
    if (champ == CH_MDP) {
        if (!ecrit && !g_champ_change[champ] && g_ap_mdp_connu) lstrcpyW(t, L"********");
        for (i = 0; t[i]; i++) if (!ecrit || !g_ecrit_manette || i != g_ecrit_pos) t[i] = 0x2022;
    }
    if (!ecrit) { lstrcpynW(v, t[0] ? t : L"\x2014", max); return; }
    n = lstrlenW(t);
    debut = g_ecrit_pos > 26 ? g_ecrit_pos - 26 : 0;                    /* long : on montre la partie autour du curseur */
    if (g_ecrit_manette && g_ecrit_pos < n)
        _snwprintf(v, max - 1, L"%ls%.*ls[%lc]%.8ls", debut ? L"\x2026" : L"", g_ecrit_pos - debut, t + debut, t[g_ecrit_pos], t + g_ecrit_pos + 1);
    else
        _snwprintf(v, max - 1, L"%ls%.*ls%ls%.8ls", debut ? L"\x2026" : L"", g_ecrit_pos - debut, t + debut, g_ecrit_manette ? L"[ ]" : L"|", t + g_ecrit_pos);
    v[max - 1] = 0;
}
