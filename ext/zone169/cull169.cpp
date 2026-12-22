// Phase 169 (docs/dc/283-decor-hors-ecran.md) : le décor hors de l'écran n'est plus dessiné dans les zones Ep2.
//
// Le jeu envoie tout le décor des salles visibles, même derrière la caméra. Le feuillage de la Jungle Est remplit alors
// la liste transparente (0xF0000 octets) et tout ce qui se dessine ensuite disparaît : sabre, ombres, interface.
// Les deux fonctions ci-dessous refont scene_draw_static_objects (8C031A68) et scene_draw_motion_objects (8C031B80), avec
// un test en plus. Le rayon est calculé par tools/convert/cull.py et rangé dans un champ que le jeu n'utilise pas ; il
// vaut pour toute l'animation, autour de la position de l'objet. Rayon 0 (toutes les cartes d'origine) : toujours dessiné.
// @flags -O4

extern "C" {

struct Vec3c { float x, y, z; };
struct CnkModel169 { void *vlist, *plist; };
struct CnkObject169 { unsigned long evalflags; CnkModel169 *model; float pos[3]; };
struct UvScroll169 { unsigned short id; short tex, u, v, du, dv; long f_000C[2]; };
struct Static169 { CnkObject169 *obj; float cull_radius; UvScroll169 uv; char _pad_001C[0x10]; unsigned long flags; };   // 0x30
struct Motion169 {
    CnkObject169 *obj;
    void *motion;
    float cull_radius, frame, speed;
    UvScroll169 uv;
    char _pad_0028[0x10];
    unsigned long flags;                                 // +0x38
};
struct Section169 {
    char _pad_0000[0x20];
    Static169 *statics;
    void *directs;
    Motion169 *motions;
    long static_count, direct_count, motion_count;
    unsigned long flags;
};

extern float _nj_screen_[5];                             // 8C58C8C8 : distance, largeur, hauteur, centre
extern float _nj_scr_aspect_x_;                          // 8C58C8FC
extern float _nj_scr_aspect_y_;                          // 8C58C900
// @sym 8C58C8C8 _nj_screen_
// @sym 8C58C8FC _nj_scr_aspect_x_
// @sym 8C58C900 _nj_scr_aspect_y_

void njCalcPoint(void *m, float *p, Vec3c *out);         // 8C3CB1C0
void njCnkEasyDrawModel(CnkModel169 *m);                 // 8C3B6376
void njCnkEasyDrawObject(CnkObject169 *o);               // 8C3B638A
void njCnkSimpleDrawObject(CnkObject169 *o);             // 8C3B7656
void njCnkEasyMultiDrawObject(CnkObject169 *o);          // 8C3B6B52
void njCnkSimpleDrawMotion(CnkObject169 *o, void *m, float f);      // 8C3BAD2A
void njCnkEasyMultiDrawMotion(CnkObject169 *o, void *m, float f);   // 8C3B9CD8
void FUN_8c39ebd4(void);                                 // 8C39EBD4 : sans brouillard
void FUN_8c39ec04(void);                                 // 8C39EC04
void cnk_scroll_uv_by_texture_id(void *plist, short u, short v, short tex);   // 8C0344F0
void ext161_draw_motion(void *object, void *motion, float frame);   // garde-fou de la phase 161
long ext309_fits(void *object);                          // phase 309 : aucune bande de l'objet ne sort de la liste
// @sym 8C3CB1C0 njCalcPoint
// @sym 8C3B6376 njCnkEasyDrawModel
// @sym 8C3B638A njCnkEasyDrawObject
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3B6B52 njCnkEasyMultiDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion
// @sym 8C3B9CD8 njCnkEasyMultiDrawMotion
// @sym 8C39EBD4 FUN_8c39ebd4
// @sym 8C39EC04 FUN_8c39ec04
// @sym 8C0344F0 cnk_scroll_uv_by_texture_id

float ext169_depth = 1.0e30f;                             // phase 354 : profondeur maximale, posée à chaque image (ext/zone354)
unsigned long ext169_culled;                             // éléments sautés depuis le démarrage (relevé par les essais)

// La sphère touche-t-elle l'écran ? z positif devant la caméra. Les bords sont les plans |x| * sx = z et |y| * sy = z ;
// 1 + s majore la norme de leur normale : la sphère est gardée un peu trop longtemps, jamais trop peu.
long ext169_in_view(float *pos, float r) {
    Vec3c v;
    if (r <= 0.0f)
        return 1;
    njCalcPoint(0, pos, &v);
    if (v.z + r < 0.0f || v.z - r > ext169_depth)
        return 0;
    float sx = 2.0f * _nj_screen_[0] * _nj_scr_aspect_x_ / _nj_screen_[1];
    float sy = 2.0f * _nj_screen_[0] * _nj_scr_aspect_y_ / _nj_screen_[2];
    if (v.x < 0.0f)
        v.x = -v.x;
    if (v.y < 0.0f)
        v.y = -v.y;
    return v.x * sx - v.z <= r * (1.0f + sx) && v.y * sy - v.z <= r * (1.0f + sy);
}

void ext169_draw_static_objects(void *scene, Section169 *sec, long clip) {
    Static169 *s = sec->statics;
    for (long i = 0; i < sec->static_count; i++, s++) {
        if ((clip && !(s->flags & 0x1000)) || !s->obj)
            continue;
        if (!ext169_in_view(s->obj->pos, s->cull_radius)) {
            ext169_culled++;
            continue;
        }
        if (!ext309_fits(s->obj))
            continue;
        unsigned long f = s->flags;
        long scroll = (f & 0x400) && s->obj->model;
        if (scroll)
            cnk_scroll_uv_by_texture_id(s->obj->model->plist, s->uv.u, s->uv.v, s->uv.tex);
        if (f & 0x10)
            FUN_8c39ebd4();
        if (f & 0x80)
            njCnkEasyDrawModel(s->obj->model);
        else if (f & 1)
            njCnkEasyDrawObject(s->obj);
        else if (f & 2)
            njCnkSimpleDrawObject(s->obj);
        else if (f & 4)
            njCnkEasyMultiDrawObject(s->obj);
        if (f & 0x10)
            FUN_8c39ec04();
        if (scroll)
            cnk_scroll_uv_by_texture_id(s->obj->model->plist, -s->uv.u, -s->uv.v, s->uv.tex);
    }
}

void ext169_draw_motion_objects(void *scene, Section169 *sec, long clip) {
    Motion169 *m = sec->motions;
    for (long i = 0; i < sec->motion_count; i++, m++) {
        if ((clip && !(m->flags & 0x1000)) || !m->obj || !m->motion)
            continue;
        if (!ext169_in_view(m->obj->pos, m->cull_radius)) {
            ext169_culled++;
            continue;
        }
        if (!ext309_fits(m->obj))
            continue;
        unsigned long f = m->flags;
        long scroll = (f & 0x400) && m->obj->model;
        if (scroll)
            cnk_scroll_uv_by_texture_id(m->obj->model->plist, m->uv.u, m->uv.v, m->uv.tex);
        if (f & 0x10)
            FUN_8c39ebd4();
        if (f & 1)
            ext161_draw_motion(m->obj, m->motion, m->frame);
        else if (f & 2)
            njCnkSimpleDrawMotion(m->obj, m->motion, m->frame);
        else if (f & 4)
            njCnkEasyMultiDrawMotion(m->obj, m->motion, m->frame);
        if (f & 0x10)
            FUN_8c39ec04();
        if (scroll)
            cnk_scroll_uv_by_texture_id(m->obj->model->plist, -m->uv.u, -m->uv.v, m->uv.tex);
    }
}
}
