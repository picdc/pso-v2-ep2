// Phase 184 (docs/dc/298-tour.md) : monstres de la Tour. Ressources chargées dans cette carte seulement, et type 0x61
// partagé : Del Lily dans la Tour, Poison Lily du DC ailleurs (Temple).
// @flags -O4

extern "C" {

struct AE184 { void (*load)(void); void (*release)(void); };

long ext166_variant(void);
#define VAR_TOWER 17

#define PAIR184(n) void n##_load_assets(void); void n##_release_assets(void);
PAIR184(ext154a_gibbles) PAIR184(ext167a_gigue) PAIR184(ext167b_mericarol)
PAIR184(ext184a_delbiter) PAIR184(ext184b_recobox) PAIR184(ext184c_epsilon) PAIR184(ext184d_illgill) PAIR184(ext184d_lily)
PAIR184(common184) PAIR184(probe184) PAIR184(lookat184)
// @sym 8C1083A0 common184_load_assets
// @sym 8C1083EC common184_release_assets
// @sym 8C059EB8 probe184_load_assets
// @sym 8C059EF8 probe184_release_assets
// @sym 8C0871E0 lookat184_load_assets
// @sym 8C087448 lookat184_release_assets

#define ROW184(n) { n##_load_assets, n##_release_assets }
extern const AE184 ext184_enemy_assets[];
const AE184 ext184_enemy_assets[12] = {
    ROW184(common184), ROW184(probe184), ROW184(ext154a_gibbles), ROW184(ext167a_gigue), ROW184(ext167b_mericarol),
    ROW184(ext184a_delbiter), ROW184(ext184b_recobox), ROW184(ext184c_epsilon), ROW184(ext184d_illgill), ROW184(ext184d_lily),
    ROW184(lookat184), { 0, 0 },
};

void *ext184d_lily_create(void *rec);
void *flower_create184(void *rec);
// @sym 8C05CCD0 flower_create184

void *ext184_flower_create(void *rec) {
    return ext166_variant() == VAR_TOWER ? ext184d_lily_create(rec) : flower_create184(rec);
}

}
