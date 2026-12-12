// Phase 152 (docs/dc/255-zone-ep2-1.md) : première zone de l'épisode II sur le DC, zone 0x12 = carte GC
// map_jungle04_00 (Montagne, zone GC 0x1A) convertie par tools/convert (F7).
//
// La zone 0x12 est une entrée de plus des 15 tables de zone déplacées par tools/dc/relocate.py
// (ext/zone152/zones.json, même recette que la phase 148). Ce fichier fournit ce que ces entrées visent :
//   - ext152_area_init : l'init de la zone (celle du Temple, 8C256A18 area_versus2_init, avec la banque
//     de sons de la zone « se_jungle.mlt » et la lumière GC de jungle04) ; la libération reste celle du
//     Temple (8C256A78) ;
//   - ext152_map_pairs : la paire de noms de fichiers {PVM, base des fichiers} de la carte ;
//   - ext152_object_create : la table de création des objets du Temple (8C2F7630, recopiée) + le
//     téléporteur de zone 0x0002 (TObjAreaWarpForest, sortie vers la ville) + 0x000E TObjRoomId ;
//   - ext152_enemy_create / ext152_enemy_assets : ennemis du Temple (8C2FA298, 8C2FA8A4) + Dolmolm 0xDD
//     (ext/enemy145/dolmolm.cpp), dont les sons sont branchés sur la banque de la zone (ids 0x30044..0x30049,
//     ajoutés à la fin de la banque 3 de se_duel02.mlt par tools/convert se-add) sans passer par
//     remap_enemy_se_id ;
//   - ext152_bgm_name : nom de la musique de quête n° 12 (« jungle.adx », copie de la piste GC), posé dans
//     quest_bgm_name_table (mot 8C336874) par le talon.
// Les deux premières tables recopiées sont relues contre l'image par tools/dc/zone152.py.
// @flags -O4
#include "include/zone152.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
int snd_load_se_bank_file(const char *name);              // 8C05FBD8
void area_load_shared_assets(void);                       // 8C122EC8
void area_open_gsl_archive(void);                         // 8C1A8C10
void current_area_load_object_assets(void);               // 8C033EF4
void current_area_load_enemy_assets(void);                // 8C03C6F0
void area_apply_light_params(void);                       // 8C013FC8 (zones148 : zone > 0x11 -> lumière 0x11)
void lights_setup_from_params(const void *entry);         // 8C0142D8 (LightEntry de 0x44 octets)
void area_create_common_objects(void);                    // 8C122F68
void gsl_close_archive(void);                             // 8C1A8708
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54
extern unsigned long use_ultimate_maps;                   // 8C45C920
extern unsigned long difficulty;                          // 8C480EC0

// ---- Dolmolm (ext/enemy145/dolmolm.cpp) ----------------------------------------------------------
void *ext145_dolm_create(void *rec);
void ext145_dolm_load_assets(void);
void ext145_dolm_release_assets(void);

// ---- lumière : entrées GC 0x1A (normal) et 0x4A (ultime) de lightentry.bin, générées par
// tools/dc/zone152.py (gc_light.cpp, hors dépôt) ; sans elles (light_dc.cpp) : lumière du Temple.
extern const unsigned long *const ext152_light;

// ---- zone ------------------------------------------------------------------------------------
static const char se_bank[] = "se_jungle.mlt";
static const char map_pvm[] = "map_jungle04";
static const char map_base[] = "map_jungle04_00";
const char *ext152_map_pairs[2] = { map_pvm, map_base };
extern const char ext152_bgm_name[] = "jungle.adx";   // extern : un const C++ serait local

void ext152_area_init(void) {
    snd_load_se_bank_file(se_bank);
    area_load_shared_assets();
    area_open_gsl_archive();
    current_area_load_object_assets();
    current_area_load_enemy_assets();
    if (ext152_light)
        lights_setup_from_params(ext152_light + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    gsl_close_archive();
}

// ---- sons du Dolmolm : ids DC de la banque 3 de se_jungle.mlt, dans l'ordre de tools/dc/zone152.py ------
// GC (TObjEneDolmOlm, remap_enemy_se_id) : vt93 0x4003AD00, vt96 0x4003A801, vt95 0x4003A802, vt94 0x4003B203,
// danse (80300B54) 0x4003A804, recul (80301014) 0x4003B205.
#define DOLM_SE 0x30044
static void dolm152_se(Ene152 *e, long k) { snd_play_se_at_pos(DOLM_SE + k, &e->pos, 0, 0); }
static void dolm152_move_se(Ene152 *e) { dolm152_se(e, e->phase == 10 ? 5 : 0); }    // slot 93 ; recul : B205
static void dolm152_attack_se(Ene152 *e) { dolm152_se(e, e->phase == 11 ? 4 : 3); }  // slot 94 ; danse : A804
static void dolm152_hit_se(Ene152 *e) { dolm152_se(e, 2); }                          // slot 95
static void dolm152_death_se(Ene152 *e) { dolm152_se(e, 1); }                        // slot 96
static void dolm152_flee_se(Ene152 *e) { (void)e; }                                  // slot 97 : pas de son GC

void *ext152_dolm_create(void *rec) {
    Ene152 *e = (Ene152 *)ext145_dolm_create(rec);
    if (e && e->vt) {                     // vtable du Dolmolm (copie de TObjEneBeast faite au chargement)
        e->vt[2 + 93] = (void *)dolm152_move_se;
        e->vt[2 + 94] = (void *)dolm152_attack_se;
        e->vt[2 + 95] = (void *)dolm152_hit_se;
        e->vt[2 + 96] = (void *)dolm152_death_se;
        e->vt[2 + 97] = (void *)dolm152_flee_se;
    }
    return e;
}

// ---- tables de création (CreationEntry : type, fabrique, distance au carré, enfants) ------------------
struct CE152 { unsigned long type; unsigned long create; float distance; unsigned long children; };
struct AE152 { unsigned long load; unsigned long release; };

#define OBJ_TEMPLE 46       // entrées recopiées de 8C2F7630 (object_create_tables[0x11]), relues par zone152.py
CE152 ext152_object_create[OBJ_TEMPLE + 3] = {
    { 0x0000, 0x8C08A784, 250000.0f, 0 },        // TObjPlayerSet_create
    { 0x0004, 0x8C0EDC0C, 84100.0f, 0 },         // TObjLight_create
    { 0x0006, 0x8C101198, 250000.0f, 0 },        // TObjEnvSound_create
    { 0x0007, 0x8C136B1C, 250000.0f, 0 },        // TObjFogCollision_create
    { 0x001E, 0x8C255390, 100000000.0f, 0 },     // TLensFlare_create
    { 0x01A8, 0x8C25540C, 250000.0f, 0 },        // lens_flare_task_create
    { 0x0001, 0x8C080804, 40000.0f, 0 },         // TObjParticle_create
    { 0x01A0, 0x8C256C5C, 250000.0f, 0 },        // TODoorVS2Door01_create
    { 0x01A1, 0x8C257644, 250000.0f, 0 },        // TOVS2Wreck01_create
    { 0x01A2, 0x8C257718, 250000.0f, 0 },        // TOVS2Wreck02_create
    { 0x01A3, 0x8C2577EC, 250000.0f, 0 },        // TOVS2Wreck03_create
    { 0x01A4, 0x8C2578C0, 250000.0f, 0 },        // TOVS2Wreck04_create
    { 0x01A5, 0x8C257994, 250000.0f, 0 },        // TOVS2Wreck05_create
    { 0x01A6, 0x8C257A68, 250000.0f, 0 },        // TOVS2Wreck06_create
    { 0x01A7, 0x8C257C74, 250000.0f, 0 },        // TOVS2Wall01_create
    { 0x0014, 0x8C1A1968, 250000.0f, 0 },        // TObjMapCsn_create
    { 0x0161, 0x8C1E493C, 250000.0f, 0 },        // TOContainerAncientItemCommon_create
    { 0x0162, 0x8C0342FC, 250000.0f, 0 },        // TOContainerAncientItemRare_create
    { 0x0163, 0x8C1E535C, 250000.0f, 0 },        // TOContainerAncientEnemyCommon_create
    { 0x0164, 0x8C034338, 250000.0f, 0 },        // TOContainerAncientEnemyRare_create
    { 0x000A, 0x8C13E1B0, 250000.0f, 0 },        // TOMineIcon01_create
    { 0x000B, 0x8C13E474, 250000.0f, 0 },        // TOMineIcon02_create
    { 0x000C, 0x8C13E760, 250000.0f, 0 },        // TOMineIcon03_create
    { 0x000D, 0x8C13EA4C, 250000.0f, 0 },        // TOMineIcon04_create
    { 0x0008, 0x8C188688, 250000.0f, 0 },        // TObjEvtCollision_create
    { 0x0082, 0x8C080E18, 250000.0f, 0 },        // TObjLazerFenceNorm_create
    { 0x0096, 0x8C0813DC, 250000.0f, 0 },        // TObjLazerFenceExtra_create
    { 0x0083, 0x8C11DC40, 250000.0f, 0 },        // TObjLazerFence4_create
    { 0x0084, 0x8C113DA8, 250000.0f, 0 },        // TLazerFenceSw_create
    { 0x0003, 0x8C034010, 250000.0f, 0 },        // TObjMapWarpForest_create
    { 0x0090, 0x8C130AF8, 250000.0f, 0 },        // TOKeyGenericSw_create
    { 0x00C0, 0x8C135558, 250000.0f, 0 },        // TOKeyCave01_create
    { 0x0101, 0x8C162C48, 250000.0f, 0 },        // TOKeyMachine01_create
    { 0x01A9, 0x8C11A8CC, 250000.0f, 0 },        // TObjHashiVersus1_create
    { 0x01AA, 0x8C11AAF4, 250000.0f, 0 },        // TObjHashiVersus2_create
    { 0x001F, 0x8C0342B8, 250000.0f, 0 },        // TObjRaderHideCol_create
    { 0x0022, 0x8C261C20, 250000.0f, 0 },        // TOKeyCol_create
    { 0x0023, 0x8C262C1C, 250000.0f, 0 },        // TOAttackableCol_create
    { 0x0020, 0x8C261450, 250000.0f, 0 },        // TOSwitchItem_create
    { 0x0021, 0x8C2618B0, 250000.0f, 0 },        // TOSymbolchatColli_create
    { 0x0165, 0x8C1E4C78, 250000.0f, 0 },        // TOContainerAncientItemNone_create
    { 0x00DE, 0x8C263648, 250000.0f, 0 },        // TODummyKeyCave01_create
    { 0x0024, 0x8C263DD8, 250000.0f, 0 },        // TOSwitchAttack_create
    { 0x008B, 0x8C086224, 250000.0f, 0 },        // TObjComputer_create
    { 0x0025, 0x8C266504, 250000.0f, 0 },        // TOSwitchTimer_create
    { 0x0026, 0x8C268DDC, 250000.0f, 0 },        // TOChatSensor_create
    { 0x0002, 0x8C033FCC, 250000.0f, 0 },        // TObjAreaWarpForest_create (table de la ville) : sortie
    { 0x000E, 0x8C1858FC, 250000.0f, 0 },        // TObjRoomId_create (table de la forêt) : salle des joueurs
    { 0xFFFF, 0, 250000.0f, 0 },
};

#define ENE_TEMPLE 6        // entrées recopiées de 8C2FA298 (enemy_create_tables[0x11])
CE152 ext152_enemy_create[ENE_TEMPLE + 2] = {
    { 0x40, 0x8C038A7C, 250000.0f, 0 },          // TObjEneMoja_create (Hildebear)
    { 0x63, 0x8C03794C, 250000.0f, 0 },          // TObjEneShark_create (Evil Shark)
    { 0x60, 0x8C04D054, 250000.0f, 0 },          // TObjGrass_create (Grass Assassin)
    { 0x82, 0x8C0D4B24, 250000.0f, 4 },          // TObjEneMe3ShinowaReal_create (Sinow Beat)
    { 0xA0, 0x8C0BCFC0, 250000.0f, 0 },          // TObjEneSaver_create (Delsaber)
    { 0xA4, 0x8C0F4BE8, 250000.0f, 0 },          // TObjEneDf2Bringer_create (Chaos Bringer)
    { 0xDD, (unsigned long)ext152_dolm_create, 250000.0f, 0 },   // Dolmolm / Dolmdarl (phase 145)
    { 0xFFFF, 0, 250000.0f, 0 },
};

#define ASSET_TEMPLE 9      // paires recopiées de 8C2FA8A4 (area_enemy_asset_lists[0x11])
AE152 ext152_enemy_assets[ASSET_TEMPLE + 2] = {
    { 0x8C1083A0, 0x8C1083EC },                  // enemy_common_load_assets / release
    { 0x8C059EB8, 0x8C059EF8 },                  // attack_probe_create / release
    { 0x8C0387FC, 0x8C0389FC },                  // TObjEneMoja
    { 0x8C04CE34, 0x8C04CFF8 },                  // TObjGrass
    { 0x8C0548A8, 0x8C054910 },                  // TObjCGrass
    { 0x8C03769C, 0x8C0378B8 },                  // TObjEneShark
    { 0x8C0D46F4, 0x8C0D4B30 },                  // TObjEneMe3Shinowa
    { 0x8C0BCD04, 0x8C0BCF50 },                  // TObjEneSaver
    { 0x8C0F491C, 0x8C0F4C2C },                  // TObjEneDf2Bringer
    { (unsigned long)ext145_dolm_load_assets, (unsigned long)ext145_dolm_release_assets },
    { 0, 0 },
};

}
