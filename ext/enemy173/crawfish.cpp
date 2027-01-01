// Phase 173, lot A (docs/dc/286-barba-ray.md) : écrevisses de Barba Ray (TBoss7Crawfish), petites (Pig Ray) et
// grandes (Ul Ray). Écrites d'après le comportement de la version GC (80307A4C..80308880) : parent DC TObjEnemy,
// créées par le boss avec une entrée de set fabriquée sur place. Elles sortent de l'eau, courent droit sur le
// joueur le plus proche, frappent une fois chaque joueur touché, puis plongent.
// @flags -O4
#include "include/enemy173.h"
#include "include/barba.h"

extern "C" {

struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern unsigned long difficulty;                          // 8C480EC0
extern void *TObjEnemy_vtable[];                          // 8C26C4FC (2 + 89 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C480EC0 difficulty
// @sym 8C26C4FC TObjEnemy_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void *TObjEnemy_ctor(void *o, void *parent);                          // 8C012008
// @sym 8C012008 TObjEnemy_ctor
void *TObjEnemy_dtor(void *o, short del);                             // 8C0120F4
// @sym 8C0120F4 TObjEnemy_dtor
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void entity_set_attribute_abeast(void *e);                              // 8C05B9D4
// @sym 8C05B9D4 entity_set_attribute_abeast
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void entity_register(void *e);                                        // 8C054290
// @sym 8C054290 entity_register
void *entity_alloc_collision_spheres(void *e, BrSphere *s, long n);   // 8C0523F4
// @sym 8C0523F4 entity_alloc_collision_spheres
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_update_collision_spheres(void *e);                        // 8C053FCC
// @sym 8C053FCC entity_update_collision_spheres
long entity_find_nearest_player_in_view(void *e, Vec3f *out, float range);// 8C04A888 (rend un id, 0xFFFF sans joueur)
// @sym 8C04A888 entity_find_nearest_player_in_view
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long TObjMotion_frame_reached(void *e, float frame);                  // 8C01CF68
// @sym 8C01CF68 TObjMotion_frame_reached
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njScale(void *m, float x, float y, float z);                     // 8C38B224
// @sym 8C38B224 njScale

struct Craw {
    BrEnemy e;                      // TObjEnemy (0x398 au plus), champs propres après TObjEneDD
    Vec3f step;                     // +0x3A8 : pas par image
    long timer, big;
    unsigned long victims;          // joueurs déjà touchés (un bit chacun)
    void *ptcl;
};
struct CrawEntry {                  // entrée de set d'ennemi (0x40)
    short set, f_02, f_04, id, room, f_0A, f_0C, f_0E;
    Vec3f pos;                      // +0x10
    long ang[3];                    // +0x1C
    float params[5];                // +0x28
    short f_3C, f_3E;
};

static const char craw_name[] = "TBoss7Crawfish";
static const char *const craw_models[2] = { "minibaru_body.nj", "minibaru_body_b.nj" };
static const char *const craw_motion_names[6] = { "begin_begin_body.njm", "damage_damage_body.njm", "ride_ride_body.njm",
                                                  "walk_walk_body.njm", "dive_dive_body.njm", "wait_wait_body.njm" };
static const BmlDesc173 craw_bml = { "zone173_crawfish.bml", craw_models, craw_motion_names, 2, 6 };
// mode 1 boucle, 2 suite, 3 arrêt
enum { CM_RUN = 0, CM_HURT = 1, CM_OUT = 2, CM_WALK = 3, CM_DIVE = 4, CM_WAIT = 5 };
static BrMotionDef craw_motions[6] = { { 2, 3, 0, 0.6f, 0 }, { 3, 0, 1, 0.6f, 0 }, { 2, 5, 2, 0.7f, 0 },
                                       { 1, 0, 3, 0.6f, 0 }, { 3, 0, 4, 0.6f, 0 }, { 1, 0, 5, 1.9f, 0 } };
static BrSphere craw_sphere = { { 0.0f, 0.0f, 0.0f }, 10.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static const long craw_angles[4] = { 0xC000, 0x4000, 0x8000, 0 };      // côté : +x, -x, +z ... vers le centre
enum { PH_OUT = 0, PH_AIM = 1, PH_RUN = 2, PH_DIVE = 3, PH_HURT = 4, PH_DEAD = 5 };
enum { P_TRACK = 0x20B, P_DIVE1 = 0x20D, P_DIVE2 = 0x20E };
#define CRAW_HIDDEN SPH_IGNORED
#define FIRST_ID 0xB                // identifiants du boss + 0xB + 1 .. + 0xB + 35
#define RAFT_X 75.0f

static BinModel *craw_model;
static void *craw_vt[2 + 89];

static BrMoveCraw *craw_move(Craw *c) { return (BrMoveCraw *)br_bp.move[c->big ? MV_CRAW1 : MV_CRAW0]; }

static void craw_splash(Craw *c) {
    Vec3f p = c->e.pos;
    p.y = 0.0f;
    br_particle(&p, 0, P_DIVE1, 1, 0, 0);
    br_particle(&p, 0, P_DIVE2, 1, 0, 0);
}

typedef long (*FindHit)(void *, void *, float);
typedef float (*TakeDamage)(void *, void *, float);
struct DamageArg { long kind; float amount; };
typedef float (*ReceiveAttack)(void *, void *, BrSphere *, DamageArg);
// chaque joueur une fois par course ; distance simple (GC : liste de collision), pour ne pas dépendre des masques
static void craw_hit(Craw *c) {
    for (long i = 0; i < 4; i++) {
        BrEnemy *p = br_player(i);
        if (p == 0 || p->spheres == 0 || (c->victims >> i & 1))
            continue;
        float dx = p->pos.x - c->e.pos.x, dy = p->pos.y - c->e.pos.y, dz = p->pos.z - c->e.pos.z;
        float r = 10.0f + p->spheres->r0;
        if (dx * dx + dz * dz > r * r || dy > 20.0f || dy < -20.0f)
            continue;
        c->victims |= 1 << i;
        if (c->big) {
            if (!(p->entity_flags & 0x800)) {       // confusion, ou paralysie en Ultimate
                DamageArg d;
                d.kind = difficulty == 3 ? 0x10 : 0x12;
                d.amount = 100.0f;
                ((ReceiveAttack)VT173(p, 25))(p, c, p->spheres, d);
            }
        } else if (((FindHit)VT173(p, 22))(p, c, 1.0f))
            ((TakeDamage)VT173(p, 24))(p, c, 1.0f);
    }
}

static long craw_step(Craw *c, Vec3f *v) {          // déplacement ; 0 au bord du radeau (hauteur inchangée)
    Vec3f p;
    p.x = c->e.pos.x + v->x;
    p.y = c->e.pos.y + v->y;
    p.z = c->e.pos.z + v->z;
    long ok = ((long (*)(void *, Vec3f *))VT173(c, 19))(c, &p) != 0 && c->e.pos.x <= RAFT_X;
    if (ok) {
        c->e.pos.x = p.x;
        c->e.pos.z = p.z;
    }
    c->e.prev_pos = c->e.pos;
    return ok;
}

static void craw_phase(Craw *c, long phase) {
    c->e.phase = (short)phase;
    c->e.spheres->flags |= CRAW_HIDDEN;
    switch (phase) {
    case PH_OUT:
        c->timer = craw_move(c)->wait - 10;
        break;
    case PH_RUN:
        c->e.motion_index = CM_RUN;
        c->victims = 0;
        br_drop(&c->ptcl);
        c->ptcl = br_particle(&c->e.pos, 0, P_TRACK, 0, 0, 0);
        break;
    case PH_DIVE:
        c->e.motion_index = CM_DIVE;
        break;
    case PH_HURT:
        snd_play_se_at_pos(SE_CRAW_HURT, &c->e.pos, 0, 0);
        c->e.motion_index = CM_HURT;
        break;
    }
}

static void craw_run_task(Craw *c) {
    BrEnemy *e = &c->e;
    float v;
    if (e->phase != PH_DEAD && (e->entity_flags & 0x800))
        craw_phase(c, PH_HURT);
    switch (e->phase) {
    case PH_OUT:
        if (--c->timer < 0)
            craw_phase(c, PH_AIM);
        if (e->motion_index == CM_OUT && TObjMotion_frame_reached(e, 9.0f)) {
            e->spheres->flags &= ~CRAW_HIDDEN;
            snd_play_se_at_pos(c->big ? SE_CRAW_OUT1 : SE_CRAW_OUT0, &e->pos, 0, 0);
        }
        if (e->spheres->flags & CRAW_HIDDEN)
            craw_hit(c);
        break;
    case PH_AIM:
        v = craw_move(c)->speed + 1.0f;
        if ((entity_find_nearest_player_in_view(e, &c->step, 400.0f) & 0xFFFF) == 0xFFFF) {
            c->step.x = njSin(e->angle_y);
            c->step.z = njCos(e->angle_y);
        } else
            vec3_normalize_xz(&c->step);
        c->step.x *= v;
        c->step.y = 0.0f;                           // GC : normalisé en 3D ; le radeau est plat
        c->step.z *= v;
        e->angle_y = (long)(atan2f(c->step.x, c->step.z) * 65536.0f / 6.283184f);
        craw_phase(c, PH_RUN);
        break;
    case PH_RUN:
        e->motion_speed = (craw_move(c)->speed + 1.0f) * 0.1f;
        craw_hit(c);
        if (c->ptcl)
            TParticleCtrl_set_position(c->ptcl, &e->pos);
        if (craw_step(c, &c->step))
            snd_play_se_for_owner(SE_CRAW_WALK, e, &e->pos, 0, 0);
        else {
            br_drop(&c->ptcl);
            craw_phase(c, PH_DIVE);
        }
        break;
    case PH_DIVE:
        if (TObjMotion_frame_reached(e, 8.0f)) {
            craw_splash(c);
            snd_play_se_at_pos(SE_CRAW_DIVE, &e->pos, 0, 0);
        }
        craw_hit(c);
        if (e->motion_index == e->loaded_motion && e->motion_speed == 0.0f)
            e->o.flags |= 1;
        break;
    case PH_HURT:
        br_drop(&c->ptcl);
        craw_phase(c, PH_DEAD);
        break;
    default:
        if (TObjMotion_frame_reached(e, 14.0f))
            craw_splash(c);
        if (e->motion_index == e->loaded_motion && e->motion_speed == 0.0f)
            e->o.flags |= 1;
        break;
    }
    e->center = e->pos;
    e->effect_pos = e->pos;
    entity_update_collision_spheres(e);
    if (!(e->spheres->flags & CRAW_HIDDEN))
        LockOn_offer_object_as_target_wrap(e);
    radar_add_marker_scaled(&e->pos, -0x5DB4, 1, 1, 2.0f);
    TObjMotion_advance_motion(e);
}

static void craw_render(Craw *c) {
    BrEnemy *e = &c->e;
    if (craw_model == 0 || !((long (*)(void *, float, float))VT173(c, 11))(c, 400.0f, 20.0f))
        return;
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njScale(0, e->scale.x, e->scale.y, e->scale.z);
    entity_draw_simple_motion(e);
    njPopMatrixEx();
}

static void *craw_dtor(Craw *c, short del) {
    if (c) {
        br_drop(&c->ptcl);
        entity_free_collision_spheres(c);
        TObjEnemy_dtor(c, 0);                       // retire aussi l'entité de la liste
        if (del > 0)
            THeap_heap_free(obj_heap, c);
    }
    return c;
}

static void craw_create(Barba *b, CrawEntry *rec) {
    Craw *c = (Craw *)THeap_heap_alloc(obj_heap, sizeof(Craw));
    if (c == 0)
        return;
    TObjEnemy_ctor(c, b->craw_root);
    BrEnemy *e = &c->e;
    e->o.vt = craw_vt;
    e->o.name = craw_name;
    e->o.size = sizeof(Craw);
    c->step.x = c->step.y = c->step.z = 0.0f;
    c->victims = 0;
    c->ptcl = 0;
    ((void (*)(void *, void *))VT173(c, 88))(c, rec);
    c->big = e->entry_param1 != 0.0f;
    e->texlist = craw_model->entry[0].texlist;      // les deux modèles partagent la texture du premier
    e->model = craw_model->entry[c->big].object;
    e->spheres = 0;
    entity_alloc_collision_spheres(e, &craw_sphere, 1);
    e->motion_ctrl = 0;
    e->motion_table = craw_motions;
    e->motion_list = craw_model->motion;
    e->motion_index = CM_OUT;
    TObjMotion_set_motion(e, CM_OUT);
    long k = c->big ? BP_CRAW1 : BP_CRAW0;
    TObjEnemy_init_battle_params(e, br_bp.stats[k], br_bp.attack[c->big ? AT_CRAW1 : AT_CRAW0], br_bp.resist[k]);
    entity_set_attribute_abeast(e);                    // GC TBoss7Crawfish_ctor : 800195A0(2) (phase 498)
    entity_register(e);
    enemy_reset_map_state_entry(e);
    e->center = e->effect_pos = e->prev_pos = e->pos;
    craw_phase(c, PH_OUT);
    e->scale.x = e->scale.y = e->scale.z = c->big ? 1.0f : 0.8f;
}

// place d'une formation : param du script = formation, side 0..3
void br_craw_spawn(Barba *b, long side, long place) {
    long form = b->param;
    if (b->craw_root == 0 || craw_model == 0 || (unsigned long)form >= EXT173_FORMS)
        return;
    long kind = ext173_craw_forms[form][place];
    if (kind == 0)
        return;
    unsigned char taken[BR_CRAW_IDS];
    long n;
    for (n = 0; n < BR_CRAW_IDS; n++)
        taken[n] = 0;
    for (BrObj *o = b->craw_root->child; o; o = o->next) {
        n = ((BrEnemy *)o)->entity_id - (b->e.entity_id + FIRST_ID);
        if ((unsigned long)n < BR_CRAW_IDS)
            taken[n] = 1;
    }
    // le même identifiant sur chaque console, même s'il reste une écrevisse chez l'une : rang du script, puis place
    long at = (b->script_index & 3) * 9 + place, k;
    for (k = 0; k < BR_CRAW_IDS - 1 && taken[n = (at + k) % (BR_CRAW_IDS - 1) + 1]; k++)
        ;
    if (k == BR_CRAW_IDS - 1)
        return;
    CrawEntry r;
    for (long i = 0; i < (long)(sizeof r / 4); i++)
        ((long *)&r)[i] = 0;
    r.set = (short)(b->e.set_index + FIRST_ID + n);
    r.f_02 = 1;
    r.id = (short)(b->e.entity_id + FIRST_ID + n);
    r.room = b->e.room;
    r.pos.x = ext173_craw_places[side][place][0];
    r.pos.y = 12.0f;
    r.pos.z = ext173_craw_places[side][place][1];
    r.ang[1] = craw_angles[side];
    r.params[0] = kind == 1 ? 0.0f : 1.0f;
    craw_create(b, &r);
}

static void craw_nothing(void *c) {}
void br_craw_load(void) {
    BinModel *m = craw_model = (BinModel *)syMalloc_wrap(0x440);
    if (m) {
        m->entry = 0;
        m->motion = 0;
        TBinModel_load_bml(m, 1, &craw_bml, 0, 0, 0);
        if (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0)
            br_craw_release();                      // fichier absent : le boss se bat sans écrevisses
    }
    for (long i = 0; i < 2 + 89; i++)
        craw_vt[i] = TObjEnemy_vtable[i];
    craw_vt[2 + 0] = (void *)craw_dtor;
    craw_vt[2 + 1] = (void *)craw_run_task;
    craw_vt[2 + 2] = (void *)craw_render;
    for (long i = 53; i < 60; i++)
        craw_vt[2 + i] = (void *)craw_nothing;      // statuts, comme la classe GC
}
void br_craw_release(void) {
    if (craw_model) {
        TBinModel_release(craw_model, 1);
        craw_model = 0;
    }
}
long br_craw_ready(void) { return craw_model != 0; }

}
