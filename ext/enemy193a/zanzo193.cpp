// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : traînée TBoss6Zanzo (GC 8031F6xx..8031FE3C), commune aux lots
// d'Olga Flow (olga193.h : ext193_zanzo_create, ext193_zanzo_set). Remplace ext/enemy193/zanzo_stub.cpp.
// Réécrite d'après le comportement GC : n points posés à chaque image, gardés h images ; la traîne relie deux images
// voisines par une bande de quadrilatères dont l'alpha décroît avec l'âge. Dessin DC : njDrawPolygon3DEx en mode
// additif, comme TAttackTrace_Polygon (8C118FF8). Aucun code GC recopié.
// @flags -O4
#include "include/olga193.h"

extern "C" {

struct THeap;
struct ZzObj {                      // TObject : champs communs (0x20)
    const char *name;
    unsigned short flags;
    char _pad_0006[0x08 - 0x06];
    ZzObj *prev, *next, *parent, *child;
    void **vt;
    unsigned short task_time, size;
};
struct ZzVtx { float x, y, z; unsigned long argb; };  // NJS_POLYGON_VTX
struct Zanzo {
    ZzObj o;
    long n, h;                      // points, images gardées
    long fresh;                     // points posés cette image
    long *valid;                    // [h]
    Vec3f *pts;                     // [h][n]
    unsigned long *argb;            // [h][n]
    ZzVtx *strip;                   // [2n]
};

extern THeap *obj_heap;                                   // 8C4EA2E0
// @sym 8C4EA2E0 obj_heap
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
// @sym 8C26CAA4 TObject_vtable
void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void syFree_wrap(void *p);                                            // 8C011EC0
// @sym 8C011EC0 syFree_wrap
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void blend_mode_set_additive(void);                                   // 8C0C5674
// @sym 8C0C5674 blend_mode_set_additive
void blend_mode_set_alpha(void);                                      // 8C0C5690
// @sym 8C0C5690 blend_mode_set_alpha
void njDrawPolygon3DEx(ZzVtx *v, long n, long trans);                 // 8C39BEFC
// @sym 8C39BEFC njDrawPolygon3DEx

static const char zanzo_name[] = "TBoss6Zanzo";
static void *zanzo_vt[2 + 5];
static long zanzo_ready;

static void *zanzo_dtor(Zanzo *z, short del) {
    if (z) {
        if (z->valid)
            syFree_wrap(z->valid);
        z->valid = 0;
        TObject_dtor(z, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, z);
    }
    return z;
}
// l'historique recule d'un cran ; ext193_zanzo_set remplit ensuite la tête
static void shift(Zanzo *z) {
    long n = z->n, i, k;
    for (i = z->h - 1; i > 0; i--) {
        z->valid[i] = z->valid[i - 1];
        for (k = 0; k < n; k++) {
            z->pts[i * n + k] = z->pts[(i - 1) * n + k];
            z->argb[i * n + k] = z->argb[(i - 1) * n + k];
        }
    }
    z->valid[0] = 0;
}
// image sans points posés : la traîne s'efface quand même
static void zanzo_run(Zanzo *z) {
    if (!z->fresh)
        shift(z);
    z->fresh = 0;
}
static unsigned long fade(unsigned long argb, long age, long h) {
    long a = (long)(argb >> 24) * (h - age) / h;
    return (unsigned long)a << 24 | (argb & 0xFFFFFF);
}
static void zanzo_render(Zanzo *z) {
    long n = z->n, i, k;
    long drawn = 0;
    for (i = 0; i + 1 < z->h; i++) {
        if (!z->valid[i] || !z->valid[i + 1])
            continue;
        for (k = 0; k < n; k++) {
            ZzVtx *a = &z->strip[2 * k], *b = a + 1;
            Vec3f *p = &z->pts[i * n + k], *q = &z->pts[(i + 1) * n + k];
            a->x = p->x;
            a->y = p->y;
            a->z = p->z;
            a->argb = fade(z->argb[i * n + k], i, z->h);
            b->x = q->x;
            b->y = q->y;
            b->z = q->z;
            b->argb = i + 2 < z->h && z->valid[i + 2] ? fade(z->argb[(i + 1) * n + k], i + 1, z->h)
                                                      : z->argb[(i + 1) * n + k] & 0xFFFFFF;
        }
        if (!drawn)
            blend_mode_set_additive();
        drawn = 1;
        njDrawPolygon3DEx(z->strip, 2 * n, 1);
    }
    if (drawn)
        blend_mode_set_alpha();
}
static void nothing(void *o) {}

void *ext193_zanzo_create(void *parent, long points, long length) {   // GC 8031FE3C
    if (points < 2 || length < 2)
        return 0;
    if (!zanzo_ready) {
        for (long i = 0; i < 2 + 5; i++)
            zanzo_vt[i] = TObject_vtable[i];
        zanzo_vt[2] = (void *)zanzo_dtor;
        zanzo_vt[3] = (void *)zanzo_run;
        zanzo_vt[4] = (void *)zanzo_render;
        zanzo_vt[5] = (void *)nothing;
        zanzo_ready = 1;
    }
    Zanzo *z = (Zanzo *)THeap_heap_alloc(obj_heap, sizeof(Zanzo));
    if (z == 0)
        return 0;
    TObject_ctor(z, parent);
    z->o.vt = zanzo_vt;
    z->o.name = zanzo_name;
    z->o.size = sizeof(Zanzo);
    z->n = points;
    z->h = length;
    z->fresh = 0;
    // un seul bloc : valid, points, couleurs, bande
    unsigned long sz = length * 4 + length * points * (sizeof(Vec3f) + 4) + 2 * points * sizeof(ZzVtx);
    char *m = (char *)syMalloc_wrap(sz);
    z->valid = (long *)m;
    if (m == 0) {
        z->o.flags |= 1;
        return 0;
    }
    for (unsigned long i = 0; i < sz; i++)
        m[i] = 0;
    z->strip = (ZzVtx *)(m + length * 4);
    z->pts = (Vec3f *)(z->strip + 2 * points);
    z->argb = (unsigned long *)(z->pts + length * points);
    return z;
}
// GC 8031F814 : points de l'image courante, couleurs RGBA (GX), rendues en ARGB
void ext193_zanzo_set(void *o, const Vec3f *pts, const unsigned long *rgba) {
    Zanzo *z = (Zanzo *)o;
    if (z == 0 || pts == 0 || rgba == 0)
        return;
    shift(z);
    z->valid[0] = 1;
    for (long k = 0; k < z->n; k++) {
        z->pts[k] = pts[k];
        z->argb[k] = rgba[k] >> 8 | rgba[k] << 24;
    }
    z->fresh = 1;
}

}
