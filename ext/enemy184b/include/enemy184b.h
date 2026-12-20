// Phase 184, lot B (scratch/p184/b/doc.md) : déclarations communes au lot (recobox.cpp, bp184b.cpp, essai).
// Symboles exportés : préfixe ext184b_.
#ifndef ENEMY184B_H
#define ENEMY184B_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexName { void *filename; unsigned long attr; unsigned long texaddr; };
struct NjTexList { NjTexName *textures; unsigned long count; };
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; void *motion; };                                 // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc184b { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- paramètres de combat ---------------------------------------------------------------------
// Entrées de BattleParamEntry_lab.dat (GC, épisode II hors ligne). tools/dc/enemy184b.py génère
// gc_data184b.cpp (ext184b_bp_table, [4 difficultés][EXT184B_BP_N][41 mots]) ; sans elle (gc_none.cpp) :
// entrées DC de mêmes indices.
enum { EXT184B_BP_BOX = 0, EXT184B_BP_RECON = 1, EXT184B_BP_N = 2 };
struct Bp184b { void *stats; void *attack; void *resist; void *move; };
void ext184b_bp_get(long entry, Bp184b *out);      // bp184b.cpp : difficulté courante (8C480EC0)
extern const unsigned long *const ext184b_bp_table;

// ---- particules -------------------------------------------------------------------------------
// Entrées GC 0x217 (traînée) et 0x218 (étincelles) de particleentrya35.dat (hors des 512 entrées du DC), 0x98
// octets chacune ; table générée par tools/dc/enemy184b.py ; 0 sans disque GC : entrées DC voisines.
#define EXT184B_PTCL_FIRST 0x217
#define EXT184B_PTCL_N 2
#define EXT184B_PTCL_WORDS 38
extern const unsigned long *const ext184b_ptcl_table;

typedef void (*Fn184b)(void *);
typedef long (*FnL184b)(void *);
#define VT184B(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

void *ext184b_recobox_create(void *rec);
void ext184b_recobox_load_assets(void);
void ext184b_recobox_release_assets(void);

}

#endif
