// Phase 308 (docs/dc/428-tampon-sommets.md) : aucune bande ne sort de la liste translucide de Ninja.
//   1. ext308_end_vertex remplace njEndVertex : le pointeur de la liste translucide n'avance plus au-delà de la
//      limite. La bande de trop est écrasée par la suivante. Elle a pu dépasser la limite, d'où SPARE : la fin de
//      la liste n'est jamais remplie, elle reçoit ce dépassement.
//   2. ext308_direct* : décor compilé (njDirectDrawObject), qui écrit la liste sans njEndVertex. La taille du
//      modèle est lue avant d'écrire ; un modèle qui ne tient pas est sauté.
//   3. ext308_sections* : pendant le dessin du décor, la limite est plus basse. Le reste est gardé pour le ciel,
//      les personnages, les effets et l'interface, dessinés après.
// njEndVertex n'utilise que r0 à r4 : ext308_end_vertex aussi (vérifié par tests/test_tampon308.py).
// @flags -O4

extern "C" {
typedef unsigned long u32;
typedef u32 (*Emit)(void *model, u32 **src, u32 cursor, long strips);

void TScene_draw_sections(void *scene);
void TScene_draw_sections_with_lod(void *scene);
extern u32 *_nj_listtype_;                  // adresse du pointeur de la liste en cours
extern u32 _nj_sq_base_;
extern u32 *_nj_vertex_buffer_;             // -0x20 : début de la liste translucide ; -0x18 : début de la percée
extern u32 nj_km_list_trans;
// @sym 8C031790 TScene_draw_sections
// @sym 8C0318C0 TScene_draw_sections_with_lod
// @sym 8C5848A0 _nj_listtype_
// @sym 8C58489C _nj_sq_base_
// @sym 8C58CFFC _nj_vertex_buffer_
// @sym 8C58488C nj_km_list_trans

long get_current_map_area(void);
extern char *scene_area_n_rel;              // nombre de salles (16 bits), salles à +8
void njCalcPoint(void *m, float *p, float *out);
// @sym 8C032B10 get_current_map_area
// @sym 8C45C90C scene_area_n_rel
// @sym 8C3CB1C0 njCalcPoint

#define LOW 0x03FFFFFF
#define SPARE 0x14000                       // jamais rempli : une bande entière de 2 560 points y tient
#define SCENE_SPARE 0x24000                 // pendant le décor : 64 Kio de plus pour ce qui vient après

u32 ext308_limit = LOW;                     // sans effet avant le premier décor : le tampon n'existe pas encore
u32 ext308_dropped;                         // bandes sautées (relevé par les essais)
u32 ext308_direct_dropped;                  // modèles compilés sautés

void ext308_end_vertex(u32 cursor) {
    u32 *list = _nj_listtype_;
    cursor &= LOW;
    if (cursor > ext308_limit && list == &nj_km_list_trans) {
        ext308_dropped++;
        return;
    }
    *list = cursor | _nj_sq_base_;
}

// Octets d'un modèle compilé : bandes de « head » octets d'en-tête, nombre de points à +count, 32 octets par point.
static u32 direct_size(const u32 *src, long strips, u32 head, u32 count) {
    const char *p = (const char *)src, *start = p;
    while (strips-- > 0)
        p += head + *(const u32 *)(p + count) * 32;
    return p - start;
}

// Vrai si le modèle tient. grow : le découpage au plan proche ajoute, après la bande
// entière, un en-tête et au plus 4 points par triangle : moins de 6 fois la taille.
static int direct_fits(u32 **src, u32 cursor, long strips, u32 head, u32 count, int grow) {
    u32 *v = _nj_vertex_buffer_;
    u32 at = cursor & LOW, end = v[-6] & LOW, n;
    if (at < (v[-8] & LOW))                 // liste opaque : écrite dans le TA, sans tampon
        return 1;
    n = direct_size(*src, strips, head, count);
    if (at + n > ext308_limit || (grow && at + n * 6 > end)) {
        ext308_direct_dropped++;
        return 0;
    }
    return 1;
}

#define DIRECT(name, orig, head, count, grow)                                       \
u32 name(void *model, u32 **src, u32 cursor, long strips) {                         \
    if (!direct_fits(src, cursor, strips, head, count, grow))                       \
        return cursor;                                                              \
    return ((Emit)orig)(model, src, cursor, strips);                                \
}
DIRECT(ext308_direct, 0x8C39A068, 64, 56, 0)
DIRECT(ext308_direct_d8, 0x8C39A252, 32, 24, 0)
DIRECT(ext308_direct_clip, 0x8C39A2C0, 64, 56, 1)
DIRECT(ext308_direct_d8_clip, 0x8C39A522, 32, 24, 1)

static void set_limit(u32 spare) {
    ext308_limit = (_nj_vertex_buffer_[-6] & LOW) - spare;
}

// Phase 309 : zones nouvelles, salles dessinées de la plus proche à la plus lointaine. La liste pleine ne prive alors
// que les salles lointaines, souvent cachées par les murs. Le jeu les dessine dans l'ordre du fichier.
#define LAST_AREA 0x11
#define ROOMS 48                            // salles visibles à la fois ; au-delà, ordre du jeu
#define VISIBLE 0x1000
struct Room309 { u32 id; float pos[3]; long ang[3]; float radius; char _pad_0020[0x18]; u32 flags; };   // 0x3C

static void draw_near_first(void *scene) {
    Room309 *room[ROOMS], *r;
    float key[ROOMS], v[3];
    long n = 0, i, count;
    if (get_current_map_area() <= LAST_AREA || !scene_area_n_rel) {
        TScene_draw_sections(scene);
        return;
    }
    count = *(short *)scene_area_n_rel;
    r = *(Room309 **)(scene_area_n_rel + 8);
    for (i = 0; i < count; i++, r++) {
        if (!(r->flags & VISIBLE))
            continue;
        if (n == ROOMS) {
            TScene_draw_sections(scene);
            return;
        }
        njCalcPoint(0, r->pos, v);          // repère de la caméra
        key[n] = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) / (r->radius * r->radius + 1.0f);
        room[n++] = r;
    }
    for (i = 0; i < n; i++)
        room[i]->flags &= ~VISIBLE;
    for (count = n; count > 0; count--) {
        long best = 0;
        for (i = 1; i < count; i++)
            if (key[i] < key[best])
                best = i;
        r = room[best];
        r->flags |= VISIBLE;
        TScene_draw_sections(scene);
        r->flags &= ~VISIBLE;
        room[best] = room[count - 1];
        key[best] = key[count - 1];
        room[count - 1] = r;
    }
    for (i = 0; i < n; i++)
        room[i]->flags |= VISIBLE;
}

void ext308_sections(void *scene) {
    set_limit(SCENE_SPARE);
    draw_near_first(scene);
    set_limit(SPARE);
}

void ext308_sections_with_lod(void *scene) {
    set_limit(SCENE_SPARE);
    TScene_draw_sections_with_lod(scene);
    set_limit(SPARE);
}

// Phase 309 : la bande est refusée avant d'être écrite (décor fixe et animé, cull169.cpp). Rejoue la suite des bandes
// translucides de l'objet, avec la limite ci-dessus ; faux si l'une d'elles sortirait de la liste.
struct Model309 { void *vlist; const unsigned short *plist; };
struct Object309 { u32 evalflags; Model309 *model; char _pad_0008[0x24]; Object309 *child, *sibling; };

u32 ext309_refused;                         // objets refusés (relevé par les essais)

static u32 bands(const unsigned short *p, u32 at, u32 end) {
    for (;;) {
        u32 type = *p & 0xFF, alpha = *p & 0x800, size, n;
        if (type == 0xFF || type == 4 || type == 5)     // fin ; listes mises en cache : aucune dans les cartes
            return at;
        if (type < 8) {
            p++;
            continue;
        }
        if (type < 0x10) {
            p += 2;
            continue;
        }
        size = p[1];
        if (type >= 0x40 && alpha) {
            n = size - 1 - (p[2] & 0x3FFF);              // mots des points : 1 (indice), ou 3 avec u et v
            if (type == 0x41 || type == 0x42)
                n /= 3;
            n = at + 32 + n * 32;
            if (n > end)
                return 0;
            if (n <= ext308_limit)
                at = n;
        }
        p += 2 + size;
    }
}

static u32 tree(const Object309 *o, u32 at, u32 end) {
    for (; o && at; o = o->sibling) {
        if (o->model && o->model->plist)
            at = bands(o->model->plist, at, end);
        if (at && o->child)
            at = tree(o->child, at, end);
    }
    return at;
}

long ext309_fits(void *object) {
    u32 *v = _nj_vertex_buffer_;
    if (tree((Object309 *)object, v[2] & LOW, v[-6] & LOW))
        return 1;
    ext309_refused++;
    return 0;
}
}
