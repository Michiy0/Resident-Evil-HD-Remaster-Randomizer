/*
 * discord.c : activité affichée sur le profil Discord du joueur (actif par défaut ; Discord=0 dans randomizer.ini pour le couper).
 *
 * Discord, ouvert sur le même ordinateur, écoute sur un tuyau local (\\.\pipe\discord-ipc-0 à 9). On lui envoie notre
 * numéro d'application, puis l'activité (JSON). Rien ne passe par Internet ici, et aucun compte n'est lu.
 * Tout se fait dans un fil à part : Discord fermé, lent ou en erreur ne ralentit jamais le jeu. En quittant le jeu, le
 * tuyau se ferme et Discord efface l'activité.
 *
 * Linux (Proton) : le tuyau n'existe pas. L'activité est écrite dans randomizer_discord_etat.txt (dossier du jeu), et
 * l'appli ouverte la transmet à Discord (appli/discord_linux.py).
 */
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

typedef void (*FonctionJournal)(const char *fmt, ...);

#define APPLICATION   "1585337395648405587"     /* numéro public de l'application Discord */
#define NOM_AFFICHE   "Resident Evil Randomizer"                 /* plus long, Discord le coupe (Jojo, 23/12/2026) */
#define NOM_COMPLET   "Resident Evil HD Remaster Randomizer"
#define PAGE          "https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer"
#define LOGO          "https://raw.githubusercontent.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/main/Randomizer/logo.png"
#define TAILLE_LIGNE  256
#define TAILLE_TRAME  4096
#define ECART_MS      4500      /* Discord accepte 5 changements toutes les 20 s */
#define NOUVEL_ESSAI  15000     /* Discord fermé : on réessaie sans insister */
#define ATTENTE_MS    5000      /* réponse de Discord */
#define BATTEMENT_MS  5000      /* Linux : fichier réécrit même sans changement (l'appli sait ainsi que le jeu tourne) */

static CRITICAL_SECTION g_verrou;
static char g_ligne1[TAILLE_LIGNE], g_ligne2[TAILLE_LIGNE], g_bouton[64];
static volatile LONG g_version;             /* change à chaque nouvelle activité */
static FonctionJournal g_noter;
static HANDLE g_tuyau = INVALID_HANDLE_VALUE;
static long g_debut;
static char g_fichier[MAX_PATH], g_fichier_tmp[MAX_PATH];

/* Texte -> chaîne JSON (sans les guillemets autour), jamais coupée au milieu d'un caractère UTF-8. */
static void echapper(char *vers, size_t taille, const char *de)
{
    size_t n = 0;
    while (*de) {
        unsigned char c = (unsigned char)*de;
        size_t octets = c < 0x80 ? 1 : c >= 0xF0 ? 4 : c >= 0xE0 ? 3 : 2, i;
        if (n + 6 >= taille) break;
        if (c < 0x20) { de++; continue; }
        if (c == '"' || c == '\\') vers[n++] = '\\';
        for (i = 0; i < octets && *de; i++) vers[n++] = *de++;
    }
    vers[n] = 0;
}

static void fermer(void)
{
    if (g_tuyau != INVALID_HANDLE_VALUE) CloseHandle(g_tuyau);
    g_tuyau = INVALID_HANDLE_VALUE;
}

static int ecrire_trame(DWORD code, const char *json)
{
    static char trame[TAILLE_TRAME + 8];
    DWORD n = (DWORD)strlen(json), ecrit = 0;
    if (n > TAILLE_TRAME) return 0;
    memcpy(trame, &code, 4);
    memcpy(trame + 4, &n, 4);
    memcpy(trame + 8, json, n);
    return WriteFile(g_tuyau, trame, n + 8, &ecrit, NULL) && ecrit == n + 8;
}

/* Attend une trame sans jamais rester bloqué. Renvoie son code, ou -1 (rien à temps, tuyau fermé). */
static int lire_trame(char *json, DWORD taille, DWORD attente)
{
    DWORD debut = GetTickCount(), dispo, lu, tete[2], n;
    for (;;) {
        if (!PeekNamedPipe(g_tuyau, NULL, 0, NULL, &dispo, NULL)) return -1;
        if (dispo >= 8) break;
        if (GetTickCount() - debut >= attente) return -1;
        Sleep(50);
    }
    if (!ReadFile(g_tuyau, tete, 8, &lu, NULL) || lu != 8 || tete[1] > 1u << 20) return -1;
    json[0] = 0;
    for (n = 0; n < tete[1];) {
        char morceau[1024];
        DWORD voulu = tete[1] - n < sizeof morceau ? tete[1] - n : (DWORD)sizeof morceau;
        while (PeekNamedPipe(g_tuyau, NULL, 0, NULL, &dispo, NULL) && !dispo) {
            if (GetTickCount() - debut >= attente + 2000) return -1;
            Sleep(20);
        }
        if (!ReadFile(g_tuyau, morceau, voulu, &lu, NULL) || !lu) return -1;
        if (n < taille - 1) {
            DWORD garde = lu < taille - 1 - n ? lu : taille - 1 - n;
            memcpy(json + n, morceau, garde);
            json[n + garde] = 0;
        }
        n += lu;
    }
    return (int)tete[0];
}

static int connecter(void)
{
    char nom[40], reponse[512];
    int i;
    for (i = 0; i < 10; i++) {
        _snprintf(nom, sizeof nom, "\\\\.\\pipe\\discord-ipc-%d", i);
        g_tuyau = CreateFileA(nom, GENERIC_READ | GENERIC_WRITE, 0, NULL, OPEN_EXISTING, 0, NULL);
        if (g_tuyau == INVALID_HANDLE_VALUE) continue;
        if (ecrire_trame(0, "{\"v\":1,\"client_id\":\"" APPLICATION "\"}") &&
            lire_trame(reponse, sizeof reponse, ATTENTE_MS) == 1 && strstr(reponse, "READY")) return 1;
        fermer();
    }
    return 0;
}

/* Activité au format JSON de Discord. */
static void composer(char *json, size_t taille, const char *ligne1, const char *ligne2, const char *bouton)
{
    char l1[TAILLE_LIGNE * 2], l2[TAILLE_LIGNE * 2], b[128];
    echapper(l1, sizeof l1, ligne1);
    echapper(l2, sizeof l2, ligne2);
    echapper(b, sizeof b, bouton);
    _snprintf(json, taille - 1,
              "{\"name\":\"" NOM_AFFICHE "\",\"type\":0,\"details\":\"%s\"%s%s%s,\"timestamps\":{\"start\":%ld},"
              "\"assets\":{\"large_image\":\"" LOGO "\",\"large_text\":\"" NOM_COMPLET "\"},"
              "\"buttons\":[{\"label\":\"%s\",\"url\":\"" PAGE "\"}]}",
              l1, *l2 ? ",\"state\":\"" : "", l2, *l2 ? "\"" : "", g_debut, b);
    json[taille - 1] = 0;
}

/* Linux : l'appli lit ce fichier. Écrit à côté puis renommé, pour n'être jamais lu à moitié. */
static int ecrire_fichier(const char *activite)
{
    FILE *f = fopen(g_fichier_tmp, "wb");
    int ok;
    if (!f) return 0;
    ok = fprintf(f, "%s\n%s", APPLICATION, activite) > 0;
    if (fclose(f)) ok = 0;
    return ok && MoveFileExA(g_fichier_tmp, g_fichier, MOVEFILE_REPLACE_EXISTING);
}

/* 1 : envoyée ; 0 : tuyau perdu. */
static int envoyer(const char *ligne1, const char *ligne2, const char *bouton)
{
    static unsigned long numero;
    static int refus;
    char activite[TAILLE_TRAME - 256], json[TAILLE_TRAME], reponse[1024];
    int code;
    composer(activite, sizeof activite, ligne1, ligne2, bouton);
    _snprintf(json, sizeof json - 1,
              "{\"cmd\":\"SET_ACTIVITY\",\"nonce\":\"%lu\",\"args\":{\"pid\":%lu,\"activity\":%s}}",
              ++numero, (unsigned long)GetCurrentProcessId(), activite);
    json[sizeof json - 1] = 0;
    if (!ecrire_trame(1, json)) return 0;
    code = lire_trame(reponse, sizeof reponse, ATTENTE_MS);
    if (code == 3) {                                /* PING : PONG, puis la vraie réponse */
        if (!ecrire_trame(4, reponse)) return 0;
        code = lire_trame(reponse, sizeof reponse, ATTENTE_MS);
    }
    if (code != 1) return 0;
    if (strstr(reponse, "\"evt\":\"ERROR\"") && refus++ < 3) g_noter("Discord : activite refusee : %.300s", reponse);
    return 1;
}

static int sous_wine(void)
{
    HMODULE ntdll = GetModuleHandleA("ntdll.dll");
    return ntdll && GetProcAddress(ntdll, "wine_get_version") != NULL;
}

static void fil_fichier(void)
{
    DWORD dernier = 0;
    LONG ecrite = 0;
    int note = 0;
    for (;;) {
        char activite[TAILLE_TRAME - 256];
        LONG version;
        int ok;
        Sleep(250);
        if (!g_version || (g_version == ecrite && GetTickCount() - dernier < BATTEMENT_MS)) continue;
        EnterCriticalSection(&g_verrou);
        version = g_version;
        composer(activite, sizeof activite, g_ligne1, g_ligne2, g_bouton);
        LeaveCriticalSection(&g_verrou);
        ok = ecrire_fichier(activite);
        if (!note++) g_noter(ok ? "Discord : Linux, activite transmise par l'appli si elle est ouverte."
                                : "Discord : Linux, fichier d'activite impossible a ecrire.");
        ecrite = version;
        dernier = GetTickCount();
    }
}

static DWORD WINAPI fil_discord(LPVOID rien)
{
    LONG envoyee = 0;
    int notes = 0;
    (void)rien;
    if (sous_wine() && !connecter()) fil_fichier();     /* sauf si le joueur a un pont vers Discord dans Proton */
    for (;;) {
        char l1[TAILLE_LIGNE], l2[TAILLE_LIGNE], b[64];
        LONG version;
        DWORD dispo;
        Sleep(250);
        if (g_tuyau != INVALID_HANDLE_VALUE && !PeekNamedPipe(g_tuyau, NULL, 0, NULL, &dispo, NULL)) {
            fermer();                               /* Discord fermé : on renverra tout à son retour */
            envoyee = 0;
        }
        if (g_version == envoyee) continue;
        if (g_tuyau == INVALID_HANDLE_VALUE) {
            if (!connecter()) {
                if (!notes++) g_noter("Discord : pas ouvert sur cet ordinateur, nouvel essai toutes les 15 s.");
                Sleep(NOUVEL_ESSAI);
                continue;
            }
            g_noter("Discord : relie, activite affichee.");
        }
        EnterCriticalSection(&g_verrou);
        version = g_version;
        strcpy(l1, g_ligne1);
        strcpy(l2, g_ligne2);
        strcpy(b, g_bouton);
        LeaveCriticalSection(&g_verrou);
        if (envoyer(l1, l2, b)) {
            envoyee = version;
            Sleep(ECART_MS);
        } else {
            fermer();
            envoyee = 0;
            Sleep(NOUVEL_ESSAI);
        }
    }
    return 0;
}

/* Nouvelle activité (UTF-8) ; ligne2 peut être vide. Sans effet si rien n'a changé. */
void discord_activite(const char *ligne1, const char *ligne2)
{
    if (!g_noter) return;
    EnterCriticalSection(&g_verrou);
    if (strncmp(g_ligne1, ligne1, TAILLE_LIGNE - 1) || strncmp(g_ligne2, ligne2, TAILLE_LIGNE - 1)) {
        lstrcpynA(g_ligne1, ligne1, TAILLE_LIGNE);
        lstrcpynA(g_ligne2, ligne2, TAILLE_LIGNE);
        InterlockedIncrement(&g_version);
    }
    LeaveCriticalSection(&g_verrou);
}

/* dossier : dossier du jeu, avec la barre finale. */
void discord_demarrer(const char *dossier, FonctionJournal noter, const char *bouton)
{
    HANDLE fil;
    _snprintf(g_fichier, MAX_PATH - 1, "%srandomizer_discord_etat.txt", dossier);
    _snprintf(g_fichier_tmp, MAX_PATH - 1, "%srandomizer_discord_etat.tmp", dossier);
    InitializeCriticalSection(&g_verrou);
    lstrcpynA(g_bouton, bouton, 32);
    g_debut = (long)time(NULL);
    g_noter = noter;
    if ((fil = CreateThread(NULL, 0, fil_discord, NULL, 0, NULL)) != NULL) CloseHandle(fil);
}
