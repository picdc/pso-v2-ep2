// @flags -O4
// Phase 313 (docs/dc/433-quetes-cote-de-nuit-image.md) : TObjNpcLappy (type 0x45 des placements) dans la zone 0x12, pour
// q216 et q239. Le DC a la classe (fabrique 8C15DE84, table des ennemis de la Forêt) ; elle prend le modèle du Rag Rappy
// (TObjEneLappy_model), chargé par TObjEneLappy_load_assets (8C05028C), comme dans la Forêt. Les fichiers du modèle
// (bm_ene_lappy*.bml, re3_b_lappy_base_*.pvm) ne sont pas dans l'archive des jungles : posés seuls sur le disque, où le
// lecteur les cherche après l'archive (docs/arch/11 §4 de pso-v2-decomp).
// Ressources chargées en quête seulement, dans les jungles (variantes 0 à 5) et la Côte de nuit (27). Ailleurs, rien.
extern "C" {

void *TObjNpcLappy_create(void *rec);                    // 8C15DE84
void TObjEneLappy_load_assets(void);                     // 8C05028C
void TObjEneLappy_release_assets(void);                  // 8C0503DC
extern long is_in_quest;                                 // 8C4ED300
// @sym 8C15DE84 TObjNpcLappy_create
// @sym 8C05028C TObjEneLappy_load_assets
// @sym 8C0503DC TObjEneLappy_release_assets
// @sym 8C4ED300 is_in_quest
long ext166_variant(void);

#define VAR_JUNGLE_LAST 5
#define VAR_NIGHT_COAST 27

static long on313;

long ext313_quest_jungle(void) {
    long v = ext166_variant();
    return v == VAR_NIGHT_COAST || (is_in_quest && v >= 0 && v <= VAR_JUNGLE_LAST);
}

void *ext313_npc_lappy_create(void *rec) {
    if (!on313)
        return 0;
    return TObjNpcLappy_create(rec);
}

void ext313_npc_lappy_load_assets(void) {
    on313 = ext313_quest_jungle();
    if (on313)
        TObjEneLappy_load_assets();
}

void ext313_npc_lappy_release_assets(void) {
    if (on313)
        TObjEneLappy_release_assets();
    on313 = 0;
}

}
