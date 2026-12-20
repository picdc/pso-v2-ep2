// Phase 168, lot A (docs/dc/280-gal-gryphon.md) : déclarations communes au lot (gryphon.cpp, gryphon_fx.cpp,
// bp168.cpp, essai) et interface avec l'arène. Symboles exportés : préfixe ext168_.
#ifndef ENEMY168_H
#define ENEMY168_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexName { void *filename; unsigned long attr; unsigned long texaddr; };
struct NjTexList { NjTexName *textures; unsigned long count; };
struct NjObject;
struct NjMotion { void *mdata; unsigned long nb_frame; unsigned short type, inp_fn; };
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; NjMotion *motion; };                             // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc168 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// descripteur de coup des sondes DC (attack_probe_strike*, 8C05B694 et suivantes)
struct AttackDesc168 { long type; float power; float radius; float push; unsigned long flags; };

// ---- données du disque GC ---------------------------------------------------------------------
// tools/dc/enemy168.py (convert) génère gc_data168.cpp, qui remplace bp_dc.cpp (replis, sans disque).
enum { EXT168_ATTACKS = 5, EXT168_MOVES = 3 };
#define EXT168_BP_WORDS (9 + 5 * 12 + 8 + 3 * 12)
extern const unsigned long *const ext168_bp_table;         // [4 difficultés][EXT168_BP_WORDS] ; 0 : entrées DC
// entrées GC 0x200..0x225 (particleentrya30.dat ; le DC n'a que 0x200 entrées), 0x98 octets ; 0 : entrées DC
#define EXT168_PTCL_FIRST 0x200
#define EXT168_PTCL_N 38
#define EXT168_PTCL_WORDS 38
extern const unsigned long *const ext168_ptcl_table;
const unsigned long *ext168_ptcl(void);   // ext168_ptcl_table, pour le code résident (phase 192 : 0 sans le module)

// entrée de script GC (0x48 octets) : une phase, sa durée et ses paramètres tirés au hasard
struct ScriptInt { long v, rnd; };
struct ScriptFloat { float v, rnd; };
struct ScriptEntry {
    long phase;
    short frames, frames_rnd;       // durée (-1 : la phase finit seule) + hasard
    ScriptInt i[4];                 // +0x08
    ScriptFloat f[4];               // +0x28
};
#define EXT168_SCRIPTS 29
extern const ScriptEntry *const ext168_scripts;
extern const unsigned short ext168_script_first[EXT168_SCRIPTS];   // première entrée de chaque script

struct Bp168 { void *stats; void *attack[EXT168_ATTACKS]; void *resist; void *move[EXT168_MOVES]; };
void ext168_bp_get(Bp168 *out);                            // difficulté courante (8C480EC0)

// ---- sons -------------------------------------------------------------------------------------
// Premier id DC des sons du lot : ligne « @se168 » de gryphon.cpp, dans l'ordre. À accorder avec le paramètre
// first de add_sounds (tools/dc/enemy168.py) ; le dernier numéro doit rester sous 0x80 (sdShotPlay).
#define EXT168_SE 0x30040

// ---- arène ------------------------------------------------------------------------------------
// Crochets facultatifs, nuls au départ : l'arène les remplit (GC 800670EC, 80067158, 8006719C).
struct Arena168 {
    void (*push)(Vec3f *at, AttackDesc168 *d);      // herbe et dalles : coup au sol
    void (*pillars)(Vec3f *at, AttackDesc168 *d);   // piliers : corps ou ailes
    void (*pillar_demo)(void);                      // image 265 de l'entrée : chute d'un pilier
};
extern Arena168 ext168_arena;              // arena168.cpp : résident (phase 192)

void *ext168_gryphon_create(void *rec);
void ext168_gryphon_load_assets(void);
void ext168_gryphon_release_assets(void);
void *ext168_gryphon_get(void);                            // le boss présent, ou 0
void ext168_gryphon_get_camera_points(Vec3f *at, Vec3f *eye);   // pour camera_set_player_relative_view

typedef void (*Fn168)(void *);
typedef long (*FnL168)(void *);
#define VT168(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

}

#endif
