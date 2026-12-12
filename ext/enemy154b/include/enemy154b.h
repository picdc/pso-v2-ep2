// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : déclarations communes aux trois classes du lot
// (merillia.cpp, gee.cpp, berill.cpp), à bp154b.cpp et aux essais sous qemu-sh4 (selftest_*.cpp).
// Chaque classe garde sa propre structure d'objet (en-tête de la classe) ; ici seulement ce qui est partagé :
// types Ninja / BML, paramètres de combat (BattleParam Ep2 GC ou DC), ids de sons, nom affiché.
// Symboles exportés : préfixe ext154b_ (intégration avec le lot A sans collision).
#ifndef ENEMY154B_H
#define ENEMY154B_H

extern "C" {

struct Vec3f { float x, y, z; };
struct CnkModel { long *vlist; short *plist; };
struct NjObject {
    unsigned long evalflags; CnkModel *model; float pos[3]; long ang[3]; float scl[3];
    NjObject *child; NjObject *sibling;
};
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; void *motion; };                             // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier libre, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc154b { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- paramètres de combat ---------------------------------------------------------------------
// Entrées de BattleParamEntry_lab.dat (GC, épisode II hors ligne) : même disposition que le DC
// (stats 0x24, attaque 0x30, résistances 0x20, mouvement 0x30 ; mesuré : BattleParamEntry.dat GC = DC
// sur les entrées communes). tools/dc/enemy154b.py génère gc_bp154b.cpp (table ext154b_bp_table,
// [4 difficultés][EXT154B_BP_N][41 mots]) ; sans elle (bp_dc.cpp) : entrées DC de mêmes indices.
enum {
    EXT154B_BP_MERILLIA = 0,        // GC stats 0x4B, attaque 0x4E, résist. 0x4A, mouvement 0x4A
    EXT154B_BP_MERILTAS = 1,        // GC 0x4C, 0x4F, 0x4B, 0x4B
    EXT154B_BP_GEE = 2,             // GC 7, 7, 7, 7
    EXT154B_BP_BERILL = 3,          // GC 6, 6, 6, 6
    EXT154B_BP_SPIGELL = 4,         // GC 0x13, 0x47, 0x13, 0x10
    EXT154B_BP_N = 5
};
struct Bp154b { void *stats; void *attack; void *resist; void *move; };
void ext154b_bp_get(long entry, Bp154b *out);      // bp154b.cpp : difficulté courante (difficulty, 8C480EC0)

// ---- sons -------------------------------------------------------------------------------------
// Banque 3 de la banque de zone : ids DC réservés au lot B, 0x30060..0x3006F (lot A : 0x30050..0x3005F).
// Chaque classe déclare ses ids GC dans l'ordre par une ligne « // @se154b 0x... » (lue par
// tools/dc/enemy154b.py, qui les ajoute à la banque par tools/convert se-add, jeu GC 12 = Jungle).
#define EXT154B_SE_MERIL 0x30060    // 5 ids : 0x30060..0x30064
#define EXT154B_SE_GEE 0x30065      // 5 ids : 0x30065..0x30069
#define EXT154B_SE_BERIL 0x3006A    // 6 ids : 0x3006A..0x3006F

typedef void (*Fn154b)(void *);
typedef long (*FnL154b)(void *);
#define VT154B(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

}

#endif
