// @unit armes420
// @flags -O4
// Phase 420 (docs/dc/530-armes-gc.md) : gestes propres des armes portées du GC : pièces mobiles, cartes lancées, projectiles.
//
// Le GC donne une classe à chacune de ces armes ; ici elles gardent la classe Ver.2 de leur groupe. Au chargement du modèle,
// l'arme reçoit une copie de sa vtable dont cinq places passent par ce fichier (une copie par classe). Les armes d'origine
// gardent la leur.
struct Vec3f { float x, y, z; };
struct Argb { float a, r, g, b; };
struct Obj {                                  // TObject
    const char *name;
    unsigned short flags, id;
    void *links[4];
    void **vt;                                // +0x18
};
struct Sphere {                               // sphère de collision (0x2C octets)
    float local[3], radius;
    char _pad_10[0x18 - 0x10];
    unsigned long flags;                      // +0x18
    Vec3f pos;                                // +0x1C
    char _pad_28[4];
};
struct Entity { char _pad[0x20]; unsigned short id; char _pad_22[0xDC - 0x22]; Sphere *spheres; long count; };
struct HitEntry { short id, kind; };
struct Player {
    char _pad_00[0x18];
    void **vt;
    char _pad_1C[4];
    unsigned short id;                        // +0x20
    char _pad_22[0x3C - 0x22];
    Vec3f pos;                                // +0x3C
    char _pad_48[0x64 - 0x48];
    long angle_y;                             // +0x64
    char _pad_68[0xDC - 0x68];
    Sphere *spheres;                          // +0xDC
    char _pad_E0[0x324 - 0xE0];
    Vec3f center;                             // +0x324
    short hp;                                 // +0x330
    char _pad_332[0x754 - 0x332];
    short attack;                             // +0x754 : attaque en cours (Attack)
    char _pad_756[0x784 - 0x756];
    long hits_n;                              // +0x784 : cibles
    HitEntry hits[10];
};
struct Weapon {
    char _pad_00[0x18];
    void **vt;
    char _pad_1C[4];
    char _pad_20[0x28 - 0x20];
    void *texlist;                            // +0x28
    char _pad_2C[0x38 - 0x2C];
    void *model;                              // +0x38
    char _pad_3C[0xE4 - 0x3C];
    short hold_state;                         // +0xE4
    char _pad_E6[0xE8 - 0xE6];
    long item_id;                             // +0xE8
    char _pad_EC[0x136 - 0xEC];
    unsigned char group, _137, variant;       // +0x136, +0x138
    char _pad_139[0x13C - 0x139];
    Player *owner;                            // +0x13C
    char _pad_140[0x1D4 - 0x140];
    void *second;                             // +0x1D4 : second objet du modèle
    char _pad_1D8[0x1FC - 0x1D8];
    unsigned long flags;                      // +0x1FC : 2 = pas de tir par défaut, 0x10 = le porteur attaque
    char _pad_200[0x208 - 0x200];
    short photon;                             // +0x208
};
struct TexName { void *filename; unsigned long attr, texaddr; };
struct TexList { TexName *textures; unsigned long count; };
struct Sprite { TexList *list; long number, frames; void *uv; float w, h; unsigned long color; long f_1C, turns, f_24; };   // doc 498
struct SlicerData { unsigned short player; void *texlist, *model; long item; short type, step; float power; Argb color; };
struct Slicer { char _pad[0x60]; long ax, ay, az; Vec3f scale; };
struct THeap;
struct CsnHit { long _0; Vec3f *pos; };

extern "C" {
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_06;                                      // 8C45C99C
extern void *TObject_vtable[];                           // 8C26CAA4
extern Entity *entity_list[];                            // 8C477D40
extern long num_players;                                 // 8C478374
extern long entity_list_count;                           // 8C47837C
extern long weapon_render_mode;                          // 8C4794F0
extern float attack_power_table[];                       // 8C2F2E0C
void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *TObject_ctor(void *o, void *parent);               // 8C0330E4
void *TObject_dtor(void *o, short del);                  // 8C03311C
long is_battle_mode(void);                               // 8C02B2A4
Player *get_player_by_id(long id);                       // 8C021EF8
Weapon *get_item_by_id(long id);                         // 8C074838
Entity *get_hittable_entity_by_id(unsigned short id, long kind);          // 8C054510
CsnHit *csnVector(Vec3f *a, Vec3f *b, unsigned long mask);                // 8C011214
long player_attack_get_type(short *attack);              // 8C1AB024
long player_attack_get_combo_step(short *attack);        // 8C1AB064
void weapon_get_node_world_point(Weapon *w, Player *p, long node, Vec3f *out);   // 8C075BF0
Argb weapon_get_photon_color(Weapon *w);                 // 8C076028
void weapon_draw_push_render_state(void);                // 8C075040
void weapon_draw_push_constant_material(Argb *c);        // 8C074F8C
long weapon_draw_at_owner_node(Weapon *w, Player *o, long node);          // 8C075A8C
void weapon_update_swing_trail(Weapon *w, long alt);     // 8C077324
Slicer *TTecSlicer_create(SlicerData *d);                // 8C137D7C
void njFadeDisable(void);                                // 8C39EBD4
void njFadeEnable(void);                                 // 8C39EC04
void blend_mode_set_additive(void);                      // 8C0C5674
void blend_mode_set_alpha(void);                         // 8C0C5690
void njDrawPolygon3DExStart(long trans);                 // 8C39C628
void njDrawPolygon3DExSetData(void *v, long n);          // 8C39C680
void njDrawPolygon3DExEnd(void);                         // 8C39C734
extern unsigned long nj_control_3d_flag;                 // 8C58C910
extern TexList effect_texlist;                           // 8C30DEF4
extern unsigned long effect_nt_ids[];                    // 8C47F8A4
extern Sprite sprite_kinds[];                            // 8C2FB91C
void *TParticleCtrl_create(Vec3f *p, long kind);         // 8C0A7A00
void *TParticleCtrl_ctor(void *self, Vec3f *p, const void *entry, long mode, long delay, long limit, long own);     // 8C0A729C
void TParticleCtrl_set_rotation(void *self, long *a);    // 8C0A79B0
void TParticleCtrl_set_position(void *c, Vec3f *p);      // 8C0A796C
void *TParticleCtrl_spawn_once(Vec3f *p, long kind);     // 8C0A7AE0
void *TParticleCtrl_spawn_counted(Vec3f *p, long kind, long delay, long limit);  // 8C0A8024
void spawn_explosion_particles(Vec3f *p);                // 8C10878C
void set_texture_if_present(void *texlist);              // 8C033ED8
void njcnk_push_state(void);                             // 8C39EBD4
void njcnk_pop_state(void);                              // 8C39EC04
void njCnkSimpleDrawObject(void *o);                     // 8C3B7656
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslate(void *m, float x, float y, float z);    // 8C38F8FC
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateX(void *m, long a);                         // 8C38AC68
void njRotateY(void *m, long a);                         // 8C38AED0
void njRotateZ(void *m, long a);                         // 8C38AF6C
void njScaleEx(Vec3f *v);                                // 8C38B2D0
float njSin(long a);                                     // 8C38BA4C
float njCos(long a);                                     // 8C399094
float njSqrt(float x);                                   // 8C38C600
float atan2f(float y, float x);                          // 8C130718
}
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C99C tl_06
// @sym 8C26CAA4 TObject_vtable
// @sym 8C477D40 entity_list
// @sym 8C478374 num_players
// @sym 8C47837C entity_list_count
// @sym 8C4794F0 weapon_render_mode
// @sym 8C2F2E0C attack_power_table
// @sym 8C122AC8 THeap_heap_alloc
// @sym 8C122B3C THeap_heap_free
// @sym 8C0330E4 TObject_ctor
// @sym 8C03311C TObject_dtor
// @sym 8C02B2A4 is_battle_mode
// @sym 8C021EF8 get_player_by_id
// @sym 8C074838 get_item_by_id
// @sym 8C054510 get_hittable_entity_by_id
// @sym 8C011214 csnVector
// @sym 8C1AB024 player_attack_get_type
// @sym 8C1AB064 player_attack_get_combo_step
// @sym 8C075BF0 weapon_get_node_world_point
// @sym 8C076028 weapon_get_photon_color
// @sym 8C075040 weapon_draw_push_render_state
// @sym 8C074F8C weapon_draw_push_constant_material
// @sym 8C075A8C weapon_draw_at_owner_node
// @sym 8C077324 weapon_update_swing_trail
// @sym 8C137D7C TTecSlicer_create
// @sym 8C0A7A00 TParticleCtrl_create
// @sym 8C0A729C TParticleCtrl_ctor
// @sym 8C0A79B0 TParticleCtrl_set_rotation
// @sym 8C30DEF4 effect_texlist
// @sym 8C58C910 nj_control_3d_flag
// @sym 8C39EBD4 njFadeDisable
// @sym 8C39EC04 njFadeEnable
// @sym 8C0C5674 blend_mode_set_additive
// @sym 8C0C5690 blend_mode_set_alpha
// @sym 8C39C628 njDrawPolygon3DExStart
// @sym 8C39C680 njDrawPolygon3DExSetData
// @sym 8C39C734 njDrawPolygon3DExEnd
// @sym 8C47F8A4 effect_nt_ids
// @sym 8C2FB91C sprite_kinds
// @sym 8C0A796C TParticleCtrl_set_position
// @sym 8C0A7AE0 TParticleCtrl_spawn_once
// @sym 8C0A8024 TParticleCtrl_spawn_counted
// @sym 8C10878C spawn_explosion_particles
// @sym 8C033ED8 set_texture_if_present
// @sym 8C39EBD4 njcnk_push_state
// @sym 8C39EC04 njcnk_pop_state
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C38F8FC njTranslate
// @sym 8C38F980 njTranslateEx
// @sym 8C38AC68 njRotateX
// @sym 8C38AED0 njRotateY
// @sym 8C38AF6C njRotateZ
// @sym 8C38B2D0 njScaleEx
// @sym 8C38BA4C njSin
// @sym 8C399094 njCos
// @sym 8C38C600 njSqrt
// @sym 8C130718 atan2f

// ---- armes concernées -------------------------------------------------------------------------------------------
enum { G_SWORD = 2, G_BLADE = 3, G_SLICER = 5, G_RIFLE = 7, G_SHOT = 9, G_CLAW = 0x0D, G_TWIN = 0x0E, G_LAUNCHER = 0x8A, G_CARDS = 0x8B };
enum { MAHU = 8, HITOGATA = 14, DANCING = 15, RAINBOW_BATON = 16, TALIS = 17, GUARDIANNA = 18, RAPPY_FAN = 24, GAL_WIND = 25,
       AMORE_ROSE = 26 };
enum { MAX_HP = 0x198, SPECIAL = 2, NO_DEFAULT_SHOT = 2, ATTACKING = 0x10, HAND = -1, RIGHT_HAND = 48, LEFT_HAND = 35 };

// Pièces mobiles : jusqu'à trois valeurs par arme, chacune avec un pas et une borne au repos et pendant l'attaque (GC, places
// +0xD8 et +0xD4), puis ce que chaque nœud en fait (+0xF0). Angles en 1/65536 de tour.
struct Value { float rest_step, rest, attack_step, attack; };
enum { OP_X = 1, OP_Z, OP_MOVE_X, OP_MOVE_Y, OP_SCALE_YZ, OP_ALPHA, OP_STATE };
struct Part { signed char node, op, value, sign; };
struct Moves { unsigned char group, variant, chained; Value v[3]; Part parts[5]; };

static const Moves moves[] = {
    // G-ASSASSIN'S SABERS (80325D34, 80325D88, 80325CD4) : la seconde pièce attend la première
    { G_BLADE, 13, 1, { { 0x71C, 0x4000, -0xAAA, 0 }, { 0x71C, 0x4000, -0xAAA, 0 } }, { { 1, OP_X, 0, 1 }, { 2, OP_X, 1, 1 } } },
    // PARTISAN of LIGHTNING (80326300, 8032632C, 803262A8)
    { G_TWIN, 3, 0, { { 0.1f, 0, 0.3f, 1 } }, { { 1, OP_SCALE_YZ, 0, 1 }, { 2, OP_SCALE_YZ, 0, 1 } } },
    // DEMOLITION COMET (8032611C, 80326164, 80326060)
    { G_TWIN, 4, 0, { { 0.5f, 5, -1, 0 }, { -0.1f, -1, 0.2f, 0 } },
      { { 2, OP_ALPHA, 1, 1 }, { 3, OP_MOVE_Y, 0, -1 }, { 4, OP_MOVE_Y, 0, 1 } } },
    // RIKA'S CLAW (8034E4A0, 8034E4CC, 8034E414)
    { G_CLAW, 3, 0, { { 0x71C, 0x3555, -0x11C7, 0 } }, { { 1, OP_Z, 0, 1 } } },
    // NEI'S CLAW (8034ECAC, 8034ECF4, 8034EC04)
    { G_CLAW, 4, 0, { { -0x2000, -0x78E3, 0x4000, 0 }, { -0x71C, -0x1C71, 0xE38, 0 } }, { { 2, OP_Z, 0, 1 }, { 8, OP_Z, 1, 1 } } },
    // DARK METEOR (80356DBC, 80356DE8, 80356D48) : à la place des mouvements de la classe Shot
    { G_SHOT, 8, 0, { { 0x71C, 0x2000, -0xE38, 0 } },
      { { 1, OP_Z, 0, 1 }, { 7, OP_Z, 0, -1 }, { 2, OP_STATE, 0, 0 }, { 5, OP_STATE, 0, 0 }, { 8, OP_STATE, 0, 0 } } },
    // GI GUE BAZOOKA (8034EA40, 8034EA98, 8034E9AC)
    { G_RIFLE, 13, 0, { { 0x71C, 0x1C71, -0xE38, 0 }, { -0x71C, -0x1555, 0xAAA, 0 }, { 0x71C, 0x238E, -0x71C, 0 } },
      { { 2, OP_X, 0, 1 }, { 3, OP_X, 1, 1 }, { 4, OP_Z, 2, -1 }, { 5, OP_Z, 2, 1 } } },
    // Lanceurs (802D5BF0, 802D5C1C, 802D5ADC) : RED SCORPIO, GUILTY LIGHT, PHOTON LAUNCHER, LAUNCHER de rang S
    { G_RIFLE, 8, 0, { { 0.5f, 4, -1, 0 } }, { { 1, OP_MOVE_X, 0, 1 } } },
    { G_RIFLE, 9, 0, { { 0.5f, 4, -1, 0 } }, { { 1, OP_MOVE_X, 0, 1 } } },
    { G_RIFLE, 11, 0, { { 0.5f, 4, -1, 0 } }, { { 1, OP_MOVE_X, 0, 1 } } },
    { G_LAUNCHER, 0, 0, { { 0.5f, 4, -1, 0 } }, { { 1, OP_MOVE_X, 0, 1 } } },
};
enum { MOVES = sizeof(moves) / sizeof(moves[0]) };

// Tirs (GC, place +0xD0 : par où part le projectile ; place +0xEC : ses réglages). Portée : table du GC.
enum { FAN = 1, SECOND_MODEL = 2, ROLL = 4, FADE = 8, EXPLODES = 0x10, FLASH = 0x20, WIND = 0x40, SPIN = 0x80, NO_MODEL = 0x100,
       IMPACT_LAND = 0x200 };
struct Shots { unsigned char group, variant; signed char node; unsigned char hits; float range, scale; short flags, trail, impact; };
static const Shots shots[] = {
    { G_SLICER, MAHU, HAND, 1, 150, 4, FAN | SPIN, 0, 0x155 },
    { G_SLICER, TALIS, HAND, 1, 150, 4, FAN | SPIN, 0, 0x1BD },
    { G_SLICER, HITOGATA, HAND, 1, 150, 4, FAN | SPIN, 0, 0x1BF },
    { G_SLICER, DANCING, HAND, 1, 150, 4, SPIN, 0, 0x1BF },
    { G_SLICER, GUARDIANNA, 4, 1, 170, 1, FAN, 0x176, 0 },
    { G_SLICER, GAL_WIND, HAND, 1, 170, 5, FAN | SPIN | WIND, 0, 0x1BF },
    { G_SLICER, AMORE_ROSE, HAND, 1, 150, 1, FAN | SPIN, 0, 0x180 },
    { G_CARDS, 0, HAND, 1, 150, 4, FAN | SPIN, 0, 0x1BD },
    { G_RIFLE, 8, 3, 4, 170, 2, SECOND_MODEL | ROLL | FADE | FLASH | IMPACT_LAND, 0, 0 },
    { G_RIFLE, 9, 3, 4, 170, 2, SECOND_MODEL | ROLL | FADE | FLASH | IMPACT_LAND, 0, 0 },
    { G_RIFLE, 11, 3, 4, 170, 2, SECOND_MODEL | ROLL | FADE | FLASH | IMPACT_LAND, 0, 0 },
    { G_LAUNCHER, 0, 3, 4, 170, 2, SECOND_MODEL | ROLL | FADE | FLASH | IMPACT_LAND, 0, 0 },
    { G_RIFLE, 12, 1, 1, 170, 1, SECOND_MODEL | EXPLODES, 0x1BB, 0 },
    { G_RIFLE, 13, 1, 1, 170, 1, SECOND_MODEL | EXPLODES, 0, 0 },
};
enum { SHOTS = sizeof(shots) / sizeof(shots[0]) };
static const Shots card = { G_SLICER, 9, HAND, 1, 150, 4, FAN | SPIN, 0, 0x1EF };       // les dix cartes de section
enum { PILLARS = 0x1DA };
static const Shots dark_flow = { G_SWORD, 18, HAND, 1, 160, 1, NO_MODEL, PILLARS, 0 };

static const Moves *find_moves(Weapon *w) {
    for (long i = 0; i < MOVES; i++)
        if (moves[i].group == w->group && (moves[i].variant == w->variant || w->group >= 0x89))
            return &moves[i];
    return 0;
}
static long is_section_card(Weapon *w) {
    return w->group == G_SLICER && ((w->variant > MAHU && w->variant < HITOGATA) || (w->variant > GUARDIANNA && w->variant < RAPPY_FAN));
}
static const Shots *find_shots(Weapon *w) {
    if (is_section_card(w))
        return &card;
    for (long i = 0; i < SHOTS; i++)
        if (shots[i].group == w->group && (shots[i].variant == w->variant || w->group >= 0x89))
            return &shots[i];
    return 0;
}

// ---- état, par joueur ---------------------------------------------------------------------------------------------
enum { DOLLS = 5, DOLL_EVERY = 150, DOLL_FIRST = 135, DOLL_TURN = 0x38E };
struct State { float v[3]; short dolls, timer; long orbit; Vec3f doll[DOLLS]; };
static State states[16];
static State *state(Weapon *w) { return &states[w->owner ? w->owner->id & 15 : 15]; }

static long step(float *v, float by, float to) {
    *v += by;
    if (by > 0 ? *v > to : *v < to)
        *v = to;
    return *v == to;
}

// ---- projectile (TItemAttackCol du GC) ----------------------------------------------------------------------------
enum { TOUCHED = 8, SHOT_RADIUS = 5, SHOT_SPEED = 19, BLAST_RADIUS = 50, BLAST_HITS = 10, WALLS = 0x40000100 };
struct Shot : Obj {
    Vec3f pos, start, dir;
    long yaw, pitch, roll;
    float range_sq, scale, power;
    void *model, *texlist, *trail;
    unsigned short player;
    short type, flags, impact, left, touched;
    long item;
    HitEntry seen[TOUCHED];
};
static void *shot_vt[2 + 5];
static const char shot_name[] = "TItemAttackCol";

static void *shot_dtor(Shot *s, short del) {
    if (s->trail)
        ((Obj *)s->trail)->flags |= 1;
    s->trail = 0;
    TObject_dtor(s, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, s);
    return s;
}

static float dot(const Vec3f *a, const Vec3f *b) { return a->x * b->x + a->y * b->y + a->z * b->z; }

// Première sphère touchée entre a et a + d (longueur len) ; seen : cibles déjà touchées
static Entity *touch(Vec3f *a, Vec3f *d, float len, float radius, HitEntry *seen, long n, short *kind, long self) {
    for (long i = is_battle_mode() ? 0 : num_players; i < entity_list_count; i++) {
        Entity *e = entity_list[i];
        if (!e || !e->spheres || e->id == self)
            continue;
        for (long k = 0; k < e->count; k++) {
            Sphere *c = &e->spheres[k];
            Vec3f v;
            v.x = c->pos.x - a->x;
            v.y = c->pos.y - a->y;
            v.z = c->pos.z - a->z;
            float t = dot(&v, d), r = radius + c->radius;
            t = t < 0 ? 0 : t > len ? len : t;
            v.x -= d->x * t;
            v.y -= d->y * t;
            v.z -= d->z * t;
            if (dot(&v, &v) > r * r)
                continue;
            long j;
            for (j = 0; j < n; j++)
                if (seen[j].id == (short)e->id && seen[j].kind == k)
                    break;
            if (j < n || !get_hittable_entity_by_id(e->id, k))
                continue;
            *kind = (short)k;
            return e;
        }
    }
    return 0;
}

static void hit(Weapon *w, Player *o, Entity *e, long type, long kind, float power) {
    ((void (*)(Weapon *, Player *, Entity *, long, long, float))w->vt[2 + 58])(w, o, e, type, kind, power);
}

// Explosion des bazookas (80307658, 8034E8F0) : tout ce qui est à moins de 50, dix cibles au plus
static void explode(Shot *s, Weapon *w, Player *o) {
    static const Vec3f none = { 0, 0, 0 };
    HitEntry seen[BLAST_HITS];
    Vec3f d = none;
    for (long n = 0; n < BLAST_HITS; n++) {
        short kind;
        Entity *e = touch(&s->pos, &d, 0, BLAST_RADIUS, seen, n, &kind, o->id);
        if (!e)
            break;
        seen[n].id = e->id;
        seen[n].kind = kind;
        hit(w, o, e, s->type, kind, s->power);
    }
    spawn_explosion_particles(&s->pos);
}

static void impact(Shot *s) {
    if (s->impact)
        TParticleCtrl_spawn_counted(&s->pos, s->impact, 0, 15);
    if (s->flags & IMPACT_LAND) {                                  // 801095A4
        Vec3f p = s->pos;
        TParticleCtrl_spawn_once(&p, 0x1D0);
        TParticleCtrl_spawn_once(&p, 0x1D1);
        p.y -= 15;
        TParticleCtrl_spawn_once(&p, 0x1D2);
    }
}

static void shot_run(Shot *s) {
    Player *o = get_player_by_id(s->player);
    Weapon *w = get_item_by_id(s->item);
    Vec3f from = s->pos, to;
    float len = SHOT_SPEED;
    short kind;
    if (!o || !w || w->hold_state != 2 || w->owner != o) {
        s->Obj::flags |= 1;
        return;
    }
    to.x = from.x + s->dir.x * len;
    to.y = from.y + s->dir.y * len;
    to.z = from.z + s->dir.z * len;
    CsnHit *c = csnVector(&from, &to, WALLS);
    if (c) {
        to = *c->pos;
        Vec3f d;
        d.x = to.x - from.x;
        d.y = to.y - from.y;
        d.z = to.z - from.z;
        len = njSqrt(dot(&d, &d));
    }
    while (s->left > 0) {
        Entity *e = touch(&from, &s->dir, len, SHOT_RADIUS, s->seen, s->touched, &kind, o->id);
        if (!e)
            break;
        s->seen[s->touched].id = e->id;
        s->seen[s->touched++].kind = kind;
        s->left--;
        s->pos = e->spheres[kind].pos;
        if (s->flags & EXPLODES) {
            explode(s, w, o);
        } else {
            hit(w, o, e, s->type, kind, s->power);
            impact(s);
            if (s->flags & FADE)
                s->power *= 0.75f;
        }
    }
    if (s->left > 0) {
        s->pos = to;
        if (c) {
            if (s->flags & EXPLODES)
                explode(s, w, o);
            else
                impact(s);
        }
    }
    Vec3f d;
    d.x = s->pos.x - s->start.x;
    d.y = s->pos.y - s->start.y;
    d.z = s->pos.z - s->start.z;
    if (s->flags & ROLL)
        s->roll += 0xCCC;
    if (s->trail)
        TParticleCtrl_set_position(s->trail, &s->pos);
    if (c || s->left <= 0 || dot(&d, &d) >= s->range_sq)
        s->Obj::flags |= 1;
}

static void shot_render(Shot *s) {
    if (!s->model)
        return;
    set_texture_if_present(s->texlist);
    njcnk_push_state();
    njPushMatrixEx();
    njTranslateEx(&s->pos);
    njRotateY(0, s->yaw);
    njRotateX(0, s->pitch);
    njRotateZ(0, s->roll);
    Vec3f k;
    k.x = k.y = k.z = s->scale;
    njScaleEx(&k);
    njCnkSimpleDrawObject(s->model);
    njPopMatrixEx();
    njcnk_pop_state();
}

static long bams(float y, float x) { return (long)(atan2f(y, x) * 10430.378f); }

enum { SLOTS = 2 + 60, ATTACK = 2 + 49, ON_ATTACKING = 2 + 50, ON_IDLE = 2 + 51, DRAW = 2 + 52, NODE = 2 + 57, COPIES = 10 };
struct Copy { void **from; void *vt[SLOTS]; };
static Copy copies[COPIES];

// ---- colonnes de lumière de DARK FLOW ------------------------------------------------------------------------------
// Particule 0x1DA du GC, absente du DC. Son image (785591, planche de 16) est la dernière texture de l'arme (items176.py, EXTRA) ;
// pendant les ondes, elle prend la place de l'effet de chargement de quête, comme dans l'arène d'Olga Flow (phase 338, doc 498).
struct Particle420 {
    char name[16];
    long kind;
    unsigned long image;
    float box[3], size, size_rand, grow, speed[2], speed_rand[2], pulse, rate;
    long life, life_rand;
    float drag, gravity, fade_in, fade_out, bounce, f_64, f_68, color_step[4], color[3];
    unsigned char flags[16];
};
extern "C" const Particle420 ext420_fiche = { "granz_lv6", 0, 785591, { 0, 0, 0 }, 0.3f, 0, 1, { 0, 0.07f }, { 0, 0 }, 0, 1, 16, 16,
    1, 0, 0.1f, 0.5f, 0.1f, 20, 99, { 0, 0, -0.3f, 1 }, { 1, 1, 1 }, { 4 } };
enum { LIST = 55, LENT = 752401, LENT_FRAMES = 90 };
static TexName lent_kept;
static float lent_half;
static short lent_place, lent_left;
static Weapon *lent_by;

static void give_back(void) {
    if (!lent_by)
        return;
    effect_texlist.textures[lent_place] = lent_kept;
    effect_nt_ids[lent_place] = LENT;
    sprite_kinds[lent_place].w = sprite_kinds[lent_place].h = lent_half;
    lent_by = 0;
}

static void *pillars(Weapon *w, Vec3f *p) {
    TexList *own = (TexList *)w->texlist;
    long i;
    for (i = 0; i < LIST && effect_nt_ids[i] != ext420_fiche.image; i++)
        ;
    if (i == LIST) {
        if (!own || own->count < 2 || !own->textures[own->count - 1].texaddr)
            return 0;
        for (i = 0; i < LIST && effect_nt_ids[i] != LENT; i++)
            ;
        if (i == LIST || sprite_kinds[i].frames != 16)
            return 0;
        lent_place = (short)i;
        lent_by = w;
        lent_kept = effect_texlist.textures[i];
        lent_half = sprite_kinds[i].w;
        effect_texlist.textures[i].attr = own->textures[own->count - 1].attr;
        effect_texlist.textures[i].texaddr = own->textures[own->count - 1].texaddr;
        effect_nt_ids[i] = ext420_fiche.image;
        sprite_kinds[i].w = sprite_kinds[i].h = 16;
    }
    lent_left = LENT_FRAMES;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    return c ? TParticleCtrl_ctor(c, p, &ext420_fiche, 0, 0, 0, 0) : 0;
}

static void *on_dtor(Weapon *w, short del) {
    void **from = ((Copy *)((char *)w->vt - sizeof(void **)))->from;
    if (lent_by == w)
        give_back();
    return ((void *(*)(Weapon *, short))from[2])(w, del);
}

// 8011ED5C : vers la première cible, sinon droit devant ; angle en plus autour de la verticale
static Shot *shoot(Weapon *w, const Shots *x, Vec3f *from, void *model, float scale, long hits, long angle) {
    Player *o = w->owner;
    Shot *s = (Shot *)THeap_heap_alloc(obj_heap, sizeof(Shot));
    if (!s)
        return 0;
    if (!shot_vt[2]) {
        for (long i = 0; i < 2 + 5; i++)
            shot_vt[i] = TObject_vtable[i];
        shot_vt[2] = (void *)shot_dtor;
        shot_vt[3] = (void *)shot_run;
        shot_vt[4] = (void *)shot_render;
    }
    TObject_ctor(s, tl_06);
    s->vt = shot_vt;
    s->name = shot_name;
    s->pos = s->start = *from;
    s->yaw = o->angle_y + angle;
    s->pitch = 0;
    s->roll = x->flags & SPIN ? 0xC000 : 0;
    long n = o->hits_n;
    if (n > 0 && n <= 10) {
        Entity *e = get_hittable_entity_by_id(o->hits[0].id, o->hits[0].kind);
        if (e) {
            Vec3f *p = &e->spheres[o->hits[0].kind].pos;
            float dx = p->x - from->x, dy = p->y - from->y, dz = p->z - from->z;
            s->yaw = bams(dx, dz) + angle;
            s->pitch = -bams(dy, njSqrt(dx * dx + dz * dz));
        }
    }
    float flat = njCos(s->pitch);
    s->dir.x = njSin(s->yaw) * flat;
    s->dir.y = -njSin(s->pitch);
    s->dir.z = njCos(s->yaw) * flat;
    s->range_sq = x->range * x->range;
    s->scale = scale;
    s->power = attack_power_table[o->attack];
    s->model = x->flags & NO_MODEL ? 0 : model;
    s->texlist = w->texlist;
    s->player = o->id;
    s->type = (short)player_attack_get_type(&o->attack);
    if (x->flags & WIND && s->type == SPECIAL)
        s->type = 1;                                               // drapeau 0x20 du GC : le spécial compte comme une attaque forte
    s->flags = x->flags;
    s->impact = x->impact;
    s->left = (short)hits;
    s->touched = 0;
    s->item = w->item_id;
    s->trail = x->trail == PILLARS ? pillars(w, &s->pos) : x->trail ? TParticleCtrl_create(&s->pos, x->trail) : 0;
    if (s->trail) {                                                // 802E3484 : le jet part vers le haut, incliné selon la visée
        long a[3];
        a[0] = s->yaw + 0x4000;
        a[1] = 0;
        a[2] = 0x4000;
        TParticleCtrl_set_rotation(s->trail, a);
    }
    return s;
}

// ---- DARK METEOR ---------------------------------------------------------------------------------------------------
// Spécial (TItemEffOrgaFlowShot, 80356798 à 80356B28) : une nappe verte part des cinq canons, s'allonge à 200, s'élargit, puis pâlit.
enum { BEAM_POINTS = 5, BEAM_LENGTH = 200, BEAM_STEP = 50, BEAM_CUTS = 8, BEAM_HOLD = 20, BEAM_FADE = 2 };
struct Vtx { Vec3f p; unsigned long color; };                      // NJS_POLYGON_VTX
struct Beam : Obj {
    Vtx v[2 * BEAM_POINTS];                                        // loin, près
    Vec3f base[BEAM_POINTS], side[2], dir;                         // side : vers l'extérieur, à chaque bord
    float length, width, width_max, power;
    long hold, item;
    unsigned short player;
    short type, touched;
    HitEntry seen[TOUCHED];
};
static const signed char beam_nodes[BEAM_POINTS] = { 4, 3, 6, 9, 10 };
static void *beam_vt[2 + 5];
static const char beam_name[] = "TItemEffOrgaFlowShot";

static void *beam_dtor(Beam *b, short del) {
    TObject_dtor(b, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, b);
    return b;
}

static void beam_shape(Beam *b) {
    for (long i = 0; i < 2; i++) {
        Vec3f *edge = &b->base[i ? 4 : 0], *from = &b->base[i ? 3 : 1];
        edge->x = from->x + b->side[i].x * b->width;
        edge->y = from->y + b->side[i].y * b->width;
        edge->z = from->z + b->side[i].z * b->width;
    }
    for (long i = 0; i < BEAM_POINTS; i++) {
        Vtx *far = &b->v[2 * i], *near = far + 1;
        near->p = far->p = b->base[i];
        far->p.x += b->dir.x * b->length;
        far->p.z += b->dir.z * b->length;
        far->color = near->color;
    }
}

static void beam_run(Beam *b) {
    Player *o = get_player_by_id(b->player);
    Weapon *w = get_item_by_id(b->item);
    if (!o || !w || w->hold_state != 2 || w->owner != o) {
        b->flags |= 1;
        return;
    }
    short kind;
    Entity *e;
    while (b->touched < TOUCHED && (e = touch(&b->base[2], &b->dir, b->length, b->width + 4, b->seen, b->touched, &kind, o->id)) != 0) {
        b->seen[b->touched].id = e->id;
        b->seen[b->touched++].kind = kind;
        hit(w, o, e, b->type, kind, b->power);
    }
    if (step(&b->length, BEAM_STEP, BEAM_LENGTH) && step(&b->width, 0.6f, b->width_max) && --b->hold < 0)
        b->flags |= 1;
    for (long i = 1; i < 2 * BEAM_POINTS; i += 2) {
        unsigned long c = b->v[i].color, a = c >> 24;
        b->v[i].color = c & 0xFFFFFF | (a > BEAM_FADE ? a - BEAM_FADE : 0) << 24;
    }
    beam_shape(b);
}

static void beam_render(Beam *b) {                                 // comme swing_trail_draw, 8C077740
    unsigned long control = nj_control_3d_flag;
    njFadeDisable();
    nj_control_3d_flag |= 0x8000;
    blend_mode_set_additive();
    njDrawPolygon3DExStart(1);
    for (long i = 0; i < BEAM_POINTS - 1; i++)
        for (long k = 0; k < BEAM_CUTS; k++) {                     // en tronçons : un triangle qui sort de l'écran est jeté entier
            Vtx q[4];
            for (long n = 0; n < 4; n++) {                         // loin, près, loin, près
                float along = b->length * (k + (n & 1 ? 0 : 1)) * (1.0f / BEAM_CUTS);
                q[n] = b->v[2 * i + (n | 1)];
                q[n].p.x += b->dir.x * along;
                q[n].p.z += b->dir.z * along;
            }
            njDrawPolygon3DExSetData(q, 4);
        }
    blend_mode_set_alpha();
    njDrawPolygon3DExEnd();
    nj_control_3d_flag = control;
    njFadeEnable();
}

static float outward(Vec3f *d, const Vec3f *from, const Vec3f *to) {
    d->x = to->x - from->x;
    d->y = to->y - from->y;
    d->z = to->z - from->z;
    float n = njSqrt(dot(d, d));
    if (n > 0) {
        d->x /= n;
        d->y /= n;
        d->z /= n;
    }
    return n;
}

static void beam(Weapon *w) {
    Player *o = w->owner;
    Beam *b = (Beam *)THeap_heap_alloc(obj_heap, sizeof(Beam));
    if (!b)
        return;
    if (!beam_vt[2]) {
        for (long i = 0; i < 2 + 5; i++)
            beam_vt[i] = TObject_vtable[i];
        beam_vt[2] = (void *)beam_dtor;
        beam_vt[3] = (void *)beam_run;
        beam_vt[4] = (void *)beam_render;
    }
    TObject_ctor(b, tl_06);
    b->vt = beam_vt;
    b->name = beam_name;
    for (long i = 0; i < BEAM_POINTS; i++) {
        weapon_get_node_world_point(w, o, beam_nodes[i], &b->base[i]);
        b->v[2 * i + 1].color = i & 1 ? 0x6040FF40 : 0x00408840;
    }
    b->width_max = 3 * outward(&b->side[0], &b->base[1], &b->base[0]);
    outward(&b->side[1], &b->base[3], &b->base[4]);
    b->dir.x = njSin(o->angle_y);
    b->dir.y = 0;
    b->dir.z = njCos(o->angle_y);
    b->length = b->width = 0;
    b->hold = BEAM_HOLD;
    b->power = attack_power_table[o->attack];
    b->type = SPECIAL;
    b->player = o->id;
    b->item = w->item_id;
    b->touched = 0;
    beam_shape(b);
}

static void meteor(Weapon *w, long special) {                      // 80356B78 : les cinq canons de son modèle
    static const signed char node[5] = { 6, 9, 3, 10, 4 };
    static const short angle[5] = { 0, 0x11C7, -0x11C7, 0x2000, -0x2000 };
    if (special) {
        beam(w);
        return;
    }
    for (long i = 0; i < 5; i++) {
        Vec3f p;
        weapon_get_node_world_point(w, w->owner, node[i], &p);
        ((void (*)(Weapon *, Vec3f *, long, long, long))w->vt[2 + 48])(w, &p, i, angle[i], 1);
    }
}

// ---- places de vtable ---------------------------------------------------------------------------------------------
typedef void (*Method)(Weapon *);
static void original(Weapon *w, long slot) {
    ((Method)((Copy *)((char *)w->vt - sizeof(void **)))->from[slot])(w);
}

static void slicer(Weapon *w) {                                    // TItemWpnSlicer::v49, couleur de photon et taille du GC
    Player *o = w->owner;
    SlicerData d;
    d.player = o->id;
    d.texlist = w->texlist;
    d.model = w->second;
    d.item = w->item_id;
    d.type = (short)player_attack_get_type(&o->attack);
    d.step = (short)player_attack_get_combo_step(&o->attack);
    d.power = attack_power_table[o->attack];
    d.color = weapon_get_photon_color(w);
    Slicer *s = TTecSlicer_create(&d);
    if (s && w->variant == RAPPY_FAN) {                            // 8034E65C
        s->ax += 0x4000;
        s->scale.x = s->scale.y = s->scale.z = 2;
    }
}

static int true_special(Weapon *w, long type) {                    // 8011E55C : spécial, et arme identifiée (TItem::is_identified, v33)
    return type == SPECIAL && ((long (*)(Weapon *))w->vt[2 + 33])(w);
}

static void on_attack(Weapon *w) {
    Player *o = w->owner;
    const Shots *x = find_shots(w);
    Vec3f p;
    if (!o || w->hold_state != 2)
        return;
    if (w->group == G_SLICER && (w->variant == RAPPY_FAN || w->variant == RAINBOW_BATON)) {
        slicer(w);
        return;
    }
    long type = player_attack_get_type(&o->attack);
    if (w->group == G_SHOT) {
        meteor(w, true_special(w, type));
        return;
    }
    if (w->group == G_SWORD) {                                     // DARK FLOW, 80326460 : cinq ondes au spécial, sous un huitième des PV
        original(w, ATTACK);
        w->flags &= ~NO_DEFAULT_SHOT;
        if (true_special(w, type) && o->hp * 8 < *(short *)((char *)o + MAX_HP)) {
            w->flags |= NO_DEFAULT_SHOT;                           // à la place du coup d'épée
            for (long k = -2; k <= 2; k++)
                shoot(w, &dark_flow, &o->pos, 0, 1, 1, k * 0x11C7);
        }
        return;
    }
    if (!x) {
        original(w, ATTACK);
        return;
    }
    if (w->group == G_SLICER && w->variant == DANCING) {           // 802D4DE0 : toutes les poupées partent
        State *s = state(w);
        long turn = s->dolls ? 0x10000 / s->dolls : 0;
        for (long i = 0; i < s->dolls; i++)
            shoot(w, x, &s->doll[i], w->model, x->scale, 1, s->orbit - o->angle_y + i * turn);
        s->dolls = 0;
        s->timer = DOLL_FIRST;
        return;
    }
    void *model = x->flags & SECOND_MODEL ? w->second : w->model;
    float scale = x->scale;
    long hits = x->hits;
    int wind = x->flags & WIND && true_special(w, type);
    if (wind) {                                                    // 802D4AAC
        model = w->second;
        scale = 1;
        hits = TOUCHED;
    }
    weapon_get_node_world_point(w, o, x->node, &p);
    if (x->flags & FLASH)
        TParticleCtrl_spawn_once(&p, 9);
    long n = x->flags & FAN && type == SPECIAL ? 1 : 0;
    for (long k = -n; k <= n; k++) {
        shoot(w, x, &p, model, scale, hits, k * 0x1555);
        if (wind) {
            long cost = *(short *)((char *)o + MAX_HP) * 7 / 100;
            o->hp = (short)(o->hp > cost ? o->hp - cost : 1);
        }
    }
}

static void dolls(Weapon *w) {                                     // 802D5028, 802D4F10 : une poupée de plus toutes les 150 images
    State *s = state(w);
    Player *o = w->owner;
    if (!o || !o->spheres)
        return;
    if (++s->timer >= DOLL_EVERY) {
        s->timer = 0;
        if (s->dolls < DOLLS)
            s->dolls++;
    }
    if (!s->dolls)
        return;
    float r = o->spheres[0].radius + 5;
    long turn = 0x10000 / s->dolls, lean = 0x238E / s->dolls, a = s->orbit, b = 0x31C7;
    for (long i = 0; i < s->dolls; i++, a += turn, b += lean) {   // (0, 0, r) tourné de a autour de l'axe (cos b, sin b, 0)
        Vec3f *p = &s->doll[i];
        p->x = o->center.x + njSin(b) * r * njSin(a);
        p->y = o->center.y - njCos(b) * r * njSin(a);
        p->z = o->center.z + r * njCos(a);
    }
    s->orbit += DOLL_TURN;
}

static void animate(Weapon *w, long attacking) {
    const Moves *m = find_moves(w);
    if (!m) {
        original(w, attacking ? ON_ATTACKING : ON_IDLE);
        if (w->group == G_SLICER && w->variant == DANCING)
            dolls(w);
        return;
    }
    State *s = state(w);
    for (long i = 0; i < 3; i++) {
        const Value *v = &m->v[m->chained && attacking ? 1 - i : i];
        float *f = &s->v[v - m->v];
        if (!(attacking ? v->attack_step : v->rest_step))
            break;
        long done = attacking ? step(f, v->attack_step, v->attack) : step(f, v->rest_step, v->rest);
        if (m->chained && (!done || i == 1))
            break;
    }
}
static void on_attacking(Weapon *w) { animate(w, 1); }
static void on_idle(Weapon *w) { animate(w, 0); }

static void on_node(Weapon *w) {
    const Moves *m = find_moves(w);
    long node = weapon_render_mode;
    if (m) {
        float *v = state(w)->v;
        for (long i = 0; i < 5; i++) {
            const Part *p = &m->parts[i];
            if (!p->op || p->node != node)
                continue;
            float f = v[p->value] * p->sign;
            Vec3f k;
            Argb c;
            switch (p->op) {
            case OP_X: njRotateX(0, (long)f); break;
            case OP_Z: njRotateZ(0, (long)f); break;
            case OP_MOVE_X: njTranslate(0, f, 0, 0); break;
            case OP_MOVE_Y: njTranslate(0, 0, f, 0); break;
            case OP_SCALE_YZ:
                k.x = 1;
                k.y = k.z = f;
                njScaleEx(&k);
                weapon_draw_push_render_state();
                break;
            case OP_ALPHA:
                c.a = f;
                c.r = c.g = c.b = 0;
                weapon_draw_push_constant_material(&c);
                nj_control_3d_flag = nj_control_3d_flag & ~0x10ul | 0x20;     // 801012D0 : la couleur s'ajoute au matériau
                break;
            case OP_STATE: weapon_draw_push_render_state(); break;
            }
        }
        return;
    }
    original(w, NODE);
    const Shots *x = find_shots(w);
    if (!x || node || !(x->flags & SPIN) || (w->group == G_SLICER && w->variant == DANCING))
        return;
    njTranslate(0, 0, 0, 0.5f);                                    // 802D5574 : la carte entre les doigts, trois pour le spécial
    njRotateX(0, 0x18E3);
    if (w->flags & ATTACKING && player_attack_get_type(&w->owner->attack) == SPECIAL) {
        for (long k = -1; k <= 1; k += 2) {
            njPushMatrixEx();
            njRotateX(0, k * 0x2AAA);
            njCnkSimpleDrawObject(w->model);
            njPopMatrixEx();
        }
    }
}

static void on_draw(Weapon *w) {
    if (lent_by == w && --lent_left <= 0)
        give_back();
    original(w, DRAW);
    if (w->group != G_SLICER || w->variant != DANCING || !w->model)
        return;
    State *s = state(w);                                           // 802D4E84
    set_texture_if_present(w->texlist);
    njcnk_push_state();
    for (long i = 0; i < s->dolls; i++) {
        njPushMatrixEx();
        njTranslateEx(&s->doll[i]);
        njRotateX(0, -0x4000);
        njCnkSimpleDrawObject(w->model);
        njPopMatrixEx();
    }
    njcnk_pop_state();
}

// Appelée au chargement du modèle (ext176_weapon_load_model_data), pour une arme de la table
extern "C" void ext420_pret(Weapon *w) {
    const Shots *x = find_shots(w);
    long fan = w->group == G_SLICER && (w->variant == RAPPY_FAN || w->variant == RAINBOW_BATON);
    if (!x && !fan && !find_moves(w) && !(w->group == G_SWORD && w->variant == dark_flow.variant))
        return;
    if (x)
        w->flags |= NO_DEFAULT_SHOT;
    Copy *c = copies;
    for (long i = 0; i < COPIES; i++, c++) {
        if (w->vt == c->vt)
            return;
        if (c->from == w->vt || !c->from)
            break;
    }
    if (c == copies + COPIES)
        return;
    if (!c->from) {
        for (long i = 0; i < SLOTS; i++)
            c->vt[i] = w->vt[i];
        c->from = w->vt;
        c->vt[2] = (void *)on_dtor;
        c->vt[ATTACK] = (void *)on_attack;
        c->vt[ON_ATTACKING] = (void *)on_attacking;
        c->vt[ON_IDLE] = (void *)on_idle;
        c->vt[DRAW] = (void *)on_draw;
        c->vt[NODE] = (void *)on_node;
    }
    State *s = state(w);
    s->v[0] = s->v[1] = s->v[2] = 0;
    s->dolls = 0;
    s->timer = 0;
    s->orbit = 0;
    w->vt = c->vt;
}

// Points d'entrée des essais (tests/test_armes420.py)
extern "C" State *ext420_etats(void) { return states; }
extern "C" void ext420_anime(Weapon *w, long attacking) { animate(w, attacking); }
extern "C" Shot *ext420_tir(Weapon *w, Vec3f *from, long angle) { return shoot(w, find_shots(w), from, w->model, 1, 1, angle); }
extern "C" void ext420_vol(Shot *s) { shot_run(s); }
extern "C" void ext420_ondes(Weapon *w) { on_attack(w); }
extern "C" void ext420_rend(void) { give_back(); }
extern "C" void ext420_rayon(Beam *b) { beam_run(b); }
