// Phase 296 (docs/dc/411-sauvegarde-socle.md) : socle du fichier de sauvegarde PSO_V25__SYS.
//
// Fichier à part, 20 blocs : en-tête VMU 0x280, image d'origine 0x16FC (chiffrée comme avant), bloc d'extension 0xE84
// (marque 'P25S', version 1, taille, CRC-32 seul). Le jeu d'origine ne cherche que PSO______SYS : il ne voit pas ce fichier.
// Branchements (ext.json) : nom 8C325298 (un mot), 15 -> 20 blocs dans char_files_init (un mot), saut de « CONTINUE »
// (mot littéral 8C03FA30 de frontend_goto_start_menu_wrap -> ext296_continuer), et dix fonctions recompilées de leur preuve :
//   main_data_build_vmu_image 8C17F434, vmu_build_main_data_file 8C17FAA0 et les quatre copies en ligne de leur corps
//   (8C18055C, 8C181708, 8C182354, 8C182D74) : save_data = ext296_image(), 0x16FC + 0xE84 ;
//   char_file_decode_loaded_image 8C17FBB0 : ext296_load() après une lecture réussie ;
//   char_file_init_new 8C17E9C0 : ext296_new() ;
//   title_check_system_file 8C03FA5C, title_poll_system_file 8C03FC64 : ext296_find_sys() (nouveau fichier, sinon l'ancien).
// Conversion à sens unique : « CONTINUE », PSO_V25__SYS absent et PSO______SYS présent sur une carte qui a la place : lecture
// de l'ancien fichier (seule opération sur lui), décodage normal, bloc neuf (compteurs estimés), écriture du nouveau.
// L'ancien n'est jamais ouvert en écriture ni effacé. Sans la place : rien n'est écrit, écran TAdVmuSpace comme pour un
// personnage neuf.
// @flags -O4 -cw_inline noauto
#include "include/sauve296.h"
#include "include/pile415.h"

extern "C" {

struct Stats7 { short atp, mst, evp, hp, dfp, ata, lck; };

void *memcpy(void *d, const void *s, unsigned long n);  // 8C12BB60
// @sym 8C12BB60 memcpy
void *memset(void *d, long c, unsigned long n);          // 8C12BC64
// @sym 8C12BC64 memset
long buIsExistFile(long drive, const char *name);        // 8C37FC78
// @sym 8C37FC78 buIsExistFile
long buGetDiskFree(long drive, long mode);               // 8C37F87E
// @sym 8C37F87E buGetDiskFree
long buLoadFile(long drive, const char *name, void *buf, long blocks);   // 8C37FDFC
// @sym 8C37FDFC buLoadFile
long buStat(long drive);                                 // 8C37FCD8
// @sym 8C37FCD8 buStat
long buIsReady(long drive);                              // 8C37F6E0
// @sym 8C37F6E0 buIsReady
void njWaitVSync(void);                                  // 8C38D456
// @sym 8C38D456 njWaitVSync
long vmu_save_file(long drive, const char *name, void *buf, long blocks);   // 8C010298
// @sym 8C010298 vmu_save_file
long vmu_find_drive_with_file(const char *name);         // 8C01018C
// @sym 8C01018C vmu_find_drive_with_file
void char_file_decode_loaded_image(void);                // 8C17FBB0 (détournée vers sa copie)
// @sym 8C17FBB0 char_file_decode_loaded_image
void vmu_build_main_data_file(void);                     // 8C17FAA0 (détournée vers sa copie)
// @sym 8C17FAA0 vmu_build_main_data_file
long title_choice_flag_get(void);                        // 8C1CAD44 : 0 NEW GAME, 1 CONTINUE
// @sym 8C1CAD44 title_choice_flag_get
void vmu_space_screen_set_reason(long r);                // 8C0E9638
// @sym 8C0E9638 vmu_space_screen_set_reason
void frontend_screen_goto_vt8C273464(void);              // 8C1CCA1C : écran TAdVmuSpace
// @sym 8C1CCA1C frontend_screen_goto_vt8C273464
void frontend_screen_goto_vt8C281D5C(void);              // 8C1CCA48 : choix de la carte
// @sym 8C1CCA48 frontend_screen_goto_vt8C281D5C
struct Stats7 *player_get_base_stats(long cls);          // 8C1A76FC
// @sym 8C1A76FC player_get_base_stats
void class_stats_add_level_gains(long cls, long lvl, struct Stats7 *out);   // 8C025178
// @sym 8C025178 class_stats_add_level_gains
struct Stats7 *class_get_max_stats(long cls);            // 8C1A76B4
// @sym 8C1A76B4 class_get_max_stats
short s16_add_clamped(short v, short *s, unsigned short max);   // 8C025764
// @sym 8C025764 s16_add_clamped

// Gains par niveau de la Ver.2 d'origine (atp mst evp dfp ata, 9 classes x 200 niveaux x 5 octets), pour l'estimation :
// 0 (gains_ep.cpp, construction en ep) : la table chargée, qui est celle du disque ; en gc, la table chargée est celle du
// GC (phase 243) et ext296_gains nomme un fichier de /PSO/EP2, copie de la table du disque (tools/dc/sauve296.py). Phase 437 : il
// est lu dans le tas le temps de l'estimation ; avant, ces 9 000 octets restaient dans l'extension.
extern const char *ext296_gains;
void *TGStream_load_file_alloc(const char *name);        // 8C1A8B10 : tas, 0 si absent
// @sym 8C1A8B10 TGStream_load_file_alloc
void syFree_wrap(void *p);                               // 8C011EC0
// @sym 8C011EC0 syFree_wrap

extern unsigned char *char_file_part1;                   // 8C4EC4E0
// @sym 8C4EC4E0 char_file_part1
extern void *char_file_part2;                            // 8C4EC4E4
// @sym 8C4EC4E4 char_file_part2
extern void *char_file_image;                            // 8C4EC4EC
// @sym 8C4EC4EC char_file_image
extern long vmu_file_task_state;                         // 8C4EC5EC
// @sym 8C4EC5EC vmu_file_task_state
extern long char_file_vmu_blocks;                        // 8C4EC608
// @sym 8C4EC608 char_file_vmu_blocks
extern long guild_card_vmu_blocks;                       // 8C4EC60C
// @sym 8C4EC60C guild_card_vmu_blocks
extern unsigned char *char_file_vmu_buffer;              // 8C4EC610
// @sym 8C4EC610 char_file_vmu_buffer
extern char vmu_name_sys[];                              // 8C325298 : PSO_V25__SYS (mot 8C32529C posé par ext.json)
// @sym 8C325298 vmu_name_sys
extern char vmu_name_gcd[];                              // 8C3252E9
// @sym 8C3252E9 vmu_name_gcd
extern char vmu_name_2gc[];                              // 8C32533A
// @sym 8C32533A vmu_name_2gc
extern long vmu_drives[8];                               // 8C2EDB10
// @sym 8C2EDB10 vmu_drives

#define ABSENT (-251)                                    // buIsExistFile : pas de fichier de ce nom (8C1CB21C)
#define PATIENCE 600                                     // images d'attente au plus pour une lecture ou une écriture

char ext296_ancien[16] = "PSO______SYS";                 // l'ancien nom : lu, jamais écrit
char ext296_commentaire[16] = "PSOV2.5/MAIN";            // commentaires VMU du nouveau fichier (d'origine PSOV2/MAIN_DATA)

// Image d'origine puis copie scellée du bloc, d'un seul tenant : c'est la zone que reçoit buMakeBackupFileImage.
unsigned long ext296_tampon[(EXT296_IMAGE + EXT296_TAILLE) / 4];
struct Ext296 ext296_vif;                                // bloc vivant, à part depuis la phase 297
// Phase 297 : posé par les trois chemins qui vident la banque de l'image écrite (save_enabled == 0). Le bloc écrit part
// alors sans banque, comme l'image ; le bloc vivant garde la sienne, comme la partie 2.
long ext296_sans_banque;
long ext296_conv;                                        // 0 ; 1 lecture de l'ancien fichier ; 2 lu et décodé

struct Ext296 *ext296_ext(void) {
    return &ext296_vif;
}

unsigned long ext296_crc(const unsigned char *p) {
    unsigned long c = 0xFFFFFFFF;
    long i, j;
    for (i = 0; i < EXT296_TAILLE; i++) {
        c ^= (i >= 8 && i < 12) ? 0 : p[i];              // champ du CRC compté à 0
        for (j = 0; j < 8; j++)
            c = (c & 1) ? (c >> 1) ^ 0xEDB88320 : c >> 1;
    }
    return c ^ 0xFFFFFFFF;
}

long ext296_valide(const unsigned char *p) {
    const struct Ext296 *e = (const struct Ext296 *)p;
    return e->marque == EXT296_MARQUE && e->version == EXT296_VERSION && e->taille == EXT296_TAILLE
        && e->crc == ext296_crc(p);
}

static void neuve(struct Ext296 *e, unsigned long drapeaux) {
    memset(e, 0, EXT296_TAILLE);
    e->marque = EXT296_MARQUE;
    e->version = EXT296_VERSION;
    e->taille = EXT296_TAILLE;
    e->drapeaux = drapeaux;
}

// Limite GC de la somme des compteurs, six ici (803368C4, doc 413) : 250 pour les humains (classes 0, 3, 6 ; 10 et 11,
// phase 372), 150 sinon.
long ext296_limite(long classe) {
    return (classe == 0 || classe == 3 || classe == 6 || classe == 10 || classe == 11) ? 250 : 150;
}

static long part(long cur, long base, long pas) {
    long n = (cur - base) / pas;
    return n < 0 ? 0 : n;
}

// Compteurs d'un personnage qui n'en a pas : stats de la fiche moins celles de sa classe à son niveau (stats de base
// et gains de la Ver.2 d'origine, comme char_file_set_level 8C027B60 : voir ext296_gains), divisées par le gain d'un matériau (2 ; 20 en
// précision, ATA en dixièmes : TItemObjStatusUp 8C258C80). Somme des six ramenée à la limite de la classe (phase 298).
void ext296_estimer(const unsigned char *d, unsigned char *m) {
    struct Stats7 s;
    const short *st = (const short *)(d + 0x34C);        // atp mst evp hp dfp ata lck
    long cls = (signed char)d[0x3A1], lv = *(const long *)(d + 0x364);
    long n[6], somme, lim, i;
    unsigned char *lu = 0;
    if (cls < 0 || cls > 11)
        cls = 0;                                         // comme char_class_sanitize 8C02C30C (phase 372 : 12 classes)
    if (lv < 0)
        lv = 0;
    else if (lv > 199)
        lv = 199;
    if (ext296_gains && cls < 9)
        lu = (unsigned char *)TGStream_load_file_alloc(ext296_gains);
    if (lu) {                                            // comme class_stats_add_level_gains 8C025178, autre table
        const unsigned char *g = lu + cls * 200 * 5;
        const struct Stats7 *max = class_get_max_stats(cls);
        s = *player_get_base_stats(cls);
        for (i = 0; i < lv; i++) {
            g += 5;
            s16_add_clamped(g[0], &s.atp, max->atp);
            s16_add_clamped(g[1], &s.mst, max->mst);
            s16_add_clamped(g[2], &s.evp, max->evp);
            s16_add_clamped(g[3], &s.dfp, max->dfp);
            s16_add_clamped(g[4], &s.ata, max->ata);
        }
        syFree_wrap(lu);
    } else {
        s = *player_get_base_stats(cls);
        if (lv)
            class_stats_add_level_gains(cls, lv, &s);
    }
    n[MAT_PUISSANCE] = part(st[0], s.atp, 2);
    n[MAT_ESPRIT] = part(st[1], s.mst, 2);
    n[MAT_ESQUIVE] = part(st[2], s.evp, 2);
    n[MAT_DEFENSE] = part(st[4], s.dfp, 2);
    n[MAT_CHANCE] = part(st[6], s.lck, 2);
    n[MAT_PRECISION] = part(st[5], s.ata, 20);
    somme = n[0] + n[1] + n[2] + n[3] + n[4] + n[5];
    lim = ext296_limite(cls);
    if (somme > lim)
        for (i = 0; i < 6; i++)
            n[i] = n[i] * lim / somme;
    for (i = 0; i < 6; i++)
        m[i] = (unsigned char)n[i];
    m[6] = m[7] = 0;
}

// Fiche neuve (char_file_init_new) : bloc vide.
void ext296_new(void) {
    neuve(ext296_ext(), 0);
}

// Phase 415 : photons du sac au code du GC, regroupés en piles. La fiche : nombre d'objets en +0, puis 30 places de 0x1C :
// marque (+0), octets de service (+1 à +3 : techniques, matériaux ; attachés à la place, pas à l'objet), drapeaux (+4),
// objet (+8). Une pile garde l'identifiant de son premier objet ; les places suivantes descendent.
struct Place { unsigned char pris, service[3]; unsigned long drapeaux; unsigned char data1[12]; unsigned long id, data2; };

static void copier_place(Place *d, const Place *s) {
    d->pris = s->pris;
    memcpy(&d->drapeaux, &s->drapeaux, sizeof(Place) - 4);
}

void ext296_sac(unsigned char *fiche) {
    Place *p = (Place *)(fiche + 4), *q, *fin;
    long n = fiche[0], i, somme;
    if (n > 30)
        return;
    for (i = 0; i < n; i++)
        pile415_code(p[i].data1);
    for (i = 0; i < n; i++) {
        if (p[i].data1[0] != 3 || p[i].data1[1] != PILE415_GROUPE)
            continue;
        for (q = &p[i + 1]; q < p + n;) {
            somme = p[i].data1[5] + q->data1[5];
            if (q->data1[0] != 3 || q->data1[1] != PILE415_GROUPE || q->data1[2] != p[i].data1[2] || somme > PILE415_MAX) {
                q++;
                continue;
            }
            p[i].data1[5] = (unsigned char)somme;
            fin = p + --n;
            for (Place *r = q; r < fin; r++)
                copier_place(r, r + 1);
            fin->pris = 0;
            memset(&fin->drapeaux, 0, sizeof(Place) - 4);
        }
    }
    fiche[0] = (unsigned char)n;
}

// Lecture réussie (char_file_decode_loaded_image, parties 1 et 2 déjà posées) : src = bloc lu après l'image.
void ext296_load(const unsigned char *src) {
    struct Ext296 *e = ext296_ext();
    if (!ext296_conv && ext296_valide(src)) {
        memcpy(e, src, EXT296_TAILLE);
    } else {
        neuve(e, ext296_conv ? EXT296_CONVERTI : EXT296_REFAIT);
        ext296_estimer(char_file_part1, e->materiaux);
    }
    ext296_sac(char_file_part1);
    if (ext296_conv)
        ext296_conv = 2;
}

// Construction du fichier : image chiffrée puis bloc scellé, d'un seul tenant. Sans image : 0, comme l'original.
void *ext296_image(void) {
    struct Ext296 *e = (struct Ext296 *)((unsigned char *)ext296_tampon + EXT296_IMAGE);
    long vide = ext296_sans_banque;
    ext296_sans_banque = 0;
    if (!char_file_image)
        return 0;
    memcpy(ext296_tampon, char_file_image, EXT296_IMAGE);
    memcpy(e, &ext296_vif, EXT296_TAILLE);
    if (vide) {
        memset(e->banque, 0, sizeof(e->banque));
        e->banque_n = 0;
    }
    e->marque = EXT296_MARQUE;
    e->version = EXT296_VERSION;
    e->taille = EXT296_TAILLE;
    e->crc = 0;
    e->crc = ext296_crc((const unsigned char *)e);
    return ext296_tampon;
}

// Titre : le nouveau fichier, sinon l'ancien (« CONTINUE » reste possible avant la conversion).
long ext296_find_sys(void) {
    long r = vmu_find_drive_with_file(vmu_name_sys);
    if (r == -1)
        r = vmu_find_drive_with_file(ext296_ancien);
    return r;
}

static long attendre(long d) {                           // 1 : carte au repos ; 0 : retirée ou trop longue
    long k;
    for (k = 0; k < PATIENCE; k++) {
        if (buStat(d) == 0)
            return 1;
        if (buIsReady(d) != 1)
            return 0;
        njWaitVSync();
    }
    return 0;
}

// buIsExistFile et buGetDiskFree rendent -1 tant que la carte est occupée (montage, autre lecteur) : on attend.
static long existe(long d, const char *nom) {
    long k, r = -1;
    for (k = 0; k < PATIENCE && (r = buIsExistFile(d, nom)) == -1; k++)
        njWaitVSync();
    return r;
}

static long libre(long d) {
    long k, r = -1;
    for (k = 0; k < PATIENCE && (r = buGetDiskFree(d, 0)) == -1; k++)
        njWaitVSync();
    return r;
}

static long trouver(const char *nom) {                  // vmu_find_drive_with_file, sans le -2 d'une carte occupée
    long k, r = -2;
    for (k = 0; k < PATIENCE && (r = vmu_find_drive_with_file(nom)) == -2; k++)
        njWaitVSync();
    return r;
}

// Une carte : lit PSO______SYS, le décode, écrit PSO_V25__SYS. Rend 1 si le nouveau fichier est écrit.
long ext296_convertir(long d) {
    long k, r = 0, blocs = char_file_vmu_blocks;
    if (!char_file_part1 || !char_file_part2 || !char_file_image || !char_file_vmu_buffer || vmu_file_task_state)
        return 0;
    if (!attendre(d))
        return 0;
    memset(char_file_vmu_buffer, 0, blocs << 9);
    for (k = 0; buLoadFile(d, ext296_ancien, char_file_vmu_buffer, 0) != 0; k++)
        if (k >= PATIENCE || buIsReady(d) != 1)
            return 0;
        else
            njWaitVSync();
    if (!attendre(d))
        return 0;
    ext296_conv = 1;
    char_file_decode_loaded_image();
    if (ext296_conv == 2) {
        vmu_build_main_data_file();
        for (k = 0; (r = vmu_save_file(d, vmu_name_sys, char_file_vmu_buffer, blocs)) != 0; k++)
            if (k >= PATIENCE || buIsReady(d) != 1)
                break;
            else
                njWaitVSync();
        r = r == 0 && attendre(d);
    }
    ext296_conv = 0;
    return r;
}

// « CONTINUE » : chaque carte qui n'a que l'ancien fichier, et la place, est convertie. Rend le nombre de cartes
// converties ; ext296_manque : cartes à l'ancien fichier seul, sans la place.
long ext296_manque;

long ext296_convert(void) {
    long i, d, need, n = 0;
    ext296_manque = 0;
    if (title_choice_flag_get() != 1)
        return 0;
    for (i = 0; i < 8; i++) {
        d = vmu_drives[i];
        if (existe(d, vmu_name_sys) != ABSENT || existe(d, ext296_ancien) != 0)
            continue;
        need = char_file_vmu_blocks;
        if (existe(d, vmu_name_gcd) != 0 && existe(d, vmu_name_2gc) != 0)
            need += guild_card_vmu_blocks;
        if (libre(d) < need) {
            ext296_manque++;                             // VMU pleine : rien n'est écrit
            continue;
        }
        n += ext296_convertir(d);
    }
    return n;
}

// frontend_goto_start_menu_wrap (8C03FA28 : « CONTINUE » après l'écran d'enregistrement) saute ici par son mot
// littéral 8C03FA30, au lieu de l'écran de choix de carte. Conversion d'abord ; si aucune carte n'a le nouveau fichier
// et qu'une carte à l'ancien fichier manque de place : écran TAdVmuSpace (raison 0, comme une nouvelle partie).
void ext296_continuer(void) {
    ext296_convert();
    if (ext296_manque && trouver(vmu_name_sys) == -1) {
        vmu_space_screen_set_reason(0);
        frontend_screen_goto_vt8C273464();
    } else {
        frontend_screen_goto_vt8C281D5C();
    }
}
}
