// Phase 193 (docs/dc/313-olga-flow.md) : aides communes aux lots d'Olga Flow (olga193.h). Réécrites d'après le
// comportement des fonctions GC 802AA338..802ABEB8 du contrôleur TBoss6PlotFalz. Aucun code GC recopié.
// @flags -O4
#include "include/olga193.h"
#include "include/plot193.h"

extern "C" {

extern unsigned long difficulty;                          // 8C480EC0
extern unsigned long local_slot;                          // 8C428D48
// @sym 8C480EC0 difficulty
// @sym 8C428D48 local_slot
long ext193_online(void);                                 // plot193.cpp

OlgaEnemy *get_player_by_id(long id);                                 // 8C021EF8
// @sym 8C021EF8 get_player_by_id
long TObjPlayer_is_in_current_area(void *p);                          // 8C02C148
// @sym 8C02C148 TObjPlayer_is_in_current_area
long entity_is_active_target(void *p);                                // 8C05B5B4
// @sym 8C05B5B4 entity_is_active_target
void player_send_change_hp(long a, short id, short hp);               // 8C02A5A8
// @sym 8C02A5A8 player_send_change_hp
void vibration_start_custom(long power, long freq, long inc);         // 8C191BBC
// @sym 8C191BBC vibration_start_custom
void entity_update_collision_spheres(void *e);                        // 8C053FCC
// @sym 8C053FCC entity_update_collision_spheres
void camera_quake(long k);                                            // 8C0A2234
// @sym 8C0A2234 camera_quake
void *strip_uv_table_build(void *t, void *node, long tex);            // 8C0CD8EC
// @sym 8C0CD8EC strip_uv_table_build
void strip_uv_table_destroy(void *t, long del);                       // 8C0CD960
// @sym 8C0CD960 strip_uv_table_destroy
void strip_uv_scroll_from_base(void *t, long du, long dv);            // 8C0CD9A0
// @sym 8C0CD9A0 strip_uv_scroll_from_base
void *object_tree_get_node(void *tree, long i);                       // 8C03F2CC
// @sym 8C03F2CC object_tree_get_node
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void syFree_wrap(void *p);                                            // 8C011EC0
// @sym 8C011EC0 syFree_wrap
long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos

#define PLAYERS 4

// ---- état ------------------------------------------------------------------------------------------------------------
void *ext193_plot(void) { return ext193_plot_obj; }
long ext193_state(void) { return ext193_plot_obj ? ext193_plot_obj->state : -1; }
BinModel *ext193_bml(void) { return ext193_model; }
long ext193_form1_alive(void) { return ext193_form1 && !ext193a_finished(ext193_form1); }
long ext193_form2_alive(void) { return ext193_form2 && !ext193b_finished(ext193_form2); }
long ext193_story_mode(void) { return 0; }   // fin de l'épisode non portée (docs/dc/313, écarts)
long ext193_normal(void) { return difficulty == 0; }

// Identifiants des enfants : rangs 1 à 0x1FC après le contrôleur (la table de création en réserve 0x200).
long ext193_child_ids_left(void *plot) {
    long n = plot ? ((OlgaPlot *)plot)->child_next : 0;
    return n > 0 && n < 0x1FE ? 0x1FD - n : 0;
}
long ext193_child_ids(void *plot, unsigned short *id, short *index) {
    OlgaPlot *p = (OlgaPlot *)plot;
    if (ext193_child_ids_left(plot) <= 0)
        return 0;
    *index = (short)(p->e.set_index + p->child_next);
    *id = (unsigned short)(p->e.entity_id + p->child_next);
    p->child_next++;
    return 1;
}

void ext193_quake_on(void *plot) {
    OlgaPlot *p = (OlgaPlot *)plot;
    if (p) {
        p->quake_wait = 0;
        p->quake_level = 2;
    }
}
void ext193_quake_off(void *plot) {
    OlgaPlot *p = (OlgaPlot *)plot;
    if (p) {
        p->quake_wait = 0;
        p->quake_level = 0;
    }
}
void ext193_tube_start(void *plot) {
    OlgaPlot *p = (OlgaPlot *)plot;
    if (p && p->tube) {
        p->tube->mode = 1;
        snd_play_se_at_pos(EXT193_SE + SE_TUBE_START, 0, 0, 0);
    }
}
void ext193_tube_stop(void *plot) {
    OlgaPlot *p = (OlgaPlot *)plot;
    if (p && p->tube) {
        p->tube->count = 0;
        p->tube->mode = 2;
    }
}

// ---- joueurs ---------------------------------------------------------------------------------------------------------
long ext193_player_here(void *player) { return player && TObjPlayer_is_in_current_area(player); }
long ext193_player_targetable(void *player) { return ext193_player_here(player) && entity_is_active_target(player); }

long ext193_hit_player(unsigned short id, long amount) {
    OlgaEnemy *p;
    if (id == 0xFFFF || (p = get_player_by_id(id)) == 0 || !ext193_player_targetable(p))
        return 0;
    if (amount > p->current_hp)
        amount = p->current_hp;
    player_send_change_hp(0xFFFF, (short)p->entity_id, (short)(p->current_hp - amount));
    return amount;
}

static unsigned short sorted[PLAYERS];
long ext193_sort_players(void) {
    long hp[PLAYERS], n = 0, i, j;
    for (i = 0; i < PLAYERS; i++) {
        sorted[i] = 0xFFFF;
        hp[i] = -1;
    }
    for (i = 0; i < PLAYERS; i++) {
        OlgaEnemy *p = get_player_by_id(i);
        if (p && ext193_player_targetable(p) && p->current_hp != 0) {
            sorted[n] = p->entity_id;
            hp[n++] = p->current_hp;
        }
    }
    for (i = PLAYERS - 2; i >= 0; i--)          // tri à bulles, PV décroissants (même ordre que le GC à égalité)
        for (j = 0; j <= i; j++)
            if (hp[j] < hp[j + 1]) {
                long t = hp[j];
                unsigned short u = sorted[j];
                hp[j] = hp[j + 1];
                hp[j + 1] = t;
                sorted[j] = sorted[j + 1];
                sorted[j + 1] = u;
            }
    return n;
}
unsigned short ext193_sorted_player(long i) { return i >= 0 && i < PLAYERS ? sorted[i] : 0xFFFF; }

unsigned short ext193_random_player(void) {
    unsigned short ids[PLAYERS];
    long n = 0;
    for (long i = 0; i < PLAYERS; i++) {
        OlgaEnemy *p = get_player_by_id(i);
        if (p && ext193_player_targetable(p))
            ids[n++] = p->entity_id;
    }
    if (n == 0)
        return 0xFFFF;
    long k = (long)(((float)n - 0.1f) * (float)(rand() & 0x7FFF) / 32768.0f);
    return ids[k];
}

void ext193_place_player(void *player, Vec3f *pos) {
    OlgaEnemy *p = (OlgaEnemy *)player;
    if (p && pos && (!ext193_online() || p->entity_id == local_slot)) {     // en ligne, chacun ne déplace que le sien
        p->pos = *pos;
        entity_update_collision_spheres(p);
    }
}

void ext193_vibrate(float radius, Vec3f *pos, short power, long freq) {
    OlgaEnemy *p = get_player_by_id(local_slot);     // seule la manette locale vibre sur le DC
    if (p == 0 || !ext193_player_here(p))
        return;
    float dx = p->pos.x - pos->x, dy = p->pos.y - pos->y, dz = p->pos.z - pos->z;
    float d = njSqrt(dx * dx + dy * dy + dz * dz);
    if (d < radius)
        vibration_start_custom((long)((float)power * (1.0f - d / radius)), freq, 3);
}

// ---- calcul ----------------------------------------------------------------------------------------------------------
long ext193_jitter(float k, long n) {
    long a = (long)((float)(rand() & 0x7FFF) / 32768.0f * 65535.0f);
    long r = (long)((float)n * (k * njSin(a)) + (float)n);
    return r < 1 ? 1 : r;
}
float ext193_room2_distance(Vec3f *p) {
    float dx = p->x - OLGA193_ROOM2_X, dz = p->z;
    return njSqrt(dx * dx + dz * dz);
}
float ext193_ease(float t) {
    if (t < 0.0f)
        return 0.0f;
    if (t > 1.0f)
        return 1.0f;
    return (1.0f - njCos((long)(t * 32768.0f))) * 0.5f;
}
float ext193_rand(unsigned long *seed) {
    unsigned long s = *seed * 0x41C64E6D + 0x3039;
    *seed = (s >> 16) & 0x7FFF;
    return (float)*seed / 32767.0f;
}

// ---- couleur de l'écran -----------------------------------------------------------------------------------------------
// GC : brouillard du GX qui pousse toute l'image vers une couleur. DC : lu par le rendu de l'arène (ext193_tint_get).
static float tint[4] = { -1.0f, 1.0f, 1.0f, 1.0f };       // a (< 0 : éteint), r, g, b
static float dark = -1.0f;
void ext193_tint(float a, float r, float g, float b) {
    if (tint[0] != -1.0f || a < 0.0f || a > 1.0f || r < 0.0f || r > 1.0f || g < 0.0f || g > 1.0f || b < 0.0f || b > 1.0f)
        a = 0.0f;
    tint[0] = a;
    tint[1] = 1.0f - a * (1.0f - r);
    tint[2] = 1.0f - a * (1.0f - g);
    tint[3] = 1.0f - a * (1.0f - b);
}
void ext193_tint_red(float a, float t) { ext193_tint(a, 1.0f - 0.75f * t, 0.25f * t, 0.25f * t); }
void ext193_tint_off(void) { tint[0] = -1.0f; }
void ext193_darken(float a) { dark = a - 1.0f; }
void ext193_darken_off(void) { dark = -1.0f; }
long ext193_tint_get(float *rgb) {                         // 1 si une teinte est posée cette image
    if (dark > -1.0f && dark <= 0.0f) {
        rgb[0] = rgb[1] = rgb[2] = 1.0f + dark;
        return 1;
    }
    if (tint[0] <= 0.0f)
        return 0;
    rgb[0] = tint[1];
    rgb[1] = tint[2];
    rgb[2] = tint[3];
    return 1;
}

// ---- défilement de textures -------------------------------------------------------------------------------------------
void ext193_uv_build(UvScroll193 *s, const UvDesc193 *d, long n) {
    BinModel *m = ext193_model;
    if (m == 0 || d == 0 || n <= 0)
        return;
    s->count = n;
    s->u = s->v = 0;
    s->tables = (void **)syMalloc_wrap(n * 4);
    if (s->tables == 0) {
        s->count = 0;
        return;
    }
    for (long i = 0; i < n; i++) {
        void *node = object_tree_get_node(m->entry[d[i].model].object, d[i].node);
        void *t = syMalloc_wrap(0x14);
        s->tables[i] = t ? strip_uv_table_build(t, node, d[i].texture) : 0;
    }
}
void ext193_uv_scroll(UvScroll193 *s, long du, long dv) {
    s->u += du;
    s->v += dv;
    for (long i = 0; i < s->count; i++)
        if (s->tables[i])
            strip_uv_scroll_from_base(s->tables[i], (short)s->u, (short)s->v);
}
void ext193_uv_free(UvScroll193 *s) {
    for (long i = 0; i < s->count; i++)
        if (s->tables && s->tables[i])
            strip_uv_table_destroy(s->tables[i], 1);
    if (s->tables)
        syFree_wrap(s->tables);
    s->tables = 0;
    s->count = 0;
}

}
