// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : tables de création et de ressources de la zone 0x12
// (phase 152) pour la démonstration du lot B : ennemis du Temple (recopiés de 8C2FA298 et 8C2FA8A4, comme
// ext/zone152/zone152.cpp) + 0xD4 Sinow Berill, 0xD5 Merillia / Meriltas, 0xD9 Gee. Le Dolmolm n'y est pas :
// les Merillia du set GC le remplaçaient en phase 152. tools/dc/enemy154b.py fait viser ces tables par
// l'entrée 18 de enemy_create_tables et de area_enemy_asset_lists (copie de ext/zone152/zones.json) et relit
// le préfixe recopié contre l'image.
// Pour l'intégration des lots A et B : ne garder qu'une table, en reprenant les trois lignes 0xD4, 0xD5, 0xD9
// et les trois paires de ressources ci-dessous.
// @flags -O4

extern "C" {

void *ext154b_merillia_create(void *rec);
void ext154b_merillia_load_assets(void);
void ext154b_merillia_release_assets(void);
void *ext154b_gee_create(void *rec);
void ext154b_gee_load_assets(void);
void ext154b_gee_release_assets(void);
void *ext154b_berill_create(void *rec);
void ext154b_berill_load_assets(void);
void ext154b_berill_release_assets(void);

struct CE154b { unsigned long type; unsigned long create; float distance; unsigned long children; };
struct AE154b { unsigned long load; unsigned long release; };

#define ENE_TEMPLE 6        // entrées recopiées de 8C2FA298 (enemy_create_tables[0x11])
CE154b ext154b_enemy_create[ENE_TEMPLE + 4] = {
    { 0x40, 0x8C038A7C, 250000.0f, 0 },          // TObjEneMoja_create (Hildebear)
    { 0x63, 0x8C03794C, 250000.0f, 0 },          // TObjEneShark_create (Evil Shark)
    { 0x60, 0x8C04D054, 250000.0f, 0 },          // TObjGrass_create (Grass Assassin)
    { 0x82, 0x8C0D4B24, 250000.0f, 4 },          // TObjEneMe3ShinowaReal_create (Sinow Beat)
    { 0xA0, 0x8C0BCFC0, 250000.0f, 0 },          // TObjEneSaver_create (Delsaber)
    { 0xA4, 0x8C0F4BE8, 250000.0f, 0 },          // TObjEneDf2Bringer_create (Chaos Bringer)
    { 0xD4, (unsigned long)ext154b_berill_create, 250000.0f, 4 },     // Sinow Berill / Spigell (GC : 4 enfants)
    { 0xD5, (unsigned long)ext154b_merillia_create, 250000.0f, 0 },   // Merillia / Meriltas
    { 0xD9, (unsigned long)ext154b_gee_create, 250000.0f, 0 },        // Gee
    { 0xFFFF, 0, 250000.0f, 0 },
};

#define ASSET_TEMPLE 9      // paires recopiées de 8C2FA8A4 (area_enemy_asset_lists[0x11])
AE154b ext154b_enemy_assets[ASSET_TEMPLE + 4] = {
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
    { (unsigned long)ext154b_gee_load_assets, (unsigned long)ext154b_gee_release_assets },
    { 0, 0 },
};

}
