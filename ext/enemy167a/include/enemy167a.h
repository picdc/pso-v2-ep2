// Phase 167, lot A (docs/dc/277-gi-gue.md) : déclarations communes à gigue.cpp, bp167a.cpp et à l'essai
// selftest_gigue.cpp. Symboles exportés : préfixe ext167a_.
#ifndef ENEMY167A_H
#define ENEMY167A_H

extern "C" {

struct Vec3f { float x, y, z; };
struct Ang3 { long x, y, z; };
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; void *motion; };                             // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier libre, modèles et motions dans l'ordre du BML
struct BmlDesc167a { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- données du disque GC (générées par tools/dc/enemy167a.py, hors dépôt) ---------------------
// Combat : [4 difficultés][stats 9, attaque 12, résistances 8, mouvement 12 mots], BattleParamEntry_lab.dat
// (épisode II hors ligne), indice 0x1A pour les quatre parties. 0 : entrées DC 0x1A (Nano Dragon).
extern const unsigned long *const ext167a_bp_table;
// Particules GC 0x201..0x206 (particleentrya23.dat, entrées 1 à 6), au format DC (0x98 octets).
// 0 : particules DC voisines.
extern const unsigned long *const ext167a_particle_table;
struct Bp167a { void *stats; void *attack; void *resist; void *move; };
void ext167a_bp_get(Bp167a *out);                  // difficulté courante (difficulty, 8C480EC0)

// ---- sons : banque 3 de la banque de zone, ids DC réservés au lot, dans l'ordre de la ligne @se167a ----
#define EXT167A_SE_GIGUE 0x30076

// ---- interface ----------------------------------------------------------------------------------
void ext167a_gigue_load_assets(void);
void ext167a_gigue_release_assets(void);
void *ext167a_gigue_create(void *rec);

typedef void (*Fn167a)(void *);
#define VT167A(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

}

#endif
