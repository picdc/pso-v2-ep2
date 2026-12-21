// Phase 230 (docs/dc/350-dolmolm-fonds-marins.md) : Dolmolm et Dolmdarl (type 0xDD) dans les Fonds marins.
//
// La classe est celle de la phase 145 (ext/enemy145/dolmolm.cpp). Ici :
//   - fiches de combat de l'épisode II (BattleParamEntry_lab.dat du GC, chargé par ext175_battle_params) : entrées GC du
//     Dolmolm et du Dolmdarl ; mouvement : la même fiche (move_dc.cpp : pas de table à part) ;
//   - sons : six sons GC ajoutés à se_tower.mlt (banque 3, 0x60..0x65, muets dans la Tour) par tools/dc/zone230.py ;
//   - chargement après l'init des Fonds marins (ext199_area_init), libération avant la leur.
// @flags -O4
extern "C" {

struct Vec3f { float x, y, z; };
struct Dolm {                     // champs lus ici (ext/enemy145/include/enemy145.h)
    char _pad_0000[0x18];
    void **vt;                    // +0x018
    char _pad_001C[0x3C - 0x1C];
    Vec3f pos;                    // +0x03C
    char _pad_0048[0x30A - 0x48];
    short phase;                  // +0x30A
    char _pad_030C[0x350 - 0x30C];
    long variant;                 // +0x350 : 0 Dolmolm, 2 Dolmdarl
};

extern long ext145_bp_stats[2], ext145_bp_attack[2], ext145_bp_resist[2], ext145_bp_move[2];
void *ext145_dolm_create(void *rec);
void ext145_dolm_load_assets(void);
void ext145_dolm_release_assets(void);
void ext199_area_init(void);
void ext199_area_release(void);
long ext166_variant(void);
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54

#define VAR_FIRST 19                                     // Fonds marins : variantes 19 à 22 (phase 199)
#define VAR_LAST 22

// BattleParamEntry_lab.dat (GC) : Dolmolm, Dolmdarl
static const long gc_stats[2] = { 0x4F, 0x50 }, gc_attack[2] = { 0x54, 0x55 }, gc_resist[2] = { 0x4E, 0x4F };

// ---- sons : GC (TObjEneDolmOlm) vt93 0x4003AD00, vt96 0x4003A801, vt95 0x4003A802, vt94 0x4003B203, danse 0x4003A804,
// recul 0x4003B205 ; ids DC dans l'ordre de tools/dc/zone230.py
#define DOLM_SE 0x30060
static void se(Dolm *e, long k) { snd_play_se_at_pos(DOLM_SE + k, &e->pos, 0, 0); }
static void move_se(Dolm *e) { se(e, e->phase == 10 ? 5 : 0); }        // slot 93 ; recul
static void attack_se(Dolm *e) { se(e, e->phase == 11 ? 4 : 3); }      // slot 94 ; danse
static void hit_se(Dolm *e) { se(e, 2); }                              // slot 95
static void death_se(Dolm *e) { se(e, 1); }                            // slot 96
static void flee_se(Dolm *e) { (void)e; }                              // slot 97 : pas de son GC
static const char *get_name(Dolm *e) { return e->variant ? "Dolmdarl" : "Dolmolm"; }   // slot 13 : sinon « Unknown »

void *ext230_dolm_create(void *rec) {
    Dolm *e = (Dolm *)ext145_dolm_create(rec);
    if (e && e->vt) {                     // vtable du Dolmolm (copie faite au chargement)
        e->vt[2 + 13] = (void *)get_name;
        e->vt[2 + 93] = (void *)move_se;
        e->vt[2 + 94] = (void *)attack_se;
        e->vt[2 + 95] = (void *)hit_se;
        e->vt[2 + 96] = (void *)death_se;
        e->vt[2 + 97] = (void *)flee_se;
    }
    return e;
}

static long dolm_on;

void ext230_area_init(void) {
    long v = ext166_variant();
    ext199_area_init();
    dolm_on = v >= VAR_FIRST && v <= VAR_LAST;
    if (!dolm_on)
        return;
    for (long k = 0; k < 2; k++) {
        ext145_bp_stats[k] = gc_stats[k];
        ext145_bp_attack[k] = gc_attack[k];
        ext145_bp_resist[k] = ext145_bp_move[k] = gc_resist[k];
    }
    ext145_dolm_load_assets();
}

void ext230_area_release(void) {
    if (dolm_on) {
        ext145_dolm_release_assets();
        dolm_on = 0;
    }
    ext199_area_release();
}

}
