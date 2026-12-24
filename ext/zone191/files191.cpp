// @flags -O4 -cw_inline noauto
// Phase 191 : nos fichiers dans /PSO/EP2. Les dossiers PSO et SCENE du jeu ont 681 et 704 fichiers pour 712 places : au lieu
// d'agrandir la table (45 Ko), un second dossier a la sienne. Un nom y est cherché d'abord, quel que soit le dossier courant ;
// aucun ne doit donc porter le nom d'un fichier du jeu (contrôlé par zone154.py).
struct DirEnt { long fad, size; unsigned char flag, sid; char name[34]; };         // GDFS_DIRREC_ENT, 44 octets
struct DirInfo { long fad, size; unsigned char flag, pad[3]; };                    // GDFS_DIRINFO
#define MAX 448                                          // « . » et « .. » compris ; DIR_OURS dans zone154.py (384 avant la phase 373)
struct Dir { long num, max, fad, pad; DirEnt ent[MAX]; };

extern "C" {
long gdFsChangeDir(const char *name);                    // 8C376DF8
Dir *gdFsCreateDirhn(void *buf, long max);               // 8C376DEC
long gdFsLoadDir(const char *name, Dir *dir);            // 8C37769A
long gdFsSearchName(const char *name, Dir *dir, long exact);   // 8C376A42 : rang + 1, ou 0
void *gdFsOpenG(const char *name, Dir *dir);             // 8C375FA2
long gdFsGetDirInfoG(const char *name, DirInfo *info);   // 8C375EFC
// @sym 8C376DF8 gdFsChangeDir
// @sym 8C376DEC gdFsCreateDirhn
// @sym 8C37769A gdFsLoadDir
// @sym 8C376A42 gdFsSearchName
// @sym 8C375FA2 gdFsOpenG
// @sym 8C375EFC gdFsGetDirInfoG

extern Dir ext191_dir;
Dir ext191_dir;

long ext191_enter_pso(const char *name) {                // game_system_init : entrée dans /PSO
    long r = gdFsChangeDir(name);
    gdFsCreateDirhn(&ext191_dir, MAX);
    if (gdFsLoadDir("EP2", &ext191_dir))
        ext191_dir.num = 0;
    return r;
}

static DirEnt *ours(const char *name) {
    long i = ext191_dir.num > 2 && *name != '.' ? gdFsSearchName(name, &ext191_dir, 0) : 0;
    return i ? &ext191_dir.ent[i - 1] : 0;
}

void *ext191_open(const char *name, Dir *d) {
    if (d == 0 && ours(name))
        d = &ext191_dir;
    return gdFsOpenG(name, d);
}

long ext191_dir_info(const char *name, DirInfo *info) {
    DirEnt *e = ours(name);
    if (e == 0)
        return gdFsGetDirInfoG(name, info);
    info->fad = e->fad + 96;                             // comme 8C375EFC
    info->size = e->size;
    info->flag = e->flag;
    return 0;
}
}
