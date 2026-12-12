#!/usr/bin/env python3
"""Validation de la conversion des cartes GC -> DC (F7). Chemins en argument, rien n'est écrit dans le
dépôt.

    python3 -I tools/convert/tests/test_maps.py disc/extract/files ../scratch/p141/formats/dc/PSO \\
        ../scratch/p141/maps/test_out [--no-tex] [--no-png] [--ep2 map_jungle01_00]

1. Forêt 1 (présente des deux côtés) : conversion complète, relecture par les lecteurs DC de
   tools/convert, comparaison au fichier DC (sections, entrées et drapeaux, triangles et masques de
   collision, boîtes, t.rel, r.rel, taille de compilation directe), rendus PNG de contrôle.
2. .tam : tous les .tam GC convertis et relus ; ceux qui ont un frère DC comparés (structure).
3. Carte Ep2 : conversion, tailles, mémoire (tas, tampon d.rel, VRAM), sommets par modèle.
4. Estimateur du tampon d.rel (phase 153) : valeurs des vidages, toutes les cartes DC dans le tampon
   de leur zone, carte GC à listes partagées (Caves 1 variante 05) convertie et relue.
Sortie : résumé à l'écran et `rapport.json` dans le dossier de sortie.
"""
import collections
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

from convert import maps, nj, rel, gj  # noqa
import render  # noqa

# area_direct_compile_buffer_sizes (8C28FC28, u32[18]) lu dans l'image DC : FOREST01 = 0xE5000
BUF_FOREST01 = 0xE5000
HEAP_DC = 0xA223E0          # syMallocInit(8C5DDC20, 0xA223E0) dans system_init (DC)
# scene_direct_buffer_used (8C45C914) lu dans les vidages de decomp/dumps (pso-ram.bin, -nol-INIT,
# -nol-dead-6x4E, -nol-dead-plain, -nol-dead-plain-patched-no-anim) ; carte reconnue par ses sections
DUMP_DIRECT_USED = {'MAP_CITY00_00': 601344, 'MAP_FOREST01': 936864, 'MAP_CAVE01_00': 503136,
                    'MAP_CAVE01_01': 583872, 'MAP_CAVE01_02': 495808}


def rd(p):
    with open(p, 'rb') as f:
        return f.read()


def find(d, name):
    return maps._find(d, name)


# ------------------------------------------------------------------ relecture d'un n.rel / d.rel DC

def reread_scene(data, label, C, R):
    """Relit un n.rel/d.rel DC : pointeurs, objets (CnkWalker), triangles, sommets par modèle."""
    d = maps.read_dc_nrel(data)
    relocs = set(d['relocs'])
    objs = set()
    for s in d['sections']:
        objs.update(o for o, _, _, _ in s['statics'])
        objs.update(m[0] for m in s['motions'])
    w = nj.CnkWalker(data, False)
    tris = 0
    maxv = 0
    nmod = 0
    for o in sorted(objs):
        w.walk_object(o)
        for mdl in maps.dc_object_models(data, o):
            nmod += 1
            pl = struct.unpack_from('<I', data, mdl + 4)[0]
            tris += len(nj.strip_triangles(data, False, pl)) if pl else 0
            maxv = max(maxv, maps.model_vertex_count(data, mdl))
    C[label + ' : pointeurs des objets dans la table du REL'] += w.m.pointers <= relocs
    R[label] = {'sections': len(d['sections']), 'objects': len(objs), 'models': nmod, 'triangles': tris,
                'max_vertices_per_model': maxv, 'size': len(data),
                'statics': sum(len(s['statics']) for s in d['sections']),
                'directs': sum(len(s['directs']) for s in d['sections']),
                'motions': sum(len(s['motions']) for s in d['sections'])}
    return d


def obj_key(data, o):
    pos = struct.unpack_from('<3f', data, o + 8)
    m = struct.unpack_from('<I', data, o + 4)[0]
    c = struct.unpack_from('<4f', data, m + 8) if m else (0, 0, 0, 0)
    return tuple(round(v, 1) for v in pos + c)


def entries(data, d):
    """Par section : [(liste, drapeaux, clé d'objet)]."""
    out = []
    for s in d['sections']:
        L = [('n.st', f, obj_key(data, o)) for o, _, _, f in s['statics']]
        L += [('mo', m[6], obj_key(data, m[0])) for m in s['motions']]
        out.append(L)
    return out


def compare_scene(conv_n, conv_d, dc_n, dc_d, C, R):
    """Sections, listes, drapeaux (appariement par position d'objet et centre de modèle)."""
    a, b = maps.read_dc_nrel(conv_n), maps.read_dc_nrel(dc_n)
    ad, bd = maps.read_dc_nrel(conv_d), maps.read_dc_nrel(dc_d)
    C['sections : même nombre'] += len(a['sections']) == len(b['sections'])
    same = 0
    for x, y in zip(a['sections'], b['sections']):
        same += (x['id'] == y['id'] and x['flags'] == y['flags'] and x['ang'] == y['ang']
                 and all(abs(p - q) < 1e-3 for p, q in zip(x['pos'] + (x['radius'],), y['pos'] + (y['radius'],))))
    R['sections identiques (id, position, angles, rayon, drapeaux)'] = '%d/%d' % (same, len(b['sections']))
    R['texlist'] = {'conv': len(a.get('texnames', [])), 'dc': len(b.get('texnames', [])),
                    'mêmes noms': a.get('texnames') == b.get('texnames')}
    ea, eb = entries(conv_n, a), entries(dc_n, b)
    for i, s in enumerate(ad['sections']):
        ea[i] += [('d.st', f, obj_key(conv_d, o)) for o, _, _, f in s['statics']]
    for i, s in enumerate(bd['sections']):
        eb[i] += [('d.st', f, obj_key(dc_d, o)) for o, _, _, f in s['statics']]
    H = collections.Counter()
    for la, lb in zip(ea, eb):
        used = set()
        for kind, f, key in la:
            hit = None
            for j, (k2, f2, key2) in enumerate(lb):
                if j not in used and all(abs(p - q) < 0.6 for p, q in zip(key, key2)):
                    hit = j
                    break
            if hit is None:
                H['converti sans frère DC'] += 1
                continue
            used.add(hit)
            k2, f2, _ = lb[hit]
            H['apparié'] += 1
            H['même liste'] += kind == k2
            H['même liste et mêmes drapeaux'] += kind == k2 and f == f2
            if (kind, f) != (k2, f2):
                H['écart %s 0x%x -> DC %s 0x%x' % (kind, f, k2, f2)] += 1
        H['DC sans frère converti'] += len(lb) - len(used)
    R['entrées'] = dict(H)


# ------------------------------------------------------------------ collisions

def tri_key(v):
    # arrondi à l'unité : un arrondi plus fin tombe sur des frontières (écarts de 1e-4 entre disques)
    p = [tuple(round(x) for x in v[i:i + 3]) for i in (0, 3, 6)]
    k = min(range(3), key=lambda i: p[i])
    return tuple(p[k:] + p[:k])


def compare_crel(conv, dc, C, R):
    a, b = maps.read_dc_crel(conv), maps.read_dc_crel(dc)
    ta = [t for c in a for t in c['T']]
    tb = [t for c in b for t in c['T']]
    kb = {}
    for t in tb:
        kb.setdefault(tri_key(t[:9]), []).append(t)
    H = collections.Counter()
    for t in ta:
        hit = kb.get(tri_key(t[:9]))
        if not hit:
            H['sans frère DC'] += 1
            continue
        u = min(hit, key=lambda u: sum(abs(x - y) for x, y in zip(t[:9], u[:9])))
        H['appariés (même sens)'] += 1
        H['même masque'] += t[16] == u[16]
        H['même normale (1e-3)'] += all(abs(t[9 + i] - u[9 + i]) < 1e-3 for i in range(3))
        r = min(range(3), key=lambda r: sum(abs(t[i] - u[(i + 3 * r) % 9]) for i in range(9)))
        if max(abs(t[i] - u[(i + 3 * r) % 9]) for i in range(9)) < 1e-3:
            H['sommets identiques (1e-3)'] += 1
            H['sommets identiques : même centre et rayon (1e-3)'] += all(
                abs(t[12 + i] - u[12 + i]) < 1e-3 for i in range(4))
        else:
            H['sommets déplacés (< 1 unité)'] += 1

    def bbox(T):
        P = [t[3 * k:3 * k + 3] for t in T for k in range(3)]
        return [round(min(p[i] for p in P), 2) for i in range(3)] + [round(max(p[i] for p in P), 2) for i in range(3)]
    masks_a = collections.Counter(t[16] for t in ta)
    masks_b = collections.Counter(t[16] for t in tb)
    R['c.rel'] = {'cellules': [len(a), len(b)], 'triangles': [len(ta), len(tb)], 'taille': [len(conv), len(dc)],
                  'boîte conv': bbox(ta), 'boîte DC': bbox(tb), 'comparaison': dict(H),
                  'masques conv': {hex(k): v for k, v in sorted(masks_a.items())},
                  'masques DC': {hex(k): v for k, v in sorted(masks_b.items())},
                  'masques des cellules (OU des triangles, +0x80000000)':
                      sum(c['mask'] & 0x7FFFFFFF == _or(c) for c in a)}
    C['c.rel : relu, autant de cellules que le DC'] += len(a) == len(b)
    return ta, tb


def _or(c):
    m = 0
    for t in c['T']:
        m |= t[16]
    return m


# ------------------------------------------------------------------ t.rel, r.rel, .tam

def compare_trel(conv, dc, R):
    R['t.rel'] = {'taille': [len(conv), len(dc)], 'identique': conv == dc,
                  'octets différents': sum(x != y for x, y in zip(conv, dc)) + abs(len(conv) - len(dc))}
    if len(conv) == len(dc):
        root, _ = rel.read_relocs(dc, False)
        lp = struct.unpack_from('<I', dc, root)[0]
        o = lp
        parts = collections.Counter()
        while struct.unpack_from('<h', dc, o)[0] >= 0:
            tp, wp = struct.unpack_from('<II', dc, o + 4)
            w, h = struct.unpack_from('<HH', dc, tp + 0x1C)
            parts['en-tête GBIX (indice global, bourrage)'] += sum(conv[i] != dc[i] for i in range(tp, tp + 0x10))
            parts['en-tête PVRT'] += sum(conv[i] != dc[i] for i in range(tp + 0x10, tp + 0x20))
            parts['texels'] += sum(conv[i] != dc[i] for i in range(tp + 0x20, tp + 0x20 + 2 * w * h))
            parts['vagues'] += sum(conv[i] != dc[i] for i in range(wp, wp + 2 * w * h))
            o += 0xC
        R['t.rel']['octets différents par partie'] = dict(parts)
    if conv != dc:
        ra, rb = rel.read_relocs(conv, False), rel.read_relocs(dc, False)
        R['t.rel']['mêmes pointeurs'] = ra == rb


def compare_rrel(conv, dc, R):
    def rd_(d):
        root, _ = rel.read_relocs(d, False)
        ep, tl, n = struct.unpack_from('<3I', d, root)
        return [struct.unpack_from('<HH3f3i', d, ep + 0x28 * k) + (struct.unpack_from('<I', d, ep + 0x28 * k + 0x24)[0],)
                for k in range(n)]
    a, b = rd_(conv), rd_(dc)
    pos = sum(all(abs(x[2 + i] - y[2 + i]) < 1e-3 for i in range(3)) and x[5:8] == y[5:8] for x, y in zip(a, b))
    R['r.rel'] = {'entrées': [len(a), len(b)], 'mêmes positions et angles': pos,
                  'ids conv': [x[0] for x in a], 'ids DC': [x[0] for x in b], 'taille': [len(conv), len(dc)]}
    tris = []
    for x in a:
        tris.append(len(render.nj_world_triangles(conv, root=x[8])))
    R['r.rel']['triangles conv'] = sum(tris)


def test_tam(scene_gc, scene_dc, C, R):
    H = collections.Counter()
    ex = []
    for f in sorted(os.listdir(scene_gc)):
        if not f.endswith('.tam'):
            continue
        g = rd(os.path.join(scene_gc, f))
        r = {}
        try:
            out, u, a = maps.convert_tam(g, r)
            back = maps.read_tam(out, False)
        except maps.MapError as e:
            H['erreur'] += 1
            ex.append('%s : %s' % (f, e))
            continue
        H['convertis et relus'] += 1
        H['arrondis (vitesse non entière)'] += r.get('tam_rounded', 0)
        src = maps.read_tam(g, not r.get('tam_already_dc'))
        H['même structure que la source'] += [x[0] for x in src] == [x[0] for x in back]
        p = find(scene_dc, f)
        if p:
            dcb = maps.read_tam(rd(p), False)
            H['avec frère DC'] += 1
            H['même suite de blocs que le DC'] += [x[0] for x in dcb] == [x[0] for x in back]
            H['même taille que le DC'] += len(rd(p)) == len(out)
            an = [x for x in back if x[0] == 'anim']
            bn = [x for x in dcb if x[0] == 'anim']
            H['animations : mêmes durées'] += [[d for _, d in x[2]] for x in an] == [[d for _, d in x[2]] for x in bn]
    R['.tam'] = dict(H)
    R['.tam erreurs'] = ex
    C['.tam : aucun échec'] += H['erreur'] == 0


# ------------------------------------------------------------------ rendus

def scene_triangles(data, d, which=('statics', 'motions'), section=None):
    tris = []
    for i, s in enumerate(d['sections']):
        if section is not None and s['id'] != section:
            continue
        objs = []
        if 'statics' in which:
            objs += [o for o, _, _, _ in s['statics']]
        if 'motions' in which:
            objs += [m[0] for m in s['motions']]
        for o in objs:
            for t in render.nj_world_triangles(data, root=o):
                tris.append(tuple(_sec_xf(s, p) for p in t))
    return tris


def _sec_xf(s, p):
    # sections de cartes : angles nuls mesurés sur forest01 et jungle01 ; translation seule
    return (p[0] + s['pos'][0], p[1] + s['pos'][1], p[2] + s['pos'][2])


def renders(out, conv_dir, dc_scene, base_dc, C):
    os.makedirs(os.path.join(out, 'png'), exist_ok=True)
    cn = rd(os.path.join(conv_dir, base_dc + 'N.REL'))
    cd = rd(os.path.join(conv_dir, base_dc + 'D.REL'))
    dn = rd(os.path.join(dc_scene, base_dc + 'N.REL'))
    dd = rd(os.path.join(dc_scene, base_dc + 'D.REL'))
    a = maps.read_dc_nrel(cd)
    b = maps.read_dc_nrel(dd)
    sec = a['sections'][1]['id']
    render.side_by_side(os.path.join(out, 'png', 'forest01_section2_conv_dc.png'),
                        scene_triangles(cd, a, section=sec), scene_triangles(dd, b, section=sec), 400, 400, pitch=50)
    # collision vue de dessus (pitch 89°) : conversion | DC
    ta = [((t[0], t[1], t[2]), (t[3], t[4], t[5]), (t[6], t[7], t[8]))
          for c in maps.read_dc_crel(rd(os.path.join(conv_dir, base_dc + 'C.REL'))) for t in c['T']]
    tb = [((t[0], t[1], t[2]), (t[3], t[4], t[5]), (t[6], t[7], t[8]))
          for c in maps.read_dc_crel(rd(os.path.join(dc_scene, base_dc + 'C.REL'))) for t in c['T']]
    render.side_by_side(os.path.join(out, 'png', 'forest01_collision_conv_dc.png'), ta, tb, 400, 400,
                        yaw=0.0, pitch=89.0)
    C['rendus PNG écrits'] += 1


def render_ep2(out, conv_dir, base):
    n = rd(os.path.join(conv_dir, base + 'N.REL'))
    d = rd(os.path.join(conv_dir, base + 'D.REL'))
    a, b = maps.read_dc_nrel(d), maps.read_dc_nrel(n)
    sec = a['sections'][0]['id']
    L = scene_triangles(d, a, section=sec) + scene_triangles(n, b, section=sec)
    T = [((t[0], t[1], t[2]), (t[3], t[4], t[5]), (t[6], t[7], t[8]))
         for c in maps.read_dc_crel(rd(os.path.join(conv_dir, base + 'C.REL'))) for t in c['T']]
    render.side_by_side(os.path.join(out, 'png', base.lower() + '_section%d_collision.png' % sec), L, T, 400, 400,
                        pitch=50)


# ------------------------------------------------------------------ mémoire

def memory(conv_dir, base, tex_names, files, buf=None):
    """Tas : fichiers gardés (n.rel, c.rel, t.rel, .tam, r.rel) ; d.rel lu dans un tampon temporaire
    puis compilé dans le tampon de zone ; VRAM : texels des PVM de la carte et du ciel."""
    def sz(suffix):
        return files.get((base + suffix).upper(), 0)
    heap = sum(sz(s) for s in ('N.REL', 'C.REL', 'T.REL', '.TAM', 'R.REL'))
    dpath = os.path.join(conv_dir, (base + 'D.REL').upper())
    comp = maps.direct_compile_size_drel(rd(dpath)) if os.path.exists(dpath) else 0
    vram = 0
    for t in tex_names:
        p = os.path.join(conv_dir, t.upper())
        if os.path.exists(p):
            vram += maps.pvm_texture_bytes(rd(p))
    return {'tas (fichiers gardés)': heap, 'd.rel (lecture temporaire)': sz('D.REL'),
            'compilation directe estimée': comp, 'tampon de zone': buf,
            'tas + compilation': heap + comp, 'VRAM texels': vram}


def dc_memory(dc_scene, base, tex_names, buf):
    files = {}
    for s in ('N.REL', 'C.REL', 'T.REL', '.TAM', 'R.REL', 'D.REL'):
        p = os.path.join(dc_scene, base + s)
        if os.path.exists(p):
            files[base + s] = os.path.getsize(p)
    return memory(dc_scene, base, tex_names, files, buf)


# ------------------------------------------------------------------ principal

def test_direct_estimate(scene_gc, scene_dc, out, C, R):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'study'))
    import zone_model  # noqa
    r = {'vidages': {}, 'cartes DC': 0, 'dans le tampon': 0, 'plus fort remplissage': None}
    for b, v in DUMP_DIRECT_USED.items():
        e = maps.direct_compile_size_drel(rd(os.path.join(scene_dc, b + 'D.REL')))
        r['vidages'][b] = [e, v]
        C['estimateur d.rel = vidage'] += e == v
    best = (0, '')
    for n, _, bases, _, _ in zone_model.DC_AREAS:
        for b in bases:
            p = os.path.join(scene_dc, b + 'D.REL')
            if not os.path.exists(p):
                continue
            e = maps.direct_compile_size_drel(rd(p))
            r['cartes DC'] += 1
            r['dans le tampon'] += e <= zone_model.DBUF[n]
            best = max(best, (e / zone_model.DBUF[n], b))
    r['plus fort remplissage'] = [best[1], round(best[0], 4)]
    C['estimateur d.rel : cartes DC dans leur tampon'] += r['dans le tampon'] == r['cartes DC']
    R['estimateur d.rel'] = r
    # carte GC à listes partagées (128 sections, 16 listes) : conversion, relecture, tampon de Caves 1
    cdir = os.path.join(out, 'map_cave01_05')
    rep = maps.convert_map(scene_gc, 'map_cave01_05', cdir, textures=False, log=lambda *a: None)
    B = 'MAP_CAVE01_05'
    cn, cd = rd(os.path.join(cdir, B + 'N.REL')), rd(os.path.join(cdir, B + 'D.REL'))
    reread_scene(cn, 'map_cave01_05 n.rel', C, R)
    reread_scene(cd, 'map_cave01_05 d.rel', C, R)
    comp = maps.direct_compile_size_drel(cd)
    R['map_cave01_05 (listes partagées)'] = {
        'listes partagées': rep['n_rel'].get('shared_lists'), 'compilation': comp,
        'DC': maps.direct_compile_size_drel(rd(os.path.join(scene_dc, B + 'D.REL'))),
        'tampon Caves 1': zone_model.DBUF[3], 'n.rel': len(cn), 'd.rel': len(cd)}
    C['map_cave01_05 converti : compilation dans le tampon de Caves 1'] += comp <= zone_model.DBUF[3]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = [a for a in sys.argv[1:] if a.startswith('--')]
    if len(args) < 3:
        print(__doc__)
        return 2
    gc, dc, out = args[:3]
    ep2 = 'map_jungle01_00'
    if '--ep2' in sys.argv:
        ep2 = sys.argv[sys.argv.index('--ep2') + 1]
    tex = '--no-tex' not in opts
    scene_gc = os.path.join(gc, 'Scene')
    scene_dc = os.path.join(dc, 'SCENE')
    os.makedirs(out, exist_ok=True)
    C = collections.Counter()
    R = {}
    t0 = time.time()

    # 1. Forêt 1
    fdir = os.path.join(out, 'forest01')
    rep = maps.convert_map(scene_gc, 'map_forest01', fdir, opts=maps.Opts(direct_budget=BUF_FOREST01),
                           textures=tex, log=lambda *a: None)
    R['forest01 conversion'] = rep
    B = 'MAP_FOREST01'
    cn, cd = rd(os.path.join(fdir, B + 'N.REL')), rd(os.path.join(fdir, B + 'D.REL'))
    dn, dd = rd(os.path.join(scene_dc, B + 'N.REL')), rd(os.path.join(scene_dc, B + 'D.REL'))
    reread_scene(cn, 'forest01 n.rel converti', C, R)
    reread_scene(cd, 'forest01 d.rel converti', C, R)
    reread_scene(dn, 'forest01 n.rel DC', C, R)
    reread_scene(dd, 'forest01 d.rel DC', C, R)
    compare_scene(cn, cd, dn, dd, C, R)
    R['compilation directe forest01'] = {'conv': maps.direct_compile_size_drel(cd),
                                         'DC': maps.direct_compile_size_drel(dd), 'tampon': BUF_FOREST01}
    C['d.rel converti : compilation dans le tampon de la zone'] += R['compilation directe forest01']['conv'] <= BUF_FOREST01
    compare_crel(rd(os.path.join(fdir, B + 'C.REL')), rd(os.path.join(scene_dc, B + 'C.REL')), C, R)
    compare_trel(rd(os.path.join(fdir, B + 'T.REL')), rd(os.path.join(scene_dc, B + 'T.REL')), R)
    compare_rrel(rd(os.path.join(fdir, B + 'R.REL')), rd(os.path.join(scene_dc, B + 'R.REL')), R)
    texn = [B + '.PVM', B + 'S.PVM']
    R['mémoire forest01 converti'] = memory(fdir, B, texn, rep['files'], BUF_FOREST01)
    R['mémoire forest01 DC'] = dc_memory(scene_dc, B, texn, BUF_FOREST01)
    if '--no-png' not in opts:
        renders(out, fdir, scene_dc, B, C)

    # 2. .tam
    test_tam(scene_gc, scene_dc, C, R)

    # 3. Carte Ep2
    edir = os.path.join(out, ep2)
    rep2 = maps.convert_map(scene_gc, ep2, edir, textures=tex, log=lambda *a: None)
    R[ep2 + ' conversion'] = rep2
    E = ep2.upper()
    reread_scene(rd(os.path.join(edir, E + 'N.REL')), ep2 + ' n.rel', C, R)
    reread_scene(rd(os.path.join(edir, E + 'D.REL')), ep2 + ' d.rel', C, R)
    cells = maps.read_dc_crel(rd(os.path.join(edir, E + 'C.REL')))
    R[ep2 + ' c.rel relu'] = {'cellules': len(cells), 'triangles': sum(len(c['T']) for c in cells)}
    tb = [f for f in rep2['files'] if f.endswith('.PVM')]
    R['mémoire ' + ep2] = memory(edir, E, tb, rep2['files'])
    if '--no-png' not in opts:
        render_ep2(out, edir, E)

    # 4. Estimateur du tampon d.rel
    test_direct_estimate(scene_gc, scene_dc, out, C, R)

    R['durée (s)'] = round(time.time() - t0, 1)
    with open(os.path.join(out, 'rapport.json'), 'w') as f:
        json.dump(R, f, indent=1, ensure_ascii=False, default=str)
    for k, v in C.items():
        print('%-70s %s' % (k, v))
    for k in ('sections identiques (id, position, angles, rayon, drapeaux)', 'texlist', 'entrées',
              'compilation directe forest01', 'c.rel', 't.rel', 'r.rel', '.tam',
              'mémoire forest01 converti', 'mémoire forest01 DC', 'mémoire ' + ep2,
              'estimateur d.rel', 'map_cave01_05 (listes partagées)'):
        print(k, ':', json.dumps(R.get(k), ensure_ascii=False, default=str))
    for k in R:
        if k.endswith(('n.rel converti', 'd.rel converti', 'n.rel DC', 'd.rel DC', ' n.rel', ' d.rel')):
            print(k, ':', json.dumps(R[k], ensure_ascii=False))
    print('rapport :', os.path.join(out, 'rapport.json'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
