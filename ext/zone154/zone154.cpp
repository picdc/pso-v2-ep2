// Phase 154, intégration (docs/dc/256-ennemis-ep2-2.md) : tables de création et de ressources des ennemis de la
// zone 0x12 (Montagne, phase 152) avec les vrais ennemis de l'épisode II des lots A (ext/enemy154a) et B
// (ext/enemy154b). Une seule table pour les deux lots.
//   - préfixe : les 6 entrées de création et les 9 paires de ressources du Temple (8C2FA298, 8C2FA8A4), recopiées
//     comme dans ext/zone152/zone152.cpp et relues contre l'image par tools/dc/zone154.py. Aucun ennemi de
//     l'épisode I n'est placé. Les chargeurs restent : ressources communes et attack_probe nécessaires ; les autres
//     par prudence (le Gibbles copie la vtable du Delsaber, le Sinow Berill celle du Sinow Beat : non vérifié
//     qu'aucun slot gardé ne lit leurs ressources). Coût mesuré dans docs/dc/256 (levier de tas) ;
//   - ajouts : 0xD4 Sinow Berill / Spigell (4 enfants, comme la table GC 804991A8), 0xD5 Merillia / Meriltas,
//     0xD7 Ul / Zol Gibbon, 0xD8 Gibbles, 0xD9 Gee.
// Le Dolmolm (0xDD, phase 145) n'est plus dans la zone 0x12 : il reste à la zone 16 (ext/enemy145).
// tools/dc/zone154.py fait viser ces tables par l'entrée 18 de enemy_create_tables et de area_enemy_asset_lists
// (copie de ext/zone152/zones.json).
// @flags -O4

extern "C" {

// ---- lot A (ext/enemy154a) ----
void *ext154a_gibbon_create(void *rec);
void ext154a_gibbon_load_assets(void);
void ext154a_gibbon_release_assets(void);
void *ext154a_gibbles_create(void *rec);
void ext154a_gibbles_load_assets(void);
void ext154a_gibbles_release_assets(void);
// ---- lot B (ext/enemy154b) ----
void *ext154b_merillia_create(void *rec);
void ext154b_merillia_load_assets(void);
void ext154b_merillia_release_assets(void);
void *ext154b_gee_create(void *rec);
void ext154b_gee_load_assets(void);
void ext154b_gee_release_assets(void);
void *ext154b_berill_create(void *rec);
void ext154b_berill_load_assets(void);
void ext154b_berill_release_assets(void);

struct CE154 { unsigned long type; unsigned long create; float distance; unsigned long children; };
struct AE154 { unsigned long load; unsigned long release; };

#define ENE_TEMPLE 6        // entrées recopiées de 8C2FA298 (enemy_create_tables[0x11])
CE154 ext154_enemy_create[ENE_TEMPLE + 6] = {
    { 0x40, 0x8C038A7C, 250000.0f, 0 },          // TObjEneMoja_create (Hildebear)
    { 0x63, 0x8C03794C, 250000.0f, 0 },          // TObjEneShark_create (Evil Shark)
    { 0x60, 0x8C04D054, 250000.0f, 0 },          // TObjGrass_create (Grass Assassin)
    { 0x82, 0x8C0D4B24, 250000.0f, 4 },          // TObjEneMe3ShinowaReal_create (Sinow Beat)
    { 0xA0, 0x8C0BCFC0, 250000.0f, 0 },          // TObjEneSaver_create (Delsaber)
    { 0xA4, 0x8C0F4BE8, 250000.0f, 0 },          // TObjEneDf2Bringer_create (Chaos Bringer)
    { 0xD4, (unsigned long)ext154b_berill_create, 250000.0f, 4 },     // Sinow Berill / Spigell (GC : 4 enfants)
    { 0xD5, (unsigned long)ext154b_merillia_create, 250000.0f, 0 },   // Merillia / Meriltas
    { 0xD7, (unsigned long)ext154a_gibbon_create, 250000.0f, 0 },     // Ul / Zol Gibbon
    { 0xD8, (unsigned long)ext154a_gibbles_create, 250000.0f, 0 },    // Gibbles
    { 0xD9, (unsigned long)ext154b_gee_create, 250000.0f, 0 },        // Gee
    { 0xFFFF, 0, 250000.0f, 0 },
};

#define ASSET_TEMPLE 9      // paires recopiées de 8C2FA8A4 (area_enemy_asset_lists[0x11])
AE154 ext154_enemy_assets[ASSET_TEMPLE + 6] = {
    { 0x8C1083A0, 0x8C1083EC },                  // enemy_common_load_assets / release
    { 0x8C059EB8, 0x8C059EF8 },                  // attack_probe_create / release
    { 0x8C0387FC, 0x8C0389FC },                  // TObjEneMoja
    { 0x8C04CE34, 0x8C04CFF8 },                  // TObjGrass
    { 0x8C0548A8, 0x8C054910 },                  // TObjCGrass
    { 0x8C03769C, 0x8C0378B8 },                  // TObjEneShark
    { 0x8C0D46F4, 0x8C0D4B30 },                  // TObjEneMe3Shinowa
    { 0x8C0BCD04, 0x8C0BCF50 },                  // TObjEneSaver
    { 0x8C0F491C, 0x8C0F4C2C },                  // TObjEneDf2Bringer
    { (unsigned long)ext154b_berill_load_assets, (unsigned long)ext154b_berill_release_assets },
    { (unsigned long)ext154b_merillia_load_assets, (unsigned long)ext154b_merillia_release_assets },
    { (unsigned long)ext154a_gibbon_load_assets, (unsigned long)ext154a_gibbon_release_assets },
    { (unsigned long)ext154a_gibbles_load_assets, (unsigned long)ext154a_gibbles_release_assets },
    { (unsigned long)ext154b_gee_load_assets, (unsigned long)ext154b_gee_release_assets },
    { 0, 0 },
};

}
