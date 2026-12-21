// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : Sinow Berill et Sinow Spigell (type 0xD4) de
// PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneMe3StelthReal / TObjEneMe3Stelth (GC 800F0C00..800F53B0), d'après le comportement
// lu dans PsoV3.dol avec les noms et les champs DC de l'appariement (analysis/gc-dc-fields.tsv). Aucun code GC
// n'est recopié : les phases appellent les fonctions DC de TObjEneDD_ST (prouvée, 8C05C01C) et suivent les
// formes de TObjEneMe3Shinowa DC (Sinow Beat, preuve decomp/tests/mwshc/units/TObjEneMe3Shinowa.cpp), dont le
// Stelth GC est un frère (même base, mêmes slots 110..117 et 122..123, mêmes événements de phase).
//
// Parent : TObjEneDD_ST (0x3DC). TObjEneMe3Shinowa DC n'est pas une base possible : ses phases (mirages,
// orbite, coupe) et ses champs (+0x3DC..+0x44C) diffèrent, ses fonctions propres ne servent pas au Stelth.
// Objet : 0x468 octets (GC 0x44C + 0x1C). Vtable : copie de celle de TObjEneMe3Shinowa (8C272A00, 2 + 124
// mots : slots 0..109 de TObjEneDD_ST + slots 110..123 du frère) au chargement, puis slots propres (tous ceux
// que Shinowa redéfinit, plus 13, 25, 101, 102) : voir ext154b_berill_load_assets.
// Phases (slot 93, événements 4 entrée, 0 image, 3 transition, 5 sortie) : 0 départ, 1 sortie du sol,
// 2 chasse invisible, 3 apparition au plafond, 4 attente au plafond, 5 chute, 6 approche, 7 bond et coupe,
// 8 coup d'épée, 9 saut arrière puis choix, 10 fondu et retour au départ, 11 soutien (Resta, Shifta, Deband),
// 12 téléportation, 13 attente, 14 dégât, 15 mort en morceaux, 16 Gi Foie / Ra Foie, 17 furtivité,
// 18 fin de furtivité.
// Variante : param6 > 0 Spigell (textures 3..5, BattleParam GC 0x13/0x47/0x13/0x10, butin GC 0x3F), sinon
// Berill (BattleParam GC 6, butin GC 0x3E). param1 : < 1 sol + furtif, < 2 plafond + furtif, < 3 sol, sinon
// plafond ; param2 + 0.3 chance de furtivité, param3 + 0.4 chance de technique, param4 + 0.5 chance de
// téléportation, param5 + 0.1 chance de fin de furtivité.
// @bml154b bm_ene_me3_stelthshinowa.bml zone154b_beril.bml
// @se154b 0x0003B23B 0x0003AD3A 0x0003A836 0x0003A839 0x0003A835 0x0003AA37
// @flags -O4
#include "include/enemy154b.h"
#include "include/berill.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long _nj_constant_attr_and_;              // 8C58C944
extern unsigned long _nj_constant_attr_or_;               // 8C58C948
extern void *TObjEneMe3Shinowa_vtable[];                  // 8C272A00
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_
// @sym 8C272A00 TObjEneMe3Shinowa_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                  // 8C122B3C
void *syMalloc_wrap(unsigned long n);                     // 8C011ECC (malloc9)
void syFree_operator_delete(void *p);                     // 8C011ED8
void *TObjEneDD_ST_ctor(void *o, void *parent);           // 8C05C01C
void *TObjEneDD_ST_dtor(void *o, short del);              // 8C05C0E0
void *TMaterialFadeAdditive_ctor(BerFade *f);             // 8C114B30
void *TMaterialFadeAdditive_dtor(BerFade *f, short del);  // 8C114B58
void enemy_fade_start_appear(BerFade *f);                 // 8C114B94
void enemy_play_warp_in_effect(Vec3f *p);                 // 8C108938
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long del);                // 8C03DF84
NjObject *object_tree_get_node(NjObject *root, long n);   // 8C03F2CC
void *node_point_table_init_with_motion(void *t, NjObject *o, void *motion, float frame);   // 8C0C733C
// @sym 8C0C733C node_point_table_init_with_motion
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);   // 8C05A388
void TObjEnemy_init_position(void *e);                    // 8C059FD0
void TObjEnemy_setup_collision_spheres(void *e, BerSphere *s, long n);   // 8C05B2BC
void TObjMotion_set_motion(void *e, short m);             // 8C01C838
void TObjMotion_advance_motion(void *e);                  // 8C01C5F0
long TObjMotion_frame_reached(void *e, float f);          // 8C01CF68
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);   // 8C05BCAC
void entity_set_attribute_machine(void *e);               // 8C05B9E8
void TObjEnemy_set_drop_rt_index(void *e, long i);        // 8C05BC88
void TObjEneDD_ST_init_retarget_interval(void *e, long n);    // 8C05C2A0
void TObjEneDD_ST_init_los_check_interval(void *e, long n);   // 8C05C518
void entity_set_collision_flags(void *e, long i, unsigned long f);      // 8C0545C8
void entity_clear_collision_flags(void *e, long i, unsigned long f);    // 8C0545E8
void entity_free_collision_spheres(void *e);              // 8C052480
long is_edit_mode(void);                                  // 8C03D67C
long is_ultimate_difficulty(void);                        // 8C05BF54
long is_online_game(void);                                // 8C05BE44
long enemy_is_editor_selected(void *e);                   // 8C05A404
void LockOn_offer_object_as_target_wrap(void *e);         // 8C05A464
void TObjEnemy_set_phase(void *e, long p);                // 8C05A200
void TObjEnemy_clear_damage_state(void *e);               // 8C05A480
void enemy_set_ai_state(void *e, long s);                 // 8C05A254
void enemy_on_defeated(void *e);                          // 8C05A4F0
float entity_rand_float(void *e);                         // 8C04ADF8
void entity_collide_with_players(void *e);                // 8C0524FC
void entity_collide_with_enemies(void *e);                // 8C0525E8
void entity_collide_with_objects(void *e);                // 8C0526D8
long entity_is_active_target(void *e);                    // 8C05B5B4
long entity_is_alive(void *e);                            // 8C05B638
void entity_knock_back_target_kind18(void *e, void *t);   // 8C05B910
long TObjEneDD_ST_check_target_or_retarget(void *e, float range);   // 8C05C438
long TObjEneDD_ST_check_target_visible(void *e);          // 8C05C54C
long TObjEneDD_ST_check_target_visible_or_any(void *e);   // 8C05C638
void TObjEneDD_ST_target_point_from_target(void *e);      // 8C05C4E0
void TObjEneDD_ST_update_target_direction(void *e);       // 8C05C130
void TObjEneDD_ST_turn_toward_target_dir(void *e, long step);   // 8C05C760
long TObjEneDD_ST_find_nearest_target(void *e, float range);    // 8C05C334
void enemy_turn_and_move_slide_snap_floor(void *e, long step, float speed);   // 8C05C8DC
void enemy_move_probe_to_wall_snap_floor(void *e, float x, float z, float k);   // 8C05AFCC
void enemy_move_probe_stop_snap_floor(void *e, float x, float z, float k);      // 8C05AE2C
void enemy_move_slide_snap_floor(void *e, float x, float z, float k);           // 8C05AF34
void enemy_move_slide_update_floor(void *e, float x, float z, float k);         // 8C05B194
void enemy_enable_obstacle_probe(void *e);                // 8C05B2A4
void enemy_disable_obstacle_probe(void *e);               // 8C05B2B0
float vec3_normalize_xz(Vec3f *v);                        // 8C0420DC
void vec3_rotate_y_and_add(Vec3f *v, Vec3f *add, long angle);   // 8C0424F4
long angle_approach(long a, long b, long step);           // 8C0C52F4
float atan2f(float y, float x);                           // 8C130718
float njSin(long a);                                      // 8C38BA4C
float njCos(long a);                                      // 8C399094
long entity_turn_toward_direction(void *e, long step, Vec3f *dir);   // 8C044310
long entity_turn_toward_destination(void *e, long speed); // 8C044284
long entity_try_set_destination(void *e, Vec3f p);        // 8C044534
void entity_set_velocity_from_angle(void *e, float speed, long angle);   // 8C04476C
void entity_move_with_floor(void *e);                     // 8C0447E4
void *csnVector(Vec3f *a, Vec3f *b, unsigned long mask);  // 8C011214
void *csnVecterUnder(Vec3f *p, unsigned long mask);       // 8C011290
long scene_find_room_at_position(Vec3f *p);               // 8C032A58
void collision_hit_list_clear(void);                      // 8C0540C0
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54
void *TParticleCtrl_spawn_once(Vec3f *p, long kind);      // 8C0A7AE0
void *TParticleCtrl_spawn_counted(Vec3f *p, long kind, long delay, long limit);   // 8C0A8024
void particle_spawn_f8_at(Vec3f *p, long n);              // 8C108850
void spawn_explosion_particles(Vec3f *p);                 // 8C10878C
void TBreakUpMdl_create(void *table, const void *params, void *texlist, Vec3f *pos, long angle);   // 8C108A0C
long clamp_technique_level(long l);                       // 8C05BF74
void TTecResta_create(void *o, Vec3f *p, long l);         // 8C0B97A8
void TTecSifta_create(void *o, Vec3f *p, long l);         // 8C0BAC8C
void TTecDeband_create(void *o, Vec3f *p, long l);        // 8C0B072C
void TTecGiFoie_create(void *o, Vec3f *p, long l);        // 8C0B24F4
void TTecRaFoie_create_cast(void *o, Vec3f *from, Vec3f *to, long l);   // 8C0B8054
BerItem *TObjPlayer_get_equipped_item(void *inventory, long slot);   // 8C03B8A0
void player_send_unequip_item(void *p, unsigned long id); // 8C022538
void player_get_technique_node_point(void *p, Vec3f *out);   // 8C0246A0
float TObjAction_receive_attack(void *e, void *src, void *sphere, BerAttackArg atk);   // 8C047E80
void TObjEneDD_make_untargetable(void *e);                // 8C05BB18
void TObjEneDD_make_targetable(void *e);                  // 8C05BB54
void TObjEneDD_set_simple_light(void *e);                 // 8C05BD38
void TObjEneDD_restore_area_light(void *e);               // 8C05BD44
void nj_control_3d_clear_0x400(void);                     // 8C05BE04
void enemy_draw_select_render_state(void);                // 8C108AC4
void njSetConstantMaterial(float *argb);                  // 8C399030
void njSetConstantAttr(unsigned long a, unsigned long o); // 8C399026
void njSetTexture(void *texlist);                         // 8C38F718
void njPushMatrixEx(void);                                // 8C397DA8
void njPopMatrixEx(void);                                 // 8C397C50
void njTranslate(void *m, float x, float y, float z);     // 8C38F8FC
void njTranslateEx(Vec3f *v);                             // 8C38F980
void njRotateY(void *m, long a);                          // 8C38AED0
void njCnkSimpleDrawObject(NjObject *o);                  // 8C3B7656
void entity_draw_simple_motion(void *e);                  // 8C01CC90
void entity_draw_easy_motion(void *e);                    // 8C01CD20
void FUN_8c39ec04(void);                                  // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04
// @sym 8C130718 atan2f
// @sym 8C38BA4C njSin
// @sym 8C399094 njCos
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C38F8FC njTranslate
// @sym 8C38F980 njTranslateEx
// @sym 8C38AED0 njRotateY
// @sym 8C38F718 njSetTexture
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C399030 njSetConstantMaterial
// @sym 8C399026 njSetConstantAttr

// ---- données propres ---------------------------------------------------------------------------
static const char ber_name[] = "TObjEneMe3StelthReal";
static const char ber_text_berill[] = "Sinow Berill";
static const char ber_text_spigell[] = "Sinow Spigell";
static const char ber_bml_name[] = "zone154b_beril.bml";
// ordre du BML GC (descripteur 80497A58) ; le modèle GJ est converti en chunk NJ et renommé .nj
static const char *const ber_model_names[1] = { "me3_y_me3.nj" };
static const char *const ber_motion_names[11] = {
    "t_wait_me3_y_me3.njm", "apper_me3_y_me3.njm", "backstep_me3_y_me3_1.njm", "bareta_me3_y_me3.njm",
    "damage_me3_y_me3.njm", "death_me3_y_me3.njm", "f_attack_me3_y_me3.njm", "sword_me3_y_me3.njm",
    "transform_me3_y_me3_1.njm", "wait_me3_y_me3.njm", "walk_me3_y_me3.njm" };
static const BmlDesc154b ber_bml = { ber_bml_name, ber_model_names, ber_motion_names, 1, 11 };

// table de motions GC 80497AB0 (13 entrées) : sorte 0x10000 -> 1 (boucle), 0x30000 -> 3 (une fois),
// comme la table de Shinowa (GC 80495F7C -> DC 8C312B3C). Motions du BML : 0 t_wait, 1 apper, 2 backstep,
// 3 bareta, 4 damage, 5 death, 6 f_attack, 7 sword, 8 transform, 9 wait, 10 walk.
static BerMotionDef ber_motions[13] = {
    { 1, 0, 0.5f, 0x80000000 },     // 0 attente au plafond
    { 3, 1, 0.7f, 0x80000000 },     // 1 chute
    { 1, 9, 0.5f, 0x80000000 },     // 2 attente (sortie du sol)
    { 3, 2, 0.8f, 0 },              // 3 saut arrière
    { 3, 4, 0.4f, 0 },              // 4 dégât (vitesse : mouvement +0x10)
    { 3, 5, 0.6f, 0 },              // 5 mort
    { 3, 6, 0.7f, 0 },              // 6 bond et coupe
    { 3, 7, 1.0f, 0 },              // 7 coup d'épée (vitesse : mouvement +0x0C)
    { 3, 8, 1.0f, 0 },              // 8 sort, fondu
    { 1, 9, 0.5f, 0 },              // 9 attente
    { 1, 10, 1.1f, 0 },             // 10 marche
    { 3, 3, 0.7f, 0 },              // 11 fin de furtivité (bareta)
    { 3, 8, 1.0f, 0 },              // 12 furtivité, téléportation
};
// sphère GC 804979F4 (rayon 8, drapeaux 0x8003 -> DC 0x10003), comme celle de Shinowa (8C312ACC)
static const BerSphere ber_sphere_def = { 0.0f, 0.0f, 0.0f, 8.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0 };
static BerSphere ber_spheres[1] = { { 0.0f, 0.0f, 0.0f, 8.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0 } };
// paramètres de variante GC 804979D8 (recherche 225, vitesse 0, rotation 0x600) = ceux de Shinowa
static BerVariantParams ber_vparams = { 225.0f, 0.0f, 0x600, 0, 0, 0, 0 };
// paramètres du TBreakUpMdl (GC 8043C780 = DC 8C290D58 de Shinowa)
static const unsigned long ber_breakup[7] = { 0x14, 0x3D8F5C29, 0x40000000, 0x3F7851EC, 0x3E4CCCCD, 0x40000000, 0x3FC00000 };
// butin : index DC voisins (Sinow Beat 0x1A, Sinow Gold 0x1B) ; GC : Berill 0x3E, Spigell 0x3F
static const long ber_drop_rt[2] = { 0x3E, 0x3F };                      // GC (phase 202 : tables Ep2)
static const long ber_bp_entry[2] = { EXT154B_BP_BERILL, EXT154B_BP_SPIGELL };

// sons (ids DC du lot B) ; GC : 0x3A838 (coup du bond) rejoue BER_SE_HIT
#define BER_SE_STEALTH (EXT154B_SE_BERIL + 0)   // GC 0x3B23B furtivité, fin, téléportation
#define BER_SE_BREAK (EXT154B_SE_BERIL + 1)     // GC 0x3AD3A mort en morceaux
#define BER_SE_LAND (EXT154B_SE_BERIL + 2)      // GC 0x3A836 réception, chute du corps
#define BER_SE_DAMAGE (EXT154B_SE_BERIL + 3)    // GC 0x3A839 dégât
#define BER_SE_JUMP (EXT154B_SE_BERIL + 4)      // GC 0x3A835 saut, bond
#define BER_SE_HIT (EXT154B_SE_BERIL + 5)       // GC 0x3AA37 coup d'épée (et 0x3A838)

static BinModel *ber_model;
static TexList154b ber_spigell_tex;
static void *ber_node_points;                  // table de points pour TBreakUpMdl (motion 5, dernière image)
static unsigned long *ber_eye[3];              // couleur des yeux : nœuds 9, 13, 38
static void *ber_stats[2], *ber_attack[2], *ber_resist[2];
static BerMove *ber_move[2];
static void *ber_vt[2 + 124];

typedef void (*FnEv)(Berill *, long);

void *ber_dtor(Berill *e, short del);
void ber_run_task(Berill *e);
void ber_render(Berill *e);
const char *ber_get_name(Berill *e);
float ber_receive_attack(Berill *e, BerObj *src, void *sphere, BerAttackArg atk);
void ber_nop(Berill *e);
void ber_on_hit(Berill *e);
void ber_on_death(Berill *e);
void ber_run_phase(Berill *e, long phase, long ev);
void ber_update_collision_spheres(Berill *e);
void ber_update_collisions(Berill *e);
void ber_make_untargetable(Berill *e);
void ber_make_targetable(Berill *e);
long ber_find_target(Berill *e, float range);
void ber_check_attack_hit(Berill *e);
long ber_can_leap_attack(Berill *e);
void ber_end_attack(Berill *e);
long ber_begin_draw_model(Berill *e);
long ber_end_draw_model(Berill *e);
void ber_state_start(Berill *e, long ev);
void ber_update_edit_mode(Berill *e);
void ber_render_edit_mode(Berill *e);

// ---- fonctions pures (essayées sous qemu-sh4) --------------------------------------------------
// GC 800F4818 : furtif au départ si param1 < 2
long ext154b_berill_is_stealth(float p1) { return p1 < 2.0f; }
// GC 800F47DC : sortie du sol si param1 < 1 ou 2 <= param1 < 3, sinon chute du plafond
long ext154b_berill_appears_ground(float p1) { return p1 < 1.0f || (p1 >= 2.0f && p1 < 3.0f); }
// GC 800F479C : Spigell si param6 > 0 (un param6 négatif donne le Berill)
long ext154b_berill_kind(long p6) { return p6 > 0 ? 1 : 0; }
// drapeaux de sphère et de collision : GC -> DC (bits >= 0x100 décalés d'un rang)
unsigned long ext154b_berill_gc_flags(unsigned long f) { return (f & 0xFF) | ((f & ~0xFFul) << 1); }

// mot de couleur diffuse d'un nœud : premier bloc de la liste de polygones s'il est un matériau avec
// diffuse (types 0x11, 0x13, 0x15, 0x17) ; sinon 0 (modèle converti d'un GJ : rien n'est écrit)
unsigned long *ext154b_berill_diffuse_word(NjObject *o) {
    if (o == 0 || o->model == 0 || o->model->plist == 0)
        return 0;
    unsigned short *p = (unsigned short *)o->model->plist;
    unsigned long t = p[0] & 0xFF;
    if (t < 0x10 || t > 0x17 || !(t & 1))
        return 0;
    return (unsigned long *)(p + 2);
}

// ---- chargement --------------------------------------------------------------------------------
void ext154b_berill_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &ber_bml, 0, 0, 0);
    ber_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0 || m->entry[0].texlist == 0)) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Sinow Berill
        ber_model = 0;
    }
    if (ber_model == 0)
        return;
    // Spigell : copie de la liste de textures, textures 0..2 remplacées par 3..5 (GC 800F53B0)
    TexList154b *src = (TexList154b *)ber_model->entry[0].texlist;
    ber_spigell_tex = *src;
    if (src->count >= 6) {
        TexName154b *t = (TexName154b *)syMalloc_wrap(src->count * sizeof(TexName154b));
        if (t) {
            for (unsigned long i = 0; i < src->count; i++)
                t[i] = src->textures[i];
            for (long i = 0; i < 3; i++)
                t[i].texaddr = t[i + 3].texaddr;
            ber_spigell_tex.textures = t;
        }
    }
    for (long k = 0; k < 2; k++) {
        Bp154b bp;
        ext154b_bp_get(ber_bp_entry[k], &bp);
        ber_stats[k] = bp.stats;
        ber_attack[k] = bp.attack;
        ber_resist[k] = bp.resist;
        ber_move[k] = (BerMove *)bp.move;
    }
    // vitesses des motions 7 et 4 tirées du mouvement du Berill (GC 800F52C4, minimum 0.1)
    float s7 = ber_move[0]->lunge_motion_speed, s4 = ber_move[0]->damage_motion_speed;
    ber_motions[7].speed = s7 < 0.1f ? 0.1f : s7;
    ber_motions[4].speed = s4 < 0.1f ? 0.1f : s4;
    NjObject *root = ber_model->entry[0].object;
    static const long eye_nodes[3] = { 9, 13, 38 };
    for (long i = 0; i < 3; i++)
        ber_eye[i] = ext154b_berill_diffuse_word(object_tree_get_node(root, eye_nodes[i]));
    NjMotion154b *death = (NjMotion154b *)ber_model->motion[ber_motions[5].bml].motion;
    ber_node_points = 0;
    if (death) {
        void *t = syMalloc_wrap(12);
        if (t)
            ber_node_points = node_point_table_init_with_motion(t, root, death, (float)(long)(death->nb_frame - 1));
    }
    for (long i = 0; i < 2 + 124; i++)
        ber_vt[i] = TObjEneMe3Shinowa_vtable[i];
    ber_vt[2 + 0] = (void *)ber_dtor;
    ber_vt[2 + 1] = (void *)ber_run_task;
    ber_vt[2 + 2] = (void *)ber_render;
    ber_vt[2 + 13] = (void *)ber_get_name;
    ber_vt[2 + 25] = (void *)ber_receive_attack;       // GC 21
    ber_vt[2 + 37] = (void *)ber_nop;                  // GC 26 search_target : vide
    ber_vt[2 + 69] = (void *)ber_nop;                  // GC 59 on_miss : vide
    ber_vt[2 + 70] = (void *)ber_on_hit;               // GC 60
    ber_vt[2 + 71] = (void *)ber_on_death;             // GC 61
    ber_vt[2 + 93] = (void *)ber_run_phase;            // GC 85
    ber_vt[2 + 94] = (void *)ber_update_collision_spheres;   // GC 86
    ber_vt[2 + 95] = (void *)ber_update_collisions;    // GC 87
    ber_vt[2 + 101] = (void *)ber_make_untargetable;   // GC 93
    ber_vt[2 + 102] = (void *)ber_make_targetable;     // GC 94
    ber_vt[2 + 109] = (void *)ber_find_target;         // GC 102
    ber_vt[2 + 110] = (void *)ber_check_attack_hit;    // GC 103
    ber_vt[2 + 111] = (void *)ber_can_leap_attack;     // GC 104
    ber_vt[2 + 112] = (void *)ber_end_attack;          // GC 105 (StelthReal)
    ber_vt[2 + 113] = (void *)ber_nop;                 // GC 106 draw_shadow : vide (pas d'ombre)
    ber_vt[2 + 114] = (void *)ber_begin_draw_model;    // GC 107
    ber_vt[2 + 115] = (void *)ber_end_draw_model;      // GC 108
    ber_vt[2 + 116] = (void *)ber_nop;                 // GC 109 spawn_mirages : vide
    ber_vt[2 + 117] = (void *)ber_nop;                 // GC 110 update_attack_traces : vide (pas de trace)
    ber_vt[2 + 118] = (void *)ber_state_start;         // GC 111
    ber_vt[2 + 119] = (void *)ber_nop;                 // slots de Shinowa sans équivalent GC : vides
    ber_vt[2 + 120] = (void *)ber_nop;
    ber_vt[2 + 121] = (void *)ber_nop;
    ber_vt[2 + 122] = (void *)ber_update_edit_mode;    // GC 112
    ber_vt[2 + 123] = (void *)ber_render_edit_mode;    // GC 113
}

void ext154b_berill_release_assets(void) {
    if (ber_node_points) {
        void **vt = *(void ***)((char *)ber_node_points + 8);
        ((void (*)(void *, long))vt[2])(ber_node_points, 1);
        ber_node_points = 0;
    }
    if (ber_model) {
        TexList154b *src = (TexList154b *)ber_model->entry[0].texlist;
        if (ber_spigell_tex.textures && ber_spigell_tex.textures != src->textures)
            syFree_operator_delete(ber_spigell_tex.textures);
        ber_spigell_tex.textures = 0;
        TBinModel_release(ber_model, 1);
        ber_model = 0;
    }
}

// ---- outils ------------------------------------------------------------------------------------
static void ber_call(Berill *e, long slot) { ((Fn154b)BER_VT(e, slot))(e); }
static long ber_land(Berill *e) { return ((FnL154b)BER_VT(e, 108))(e); }          // land_on_floor
static void ber_collide(Berill *e) { ((Fn154b)BER_VT(e, 95))(e); }               // update_collisions
static void ber_untargetable(Berill *e) { ((Fn154b)BER_VT(e, 101))(e); }
static void ber_targetable(Berill *e) { ((Fn154b)BER_VT(e, 102))(e); }
static long ber_motion_done(Berill *e) { return (e->motion_ctrl & 0x10) != 0; }
static long ber_angle_of(float x, float z) { return (long)(atan2f(x, z) * 65536.0f / 6.283184f); }
static float ber_facing(Berill *e) { return e->target_dir.x * njSin(e->angle_y) + e->target_dir.z * njCos(e->angle_y); }
static void ber_se(Berill *e, long id) { snd_play_se_at_pos(id, &e->pos, 0, 0); }
static void ber_fade(Berill *e, long slot) { ((Fn154b)e->fade.vt[2 + slot])(&e->fade); }
static long ber_fade_l(Berill *e, long slot) { return ((FnL154b)e->fade.vt[2 + slot])(&e->fade); }
static void ber_set_spheres_by_height(Berill *e) {                       // GC 800F4880
    if (e->home_y - e->pos.y <= 30.0f)
        ber_call(e, 104);                                                 // set_spheres_grounded
    else
        ber_call(e, 103);                                                 // set_spheres_airborne
}
// réception au sol (GC 800F0BE0, sans l'éclaboussure du sol d'eau)
static void ber_landing(Berill *e) {
    TParticleCtrl_spawn_once(&e->pos, 0xF3);
    ber_se(e, BER_SE_LAND);
}
// sonde de collision le long de l'angle (GC 800F4C90, Shinowa 8C0D4FE4) : 1 si un obstacle
long ext154b_berill_probe(Berill *e, long angle, float size) {
    BerSphere *s = e->spheres;
    long saved_angle = e->angle_y;
    unsigned long saved_flags = s->flags;
    s->w0 = 0.0f;
    s->w2 = size * 0.5f;
    s->w3 = size * 0.5f;
    s->w4 = 8.0f;
    s->w5 = 1;
    s->flags = 0x13A01;                                  // GC 0x9D01
    e->angle_y = angle;
    entity_collide_with_enemies(e);
    unsigned long hit = s->flags & 0x700000;             // GC 0x380000
    *s = ber_sphere_def;
    s->flags = saved_flags;
    e->angle_y = saved_angle;
    return hit != 0;
}
// essai d'une place de téléportation (GC 800F0F4C, simplifié) : 1 si la sphère posée en p touche
static long ber_probe_at(Berill *e, Vec3f *p) {
    BerSphere *s = e->spheres;
    unsigned long saved_flags = s->flags;
    Vec3f saved = e->pos;
    s->flags = 0x13A01;
    e->pos = *p;
    collision_hit_list_clear();
    ber_collide(e);
    unsigned long hit = s->flags & 0x700000;
    e->pos = saved;
    collision_hit_list_clear();
    *s = ber_sphere_def;
    s->flags = saved_flags;
    return hit != 0;
}
// coup possible au contact (GC 800F4BD8) : même hauteur à 20 près, à 25 au plus, face à la cible
static long ber_can_lunge(Berill *e) {
    BerObj *t = e->target_entity;
    float dy = t->pos.y - e->pos.y;
    if (dy < 0.0f)
        dy = -dy;
    if (!(dy < 20.0f) || e->target_distance > 25.0f)
        return 0;
    return njCos(0x1E00) <= ber_facing(e);
}
// choix d'une technique (GC : Berill Gi Foie ; Spigell soutien sous move +0x14, sinon Gi Foie)
static void ber_pick_tech(Berill *e) {
    if (e->kind == 0)
        TObjEnemy_set_phase(e, 16);
    else if (entity_rand_float(e) <= ber_move[e->kind]->support_chance)
        TObjEnemy_set_phase(e, 11);
    else
        TObjEnemy_set_phase(e, 16);
}

// ---- création ----------------------------------------------------------------------------------
static void ber_init_variant(Berill *e) {                                // GC 800F4720
    e->kind = ext154b_berill_kind(e->tex_variant);
    if (e->kind == 0)
        e->texlist = ber_model->entry[0].texlist;
    else
        e->texlist = &ber_spigell_tex;
    TObjEnemy_set_drop_rt_index(e, ber_drop_rt[e->kind]);
}

static void ber_init_params(Berill *e) {                                 // GC 800F4DB0
    e->stealth = ext154b_berill_is_stealth(e->entry_param1);
    e->appear_ground = ext154b_berill_appears_ground(e->entry_param1);
    e->motion_index = e->appear_ground ? 2 : 0;
    e->tech_chance = e->entry_param3 + 0.4f;
    e->cloak_chance = e->entry_param2 + 0.3f;
    e->decloak_chance = e->entry_param5 + 0.1f;
    e->warp_chance = e->entry_param4 + 0.5f;
    e->tex_variant = e->entry_param6;
}

static void ber_init(Berill *e) {                                        // GC 800F50EC
    TObjEnemy_init_position(e);
    ber_init_variant(e);
    e->model = ber_model->entry[0].object;
    TObjEnemy_setup_collision_spheres(e, ber_spheres, 1);
    e->motion_ctrl = 0;
    e->motion_table = ber_motions;
    e->motion_list = ber_model->motion;
    TObjMotion_set_motion(e, e->motion_index);
    TObjEnemy_init_battle_params(e, ber_stats[e->kind], ber_attack[e->kind], ber_resist[e->kind]);
    entity_set_attribute_machine(e);
    e->variant_params = &ber_vparams;
    e->wall_margin = 10.0f;
    TObjEneDD_ST_init_retarget_interval(e, 30);
    TObjEneDD_ST_init_los_check_interval(e, 30);
    e->sflags = 0;
    e->home_y = e->pos.y;
    e->height = 0.0f;
    e->eye_color = 0;
    e->attack_count = 0;
    e->saved_evp = e->cur_evp;
    ber_fade(e, 3);                                                      // caché
    e->step = 0;
    e->frames = 0;
    e->dir_angle = 0;
    e->speed = 0.0f;
    e->aux = 0.0f;
    e->f_0454 = 0;
    e->f_0458 = 0;
    e->f_045C = 0;
    e->child0 = 0;
    e->child1 = 0;
    e->flicker = 0;
    if (e->stealth == 1)
        entity_set_collision_flags(e, 0, 0x10000000);                    // GC 0x8000000
    else
        entity_clear_collision_flags(e, 0, 0x10000000);
}

void *ext154b_berill_create(void *rec) {
    if (ber_model == 0)
        return 0;
    Berill *e = (Berill *)THeap_heap_alloc(obj_heap, sizeof(Berill));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = ber_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = ber_name;
    e->size = sizeof(Berill);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    ber_init_params(e);
    ber_init(e);
    e->phase = 0;
    ber_run_phase(e, e->phase, 4);
    return e;
}

void *ber_dtor(Berill *e, short del) {
    if (e) {
        e->vt = ber_vt;
        if (e->child0) {
            e->child0->flags |= 1;
            e->child0 = 0;
        }
        if (e->child1) {
            e->child1->flags |= 1;
            e->child1 = 0;
        }
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- slots simples -----------------------------------------------------------------------------
void ber_nop(Berill *e) {}

const char *ber_get_name(Berill *e) { return e->kind ? ber_text_spigell : ber_text_berill; }

// GC 800F0E8C : un coup d'un joueur peut faire tomber la furtivité ; en chasse invisible, il relance l'approche
float ber_receive_attack(Berill *e, BerObj *src, void *sphere, BerAttackArg atk) {
    long done = 0;
    if (e->stealth == 1 && src && src->entity_id < 0x1000 && entity_rand_float(e) <= e->decloak_chance) {
        TObjEnemy_set_phase(e, 18);
        done = 1;
    }
    if (!done && e->phase == 2)
        TObjEnemy_set_phase(e, 6);
    return TObjAction_receive_attack(e, src, sphere, atk);
}

void ber_on_hit(Berill *e) {                                             // GC 800F4EE0
    if (!(e->sflags & 1)) {
        if (e->phase != 14)
            TObjEnemy_set_phase(e, 14);
    } else {
        TObjEnemy_clear_damage_state(e);
        if (e->stealth == 1 && entity_rand_float(e) <= e->decloak_chance)
            TObjEnemy_set_phase(e, 18);
    }
}

void ber_on_death(Berill *e) {
    if (e->phase != 15)
        TObjEnemy_set_phase(e, 15);
}

void ber_update_collision_spheres(Berill *e) { e->spheres->height = e->center.y - e->pos.y; }

void ber_update_collisions(Berill *e) {
    ber_update_collision_spheres(e);
    entity_collide_with_players(e);
    entity_collide_with_enemies(e);
    entity_collide_with_objects(e);
}

// GC 93/94 : la base, plus un champ GC +0x11C (|= / &= ~0x26) sans équivalent DC connu (omis)
void ber_make_untargetable(Berill *e) { TObjEneDD_make_untargetable(e); }
void ber_make_targetable(Berill *e) { TObjEneDD_make_targetable(e); }

long ber_find_target(Berill *e, float range) { return TObjEneDD_ST_find_nearest_target(e, range); }

// GC 800F4A58 : coup d'épée aux images 15 et 23 ; Berill : renversement (1 chance sur 6, image 23) ;
// Spigell : le joueur touché perd l'objet équipé de la place 6 (comme le Chaos Bringer DC en Ultimate)
void ber_check_attack_hit(Berill *e) {
    long late = TObjMotion_frame_reached(e, 23.0f);
    long early = TObjMotion_frame_reached(e, 15.0f);
    if (!(late || early))
        return;
    BerObj *t = e->target_entity;
    if (entity_is_active_target(t) && ((long (*)(void *, void *, float))t->vt[2 + 22])(t, e, 1.0f)) {
        float dealt = ((float (*)(void *, void *, float))t->vt[2 + 24])(t, e, 1.0f);
        ((void (*)(void *, void *, float))t->vt[2 + 27])(t, e, 3.0f);
        if (dealt > 0.0f) {
            if (e->kind == 0) {
                if (late && entity_rand_float(e) <= 0.1666f)
                    entity_knock_back_target_kind18(e, t);
            } else if (t->player_type == 1) {
                BerItem *it = TObjPlayer_get_equipped_item(t->inventory, 6);
                if (it) {
                    player_send_unequip_item(t, it->item_id);
                    player_get_technique_node_point(t, &e->tech_point);
                    TParticleCtrl_spawn_once(&e->tech_point, 0x1D0);
                }
            }
        }
    }
    ber_se(e, BER_SE_HIT);
}

long ber_can_leap_attack(Berill *e) {                                    // GC 800F49E4
    if (e->sflags & 0x10000)
        return 0;
    float d = e->target_distance;
    if (!(d > 100.0f && d < 150.0f))
        return 0;
    return !ext154b_berill_probe(e, e->angle_y, d - 20.0f);
}

void ber_end_attack(Berill *e) {                                         // GC 800F0CB4 (StelthReal)
    e->attack_count++;
    if (e->attack_count > 1 || entity_rand_float(e) < 0.5f)
        TObjEnemy_set_phase(e, 9);
    else
        TObjEnemy_set_phase(e, 6);
}

long ber_begin_draw_model(Berill *e) {
    long r = (e->sflags & 4) != 0;
    if (r)
        ber_fade(e, 6);
    return r;
}

long ber_end_draw_model(Berill *e) {
    long r = (e->sflags & 4) != 0;
    if (r)
        ber_fade(e, 7);
    return r;
}

void ber_update_edit_mode(Berill *e) {
    if (enemy_is_editor_selected(e)) {
        ber_init_params(e);
        ber_init_variant(e);
    }
}

void ber_render_edit_mode(Berill *e) {
    if (!((long (*)(void *, float, float))BER_VT(e, 11))(e, 400.0f, 15.0f))
        return;
    njSetTexture(e->texlist);
    enemy_draw_select_render_state();
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njCnkSimpleDrawObject(e->model);
    njPopMatrixEx();
    FUN_8c39ec04();
}

// ---- phases ------------------------------------------------------------------------------------
// 0 départ (GC 800F43EC, slot 118)
void ber_state_start(Berill *e, long ev) {
    switch (ev) {
    case 4:
        if (e->appear_ground == 1) {
            e->motion_index = 2;
            enemy_set_ai_state(e, 1);
        } else {
            e->motion_index = 0;
            enemy_set_ai_state(e, 3);
        }
        ber_untargetable(e);
        e->sflags |= 2;
        e->sflags &= ~1;
        if (is_ultimate_difficulty())
            e->sflags &= ~0x10000;
        e->step = 0;
        e->pos = e->spawn_pos;
        e->prev_pos = e->spawn_pos;
        e->center = e->spawn_pos;
        e->home_y = e->pos.y;
        e->eye_color = 0;
        e->attack_count = 0;
        break;
    case 3:
        if (e->step > 5)
            TObjEnemy_set_phase(e, e->appear_ground == 1 ? 1 : 3);
        break;
    case 0:
        e->step++;
        if (e->step == 1) {
            e->home_y = e->pos.y;
            ber_land(e);
            e->height = e->home_y - e->pos.y;
        }
        break;
    }
}

// 1 sortie du sol (GC 800F4280)
static void ber_state_rise(Berill *e, long ev) {
    switch (ev) {
    case 4: {
        e->motion_index = 2;
        enemy_set_ai_state(e, 0);
        ber_untargetable(e);
        e->sflags &= ~2;
        e->sflags |= 5;
        enemy_fade_start_appear(&e->fade);
        Vec3f p = e->pos;
        p.y = e->home_y - 20.0f;
        if (e->stealth == 0)
            enemy_play_warp_in_effect(&p);
        else
            TParticleCtrl_spawn_counted(&e->pos, 0x79, 0, 15);
        break;
    }
    case 3:
        if (ber_fade_l(e, 5))
            TObjEnemy_set_phase(e, e->stealth == 1 ? 2 : 13);
        break;
    case 0:
        if (e->fade.a >= -0.75f)
            TObjMotion_advance_motion(e);
        ber_land(e);
        break;
    case 5:
        e->sflags &= ~4;
        break;
    }
}

// 2 chasse invisible (GC 800F4090) : se tourne vers la cible, bondit parfois, approche à 40
static void ber_state_hunt(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 9;
        enemy_set_ai_state(e, 13);
        ber_targetable(e);
        e->sflags &= ~7;
        e->step = 0;
        e->frames = 0;
        e->aux = 0.0f;
        break;
    case 3:
        if (!TObjEneDD_ST_check_target_or_retarget(e, 200.0f)) {
            if (e->step > 0xE0F)
                TObjEnemy_set_phase(e, 13);
        } else if (e->target_distance > 40.0f) {
            e->frames--;
            if (e->frames < 1 && ((FnL154b)BER_VT(e, 111))(e)) {
                e->frames = 60;
                if (entity_rand_float(e) <= 0.01f)
                    TObjEnemy_set_phase(e, 7);
            }
        } else
            TObjEnemy_set_phase(e, 13);
        break;
    case 0:
        e->step++;
        TObjMotion_advance_motion(e);
        if (TObjEneDD_ST_check_target_or_retarget(e, 200.0f)) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            e->aux = ber_facing(e);
            if (e->aux < njCos(0x1000)) {
                TObjEneDD_ST_turn_toward_target_dir(e, 0x500);
                ber_land(e);
            }
        }
        ber_collide(e);
        break;
    }
}

// 3 apparition au plafond (GC 800F3FAC)
static void ber_state_roof_appear(Berill *e, long ev) {
    switch (ev) {
    case 4: {
        e->motion_index = 0;
        enemy_set_ai_state(e, 0);
        ber_untargetable(e);
        e->sflags |= 7;
        enemy_fade_start_appear(&e->fade);
        Vec3f p = e->pos;
        p.y = e->home_y - 10.0f;
        enemy_play_warp_in_effect(&p);
        break;
    }
    case 3:
        if (ber_fade_l(e, 5))
            TObjEnemy_set_phase(e, 4);
        break;
    case 5:
        e->sflags &= ~4;
        break;
    }
}

// 4 attente au plafond (GC 800F3E08) : les yeux s'allument quand une cible est vue ; 30 images -> chute
static void ber_state_roof_wait(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 5);
        ber_untargetable(e);
        e->sflags &= ~7;
        e->step = 0;
        e->frames = 0;
        break;
    case 3:
        if (e->step > 30)
            TObjEnemy_set_phase(e, 5);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            if (TObjEneDD_ST_check_target_or_retarget(e, 200.0f)) {
                e->step = 1;
                e->eye_color = 0x1C0000FF;
                e->frames = 0;
            }
        } else {
            e->step++;
            e->frames += 16;
            if (e->frames > 255)
                e->frames = 255;
            e->eye_color = (unsigned long)e->frames << 24 | (e->eye_color & 0xFFFFFF);
            if (!TObjEneDD_ST_check_target_visible(e)) {
                e->step = 0;
                e->eye_color = 0;
            }
        }
        ber_land(e);
        ber_set_spheres_by_height(e);
        ber_collide(e);
        e->height = e->home_y - e->pos.y;
        break;
    case 5:
        e->eye_color = 0x1C00FFFF;
        e->height = 0.0f;
        break;
    }
}

// hauteur du nœud racine dans la motion courante (Shinowa root_point_y) : non portée, la chute suit la
// courbe de vitesse seule (GC 800F4D30 corrige home_y par le déplacement du nœud racine)
// 5 chute du plafond (GC 800F3B90)
static void ber_state_drop(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 1;
        enemy_set_ai_state(e, 13);
        ber_targetable(e);
        e->sflags &= ~6;
        e->sflags |= 1;
        e->step = 0;
        e->speed = 0.0f;
        if (entity_is_alive(e->target_entity)) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
        }
        break;
    case 3:
        if (e->step == 3)
            TObjEnemy_set_phase(e, 13);
        break;
    case 0:
        switch (e->step) {
        case 0:
            TObjMotion_advance_motion(e);
            e->step = 1;
            e->height = e->home_y - e->pos.y;
            break;
        case 1:
            TObjMotion_advance_motion(e);
            if (e->motion_frame > 29.0f)
                e->motion_frame = 29.0f;
            e->speed -= 0.3f;
            if (e->speed < -5.0f)
                e->speed = -5.0f;
            e->home_y += e->speed;
            if (e->home_y < e->pos.y) {
                e->home_y = e->pos.y;
                e->step = 2;
                ber_landing(e);
            }
            break;
        case 2:
            if (ber_motion_done(e)) {
                e->motion_index = 9;
                e->step = 3;
                e->home_y = e->pos.y;
                e->height = 0.0f;
            }
            TObjMotion_advance_motion(e);
            break;
        }
        ber_land(e);
        ber_set_spheres_by_height(e);
        ber_collide(e);
        e->height = e->home_y - e->pos.y;
        break;
    case 5:
        e->sflags &= ~1;
        e->height = 0.0f;
        break;
    }
}

// 6 approche (GC 800F39AC)
static void ber_state_approach(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 10;
        enemy_set_ai_state(e, 6);
        ber_targetable(e);
        e->sflags &= ~7;
        e->target_distance = 300.0f;
        e->speed = ber_move[e->kind]->approach_speed;
        e->aux = 0.0f;
        break;
    case 3:
        if (e->target_entity == 0) {
            ber_call(e, 116);                                             // spawn_mirages (vide)
            TObjEnemy_set_phase(e, 13);
        } else if (ber_can_lunge(e))
            TObjEnemy_set_phase(e, 8);
        else if (((FnL154b)BER_VT(e, 111))(e))
            TObjEnemy_set_phase(e, 7);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (TObjEneDD_ST_check_target_or_retarget(e, 200.0f)) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            e->aux = ber_facing(e);
            if (njCos(0x1000) <= e->aux)
                enemy_turn_and_move_slide_snap_floor(e, 0x500, e->speed);
            else {
                TObjEneDD_ST_turn_toward_target_dir(e, 0x500);
                ber_land(e);
            }
            ber_collide(e);
        }
        break;
    }
}

// 7 bond et coupe (GC 800F3454)
static void ber_state_leap(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 6;
        enemy_set_ai_state(e, 6);
        ber_targetable(e);
        e->sflags &= ~7;
        e->sflags |= 0x10000;
        e->step = 0;
        e->speed = 0.0f;
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (e->step == 5 || ber_motion_done(e))
            TObjEnemy_set_phase(e, ber_land(e) ? 6 : 10);
        break;
    case 0:
        switch (e->step) {
        case 0:
            TObjMotion_advance_motion(e);
            if (e->motion_ctrl & 8)
                e->step = 1;
            ber_land(e);
            ber_collide(e);
            break;
        case 1: {
            TObjMotion_advance_motion(e);
            long a = e->angle_y;
            if (TObjEneDD_ST_check_target_visible_or_any(e)) {
                TObjEneDD_ST_target_point_from_target(e);
                TObjEneDD_ST_update_target_direction(e);
                a = ber_angle_of(e->target_dir.x, e->target_dir.z);
            }
            e->angle_y = angle_approach(e->angle_y, a, 0x1000);
            if (TObjMotion_frame_reached(e, 10.0f))
                e->step = 2;
            ber_land(e);
            ber_collide(e);
            break;
        }
        case 2:
            TObjMotion_advance_motion(e);
            if (TObjEneDD_ST_check_target_visible_or_any(e)) {
                TObjEneDD_ST_target_point_from_target(e);
                TObjEneDD_ST_update_target_direction(e);
            }
            if (e->motion_frame + e->motion_speed >= 14.0f) {
                float k = e->target_distance - 20.0f;
                e->step = 5;
                if (!ext154b_berill_probe(e, e->angle_y, k)) {
                    Vec3f p = e->pos;
                    p.x += e->target_dir.x * k;
                    p.y += 20.0f;
                    p.z += e->target_dir.z * k;
                    if (csnVecterUnder(&p, 0x15) && scene_find_room_at_position(&p) == e->room_id) {
                        e->step = 3;
                        e->aux = k / 12.857143f;
                        ber_call(e, 97);                                  // set_invincible
                        ber_se(e, BER_SE_JUMP);
                    }
                }
            }
            ber_land(e);
            ber_collide(e);
            break;
        case 3:
            TObjMotion_advance_motion(e);
            if (e->motion_frame + e->motion_speed >= 23.0f) {
                e->step = 4;
                ber_call(e, 98);                                          // clear_invincible
                ber_landing(e);
            }
            enemy_move_slide_update_floor(e, e->target_dir.x, e->target_dir.z, e->aux);
            ber_collide(e);
            break;
        case 4: {
            TObjMotion_advance_motion(e);
            if (TObjMotion_frame_reached(e, 25.0f)) {
                BerObj *t = e->target_entity;
                if (entity_is_active_target(t) && ((long (*)(void *, void *, float))t->vt[2 + 22])(t, e, 1.0f)) {
                    ((float (*)(void *, void *, float))t->vt[2 + 24])(t, e, 1.0f);
                    ((void (*)(void *, void *, float))t->vt[2 + 27])(t, e, 3.0f);
                }
                ber_se(e, BER_SE_HIT);                                    // GC 0x3A838
            }
            e->aux *= 0.85f;
            enemy_move_slide_snap_floor(e, e->target_dir.x, e->target_dir.z, e->aux);
            ber_collide(e);
            break;
        }
        }
        break;
    case 5:
        e->home_y = e->pos.y;
        e->height = 0.0f;
        ber_call(e, 98);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

// 8 coup d'épée (GC 800F31DC)
static void ber_state_lunge(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 7;
        enemy_set_ai_state(e, 12);
        ber_targetable(e);
        e->sflags &= ~7;
        e->sflags |= 0x10000;
        e->step = 0;
        e->frames = 0;
        break;
    case 3:
        if (ber_motion_done(e))
            ber_call(e, 112);                                             // end_attack
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            ber_call(e, 110);                                             // check_attack_hit
            if (e->motion_frame < 20.0f) {
                long a = e->angle_y;
                if (TObjEneDD_ST_check_target_visible_or_any(e)) {
                    TObjEneDD_ST_target_point_from_target(e);
                    TObjEneDD_ST_update_target_direction(e);
                    a = ber_angle_of(e->target_dir.x, e->target_dir.z);
                }
                e->angle_y = angle_approach(e->angle_y, a, 0x300);
                e->target_dir.x = njSin(e->angle_y);
                e->target_dir.z = njCos(e->angle_y);
            }
            ber_call(e, 117);                                             // update_attack_traces (vide)
            if (e->motion_frame >= 0.0f && e->motion_frame <= 5.0f)
                enemy_move_probe_stop_snap_floor(e, e->target_dir.x, e->target_dir.z, ber_move[e->kind]->lunge_step);
            else
                ber_land(e);
            if (e->motion_frame >= 25.0f) {
                e->motion_frame = 25.0f;
                e->step = 1;
            }
        } else if (e->step == 1) {
            e->frames++;
            if (e->frames <= ber_move[e->kind]->lunge_hold)
                e->motion_frame = 25.0f;
            ber_land(e);
        }
        ber_collide(e);
        break;
    }
}

// 9 saut arrière puis choix : furtivité, technique, téléportation ou approche (GC 800F2E3C)
static void ber_state_backstep(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 3;
        enemy_set_ai_state(e, 6);
        ber_targetable(e);
        e->sflags &= ~7;
        e->attack_count = 0;
        e->step = 3;
        if (((long (*)(void *, float))BER_VT(e, 109))(e, 200.0f)) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            e->dir_angle = ber_angle_of(e->target_dir.x, e->target_dir.z);
            if (!ext154b_berill_probe(e, e->dir_angle + 0x8000, 80.0f)) {
                e->target_dir.x *= -1.0f;
                e->target_dir.z *= -1.0f;
                e->step = 0;
                e->speed = 7.111111f;
            }
        }
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (e->step == 3) {
            if (e->stealth != 0 || entity_rand_float(e) > e->cloak_chance) {
                if (entity_rand_float(e) > e->tech_chance) {
                    if (entity_rand_float(e) > e->warp_chance)
                        TObjEnemy_set_phase(e, 6);
                    else
                        TObjEnemy_set_phase(e, 12);
                } else
                    ber_pick_tech(e);
            } else
                TObjEnemy_set_phase(e, 17);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            e->angle_y = angle_approach(e->angle_y, e->dir_angle, 0x31C7);
            if (e->motion_frame + e->motion_speed >= 15.0f) {
                e->step = 1;
                ber_call(e, 97);
                ber_se(e, BER_SE_JUMP);
            }
            ber_land(e);
            ber_collide(e);
        } else if (e->step == 1) {
            if (e->motion_frame + e->motion_speed >= 24.0f) {
                e->step = 2;
                ber_call(e, 98);
                ber_landing(e);
            }
            enemy_move_probe_to_wall_snap_floor(e, e->target_dir.x, e->target_dir.z, e->speed);
        } else if (e->step == 2) {
            if (ber_motion_done(e))
                e->step = 3;
            ber_land(e);
            ber_collide(e);
        }
        break;
    case 5:
        ber_call(e, 98);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

// 10 fondu puis retour au départ (GC 800F2A10)
static void ber_state_vanish(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 8;
        enemy_set_ai_state(e, 6);
        ber_untargetable(e);
        e->sflags &= ~3;
        e->sflags |= 4;
        ber_fade(e, 2);                                                  // show
        e->step = 1;
        break;
    case 3:
        if (e->step == 2)
            TObjEnemy_set_phase(e, 0);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 1) {
            if (ber_fade_l(e, 4))                                        // fade_out
                e->step = 2;
        } else if (e->step == 0 && ber_motion_done(e))
            e->step = 1;
        ber_land(e);
        break;
    case 5:
        e->sflags &= ~4;
        break;
    }
}

// 11 soutien : Resta, puis Shifta et Deband en Ultimate (GC 800F2C54)
static void ber_state_support(Berill *e, long ev) {
    BerMove *mv = ber_move[e->kind];
    switch (ev) {
    case 4:
        e->motion_index = 8;
        enemy_set_ai_state(e, 11);
        ber_targetable(e);
        e->sflags &= ~6;
        e->sflags |= 1;
        e->step = 0;
        e->frames = 0;
        break;
    case 3:
        if (e->frames > mv->support_frames)
            TObjEnemy_set_phase(e, 6);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            if (ber_motion_done(e)) {
                TTecResta_create(e, &e->pos, clamp_technique_level(mv->support_level));
                e->step = is_ultimate_difficulty() ? 2 : 1;
                e->frames = 0;
            }
        } else if (e->step == 1)
            e->frames++;
        else if (e->step == 2) {
            e->frames++;
            if (e->frames == 5)
                TTecSifta_create(e, &e->pos, clamp_technique_level(mv->support_level));
            else if (e->frames == 10) {
                TTecDeband_create(e, &e->pos, clamp_technique_level(mv->support_level));
                e->step = 1;
                e->frames = 0;
            }
        }
        ber_land(e);
        break;
    }
}

// 12 téléportation près de la cible (GC 800F2238)
// trois places essayées à 20 de la cible : angle de la cible + (k + 1) * 0x4000, k tiré dans {-1, 0, 1}
void ext154b_berill_warp_slots(float r0, float r1, long out[3]) {
    long a = (long)(r0 * 3.0f) - 1;
    long b = (long)(r1 * 2.0f);
    long c = b - 1;
    if (c <= a)
        c = b;
    out[0] = a;
    out[1] = c;
    out[2] = -(a + c);
}

static void ber_warp_try(Berill *e) {
    BerObj *t = e->target_entity;
    long k[3];
    float r0 = entity_rand_float(e);
    float r1 = entity_rand_float(e);
    ext154b_berill_warp_slots(r0, r1, k);
    for (long i = 0; i < 3; i++) {
        long a = t->angle_y + (k[i] + 1) * 0x4000;
        Vec3f p = t->pos;
        p.x += njCos(a) * 20.0f;
        p.z -= njSin(a) * 20.0f;
        p.y += 5.0f;
        Vec3f q = p;
        q.x += p.x - t->pos.x;
        q.z += p.z - t->pos.z;
        if (!ber_probe_at(e, &q) && csnVector(&t->pos, &q, 0x88E0) == 0 && csnVecterUnder(&p, 0x15)
            && scene_find_room_at_position(&p) == e->room_id) {
            e->pos = p;
            e->angle_y = a + 0xC000;
            break;
        }
    }
}

static void ber_state_warp(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 12;
        enemy_set_ai_state(e, 12);
        ber_untargetable(e);
        e->sflags &= ~6;
        e->sflags |= 1;
        e->step = 0;
        break;
    case 3:
        if (e->step == 2) {
            e->stealth = 1;
            e->sflags |= 0x40000;
            entity_set_collision_flags(e, 0, 0x10000000);
            if (entity_rand_float(e) > e->tech_chance)
                TObjEnemy_set_phase(e, 1);
            else
                ber_pick_tech(e);
        }
        break;
    case 0:
        if (e->step == 1) {
            if (ber_fade_l(e, 4)) {                                      // fade_out
                e->sflags |= 2;
                if (TObjEneDD_ST_check_target_or_retarget(e, 200.0f)) {
                    if (e->target_entity == 0)
                        return;
                    ber_warp_try(e);
                }
                e->step = 2;
            }
        } else if (e->step == 0) {
            TObjMotion_advance_motion(e);
            if (ber_motion_done(e)) {
                e->sflags |= 4;
                ber_fade(e, 2);                                          // show
                e->step = 1;
                ber_se(e, BER_SE_STEALTH);
            }
            ber_land(e);
            ber_collide(e);
        }
        break;
    case 5:
        e->sflags &= ~4;
        break;
    }
}

// 13 attente (GC 800F2B54)
static void ber_state_wait(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 9;
        enemy_set_ai_state(e, 13);
        e->sflags &= ~7;
        ber_untargetable(e);
        e->attack_count = 0;
        e->step = 0;
        break;
    case 3:
        if (TObjEneDD_ST_check_target_or_retarget(e, 200.0f))
            TObjEnemy_set_phase(e, 6);
        else if (e->step > 0x59)
            TObjEnemy_set_phase(e, 10);
        break;
    case 0:
        e->step++;
        TObjMotion_advance_motion(e);
        ber_land(e);
        ber_collide(e);
        break;
    }
}

// 14 dégât (GC 800F28D4)
static void ber_state_damage(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 4;
        TObjMotion_advance_motion(e);
        enemy_enable_obstacle_probe(e);
        ber_se(e, BER_SE_DAMAGE);
        break;
    case 3:
        if (ber_motion_done(e)) {
            if (e->stealth != 1 || entity_rand_float(e) > e->decloak_chance)
                TObjEnemy_set_phase(e, e->after_flinch_phase);
            else
                TObjEnemy_set_phase(e, 18);
        }
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        Vec3f v = e->velocity;
        float s = vec3_normalize_xz(&v);
        enemy_move_probe_to_wall_snap_floor(e, v.x, v.z, s);
        e->velocity.x *= 0.8f;
        e->velocity.z *= 0.8f;
        ber_collide(e);
        break;
    }
    case 5:
        TObjEnemy_clear_damage_state(e);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

// 15 mort en morceaux (GC 800F266C)
static void ber_state_death(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 5;
        enemy_on_defeated(e);
        ber_call(e, 100);                                                 // disable_hit_spheres
        e->sflags &= ~0xF;
        e->step = 0;
        break;
    case 0:
        if (e->step == 0) {
            TObjMotion_advance_motion(e);
            if (TObjMotion_frame_reached(e, 18.0f) || TObjMotion_frame_reached(e, 28.0f))
                ber_se(e, BER_SE_LAND);
            if (ber_motion_done(e)) {
                e->step = 1;
                e->frames = 0;
                Vec3f p;
                p.x = 0.0f;
                p.y = 10.0f;
                p.z = 20.0f;
                vec3_rotate_y_and_add(&p, &e->pos, e->angle_y);
                particle_spawn_f8_at(&p, 20);
            } else if (TObjMotion_frame_reached(e, 2.0f))
                e->sflags |= 8;
            else if (TObjMotion_frame_reached(e, 6.0f)) {
                e->sflags &= ~8;
                e->stealth = 0;                                           // se montre en mourant
            }
        } else if (e->step == 1) {
            e->frames++;
            if (e->frames > 19) {
                e->step = 2;
                e->sflags |= 2;
                if (ber_node_points)
                    TBreakUpMdl_create(ber_node_points, ber_breakup, e->texlist, &e->pos, e->angle_y);
                Vec3f p = e->pos;
                p.x += njSin(e->angle_y) * 20.0f;
                p.z += njCos(e->angle_y) * 20.0f;
                spawn_explosion_particles(&p);
                ber_se(e, BER_SE_BREAK);
            }
            ber_land(e);
        } else if (e->step == 2)
            e->flags |= 1;
        break;
    case 5:
        e->sflags &= ~8;
        break;
    }
}

// 16 technique d'attaque : Gi Foie, Ra Foie en Ultimate (GC 800F1060)
static void ber_state_tech(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 10;
        enemy_set_ai_state(e, 6);
        ber_targetable(e);
        e->sflags &= ~7;
        e->sflags |= 0x10000;
        TObjEneDD_ST_target_point_from_target(e);
        e->step = 0;
        break;
    case 3:
        if (e->step == 3)
            TObjEnemy_set_phase(e, 6);
        break;
    case 0:
        if (e->step == 1) {
            TObjMotion_advance_motion(e);
            if (ber_motion_done(e)) {
                e->frames = 0;
                e->step = 2;
            }
            if (TObjMotion_frame_reached(e, 10.0f)) {
                // point de lancement : devant le buste (GC : matrice d'un nœud de la main)
                Vec3f hand;
                hand.x = 0.0f;
                hand.y = 0.0f;
                hand.z = 0.0f;
                Vec3f base = e->pos;
                base.y += e->height + 18.0f;
                hand.z = 8.0f;
                vec3_rotate_y_and_add(&hand, &base, e->angle_y);
                long diff = e->bp_attack ? e->bp_attack->angle : 0;
                if (e->target_entity) {
                    Vec3f d = e->target_point;
                    d.x -= e->center.x;
                    d.y -= e->center.y;
                    d.z -= e->center.z;
                    diff = entity_turn_toward_direction(e, e->variant_params->turn, &d);
                }
                long tol = e->bp_attack ? e->bp_attack->angle / 2 : 0;
                if (diff < tol && e->target_entity) {
                    long lv = clamp_technique_level(ber_move[e->kind]->foie_level);
                    if (is_ultimate_difficulty())
                        TTecRaFoie_create_cast(e, &hand, &e->target_point, lv);
                    else
                        TTecGiFoie_create(e, &hand, lv);
                } else
                    e->step = 3;
            }
        } else if (e->step == 2) {
            e->frames++;
            if (e->frames > 0x3B)
                e->step = 3;
        } else {
            // étape 0 : se tourner vers la cible (vitesse de variante nulle : sur place)
            e->center = e->pos;
            if (e->target_entity == 0)
                TObjEnemy_set_phase(e, 6);
            else {
                long diff;
                if (entity_try_set_destination(e, e->target_point) == 0) {
                    Vec3f d = e->target_point;
                    d.x -= e->center.x;
                    d.y -= e->center.y;
                    d.z -= e->center.z;
                    diff = entity_turn_toward_direction(e, e->variant_params->turn, &d);
                } else {
                    diff = entity_turn_toward_destination(e, e->variant_params->turn);
                    entity_set_velocity_from_angle(e, e->variant_params->speed, e->angle_y);
                    entity_move_with_floor(e);
                }
                if (diff < 0x100) {
                    e->step = 1;
                    e->motion_index = 8;
                } else
                    e->motion_index = 10;
            }
        }
        ber_collide(e);
        break;
    }
}

// 17 furtivité (GC 800F1664, voie principale : bascule aux images 25 et 29 de la motion 12)
static void ber_state_cloak(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 12;
        enemy_set_ai_state(e, 6);
        ber_targetable(e);
        e->sflags &= ~0xE;
        e->sflags |= 1;
        e->step = 0;
        ber_se(e, BER_SE_STEALTH);
        break;
    case 3:
        if (e->step == 3) {
            TObjEnemy_set_phase(e, 6);
            e->sflags &= ~1;
            e->sflags |= 0x40000;
            entity_set_collision_flags(e, 0, 0x10000000);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (ber_motion_done(e))
            e->step = 3;
        else if (TObjMotion_frame_reached(e, 25.0f)) {
            e->sflags |= 8;
            e->stealth = 1;
        } else if (TObjMotion_frame_reached(e, 29.0f))
            e->sflags &= ~8;
        ber_land(e);
        ber_collide(e);
        break;
    case 5:
        e->sflags &= ~8;
        break;
    }
}

// 18 fin de furtivité (GC 800F1408, voie principale : images 4 et 6 de la motion 11)
static void ber_state_decloak(Berill *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 11;
        enemy_set_ai_state(e, 6);
        ber_targetable(e);
        e->sflags &= ~0xE;
        e->sflags |= 1;
        e->sflags |= 0x40000;
        entity_clear_collision_flags(e, 0, 0x10000000);
        e->step = 0;
        ber_se(e, BER_SE_STEALTH);
        break;
    case 3:
        if (e->step == 3) {
            TObjEnemy_set_phase(e, 6);
            e->sflags &= ~1;
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (ber_motion_done(e))
            e->step = 3;
        else if (TObjMotion_frame_reached(e, 4.0f))
            e->sflags |= 8;
        else if (TObjMotion_frame_reached(e, 6.0f)) {
            e->sflags &= ~8;
            e->stealth = 0;
        }
        ber_land(e);
        ber_collide(e);
        break;
    case 5:
        e->sflags &= ~8;
        e->stealth = 0;
        break;
    }
}

// slot 93 (GC 800F4560)
void ber_run_phase(Berill *e, long phase, long ev) {
    switch (phase) {
    case 0: ((FnEv)BER_VT(e, 118))(e, ev); break;
    case 1: ber_state_rise(e, ev); break;
    case 2: ber_state_hunt(e, ev); break;
    case 3: ber_state_roof_appear(e, ev); break;
    case 4: ber_state_roof_wait(e, ev); break;
    case 5: ber_state_drop(e, ev); break;
    case 6: ber_state_approach(e, ev); break;
    case 7: ber_state_leap(e, ev); break;
    case 8: ber_state_lunge(e, ev); break;
    case 9: ber_state_backstep(e, ev); break;
    case 10: ber_state_vanish(e, ev); break;
    case 11: ber_state_support(e, ev); break;
    case 12: ber_state_warp(e, ev); break;
    case 13: ber_state_wait(e, ev); break;
    case 14: ber_state_damage(e, ev); break;
    case 15: ber_state_death(e, ev); break;
    case 16: ber_state_tech(e, ev); break;
    case 17: ber_state_cloak(e, ev); break;
    case 18: ber_state_decloak(e, ev); break;
    }
    // invisible et en chasse : pas de marque sur le radar
    if (e->stealth != 1 || (phase != 1 && phase != 2))
        ber_call(e, 106);                                                 // add_radar_marker
}

// ---- tâche (slot 1, GC 800F4F94) ---------------------------------------------------------------
void ber_run_task(Berill *e) {
    if (is_edit_mode()) {
        ber_call(e, 122);
        return;
    }
    if (((FnL154b)BER_VT(e, 89))(e) != 4)                                // update
        ber_call(e, 91);                                                  // update_phase
    e->center = e->pos;                                                   // GC 800F4E84
    e->center.y += e->height + 12.0f;
    e->effect_pos = e->center;
    ber_call(e, 94);                                                      // update_collision_spheres
    if (!(e->sflags & 0x40000))
        LockOn_offer_object_as_target_wrap(e);
    else
        e->sflags &= ~0x40000;
}

// ---- rendu (slot 2, GC 800F1C9C) ---------------------------------------------------------------
// Voie GC « basse » (écran partagé) : le GC normal dessine l'invisibilité par un effet de réfraction propre
// au GC (sans équivalent DC). Ici : invisible -> matériau constant translucide (alpha -0.8, comme le GC bas)
// une image sur deux ; pendant une bascule (drapeau 8) -> alpha -0.4 ; sinon dessin normal (fondu si drapeau 4).
void ber_render(Berill *e) {
    if (is_edit_mode()) {
        ber_call(e, 123);
        return;
    }
    long vis;
    if (e->sflags & 2)
        vis = 0;
    else if (is_online_game())
        vis = ((long (*)(void *, float, float, float))BER_VT(e, 12))(e, 155.0f, 310.0f, 15.0f);
    else
        vis = ((long (*)(void *, float, float))BER_VT(e, 11))(e, 400.0f, 15.0f) ? 1 : 0;
    if (vis) {
        unsigned long s3d = _nj_control_3d_flag_;
        unsigned long sand = _nj_constant_attr_and_;
        unsigned long sor = _nj_constant_attr_or_;
        TObjEneDD_set_simple_light(e);
        nj_control_3d_clear_0x400();
        enemy_draw_select_render_state();
        for (long i = 0; i < 3; i++)
            if (ber_eye[i])
                *ber_eye[i] = e->eye_color;
        long draw = 1;
        long faded = 0;
        if (e->stealth) {
            float mat[4];
            mat[0] = (e->sflags & 8) ? -0.4f : -0.8f;
            mat[1] = 0.0f;
            mat[2] = 0.0f;
            mat[3] = 0.0f;
            if (!(e->sflags & 8) && (++e->flicker & 1))
                draw = 0;
            _nj_control_3d_flag_ |= 0x820;
            njSetConstantMaterial(mat);
            njSetConstantAttr(0xFF00, 0x800);
        } else
            faded = ((FnL154b)BER_VT(e, 114))(e);                        // begin_draw_model
        if (draw) {
            njSetTexture(e->texlist);
            njPushMatrixEx();
            njTranslateEx(&e->pos);
            njTranslate(0, 0.0f, e->height, 0.0f);
            njRotateY(0, e->angle_y);
            if (vis == 1)
                entity_draw_simple_motion(e);
            else
                entity_draw_easy_motion(e);
            njPopMatrixEx();
        }
        if (faded)
            ber_call(e, 115);                                             // end_draw_model
        _nj_constant_attr_and_ = sand;
        _nj_constant_attr_or_ = sor;
        _nj_control_3d_flag_ = s3d;
        TObjEneDD_restore_area_light(e);
    }
    FUN_8c39ec04();
}

}
