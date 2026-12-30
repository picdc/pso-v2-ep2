// Phase 316 : sonde de mesure du TA (tests/jeu/ta340.py), jamais dans l'image. Chargée par Lua dans les 16 Mo hauts (Flycast, 32 Mo).
// Branchée sur le mot 8C38D590 (njWaitVSync -> kmRender). Avant kmRender : la liste opaque, écrite en RAM (0xAD000000) au
// lieu de la FIFO, est décodée puis recopiée vers la FIFO ; translucide et percée sont décodées dans le bloc RAM.
// Après kmRender : le pointeur opaque de l'image suivante est détourné vers la RAM.
// @flags -O4
typedef unsigned long u32;

struct Cnt { u32 sent, raw, scr, uv16, l6, segs, verts, polys, spr, mv, unk, strips; };
struct State {
    u32 magic, enable, frames, reset, redirected, miss, opaque_ta, last_total;
    Cnt cur[3];
    Cnt at_sent[3], at_raw[3], at_scr[3];
    u32 max_sent, max_raw, max_scr, max_frames;
    u32 hist[4];                         // sommets par longueur de bande (1, 2, 4, 6 triangles), toutes listes
    u32 cur_dist[8], at_dist[8];         // octets rangés à l'écran par distance du sommet le plus proche (0x280, 0x2A0)
};

extern "C" {
void kmRender(long a, long b, long c, long d);
void sq_copy(u32 dst, u32 src, u32 n);
void purger(u32 a, u32 n);               // phase 484 : lignes de cache de [a, a + n) rendues à la mémoire et oubliées
extern u32 *kmi_vb_start;
extern u32 *kmi_vb_cur;
extern State s316;
}
// @sym 8C3C57C0 kmRender
// @sym 8C5B93D8 kmi_vb_start
// @sym 8C5B93DC kmi_vb_cur
// @sym 8DF80000 s316

#define RAMBUF 0xAD000000UL

static const u32 LEN[4] = {1, 2, 4, 6};

static const float INV[7] = {1.0f / 50, 1.0f / 100, 1.0f / 200, 1.0f / 400, 1.0f / 800, 1.0f / 1600, 1.0f / 3200};

static void parse(const u32 *p, const u32 *end, Cnt *c, u32 *hist, u32 *dist) {
    u32 hdr = 12, vb = 24, vb16 = 24, vsz = 8, mode = 0, L = 1, li = 0;
    u32 n = 0, m = 0;
    float minx = 0, maxx = 0, miny = 0, maxy = 0, px = 0, py = 0, pz = 0, ppz = 0, zz = 0;
    while (p < end) {
        u32 w = p[0], t = w >> 29;
        if (t == 7) {
            if (mode == 0) {
                const float *f = (const float *)p;
                float x = f[1], y = f[2], z = f[3];
                c->verts++;
                hist[li]++;
                if (n == 0) {
                    minx = maxx = x;
                    miny = maxy = y;
                    zz = z;
                } else {
                    if (z > zz) zz = z;
                    if (x < minx) minx = x;
                    if (x > maxx) maxx = x;
                    if (y < miny) miny = y;
                    if (y > maxy) maxy = y;
                }
                n++;
                m++;
                u32 eos = (w >> 28) & 1;
                if (n == L + 2 || (eos && n > 2)) {
                    u32 sz = hdr + n * vb;
                    c->raw += sz;
                    c->uv16 += hdr + n * vb16;
                    c->segs++;
                    if (maxx >= 0.0f && minx < 640.0f && maxy >= 0.0f && miny < 480.0f) {
                        c->scr += sz;
                        u32 b = 0;
                        while (b < 7 && zz < INV[b])
                            b++;
                        dist[b] += sz;
                    }
                    n = 2;
                    minx = maxx = px;
                    miny = maxy = py;
                    zz = pz > z ? pz : z;
                    if (x < minx) minx = x;
                    if (x > maxx) maxx = x;
                    if (y < miny) miny = y;
                    if (y > maxy) maxy = y;
                }
                if (eos) {
                    if (m > 2) {
                        u32 k = 0;
                        for (u32 r = m - 2; r > 0; r = r > 6 ? r - 6 : 0)
                            k++;
                        c->l6 += k * hdr + (m + 2 * (k - 1)) * vb;
                        c->strips++;
                    }
                    n = m = 0;
                }
                px = x;
                py = y;
                pz = z;
                p += vsz;
            } else if (mode == 1) {
                c->spr++;
                c->raw += 84; c->scr += 84; c->uv16 += 84; c->l6 += 84;
                p += 16;
            } else {
                c->mv++;
                c->raw += 40; c->scr += 40; c->uv16 += 40; c->l6 += 40;
                p += 16;
            }
            continue;
        }
        n = m = 0;
        if (t == 4) {
            u32 lt = (w >> 24) & 7;
            if (lt == 1 || lt == 3) {
                mode = 2;
                p += 8;
                continue;
            }
            mode = 0;
            u32 col = (w >> 4) & 3, tex = (w >> 3) & 1, off = (w >> 2) & 1, uv = w & 1, two = (w >> 6) & 1;
            li = (w >> 18) & 3;
            L = LEN[li];
            u32 per = (tex ? (uv ? 4 : 8) : 0) + 4 + (off ? 4 : 0);
            vb = 12 + per * (two ? 2 : 1);
            hdr = two ? 20 : 12;
            vb16 = (tex && !uv) ? vb - 4 * (two ? 2 : 1) : vb;
            vsz = (tex && (col == 1 || two)) ? 16 : 8;
            c->polys++;
            p += (col == 2 && (off || two)) ? 16 : 8;
        } else if (t == 5) {
            mode = 1;
            p += 8;
        } else {
            if (t != 0 && t != 1 && t != 2)
                c->unk++;
            p += 8;
        }
    }
}

static void zero(Cnt *c) {
    u32 *q = (u32 *)c;
    for (u32 i = 0; i < sizeof(Cnt) / 4; i++)
        q[i] = 0;
}

static void copy3(Cnt *d, const Cnt *s) {
    for (u32 i = 0; i < 3; i++)
        d[i] = s[i];
}

extern "C" void s316_km_render(long a, long b, long c, long d) {
    State *s = &s316;
    u32 *vb = kmi_vb_cur, *st = kmi_vb_start;
    u32 o = vb[0];
    for (u32 i = 0; i < 3; i++)
        zero(&s->cur[i]);
    for (u32 i = 0; i < 8; i++)
        s->cur_dist[i] = 0;
    if (s->reset) {
        s->max_sent = s->max_raw = s->max_scr = s->max_frames = 0;
        for (u32 i = 0; i < 4; i++)
            s->hist[i] = 0;
        s->reset = 0;
    }
    if ((o & 0xFF000000UL) == RAMBUF) {
        u32 len = o - RAMBUF;
        s->cur[0].sent = len;
        parse((const u32 *)RAMBUF, (const u32 *)o, &s->cur[0], s->hist, s->cur_dist);
        sq_copy(s->opaque_ta, RAMBUF, len & ~31UL);
        vb[0] = s->opaque_ta + len;
        s->redirected++;
    } else {
        s->cur[0].sent = (o - st[0]) & 0x3FFFFFF;
        s->miss++;
    }
    s->cur[1].sent = vb[2] - st[2];
    purger(st[2], s->cur[1].sent);       // la lecture de l'image d'avant peut être restée dans le cache
    parse((const u32 *)st[2], (const u32 *)vb[2], &s->cur[1], s->hist, s->cur_dist);
    s->cur[2].sent = vb[4] - st[4];
    purger(st[4], s->cur[2].sent);
    parse((const u32 *)st[4], (const u32 *)vb[4], &s->cur[2], s->hist, s->cur_dist);
    u32 ts = 0, tr = 0, tc = 0;
    for (u32 i = 0; i < 3; i++) {
        ts += s->cur[i].sent;
        tr += s->cur[i].raw;
        tc += s->cur[i].scr;
    }
    s->last_total = ts;
    s->frames++;
    s->max_frames++;
    if (ts > s->max_sent) { s->max_sent = ts; copy3(s->at_sent, s->cur); }
    if (tr > s->max_raw) { s->max_raw = tr; copy3(s->at_raw, s->cur); }
    if (tc > s->max_scr) {
        s->max_scr = tc;
        copy3(s->at_scr, s->cur);
        for (u32 i = 0; i < 8; i++)
            s->at_dist[i] = s->cur_dist[i];
    }
    kmRender(a, b, c, d);
    o = vb[0];
    if (s->enable && (o & 0xF0000000UL) == 0x10000000UL && !(o & 31)) {
        s->opaque_ta = o;
        vb[0] = RAMBUF;
    }
}
