// Phase 173 (docs/dc/287-arene-barba-ray.md) : arène du Barba Ray, carte GC map_boss07, variante VAR_BARBA de la zone 0x12.
// GC : zone 80299370, tunnel 802F1E04 à 802F1720, tronçons 802F1388, ciel 802F0EB8, collision 802F0FC4.
//
// Le radeau est la carte ; le tunnel défile autour. À la mort du boss il ralentit, un quai vient se raccorder au radeau et le
// téléporteur apparaît au bout. Gerbes, poussière et profil de vitesse : ceux du jeu DC (De Rol Le), sans y toucher.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// Écart voulu : tronçons sur 2 400 unités de chaque côté, 8 000 sur GC.
// @flags -O4
#include "include/arena173.h"

extern "C" {

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_02;                                      // 8C45C98C
extern void *tl_05;                                      // 8C45C998
extern unsigned long current_floor;                      // 8C45C904
extern unsigned long use_ultimate_maps;                  // 8C45C920
extern unsigned long difficulty;                         // 8C480EC0
extern void *demo_camera_models[8];                      // 8C47FBC8, libérés par area_release_demo_camera_models
extern void *TObject_vtable[];                           // 8C26CAA4 (2 + 5 mots)
extern void *TObjColli_vtable[];                         // 8C26D6EC (2 + 15 mots)
extern void *particle_root;                              // 8C4EC660
// @sym 8C45C98C tl_02
// @sym 8C45C998 tl_05
// @sym 8C47FBC8 demo_camera_models
// @sym 8C26CAA4 TObject_vtable
// @sym 8C26D6EC TObjColli_vtable
// @sym 8C4EC660 particle_root

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *TObject_ctor(void *o, void *parent);               // 8C0330E4
void *TObject_dtor(void *o, short del);                  // 8C03311C
void *TObjColli_ctor(void *o, void *parent);             // 8C052214
void *TObjColli_dtor(void *o, short del);                // 8C052284
void entity_set_collision_spheres(void *e, void *s, long n);   // 8C0524A8
void entity_detach_collision_spheres(void *e);           // 8C0524D0
void entity_register(void *e);                           // 8C054290
unsigned short entity_list_remove(void *e);              // 8C0542B0
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
long psoLoadTexturePvmFile(const char *name, void *tl);  // 8C118BAC
long njReleaseTexture(void *tl);                         // 8C38A474
long is_room_cleared(long floor, short room);            // 8C09EB18
long any_player_in_photon_chain(void);                   // 8C1696A4
long rand(void);                                         // 8C12BD28
float fabsf(float v);                                    // 8C12CAF8
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njFadeEnable(void);                                 // 8C39EC04
void njFadeDisable(void);                                // 8C39EBD4
void njCnkSimpleDrawObject(CnkObject *o);                // 8C3B7656
void njCnkSimpleDrawMotion(CnkObject *o, void *motion, float frame);   // 8C3BAD2A
int snd_load_se_bank_file(const char *name);             // 8C05FBD8
void snd_play_bgm(const char *name);                     // 8C100798
void snd_stop_bgm(void);                                 // 8C100894
void snd_stop_se_streams(void);                          // 8C100998
void area_load_shared_assets(void);                      // 8C122EC8
void area_release_shared_assets(void);                   // 8C122F18
void area_create_common_objects(void);                   // 8C122F68
void call_init_table(const AE173 *t, long bytes);        // 8C013620
void call_release_table(const AE173 *t, long bytes);     // 8C01364C
void lights_setup_from_params(const void *entry);        // 8C0142D8
void area_apply_light_params(void);                      // 8C013FC8
void *TObjAreaWarpForest_create(const void *rec);        // 8C033FCC
// De Rol Le : profil de vitesse, gerbes du radeau, poussière, racine des particules détachées
void *tunnel_part_ctor(Profile173 *p);                   // 8C042E38
void tunnel_part_dtor(Profile173 *p, short del);         // 8C042E50
void tunnel_part_reset(Profile173 *p);                   // 8C042E74
void tunnel_part_plan(Profile173 *p, float accel, float decel, float dist, float v0, float k);   // 8C042EB4
float tunnel_part_speed(Profile173 *p);                  // 8C043034
long tunnel_part_step(Profile173 *p, float *out);        // 8C043108
void *raft_splash_ctor(void *o, void *parent, const Vec3f *pos, const Vec3f *vel, float *speed);   // 8C185E2C
void dust_init(void);                                    // 8C1B0C88
void *dust_ctrl_create(void);                            // 8C1B0DB4
void *dust_ctor(void *o, void *parent, Vec3f *pos);      // 8C1B0F50
void particle_root_create(void);                         // 8C185CE8
// @sym 8C052214 TObjColli_ctor
// @sym 8C052284 TObjColli_dtor
// @sym 8C0524A8 entity_set_collision_spheres
// @sym 8C0524D0 entity_detach_collision_spheres
// @sym 8C054290 entity_register
// @sym 8C0542B0 entity_list_remove
// @sym 8C118BAC psoLoadTexturePvmFile
// @sym 8C38A474 njReleaseTexture
// @sym 8C09EB18 is_room_cleared
// @sym 8C1696A4 any_player_in_photon_chain
// @sym 8C12BD28 rand
// @sym 8C12CAF8 fabsf
// @sym 8C39EC04 njFadeEnable
// @sym 8C39EBD4 njFadeDisable
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion
// @sym 8C0330E4 TObject_ctor
// @sym 8C03311C TObject_dtor
// @sym 8C03DF84 TBinModel_release
// @sym 8C100798 snd_play_bgm
// @sym 8C100894 snd_stop_bgm
// @sym 8C100998 snd_stop_se_streams
// @sym 8C122F18 area_release_shared_assets
// @sym 8C013620 call_init_table
// @sym 8C01364C call_release_table
// @sym 8C033FCC TObjAreaWarpForest_create
// @sym 8C042E38 tunnel_part_ctor
// @sym 8C042E50 tunnel_part_dtor
// @sym 8C042E74 tunnel_part_reset
// @sym 8C042EB4 tunnel_part_plan
// @sym 8C043034 tunnel_part_speed
// @sym 8C043108 tunnel_part_step
// @sym 8C185E2C raft_splash_ctor
// @sym 8C1B0C88 dust_init
// @sym 8C1B0DB4 dust_ctrl_create
// @sym 8C1B0F50 dust_ctor
// @sym 8C185CE8 particle_root_create

// chargeurs DC communs aux boss, les mêmes que dans zone168.cpp
void enemy_common_load_assets(void);                     // 8C1083A0
void enemy_common_release_assets(void);                  // 8C1083EC
void attack_probe_create(void);                          // 8C059EB8
void attack_probe_release168(void);                      // 8C059EF8
void enemy_lookat_camera_init(void);                     // 8C0871E0
void enemy_lookat_camera_release168(void);               // 8C087448
void TObjComputer_load_assets(void);                      // 8C086184
// @sym 8C086184 TObjComputer_load_assets
void TObjComputer_release_assets(void);                   // 8C0861E0
// @sym 8C0861E0 TObjComputer_release_assets
void obj_warp_load_assets(void);                         // 8C0888CC
void obj_warp_release_assets168(void);                   // 8C08892C
// @sym 8C1083A0 enemy_common_load_assets
// @sym 8C1083EC enemy_common_release_assets
// @sym 8C059EB8 attack_probe_create
// @sym 8C059EF8 attack_probe_release168
// @sym 8C0871E0 enemy_lookat_camera_init
// @sym 8C087448 enemy_lookat_camera_release168
// @sym 8C0888CC obj_warp_load_assets
// @sym 8C08892C obj_warp_release_assets168

long ext169_in_view(Vec3f *pos, float r);                // cull169.cpp
void ext172_area_init(void);
void ext172_area_release(void);
long ext166_variant(void);
extern const unsigned long *const ext152_light;
extern const DemoEntry173 ext168_demo_entries[3];

#define VAR_BARBA 7
#define ROOM 1
#define LENGTH 800.0f               // un tronçon
#define RANGE 2400.0f               // GC : 8 000 (2 666,67 en écran partagé)
#define VIEW_RADIUS 900.0f
#define CRUISE 9.259259f
#define DOCK 4

static const char *const model_names[] = {
    "boss07_001_obj001.nj", "boss07_001_obj002.nj", "boss07_001_obj004.nj", "boss07_002_obj001.nj", "boss07_002_obj002.nj",
    "boss07_002_obj003.nj", "boss07_002_obj004.nj", "boss07_003_obj001.nj", "boss07_003_obj002.nj", "boss07_003_obj004.nj",
    "boss07_004_obj001.nj", "boss07_004_obj002.nj", "boss07_004_obj004.nj", "boss07_005_obj001.nj", "boss07_005_obj002.nj",
    "boss07_005_obj003.nj", "boss07_005_obj004.nj", "de_obj999_mtn060_bosstenkyu01.nj", "de_obj999_mtn061_bosstenkyu02.nj",
    "de_obj999_mtn062_bosstenkyu03.nj",
};
static const char *const motion_names[] = { "mtn060_bosstenkyu01.njm", "mtn061_bosstenkyu02.njm", "mtn062_bosstenkyu03.njm" };
static const BmlDesc173 tunnel_bml = { "zone173_tunnel.bml", model_names, motion_names, 20, 3 };
#define TUNNEL_PVM "zone173_tunnel.pvm"
#define SKY 17

// tronçon : premier modèle, nombre de modèles. Le dernier modèle se dessine à part, après les autres.
static const struct { long first, count; } parts[5] = { { 0, 3 }, { 3, 4 }, { 7, 3 }, { 10, 3 }, { 13, 4 } };
static const char cruise[31] = { 2, 1, 2, 1, 1, 2, 2, 1, 2, 1, 2, 2, 1, 1, 1, 2, 1, 2, 1, 2, 1, 2, 2, 1, 1, 2, 1, 2, 1, 2, 1 };
static const char ending[10] = { 1, 1, 3, 4, 3, 3, 3, 3, 3, 3 };
static const Vec3f splash_pos[2] = { { 78.0f, 0.0f, 83.0f }, { -78.0f, 0.0f, 83.0f } };
static const Vec3f splash_vel[2] = { { 3.0f, 0.0f, -5.0f }, { -3.0f, 0.0f, -5.0f } };
// téléporteur au bout du quai (TObjAreaWarpForest, vers l'étage 0)
struct WarpRec173 { unsigned short type, w[7]; Vec3f pos; long ang[3]; Vec3f scale; long param[3]; unsigned long ptr; };
static const WarpRec173 warp_rec = { 2, { 0, 0, 0, 0, 0, ROOM, 0 }, { 285.0f, 25.0f, 0.0f }, { 0, 0, 0 }, { 1.0f, 1.0f, 1.0f },
                                     { 0, 0, 0 }, 0 };

#define F_STOP 0x200
#define F_NEG 0x1000
#define F_POS 0x2000
static unsigned long flags;
extern BinModel *ext173_tunnel_model;
BinModel *ext173_tunnel_model;
#define model ext173_tunnel_model
static void *texlist;
static long pvm_loaded;
static Tunnel173 *tunnel;
static void *tunnel_vt[2 + 5], *wall_vt[2 + 15];
static const char tunnel_name[] = "TObjBoss7Tunnel";
static const char wall_name[] = "TObjBoss7TunnelCol";

// ---- demandes du boss ---------------------------------------------------------------------------
void ext173_tunnel_stop_spin(void) { flags &= ~(F_NEG | F_POS); }
void ext173_tunnel_stop_scroll(void) {
    flags |= F_STOP;
    ext173_tunnel_stop_spin();
}
void ext173_tunnel_spin_positive(void) { flags = (flags & ~F_NEG) | F_POS; }
void ext173_tunnel_spin_negative(void) { flags = (flags & ~F_POS) | F_NEG; }

static void drop(void *o) {
    if (o)
        ((Obj173 *)o)->flags |= 1;
}

// ---- bord droit du radeau, fermé pendant le combat -----------------------------------------------
static void *wall_dtor(Wall173 *w, short del) {
    if (w) {
        if (tunnel && tunnel->wall == &w->o)
            tunnel->wall = 0;
        entity_list_remove(w);
        entity_detach_collision_spheres(w);
        TObjColli_dtor(w, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, w);
    }
    return w;
}
static Obj173 *wall_create(void *parent) {
    static const CollSphere173 box = { { 0.0f, 0.0f, 0.0f }, 100.0f, 9.0f, 1, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
    Wall173 *w = (Wall173 *)THeap_heap_alloc(obj_heap, sizeof(Wall173));
    if (!w)
        return 0;
    for (char *c = (char *)w; c < (char *)(w + 1); c++)
        *c = 0;
    TObjColli_ctor(w, parent);
    w->o.vt = wall_vt;
    w->o.name = wall_name;
    w->o.size = sizeof(Wall173);
    w->pos.x = 85.0f;
    w->box = box;
    entity_set_collision_spheres(w, &w->box, 1);
    entity_register(w);
    return &w->o;
}

// ---- défilement ---------------------------------------------------------------------------------
static void add_segment(Tunnel173 *t, long type, float z) {
    for (long i = 0; i < SEGMENTS; i++)
        if (t->seg[i].type < 0) {
            t->seg[i].type = type;
            t->seg[i].z = z;
            return;
        }
}
static Segment173 *dock(Tunnel173 *t) {
    for (long i = 0; i < SEGMENTS; i++)
        if (t->seg[i].type == DOCK)
            return &t->seg[i];
    return 0;
}
static void scroll(Tunnel173 *t, const char *seq, long n, long loop) {
    long i;
    for (i = 0; i < SEGMENTS; i++)
        if (t->seg[i].type >= 0 && (t->seg[i].z -= t->speed) <= -RANGE)
            t->seg[i].type = -1;
    t->offset += t->speed;
    if (t->offset >= LENGTH) {
        t->offset -= LENGTH;
        if (++t->step >= n)
            t->step = loop ? 0 : n - 1;
        add_segment(t, seq[t->step], RANGE - t->offset);
    }
}
static void approach(float *v, float step, float limit) {
    *v += step;
    if (step > 0.0f ? *v > limit : *v < limit)
        *v = limit;
}
static void slide(Tunnel173 *t) {                        // déport latéral demandé par le boss
    float d;
    long on = flags & (F_NEG | F_POS);
    switch (t->strafe_state) {
    case 0:
        if (on) {
            t->strafe_dir = flags & F_NEG ? -1.0f : 1.0f;
            t->strafe_state = 1;
            tunnel_part_plan(&t->part, 0.1f, -0.1f, 150.0f, 5.0f, 2.0f);
            t->x = 0.0f;
        }
        break;
    case 1:
        if (!on) {
            // retour avant la fin de l'aller : le GC repart de la distance atteinte, sens compris
            t->strafe_state = 3;
            tunnel_part_plan(&t->part, 0.1f, -0.1f, t->x, -tunnel_part_speed(&t->part), 2.0f);
        } else {
            if (tunnel_part_step(&t->part, &d))
                t->strafe_state = 2;
            t->x = d * t->strafe_dir;
        }
        break;
    case 2:
        if (!on) {
            t->strafe_state = 3;
            tunnel_part_plan(&t->part, 0.1f, -0.1f, 150.0f, 0.0f, 2.0f);
        }
        break;
    case 3:
        if (tunnel_part_step(&t->part, &d)) {
            t->x = 0.0f;
            t->strafe_state = 0;
        } else {
            t->x = t->strafe_dir * (150.0f - d);
        }
        break;
    }
}
static float random1(void) { return (float)rand() * (1.0f / 32768.0f); }
static void dust(Tunnel173 *t) {
    if (--t->dust > 0)
        return;
    t->dust = 30;
    Vec3f p;
    p.x = (random1() - 0.5f) * 400.0f;
    p.y = random1() * 90.0f + 10.0f;
    p.z = 600.0f;
    void *o = THeap_heap_alloc(obj_heap, 0x34);
    if (o)
        dust_ctor(o, tl_05, &p);
}
static void arrive(Tunnel173 *t) {                       // quai raccordé : le bord s'ouvre, le téléporteur apparaît
    t->state = 2;
    t->speed = 0.0f;
    t->x = -50.0f;
    drop(t->wall);
    t->wall = 0;
    TObjAreaWarpForest_create((const char *)&warp_rec + 4);     // le jeu donne la fiche après ses 4 premiers octets (8C01D694)
}
void ext173_tunnel_run_task(Tunnel173 *t) {
    long i;
    if (!model)
        return;
    for (i = 0; i < 3; i++) {
        float last = (float)(model->motion[i].motion->nb_frame - 1);
        if ((t->sky[i] += 1.0f) >= last)
            t->sky[i] -= last;
    }
    if (t->state == 2)
        return;
    slide(t);
    if (t->state == 0) {
        approach(&t->speed, 0.05f, CRUISE);
        scroll(t, cruise, sizeof(cruise), 1);
        if (flags & F_STOP) {
            flags &= ~F_STOP;
            t->state = 1;
            t->step = 0;
        }
        dust(t);
        return;
    }
    scroll(t, ending, sizeof(ending), 0);
    Segment173 *d = dock(t);
    if (!d)
        return;
    if (d->z < 1.0f) {
        arrive(t);
    } else if (d->z < 100.0f) {
        approach(&t->speed, 0.02f, 0.9259259f);
        approach(&t->x, -1.0f, -50.0f);
    } else if (d->z < 200.0f) {
        approach(&t->speed, 0.04f, 1.851852f);
        approach(&t->x, -1.0f, -30.0f);
    } else if (d->z < 300.0f) {
        approach(&t->speed, 0.06f, 2.777778f);
        approach(&t->x, -1.0f, -15.0f);
    }
}

// ---- dessin -------------------------------------------------------------------------------------
static void draw_segments(Tunnel173 *t, long pass) {
    for (long i = 0; i < SEGMENTS; i++) {
        Segment173 *s = &t->seg[i];
        if (s->type < 0)
            continue;
        Vec3f p;
        p.x = t->x;
        p.y = 0.0f;
        p.z = s->z;
        if (!ext169_in_view(&p, VIEW_RADIUS))
            continue;
        long first = parts[s->type].first, last = first + parts[s->type].count - 1;
        njPushMatrixEx();
        njTranslateEx(&p);
        if (pass)
            njCnkSimpleDrawObject(model->entry[last].object);
        else
            for (long k = first; k < last; k++)
                njCnkSimpleDrawObject(model->entry[k].object);
        njPopMatrixEx();
    }
}
static void tunnel_render(Tunnel173 *t) {
    if (!model || any_player_in_photon_chain())
        return;
    njSetTexture(texlist);
    njFadeDisable();
    for (long i = 0; i < 3; i++)
        njCnkSimpleDrawMotion(model->entry[SKY + i].object, model->motion[i].motion, t->sky[i]);
    njFadeEnable();
    draw_segments(t, 0);
    njFadeDisable();
    draw_segments(t, 1);
    njFadeEnable();
}

static void *tunnel_dtor(Tunnel173 *t, short del) {
    if (t) {
        if (tunnel == t)
            tunnel = 0;
        tunnel_part_dtor(&t->part, -1);
        TObject_dtor(t, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, t);
    }
    return t;
}
static void make_vt(void) {
    long i;
    for (i = 0; i < 2 + 5; i++)
        tunnel_vt[i] = TObject_vtable[i];
    tunnel_vt[2 + 0] = (void *)tunnel_dtor;
    tunnel_vt[2 + 1] = (void *)ext173_tunnel_run_task;
    tunnel_vt[2 + 2] = (void *)tunnel_render;
    for (i = 0; i < 2 + 15; i++)
        wall_vt[i] = TObjColli_vtable[i];
    wall_vt[2 + 0] = (void *)wall_dtor;
}
// État de départ : quai de départ à z = 0, ou quai d'arrivée si le boss est déjà vaincu.
void ext173_tunnel_setup(Tunnel173 *t, long cleared) {
    flags = 0;
    tunnel_part_ctor(&t->part);
    tunnel_part_reset(&t->part);
    t->strafe_dir = 1.0f;
    t->dust = 30;
    for (long i = 0; i < SEGMENTS; i++)
        t->seg[i].type = -1;
    for (float z = RANGE; z > -RANGE; z -= LENGTH) {
        long here = z < LENGTH - 1.0f && z > 1.0f - LENGTH;
        add_segment(t, cleared ? (here ? DOCK : 3) : (here ? 0 : 2), z);
    }
}
void ext173_tunnel_create(void) {
    if (!model || !model->entry || !model->motion)
        return;
    make_vt();
    Tunnel173 *t = (Tunnel173 *)THeap_heap_alloc(obj_heap, sizeof(Tunnel173));
    if (!t)
        return;
    for (char *c = (char *)t; c < (char *)(t + 1); c++)
        *c = 0;
    TObject_ctor(t, tl_02);
    t->o.vt = tunnel_vt;
    t->o.name = tunnel_name;
    t->o.size = sizeof(Tunnel173);
    tunnel = t;
    long cleared = is_room_cleared(current_floor, ROOM);
    ext173_tunnel_setup(t, cleared);
    for (long i = 0; i < 2; i++)
        if ((t->splash[i] = THeap_heap_alloc(obj_heap, 0x44)) != 0)
            raft_splash_ctor(t->splash[i], t, &splash_pos[i], &splash_vel[i], &t->speed);
    if (cleared)
        arrive(t);
    else
        t->wall = wall_create(t);
}

// ---- zone ---------------------------------------------------------------------------------------
static const AE173 boss_assets[6] = {
    { obj_warp_load_assets, obj_warp_release_assets168 },
    { enemy_common_load_assets, enemy_common_release_assets },
    { attack_probe_create, attack_probe_release168 },
    { ext173_barba_load_assets, ext173_barba_release_assets },
    { enemy_lookat_camera_init, enemy_lookat_camera_release168 },
    { TObjComputer_load_assets, TObjComputer_release_assets },     // terminal des quêtes du Labo (phase 379)
};
static const char *const op_motions[] = { "bo07opcam.njm" };
static const char *const en_motions[] = { "bo07encam.njm" };
static const BmlDesc173 op_cam = { "zone173_opcam.bml", 0, op_motions, 0, 1 };
static const BmlDesc173 en_cam = { "zone173_encam.bml", 0, en_motions, 0, 1 };
// Caméras GC du Barba Ray (80488F48) : absolues toutes les deux. La table de la zone est recopiée selon la carte.
static const DemoEntry173 barba_demo[3] = { { &op_cam, 0x0C }, { &op_cam, 0x0C }, { &en_cam, 0x0C } };
extern DemoEntry173 ext173_demo_entries[3];
DemoEntry173 ext173_demo_entries[3];
static long boss_on;

static void demo_load(long i) {
    void *m = syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, ext173_demo_entries[i].files, 0, 0, 0);
    demo_camera_models[i] = m;
}
static void tunnel_load(void) {
    model = 0;
    texlist = 0;
    pvm_loaded = 0;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (!m)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 5, &tunnel_bml, 0, 0, 0);      // 5 : comme De Rol Le, sans charger de textures
    if (!m->entry || !m->motion || !m->entry[0].object || !m->motion[2].motion) {   // fichier absent
        TBinModel_release(m, 1);
        return;
    }
    texlist = m->entry[0].texlist;
    pvm_loaded = texlist && psoLoadTexturePvmFile(TUNNEL_PVM, texlist) >= 0;
    model = m;
}
void ext173_area_init(void) {
    const DemoEntry173 *from;
    boss_on = ext166_variant() == VAR_BARBA;
    from = boss_on ? barba_demo : ext168_demo_entries;
    for (long i = 0; i < 3; i++)
        ext173_demo_entries[i] = from[i];
    tunnel = 0;
    if (!boss_on) {
        ext172_area_init();
        return;
    }
    tunnel_load();                                       // en premier : le PVM passe par un gros tampon provisoire
    snd_load_se_bank_file("se_boss07.mlt");
    area_load_shared_assets();
    demo_load(1);
    demo_load(2);
    dust_init();
    call_init_table(boss_assets, sizeof(boss_assets));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * VAR_BARBA + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    particle_root_create();
    dust_ctrl_create();
    ext173_tunnel_create();
    snd_play_bgm("delo2.adx");
}
void ext173_area_release(void) {
    if (!boss_on) {
        ext172_area_release();
        return;
    }
    boss_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(boss_assets, sizeof(boss_assets));
    drop(tunnel);
    if (model) {
        if (pvm_loaded)
            njReleaseTexture(texlist);
        TBinModel_release(model, 1);
        model = 0;
        texlist = 0;
    }
    area_release_shared_assets();
}

}
