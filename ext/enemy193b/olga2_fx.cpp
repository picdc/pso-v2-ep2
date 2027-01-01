// Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : objets de la seconde forme d'Olga Flow. Réécriture DC du
// comportement GC, aucune ligne GC recopiée :
//   - rochers (TBoss6Rock, 80352DBC..80353E44) : 32 places fixes, chute, boîte de collision (TObjMapCsn), éclats ;
//   - vague du sabre (TBoss6SwordWave, 80355A30..80356158), double coup (TBoss6DPB, 8035CAE8..8035CF64) et sa pluie ;
//   - rochers en chasse (TBoss6RockChase, 8036C5A8..8036CAC8), éclats (TBoss6CrushRock, TBoss6CrushPtcl) ;
//   - âme (TBoss6EffFlowSoul), possession (TBoss6EffHyoui) ;
//   - mags (TBoss6Mag, 8032DB14..8032FDE4, phases 803362B0..803365A8) et leurs mines (TBoss6MagMine, 80367D70..8036861C).
// Rochers : un tableau statique tenu par la forme, pas des objets du jeu. Objets courts : enfants de la forme. Mags et
// mines : ennemis DC (TObjEneDD_ST) de la liste tl_04, identifiants pris au contrôleur.
// @flags -O4
// Genres GC des particules du lot, dans l'ordre de la table (olga193b.h) ; lue par tools/dc/enemy193b.py.
// @part193b 036 0FB 0FC 134 137 138 139 13A 13B 146 203 204 212 213 219 21C 21D 21E 220 221 222 223 224 225 226 227 228 229 22A 22B 22C 22D 22F
#include "include/olga193.h"
#include "include/olga193b.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------------------------------
struct THeap;
struct SetRec { char head[0x0C]; Vec3f pos; long ang[3]; Vec3f scale; long params[3]; };   // entrée de set + 4
struct BmlDesc193b { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
extern unsigned long difficulty;                          // 8C480EC0
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C47FC00 particle_entries
// @sym 8C26CAA4 TObject_vtable
// @sym 8C26DB1C TObjEneDD_ST_vtable
// @sym 8C480EC0 difficulty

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
void TObject_queue_destruction_safe(void *o);                         // 8C0A7F14
// @sym 8C0A7F14 TObject_queue_destruction_safe
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, ObSphere *s, long n); // 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void entity_set_attribute_dark(void *e);                                // 8C05B9FC
// @sym 8C05B9FC entity_set_attribute_dark
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void entity_set_attribute_native(void *e);                            // 8C05B9C0
// @sym 8C05B9C0 entity_set_attribute_native
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_spheres_place_from_offsets(void *e, Vec3f *offs);         // 8C05B33C
// @sym 8C05B33C entity_spheres_place_from_offsets
void entity_collide_with_players_and_enemies(void *e);                // 8C0524DC
// @sym 8C0524DC entity_collide_with_players_and_enemies
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
void *get_player_by_id(long id);                                      // 8C021EF8
// @sym 8C021EF8 get_player_by_id
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
void *TObjMapCsn_create(SetRec *rec);                                 // 8C1A1968
// @sym 8C1A1968 TObjMapCsn_create
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
long angle_diff_s16(long a, long b);                                  // 8C0C5648
// @sym 8C0C5648 angle_diff_s16
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void draw_object_motion_simple(NjObject *o, NjMotion *m, float frame);// 8C0C3CC8
// @sym 8C0C3CC8 draw_object_motion_simple
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njRotateZ(void *m, long a);                                      // 8C38AF6C
// @sym 8C38AF6C njRotateZ

typedef void (*PlFn)(void *p, long a);
typedef float (*RecvFn)(void *e, void *src, void *sphere, ObHit h);

// ---- données ---------------------------------------------------------------------------------------------------------
static const short part_kinds[EXT193B_PTCL_N] = { 0x036, 0x0FB, 0x0FC, 0x134, 0x137, 0x138, 0x139, 0x13A, 0x13B, 0x146,
                                                  0x203, 0x204, 0x212, 0x213, 0x219, 0x21C, 0x21D, 0x21E, 0x220, 0x221,
                                                  0x222, 0x223, 0x224, 0x225, 0x226, 0x227, 0x228, 0x229, 0x22A, 0x22B,
                                                  0x22C, 0x22D, 0x22F };
#define P_FALLBACK 0x121                                  // sans disque GC : une entrée du DC
#define TO_ANGLE 10430.378f
enum { M_MAG = 1, M_MINE = 2, N_MINE = 0 };                // BML commun (indices GC)

static const char wave_name[] = "TBoss6SwordWave";
static const char dpb_name[] = "TBoss6DPB";
static const char shower_name[] = "TDPBShower";
static const char chase_name[] = "TBoss6RockChase";
static const char crush_name[] = "TBoss6CrushRock";
static const char cptcl_name[] = "TBoss6CrushPtcl";
static const char soul_name[] = "TBoss6EffFlowSoul";
static const char hyoui_name[] = "TBoss6EffHyoui";
static const char mag_name[] = "TBoss6Mag";
static const char mine_name[] = "TBoss6MagMine";

// BML des rochers (boss06_rock_dat.bml, textures jointes à la première entrée par tools/dc/enemy193b.py)
static const char *const rock_names[7] = { "b_iwa_p_ori.nj", "b_iwa_p_p01.nj", "b_iwa_p_p02.nj", "b_iwa_p_p03.nj",
                                           "waste_koware_ori.nj", "waste_koware_p01.nj", "waste_koware1_p02.nj" };
static const BmlDesc193b rock_bml_desc = { "zone193_rock.bml", rock_names, 0, 7, 0 };
static BinModel *rock_bml;

// deux sortes de rochers (GC 80478FE0) : modèle, rayon, hauteur, échelle de la boîte, rayon d'abri
struct RockKind { long bml; float radius, height, csn, shelter; };
static const RockKind rock_kinds[2] = { { 4, 10.0f, 35.0f, 7.2f, 19.2f }, { 0, 20.0f, 35.0f, 14.4f, 33.4f } };

static void *wave_vt[2 + 5], *dpb_vt[2 + 5], *shower_vt[2 + 5], *chase_vt[2 + 5], *crush_vt[2 + 5], *cptcl_vt[2 + 5],
    *soul_vt[2 + 5], *hyoui_vt[2 + 5], *mag_vt[2 + 112], *mine_vt[2 + 112];
static RecvFn parent_receive;
static Olga2 *olga;                                       // forme vivante
long ext193b_objects;

static const Vec3f centre = { OLGA193_ROOM2_X, 0.0f, 0.0f };

static void nothing(void *o) {}

// ---- aides -----------------------------------------------------------------------------------------------------------
void *ext193b_new(unsigned long size, void *parent, void **vt, const char *name) {
    ObObj *o = (ObObj *)THeap_heap_alloc(obj_heap, size);
    if (o) {
        TObject_ctor(o, parent);
        o->vt = vt;
        o->name = name;
        o->size = (unsigned short)size;
        for (char *c = (char *)(o + 1); c < (char *)o + size; c++)
            *c = 0;
        ext193b_objects++;
    }
    return o;
}
void ext193b_free(void *o, short del) {
    ext193b_objects--;
    TObject_dtor(o, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, o);
}
static unsigned long seed;
static long seeded;
void ext193b_seed(long s) {
    seeded = s >= 0;
    seed = (unsigned long)s * 0x9E37UL + 1;
}
float ext193b_rand(void) {
    if (!seeded)
        return (float)(rand() & 0x7FFF) / 32768.0f;
    seed = seed * 0x41C64E6DUL + 0x3039UL;
    return (float)(seed >> 16 & 0x7FFF) / 32768.0f;
}
static float sgn_rand(void) { return ext193b_rand() - 0.5f; }

static const unsigned long *ptcl_entry(long id) {
    for (long i = 0; i < EXT193B_PTCL_N; i++)
        if (part_kinds[i] == id)
            return ext193b_ptcl_table ? ext193b_ptcl_table + i * EXT193B_PTCL_WORDS
                                      : particle_entries + P_FALLBACK * EXT193B_PTCL_WORDS;
    return particle_entries + (id < 0x200 ? id : P_FALLBACK) * EXT193B_PTCL_WORDS;
}
void *ext193b_particle(const Vec3f *p, long genre, long once) {
    static const long none[3] = { 0, 0, 0 };
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, (Vec3f *)p, none, ptcl_entry(genre), once, 0, 0, 0, 0x40);
    return c;
}
static void once(const Vec3f *p, long genre) { ext193b_particle(p, genre, 1); }
void ext193b_emit_on(void **slot, const Vec3f *p, long genre) {
    if (*slot == 0)
        *slot = ext193b_particle(p, genre, 0);
    else
        TParticleCtrl_set_position(*slot, (Vec3f *)p);
}
void ext193b_emit_off(void **slot) {
    if (*slot) {
        TObject_queue_destruction_safe(*slot);
        *slot = 0;
    }
}
void ext193b_se(long n, const Vec3f *p) {
    if (n >= 0 && n < SE_KEPT)                            // sons omis (RAM son) : rien
        snd_play_se_at_pos(EXT193B_SE + n, (Vec3f *)p, 0, 0);
}
void ext193b_se_hold(long n, void *owner, const Vec3f *p) {
    if (n >= 0 && n < SE_KEPT)
        snd_play_se_for_owner(EXT193B_SE + n, owner, (Vec3f *)p, 0, 0);
}
// GC : la fonction de coup du joueur (vt+0x5C) reçoit {genre 0, quantité} ; DC : receive_attack (slot 25) de même genre
void ext193b_strike(void *src, void *pl, long amount) {
    ObHit h;
    if (pl == 0)
        return;
    h.kind = 0;
    h.power = (float)amount;
    ((RecvFn)VTB(pl, 25))(pl, src, 0, h);
}
static ObEnemy *pl_at(long i) {                           // joueur i visé (GC 800195FC et 802AA850)
    ObEnemy *p = (ObEnemy *)get_player_by_id(i);
    return p && ext193_player_targetable(p) ? p : 0;
}
static float flat(const Vec3f *a, const Vec3f *b) {
    float dx = a->x - b->x, dz = a->z - b->z;
    return njSqrt(dx * dx + dz * dz);
}
static float dist3(const Vec3f *a, const Vec3f *b) {
    float dx = a->x - b->x, dy = a->y - b->y, dz = a->z - b->z;
    return njSqrt(dx * dx + dy * dy + dz * dz);
}
static long yaw_to(const Vec3f *from, const Vec3f *to) { return (long)(atan2f(to->x - from->x, to->z - from->z) * TO_ANGLE); }
static long berserk(void) { return olga && olga->berserk; }
static long move_i(long kind, long k, long dflt) {        // mouvement GC, flottant lu en entier, défaut si <= 0
    long v = (long)ext193b_bp.move[kind]->f[k];
    return v < 1 ? dflt : v;
}
static float bsk_k(void) {
    float k = ext193b_bp.move[MV_SPEED]->f[2];
    return k == 0.0f ? 1.0f : k;
}
static void vibrate(Vec3f *p) { ext193_vibrate(100.0f, p, 0xC0, 0xF); }

void ext193b_bind(Olga2 *o) { olga = o; }

// ---- rochers (GC 80352DBC..80353E44) ----------------------------------------------------------------------------------
struct Rock {
    long state;                     // GC +0xC4 : 0 attente, 1 chute, 2 posé
    long want;                      // GC +0xC8 : 2 garder ; 0 casser (ou rester en attente)
    long kind, fast;                // GC +0xB4, +0xBC
    long want_kind, want_fast;      // GC +0xB8, +0xC0
    long tick;                      // GC +0xE0 : poussée une image sur deux
    float vy;                       // GC +0xCC
    long ax, ay, az, spin;          // GC +0x5C, +0x60, +0x64, +0xD0
    Vec3f home, pos;                // GC +0xD4 (place), +0x38
    void *csn;                      // GC +0xB0
};
#define ROCKS 32
static Rock rocks[ROCKS];

static void rock_rearm(Rock *r) {                         // GC 803533E4 : angles au hasard, 450 au-dessus de sa place
    r->ax = (long)(sgn_rand() * 2048.0f);
    r->ay = (long)(ext193b_rand() * 65535.0f);
    r->az = (long)(sgn_rand() * 2048.0f);
    r->spin = (long)(sgn_rand() * 8192.0f);
    r->pos = r->home;
    r->pos.y = 450.0f;
}
static void rock_csn_drop(Rock *r) {
    if (r->csn)
        TObject_queue_destruction_safe(r->csn);
    r->csn = 0;
}
static void rock_csn(Rock *r) {                           // GC 80353350 : boîte de collision du décor
    SetRec s;
    const RockKind *k = &rock_kinds[r->kind & 1];
    if (r->csn)
        return;
    for (char *c = (char *)&s; c < (char *)(&s + 1); c++)
        *c = 0;
    s.pos = r->home;
    s.scale.x = s.scale.z = k->csn;
    s.scale.y = k->height;
    s.params[0] = 2;
    r->csn = TObjMapCsn_create(&s);
}
void ext193b_rocks_reset(void) {                          // GC 8035357C et 80353E44 : quatre cercles de huit
    static const float radii[4] = { 285.71429f, 228.57143f, 171.42857f, 114.28571f };
    long n = 0;
    for (long ring = 0; ring < 4; ring++) {
        long step = 0x10000 / 8, a = (ring & 1) * (step >> 1);
        for (long i = 0; i < 8; i++, n++, a += step) {
            Rock *r = &rocks[n];
            rock_csn_drop(r);
            for (char *c = (char *)r; c < (char *)(r + 1); c++)
                *c = 0;
            r->home.x = OLGA193_ROOM2_X + radii[ring] * njSin(a);
            r->home.z = radii[ring] * njCos(a);
            rock_rearm(r);
        }
    }
}
void ext193b_rocks_clear(void) {
    for (long i = 0; i < ROCKS; i++) {
        rock_csn_drop(&rocks[i]);
        rocks[i].state = rocks[i].want = 0;
    }
}
long ext193b_rocks_live(void) {
    long n = 0;
    for (long i = 0; i < ROCKS; i++)
        n += rocks[i].state != 0 || rocks[i].csn != 0;
    return n;
}
long ext193b_rocks_wanted(void) {                        // places où un rocher doit tomber ou rester
    long n = 0;
    for (long i = 0; i < ROCKS; i++)
        n += rocks[i].want == 2;
    return n;
}
// GC 803536DC : joueurs repoussés hors du rocher ; à l'atterrissage, rayon + 10 et coup
static void rock_push_players(Rock *r, long landing) {
    float rad = rock_kinds[r->kind & 1].radius + (landing ? 10.0f : 0.0f);
    if (!landing && (++r->tick & 1))
        return;
    for (long i = 0; i < 4; i++) {
        ObEnemy *p = pl_at(i);
        if (p == 0)
            continue;
        float dx = p->pos.x - r->home.x, dz = p->pos.z - r->home.z, d = njSqrt(dx * dx + dz * dz);
        if (d >= rad)
            continue;
        if (d <= 0.00001f)
            dx = 1.0f, dz = 0.0f, d = 1.0f;
        Vec3f q = p->pos;
        q.x = r->home.x + dx / d * rad;
        q.z = r->home.z + dz / d * rad;
        ext193_place_player(p, &q);
        if (landing)
            ext193b_strike(olga, p, ext193_jitter(0.1f, move_i(MV_OLGA, 3, 20)));
    }
}
static void crush(const Vec3f *at, long kind);
static void rock_run(Rock *r) {
    switch (r->state) {
    case 0:                                               // GC 80353A10 : départ demandé
        if (r->want == 0)
            break;
        r->vy = (((float)(long)((r - rocks) & 3) / 3.0f) * 0.5f + (float)(long)(r - rocks) * 0.03125f * 0.5f) * -9.0f;
        r->state = 1;
        r->kind = r->want_kind;
        r->fast = r->want_fast;
        break;
    case 1: {                                             // GC 80353914 : chute
        float g = r->fast ? -0.9375f : -0.75f, cap = r->fast ? -11.25f : -9.0f;
        r->ay += r->spin;
        r->vy += g;
        if (r->vy < cap)
            r->vy = cap;
        r->pos.y += r->vy;
        if (r->pos.y <= 0.0f) {
            r->pos.y = r->vy = 0.0f;
            rock_push_players(r, 1);
            rock_csn(r);
            ext193b_se(SE_LAND, &r->pos);
            once(&r->pos, 0x220);
            once(&r->pos, 0x222);
            vibrate(&r->pos);
            r->state = 2;
        }
        break;
    }
    case 2:                                               // GC 80353888 : posé ; les rapides cassent aussitôt
        rock_push_players(r, 0);
        if (r->fast)
            r->want = 0;
        if (r->want != 2) {
            crush(&r->home, r->kind);
            ext193b_se(SE_CRUSH, &r->pos);
            rock_csn_drop(r);
            rock_rearm(r);
            r->state = 0;
        }
        break;
    }
}
void ext193b_rocks_run(Olga2 *o) {
    if (o->phase >= 0x23)
        return;
    for (long i = 0; i < ROCKS; i++)
        rock_run(&rocks[i]);
}
static void draw_rock(long bml, Vec3f *p, long ax, long ay, long az) {   // GC 80353AA4
    if (rock_bml == 0 || rock_bml->entry[bml].object == 0)
        return;
    njSetTexture(rock_bml->entry[0].texlist);
    njPushMatrixEx();
    njTranslateEx(p);
    njRotateY(0, ay);
    njRotateX(0, ax);
    njRotateZ(0, az);
    njCnkSimpleDrawObject(rock_bml->entry[bml].object);
    njPopMatrixEx();
}
void ext193b_rocks_render(void) {
    for (long i = 0; i < ROCKS; i++) {
        Rock *r = &rocks[i];
        if (r->state)
            draw_rock(rock_kinds[r->kind & 1].bml, &r->pos, r->ax, r->ay, r->az);
    }
}
// GC 802BA780 : (4 - difficulté) + 1 rochers (+ 4 en mode histoire), doublés sur demande, sur des places libres
static void rocks_drop(Olga2 *o, long param);
void ext193b_rocks_fall(Olga2 *o, long param) {           // en ligne : places prises, puis la même graine
    if (!ext193_online()) {
        rocks_drop(o, param);
        return;
    }
    NetBits c;
    long s = rand() & 0xFF;
    net_clear(&c);
    net_put(&c, param != 0, 1);
    net_put(&c, s, 8);
    for (long i = 0; i < ROCKS; i++)
        net_put(&c, rocks[i].want == 2, 1);
    ext193_net_send(NET_ROCKS, 0, &c);
    ext193b_seed(s);
    rocks_drop(o, param);
    ext193b_seed(-1);
}
void ext193b_net_rocks(Olga2 *o, NetBits *c) {
    long param = net_get(c, 1), s = net_get(c, 8);
    for (long i = 0; i < ROCKS; i++)
        if (net_get(c, 1))
            rocks[i].want = 2;
        else if (rocks[i].want == 2)
            rocks[i].want = 0;
    ext193b_seed(s);
    rocks_drop(o, param);
    ext193b_seed(-1);
}
static void rocks_drop(Olga2 *o, long param) {
    long n = (4 - (long)difficulty) + (ext193_story_mode() ? 4 : 1), freeslots = 0, i, at = 0;
    char free_[ROCKS];
    if (param)
        n *= 2;
    if (n <= 0)
        return;
    for (i = 0; i < ROCKS; i++) {
        free_[i] = rocks[i].want != 2;
        freeslots += free_[i];
    }
    if (freeslots == 0)
        return;
    if (n > freeslots)
        n = freeslots;
    long stride = (long)(ext193b_rand() * 31.0f);
    while (n-- > 0) {
        at += stride;
        if (at > ROCKS - 1)
            at = 0;
        while (!free_[at])
            if (++at > ROCKS - 1)
                at = 0;
        free_[at] = 0;
        Rock *r = &rocks[at];                             // GC 803532D0 (reçu par paquet sur GC) : sorte, vitesse
        r->want = 2;
        r->want_kind = ext193b_rand() < 0.5f;
        r->want_fast = ext193b_rand() < 0.25f;
    }
    ext193b_se(SE_ROCKS, &centre);
}
void ext193b_rocks_break_near(const Vec3f *p, float radius) {   // GC 80352F70
    for (long i = 0; i < ROCKS; i++) {
        Rock *r = &rocks[i];
        const RockKind *k = &rock_kinds[r->kind & 1];
        if (r->want == 2 && p->y <= radius + k->height && flat(&r->home, p) <= radius + k->radius)
            r->want = 0;
    }
}
long ext193b_rocks_push(Vec3f *p, float radius) {         // GC 80353054 : hors de chaque place, à rayon + 20
    long moved = 0;
    float rad = radius + 20.0f;
    for (long i = 0; i < ROCKS; i++) {
        float dx = p->x - rocks[i].home.x, dz = p->z - rocks[i].home.z, d = njSqrt(dx * dx + dz * dz);
        if (d >= rad)
            continue;
        if (d <= 0.00001f)
            dx = 1.0f, dz = 0.0f, d = 1.0f;
        p->x = rocks[i].home.x + dx / d * rad;
        p->z = rocks[i].home.z + dz / d * rad;
        moved = 1;
    }
    return moved;
}
// GC 80352E08 et 802B91FC : derrière un rocher posé (vu de la forme, à plus de 100 d'elle), un disque d'abri
long ext193b_rock_sheltered(Olga2 *o, const Vec3f *p) {
    for (long i = 0; i < ROCKS; i++) {
        Rock *r = &rocks[i];
        if (r->state != 2)
            continue;
        float r0 = rock_kinds[r->kind & 1].shelter, dx = r->home.x - o->e.pos.x, dz = r->home.z - o->e.pos.z;
        float d = njSqrt(dx * dx + dz * dz);
        if (d <= 100.0f)
            continue;
        float k = r0 * ((d > 200.0f ? 200.0f : d) - 100.0f) / 100.0f / d;
        Vec3f s = r->home;
        s.x += dx * k;
        s.z += dz * k;
        if (flat(&s, p) <= r0)
            return 1;
    }
    return 0;
}

// ---- éclats (GC 80359854, TBoss6CrushRock, TBoss6CrushPtcl) -------------------------------------------------------------
// GC : 18 objets ; DC : un seul objet porte les 18 morceaux
#define PIECES 18
struct Piece { Vec3f p, v; long a[3], da[3]; long bml, done; };
struct Crush { ObObj o; long left; Piece pc[PIECES]; };
struct CrushPtcl { ObObj o; long t; void *e[2]; };
static ObObj *fx_root(void) { return olga ? &olga->child_root : 0; }
static void crush(const Vec3f *at, long kind) {
    ObObj *root = fx_root();
    if (root == 0)
        return;
    CrushPtcl *c = (CrushPtcl *)ext193b_new(sizeof(CrushPtcl), root, cptcl_vt, cptcl_name);
    if (c) {
        c->e[0] = ext193b_particle(at, 0x203, 0);
        c->e[1] = ext193b_particle(at, 0x204, 0);
    }
    Crush *k = (Crush *)ext193b_new(sizeof(Crush), root, crush_vt, crush_name);
    if (k == 0)
        return;
    float spread = kind == 1 ? 15.0f : 7.5f;
    long first = kind == 1 ? 1 : 5, models = kind == 1 ? 3 : 2;
    for (long i = 0; i < PIECES; i++) {
        Piece *q = &k->pc[i];
        long a = (long)(ext193b_rand() * 65535.0f);
        q->p = *at;
        q->p.x += spread * njSin(a);
        q->p.y += ext193b_rand() * 35.0f;
        q->p.z += spread * njCos(a);
        q->v.x = sgn_rand() * 0.5f;
        q->v.y = sgn_rand() * 0.5f;
        q->v.z = sgn_rand() * 0.5f;
        for (long j = 0; j < 3; j++) {
            q->a[j] = (long)(ext193b_rand() * 65535.0f);
            q->da[j] = (long)(sgn_rand() * 4096.0f);
        }
        q->bml = first + i % models;
    }
    k->left = PIECES;
}
static void crush_run(Crush *k) {
    for (long i = 0; i < PIECES; i++) {
        Piece *q = &k->pc[i];
        if (q->done)
            continue;
        for (long j = 0; j < 3; j++)
            q->a[j] += q->da[j];
        q->v.y -= 0.25f;
        q->p.x += q->v.x;
        q->p.y += q->v.y;
        q->p.z += q->v.z;
        if (q->p.y < 0.0f) {
            q->p.y = 0.0f;
            q->v.x *= 0.25f;
            q->v.y *= -0.25f;
            q->v.z *= 0.25f;
            if (q->v.x * q->v.x + q->v.y * q->v.y + q->v.z * q->v.z < 0.01f) {
                q->done = 1;
                k->left--;
            }
        }
    }
    if (k->left <= 0)
        k->o.flags |= 1;
}
static void crush_render(Crush *k) {
    for (long i = 0; i < PIECES; i++)
        if (!k->pc[i].done)
            draw_rock(k->pc[i].bml, &k->pc[i].p, k->pc[i].a[1], k->pc[i].a[0], k->pc[i].a[2]);
}
static void *crush_dtor(Crush *k, short del) { ext193b_free(k, del); return k; }
static void cptcl_run(CrushPtcl *c) {
    if (++c->t > 5) {
        ext193b_emit_off(&c->e[0]);
        ext193b_emit_off(&c->e[1]);
        c->o.flags |= 1;
    }
}
static void *cptcl_dtor(CrushPtcl *c, short del) {
    ext193b_emit_off(&c->e[0]);
    ext193b_emit_off(&c->e[1]);
    ext193b_free(c, del);
    return c;
}

// ---- vague du sabre (GC 802BB408, TBoss6SwordWave) ----------------------------------------------------------------------
struct Wave {
    ObObj o;
    Vec3f at;
    float max_r, r_in, r_out, acc;  // GC +0x2C, +0x50, +0x54, +0x58
    unsigned long open[8];          // GC +0x30 : 256 secteurs, bit à 1 : la vague passe
    long bsk;
};
static long sector(long a) { return (a >> 8) & 0xFF; }
static long sector_open(Wave *w, long s) { return (w->open[(s & 0xFF) >> 5] >> (s & 0x1F)) & 1; }
static void sector_close(Wave *w, long s) { w->open[(s & 0xFF) >> 5] &= ~(1UL << (s & 0x1F)); }
void ext193b_wave(Olga2 *o, long phase) {
    Wave *w = (Wave *)ext193b_new(sizeof(Wave), &o->child_root, wave_vt, wave_name);
    long full = phase == 0x11 || phase == 0x14 || phase == 0x17, a0, a1;
    if (w == 0)
        return;
    w->at = o->e.pos;
    w->at.y = 0.0f;
    w->bsk = o->berserk;
    if (full) {                                           // coup tournant : le cercle entier, rayon 150
        w->max_r = 150.0f;
        a0 = 0;
        a1 = 0xFFFF;
    } else {                                              // coup de face : un secteur, rayon 840
        w->max_r = 840.0f;
        a0 = o->e.angle_y - ((phase == 0xF || phase == 0x12 || phase == 0x15) ? 0x1500 : 0x7000);
        a1 = a0 + 0x8500;
    }
    long s0 = sector(a0), s1 = sector(a1);
    if (s1 < s0)
        s1 += 0x100;
    for (; s0 <= s1; s0++)
        w->open[(s0 & 0xFF) >> 5] |= 1UL << (s0 & 0x1F);
    ext193b_se(SE_WAVE, &w->at);
}
static void wave_rocks(Wave *w) {                         // GC 80355BC4 : un rocher posé arrête la vague derrière lui
    for (long i = 0; i < ROCKS; i++) {
        Rock *r = &rocks[i];
        if (r->state != 2)
            continue;
        float dx = r->home.x - w->at.x, dz = r->home.z - w->at.z, d = njSqrt(dx * dx + dz * dz);
        if (d < w->r_in || d > w->r_out)
            continue;
        long s = sector((long)(atan2f(dx, dz) * TO_ANGLE));
        if (!sector_open(w, s))
            continue;
        sector_close(w, s);
        r->want = 0;
        if (d <= 0.00001f)
            continue;
        float rad = rock_kinds[r->kind & 1].radius, tx = -dz / d * rad, tz = dx / d * rad;
        long s0 = sector((long)(atan2f(dx + tx, dz + tz) * TO_ANGLE));
        long s1 = sector((long)(atan2f(dx - tx, dz - tz) * TO_ANGLE));
        if (s1 < s0)
            s1 += 0x100;
        for (; s0 <= s1; s0++)
            sector_close(w, s0);
    }
}
static void wave_hit(Wave *w) {                           // GC 80355A30
    long n = move_i(MV_OLGA, 0, 20);
    if (w->bsk)
        n = (long)((float)n * bsk_k());
    for (long i = 0; i < 4; i++) {
        ObEnemy *p = pl_at(i);
        if (p == 0)
            continue;
        float d = flat(&p->pos, &w->at);
        if (d < w->r_in || d > w->r_out || !sector_open(w, sector(yaw_to(&w->at, &p->pos))))
            continue;
        ext193b_strike(olga, p, ext193_jitter(0.1f, n));
    }
}
static void wave_ptcl(Wave *w) {                          // GC 803558E8 : bouffées sur l'anneau, tous les 42 environ
    float c = w->r_out * 6.28f;
    long step = (long)((c > 0.00001f ? 42.159f / c : 1.0f) * 65536.0f);
    if (step < 1)
        step = 0x10000;
    for (long a = 0; a < 0x10000; a += step) {
        if (!sector_open(w, sector(a)))
            continue;
        Vec3f q = w->at;
        q.x += w->r_out * njSin(a);
        q.z += w->r_out * njCos(a);
        if (flat(&q, &centre) > 400.0f)
            continue;
        once(&q, 0x212);
        once(&q, w->bsk ? 0x229 : 0x213);
    }
}
static void wave_run(Wave *w) {
    wave_rocks(w);
    wave_hit(w);
    if (w->acc < 6.6666665f)
        wave_ptcl(w);
    w->acc += 6.6666665f;
    if (w->acc > 29.9f)
        w->acc -= 29.9f;
    w->r_in = w->r_out;
    w->r_out += 6.6666665f;
    if (w->r_out > w->max_r)
        w->o.flags |= 1;
}
static void *wave_dtor(Wave *w, short del) { ext193b_free(w, del); return w; }

// ---- double coup (GC TBoss6DPB, TDPBShower) ------------------------------------------------------------------------------
struct Dpb { ObObj o; Vec3f at; float radius; long t, bsk; };
struct Shower { ObObj o; Vec3f p; long left; void *e; };
static void shower(const Vec3f *at) {
    ObObj *root = fx_root();
    Shower *s = root ? (Shower *)ext193b_new(sizeof(Shower), root, shower_vt, shower_name) : 0;
    if (s == 0)
        return;
    s->p = *at;
    s->p.y += 300.0f;
    s->left = 5;
    s->e = ext193b_particle(&s->p, 0x134, 0);
}
static void shower_run(Shower *s) {
    s->p.y -= 60.0f;
    if (s->e)
        TParticleCtrl_set_position(s->e, &s->p);
    if (--s->left < 0)
        s->o.flags |= 1;
}
static void *shower_dtor(Shower *s, short del) {
    ext193b_emit_off(&s->e);
    ext193b_free(s, del);
    return s;
}
void ext193b_dpb(Olga2 *o, const Vec3f *at, float radius) {
    Dpb *d = (Dpb *)ext193b_new(sizeof(Dpb), &o->child_root, dpb_vt, dpb_name);
    if (d == 0)
        return;
    d->at = *at;
    d->radius = radius;
    d->bsk = o->berserk;
    ext193b_se(SE_DPB_ON, &d->at);
}
static void dpb_run(Dpb *d) {
    if (++d->t <= 5)
        return;
    long n = move_i(MV_OLGA, 2, 20);
    if (d->bsk)
        n = (long)((float)n * bsk_k());
    for (long i = 0; i < 4; i++) {
        ObEnemy *p = pl_at(i);
        if (p == 0 || flat(&p->pos, &d->at) > d->radius)
            continue;
        ext193b_strike(olga, p, ext193_jitter(0.1f, n));
        shower(&p->pos);
    }
    ext193b_se(SE_DPB_HIT, &d->at);
    Vec3f q = d->at;
    q.y = 5.0f;
    once(&q, 0x21C);
    once(&q, 0x21D);
    shower(&d->at);
    d->o.flags |= 1;
}
static void *dpb_dtor(Dpb *d, short del) { ext193b_free(d, del); return d; }

// ---- rochers en chasse (GC 802BA524, TBoss6RockChase) ---------------------------------------------------------------------
struct Chase { ObObj o; Vec3f p; long kind, delay, ax, ay, az, spin; float vy; };
static void chase_one(Olga2 *o, const Vec3f *at) {        // GC 8036CAC8
    Chase *c = (Chase *)ext193b_new(sizeof(Chase), &o->child_root, chase_vt, chase_name);
    if (c == 0)
        return;
    c->p = *at;
    c->p.y = 450.0f;
    c->kind = ext193b_rand() < 0.5f;
    c->delay = (long)(ext193b_rand() * 15.0f);
    c->ax = (long)(sgn_rand() * 2048.0f);
    c->ay = (long)(ext193b_rand() * 65535.0f);
    c->az = (long)(sgn_rand() * 2048.0f);
    c->spin = (long)(sgn_rand() * 8192.0f);
}
void ext193b_rock_chase(Olga2 *o) {
    long n = 0;
    for (long i = 0; i < 4; i++) {
        ObEnemy *p = pl_at(i);
        if (p == 0)
            continue;
        float d = ext193b_rand() * 40.0f + 10.0f;
        long a = (long)(ext193b_rand() * 65535.0f);
        Vec3f q = p->pos;
        q.x += d * njSin(a);
        q.y = 0.0f;
        q.z += d * njCos(a);
        chase_one(o, &q);
        n++;
    }
    for (; n < 10; n++) {
        Vec3f q = centre;
        q.x += (ext193b_rand() * 2.0f - 1.0f) * 283.68796f;
        q.z += (ext193b_rand() * 2.0f - 1.0f) * 283.68796f;
        chase_one(o, &q);
    }
    ext193b_se(SE_ROCKS, &centre);
}
static void chase_run(Chase *c) {
    if (c->delay > 0) {
        c->delay--;
        return;
    }
    c->ay += c->spin;
    c->vy -= 0.9375f;
    if (c->vy < -11.25f)
        c->vy = -11.25f;
    c->p.y += c->vy;
    if (c->p.y > 0.0f)
        return;
    c->p.y = 0.0f;
    float rad = c->kind ? 30.0f : 20.0f;
    long n = move_i(MV_OLGA, 3, 20);
    for (long i = 0; i < 4; i++) {
        ObEnemy *p = pl_at(i);
        if (p && flat(&p->pos, &c->p) <= rad)
            ext193b_strike(olga, p, ext193_jitter(0.1f, n));
    }
    ext193b_se(SE_LAND, &c->p);
    once(&c->p, 0x220);
    once(&c->p, 0x222);
    vibrate(&c->p);
    crush(&c->p, c->kind);
    ext193b_se(SE_CRUSH, &c->p);
    c->o.flags |= 1;
}
static void chase_render(Chase *c) {
    if (c->delay <= 0)
        draw_rock(c->kind ? 0 : 4, &c->p, c->ax, c->ay, c->az);
}
static void *chase_dtor(Chase *c, short del) { ext193b_free(c, del); return c; }

// ---- âme et possession (GC TBoss6EffFlowSoul, TBoss6EffHyoui) ---------------------------------------------------------------
struct Soul { ObObj o; Vec3f p; unsigned short to; short f_pad; long frames, t; void *e; };
struct Hyoui { ObObj o; unsigned short who; short f_pad; long frames, t; void *e; };
void ext193b_soul(Olga2 *o, const Vec3f *from, unsigned short to_player, long frames, long back) {
    Soul *s = (Soul *)ext193b_new(sizeof(Soul), &o->child_root, soul_vt, soul_name);
    if (s == 0)
        return;
    s->p = *from;
    s->to = to_player;
    s->frames = frames;
    s->e = ext193b_particle(&s->p, 0x225, 0);
}
static void soul_run(Soul *s) {
    Vec3f t;
    if (s->to == 0xFFFF) {                                // vers l'âme de la forme (nœud 11)
        if (olga == 0) {
            s->o.flags |= 1;
            return;
        }
        t = olga->nodes[11];
    } else {
        ObEnemy *p = (ObEnemy *)get_player_by_id(s->to);
        if (p == 0 || !ext193_player_here(p)) {
            s->o.flags |= 1;
            return;
        }
        t = p->pos;
        t.y += 10.0f;
    }
    float left = (float)(s->frames - s->t);
    if (left > 0.00001f) {
        s->p.x += (t.x - s->p.x) / left;
        s->p.y += (t.y - s->p.y) / left;
        s->p.z += (t.z - s->p.z) / left;
    } else
        s->p = t;
    if (s->e)
        TParticleCtrl_set_position(s->e, &s->p);
    if (++s->t > s->frames)
        s->o.flags |= 1;
}
static void *soul_dtor(Soul *s, short del) {
    ext193b_emit_off(&s->e);
    ext193b_free(s, del);
    return s;
}
void ext193b_hyoui(Olga2 *o, unsigned short who, long back, long frames) {
    ObEnemy *p = (ObEnemy *)get_player_by_id(who);
    Hyoui *h = (Hyoui *)ext193b_new(sizeof(Hyoui), &o->child_root, hyoui_vt, hyoui_name);
    if (h == 0)
        return;
    h->who = who;
    h->frames = frames;
    if (p)
        h->e = ext193b_particle(&p->pos, back ? 0x227 : 0x226, 0);
}
static void hyoui_run(Hyoui *h) {
    ObEnemy *p = (ObEnemy *)get_player_by_id(h->who);
    if (h->e && p && ext193_player_targetable(p))
        TParticleCtrl_set_position(h->e, &p->pos);
    if (++h->t > h->frames)
        h->o.flags |= 1;
}
static void *hyoui_dtor(Hyoui *h, short del) {
    ext193b_emit_off(&h->e);
    ext193b_free(h, del);
    return h;
}

// ---- mags (GC TBoss6Mag) ---------------------------------------------------------------------------------------------------
// motions (GC 8047713C..) : mode, suivante, motion N du BML commun, vitesse
static const ObMotionDef mag_motions0[5] = { { 1, 0, 54, 0.8f, 0 }, { 1, 0, 49, 0.8f, 0 }, { 2, 3, 3, 0.4f, 0 },
                                             { 1, 0, 50, 0.4f, 0 }, { 2, 0, 12, 0.5f, 0 } };
static const signed char mag_anim[6] = { 0, 0, 0, 1, 2, 4 };          // GC 804EFF04
static const unsigned char mag_hittable[6] = { 1, 0, 1, 1, 0, 0 };    // GC 804EFF08
static const short mag_emit[4] = { 0x22B, 0x22C, 0x219, 0x21E };      // GC 804770F4
enum { MG_SHOULDER, MG_RETURN, MG_CHASE, MG_SHOT, MG_DEAD, MG_REVIVE };
// drapeaux GC 0x807B et 0x803B, décalés d'un rang pour le DC (docs/dc/332)
static ObSphere mag_sphere = { { 0.0f, 0.0f, 0.0f }, 30.0f, 0.0f, 0, 0x100F3, { 0.0f, 0.0f, 0.0f }, 0.0f };
static ObSphere mine_sphere = { { 0.0f, 0.0f, 0.0f }, 15.0f, 0.0f, 0, 0x10073, { 0.0f, 0.0f, 0.0f }, 0.0f };

static long rec_for(Olga2 *o, long *rec, long d_index, long d_id) {   // entrée de set décalée comme la forme
    short *s = (short *)rec;
    for (long i = 0; i < 0x40 / 4; i++)
        rec[i] = ext193b_rec[i];
    s[0] = (short)(s[0] + d_index);
    s[1] = 0;
    s[3] = (short)(s[3] + d_id);
    return 1;
}
static void mag_set_phase(ObMag *m, long p) {             // GC 8032F5C4
    m->phase = p;
    m->timer = 0;
    long a = mag_anim[p];
    if (a != m->e.motion_index) {
        m->e.motion_index = (short)a;
        m->e.motion_speed = m->motions[a].speed;
    }
    switch (p) {
    case MG_SHOT: m->timer = 37; break;
    case MG_REVIVE: ext193b_se(SE_MAG_REVIVE, &m->e.pos); break;
    }
}
ObMag *ext193b_mag_create(Olga2 *o, long side) {         // GC 8032FB30 (créé par 802BDC98)
    long rec[0x40 / 4];
    BinModel *bm = ext193_bml();
    if (bm == 0)
        return 0;
    ObMag *m = (ObMag *)THeap_heap_alloc(obj_heap, sizeof(ObMag));
    if (m == 0)
        return 0;
    TObjEneDD_ST_ctor(m, tl_04);
    for (char *c = (char *)&m->olga; c < (char *)(m + 1); c++)
        *c = 0;
    ext193b_objects++;
    m->e.o.vt = mag_vt;
    m->e.o.name = mag_name;
    m->e.o.size = sizeof(ObMag);
    rec_for(o, rec, -1 - side, -1 - side);                // GC : identifiants de la forme - 1 et - 2
    TObjEnemy_call_init_from_enemy_entry(m, rec);
    enemy_reset_map_state_entry(m);
    m->olga = o;
    m->side = side;
    m->e.pos = o->nodes[14 + side];
    m->e.pos.y += 35.0f;
    m->e.angle_y = o->e.angle_y;
    TObjEnemy_init_position(m);
    m->e.model = bm->entry[M_MAG].object;
    m->e.texlist = bm->entry[M_MAG].texlist;
    m->e.scale.x = m->e.scale.y = m->e.scale.z = 1.0f;
    TObjEnemy_setup_collision_spheres(m, &mag_sphere, 1);
    TObjEnemy_init_battle_params(m, ext193b_bp.stats[BP_MAG], ext193b_bp.attack[BP_MAG], ext193b_bp.resist[BP_MAG]);
    for (long i = 0; i < 5; i++)
        m->motions[i] = mag_motions0[i];
    m->e.motion_ctrl = 0;
    m->e.motion_table = m->motions;
    m->e.motion_list = bm->motion;
    m->e.motion_index = 0;
    TObjMotion_set_motion(m, 0);
    m->dead_wait = move_i(MV_MAG, 0, 150);
    m->speed_k = ext193b_bp.move[MV_MAG]->f[1] > 0.0f ? ext193b_bp.move[MV_MAG]->f[1] : 2.0f;
    m->target = 0xFFFF;
    m->hp_prev = m->e.current_hp;
    m->attached = 1;
    mag_set_phase(m, MG_SHOULDER);
    return m;
}
void ext193b_mag_attach(Olga2 *o, long on) {
    for (long i = 0; i < 2; i++)
        if (o->mag[i])
            o->mag[i]->attached = on;
}
long ext193b_mag_alive(ObMag *m) { return m && (m->phase < MG_DEAD || m->phase > MG_REVIVE); }
void ext193b_mag_kill_all(Olga2 *o) {
    for (long i = 0; i < 2; i++)
        if (o->mag[i]) {
            o->mag[i]->olga = 0;
            o->mag[i]->e.o.flags |= 1;
            o->mag[i] = 0;
        }
}
static void shoulder(ObMag *m, Vec3f *out) {              // GC 802BCB0C : épaule, 35 plus haut
    *out = m->olga->nodes[14 + m->side];
    out->y += 35.0f;
}
static void step_dir(ObMag *m, float k) {                 // GC 8032E2B4 : pas selon le cap et la pente
    float c = njCos(m->e.angle_x);
    m->e.pos.x += njSin(m->e.angle_y) * c * k;
    m->e.pos.y += njSin(m->e.angle_x) * k;
    m->e.pos.z += njCos(m->e.angle_y) * c * k;
}
static void aim(ObMag *m, const Vec3f *t, long rate) {    // GC 8032E340 et 8032DE40
    float dx = t->x - m->e.pos.x, dy = t->y - m->e.pos.y, dz = t->z - m->e.pos.z;
    long yaw = (long)(atan2f(dx, dz) * TO_ANGLE), pitch = (long)(atan2f(dy, njSqrt(dx * dx + dz * dz)) * TO_ANGLE);
    m->e.angle_y = angle_approach(m->e.angle_y, yaw, rate);
    m->e.angle_x = angle_approach(m->e.angle_x, pitch, 0x1B4);
}
static void keep_away(ObMag *m, const Vec3f *p, float r, long flat_only) {
    float dx = m->e.pos.x - p->x, dy = flat_only ? 0.0f : m->e.pos.y - p->y, dz = m->e.pos.z - p->z;
    float d = njSqrt(dx * dx + dy * dy + dz * dz);
    if (d >= r)
        return;
    if (d <= 0.00001f)
        dx = 1.0f, dy = dz = 0.0f, d = 1.0f;
    m->e.pos.x = p->x + dx / d * r;
    if (!flat_only)
        m->e.pos.y = p->y + dy / d * r;
    m->e.pos.z = p->z + dz / d * r;
}
static void mag_spacing(ObMag *m, long feet) {            // GC 8032E0EC, 8032DFC0, 8032DEF0
    Olga2 *o = m->olga;
    keep_away(m, &o->nodes[0], 50.0f, 0);
    if (feet)
        for (long k = 0; k < 2; k++) {
            Vec3f *f = &o->nodes[k ? 3 : 8];
            float dy = m->e.pos.y - f->y;
            if (dy >= 0.0f && dy <= 50.0f)
                keep_away(m, f, 50.0f, 1);
        }
    ObMag *other = o->mag[m->side ^ 1];
    if (other)
        keep_away(m, &other->e.pos, 40.0f, 0);
}
static void mag_return(ObMag *m) {                        // GC 8032EC30 : vers l'épaule
    Vec3f t;
    shoulder(m, &t);
    float d = dist3(&t, &m->e.pos);
    if (d > 30.0f) {
        aim(m, &t, 0x5B0);
        step_dir(m, 4.4444447f);
    } else {
        float k = d * 0.25f > 4.4444447f ? 4.4444447f / d : 0.25f;
        m->e.pos.x += (t.x - m->e.pos.x) * k;
        m->e.pos.y += (t.y - m->e.pos.y) * k;
        m->e.pos.z += (t.z - m->e.pos.z) * k;
        m->e.angle_y = angle_approach(m->e.angle_y, m->olga->e.angle_y, 0x5B0);
        m->e.angle_x = angle_approach(m->e.angle_x, 0, 0x5B0);
    }
}
static void mag_chase(ObMag *m) {                         // GC 8032EA9C et 8032EA08 : vers le joueur, à 30 de haut
    Olga2 *o = m->olga;
    ObEnemy *p = m->target == 0xFFFF ? 0 : (ObEnemy *)get_player_by_id(m->target);
    long dpb = o->phase == 0xE;
    Vec3f t;
    if (p)
        t = p->pos;
    else {                                                // sans cible : autour de la forme, de son côté
        long a = o->e.angle_y + (m->side ? -12288 : 12288);
        t = o->e.pos;
        t.x += 50.0f * njSin(a);
        t.z += 50.0f * njCos(a);
    }
    t.y = 30.0f;
    aim(m, &t, dpb ? 0x6D0 : 0x1B4);
    step_dir(m, dpb ? 1.3333334f * m->speed_k : 1.3333334f);
}
static long mag_shot_ok(ObMag *m) {                       // GC 8032E580 et 8032E440
    ObEnemy *p;
    if (m->phase != MG_CHASE || m->target == 0xFFFF || m->e.pos.y > 75.0f)
        return 0;
    p = (ObEnemy *)get_player_by_id(m->target);
    if (p == 0 || !ext193_player_targetable(p))
        return 0;
    if (m->charge <= 0.0f) {
        long d = angle_diff_s16(m->e.angle_y, yaw_to(&m->e.pos, &p->pos));
        if (d > 0x2000 || d < -0x2000)
            return 0;
    }
    Vec3f ahead = m->e.pos;
    ahead.x += njSin(m->e.angle_y) * 90.0f;
    ahead.z += njCos(m->e.angle_y) * 90.0f;
    return flat(&ahead, &p->pos) <= 100.0f;
}
static void mag_fire(ObMag *m) {                          // GC 8032E824 : trois mines devant, à 80..120
    static const long spread[3] = { -0x2000, 0, 0x2000 };
    for (long i = 0; i < 3; i++) {
        long a = m->e.angle_y + spread[i] - (long)((ext193b_rand() - 0.5f) * 4096.0f);
        float d = ext193b_rand() * 40.0f + 80.0f;
        Vec3f t = m->e.pos;
        t.x += d * njSin(a);
        t.y = 0.0f;
        t.z += d * njCos(a);
        ext193b_rocks_push(&t, 10.0f);
        ext193b_mine_create(m, &t);
    }
}
static void mag_shoot(ObMag *m) {                         // en ligne : place, cap, graine et identifiants de celui qui mène
    if (ext193_online()) {
        NetBits c;
        long s = rand() & 0xFF;
        net_clear(&c);
        net_put(&c, m->side, 1);
        net_put(&c, s, 8);
        net_put(&c, ext193_child_at(m->olga->plot, 0), 10);
        m->e.angle_y &= 0xFF00;
        net_put(&c, m->e.angle_y >> 8, 8);
        net_put(&c, net_clamp(m->e.pos.x - OLGA193_ROOM2_X, 511), 10);
        net_put(&c, net_clamp(m->e.pos.y, 511), 10);
        net_put(&c, net_clamp(m->e.pos.z, 511), 10);
        ext193_net_send(NET_MINES, 0, &c);
        ext193b_seed(s);
    }
    mag_fire(m);
    ext193b_seed(-1);
    mag_set_phase(m, MG_SHOT);
}
void ext193b_net_mines(Olga2 *o, NetBits *c) {
    ObMag *m = o->mag[net_get(c, 1)];
    long s = net_get(c, 8);
    ext193_child_at(o->plot, net_get(c, 10));
    if (m == 0)
        return;
    m->e.angle_y = net_get(c, 8) << 8;
    m->e.pos.x = OLGA193_ROOM2_X + (float)net_signed(c, 10);
    m->e.pos.y = (float)net_signed(c, 10);
    m->e.pos.z = (float)net_signed(c, 10);
    ext193b_seed(s);
    mag_fire(m);
    ext193b_seed(-1);
    if (ext193b_mag_alive(m)) {
        m->charge = m->charge2 = 0.0f;
        mag_set_phase(m, MG_SHOT);
    }
}
static void mag_charge(ObMag *m) {                        // GC 8032E5BC
    if (!mag_shot_ok(m)) {
        m->charge -= 0.06666667f;
        if (m->charge < 0.0f)
            m->charge = 0.0f;
        m->charge2 = 0.0f;
        return;
    }
    if (m->charge < 1.0f) {
        m->charge += 0.06666667f;
        if (m->charge > 1.0f)
            m->charge = 1.0f;
        return;
    }
    m->charge2 += 0.033333335f;
    if (m->charge2 < 1.0f)
        return;
    if (!ext193_leads()) {                                // le tir vient de celui qui mène
        m->charge2 = 1.0f;
        return;
    }
    m->charge = m->charge2 = 0.0f;
    if (!berserk())
        mag_shoot(m);
}
static void mag_phase(ObMag *m) {
    switch (m->phase) {
    case MG_SHOULDER: {                                   // GC 803365A8
        Vec3f t;
        shoulder(m, &t);
        m->e.pos = t;
        m->e.angle_y = m->olga->e.angle_y;
        if (++m->timer > 3)
            mag_set_phase(m, MG_RETURN);
        break;
    }
    case MG_RETURN:                                       // GC 80336550
        mag_return(m);
        mag_spacing(m, 0);
        if (!m->attached)
            mag_set_phase(m, MG_CHASE);
        break;
    case MG_CHASE:                                        // GC 803364E8
        mag_chase(m);
        mag_spacing(m, 1);
        if (m->attached)
            mag_set_phase(m, MG_RETURN);
        break;
    case MG_SHOT:                                         // GC 80336428
        if (--m->timer < 0)
            mag_set_phase(m, m->attached ? MG_RETURN : MG_CHASE);
        break;
    case MG_DEAD:                                         // GC 80336398 : gris, puis réveil
        m->grey += 0.033333335f;
        if (m->grey > 1.0f)
            m->grey = 1.0f;
        if (++m->timer >= m->dead_wait)
            mag_set_phase(m, MG_REVIVE);
        break;
    case MG_REVIVE:                                       // GC 803362B0
        m->grey -= 0.033333335f;
        if (m->grey < 0.0f)
            m->grey = 0.0f;
        if (++m->timer > 0x59) {
            m->e.entity_flags &= ~0xA00UL;
            m->e.current_hp = m->e.max_hp;
            m->hp_prev = m->e.current_hp;
            mag_set_phase(m, m->attached ? MG_RETURN : MG_CHASE);
        }
        break;
    }
}
static void mag_emitters(ObMag *m) {                      // GC 8032DCE8
    long p = m->olga->phase, on[4];
    on[0] = m->phase == MG_DEAD;
    on[1] = (p == 0xE || (p >= 0x18 && p <= 0x1A)) && ext193b_mag_alive(m);
    on[2] = (p == 5 || (p >= 9 && p <= 0xB)) && ext193b_mag_alive(m);
    on[3] = m->charge > 0.0f;
    for (long k = 0; k < 4; k++)
        if (on[k])
            ext193b_emit_on(&m->emitter[k], &m->e.pos, mag_emit[k]);
        else
            ext193b_emit_off(&m->emitter[k]);
    if (m->olga->elem_loud && m->olga->elem_timer >= 0 && (m->counter & 31) == 0)
        once(&m->e.pos, 0x224);
}
static void mag_kill(ObMag *m) {                          // GC vt61 : mort hors des phases 3 à 5
    if (m->phase >= MG_SHOT && m->phase <= MG_REVIVE)
        return;
    ext193b_se(SE_MAG_DEAD, &m->e.pos);
    m->charge = m->charge2 = 0.0f;
    mag_set_phase(m, MG_DEAD);
}
static void mag_run(ObMag *m) {                           // GC 8032F948
    if (is_edit_mode())
        return;
    if (m->olga == 0 || olga != m->olga || m->olga->phase >= 0x23) {
        m->e.o.flags |= 1;
        return;
    }
    ((ObFn)VTB(m, 50))(m);
    ((ObFn)VTB(m, 51))(m);
    if (((ObFnL)VTB(m, 41))(m))
        TObjEnemy_clear_damage_state(m);
    if (m->e.current_hp < 1 && ext193b_mag_alive(m))
        mag_kill(m);
    mag_phase(m);
    mag_charge(m);
    TObjMotion_advance_motion(m);
    m->e.center = m->e.pos;
    entity_spheres_place_from_offsets(m, &m->e.pos);
    if (mag_hittable[m->phase]) {
        entity_collide_with_players_and_enemies(m);
        LockOn_offer_object_as_target_wrap(m);
    }
    ext193b_rocks_break_near(&m->e.pos, 10.0f);
    radar_add_marker_scaled(&m->e.pos, mag_hittable[m->phase] ? (long)0xFFFFA24C : (long)0xFF7F5126, 1, 1, 2.0f);
    m->tint -= 0.06666667f;
    if (m->tint < 0.0f)
        m->tint = 0.0f;
    if (m->hp_prev > m->e.current_hp)                     // GC 8032F1F8 : les PV perdus comptent pour la forme
        ext193b_add_damage(m->olga, m->hp_prev - m->e.current_hp);
    m->hp_prev = m->e.current_hp;
    mag_emitters(m);
    ext193b_se_hold(SE_MAG_LOOP, m, &m->e.pos);
    if (m->charge > 0.0f)
        ext193b_se_hold(SE_MAG_CHARGE, m, &m->e.pos);
    m->counter++;
}
static void mag_render(ObMag *m) {                        // GC 8032F25C (teinte rouge ou grise : pas sur le DC)
    if (is_edit_mode() || m->e.model == 0)
        return;
    njSetTexture(m->e.texlist);
    njPushMatrixEx();
    njTranslateEx(&m->e.pos);
    njRotateY(0, m->e.angle_y);
    njRotateX(0, -m->e.angle_x);
    enemy_draw_select_render_state();
    entity_draw_simple_motion(m);
    njPopMatrixEx();
}
static float mag_receive(ObMag *m, void *src, void *sphere, ObHit h) {   // GC vt21 : seulement quand il est à portée
    if (!mag_hittable[m->phase] && h.kind != 0x14)
        return 0.0f;
    return parent_receive(m, src, sphere, h);
}
static void mag_on_hit(ObMag *m) {                        // GC vt60
    m->e.entity_flags &= ~0x200UL;
    m->tint = 1.0f;
    m->charge2 = 0.0f;
    ext193b_se(SE_MAG_HIT, &m->e.pos);
}
static void mag_on_death(ObMag *m) { mag_kill(m); }
static void *mag_dtor(ObMag *m, short del) {
    if (m) {
        m->e.o.vt = mag_vt;
        for (long k = 0; k < 4; k++)
            ext193b_emit_off(&m->emitter[k]);
        if (m->olga)
            for (long i = 0; i < 2; i++)
                if (m->olga->mag[i] == m)
                    m->olga->mag[i] = 0;
        entity_free_collision_spheres(m);
        ext193b_objects--;
        TObjEneDD_ST_dtor(m, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, m);
    }
    return m;
}
static const char *mag_get_name(ObMag *m) { return "Mag"; }

// ---- mines (GC TBoss6MagMine) ------------------------------------------------------------------------------------------------
enum { MN_FLY, MN_RISE, MN_ARMED, MN_BOOM, MN_KILLED };
void ext193b_mine_create(ObMag *mag, const Vec3f *at) {    // GC 8036861C
    unsigned short id;
    short index;
    long rec[0x40 / 4];
    Olga2 *o = mag->olga;
    BinModel *bm = ext193_bml();
    if (o == 0 || bm == 0 || !ext193_child_ids(o->plot, &id, &index))
        return;
    ObMine *m = (ObMine *)THeap_heap_alloc(obj_heap, sizeof(ObMine));
    if (m == 0)
        return;
    TObjEneDD_ST_ctor(m, tl_04);
    for (char *c = (char *)&m->phase; c < (char *)(m + 1); c++)
        *c = 0;
    ext193b_objects++;
    m->e.o.vt = mine_vt;
    m->e.o.name = mine_name;
    m->e.o.size = sizeof(ObMine);
    rec_for(o, rec, index - o->e.set_index, (short)(id - o->e.entity_id));
    TObjEnemy_call_init_from_enemy_entry(m, rec);
    enemy_reset_map_state_entry(m);
    m->e.pos = mag->e.pos;
    TObjEnemy_init_position(m);
    m->e.model = bm->entry[M_MINE].object;
    m->e.texlist = bm->entry[M_MINE].texlist;
    m->e.scale.x = m->e.scale.y = m->e.scale.z = 1.0f;
    TObjEnemy_setup_collision_spheres(m, &mine_sphere, 1);
    TObjEnemy_init_battle_params(m, ext193b_bp.stats[BP_MINE], ext193b_bp.attack[BP_MINE], ext193b_bp.resist[BP_MINE]);
    entity_set_attribute_dark(m);                      // GC TBoss6MagMine_ctor : 800195A0(8) (phase 498)
    m->at = *at;
    m->roll = (long)((m->e.entity_id + (long)((m->e.pos.x + m->e.pos.z) * 10.0f)) & 0xFFFF) % 100;
    float dx = at->x - m->e.pos.x, dz = at->z - m->e.pos.z, d = njSqrt(dx * dx + dz * dz);
    if (d <= 0.00001f)
        dx = 1.0f, dz = 0.0f, d = 1.0f;
    m->vel.x = dx / d * 4.166667f;
    m->vel.z = dz / d * 4.166667f;
    m->emitter = ext193b_particle(&m->e.pos, 0x146, 0);
}
static void mine_hurt(ObMine *m, ObEnemy *p) {            // GC 80367EAC : statut selon l'élément faible de la forme
    long kind = 0, chance = move_i(MV_MINE, 2, 0);
    if (chance > 100)
        chance = 0;
    if (m->roll < chance && olga)
        kind = olga->resist_kind;
    switch (kind) {
    case 4: ((PlFn)VTB(p, 56))(p, 0); break;           // confusion
    case 3: ((PlFn)VTB(p, 58))(p, 0); break;           // choc
    case 2: ((PlFn)VTB(p, 57))(p, 0); break;           // gel
    default: ext193b_strike(m, p, ext193_jitter(0.1f, move_i(MV_MINE, 1, 20))); break;
    }
}
static void mine_boom(ObMine *m) {                        // GC 803681D8 et 80368008
    for (long i = 0; i < 4; i++) {
        ObEnemy *p = pl_at(i);
        if (p && flat(&p->pos, &m->e.pos) <= 22.5f)
            mine_hurt(m, p);
    }
    ext193b_se(SE_MINE, &m->e.pos);
    once(&m->e.pos, 0xFB);
    once(&m->e.pos, 0xFC);
    vibrate(&m->e.pos);
    m->e.o.flags |= 1;
}
static long mine_near(ObMine *m) {                        // GC 803680D8
    for (long i = 0; i < 4; i++) {
        ObEnemy *p = pl_at(i);
        if (p && flat(&p->pos, &m->at) <= 22.5f)
            return 1;
    }
    return 0;
}
static void mine_run(ObMine *m) {                         // GC 80368394
    if (is_edit_mode())
        return;
    if (olga == 0 || olga->phase >= 0x23)
        m->phase = MN_KILLED;
    ((ObFn)VTB(m, 50))(m);
    ((ObFn)VTB(m, 51))(m);
    if (((ObFnL)VTB(m, 41))(m))
        TObjEnemy_clear_damage_state(m);
    if (m->e.current_hp < 1 && m->phase < MN_BOOM)
        m->phase = MN_KILLED;
    switch (m->phase) {
    case MN_FLY:                                          // GC 80368314
        m->vel.y -= 0.25f;
        if (m->vel.y < -20.0f)
            m->vel.y = -20.0f;
        m->e.pos.x += m->vel.x;
        m->e.pos.y += m->vel.y;
        m->e.pos.z += m->vel.z;
        if (m->e.pos.y < -20.0f) {
            m->e.pos.x = m->at.x;
            m->e.pos.z = m->at.z;
            m->phase = MN_RISE;
        }
        break;
    case MN_RISE:
        m->e.pos.y += 2.5f;
        if (m->e.pos.y >= 10.0f) {
            m->e.pos.y = 10.0f;
            m->phase = MN_ARMED;
        }
        break;
    case MN_ARMED:                                        // GC 80368240
        if (mine_near(m))
            m->timer = 150;
        m->frame += 0.33333334f;
        if (m->frame >= 10.0f)
            m->frame -= 10.0f;
        if (++m->timer > 0x95)
            m->phase = MN_BOOM;
        break;
    case MN_BOOM:
        mine_boom(m);
        return;
    default:                                              // GC TBoss6MagMine vt4 : détruite
        once(&m->e.pos, 0xFC);
        m->e.o.flags |= 1;
        return;
    }
    m->e.center = m->e.pos;
    entity_spheres_place_from_offsets(m, &m->e.pos);
    if (m->phase == MN_ARMED) {
        entity_collide_with_players_and_enemies(m);
        LockOn_offer_object_as_target_wrap(m);
    }
    if (m->phase != MN_FLY)
        radar_add_marker_scaled(&m->e.pos, m->phase == MN_ARMED ? (long)0xFFFFA24C : (long)0xFF7F5126, 1, 1, 1.0f);
    m->spin += m->phase == MN_FLY ? 0x1111 : 0x888;
    if (m->emitter)
        TParticleCtrl_set_position(m->emitter, &m->e.pos);
}
static void mine_render(ObMine *m) {
    BinModel *bm = ext193_bml();
    if (is_edit_mode() || bm == 0 || m->e.model == 0)
        return;
    njSetTexture(m->e.texlist);
    njPushMatrixEx();
    njTranslateEx(&m->e.pos);
    njRotateY(0, m->spin);
    enemy_draw_select_render_state();
    draw_object_motion_simple(m->e.model, bm->motion[N_MINE].motion, m->frame);
    njPopMatrixEx();
}
static void mine_on_hit(ObMine *m) { m->e.entity_flags &= ~0x200UL; }
static void mine_on_death(ObMine *m) {
    if (m->phase < MN_BOOM)
        m->phase = MN_KILLED;
}
static void *mine_dtor(ObMine *m, short del) {
    if (m) {
        m->e.o.vt = mine_vt;
        ext193b_emit_off(&m->emitter);
        entity_free_collision_spheres(m);
        ext193b_objects--;
        TObjEneDD_ST_dtor(m, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, m);
    }
    return m;
}
static const char *mine_get_name(ObMine *m) { return "Mine"; }

// ---- chargement -------------------------------------------------------------------------------------------------------------
static void table(void **vt, void *dtor, void *run, void *render) {
    for (long i = 0; i < 2 + 5; i++)
        vt[i] = TObject_vtable[i];
    vt[2] = dtor;
    vt[3] = run;
    vt[4] = render ? render : (void *)nothing;
}
static void enemy_table(void **vt, void *dtor, void *run, void *render, void *name, void *hit, void *death) {
    long i;
    for (i = 0; i < 2 + 110; i++)
        vt[i] = TObjEneDD_ST_vtable[i];
    vt[2 + 0] = dtor;
    vt[2 + 1] = run;
    vt[2 + 2] = render;
    vt[2 + 3] = (void *)nothing;
    vt[2 + 13] = name;
    for (i = 53; i < 60; i++)
        vt[2 + i] = (void *)nothing;
    vt[2 + 69] = (void *)nothing;
    vt[2 + 70] = hit;
    vt[2 + 71] = death;
    vt[2 + 93] = (void *)nothing;
    vt[2 + 94] = (void *)nothing;
    vt[2 + 110] = (void *)nothing;
    vt[2 + 111] = (void *)nothing;
}
void ext193b_fx_load(void) {
    table(wave_vt, (void *)wave_dtor, (void *)wave_run, 0);
    table(dpb_vt, (void *)dpb_dtor, (void *)dpb_run, 0);
    table(shower_vt, (void *)shower_dtor, (void *)shower_run, 0);
    table(chase_vt, (void *)chase_dtor, (void *)chase_run, (void *)chase_render);
    table(crush_vt, (void *)crush_dtor, (void *)crush_run, (void *)crush_render);
    table(cptcl_vt, (void *)cptcl_dtor, (void *)cptcl_run, 0);
    table(soul_vt, (void *)soul_dtor, (void *)soul_run, 0);
    table(hyoui_vt, (void *)hyoui_dtor, (void *)hyoui_run, 0);
    enemy_table(mag_vt, (void *)mag_dtor, (void *)mag_run, (void *)mag_render, (void *)mag_get_name, (void *)mag_on_hit,
                (void *)mag_on_death);
    parent_receive = (RecvFn)TObjEneDD_ST_vtable[2 + 25];
    mag_vt[2 + 25] = (void *)mag_receive;
    enemy_table(mine_vt, (void *)mine_dtor, (void *)mine_run, (void *)mine_render, (void *)mine_get_name,
                (void *)mine_on_hit, (void *)mine_on_death);
    if (rock_bml == 0) {                                  // GC : boss06_rock_dat.bml et sa GVM
        BinModel *m = (BinModel *)syMalloc_wrap(0x440);
        if (m) {
            m->entry = 0;
            m->motion = 0;
            TBinModel_load_bml(m, 1, &rock_bml_desc, 0, 0, 0);
            if (m->entry == 0)
                TBinModel_release(m, 1);              // fichier absent : rochers invisibles, toujours solides
            else
                rock_bml = m;
        }
    }
    for (long i = 0; i < ROCKS; i++)
        rocks[i].csn = 0;
}
void ext193b_fx_release(void) {
    if (rock_bml)
        TBinModel_release(rock_bml, 1);
    rock_bml = 0;
}

}
