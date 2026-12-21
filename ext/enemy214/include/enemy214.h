// Phase 214 (docs/dc/332-deldepth.md) : déclarations communes du module (deldepth.cpp, bp214.cpp, essai).
// Symboles exportés : préfixe ext214_.
#ifndef ENEMY214_H
#define ENEMY214_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjObject;
struct NjMotion { void *mdata; unsigned long nb_frame; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };          // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; NjMotion *motion; };                            // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc214 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

// ---- paramètres de combat ---------------------------------------------------------------------
// Entrée 0x30 de BattleParamEntry_lab.dat (GC, épisode II hors ligne). tools/dc/enemy214.py génère gc_data214.cpp
// (ext214_bp_table, [4 difficultés][41 mots]). Sans elle (gc_none.cpp) : stats, attaque et résistance de l'entrée
// DC 48 (Pofuilly Slime, même indice 0x30) ; mouvement : constantes du Slime DC (voir bp214.cpp).
struct Bp214Move {                  // entrée de mouvement (0x30), lue comme le GC
    float swim_accel;               // +0x00 : accélération et freinage de la nage
    float swim_max;                 // +0x04 : vitesse maximale de nage
    float f_08[4];
    long tech_level;                // +0x18 : niveau de Barta, Megid et Ra Barta (mine)
    long turn;                      // +0x1C : rotation de l'état 6 (BAMS par image, fois sin)
    long f_20[4];
};
struct Bp214 { void *stats; void *attack; void *resist; Bp214Move *move; };
void ext214_bp_get(Bp214 *out);                    // bp214.cpp : difficulté courante (8C480EC0)
extern const unsigned long *const ext214_bp_table;

typedef void (*Fn214)(void *);
typedef long (*FnL214)(void *);
#define VT214(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

void *ext214_deldepth_create(void *rec);
void ext214_deldepth_load_assets(void);
void ext214_deldepth_release_assets(void);

}

#endif
