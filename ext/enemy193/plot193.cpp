// Phase 193 (docs/dc/313-olga-flow.md) : contrôleur du combat d'Olga Flow (TBoss6PlotFalz, type 0xCA) et tube de la
// salle 1 (TBoss6Tube). Réécriture DC d'après le comportement GC (802AA338..802AC53C, 802AF9BC..802B0F68). Aucun code
// GC recopié. Formes DC : TBoss4DarkFalz (decomp/tests/mwshc/units/TBoss4DarkFalz.cpp) : même rôle de chef d'orchestre,
// même fin (expérience au joueur local, 6x0A, fiche effacée), même voile d'écran.
//
// Le contrôleur est invisible. Il enchaîne neuf états (olga193.h) ; chaque état a une entrée, une tâche du meneur
// d'étage (toujours la console hors ligne) et une tâche commune, comme la table GC 804DF5C0.
// Écarts : pas de fin de l'épisode (état 8), pas d'événement « Thanks » (TBoss6Thanks), les objets laissés au sol
// dans la salle 1 n'y sont pas déplacés vers la salle 2 (GC 802ABB7C). En ligne : 6x19 au lieu de 6xA3 à 6xAD (docs/dc/566).
// @flags -O4
// @se193 0x4003351F 0x40033520 0x40030F00
#include "include/olga193.h"
#include "include/plot193.h"
#include "include/net193.h"

extern "C" {

struct THeap;
struct WindowCtrl { char _pad_0000[0x20]; unsigned long block_flags; };
struct EnemyState { unsigned long flags; short f_04; short f_06; long f_08; };
struct BmlDesc193 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern WindowCtrl *window_ctrl;                           // 8C480920
extern OlgaObj *rader_map_core;                           // 8C4E64D8
extern EnemyState *map_enemy_states;                      // 8C47F810
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
extern void *entity_list[];                               // 8C477D40
extern long num_players;                                  // 8C478374
extern char darkfalz_fade_points[];                       // 8C330C88
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480920 window_ctrl
// @sym 8C4E64D8 rader_map_core
// @sym 8C47F810 map_enemy_states
// @sym 8C26DB1C TObjEneDD_ST_vtable
// @sym 8C26CAA4 TObject_vtable
// @sym 8C477D40 entity_list
// @sym 8C478374 num_players
// @sym 8C428D48 local_slot
// @sym 8C330C88 darkfalz_fade_points

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
void camera_quake(long k);                                            // 8C0A2234
// @sym 8C0A2234 camera_quake
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
void camera_set_target_player(void *p);                               // 8C0A1EDC
// @sym 8C0A1EDC camera_set_target_player
void player_request_interaction_phase(void *p);                       // 8C021FCC
// @sym 8C021FCC player_request_interaction_phase
void player_end_interaction_phase(void *p);                           // 8C0220A4
// @sym 8C0220A4 player_end_interaction_phase
void player_mag_reequip(void *p);                                     // 8C02B1E0
// @sym 8C02B1E0 player_mag_reequip
long TObjPlayer_is_in_current_area(void *p);                          // 8C02C148
// @sym 8C02C148 TObjPlayer_is_in_current_area
OlgaEnemy *get_player_by_id(long id);                                 // 8C021EF8
// @sym 8C021EF8 get_player_by_id
#include "include/chief.h"
// @sym 8C45C904 current_floor
// @sym 8C05BE44 is_online_game
// @sym 8C05BE74 boss_is_floor_leader
void send_subcommand_immediate(void *cmd);                            // 8C036C30
// @sym 8C036C30 send_subcommand_immediate
extern void (*ext365_boss_net)(void *cmd);                            // zone190.cpp
void enemy_award_exp_and_request_drop(void *e);                       // 8C0129F4 : expérience, puis demande de butin (6x60)
// @sym 8C0129F4 enemy_award_exp_and_request_drop
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void enemy_send_state_6x0A(void *e, EnemyState *s);                   // 8C012E2C
// @sym 8C012E2C enemy_send_state_6x0A
void entity_send_set_entry_cleared(void *e);                          // 8C09EA34
// @sym 8C09EA34 entity_send_set_entry_cleared
void quest_flag_set_or_send(long flag);                               // 8C177B24
// @sym 8C177B24 quest_flag_set_or_send
void snd_play_bgm(const char *name);                                  // 8C100798
// @sym 8C100798 snd_play_bgm
void snd_stop_bgm(void);                                              // 8C100894
// @sym 8C100894 snd_stop_bgm
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
void darkfalz_draw_screen_fade(void *self, float a, unsigned long color);  // 8C1AE264
// @sym 8C1AE264 darkfalz_draw_screen_fade
void njSetTexture(void *t);                                           // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
extern unsigned long _nj_control_3d_flag_, _nj_constant_attr_and_, _nj_constant_attr_or_;   // 8C58C910, 8C58C944, 8C58C948
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_
void syFree_wrap(void *p);                                            // 8C011EC0
// @sym 8C011EC0 syFree_wrap
void njControl3D(unsigned long flag);                                 // 8C399020
// @sym 8C399020 njControl3D
void njSetConstantAttr(unsigned long a, unsigned long b);             // 8C399026
// @sym 8C399026 njSetConstantAttr
unsigned long njCnkDirectObjectCompileSize(NjObject *o);              // 8C3CE3A0
// @sym 8C3CE3A0 njCnkDirectObjectCompileSize
void njCnkDirectObjectCompile(NjObject *o, void *buf);                // 8C3CE036
// @sym 8C3CE036 njCnkDirectObjectCompile
struct ClipRect193 { float x, y, w, h; };                             // en tuiles de 32 points
struct CameraCtrl193 { char _pad_0000[0x90]; Vec3f eye; };
extern CameraCtrl193 *camera_ctrl;                                    // 8C47F980
// @sym 8C47F980 camera_ctrl
long camera_screen_is_custom(void);                                   // 8C0A2FB4
// @sym 8C0A2FB4 camera_screen_is_custom
void njUserClipping(long mode, ClipRect193 *rect);                    // 8C38DB9A
// @sym 8C38DB9A njUserClipping
void njSetDirectClip(void);                                           // 8C3CE3E0
// @sym 8C3CE3E0 njSetDirectClip
void njDirectDrawObject(void *o);                                     // 8C3CEEC2
// @sym 8C3CEEC2 njDirectDrawObject
long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
long ext193_tint_get(float *rgb);                                     // olga_common.cpp

static const char plot_name[] = "TBoss6PlotFalz";
static const char tube_name[] = "TBoss6Tube";
#define VT(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

OlgaPlot *ext193_plot_obj;
void *ext193_form1, *ext193_form2;
BinModel *ext193_model;
static long model_form;                     // 1 ou 2 : BML chargé
static void *plot_vt[2 + 112], *tube_vt[2 + 5];
static float fade_a;                        // voile noir (GC TBoss4Fade, +0x380)
static long fade_set;

// BML coupé en deux par tools/dc/zone193.py, mêmes noms et mêmes rangs que le GC (804DF150) : les entrées de l'autre
// forme sont des doublures vides.
static const char *const model_names[14] = {
    "bossgc_laser.nj", "bossgc_pf_mag.nj", "bossgc_pf01_kirai.nj", "bossgc_pf01_leg.nj", "bossgc_pf02_body.nj",
    "bossgc_pf02l_body.nj", "bssgc_pf01_body.nj", "flow_body.nj", "flow_dark_body.nj", "flow_sord.nj",
    "flowen_aa_t_ok_head.nj", "flowen_az_t_body.nj", "op_flow_mark.nj", "wxmS02_k_m_sp_rbuki.nj" };
static const char *const motion_names[62] = {
    "appear_bossgc_pf01_kirai.njm", "bouend_bossgc_pf02_body.njm", "bousou_bossgc_pf02_body.njm",
    "dead_bossgc_pf_mag.njm", "dead_bossgc_pf01_leg.njm", "dead_bssgc_pf01_body.njm", "dpb_bossgc_pf02_body.njm",
    "end_bossgc_pf02_body.njm", "flow_dark_body.njm", "flowend1_flow_body.njm", "flowend1_flow_sord.njm",
    "flowend2_flow_body.njm", "fukatu_bossgc_pf_mag.njm", "grdwait_bossgc_pf01_leg.njm", "grdwait_bssgc_pf01_body.njm",
    "hoe_bssgc_pf01_body.njm", "jump_bossgc_pf02_body.njm", "jyut_a_bssgc_pf01_body.njm", "jyut_b_bssgc_pf01_body.njm",
    "jyut_c_bssgc_pf01_body.njm", "jyut_d_bssgc_pf01_body.njm", "jyut_e_bssgc_pf01_body.njm",
    "kakusan_bssgc_pf01_body.njm", "kakuside_bssgc_pf01_body.njm", "kamae_bossgc_pf02_body.njm",
    "kaming_bossgc_pf02_body.njm", "kiri1_bossgc_pf02_body.njm", "kiri2_bossgc_pf02_body.njm",
    "kiri3_bossgc_pf02_body.njm", "land_bossgc_pf01_leg.njm", "land_bssgc_pf01_body.njm", "op_bossgc_pf01_leg.njm",
    "op_bossgc_pf02_body.njm", "op_bssgc_pf01_body.njm", "op_op_flow_mark.njm", "op3_bossgc_pf01_leg.njm",
    "op3_bssgc_pf01_body.njm", "roll_bossgc_pf01_leg.njm", "roll_bssgc_pf01_body.njm", "sarch_bossgc_pf02_body.njm",
    "sidetoup_bossgc_pf01_leg.njm", "sidetoup_bssgc_pf01_body.njm", "skwait2_bossgc_pf01_leg.njm",
    "skysd_bssgc_pf01_body.njm", "skywait_bossgc_pf01_leg.njm", "skywait_bssgc_pf01_body.njm",
    "sodatk_bssgc_pf01_body.njm", "takeoff_bossgc_pf01_leg.njm", "takeoff_bssgc_pf01_body.njm",
    "tame_bossgc_pf_mag.njm", "tinmoku_bossgc_pf_mag.njm", "tlatk_bossgc_pf01_leg.njm", "tlatk_bssgc_pf01_body.njm",
    "uptoside_bssgc_pf01_body.njm", "wait_bossgc_pf_mag.njm", "wait_bossgc_pf02_body.njm",
    "waitside_bssgc_pf01_body.njm", "waitvsk_bossgc_pf02_body.njm", "walk_bossgc_pf02_body.njm",
    "walkgd_bossgc_pf02_body.njm", "walkvsk_bossgc_pf02_body.njm", "wxmS02_k_m_sp_rbuki.njm" };
static const BmlDesc193 form_bml[2] = {
    { "zone193_olga1.bml", model_names, motion_names, 14, 62 },
    { "zone193_olga2.bml", model_names, motion_names, 14, 62 } };
static const char *const tube_model_names[3] = { "boss06_light01.nj", "boss06_light02.nj", "boss06_tube01.nj" };
static const BmlDesc193 tube_bml = { "zone193_tube.bml", tube_model_names, 0, 3, 0 };
#define TUBE_WALL_FAR 2800.0f                      // murs dessinés jusqu'à cette distance ; GC : partout
static BinModel *tube_model;
static void *tube_direct[3];                       // les mêmes, compilés (docs/dc/493) ; 0 : dessin ordinaire

static void nothing(void *o) {}

// ---- BML des formes --------------------------------------------------------------------------------------------------
static void model_drop(void) {
    if (ext193_model)
        TBinModel_release(ext193_model, 1);
    ext193_model = 0;
    model_form = 0;
}
static BinModel *bml_load(const BmlDesc193 *d) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return 0;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, d, 0, 0, 0);
    if (m->entry == 0 || (d->motion_count && m->motion == 0)) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible
        return 0;
    }
    return m;
}
static void model_use(long form) {                // GC : un seul BML ; ici celui de la forme, chargé à la demande
    if (model_form == form)
        return;
    model_drop();
    ext193_model = bml_load(&form_bml[form - 1]);
    if (ext193_model)
        model_form = form;
}

// ---- joueurs ---------------------------------------------------------------------------------------------------------
static OlgaEnemy *player(long i) {
    OlgaEnemy *p = i < num_players ? (OlgaEnemy *)entity_list[i] : 0;
    return p && TObjPlayer_is_in_current_area(p) ? p : 0;
}
static void hud(long hide) {                       // GC 802ABE64 (cacher) et 802ABE0C (rendre)
    if (window_ctrl) {
        if (hide)
            window_ctrl->block_flags |= 1;
        else
            window_ctrl->block_flags &= ~1;
        if (rader_map_core) {
            if (hide)
                rader_map_core->flags |= 0x10;
            else
                rader_map_core->flags &= ~0x10;
        }
    }
    for (long i = 0; i < num_players; i++)
        if (entity_list[i]) {
            if (hide)
                player_request_interaction_phase(entity_list[i]);
            else
                player_end_interaction_phase(entity_list[i]);
        }
}
static void mags(void) {                           // GC 802ABC6C
    for (long i = 0; i < num_players; i++) {
        OlgaEnemy *p = player(i);
        if (p)
            player_mag_reequip(p);
    }
}
void ext193_mag_reequip(void) { mags(); }            // pour les démos (lot 193c)
static void to_room2(void) {                       // GC 802ABCCC : cercle de 350 autour du centre de la salle 2
    long a = 0, step = num_players < 3 ? 0x2000 : 0x2000 / (num_players - 1);
    for (long i = 0; i < num_players; i++) {
        OlgaEnemy *p = player(i);
        if (p == 0)
            continue;
        Vec3f v = { OLGA193_ROOM2_X + njSin(a) * 350.0f, 10.0f, njCos(a) * 350.0f };
        ext193_place_player(p, &v);
        if (i == local_slot || !is_online_game()) {
            *(Vec3f *)((char *)p + 0x48) = v;       // position précédente
            p->angle_y = (a + 0x8000) & 0xFFFF;
        }
        player_mag_reequip(p);
        if (i == local_slot)
            camera_set_target_player(p);
        a += step;
    }
}

// ---- formes ----------------------------------------------------------------------------------------------------------
static void form_kill(void **f) {
    if (*f)
        ((OlgaObj *)*f)->flags |= 0x11;             // à détruire, et caché dès cette image : ses modèles partent peut-être
    *f = 0;
}
static void form_spawn(OlgaPlot *p, long second) {   // GC 802AB470 et 802AB3F8
    long rec[0x40 / 4];
    short *s = (short *)rec;
    short k = second ? 0x1FF : 0x200;
    OlgaSpawn193 sp;
    for (long i = 0; i < 0x40 / 4; i++)
        rec[i] = p->rec[i];
    s[0] += k;                                      // rang dans l'état de la carte
    s[1] = 0;
    s[3] += k;                                      // identifiant
    sp.plot = p;
    sp.rec = rec;
    sp.entity_id = (unsigned short)(p->e.entity_id + k);
    sp.set_index = (short)(p->e.set_index + k);
    sp.second = second;
    sp.variant = p->variant;
    if (second) {
        if (ext193_form2 == 0)
            ext193_form2 = ext193b_create(&sp);
    } else if (ext193_form1 == 0)
        ext193_form1 = ext193a_create(&sp);
}

// ---- états -------------------------------------------------------------------------------------------------------------
static void room2(OlgaPlot *p) {                    // sous le voile noir : la forme 1 ne sert plus
    to_room2();
    if (p->tube)
        p->tube->o.flags |= 1;
    p->tube = 0;
    model_use(2);
}
static void enter(OlgaPlot *p, long s) {
    Vec3f pos;
    p->timer = 0;
    switch (s) {
    case 1:
        snd_play_bgm("proto1.adx");
        hud(1);
        p->quake = 0;
        quest_flag_set_or_send(0x56);
        ext193c_demo10(p);
        break;
    case 2:
        hud(0);
        mags();
        p->quake = 1;
        form_spawn(p, 0);
        break;
    case 3:
        pos.x = pos.y = pos.z = 0.0f;
        if (ext193_form1)
            ext193a_position(ext193_form1, &pos);
        form_kill(&ext193_form1);
        snd_stop_bgm();
        hud(1);
        p->quake = 0;
        ext193c_demo11(p, &pos);
        break;
    case 4:
        room2(p);
        snd_play_bgm("HALL.adx");
        mags();
        p->demo15 = ext193c_demo15(p);
        break;
    case 5:
        if (p->demo15)
            ((OlgaObj *)p->demo15)->flags |= 1;
        p->demo15 = 0;
        hud(1);
        snd_stop_bgm();
        snd_play_bgm("proto2.adx");
        ext193c_demo20(p);
        break;
    case 6:
        hud(0);
        mags();
        p->quake = 0;
        form_spawn(p, 1);
        break;
    case 7: {
        pos.x = OLGA193_ROOM2_X;
        pos.y = pos.z = 0.0f;
        if (ext193_form2) {
            short out[4];
            // dernier attaquant et tueur : champs DC +0x306 et +0x1B6 (GC +0x2D6, +0x2D4), lus par enemy_award_experience.
            // La liste GC des joueurs qui ont touché (GC +0xFC) n'a pas d'équivalent DC connu : non recopiée.
            ext193b_rewards(ext193_form2, (short *)((char *)p + 0x306), (short *)((char *)p + 0x1B6), out);
            ext193b_position(ext193_form2, &pos);
        }
        form_kill(&ext193_form2);
        snd_stop_bgm();
        hud(1);
        p->quake = 0;
        quest_flag_set_or_send(0x57);
        ext193c_demo21(p, &pos);
        break;
    }
    }
}

static void fade(float a) {                         // GC 802AACFC
    if (a > 0.0f) {
        fade_a = a > 1.0f ? 1.0f : a;
        fade_set = 1;
    }
}

static void finish(OlgaPlot *p) {                   // GC 802AAC24 : expérience et butin au joueur local
    EnemyState st;
    OlgaEnemy *pl = get_player_by_id(local_slot);
    if (pl) {
        // butin aux pieds du joueur, comme le GC (802AAC24) : enemy_request_item_drop (8C1633A0) lit la position +0x3C et la
        // salle +0x2C ; enemy_award_experience, la position +0x324.
        Vec3f saved = *(Vec3f *)((char *)p + 0x324), at = *(Vec3f *)((char *)p + 0x3C);
        short room = *(short *)((char *)p + 0x2C);
        *(Vec3f *)((char *)p + 0x324) = pl->pos;
        *(Vec3f *)((char *)p + 0x3C) = pl->pos;
        *(short *)((char *)p + 0x2C) = *(short *)((char *)pl + 0x2C);
        enemy_award_exp_and_request_drop(p);
        *(Vec3f *)((char *)p + 0x324) = saved;
        *(Vec3f *)((char *)p + 0x3C) = at;
        *(short *)((char *)p + 0x2C) = room;
    }
    st.flags = 0x800;
    st.f_04 = st.f_06 = 0;
    st.f_08 = 0;
    enemy_send_state_6x0A(p, &st);
    if (p->e.set_index >= 0 && p->e.set_index <= 0xB4F)
        map_enemy_states[p->e.set_index] = st;
    ((void (*)(void *, EnemyState *))VT(p, 86))(p, &st);
    entity_send_set_entry_cleared(p);
    p->e.o.flags |= 1;
}

// ---- en ligne (docs/dc/566) -----------------------------------------------------------------------------------------
// Une console mène : elle seule change d'état, et elle redit le sien toutes les 150 images. Un paquet d'état est appliqué par
// la tâche (il peut charger un modèle) ; ceux des formes le sont tout de suite.
struct OlgaCmd {
    unsigned char sub, words;
    unsigned short id;
    unsigned char kind;                             // sorte, numéro de celui qui mène << 4
    unsigned char b[NET_BODY];
};
#define NET_BEAT 150
#define MAX_HP(e) (*(short *)((char *)(e) + 0x198))
static long net_state;                              // état reçu, pas encore appliqué ; -1 : aucun
static long net_timer, net_child, net_damage;

long ext193_online(void) { return is_online_game(); }
long ext193_leads(void) { return leads(); }
long ext193_child_at(void *plot, long n) {
    OlgaPlot *p = (OlgaPlot *)plot;
    if (n > 0)
        p->child_next = n;
    return p->child_next;
}
void ext193_net_send(long kind, void *form, const NetBits *c) {
    OlgaCmd k;
    if (!is_online_game() || ext193_plot_obj == 0)
        return;
    if (form)
        enemy_send_state_6x0A(form, 0);
    k.sub = 0x19;
    k.words = sizeof(k) / 4;
    k.id = ext193_plot_obj->e.entity_id;
    k.kind = (unsigned char)(kind | local_slot << 4);
    for (long i = 0; i < NET_BODY; i++)
        k.b[i] = c->b[i];
    send_subcommand_immediate(&k);
}
static OlgaEnemy *form_now(void) { return (OlgaEnemy *)(ext193_form2 ? ext193_form2 : ext193_form1); }
static void send_state(OlgaPlot *p) {
    NetBits c;
    OlgaEnemy *f = form_now();
    p->net_beat = 0;
    net_clear(&c);
    net_put(&c, p->state, 4);
    net_put(&c, p->timer > 0x3FFF ? 0x3FFF : p->timer, 14);
    net_put(&c, p->child_state, 10);
    net_put(&c, f ? MAX_HP(f) - f->current_hp : 0, 16);
    ext193_net_send(NET_STATE, 0, &c);
}
static void net_receive(void *cmd) {
    OlgaCmd *k = (OlgaCmd *)cmd;
    OlgaPlot *p = ext193_plot_obj;
    NetBits c;
    if (p == 0 || p->defeated || k->id != p->e.entity_id || !chief_heard(k->kind >> 4 & 3))
        return;
    for (long i = 0; i < NET_BODY; i++)
        c.b[i] = k->b[i];
    c.at = 0;
    switch (k->kind & 15) {
    case NET_STATE:
        net_state = net_get(&c, 4);
        net_timer = net_get(&c, 14);
        net_child = net_get(&c, 10);
        net_damage = net_get(&c, 16);
        break;
    case NET_FORM1:
        if (ext193_form1)
            ext193a_net(ext193_form1, &c);
        break;
    default:
        if (ext193_form2)
            ext193b_net(ext193_form2, k->kind & 15, &c);
        break;
    }
}
static void apply_state(OlgaPlot *p) {
    long s = net_state, late = s > p->state + 1;
    net_state = -1;
    if (s <= p->state || s > 7)
        return;
    if (late) {                                     // il arrive, ou il a manqué un état : ce que les états sautés auraient fait
        if (s > 2)
            form_kill(&ext193_form1);
        if (p->state < 4 && s > 4)
            room2(p);
        if (p->demo15 && s > 5) {
            ((OlgaObj *)p->demo15)->flags |= 1;
            p->demo15 = 0;
        }
        if (s == 2)
            snd_play_bgm("proto1.adx");
        if (s == 6)
            snd_play_bgm("proto2.adx");
    }
    p->child_next = net_child;
    ext193_set_state(p, s);
    if (s == 4)
        ext193c_demo15_at(p->demo15, net_timer);
    if (!late || s == 4)
        return;
    p->timer = net_timer;
    OlgaEnemy *f = form_now();
    if (f == 0 || (s != 2 && s != 6))
        return;
    f->current_hp = (short)(MAX_HP(f) - net_damage);    // la forme est neuve : elle prend les points du combat
    if (f->set_index >= 0 && f->set_index <= 0xB4F)
        map_enemy_states[f->set_index].f_06 = (short)net_damage;
    if (s == 2)
        ext193a_joined(f);
    else
        ext193b_joined(f);
}
static void go(OlgaPlot *p, long s) {               // changement d'état : celui qui mène seulement
    if (p->state == 0 ? !chief_free() : !leads())   // état 0 : un autre mène peut-être déjà
        return;
    ext193_set_state(p, s);
    send_state(p);
}

static void update(OlgaPlot *p) {                  // tâches du meneur puis tâches communes (GC 802AA95C, 802AA8E0)
    long t;
    switch (p->state) {
    case 0:
        if (p->timer == 0x69)
            snd_play_se_at_pos(EXT193_SE + SE_ARRIVE, 0, 0, 0);
        if (++p->timer > 300)
            go(p, 1);
        break;
    case 1:
        mags();
        if (++p->timer > 500)
            go(p, 2);
        break;
    case 2:
        if (!ext193_form1_alive())
            go(p, 3);
        break;
    case 3:
        mags();
        if (p->timer > 0xF7)
            fade((float)(p->timer - 0xF7) * 0.125f);
        if (++p->timer > 0x101)
            go(p, 4);
        break;
    case 4:
        if (p->demo15 && ext193c_demo15_done(p->demo15)) {
            go(p, 5);
            if (p->state != 4)
                break;
        }
        t = p->timer;
        if (t < 0x2E)
            fade(1.0f);
        else if (t < 0x10E)
            fade((float)(0x10E - t) / 225.0f);
        if (t == 0x2D)
            hud(0);
        p->timer++;
        break;
    case 5:
        mags();
        if (++p->timer > 0x198)
            go(p, 6);
        break;
    case 6:
        if (!ext193_form2_alive())
            go(p, 7);
        break;
    case 7:
        mags();
        if (++p->timer > 0x2CA) {
            hud(0);
            finish(p);
        }
        break;
    }
    if (p->quake && --p->quake_wait < 0) {         // GC 802AA488
        camera_quake(p->quake_level);
        p->quake_wait = (long)((float)(rand() & 0x7FFF) / 32768.0f * 60.0f + 60.0f);
    }
}

void ext193_set_state(OlgaPlot *p, long s) {
    if (s < 0 || s > 8 || s == p->state)
        return;
    p->state = s;
    p->child_state = p->child_next;
    enter(p, s);
}

// ---- tâche, rendu, destruction -------------------------------------------------------------------------------------
static void plot_run_task(OlgaPlot *p) {
    if (is_edit_mode())
        return;
    if (p->defeated) {
        entity_send_set_entry_cleared(p);
        p->e.o.flags |= 1;
        return;
    }
    fade_set = 0;
    if (net_state >= 0)
        apply_state(p);
    if (p->state > 0 && leads() && ++p->net_beat >= NET_BEAT) {
        send_state(p);
        if (p->state == 2 && ext193_form1)
            ext193a_repeat(ext193_form1);
    }
    update(p);
    if (!fade_set)
        fade_a = 0.0f;
}
static void plot_render(OlgaPlot *p) {
    float rgb[3];
    if (ext193_tint_get(rgb)) {                    // GC : brouillard du GX ; DC : voile coloré
        unsigned long c = ((unsigned long)(rgb[0] * 255.0f) << 16) | ((unsigned long)(rgb[1] * 255.0f) << 8) |
                          (unsigned long)(rgb[2] * 255.0f);
        darkfalz_draw_screen_fade(p, 0.5f, c);
    }
    if (fade_a > 0.0f)
        darkfalz_draw_screen_fade(p, fade_a, 0);
}
static void *plot_dtor(OlgaPlot *p, short del) {
    if (p) {
        p->e.o.vt = plot_vt;
        if (p->state >= 7 && p->state < 9)
            entity_send_set_entry_cleared(p);
        snd_stop_bgm();
        if (p->state == 7)
            snd_play_bgm("HALL.adx");
        if (p->state != 0 && p->state != 2 && p->state != 6)
            hud(0);                                 // zone quittée pendant une démo
        mags();
        camera_restore_player_mode();
        form_kill(&ext193_form1);
        form_kill(&ext193_form2);
        if (p->tube)
            p->tube->o.flags |= 1;
        p->tube = 0;
        if (p->demo15)
            ((OlgaObj *)p->demo15)->flags |= 1;
        ext193_tint_off();
        ext193_darken_off();
        fade_a = 0.0f;
        if (ext193_plot_obj == p) {
            ext193_plot_obj = 0;
            if (ext365_boss_net == net_receive)
                ext365_boss_net = 0;
        }
        TObjEneDD_ST_dtor(p, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, p);
    }
    return p;
}
static const char *plot_get_name(OlgaPlot *p) { return "Olga Flow"; }

void *ext193_plot_create(void *rec) {
    long i;
    if (ext193_plot_obj)
        return 0;
    OlgaPlot *p = (OlgaPlot *)THeap_heap_alloc(obj_heap, sizeof(OlgaPlot));
    if (p == 0)
        return 0;
    TObjEneDD_ST_ctor(p, tl_04);
    for (char *c = (char *)&p->state; c < (char *)(p + 1); c++)
        *c = 0;
    p->e.o.vt = plot_vt;
    p->e.o.name = plot_name;
    p->e.o.size = sizeof(OlgaPlot);
    TObjEnemy_call_init_from_enemy_entry(p, rec);
    for (i = 0; i < 0x40 / 4; i++)
        p->rec[i] = ((long *)rec)[i];
    i = p->e.set_index;
    if (i >= 0 && i <= 0xB4F && (map_enemy_states[i].flags & 0x12008) == 0x12008)
        p->defeated = 1;
    enemy_reset_map_state_entry(p);
    TObjEnemy_init_position(p);
    ext193b_stats(p);                               // sans elles, enemy_award_experience lit l'expérience à l'adresse 0x1C
    TObjEnemy_set_drop_rt_index(p, 0x4F);           // indice GC du butin d'Olga Flow : 0x4F (ItemPTl : taux 100 ; 0x4E : 0)
    p->e.entity_flags |= 0x2000000;               // ni cible ni collision (GC +0x30)
    ext193_plot_obj = p;
    p->child_next = 1;
    p->state = -1;
    p->variant = 0;
    if (p->defeated)
        return p;
    chief_slot = net_state = -1;
    ext365_boss_net = net_receive;
    model_use(1);
    p->tube = ext193_tube_create(p);
    ext193_tint_off();
    ext193_darken_off();
    ext193_set_state(p, 0);
    return p;
}

// ---- tube (TBoss6Tube) ---------------------------------------------------------------------------------------------
static void tube_run_task(OlgaTube *t) {
    long r;
    if (is_edit_mode())
        return;
    switch (t->mode) {
    case 0:                                         // GC 802B0C94 : la descente part seule
        if (++t->count > 0x10D) {
            t->count = 0;
            t->mode = 1;
            snd_play_se_at_pos(EXT193_SE + SE_TUBE_START, 0, 0, 0);
            camera_quake(2);
        }
        break;
    case 1:                                         // GC 802B0A30 : accélère jusqu'à 0x3333, avec du jeu
        t->speed += 0x3A;
        if (t->speed > 0x3333)
            t->speed = 0x3333;
        r = rand() & 0x7FFF;
        t->speed += (long)(((float)r / 32768.0f - 0.5f) * 2.0f * 0.075f * (float)(t->speed < 0 ? -t->speed : t->speed));
        t->scroll += t->speed;
        snd_play_se_for_owner(EXT193_SE + SE_TUBE_LOOP, t, 0, 0, 0);
        break;
    case 2:                                         // GC 802B0B20 : freine, puis s'arrête n'importe où
        r = rand() & 0x7FFF;
        t->speed += (long)((float)r / 32768.0f * -464.0f - 116.0f);
        if (t->speed <= 0) {
            t->speed = 0;
            r = rand() & 0x7FFF;
            t->scroll += (long)((float)r / 32768.0f * 13107.0f - 6553.0f);
        }
        t->scroll += t->speed;
        break;
    }
}
static void tube_render(OlgaTube *t) {             // GC 802B07B4 : trois anneaux tous les 800 le long de y
    float lo = -1600.0f, hi = 2400.0f;
    long s = ext193_state();
    if (tube_model == 0)
        return;
    if (s == 2) {
        Vec3f f = { 0.0f, 0.0f, 0.0f };
        if (ext193_form1)
            ext193a_position(ext193_form1, &f);
        if (f.y < -10.0f) {
            lo = -4800.0f;
            hi = 1600.0f;
        } else if (f.y > 100.0f) {
            lo = -800.0f;
            hi = 5600.0f;
        }
    } else if (s == 1 || s == 3) {
        lo = -4800.0f;
        hi = 5600.0f;
    }
    float off = (1.0f - (float)(t->scroll & 0x7FFFF) / 524288.0f) * 800.0f;
    if (tube_model->entry[0].texlist)                   // textures du GVM, jointes au premier modèle (tools/dc/zone193.py)
        njSetTexture(tube_model->entry[0].texlist);
    if (!camera_screen_is_custom()) {                   // comme De Rol Le : le radar a réduit le cadre du dessin compilé
        ClipRect193 full = { 0.0f, 0.0f, 20.0f, 15.0f };
        njUserClipping(2, &full);
        njSetDirectClip();
        njUserClipping(0, &full);
    }
    for (long k = 0; k < 3; k++) {
        static const long order[3] = { 2, 0, 1 };
        BmlEntry *e = &tube_model->entry[order[k]];
        void *direct = tube_direct[order[k]];
        for (float y = lo - off; y < hi; y += 800.0f) {
            Vec3f v = { 0.0f, y, 0.0f };
            float far_y = y - camera_ctrl->eye.y;
            if (order[k] == 2 && (far_y > TUBE_WALL_FAR || far_y < -TUBE_WALL_FAR))
                continue;                               // au loin, presque noirs : les lumières suffisent
            njPushMatrixEx();
            njTranslateEx(&v);
            if (direct)
                njDirectDrawObject(direct);
            else
                njCnkSimpleDrawObject(e->object);
            njPopMatrixEx();
        }
    }
}
// Anneaux compilés une fois pour toutes, comme les salles (scene_compile_direct_objects) et le tunnel de De Rol Le.
// Du début du combat à la salle 2 : la forme 2 a besoin de la place.
static void tube_compile(void) {
    unsigned long flag = _nj_control_3d_flag_, attr_and = _nj_constant_attr_and_, attr_or = _nj_constant_attr_or_;
    if (tube_model == 0 || tube_model->entry[0].texlist == 0)
        return;
    njControl3D(8);
    njSetConstantAttr(0xFFFFFFFF, 0);
    _nj_control_3d_flag_ &= ~0x400UL;
    njSetTexture(tube_model->entry[0].texlist);
    for (long k = 0; k < 3; k++) {
        NjObject *o = tube_model->entry[k].object;
        tube_direct[k] = o ? syMalloc_wrap(njCnkDirectObjectCompileSize(o)) : 0;
        if (tube_direct[k])
            njCnkDirectObjectCompile(o, tube_direct[k]);
    }
    _nj_constant_attr_and_ = attr_and;
    _nj_constant_attr_or_ = attr_or;
    _nj_control_3d_flag_ = flag;
}
static void tube_direct_free(void) {
    for (long k = 0; k < 3; k++) {
        if (tube_direct[k])
            syFree_wrap(tube_direct[k]);
        tube_direct[k] = 0;
    }
}
static void *tube_dtor(OlgaTube *t, short del) {
    if (t) {
        OlgaPlot *p = (OlgaPlot *)t->plot;
        if (p && p->tube == t)
            p->tube = 0;
        tube_direct_free();
        TObject_dtor(t, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, t);
    }
    return t;
}
OlgaTube *ext193_tube_create(void *plot) {
    OlgaTube *t = (OlgaTube *)THeap_heap_alloc(obj_heap, sizeof(OlgaTube));
    if (t == 0)
        return 0;
    TObject_ctor(t, tl_04);
    t->o.vt = tube_vt;
    t->o.name = tube_name;
    t->o.size = sizeof(OlgaTube);
    t->mode = t->count = t->speed = t->scroll = 0;
    t->plot = plot;
    tube_direct_free();
    tube_compile();
    return t;
}

// ---- chargement ------------------------------------------------------------------------------------------------------
void ext338_effects_load(void);                          // effets338.cpp
void ext338_effects_release(void);
void ext193_load_assets(void) {
    long i;
    ext193_plot_obj = 0;
    ext193_form1 = ext193_form2 = 0;
    model_form = 0;
    ext193_model = 0;
    for (i = 0; i < 2 + 110; i++)
        plot_vt[i] = TObjEneDD_ST_vtable[i];
    plot_vt[2 + 0] = (void *)plot_dtor;
    plot_vt[2 + 1] = (void *)plot_run_task;
    plot_vt[2 + 2] = (void *)plot_render;
    plot_vt[2 + 3] = (void *)nothing;
    plot_vt[2 + 13] = (void *)plot_get_name;
    for (i = 53; i < 60; i++)
        plot_vt[2 + i] = (void *)nothing;           // statuts
    for (i = 69; i < 72; i++)
        plot_vt[2 + i] = (void *)nothing;           // on_miss, on_hit, on_death
    plot_vt[2 + 93] = (void *)nothing;
    plot_vt[2 + 94] = (void *)nothing;
    plot_vt[2 + 110] = (void *)nothing;
    plot_vt[2 + 111] = (void *)nothing;
    for (i = 0; i < 2 + 5; i++)
        tube_vt[i] = TObject_vtable[i];
    tube_vt[2 + 0] = (void *)tube_dtor;
    tube_vt[2 + 1] = (void *)tube_run_task;
    tube_vt[2 + 2] = (void *)tube_render;
    tube_model = bml_load(&tube_bml);
    ext193a_load_assets();
    ext193b_load_assets();
    ext193c_load_assets();
    ext338_effects_load();
}
void ext193_release_assets(void) {
    ext338_effects_release();
    ext193c_release_assets();
    ext193b_release_assets();
    ext193a_release_assets();
    tube_direct_free();
    if (tube_model)
        TBinModel_release(tube_model, 1);
    tube_model = 0;
    model_drop();
}

}
