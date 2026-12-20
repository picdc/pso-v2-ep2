// Phase 173, lot A (docs/dc/286-barba-ray.md) : déclarations communes au lot (barba.cpp, barba_fx.cpp, crawfish.cpp,
// bp173.cpp, essai). L'interface avec l'arène est dans barba173.h. Symboles exportés : préfixe ext173_.
#ifndef ENEMY173_H
#define ENEMY173_H

#include "include/barba173.h"

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexName { void *filename; unsigned long attr; unsigned long texaddr; };
struct NjTexList { NjTexName *textures; unsigned long count; };
struct NjMotion { void *mdata; unsigned long nb_frame; unsigned short type, inp_fn; };
struct NjObject {                   // NJS_CNK_OBJECT (0x34)
    unsigned long evalflags;        // 8 : rien à dessiner ; 0x10 : enfants sautés
    void *model;
    Vec3f pos;                      // +0x08
    long ang[3];                    // +0x14
    Vec3f scl;                      // +0x20
    NjObject *child, *sibling;      // +0x2C
};
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; NjMotion *motion; };                             // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc173 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// descripteur de coup des sondes DC (attack_probe_strike*, 8C05B694 et suivantes)
struct AttackDesc173 { long type; float power; float radius; float push; unsigned long flags; };

// ---- données du disque GC ---------------------------------------------------------------------
// tools/dc/enemy173.py (convert) génère gc_data173.cpp, qui remplace bp_dc.cpp (replis, sans disque).
enum { BP_BOSS = 0, BP_BROKEN = 1, BP_CRAW0 = 2, BP_CRAW1 = 3, BP_KINDS = 4 };     // stats et résistances
enum { AT_BODY = 0, AT_HEAD = 1, AT_TENTACLE = 2, AT_CRAW0 = 3, AT_CRAW1 = 4, AT_KINDS = 5 };
enum { MV_BOSS = 0, MV_CRAW0 = 1, MV_CRAW1 = 2, MV_KINDS = 3 };
#define EXT173_BP_WORDS (4 * 9 + 5 * 12 + 4 * 8 + 3 * 12)
extern const unsigned long *const ext173_bp_table;         // [4 difficultés][EXT173_BP_WORDS] ; 0 : entrées DC
// entrées GC 0x200..0x215 (particleentrya32.dat ; le DC n'a que 0x200 entrées), 0x98 octets ; 0 : entrées DC
#define EXT173_PTCL_FIRST 0x200
#define EXT173_PTCL_N 22
#define EXT173_PTCL_WORDS 38
extern const unsigned long *const ext173_ptcl_table;

struct Script173 { short action, param; };                 // une phase et son paramètre
extern const Script173 *const ext173_scripts;
extern const unsigned short ext173_script_first[5];        // première entrée de chaque difficulté, puis le total
// écrevisses : 10 formations de 9 places (0 vide, 1 petite, 2 grande) ; places (x, z) de 4 côtés
#define EXT173_FORMS 10
extern const unsigned char ext173_craw_forms[EXT173_FORMS][9];
extern const float ext173_craw_places[4][9][2];

struct Bp173 { void *stats[BP_KINDS]; void *attack[AT_KINDS]; void *resist[BP_KINDS]; void *move[MV_KINDS]; };
void ext173_bp_get(Bp173 *out);                            // difficulté courante (8C480EC0)

// ---- sons -------------------------------------------------------------------------------------
// Premier id DC des sons du lot : ligne « @se173 » de barba.cpp, dans l'ordre. À accorder avec le paramètre
// first de add_sounds (tools/dc/enemy173.py) ; le dernier numéro doit rester sous 0x80 (sdShotPlay).
#define EXT173_SE 0x30020

typedef void (*Fn173)(void *);
typedef long (*FnL173)(void *);
#define VT173(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

}

#endif
