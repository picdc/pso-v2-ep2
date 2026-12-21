// @unit loot202
// @flags -O4
// Phase 202 (docs/dc/320-butin-ep2.md) : butin de l'épisode 2. ITEMPT.AFS et ITEMRT.AFS ont 80 entrées : les 40 du DC, puis
// les 40 tables GC de l'épisode 2 (ItemPTl*, ItemRTl*) au format V2, écrites par tools/dc/items176.py. En partie
// d'épisode 2 (quest_floor_maps_active 2 : quête à zones >= 0x12 ; 3 : jeu libre), le jeu charge l'entrée + 40.
extern "C" {
extern long quest_floor_maps_active;                    // 8C527F44 (phase 148, ext/zone190)
void item_drop_item_pt_load(void);                      // 8C219DE0 (détournée ici)
void item_drop_rare_table_load(void);                   // 8C219E60 (détournée ici)
}
// @sym 8C527F44 quest_floor_maps_active
// @sym 8C219DE0 item_drop_item_pt_load
// @sym 8C219E60 item_drop_rare_table_load

#define EP2_TABLES 40

extern "C" {
long ext202_loot_loaded = -1;                           // décalage des tables chargées ; -1 : aucune

static long wanted(void) { return quest_floor_maps_active >= 2 ? EP2_TABLES : 0; }

// appelée par les deux chargeurs, juste avant la lecture de l'entrée
long ext202_loot_offset(void) {
    ext202_loot_loaded = wanted();
    return ext202_loot_loaded;
}

// à chaque entrée dans une zone (area_create_item_objects) : l'épisode a pu changer (début de partie, quête)
void ext202_loot_check(void) {
    if (wanted() != ext202_loot_loaded) {
        item_drop_item_pt_load();
        item_drop_rare_table_load();
    }
}
}
