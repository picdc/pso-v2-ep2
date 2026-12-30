// @flags -O4
// Phase 448 (docs/dc/615-pnj-a-modele.md) : deux PNJ de quête à modèle.
// 1. q207, type GC 0xFD (pâtissières) dans la zone 0x12 : la classe du DC TObjNpcCloakroomBase (0x1D de la ville), que nos quêtes du
//    Labo emploient déjà pour ce type. Modèle bm_n_trunk_i_body.bml, chargé seulement si l'étage de la quête en place une.
// 2. q127, TObjNpcEnemy (type GC 0x33) en Forêt 2 : un PNJ sous l'apparence d'un ennemi. Le GC désigne un rang dans la liste des ennemis
//    chargés ; le traducteur (tools/dc/npc448.py) en fait un modèle de cette table, écrit dans le paramètre 7 d'une fiche 0x45. Ici : le PNJ
//    Rappy du DC (TObjNpcLappy), dont on change modèle, textures et mouvements. Les modèles sont ceux des ennemis, déjà chargés.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
extern "C" {

struct BmlEntry448 { char _pad_00[8]; void *object; void *texlist; };
struct BinModel448 { char _pad_000[0x42C]; BmlEntry448 *models; void *motions; };
struct Npc448 {
    char _pad_000[0x18];
    void **vt;                                            // 0x18
    char _pad_01C[0x28 - 0x1C];
    void *texlist;                                        // 0x28
    char _pad_02C[0x38 - 0x2C];
    void *model;                                          // 0x38
    char _pad_03C[0xF0 - 0x3C];
    short motion_index;                                   // 0xF0
    char _pad_0F2[0x110 - 0xF2];
    void *motion_table;                                   // 0x110
    char _pad_114[0x30A - 0x114];
    unsigned short phase;                                 // 0x30A
};

void *TObjNpcCloakroomBase_create(void *rec);             // 8C1A2064
void TObjNpcCloakroomBase_load_assets(void);              // 8C1A2000
void TObjNpcCloakroomBase_release_assets(void);           // 8C1A2044
void npc_female_motion_data_bind(void);                   // 8C124284 : animations des PNJ femmes = celles du joueur
void npc_female_motion_data_unbind(void);                 // 8C124298
// @sym 8C124284 npc_female_motion_data_bind
// @sym 8C124298 npc_female_motion_data_unbind
void *TObjNpcLappy_create(void *rec);                     // 8C15DE84
void TObjMotion_set_motion_table(void *o, void *table, void *list, short i);   // 8C01C908
long is_ultimate_difficulty(void);                        // 8C05BF54
extern void *vtable_TObjNpcLappy[];                       // 8C27A6C4 : 2 mots d'en-tête + 98 slots
extern BinModel448 *TObjEneLappy_model;                   // 8C477D20
extern void *TObjEneLappy_base_texlist;                   // 8C477D28 : textures du Rappy rare
extern BinModel448 *TObjEneBm5Wolf_model;                 // 8C4793A0
extern BinModel448 *TObjEneBeast_model;                   // 8C480970
extern BinModel448 *TObjEneMoja_model;                    // 8C473510
// @sym 8C1A2064 TObjNpcCloakroomBase_create
// @sym 8C1A2000 TObjNpcCloakroomBase_load_assets
// @sym 8C1A2044 TObjNpcCloakroomBase_release_assets
// @sym 8C15DE84 TObjNpcLappy_create
// @sym 8C01C908 TObjMotion_set_motion_table
// @sym 8C27A6C4 vtable_TObjNpcLappy
// @sym 8C477D20 TObjEneLappy_model
// @sym 8C477D28 TObjEneLappy_base_texlist
// @sym 8C4793A0 TObjEneBm5Wolf_model
// @sym 8C480970 TObjEneBeast_model
// @sym 8C473510 TObjEneMoja_model
// @sym 8C05BF54 is_ultimate_difficulty
long ext167_quest_uses(unsigned long type);

#define WOLF_MOTIONS ((void *)0x8C308488)
#define BEAST_MOTIONS ((void *)0x8C313314)
#define MOJA_MOTIONS ((void *)0x8C2F9750)
#define TAG 0x4480                                        // paramètre 7 : TAG + modèle ; toute autre valeur : le Rappy du DC, inchangé
// 2 à 4 : Booma, Gigobooma, Gobooma (ordre de l'archive) ; 5 et 6 : loup, chef ; 7 à 9 : Moja ; 10 : rang vide
enum { NPC_RAPPY = 0, NPC_RAPPY_RARE = 1, NPC_BEAST = 2, NPC_WOLF = 5, NPC_MOJA = 7, NPC_NONE = 10 };
#define VT_WORDS 100

static long lady_on;
static void *vt448[VT_WORDS], *hidden448[VT_WORDS];

void ext448_lady_load_assets(void) {
    lady_on = ext167_quest_uses(0xFD);
    if (lady_on) {
        npc_female_motion_data_bind();                    // phase 484 : la ville le fait à part
        TObjNpcCloakroomBase_load_assets();
    }
}

void ext448_lady_release_assets(void) {
    if (lady_on) {
        TObjNpcCloakroomBase_release_assets();
        npc_female_motion_data_unbind();
    }
    lady_on = 0;
}

void *ext448_lady_create(void *rec) {
    return lady_on ? TObjNpcCloakroomBase_create(rec) : 0;
}

static void nothing448(void *o) { (void)o; }

// Même règle que TObjNpcLappy_select_motion : repos, ou marche en phase 2 (mouvement 1 du loup, 2 des Booma et des Moja, comme au GC).
static void select448(Npc448 *o) {
    o->motion_index = o->phase != 2 ? 0 : o->motion_table == WOLF_MOTIONS ? 1 : 2;
}

void *ext448_npc_enemy_create(void *rec) {
    Npc448 *o = (Npc448 *)TObjNpcLappy_create(rec);
    long k = *(short *)((char *)rec + 0x3E) - TAG;
    if (o == 0 || k <= NPC_RAPPY || k > NPC_NONE)
        return o;
    if (k == NPC_RAPPY_RARE) {
        if (is_ultimate_difficulty()) {
            o->model = TObjEneLappy_model->models[1].object;
            o->texlist = TObjEneLappy_model->models[1].texlist;
        } else
            o->texlist = TObjEneLappy_base_texlist;
        return o;
    }
    void **vt = k == NPC_NONE ? hidden448 : vt448;
    for (long j = 0; j < VT_WORDS; j++)
        vt[j] = vtable_TObjNpcLappy[j];
    o->vt = vt;
    if (k == NPC_NONE) {                                  // rang vide au GC : le PNJ parle, rien ne se dessine
        vt[2 + 2] = (void *)nothing448;                   // render
        vt[2 + 3] = (void *)nothing448;                   // render_shadows
        return o;
    }
    vt[2 + 94] = (void *)select448;
    BinModel448 *m = TObjEneBeast_model;
    void *motions = BEAST_MOTIONS;
    long i = k - NPC_BEAST;
    if (k >= NPC_MOJA) {
        m = TObjEneMoja_model;
        motions = MOJA_MOTIONS;
        i = k - NPC_MOJA;
    } else if (k >= NPC_WOLF) {
        m = TObjEneBm5Wolf_model;
        motions = WOLF_MOTIONS;
        i = k - NPC_WOLF;
    }
    o->model = m->models[i].object;
    o->texlist = m->models[k >= NPC_WOLF && k < NPC_MOJA ? 0 : i].texlist;   // le chef des loups a les textures du loup
    TObjMotion_set_motion_table(o, motions, m->motions, 0);
    return o;
}

}
