// Phase 213 (docs/dc/331-sinow-zoa.md) : déclarations communes du module (zoa.cpp, bp213.cpp, essai).
// Symboles exportés : préfixe ext213_.
#ifndef ENEMY213_H
#define ENEMY213_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjCnkModel { long *vlist; unsigned long *plist; };
struct NjObject {                                   // objet Ninja (0x34)
    unsigned long evalflags; NjCnkModel *model; float pos[3]; long ang[3]; float scl[3];
    NjObject *child; NjObject *sibling;
};
struct NjMotion { void *mdata; unsigned long nb_frame; };
struct TexName { void *filename; unsigned long attr; unsigned long texaddr; };     // 0x0C
struct TexList { TexName *textures; unsigned long count; };
struct BmlEntry { long flags, f_0004; NjObject *object; TexList *texlist; };      // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; NjMotion *motion; };                            // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc213 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- paramètres de combat ---------------------------------------------------------------------
// Entrées 0x43 (Zoa) et 0x44 (Zele) de BattleParamEntry_lab.dat (GC, épisode II hors ligne). tools/dc/enemy213.py
// génère gc_data213.cpp (ext213_bp_table, [4 difficultés][2 variantes][41 mots]) ; sans elle (gc_none.cpp) :
// entrées DC de Sinow Beat et Sinow Gold, de même forme.
struct Bp213 { void *stats; void *attack; void *resist; void *move; };
void ext213_bp_get(long variant, Bp213 *out);      // bp213.cpp : difficulté courante (8C480EC0)
extern const unsigned long *const ext213_bp_table;

typedef void (*Fn213)(void *);
typedef long (*FnL213)(void *);

void *ext213_zoa_create(void *rec);
void ext213_zoa_load_assets(void);
void ext213_zoa_release_assets(void);

}

#endif
