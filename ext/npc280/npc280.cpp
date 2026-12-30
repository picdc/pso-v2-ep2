// @flags -O4
// Phase 280 (docs/dc/365-pnj-cote-de-nuit.md) : TObjNpcEnemy (type 0x33 des placements) dans la zone 0x12, pour q201.
// Au GC, TObjNpcEnemy (fabrique 802D7118) est un PNJ qui dessine le modèle d'un ennemi enregistré sous un numéro (rotation
// x de la fiche ; 7 dans q201 = le Bm3Fly de l'épisode I). Dans la Côte de nuit du GC, aucune classe chargée n'enregistre ce
// numéro : le PNJ n'a pas de modèle, il ne se dessine pas, mais il parle (talk, étiquette : +0x38, +0x3C de la fiche).
// Ici : un PNJ de la ville du DC (TObjNpcMaleBase, 0x08), sans rendu ni ombre (vtable recopiée, slots 2 et 3 vides).
// Modèle (BM_N_EBM_I_BODY.BML, fichier du disque) chargé seulement dans la Côte de nuit (variante 27) ; phase 313 : aussi
// dans les jungles en quête (variantes 0 à 5 ; q239 : Montagne), même règle que TObjNpcLappy (ext/npc313).
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
extern "C" {

void *TObjNpcMaleBase_create(void *rec);                 // 8C11FBC0
void TObjNpcMaleBase_load_assets(void);                  // 8C11FB5C
void TObjNpcMaleBase_release_assets(void);               // 8C11FBA0
void npc_male_motion_data_bind(void);                    // 8C11FAC4 : animations des PNJ hommes = celles du joueur
void npc_male_motion_data_unbind(void);                  // 8C11FAD8
extern void *vtable_TObjNpcMaleBase[];                   // 8C275D38 : 2 mots d'en-tête + 98 slots
// @sym 8C11FBC0 TObjNpcMaleBase_create
// @sym 8C11FB5C TObjNpcMaleBase_load_assets
// @sym 8C11FBA0 TObjNpcMaleBase_release_assets
// @sym 8C11FAC4 npc_male_motion_data_bind
// @sym 8C11FAD8 npc_male_motion_data_unbind
// @sym 8C275D38 vtable_TObjNpcMaleBase
long ext166_variant(void);
extern long is_in_quest;                                 // 8C4ED300
// @sym 8C4ED300 is_in_quest

#define VAR_JUNGLE_LAST 5
#define VAR_NIGHT_COAST 27
#define VT_WORDS 100
struct Obj280 { char _pad_0000[0x18]; void **vt; };

static void *vt280[VT_WORDS];
static long on280;

static void nothing280(void *o) { (void)o; }

void *ext280_npc_enemy_create(void *rec) {
    if (!on280)
        return 0;
    Obj280 *o = (Obj280 *)TObjNpcMaleBase_create(rec);
    if (o)
        o->vt = vt280;
    return o;
}

void ext280_npc_enemy_load_assets(void) {
    long v = ext166_variant();
    on280 = v == VAR_NIGHT_COAST || (is_in_quest && v >= 0 && v <= VAR_JUNGLE_LAST);
    if (!on280)
        return;
    for (long i = 0; i < VT_WORDS; i++)
        vt280[i] = vtable_TObjNpcMaleBase[i];
    vt280[2 + 2] = (void *)nothing280;                   // render
    vt280[2 + 3] = (void *)nothing280;                   // render_shadows
    npc_male_motion_data_bind();                         // phase 484 : la ville le fait à part ; sans lui, animations lues à l'adresse 0
    TObjNpcMaleBase_load_assets();
}

void ext280_npc_enemy_release_assets(void) {
    if (on280) {
        TObjNpcMaleBase_release_assets();
        npc_male_motion_data_unbind();
    }
    on280 = 0;
}

}
