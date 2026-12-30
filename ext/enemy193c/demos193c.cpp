// Phase 193, lot 193c (docs/dc/313c-olga-demos.md) : les cinq démos du combat d'Olga Flow, réécrites pour le DC d'après
// le comportement GC (8033BBF8..8033D9D8, 8033F1E0..8033F7E0). Modèle de l'écriture : TObjDFDemo4 du DC
// (decomp/tests/mwshc/units/TObjDFDemo4.cpp) : caméra de démo, liste d'effets de nœuds, dessin par motion simple.
//   Demo10 : apparition de la forme 1      Demo11 : mort de la forme 1      Demo15 : attente dans la salle 2
//   Demo20 : apparition de la forme 2      Demo21 : mort de la forme 2
// Une démo est un enfant du contrôleur (GC : TObject parent = plot). Elle se détruit seule quand son temps est écoulé
// ou quand l'état du combat change ; la 15 n'a pas de durée : le contrôleur la détruit.
// @flags -O4
// Genres GC des particules propres au lot, dans l'ordre de ext193c_ptcl_table ; lue par tools/dc/enemy193c.py.
// @part193c 0A4 210 211 21C 21D 21F 220 221 223 225 228 22A 22C 22D 22E 22F
// Sons GC, dans l'ordre des ids DC EXT193C_SE.. ; lue par tools/dc/enemy193c.py.
// @se193c 0x4003A105 0x40031222 0x4003A811 0x40032E23 0x40032104 0x40032B25 0x4003A424 0x4003A126 0x40039E28 0x4003A129 0x4003972A 0x40031C2B 0x4003C627 0x4003232C 0x4003942D 0x40032830 0x4003352E 0x00032D2F
#include "include/olga193.h"
#include "include/demo193c.h"

extern "C" {

struct THeap;
struct DemoCam { char kind, flag; short f_02; float f_04, f_08; };
struct Ang3 { long x, y, z; };
struct CsnCtrl { char _pad_0000[0x20]; void *entries[0x200]; };
struct SetRec { char head[0x0C]; Vec3f pos; long ang[3]; Vec3f scale; long params[3]; };   // entrée de set + 4
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern CsnCtrl *map_csn_ctrl;                             // 8C4ED0E0
extern unsigned long local_slot;                          // 8C428D48
// @sym 8C4EA2E0 obj_heap
// @sym 8C26CAA4 TObject_vtable
// @sym 8C47FC00 particle_entries
// @sym 8C4ED0E0 map_csn_ctrl
// @sym 8C428D48 local_slot

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void TObject_queue_destruction_safe(void *o);                         // 8C0A7F14
// @sym 8C0A7F14 TObject_queue_destruction_safe
void camera_set_mode(long m);                                         // 8C0A24A8
// @sym 8C0A24A8 camera_set_mode
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
void demo_camera_set_params(DemoCam *p, long fov);                    // 8C0A5764
// @sym 8C0A5764 demo_camera_set_params
void demo_camera_set_origin(Vec3f *a, Vec3f *b, Ang3 *ang);           // 8C0A5A04
// @sym 8C0A5A04 demo_camera_set_origin
void *node_effect_list_create(const long *desc, Vec3f *states);       // 8C161FC0
// @sym 8C161FC0 node_effect_list_create
void free9_if_not_null(void *p);                                      // 8C16201C
// @sym 8C16201C free9_if_not_null
void node_effect_list_begin_draw(void *l);                            // 8C16205C
// @sym 8C16205C node_effect_list_begin_draw
void object_node_callback_clear(void *l);                             // 8C1620C8
// @sym 8C1620C8 object_node_callback_clear
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
void vibration_play_pattern(long n);                                  // 8C191A6C
// @sym 8C191A6C vibration_play_pattern
long boss_any_player_in_photon_chain(void);                           // 8C05BE80
// @sym 8C05BE80 boss_any_player_in_photon_chain
DemoPlayer193 *get_player_by_id(long id);                             // 8C021EF8
// @sym 8C021EF8 get_player_by_id
void *TObjMapCsn_create(SetRec *rec);                                 // 8C1A1968
// @sym 8C1A1968 TObjMapCsn_create
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njSetTexture(NjTexList *t);                                      // 8C38F718
// @sym 8C38F718 njSetTexture
void draw_object_motion_simple(NjObject *o, NjMotion *m, float frame);// 8C0C3CC8
// @sym 8C0C3CC8 draw_object_motion_simple

// ---- sons, particules ---------------------------------------------------------------------------------------------
enum { S_A105, S_1222, S_A811, S_2E23, S_2104, S_2B25, S_A424, S_A126, S_9E28, S_A129, S_972A, S_1C2B, S_C627,
       S_232C, S_942D, S_2830, S_352E, S_2D2F, S_END };
static const short part_kinds[EXT193C_PTCL_N] = { 0x0A4, 0x210, 0x211, 0x21C, 0x21D, 0x21F, 0x220, 0x221, 0x223, 0x225,
                                                  0x228, 0x22A, 0x22C, 0x22D, 0x22E, 0x22F };
#define P_FALLBACK 0x121                                  // sans disque GC : une entrée du DC

static const char name10[] = "TBoss6Demo10_TYPE1_APPEAR";
static const char name11[] = "TBoss6Demo11_TYPE1_DEAD";
static const char name15[] = "TBoss6Demo15_TYPE2_WAIT";
static const char name20[] = "TBoss6Demo20_TYPE2_APPEAR";
static const char name21[] = "TBoss6Demo21_TYPE2_DEAD";

static void se(long n) { snd_play_se_at_pos(EXT193C_SE + n, 0, 0, 0); }
static void se_hold(long n, void *owner, Vec3f *p) { snd_play_se_for_owner(EXT193C_SE + n, owner, p, 0, 0); }

// genres du lot : table générée (ou repli) ; les autres (0xE3, 0x13C, 0x13D, 0x179) ont le même nom au DC
static const unsigned long *ptcl_entry(long id) {
    for (long i = 0; i < EXT193C_PTCL_N; i++)
        if (part_kinds[i] == id)
            return ext193c_ptcl_table ? ext193c_ptcl_table + i * EXT193C_PTCL_WORDS
                                      : particle_entries + P_FALLBACK * EXT193C_PTCL_WORDS;
    return particle_entries + id * EXT193C_PTCL_WORDS;
}
static void *ptcl(Vec3f *p, long id, long once) {     // once : une seule bouffée (GC spawn_once), sinon émetteur
    static const long none[3] = { 0, 0, 0 };
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, none, ptcl_entry(id), once, 0, 0, 0, 0x40);
    return c;
}
static void emit_keep(void **slot, Vec3f *p, long id) {
    if (*slot == 0)
        *slot = ptcl(p, id, 0);
    else
        TParticleCtrl_set_position(*slot, p);
}
static void emit_drop(void **slot) {
    if (*slot) {
        TObject_queue_destruction_safe(*slot);
        *slot = 0;
    }
}
static long listed(long n, const short *list) {      // liste terminée par -1
    for (; *list >= 0; list++)
        if (*list == n)
            return 1;
    return 0;
}
static void shake(long n, const short *list) {        // GC 802426BC (0xC0, 0xF) : motif 2 du DC (TObjDFDemo*)
    if (listed(n, list))
        vibration_play_pattern(2);
}

// ---- objets -------------------------------------------------------------------------------------------------------
static void *new_obj(unsigned long size, void *parent, void **vt, const char *name) {
    DemoObj193 *o = (DemoObj193 *)THeap_heap_alloc(obj_heap, size);
    if (o) {
        TObject_ctor(o, parent);
        o->vt = vt;
        o->name = name;
        o->size = (unsigned short)size;
        for (char *c = (char *)(o + 1); c < (char *)o + size; c++)
            *c = 0;
    }
    return o;
}
static void free_obj(void *o, short del) {
    TObject_dtor(o, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, o);
}
static void done(void *o) { ((DemoObj193 *)o)->flags |= 1; }

// ---- modèles du BML commun (indices GC du descripteur 804DF150) ------------------------------------------------------
struct DemoPart { NjObject *object; NjTexList *texlist; NjMotion *motion; };
static void part_set(DemoPart *p, long model, long motion) {
    BinModel *m = ext193_bml();
    p->object = 0;
    p->texlist = 0;
    p->motion = 0;
    if (m == 0 || m->entry == 0 || m->motion == 0)
        return;
    p->object = m->entry[model].object;
    p->texlist = m->entry[model].texlist;
    p->motion = m->motion[motion].motion;
}
static void part_draw(const DemoPart *p, float frame, void *nodes) {    // nodes : liste d'effets suivie par ce dessin
    if (p->object == 0 || p->motion == 0)
        return;
    njSetTexture(p->texlist);
    if (nodes)
        node_effect_list_begin_draw(nodes);
    draw_object_motion_simple(p->object, p->motion, frame);
    if (nodes)
        object_node_callback_clear(nodes);
}
static void fade_on(float a) {                          // GC 802AB6D8 / 802AB5B4 (brouillard du GX)
    if (a < 1.0f)
        ext193_darken(a);
}
static void fade_off(float a) {
    if (a < 1.0f)
        ext193_darken_off();
}
static float ramp(long n, long from, long len) { return (float)(n - from) / (float)len; }

// caméra de démo : jeu 1 de la zone (GC Bo06OpCam.rel, quatre motions), relative à l'origine (drapeaux 0x48)
static void demo_camera(Vec3f *org, long motion) {
    DemoCam c = { 1, 0, 0, 0.0f, 0.7f };
    Ang3 a = { 0, 0, 0 };
    c.flag = (char)motion;
    camera_set_mode(2);                                 // GC : mode 5
    demo_camera_set_origin(org, org, &a);
    demo_camera_set_params(&c, 0x416C);
}
static void frame_step(float *f, float step, float last) {
    *f += step;
    if (*f > last)
        *f = last;
}

static Vec3f room2 = { OLGA193_ROOM2_X, 0.0f, 0.0f };   // GC 80477CB4, 804781B8, 804782DC
static Vec3f room1 = { 0.0f, 0.0f, 0.0f };               // GC 804F08E0

static void *vt10[2 + 5], *vt11[2 + 5], *vt15[2 + 5], *vt20[2 + 5], *vt21[2 + 5];

// ==== Demo10 : apparition de la forme 1 (GC 8033BBF8..8033C0B0) ===================================================
struct Demo10 {
    DemoObj193 o;
    DemoPart part[2];               // patte (M3, N35), corps (M6, N36)
    float frame;
    long count;
    void *plot;
    UvScroll193 uv;
    Vec3f node[1];
    void *nodes;
    void *emitter;
};
static const long nodes10[] = { 0, 0, 0, 0, -1, 0, 0, 0 };
static const UvDesc193 uv10[2] = { { 3, 1, 0 }, { 6, 1, 0 } };
static Vec3f org10 = { 0.0f, 25.0f, 75.0f };            // GC 80477B74
static const short shake10[] = { 20, 198, 250, 319, 440, -1 };

void ext193c_demo10(void *plot) {
    Demo10 *d = (Demo10 *)new_obj(sizeof(Demo10), plot, vt10, name10);
    if (d == 0)
        return;
    d->plot = plot;
    part_set(&d->part[0], 3, 35);
    part_set(&d->part[1], 6, 36);
    d->nodes = node_effect_list_create(nodes10, d->node);
    ext193_uv_build(&d->uv, uv10, 2);
    demo_camera(&org10, 2);
}
static void run10(Demo10 *d) {
    long n = d->count;
    frame_step(&d->frame, 0.7f, 349.0f);
    ext193_uv_scroll(&d->uv, 8, 0);
    if (n == 120)
        se(S_A105);
    if (n == 340)
        se(S_1222);
    if (n == 250 || n == 440)
        se(S_A811);
    shake(n, shake10);
    if (n == 1)
        d->emitter = ptcl(&d->node[0], 0x210, 0);
    if (n == 142 || n == 285 || n == 428) {             // la lueur change : 0x211, puis 0x210, puis 0x211
        emit_drop(&d->emitter);
        d->emitter = ptcl(&d->node[0], n == 285 ? 0x210 : 0x211, 0);
    }
    if (d->emitter)
        TParticleCtrl_set_position(d->emitter, &d->node[0]);
    if (++d->count > 499 || ext193_state() != 1)
        done(d);
}
static void draw10(Demo10 *d) {
    if (ext193_state() != 1)                            // en ligne, l'état peut changer avant la fin : modèles libérés
        return;
    njPushMatrixEx();
    njTranslateEx(&org10);
    part_draw(&d->part[0], d->frame, 0);
    part_draw(&d->part[1], d->frame, d->nodes);
    njPopMatrixEx();
}
static void *dtor10(Demo10 *d, short del) {
    if (d) {
        camera_restore_player_mode();
        ext193_mag_reequip();
        ext193_uv_free(&d->uv);
        if (d->nodes) {
            free9_if_not_null(d->nodes);
            d->nodes = 0;
        }
        emit_drop(&d->emitter);
        free_obj(d, del);
    }
    return d;
}

// ==== Demo11 : mort de la forme 1 (GC 8033C0F8..8033C704) ==========================================================
struct Demo11 {
    DemoObj193 o;
    Vec3f org;
    DemoPart part[2];               // patte (M3, N4), corps (M6, N5)
    float frame;
    long count;
    void *plot;
    Vec3f node[5];
    void *nodes;
    void *emitter;
};
static const long nodes11[] = { 0, 0, 0, 0, 4, 0, 0, 0, 6, 0, 0, 0, 25, 0, 0, 0, 49, 0, 0, 0, -1, 0, 0, 0 };
static const short win11[4][3] = { { 7, 42, 4 }, { 71, 128, 3 }, { 107, 137, 1 }, { 142, 185, 2 } };   // GC 80477C60
static const short hit11[] = { 10, 20, 60, 90, -1 };
static const short shake11[] = { 5, 25, 70, 95, 110, 140, 190, 255, -1 };

void ext193c_demo11(void *plot, Vec3f *pos) {            // pos : non lue (GC : le constructeur l'ignore)
    Demo11 *d = (Demo11 *)new_obj(sizeof(Demo11), plot, vt11, name11);
    if (d == 0)
        return;
    d->plot = plot;
    d->org.x = 0.0f;                                    // GC 804F08B8
    d->org.y = 0.0f;
    d->org.z = 70.0f;
    part_set(&d->part[0], 3, 4);
    part_set(&d->part[1], 6, 5);
    d->nodes = node_effect_list_create(nodes11, d->node);
    demo_camera(&d->org, 0);
}
static void run11(Demo11 *d) {
    long n = d->count, i;
    frame_step(&d->frame, 0.7f, 179.0f);
    if (listed(n, hit11))
        se(S_2E23);
    if (n == 30)
        se(S_A811);
    if (n == 152)
        se(S_2104);
    if (n == 249)
        se(S_2B25);
    if (n > 136)
        se_hold(S_A424, d, 0);
    if (n == 78 || n == 14) {
        Vec3f *p = &d->node[n == 78 ? 3 : 4];
        ptcl(p, 0x21C, 1);
        ptcl(p, 0x21D, 1);
    }
    if (n > 184 && (n & 3) == 0) {
        ptcl(&d->node[0], 0x13C, 1);
        ptcl(&d->node[0], 0x13D, 1);
    }
    for (i = 0; i < 4; i++)
        if (win11[i][0] <= n && n < win11[i][1]) {
            emit_keep(&d->emitter, &d->node[win11[i][2]], 0x21F);
            break;
        }
    if (i == 4)
        emit_drop(&d->emitter);
    shake(n, shake11);
    if (++d->count > 256 || ext193_state() != 3)
        done(d);
}
static void draw11(Demo11 *d) {
    if (ext193_state() != 3)                            // comme draw10 : room2 a déjà chargé les modèles de la forme 2
        return;
    long n = d->count;
    float a = n < 191 ? 1.0f : n < 204 ? ramp(204, n, 13) : 0.0f;
    if (a == 0.0f)
        return;
    fade_on(a);
    njPushMatrixEx();
    njTranslateEx(&d->org);
    part_draw(&d->part[0], d->frame, 0);
    part_draw(&d->part[1], d->frame, d->nodes);
    njPopMatrixEx();
    fade_off(a);
}
static void *dtor11(Demo11 *d, short del) {
    if (d) {
        camera_restore_player_mode();
        if (d->nodes) {
            free9_if_not_null(d->nodes);
            d->nodes = 0;
        }
        emit_drop(&d->emitter);
        free_obj(d, del);
    }
    return d;
}

// ==== Demo15 : attente dans la salle 2 (GC 8033F1E0..8033F7E0) =====================================================
// La forme 1 repose au centre de la salle 2 ; une âme (0x225) tourne autour. Quand un joueur visé la touche (25 à
// l'horizontale), ext193c_demo15_done rend 1. Dix boîtes de collision (TObjMapCsn) existent tant qu'elle vit.
#define WALLS15 10
struct Demo15 {
    DemoObj193 o;
    void *plot;
    void *soul;
    long touched;
    DemoPart part[2];               // patte (M3, N31), corps (M6, N33), image 0
    Vec3f pos, prev;
    long turn, wave;
    void *wall[WALLS15];
};
struct Wall15 { short x, z, sx, sy, sz; unsigned short ang; };
static const Wall15 walls15[WALLS15] = {               // GC 804781C4 : x, z autour de la salle 2 ; taille ; angle y
    { -10, -30, 145, 100, 80, 0 },      { -40, 50, 110, 75, 100, 0 },        { -95, -35, 80, 15, 15, 0xD800 },
    { 0, -125, 30, 10, 150, 0xEE00 },   { 42, -95, 15, 10, 50, 0 },          { 70, -37, 38, 40, 100, 0xEE00 },
    { 18, 125, 17, 10, 75, 0xFA00 },    { 42, 140, 45, 10, 5, 0x1000 },      { -5, 137, 45, 10, 5, 0xDC00 },
    { -112, 125, 20, 10, 120, 0xF2C0 } };

static void place15(Demo15 *d) {
    float r = njSin(d->wave) * 40.0f + 230.0f;
    d->pos = room2;
    d->pos.x += njSin(d->turn) * r;
    d->pos.z += njCos(d->turn) * r;
    d->pos.y += 20.0f;
}
static void touch15(Demo15 *d) {
    d->touched = 0;
    for (long i = 0; i < 4; i++) {
        DemoPlayer193 *p = get_player_by_id(i);
        if (p == 0 || !ext193_player_targetable(p))
            continue;
        float dx = d->pos.x - p->pos.x, dz = d->pos.z - p->pos.z;
        if (njSqrt(dx * dx + dz * dz) <= 25.0f) {
            d->touched = 1;
            return;
        }
    }
}
static void wall_drop(void **w) {                       // la boîte a pu partir avant nous à la sortie de la zone
    char *want = (char *)*w + 0x30C;
    if (*w && map_csn_ctrl)
        for (long i = 0; i < 0x200 && map_csn_ctrl->entries[i]; i++)
            if (map_csn_ctrl->entries[i] == want) {
                done(*w);
                break;
            }
    *w = 0;
}

void *ext193c_demo15(void *plot) {
    Demo15 *d = (Demo15 *)new_obj(sizeof(Demo15), plot, vt15, name15);
    if (d == 0)
        return 0;
    d->plot = plot;
    part_set(&d->part[0], 3, 31);
    part_set(&d->part[1], 6, 33);
    for (long i = 0; i < WALLS15; i++) {
        SetRec r;
        char *c = (char *)&r;
        for (unsigned long k = 0; k < sizeof(r); k++)
            c[k] = 0;
        r.pos.x = OLGA193_ROOM2_X + walls15[i].x;
        r.pos.z = walls15[i].z;
        r.ang[1] = walls15[i].ang;
        r.scale.x = walls15[i].sx;
        r.scale.y = walls15[i].sy;
        r.scale.z = walls15[i].sz;
        r.params[0] = 2;
        d->wall[i] = TObjMapCsn_create(&r);
    }
    d->turn = 0x6000;
    d->wave = 0;
    place15(d);
    d->prev = d->pos;
    d->soul = ptcl(&d->pos, 0x225, 0);
    return d;
}
void ext193c_demo15_at(void *v, long t) {
    Demo15 *d = (Demo15 *)v;
    if (d == 0)
        return;
    d->turn = 0x6000 + t * 54;                      // run15 avance par pas entiers
    d->wave = t * 873;
    place15(d);
    d->prev = d->pos;
}
long ext193c_demo15_done(void *d) { return d ? ((Demo15 *)d)->touched : 0; }
static void run15(Demo15 *d) {
    if (boss_any_player_in_photon_chain())
        return;
    d->turn = (long)((float)d->turn + 54.613335f);      // un tour en 1 200 images
    d->wave = (long)((float)d->wave + 873.81335f);      // le rayon ondule en 75 images
    d->prev = d->pos;
    place15(d);
    if (d->soul)
        TParticleCtrl_set_position(d->soul, &d->pos);
    touch15(d);
    se_hold(S_A126, d, &d->pos);
    if (ext193_state() != 4)
        done(d);
}
static void draw15(Demo15 *d) {
    njPushMatrixEx();
    njTranslateEx(&room2);
    part_draw(&d->part[0], 0.0f, 0);
    part_draw(&d->part[1], 0.0f, 0);
    njPopMatrixEx();
}
static void *dtor15(Demo15 *d, short del) {
    if (d) {
        emit_drop(&d->soul);
        for (long i = 0; i < WALLS15; i++)
            wall_drop(&d->wall[i]);
        free_obj(d, del);
    }
    return d;
}

// ==== Demo20 : apparition de la forme 2 (GC 8033C754..8033D090) ====================================================
struct Demo20 {
    DemoObj193 o;
    Vec3f node[8];
    void *nodes;
    void *emitter[9];
    DemoPart form1[2];              // patte (M3, N31), corps (M6, N33) : s'effacent
    DemoPart body, mag, mark;       // corps 2 (M4, N32), mag (M1, N54), marque (M12, N34)
    float frame, mag_frame;
    long count;
    void *plot;
};
static const long nodes20[] = { 36, 0, 0, 0, 48, 0, 0, 0, 54, 0, 0, 0, 58, 0, 0, 0, 72, 0, 0, 0, 75, 0, 0, 0,
                                78, 0, 0, 0, 82, 0, 0, 0, -1, 0, 0, 0 };
static const short win20[9][4] = {                      // GC 80477D50 : début, fin, genre, lieu (-1 salle 2, -2 salle 1, n nœud)
    { 42, 142, 0x22A, -1 }, { 135, 385, 0x228, -1 }, { 148, 200, 0x22D, 1 }, { 185, 228, 0x22D, 2 },
    { 185, 228, 0x22D, 6 }, { 214, 257, 0x22D, 3 }, { 214, 257, 0x22D, 7 }, { 294, 357, 0x22C, 0 },
    { 100, 157, 0x179, -2 } };
static const short shake20[] = { 5, 50, 120, 140, 235, 290, 310, -1 };

void ext193c_demo20(void *plot) {
    Demo20 *d = (Demo20 *)new_obj(sizeof(Demo20), plot, vt20, name20);
    if (d == 0)
        return;
    d->plot = plot;
    part_set(&d->form1[0], 3, 31);
    part_set(&d->form1[1], 6, 33);
    part_set(&d->body, 4, 32);
    part_set(&d->mag, 1, 54);
    part_set(&d->mark, 12, 34);
    d->nodes = node_effect_list_create(nodes20, d->node);
    demo_camera(&room2, 3);
}
static void run20(Demo20 *d) {
    long n = d->count;
    frame_step(&d->frame, 0.7f, 284.0f);
    d->mag_frame += 0.8f;
    if (d->mag_frame >= 30.0f)
        d->mag_frame -= 30.0f;
    if (n == 14)
        se(S_9E28);
    if (n == 114)
        se(S_A129);
    if (n == 238)
        se(S_972A);
    if (n == 285)
        se(S_1C2B);
    se_hold(S_C627, d, 0);
    if (n == 237) {
        ptcl(&room2, 0x221, 1);
        ptcl(&room2, 0x225, 1);
    }
    if (n == 185) {
        ptcl(&d->node[3], 0x220, 1);
        ptcl(&d->node[7], 0x220, 1);
    }
    for (long i = 0; i < 9; i++) {
        if (n < win20[i][0] || n >= win20[i][1]) {
            emit_drop(&d->emitter[i]);
            continue;
        }
        long at = win20[i][3];
        emit_keep(&d->emitter[i], at == -2 ? &room1 : at < 0 ? &room2 : &d->node[at], win20[i][2]);
    }
    shake(n, shake20);
    if (++d->count > 406 || ext193_state() != 5)
        done(d);
}
static void draw20(Demo20 *d) {
    long n = d->count;
    float a;
    njPushMatrixEx();                                   // marque, toujours
    njTranslateEx(&room2);
    part_draw(&d->mark, d->frame, 0);
    njPopMatrixEx();
    a = n < 114 ? 0.0f : n < 142 ? ramp(n, 114, 28) : 1.0f;     // corps de la forme 2 : apparaît
    if (a != 0.0f && d->nodes) {
        fade_on(a);
        njPushMatrixEx();
        njTranslateEx(&room2);
        part_draw(&d->body, d->frame, d->nodes);
        njPopMatrixEx();
        fade_off(a);
    }
    a = n < 114 ? 1.0f : n < 142 ? ramp(142, n, 28) : 0.0f;      // forme 1 : s'efface
    if (a != 0.0f) {
        fade_on(a);
        njPushMatrixEx();
        njTranslateEx(&room2);
        part_draw(&d->form1[0], d->frame, 0);
        part_draw(&d->form1[1], d->frame, 0);
        njPopMatrixEx();
        fade_off(a);
    }
    a = n <= 385 ? 0.0f : n < 400 ? ramp(n, 385, 15) : 1.0f;     // deux mags aux nœuds 4 et 5 (écart : GC négatif)
    if (a != 0.0f) {
        fade_on(a);
        for (long i = 4; i <= 5; i++) {
            njPushMatrixEx();
            njTranslateEx(&d->node[i]);
            part_draw(&d->mag, d->mag_frame, 0);
            njPopMatrixEx();
        }
        fade_off(a);
    }
}
static void *dtor20(Demo20 *d, short del) {
    if (d) {
        for (long i = 0; i < 9; i++)
            emit_drop(&d->emitter[i]);
        camera_restore_player_mode();
        ext193_mag_reequip();
        if (d->nodes) {
            free9_if_not_null(d->nodes);
            d->nodes = 0;
        }
        free_obj(d, del);
    }
    return d;
}

// ==== Demo21 : mort de la forme 2 (GC 8033D108..8033DCF0) ==========================================================
struct Demo21 {
    DemoObj193 o;
    DemoPart part[4];               // corps 2 (M4, N7), corps 2 bis (M5, N7), corps sombre (M8, N8), arme (M13, N61)
    float frame;
    long count;
    void *plot;
    Vec3f org;
    Vec3f node1[1];
    void *nodes1;
    Vec3f node2[1];
    void *nodes2;
    Vec3f node3[2];
    void *nodes3;
    void *emitter[4];
    void *zanzo;
};
static const long nodes21a[] = { 36, 0, 0, 0, -1, 0, 0, 0 };
static const long nodes21b[] = { 25, 0, 0, 0, -1, 0, 0, 0 };
static const long nodes21c[] = { 2, 0, 0, 0, 3, 0, 0, 0, -1, 0, 0, 0 };
static const short win21[4][3] = { { 0, 142, 0x228 }, { 250, 314, 0x22A }, { 285, 428, 0x22E }, { 242, 314, 0x179 } };
static const short shake21[] = { 95, 130, 177, 205, 250, 270, 572, -1 };
static const unsigned long zanzo21[3] = { 0xFFFF4000, 0xFFFFFF60, 0xFFFF4000 };     // GC 80477F04

void ext193c_demo21(void *plot, Vec3f *pos) {
    Demo21 *d = (Demo21 *)new_obj(sizeof(Demo21), plot, vt21, name21);
    if (d == 0)
        return;
    d->plot = plot;
    d->org = room2;                                     // la forme morte, à 60 au plus du centre de la salle 2
    if (pos) {
        float dx = pos->x - room2.x, dz = pos->z - room2.z, r = njSqrt(dx * dx + dz * dz);
        if (r > 60.0f) {
            dx = dx * 60.0f / r;
            dz = dz * 60.0f / r;
        }
        d->org.x += dx;
        d->org.z += dz;
    }
    part_set(&d->part[0], 4, 7);
    part_set(&d->part[1], 5, 7);
    part_set(&d->part[2], 8, 8);
    part_set(&d->part[3], 13, 61);
    d->nodes1 = node_effect_list_create(nodes21a, d->node1);
    d->nodes2 = node_effect_list_create(nodes21b, d->node2);
    d->nodes3 = node_effect_list_create(nodes21c, d->node3);
    demo_camera(&d->org, 1);
    d->zanzo = ext193_zanzo_create(d, 3, 15);
}
static void knock21(Demo21 *d) {                        // le joueur local posé là est renversé (GC : 0x600 en +0x30)
    Vec3f at = d->org;
    at.y -= 2.0f;
    at.z += 6.4f;
    for (long i = 0; i < 4; i++) {
        DemoPlayer193 *p = get_player_by_id(i);
        if (p == 0 || i != (long)local_slot || !ext193_player_here(p))
            continue;
        float dx = p->pos.x - at.x, dz = p->pos.z - at.z;
        if (njSqrt(dx * dx + dz * dz) <= 0.25f)
            p->entity_flags |= 0x600;
    }
}
static void run21(Demo21 *d) {
    long n = d->count;
    Vec3f p, *at[4];
    frame_step(&d->frame, 0.7f, 499.0f);
    if (n == 0)
        se(S_232C);
    if (n == 174 || n == 207)
        se(S_942D);
    if (n == 571)
        se(S_2830);
    if (n > 299 && n < 429)
        se_hold(S_352E, d, 0);
    if (n > 470 && n < 571)
        se_hold(S_2D2F, d, 0);
    if (n == 428)
        ptcl(&d->node2[0], 0x223, 1);
    if (n == 174 || n == 207) {
        p = d->org;
        p.z -= 142.0f;
        ptcl(&p, 0x221, 1);
        ptcl(&p, 0x22F, 1);
    }
    if (n == 570) {
        p = d->org;
        p.y -= 2.0f;
        p.z += 6.4f;
        ptcl(&p, 0x0A4, 1);
        ptcl(&p, 0xE3, 1);
    }
    if (n > 299 && n < 442)
        ptcl(&d->node2[0], 0x22E, 1);
    at[0] = &d->org;
    at[1] = &d->node1[0];
    at[2] = &d->node2[0];
    at[3] = &d->node1[0];
    for (long i = 0; i < 4; i++) {
        if (n < win21[i][0] || n >= win21[i][1])
            emit_drop(&d->emitter[i]);
        else
            emit_keep(&d->emitter[i], at[i], win21[i][2]);
    }
    if (n > 429 && d->zanzo) {                          // traîne de l'arme : bout, milieu, poignée
        Vec3f pts[3];
        pts[0] = d->node3[0];
        pts[2] = d->node3[1];
        pts[1].x = (pts[0].x + pts[2].x) * 0.5f;
        pts[1].y = (pts[0].y + pts[2].y) * 0.5f;
        pts[1].z = (pts[0].z + pts[2].z) * 0.5f;
        ext193_zanzo_set(d->zanzo, pts, zanzo21);
    }
    if (n == 570)
        knock21(d);
    shake(n, shake21);
    if (++d->count > 713 || ext193_state() != 7)
        done(d);
}
static void draw21_one(Demo21 *d, long k, float a, void *nodes) {
    if (a == 0.0f)
        return;
    fade_on(a);
    njPushMatrixEx();
    njTranslateEx(&d->org);
    part_draw(&d->part[k], d->frame, nodes);
    njPopMatrixEx();
    fade_off(a);
}
static void draw21(Demo21 *d) {
    long n = d->count;
    draw21_one(d, 0, n < 257 ? 1.0f : n < 271 ? ramp(271, n, 14) : 0.0f, d->nodes1);
    draw21_one(d, 1, n < 258 || n > 299 ? 0.0f : n < 271 ? ramp(n, 257, 14) : n < 286 ? 1.0f : ramp(300, n, 15), d->nodes1);
    draw21_one(d, 2, n < 286 || n > 427 ? 0.0f : n < 300 ? ramp(n, 285, 15) : 1.0f, d->nodes2);
    draw21_one(d, 3, n > 427 ? 1.0f : 0.0f, d->nodes3);
}
static void *dtor21(Demo21 *d, short del) {
    if (d) {
        for (long i = 0; i < 4; i++)
            emit_drop(&d->emitter[i]);
        camera_restore_player_mode();
        ext193_mag_reequip();
        void **l[3];
        l[0] = &d->nodes1;
        l[1] = &d->nodes2;
        l[2] = &d->nodes3;
        for (long i = 0; i < 3; i++)
            if (*l[i]) {
                free9_if_not_null(*l[i]);
                *l[i] = 0;
            }
        free_obj(d, del);                               // la traîne est un enfant : détruite avec nous
    }
    return d;
}

// ---- chargement ---------------------------------------------------------------------------------------------------
static void table(void **vt, void *dtor, void *run, void *draw) {
    for (long i = 0; i < 2 + 5; i++)
        vt[i] = TObject_vtable[i];
    vt[2] = dtor;
    vt[3] = run;
    vt[4] = draw;
}
void ext193c_load_assets(void) {
    table(vt10, (void *)dtor10, (void *)run10, (void *)draw10);
    table(vt11, (void *)dtor11, (void *)run11, (void *)draw11);
    table(vt15, (void *)dtor15, (void *)run15, (void *)draw15);
    table(vt20, (void *)dtor20, (void *)run20, (void *)draw20);
    table(vt21, (void *)dtor21, (void *)run21, (void *)draw21);
}
void ext193c_release_assets(void) {}

}
