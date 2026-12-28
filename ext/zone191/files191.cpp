// @flags -O4 -cw_inline noauto
// Phase 191 : nos fichiers dans /PSO/EP2. Les dossiers PSO et SCENE du jeu ont 681 et 704 fichiers pour 712 places : au lieu
// d'agrandir la table (45 Ko), un second dossier a la sienne. Un nom y est cherché d'abord, quel que soit le dossier courant ;
// aucun ne doit donc porter le nom d'un fichier du jeu (contrôlé par zone154.py).
// Phase 436 (docs/dc/556-table-fichiers.md) : le jeu garde 44 octets par fichier, dont 34 de nom ; ici 12. Le dossier est lu dans un
// bloc du tas au démarrage, réduit, puis le bloc est rendu. Condensé du nom : le même calcul dans zone154.py, qui refuse les doubles.
struct DirEnt { long fad, size; unsigned char flag, sid; char name[34]; };         // GDFS_DIRREC_ENT, 44 octets
struct DirInfo { long fad, size; unsigned char flag, pad[3]; };                    // GDFS_DIRINFO
#define MAX 464                                          // « . » et « .. » compris ; DIR_OURS dans zone154.py (384 avant la phase 373, 448 avant la 381)
struct Dir { long num, max, fad, pad; DirEnt ent[MAX]; };
struct Dir1 { long num, max, fad, pad; DirEnt ent; };                              // dossier d'un seul fichier, pour l'ouvrir
struct Ours { unsigned long hash; long fad, size; };
struct Table { long num; Ours ent[MAX]; };

extern "C" {
long gdFsChangeDir(const char *name);                    // 8C376DF8
Dir *gdFsCreateDirhn(void *buf, long max);               // 8C376DEC
long gdFsLoadDir(const char *name, Dir *dir);            // 8C37769A
void *gdFsOpenG(const char *name, Dir *dir);             // 8C375FA2
long gdFsGetDirInfoG(const char *name, DirInfo *info);   // 8C375EFC
// @sym 8C376DF8 gdFsChangeDir
// @sym 8C376DEC gdFsCreateDirhn
// @sym 8C37769A gdFsLoadDir
// @sym 8C375FA2 gdFsOpenG
// @sym 8C375EFC gdFsGetDirInfoG
unsigned char gdfsdir_name_hash(const char *name);       // 8C3768B6 : octet sid d'une entrée
// @sym 8C3768B6 gdfsdir_name_hash
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void syFree_wrap(void *p);                               // 8C011EC0
// @sym 8C011ECC syMalloc_wrap
// @sym 8C011EC0 syFree_wrap

extern Table ext191_table;
Table ext191_table;

static unsigned long hash(const char *s) {               // sans égard à la casse
    unsigned long h = 0, c;
    while ((c = (unsigned char)*s++) != 0) {
        if (c >= 'a' && c <= 'z')
            c -= 32;
        h = h * 65599 + c;
    }
    return h;
}

static void zero(void *p, unsigned long n) {
    long *q = (long *)p, i;
    for (i = 0; i < (long)n / 4; i++)
        q[i] = 0;
}

// pvm_texname_buffer_alloc 8C033C18 : liste de 512 textures que le jeu ne met jamais à zéro. load_pvm_into_texlist (8C033C84)
// n'en efface que la première entrée. Un reste dans l'attribut d'une entrée, et l'entrée en ville ne finit pas (doc 556 §4).
void *ext191_texnames(unsigned long n) {
    void *p = syMalloc_wrap(n);
    if (p)
        zero(p, n);
    return p;
}

long ext191_enter_pso(const char *name) {                // game_system_init : entrée dans /PSO
    long r = gdFsChangeDir(name), i;
    Dir *d = (Dir *)syMalloc_wrap(sizeof(Dir));
    ext191_table.num = 0;
    if (d) {
        gdFsCreateDirhn(d, MAX);
        if (gdFsLoadDir("EP2", d) == 0)
            for (i = 0; i < d->num; i++) {
                Ours *o = &ext191_table.ent[ext191_table.num];
                if (d->ent[i].name[0] == '.')
                    continue;
                o->hash = hash(d->ent[i].name);
                o->fad = d->ent[i].fad;
                o->size = d->ent[i].size;
                ext191_table.num++;
            }
        zero(d, sizeof(Dir));                            // rendu à zéro, comme au démarrage (doc 556 §4)
        syFree_wrap(d);
    }
    return r;
}

static Ours *ours(const char *name) {
    unsigned long h = hash(name);
    long i;
    for (i = 0; i < ext191_table.num; i++)
        if (ext191_table.ent[i].hash == h)
            return &ext191_table.ent[i];
    return 0;
}

void *ext191_open(const char *name, Dir *d) {
    Ours *o = d == 0 ? ours(name) : 0;
    Dir1 one;
    long i;
    if (o == 0)
        return gdFsOpenG(name, d);
    one.num = one.max = 1;                               // gdFsOpenG n'en garde que la position et la taille
    one.ent.fad = o->fad;
    one.ent.size = o->size;
    one.ent.flag = 0;
    one.ent.sid = gdfsdir_name_hash(name);
    for (i = 0; i < 33 && name[i]; i++)
        one.ent.name[i] = name[i];
    one.ent.name[i] = 0;
    return gdFsOpenG(name, (Dir *)&one);
}

long ext191_dir_info(const char *name, DirInfo *info) {
    Ours *o = ours(name);
    if (o == 0)
        return gdFsGetDirInfoG(name, info);
    info->fad = o->fad + 0x96;                           // comme 8C375EFC (150 ; 96 par erreur avant la phase 436)
    info->size = o->size;
    info->flag = 0;
    return 0;
}
}
