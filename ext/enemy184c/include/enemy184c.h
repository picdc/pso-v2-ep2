// Phase 184, lot C : déclarations communes au lot (epsilon.cpp, bp184c.cpp, essai). Symboles exportés : ext184c_.
#ifndef ENEMY184C_H
#define ENEMY184C_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexName { void *filename; unsigned long attr; unsigned long texaddr; };
struct NjTexList { NjTexName *textures; unsigned long count; };
struct NjModel { void *vlist; unsigned char *plist; };
struct NjObject { unsigned long evalflags; NjModel *model; };          // début de NJS_CNK_OBJECT
struct NjMotion { void *data; unsigned long frames; };                 // début de NJS_MOTION
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; NjMotion *motion; };                            // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc184c { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- paramètres de combat : entrées de BattleParamEntry_lab.dat (GC, épisode II hors ligne) ----------
// tools/dc/enemy184c.py génère ext184c_bp_table ([4 difficultés][2][41 mots]) ; sans elle (gc_none.cpp) :
// entrées DC de mêmes indices pour les caractéristiques, mouvement écrit dans epsilon.cpp.
enum { EXT184C_BP_BODY = 0, EXT184C_BP_GUARD = 1, EXT184C_BP_N = 2 };
struct Bp184c { void *stats; void *attack; void *resist; void *move; };
void ext184c_bp_get(long entry, Bp184c *out);      // bp184c.cpp : difficulté courante ; move nul sans la table
extern const unsigned long *const ext184c_bp_table;

// ---- particules : entrées GC 0x220, 0x221 et 0x225 de particleentrya35.dat, 0x98 octets chacune ------
enum { EXT184C_P_RING = 0, EXT184C_P_SHIELD = 1, EXT184C_P_CLOSE = 2, EXT184C_PTCL_N = 3 };
#define EXT184C_PTCL_WORDS 38
extern const unsigned long *const ext184c_ptcl_table;

// ---- sons : un seul numéro de base, à fixer par l'intégration ; ids GC dans l'ordre : ligne @se184c -----
#define SE_BASE 0x3001F

#define VT184C(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

void *ext184c_epsilon_create(void *rec);
void ext184c_epsilon_load_assets(void);
void ext184c_epsilon_release_assets(void);

}

#endif
