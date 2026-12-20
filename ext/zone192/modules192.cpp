// @flags -O4
// Phase 192 (docs/dc/312-modules.md) : code chargé à la demande. Un module est un groupe de sources lié à part par
// tools/dc/extension.py (clé "modules" des manifestes), rangé dans /PSO/EP2, chargé dans le tas à l'entrée d'une zone et
// libéré à sa sortie, après la destruction des objets. Le code résident n'appelle un module que par des fonctions relais
// qui sautent par ext_ovl_ptrs ; absent, chaque relais vaut ext_ovl_absent (rend 0).
// Fichier : en-tête de 8 mots { 'PSOM', 1, début de la charge, charge, bss, n fonctions, n relogements, somme },
// n × { rang dans ext_ovl_ptrs, décalage }, n × décalage d'un mot à reloger (+ adresse du bloc), puis la charge.
struct ModHead { unsigned long magic, version, head, size, bss, nexp, nrel, sum; };
#define MOD_MAGIC 0x4D4F5350

extern "C" {
void *TGStream_load_file_alloc(const char *name);       // 8C1A8B10 : tas, taille arrondie au secteur
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void syFree_wrap(void *p);                               // 8C011EC0
void syCacheICI_P2_(void);                               // 8C378234 : CCR.ICI, à appeler depuis P2
// @sym 8C1A8B10 TGStream_load_file_alloc
// @sym 8C011ECC syMalloc_wrap
// @sym 8C011EC0 syFree_wrap
// @sym 8C378234 syCacheICI_P2_

extern void *ext_ovl_ptrs[];                             // modules.s, écrit par extension.py
extern long ext_ovl_count;
long ext_ovl_absent(void);

extern char *ext192_block;                               // bloc du module chargé, 0 sinon
extern long ext192_loaded[6];                            // nom du module chargé (23 caractères), pour les essais
char *ext192_block;
long ext192_loaded[6];

static void forget(void) {
    for (long i = 0; i < ext_ovl_count; i++)
        ext_ovl_ptrs[i] = (void *)ext_ovl_absent;
}

void ext192_unload(void) {
    forget();
    if (ext192_block)
        syFree_wrap(ext192_block);
    ext192_block = 0;
    ext192_loaded[0] = 0;
}

// Rend 1 si le module est chargé, 0 sinon (fichier absent, abîmé, ou tas plein : les relais restent « absent »).
long ext192_load(const char *name) {
    ext192_unload();
    ModHead *h = (ModHead *)TGStream_load_file_alloc(name);
    if (h == 0)
        return 0;
    unsigned long *w = (unsigned long *)(h + 1), sum = 0, n;
    long ok = h->magic == MOD_MAGIC && h->version == 1 && h->head % 32 == 0 && h->size % 32 == 0;
    char *b = 0;
    if (ok) {
        n = (h->head - sizeof(ModHead) + h->size) / 4;
        for (unsigned long i = 0; i < n; i++)
            sum += w[i];
        ok = sum == h->sum;
    }
    if (ok)
        b = (char *)syMalloc_wrap(h->size + h->bss);
    if (b) {
        unsigned long *src = (unsigned long *)((char *)h + h->head), *dst = (unsigned long *)b;
        for (unsigned long i = 0; i < h->size / 4; i++)
            dst[i] = src[i];
        for (unsigned long i = h->size / 4; i < (h->size + h->bss) / 4; i++)
            dst[i] = 0;
        unsigned long *rel = w + 2 * h->nexp;
        for (unsigned long i = 0; i < h->nrel; i++)
            *(unsigned long *)(b + rel[i]) += (unsigned long)b;
        // le cache d'opérandes peut garder les mots écrits : on les réécrit par P2 (sans cache), puis on vide le
        // cache d'instructions depuis P2, comme le talon de l'extension
        unsigned long *p2 = (unsigned long *)((unsigned long)b | 0xA0000000);
        for (unsigned long i = 0; i < h->size / 4; i++)
            p2[i] = dst[i];
        ((void (*)(void))((unsigned long)syCacheICI_P2_ | 0xA0000000))();
        for (unsigned long i = 0; i < h->nexp; i++)
            if (w[2 * i] < (unsigned long)ext_ovl_count)
                ext_ovl_ptrs[w[2 * i]] = b + w[2 * i + 1];
        ext192_block = b;
        for (long i = 0; i < 6; i++)
            ext192_loaded[i] = 0;
        for (long i = 0; i < 23 && name[i]; i++)
            ((char *)ext192_loaded)[i] = name[i];
    }
    syFree_wrap(h);
    return b != 0;
}
}
