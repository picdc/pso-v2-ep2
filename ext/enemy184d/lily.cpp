// Phase 184, lot D : Del Lily (type 0x61 dans la Tour) de PSO Ep1&2 GameCube sur le DC.
//
// Sur GC, la classe TObjEneRe2Flower (800C2098..800C4D50) donne trois monstres : Poison Lily, Nar Lily et, dans la
// zone 0x23, Del Lily (drapeau 0x800). La Ver.2 a la classe, sans la troisième variante. Ce fichier ajoute cette
// variante à côté de la classe DC, sans la modifier : il construit une fleur DC (8C05CD44), puis change son modèle,
// sa fiche, ses sphères, son attribut et sa vtable (copie de 8C26DE98). Les Poison Lily et Nar Lily des autres zones
// gardent la fabrique 8C05CCD0. Aucun code GC recopié ; formes DC : preuve TObjEneRe2Flower.cpp de pso-v2-decomp.
//
// Différences du Del Lily (GC) : modèle bm_ene_dkflower.bml, fiche de combat 0x25, attribut noir, sphères de rayon 10
// et 20, tir de Megid dans toutes les difficultés, malédiction qui laisse 1 PV, explosion de feu dont la force vient
// de la fiche (mouvement, réel 0), mort en fondu au lieu de s'enfoncer, sons propres.
// @flags -O4
// @bml184d-lily bm_ene_dkflower.bml zone184d_lily.bml
#include "include/enemy184d.h"

// sans dépliage automatique : 4 Ko de moins sur le lot
#pragma auto_inline off

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;
extern void *tl_04;
extern unsigned long difficulty;
extern BinModel *TObjEneRe2Flower_model;
extern long flower_node_index, re2_flower_node_angle;
extern Vec3f *re2flower_bomb_points;
extern void *re2_flower_bp_movement;
extern void *ext184d_flower_vtable[];
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480EC0 difficulty
// @sym 8C4784A4 TObjEneRe2Flower_model
// @sym 8C4784A8 flower_node_index
// @sym 8C4784AC re2_flower_node_angle
// @sym 8C4784B0 re2flower_bomb_points
// @sym 8C4784A0 re2_flower_bp_movement
// @sym 8C26DE98 ext184d_flower_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);
void *syMalloc_wrap(unsigned long n);
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);
void TBinModel_release(void *m, long a);
void bios_font_texture_create(void);
void bios_font_texture_release(void);
void enemy_tint_proxy_init(void);
void *TObjEneRe2Flower_ctor(void *e, void *parent, void *rec);
void TObjEneRe2Flower_state_start(void *e, long ev);
void TObjEneRe2Flower_state_idle(void *e, long ev);
void TObjEneRe2Flower_state_track_target(void *e, long ev);
void TObjEneRe2Flower_state_despawn(void *e, long ev);
Ent *TObjEneRe2Flower_find_curse_target(void *e);
void *TObjEneRe2Flower_EffCurse3_ctor(void *o, void *parent, void *target);
void *battle_param_get_stats(long k);
void *battle_param_get_attack_data(long k);
void *battle_param_get_resist_data(long k);
void *battle_param_get_movement_data(long k);
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);
void TObjEnemy_set_phase(void *e, long phase);
void TObjEnemy_clear_damage_state(void *e);
void enemy_set_ai_state(void *e, long s);
void enemy_on_defeated(void *e);
void TObjEneDD_ST_clear_target(void *e);
long TObjEneDD_ST_check_target_visible(void *e);
void enemy_fade_start_appear(Fade *f);
void enemy_play_appear_effect(Vec3f *p);
void TObjMotion_advance_motion(void *e);
long TObjMotion_frame_reached(void *e, float f);
long is_ultimate_difficulty(void);
long clamp_technique_level(long lv);
void TTecMegid_create(void *caster, Vec3f *from, long angle, long level);
void *TParticleCtrl_create(Vec3f *p, long kind);
void TParticleCtrl_suppress_emission(void *c);
void TParticleCtrl_set_position(void *c, Vec3f *p);
void *TParticleCtrl_spawn_once_flags(Vec3f *p, long kind, unsigned short flags);
void attack_probe_strike_at_owner(void *e, void *atk);
long entity_is_active_target(void *e);
long entity_is_alive(void *e);
float entity_rand_float(void *e);
void player_send_change_hp(unsigned short from, long target, long hp);
void TDeadSpot_Dark_create(Vec3f *p, long a);
void enemy_death_effect_e8_ec(Vec3f *p);
void snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);
void snd_pitch_last_se_ultimate(long d);
float njSin(long a);
float njCos(long a);
void njAddVector(Vec3f *a, Vec3f *b);
// @sym 8C122AC8 THeap_heap_alloc
// @sym 8C011ECC syMalloc_wrap
// @sym 8C03D954 TBinModel_load_bml
// @sym 8C03DF84 TBinModel_release
// @sym 8C05F4B8 bios_font_texture_create
// @sym 8C05F638 bios_font_texture_release
// @sym 8C0C798C enemy_tint_proxy_init
// @sym 8C05CD44 TObjEneRe2Flower_ctor
// @sym 8C05D450 TObjEneRe2Flower_state_start
// @sym 8C05D5A4 TObjEneRe2Flower_state_idle
// @sym 8C05D6A8 TObjEneRe2Flower_state_track_target
// @sym 8C05E2B0 TObjEneRe2Flower_state_despawn
// @sym 8C05D3A4 TObjEneRe2Flower_find_curse_target
// @sym 8C05F820 TObjEneRe2Flower_EffCurse3_ctor
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data
// @sym 8C17989C battle_param_get_movement_data
// @sym 8C05BCAC TObjEnemy_init_battle_params
// @sym 8C05A200 TObjEnemy_set_phase
// @sym 8C05A480 TObjEnemy_clear_damage_state
// @sym 8C05A254 enemy_set_ai_state
// @sym 8C05A4F0 enemy_on_defeated
// @sym 8C05C284 TObjEneDD_ST_clear_target
// @sym 8C05C54C TObjEneDD_ST_check_target_visible
// @sym 8C114B94 enemy_fade_start_appear
// @sym 8C1089AC enemy_play_appear_effect
// @sym 8C01C5F0 TObjMotion_advance_motion
// @sym 8C01CF68 TObjMotion_frame_reached
// @sym 8C05BF54 is_ultimate_difficulty
// @sym 8C05BF74 clamp_technique_level
// @sym 8C0B5904 TTecMegid_create
// @sym 8C0A7A00 TParticleCtrl_create
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
// @sym 8C0A796C TParticleCtrl_set_position
// @sym 8C0A7B4C TParticleCtrl_spawn_once_flags
// @sym 8C05B76C attack_probe_strike_at_owner
// @sym 8C05B5B4 entity_is_active_target
// @sym 8C05B638 entity_is_alive
// @sym 8C04ADF8 entity_rand_float
// @sym 8C02A5A8 player_send_change_hp
// @sym 8C1086C8 TDeadSpot_Dark_create
// @sym 8C1087C0 enemy_death_effect_e8_ec
// @sym 8C05FF54 snd_play_se_at_pos
// @sym 8C060ACC snd_pitch_last_se_ultimate
// @sym 8C38BA4C njSin
// @sym 8C399094 njCos
// @sym 8C3CAEA0 njAddVector

// ---- données propres ---------------------------------------------------------------------------
static const char lily_display_name[] = "Del Lily";
static const char lily_bml_name[] = "zone184d_lily.bml";
static const char *const lily_model_names[1] = { "dkflower_root.nj" };
// mêmes motions et même ordre que la fleur DC (8C2FF0DC) : sa table de motions sert telle quelle
static const char *const lily_motion_names[7] = {
    "attack_re2_b_root.njm", "damege_re2_b_root.njm", "die_re2_b_root.njm", "laugh_re2_b_root.njm",
    "waitc_re2_b_root.njm", "waito_re2_b_root.njm", "wake_re2_b_root.njm" };
static const BmlDesc lily_bml = { lily_bml_name, lily_model_names, lily_motion_names, 1, 7 };

// sons : un id DC par id GC de la liste SE_LILY de tools/dc/enemy184d.py, dans le même ordre
#define SE_BASE 0x3000D
#define SE_SHOOT (SE_BASE + 0)          // GC 0x3A339
#define SE_CURSE (SE_BASE + 1)          // GC 0x3A53A
#define SE_TICK (SE_BASE + 2)           // GC 0x3A33B : battement avant l'explosion
#define SE_BLAST (SE_BASE + 3)          // GC 0x3A63C
#define SE_DEATH (SE_BASE + 4)          // GC 0x3A83D
#define SE_FLINCH (SE_BASE + 5)         // GC 0x3A83E
#define SE_MELEE (SE_BASE + 6)          // GC 0x3A13F
#define SE_PRE_BURST (SE_BASE + 7)      // GC 0x3A341
#define SE_TRACK (SE_BASE + 8)          // GC 0x3A840

#define LILY_DROP_RT 13                 // table du Poison Lily (GC 0x53, hors de la table DC 8C2EE5A0)
#define LILY_BP 4                       // fiches DC du Poison Lily, sans table GC

// événements d'une phase (TObjEneDD_update_phase) : 4 entrée, 0 chaque image, 3 transition, 5 sortie
#define EV_FRAME 0
#define EV_CHECK 3
#define EV_ENTER 4
#define EV_LEAVE 5

static long lily_loaded;
static void *lily_vt[2 + 112];

static BpMove *lily_move(void) { return (BpMove *)re2_flower_bp_movement; }
static void lily_play(Lily *e, long id, long low_in_ultimate) {
    snd_play_se_at_pos(id, &e->pos, 0, 0);
    if (low_in_ultimate)
        snd_pitch_last_se_ultimate(-0x200);
}
static void lily_step_end(Lily *e) {                        // radar du sol et sphères
    ((Fn)VT(e, 108))(e);
    ((Fn)VT(e, 94))(e);
}
// Entrée d'une phase : le Del Lily change le bit 0 de sa première sphère (la fleur DC : de la seconde)
static void lily_enter(Lily *e, short motion, long bit, long ai) {
    e->motion_index = motion;
    ((Fn)VT(e, 102))(e);
    if (bit)
        e->spheres[0].flags |= 1;
    else
        e->spheres[0].flags &= ~1;
    e->flower_flags &= ~8;
    if (ai)
        enemy_set_ai_state(e, ai);
}
static long lily_burst_if_asked(Lily *e) {
    if (!(e->flower_flags & 2))
        return 0;
    TObjEnemy_set_phase(e, 7);
    return 1;
}
// phases reprises du DC : leur changement de bit passe de la seconde sphère à la première
typedef void (*LilyState)(void *, long);
static void lily_shared_state(Lily *e, LilyState f, long ev) {
    unsigned long keep = e->spheres[1].flags & 1;
    f(e, ev);
    if (ev == EV_ENTER) {
        e->spheres[0].flags = (e->spheres[0].flags & ~1) | (e->spheres[1].flags & 1);
        e->spheres[1].flags = (e->spheres[1].flags & ~1) | keep;
    }
}

static void lily_appear(Lily *e, long ev) {                 // GC 800C3898
    switch (ev) {
    case EV_ENTER:
        e->motion_index = 1;
        ((Fn)VT(e, 101))(e);
        e->spheres[0].flags &= ~1;
        e->flower_flags |= 8;
        enemy_set_ai_state(e, 2);
        TObjEneDD_ST_clear_target(e);
        enemy_fade_start_appear(&e->fade);
        enemy_play_appear_effect(&e->pos);
        break;
    case EV_CHECK:
        if (FADE_CALL(&e->fade, FADE_IN))
            TObjEnemy_set_phase(e, 2);
        break;
    case EV_FRAME:
        TObjMotion_advance_motion(e);
        lily_step_end(e);
        break;
    case EV_LEAVE:
        e->flower_flags &= ~8;
        break;
    }
}

static void lily_shoot(Lily *e, long ev) {                  // GC 800C32A4
    switch (ev) {
    case EV_ENTER:
        lily_enter(e, 0, 1, 3);
        e->charge_particles = 0;
        break;
    case EV_CHECK:
        if (!lily_burst_if_asked(e) && (e->motion_ctrl & 0x10))
            TObjEnemy_set_phase(e, 3);
        break;
    case EV_FRAME:
        TObjMotion_advance_motion(e);
        if (e->charge_particles == 0) {
            e->charge_particles = (Ent *)TParticleCtrl_create(&e->charge_pos, 0xD1);
            if (e->charge_particles)
                TParticleCtrl_suppress_emission(e->charge_particles);
        }
        if (e->charge_particles) {
            if (e->motion_frame < 15.0f)
                TParticleCtrl_set_position(e->charge_particles, &e->charge_pos);
            else
                TParticleCtrl_suppress_emission(e->charge_particles);
        }
        if (TObjMotion_frame_reached(e, 12.0f)) {
            Vec3f p = e->bomb_origin;
            p.y = e->pos.y + 12.0f;
            TTecMegid_create(e, &p, e->angle_y, clamp_technique_level(lily_move()->i[0]));
            snd_play_se_at_pos(SE_SHOOT, &e->bomb_origin, 0, 0);
        }
        lily_step_end(e);
        break;
    case EV_LEAVE:
        if (e->charge_particles) {
            e->charge_particles->flags |= 1;
            e->charge_particles = 0;
        }
        break;
    }
}

static void lily_melee(Lily *e, long ev) {                  // GC 800C3050
    switch (ev) {
    case EV_ENTER:
        lily_enter(e, 7, 1, 3);
        e->frames = e->counter = e->melee_ends = 0;
        break;
    case EV_CHECK:
        if (e->frames >= 20)
            TObjEnemy_set_phase(e, 3);
        break;
    case EV_FRAME:
        TObjMotion_advance_motion(e);
        TObjEneDD_ST_check_target_visible(e);
        if (e->counter == 1)
            e->frames++;
        else if (TObjMotion_frame_reached(e, e->motion_frame_count - 1.0f - e->motion_speed)) {
            if (++e->melee_ends >= 3) {
                e->counter = 1;
                e->motion_speed = 0.0f;
            }
        } else if (TObjMotion_frame_reached(e, 10.0f)) {
            Ent *t = e->flower_target;
            if (entity_is_active_target(t) && ((long (*)(void *, void *, float))VT(t, 22))(t, e, 1.0f)) {
                ((float (*)(void *, void *, float))VT(t, 24))(t, e, 1.0f);
                ((void (*)(void *, void *, float))VT(t, 27))(t, e, 3.0f);
            }
            lily_play(e, SE_MELEE, 1);
        }
        lily_step_end(e);
        break;
    case EV_LEAVE:
        e->flower_flags &= ~2;
        break;
    }
}

static void lily_curse(Lily *e, long ev) {                  // GC 800C2E2C
    switch (ev) {
    case EV_ENTER:
        lily_enter(e, 1, 0, 0);
        ((Fn)VT(e, 97))(e);
        e->frames = e->counter = 0;
        break;
    case EV_CHECK:
        if (e->frames >= 30)
            TObjEnemy_set_phase(e, 3);
        break;
    case EV_FRAME:
        TObjMotion_advance_motion(e);
        if (e->frames == 6) {
            Ent *t = TObjEneRe2Flower_find_curse_target(e);
            if (t) {
                void *o = THeap_heap_alloc(obj_heap, 0x2C);
                if (o)
                    TObjEneRe2Flower_EffCurse3_ctor(o, e, t);
                e->flower_target = t;
                e->counter = 1;
                lily_play(e, SE_CURSE, 1);
            }
        } else if (e->frames == 25 && e->counter && entity_is_alive(e->flower_target)
                   && e->flower_target->entity_id < 0x1000)
            player_send_change_hp(e->entity_id, e->flower_target->entity_id, 1);   // il ne reste qu'un PV
        e->frames++;
        lily_step_end(e);
        break;
    case EV_LEAVE:
        e->entity_flags &= ~0x4000000;
        e->flower_flags &= ~2;
        break;
    }
}

static void lily_flinch(Lily *e, long ev) {                 // GC 800C2CA8
    switch (ev) {
    case EV_ENTER:
        lily_enter(e, 4, 0, 0);
        lily_play(e, SE_FLINCH, 1);
        break;
    case EV_CHECK:
        if (e->motion_ctrl & 0x10) {
            long next = e->after_flinch_phase;
            if (next != 8) {
                if (e->current_hp < e->max_hp >> 2)
                    next = 8;
                else if (entity_rand_float(e) < 0.3f)
                    next = 6;
            }
            TObjEnemy_set_phase(e, next);
        }
        break;
    case EV_FRAME:
        TObjMotion_advance_motion(e);
        lily_step_end(e);
        break;
    case EV_LEAVE:
        e->entity_flags &= ~0x200;
        e->flower_flags &= ~2;
        TObjEnemy_clear_damage_state(e);
        break;
    }
}

static void lily_dying(Lily *e, long ev) {                  // GC 800C2A8C
    switch (ev) {
    case EV_ENTER:
        lily_enter(e, 5, 0, 0);
        enemy_on_defeated(e);
        e->frames = 0;
        e->sink_depth = 0.0f;
        lily_play(e, SE_DEATH, 1);
        break;
    case EV_CHECK:
        if (e->frames == 2)
            TObjEnemy_set_phase(e, 11);
        break;
    case EV_FRAME:
        if (e->frames == 0) {
            TObjMotion_advance_motion(e);
            if (e->motion_ctrl & 0x10) {
                Vec3f v;
                e->frames = 1;
                v.x = njSin(e->angle_y) * 10.0f;
                v.y = 0.0f;
                v.z = njCos(e->angle_y) * 10.0f;
                njAddVector(&v, &e->pos);
                TDeadSpot_Dark_create(&v, 50);
                enemy_death_effect_e8_ec(&v);
                // fondu de sortie en rouge, dix images ; le drapeau 8 fait dessiner la fleur DC par ce fondu
                ((void (*)(void *, long))e->fade.vt[2 + FADE_FRAMES])(&e->fade, 10);
                e->fade.level = e->fade.speed * 10.0f + 2.0f;
                e->fade.color[0] = 1.0f;
                e->fade.color[1] = e->fade.color[2] = e->fade.color[3] = 0.0f;
                e->flower_flags |= 8;
            }
            ((Fn)VT(e, 108))(e);
        } else if (e->frames == 1 && FADE_CALL(&e->fade, FADE_OUT))
            e->frames = 2;
        break;
    }
}

static void lily_pre_burst(Lily *e, long ev) {              // GC 800C2914
    switch (ev) {
    case EV_ENTER:
        lily_enter(e, 6, 0, 3);
        e->frames = 0;
        lily_play(e, SE_PRE_BURST, 1);
        break;
    case EV_CHECK:
        if (TObjMotion_frame_reached(e, e->motion_frame_count - 1.0f))
            TObjEnemy_set_phase(e, 3);
        lily_step_end(e);
        break;
    case EV_FRAME:
        TObjMotion_advance_motion(e);
        e->frames++;
        break;
    case EV_LEAVE:
        e->flower_flags &= ~2;
        break;
    }
}

struct BurstAttack { Attack hit; float radius; float k; long mask; };   // lu par 8C05B76C

static void lily_burst(Lily *e, long ev) {                  // GC 800C25F0
    switch (ev) {
    case EV_ENTER:
        lily_enter(e, 1, 0, 8);
        if (!(e->flower_flags & 4)) {
            e->flower_flags |= 4;
            e->frames = 0;
            e->burst_spin = 0;
            e->counter = 1;
            e->burst_tint = 0;
            e->hit_effect_delay = 0;
        }
        break;
    case EV_CHECK:
        if (e->frames > 450) {
            Vec3f p = e->pos;
            BurstAttack a;
            e->entity_flags |= 0x800;
            TObjEnemy_set_phase(e, 10);
            p.y += 5.0f;
            TParticleCtrl_spawn_once_flags(&p, 0xD3, 0x40);
            a.hit.kind = 0;                                 // feu (la fleur DC : poison, 0x10)
            a.hit.power = a.k = lily_move()->f[0];
            a.radius = 30.0f;
            a.mask = 1;                                     // joueurs seulement
            attack_probe_strike_at_owner(e, &a);
            lily_play(e, SE_BLAST, 0);
        }
        break;
    case EV_FRAME: {
        long k = 68;
        TObjMotion_advance_motion(e);
        if (e->hit_effect_delay > 0 && --e->hit_effect_delay == 0)
            TObjEnemy_clear_damage_state(e);
        e->frames += is_ultimate_difficulty() ? 20 : 1;
        if (e->frames < 300) {
            k = 17;
            e->angle_y += 0x400;
        } else if (e->frames < 360) {
            k = 34;
            e->angle_y += 0x800;
        } else if (e->frames < 435)
            e->angle_y += 0x1000;
        if (e->frames >= 435)
            e->burst_tint = 255;
        else if (e->counter == 0) {                         // la teinte rouge monte et descend
            e->burst_tint += k;
            if (e->burst_tint > 255) {
                e->burst_tint = 510 - e->burst_tint;
                e->counter = 1;
                lily_play(e, SE_TICK, 0);
            }
        } else {
            e->burst_tint -= k;
            if (e->burst_tint < 0) {
                e->burst_tint = -e->burst_tint;
                e->counter = 0;
            }
        }
        lily_step_end(e);
        break;
    }
    }
}

static void lily_run_phase(Lily *e, long phase, long ev) {  // slot 93
    switch (phase) {
    case 0: TObjEneRe2Flower_state_start(e, ev); break;
    case 1: lily_appear(e, ev); break;
    case 2: lily_shared_state(e, TObjEneRe2Flower_state_idle, ev); break;
    case 3:
        lily_shared_state(e, TObjEneRe2Flower_state_track_target, ev);
        if (ev == EV_ENTER)
            lily_play(e, SE_TRACK, 0);
        break;
    case 4: lily_shoot(e, ev); break;
    case 5: lily_melee(e, ev); break;
    case 6: lily_curse(e, ev); break;
    case 7: lily_pre_burst(e, ev); break;
    case 8: lily_burst(e, ev); break;
    case 9: lily_flinch(e, ev); break;
    case 10: lily_dying(e, ev); break;
    case 11: TObjEneRe2Flower_state_despawn(e, ev); break;
    }
}

static const char *lily_get_name(Lily *) { return lily_display_name; }

// ---- création ----------------------------------------------------------------------------------
void *ext184d_lily_create(void *rec) {
    if (!lily_loaded)
        return 0;
    Lily *e = (Lily *)THeap_heap_alloc(obj_heap, sizeof(Lily));
    if (e == 0)
        return 0;
    TObjEneRe2Flower_ctor(e, tl_04, rec);                   // modèle : TObjEneRe2Flower_model, posé au chargement
    e->vt = lily_vt;
    e->flower_flags = (e->flower_flags & ~0x400) | 0x800;   // jamais Nar Lily : pas d'échange de textures
    void *s, *a, *r;
    if (ext184d_lily_bp_table) {
        unsigned long d = difficulty;
        const unsigned long *p = ext184d_lily_bp_table + (d > 3 ? 0 : d) * LILY_BP_WORDS;
        s = (void *)p;
        a = (void *)(p + 9);
        r = (void *)(p + 21);
        re2_flower_bp_movement = (void *)(p + 29);
    } else {
        s = battle_param_get_stats(LILY_BP);
        a = battle_param_get_attack_data(LILY_BP);
        r = battle_param_get_resist_data(LILY_BP);
        re2_flower_bp_movement = battle_param_get_movement_data(LILY_BP);
    }
    TObjEnemy_init_battle_params(e, s, a, r);
    e->attribute_flags = (e->attribute_flags & ~2) | 8;     // noir au lieu de bête
    e->drop_rt_index = LILY_DROP_RT;
    if (e->spheres) {
        e->spheres[0].radius = 10.0f;                       // GC 804933FC
        e->spheres[1].radius = 20.0f;
    }
    return e;
}

// ---- chargement --------------------------------------------------------------------------------
void ext184d_lily_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &lily_bml, 0, 0, 0);
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0)) {
        TBinModel_release(m, 1);                            // fichier absent ou illisible : pas de Del Lily
        m = 0;
    }
    TObjEneRe2Flower_model = m;
    lily_loaded = m != 0;
    if (m == 0)
        return;
    flower_node_index = 0;
    re2_flower_node_angle = 0;
    re2flower_bomb_points = 0;
    bios_font_texture_create();
    enemy_tint_proxy_init();
    for (long i = 0; i < 2 + 112; i++)
        lily_vt[i] = ext184d_flower_vtable[i];
    lily_vt[2 + 13] = (void *)lily_get_name;
    lily_vt[2 + 93] = (void *)lily_run_phase;
}

void ext184d_lily_release_assets(void) {
    if (!lily_loaded)
        return;
    bios_font_texture_release();
    TBinModel_release(TObjEneRe2Flower_model, 1);
    TObjEneRe2Flower_model = 0;
    lily_loaded = 0;
}

}
