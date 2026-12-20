// Phase 167, lot B (docs/dc/278-mericarol.md) : déclarations communes au lot (mericarol.cpp, bp167b.cpp, essai).
// Symboles exportés : préfixe ext167b_.
#ifndef ENEMY167B_H
#define ENEMY167B_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexName { void *filename; unsigned long attr; unsigned long texaddr; };
struct NjTexList { NjTexName *textures; unsigned long count; };
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; void *motion; };                                 // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc167b { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- paramètres de combat ---------------------------------------------------------------------
// Entrées de BattleParamEntry_lab.dat (GC, épisode II hors ligne). tools/dc/enemy167b.py génère
// gc_bp167b.cpp (ext167b_bp_table, [4 difficultés][EXT167B_BP_N][41 mots]) ; sans elle (gc_none.cpp) :
// entrées DC de mêmes indices.
enum { EXT167B_BP_MERICAROL = 0, EXT167B_BP_MERIKLE = 1, EXT167B_BP_MERICUS = 2, EXT167B_BP_N = 3 };
struct Bp167b { void *stats; void *attack; void *resist; void *move; };
void ext167b_bp_get(long entry, Bp167b *out);      // bp167b.cpp : difficulté courante (8C480EC0)
extern const unsigned long *const ext167b_bp_table;

// ---- particules -------------------------------------------------------------------------------
// Entrées GC 0x207..0x20D (particleentryaNN.dat, hors des 512 entrées du DC), 0x98 octets chacune ; table
// générée par tools/dc/enemy167b.py ; 0 sans disque GC : entrées DC voisines.
#define EXT167B_PTCL_FIRST 0x207
#define EXT167B_PTCL_N 7
#define EXT167B_PTCL_WORDS 38
extern const unsigned long *const ext167b_ptcl_table;

// ---- sons -------------------------------------------------------------------------------------
// Banque 4 de la banque de zone : 0x40017..0x40021. Pas la banque 3 : sdShotPlay refuse un numéro au-delà de 0x7F.
// La ligne « @se167b » de mericarol.cpp donne les ids GC dans l'ordre.
#define EXT167B_SE 0x40017

typedef void (*Fn167b)(void *);
typedef long (*FnL167b)(void *);
#define VT167B(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

void *ext167b_mericarol_create(void *rec);
void ext167b_mericarol_load_assets(void);
void ext167b_mericarol_release_assets(void);

}

#endif
