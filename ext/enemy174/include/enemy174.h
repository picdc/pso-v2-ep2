// Phase 174, lot A (docs/dc/288-gol-dragon.md) : déclarations communes au lot (goldragon.cpp, goldragon_fx.cpp,
// bp174.cpp, essai). L'interface avec l'arène est dans boss174.h. Symboles exportés : préfixe ext174_.
#ifndef ENEMY174_H
#define ENEMY174_H

#include "include/boss174.h"

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexList { void *textures; unsigned long count; };
struct NjMotion { void *mdata; unsigned long nb_frame; unsigned short type, inp_fn; };
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; NjMotion *motion; };                             // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc174 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// descripteur de coup des sondes DC (attack_probe_strike*, 8C05B694 et suivantes)
struct AttackDesc174 { long type; float power; float radius; float push; unsigned long flags; };

// ---- données du disque GC ---------------------------------------------------------------------
// tools/dc/enemy174.py (convert) génère gc_data174.cpp, qui remplace bp_dc.cpp (replis, sans disque).
enum { AT_BODY = 0, AT_TAIL = 1, AT_LAND = 2, AT_BURST = 3, AT_FALL = 4, AT_KINDS = 5 };
enum { MV_MAIN = 0, MV_CAMERA = 1, MV_COPY = 2, MV_KINDS = 3 };
#define EXT174_BP_WORDS (9 + 5 * 12 + 8 + 3 * 12)
extern const unsigned long *const ext174_bp_table;         // [4 difficultés][EXT174_BP_WORDS] ; 0 : entrées DC
// entrées GC de particleentrya33.dat citées par la ligne « @part174 » de goldragon_fx.cpp, 0x98 octets ; 0 : repli
#define EXT174_PTCL_N 21
#define EXT174_PTCL_WORDS 38
extern const unsigned long *const ext174_ptcl_table;

// Entrée de mouvement. Les réels et les entiers changent de sens d'une entrée à l'autre :
//  MAIN   : f souffle, boule, colonnes de lumière, rayon de l'atterrissage, marche, vol ; i rayons des sphères (3), PV et nombre des copies
//  CAMERA : f regard (y, z) et œil (y, z) sans boss, regard (y, z) face aux copies
//  COPY   : f œil (y, z) face aux copies, palier de PV en %
struct Move174 { float f[6]; long i[6]; };
struct Bp174 { void *stats; void *attack[AT_KINDS]; void *resist; Move174 *move[MV_KINDS]; };
void ext174_bp_get(Bp174 *out);                            // difficulté courante (8C480EC0)

// ---- sons -------------------------------------------------------------------------------------
// Premier id DC des sons du lot : ligne « @se174 » de goldragon.cpp, dans l'ordre. À accorder avec le paramètre
// first de add_sounds (tools/dc/enemy174.py) ; le dernier numéro doit rester sous 0x80 (sdShotPlay).
#define EXT174_SE 0x30020

typedef void (*Fn174)(void *);
typedef long (*FnL174)(void *);
#define VT174(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

}

#endif
