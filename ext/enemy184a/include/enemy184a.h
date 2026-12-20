// Phase 184, lot A (docs/dc/298-tour.md) : déclarations communes au lot (delbiter.cpp, bp184a.cpp, essai).
// Symboles exportés : préfixe ext184a_.
#ifndef ENEMY184A_H
#define ENEMY184A_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexList;
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; void *motion; };                                 // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc184a { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- paramètres de combat ---------------------------------------------------------------------
// Entrée 0x0D de BattleParamEntry_lab.dat (GC, épisode II hors ligne). tools/dc/enemy184a.py génère
// gc_data184a.cpp (ext184a_bp_table, [4 difficultés][41 mots]) ; sans elle (gc_none.cpp) : entrée DC 0x0D,
// celle du Chaos Bringer, de même forme.
struct Bp184a { void *stats; void *attack; void *resist; void *move; };
void ext184a_bp_get(Bp184a *out);                  // bp184a.cpp : difficulté courante (8C480EC0)
extern const unsigned long *const ext184a_bp_table;

// ---- particules -------------------------------------------------------------------------------
// Dix entrées GC de particleentrya35.dat (hors des 512 entrées du DC), 0x98 octets chacune, dans l'ordre de la
// ligne « @ptcl184a » de delbiter.cpp ; 0 sans disque GC : entrées DC voisines.
#define EXT184A_PTCL_N 10
#define EXT184A_PTCL_WORDS 38
extern const unsigned long *const ext184a_ptcl_table;

typedef void (*Fn184a)(void *);
typedef long (*FnL184a)(void *);
#define VT184A(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

void *ext184a_delbiter_create(void *rec);
void ext184a_delbiter_load_assets(void);
void ext184a_delbiter_release_assets(void);

}

#endif
