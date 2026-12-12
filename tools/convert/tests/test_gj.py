#!/usr/bin/env python3
"""F6 : lecture de tous les GJ du disque GC, conversion en chunk, comparaison au DC, rendus.

Usage : python3 -I tools/convert/tests/test_gj.py DOSSIER_GC DOSSIER_DC BROUILLON [--no-maps] [--no-png]
  DOSSIER_GC : disc/extract/files du disque GC
  DOSSIER_DC : fichiers de la piste 2 du DC (../scratch/p141/formats/dc/PSO)
  BROUILLON  : dossier hors dépôt (PNG de contrôle, rapport JSON)
"""
import collections
import glob
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

from convert import afs, prs, bml, gsl, nj, gj, gj2nj  # noqa
import render  # noqa


def rd(p):
    with open(p, 'rb') as f:
        return f.read()


def is_gj(b):
    return bytes(b[:4]) in (b'GJCM', b'GJTL')


def iter_gj(gc):
    """(type de fichier, nom, octets) pour chaque fichier GJ du disque (hors cartes)."""
    for p in sorted(glob.glob(os.path.join(gc, '**'), recursive=True)):
        if os.path.isdir(p):
            continue
        n = os.path.relpath(p, gc)
        low = n.lower()
        if low.endswith('.gj'):
            yield '.gj', n, rd(p)
        elif low.endswith('.afs'):
            d = rd(p)
            if d[:4] != b'AFS\0':
                continue
            for i, b in enumerate(afs.read(d).files):
                if not is_gj(b):
                    try:
                        b = prs.decompress(b)
                    except prs.PRSError:
                        continue
                if is_gj(b):
                    yield 'afs', '%s#%d' % (n, i), b
        elif low.endswith('.bml'):
            for e in bml.read(rd(p)).entries:
                b = e.payload()
                if is_gj(b):
                    yield 'bml', n + '/' + e.name, b
        elif low.endswith('.gsl'):
            for e in gsl.read(rd(p)):
                if e.name.lower().endswith('.bml'):
                    for e2 in bml.read(e.payload()).entries:
                        b = e2.payload()
                        if is_gj(b):
                            yield 'gsl/bml', n + '/' + e2.name, b


def njcm_blobs(b):
    return [b[p:p + sz] for t, p, sz in nj.iff_chunks(b)[0] if t == 'NJCM']


def cnk_models(x):
    """Modèles d'un bloc NJCM LE dans l'ordre de parcours : [(sommets, triangles)]."""
    order, st, seen = [], [0], set()
    while st:
        o = st.pop()
        if o is None or o in seen:
            continue
        seen.add(o)
        m = struct.unpack_from('<I', x, o + 4)[0]
        c, s = struct.unpack_from('<II', x, o + 0x2C)
        if m and m not in order:
            order.append(m)
        st.append(s or None)
        st.append(c or None)
    out = []
    for m in order:
        vl, pl = struct.unpack_from('<II', x, m)
        V = nj.cnk_vertices(x, False, vl) if vl else {}
        T = nj.strip_triangles(x, False, pl) if pl else []
        out.append((V, T, x, pl))
    return out


def canon(k):
    i = k.index(min(k))
    return tuple(k[i:] + k[:i])


def tri_set(V, T, oriented=True, rnd=None):
    c = collections.Counter()
    for _, (a, b, cc) in T:
        k = [V[a[0]][0], V[b[0]][0], V[cc[0]][0]]
        if rnd is not None:
            k = [tuple(round(v, rnd) for v in p) for p in k]
        if k[0] == k[1] or k[1] == k[2] or k[0] == k[2]:
            continue        # triangle dégénéré : pas de sens
        c[canon(k) if oriented else tuple(sorted(k))] += 1
    return c


def gj_tri_set(md):
    """Triangles d'un modèle GJ au sens chunk (sens GX inversé), par positions."""
    P = md.values.get(gj.ATTR_POS, [])
    c = collections.Counter()
    for _, (a, b, cc) in gj.model_triangles(md):
        k = (P[a[gj.ATTR_POS]], P[cc[gj.ATTR_POS]], P[b[gj.ATTR_POS]])
        if k[0] == k[1] or k[1] == k[2] or k[0] == k[2]:
            continue
        c[canon([P[a[gj.ATTR_POS]], P[cc[gj.ATTR_POS]], P[b[gj.ATTR_POS]]])] += 1
    return c


def check_tree(root, rdr, C, opts=None):
    """Convertit un arbre, relit le chunk (nj.py), compare triangles et pointeurs."""
    rep = {}
    blob, ptrs = gj2nj.convert_tree(root, opts, rep)
    w = nj.CnkWalker(blob, False)
    w.walk_object(0)
    C['pointeurs = POF0'] += w.m.pointers == set(ptrs)
    sw, st = nj.swap_njcm(blob, False)
    back, _ = nj.swap_njcm(sw, True)
    C['LE -> BE -> LE identique'] += back == blob
    C['octets non lus'] += st['unknown_bytes'] > 3 * (st['models'] + 1)
    models = cnk_models(blob)
    gjm = []
    for o in gj.walk(root):
        if o.model is not None and o.model not in gjm:
            gjm.append(o.model)
    if len(models) != len(gjm):
        C['nombre de modèles différent'] += 1
        return rep
    for md, (V, T, _, _) in zip(gjm, models):
        a, b = gj_tri_set(md), tri_set(V, T)
        C['modèles'] += 1
        C['triangles GJ (non dégénérés)'] += sum(a.values())
        C['triangles chunk (non dégénérés)'] += sum(b.values())
        C['triangles chunk (tous)'] += len(T)
        C['triangles GJ (tous)'] += len(gj.model_triangles(md))
        C['modèles : mêmes triangles orientés'] += a == b
    C['sommets chunk'] += rep.get('vertices', 0)
    C['bandes'] += rep.get('strips', 0)
    C['uv bornés'] += rep.get('uv_clamped', 0)
    C['max sommets par modèle'] = max(C['max sommets par modèle'], rep.get('max_vertices', 0))
    return rep


def test_read_convert(gc, R, maps=True):
    C = collections.Counter()
    E = []
    t0 = time.time()
    for kind, name, b in iter_gj(gc):
        C[kind + ' fichiers'] += 1
        try:
            g = gj.read(b)
        except Exception as ex:
            E.append((name, 'lecture', repr(ex)))
            continue
        C[kind + ' lus'] += 1
        C[kind + ' blocs GJCM'] += len(g.parts)
        for part in g.parts:
            r = part.reader
            nn = {x for x in (part.pof0 or ()) if r.u32(x)}
            C['GJCM : pointeurs parcourus = POF0 non nuls'] += part.pof0 is not None and nn == r.pointers
        try:
            out, rep = gj2nj.convert(b)
            nj.convert(out, False)
            C[kind + ' convertis, relus par nj.py'] += 1
            for part in g.parts:
                check_tree(part.root, part.reader, C)
        except Exception as ex:
            E.append((name, 'conversion', repr(ex)))
    if maps:
        for p in sorted(glob.glob(os.path.join(gc, 'Scene', '*n.rel'))):
            d = rd(p)
            C['n.rel fichiers'] += 1
            from convert import rel
            if d[rel.read_footer(d, True)['root']:][:3] != b'fmt':
                C['n.rel sans racine fmt (pas une carte)'] += 1
                continue
            try:
                r, roots, relocs = gj.read_map_nrel(d)
            except Exception as ex:
                E.append((os.path.basename(p), 'lecture', repr(ex)))
                continue
            C['n.rel lus'] += 1
            C['n.rel entrées'] += len(roots)
            C['n.rel entrées indirectes (suivies au premier niveau)'] += r.stats['map_indirect']
            C['n.rel modèles'] += len(r.models)
            C['n.rel pointeurs hors table du REL'] += len(r.pointers - set(relocs))
            done = set()
            try:
                for sid, kind, k, root in roots:
                    if root.off in done:
                        continue
                    done.add(root.off)
                    check_tree(root, r, C)
                C['n.rel convertis'] += 1
            except Exception as ex:
                E.append((os.path.basename(p), 'conversion', repr(ex)))
    C['secondes'] = int(time.time() - t0)
    R['lecture et conversion'] = dict(C)
    R['erreurs'] = E[:50]
    R['nombre d\'erreurs'] = len(E)


def _sig_dc(b):
    x = njcm_blobs(b)[0]
    w = nj.CnkWalker(x, False)
    w.walk_object(0)
    ms = sorted(k[1] for k in w.seen if isinstance(k, tuple) and k[0] == 'm')
    return w.stats['objects'], tuple(sorted(round(struct.unpack_from('<f', x, m + 0x14)[0], 2) for m in ms))


def _sig_gc(g):
    r = g.parts[0].reader
    return len(r.objects), tuple(sorted(round(m.radius, 2) for m in r.models.values()))


def _poly_items(x, pl):
    out, o = [], pl
    while True:
        h = struct.unpack_from('<H', x, o)[0]
        t = h & 0xFF
        if t == 0xFF:
            return out
        if t < 8:
            o += 2
            continue
        if t < 10:
            out.append(('tiny', h >> 8, struct.unpack_from('<H', x, o + 2)[0]))
            o += 4
            continue
        sz = struct.unpack_from('<H', x, o + 2)[0]
        if 16 <= t <= 23:
            w = struct.unpack_from('<%dH' % sz, x, o + 4)
            out.append(('mat', t, h >> 8, w[0] | w[1] << 16))
        elif t >= 64:
            out.append(('strip', t, h >> 8))
        o += 4 + 2 * sz


def _bbox(V):
    ps = [v[0] for v in V.values()]
    if not ps:
        return None
    return tuple(round(min(p[i] for p in ps), 3) for i in range(3)) + \
        tuple(round(max(p[i] for p in ps), 3) for i in range(3))


def test_pairs(gc, dc, R, out, png=True):
    """ItemModel.afs GC contre ITEMMODEL.AFS DC, appariés par signature (objets, rayons)."""
    ga = [prs.decompress(b) for b in afs.read(rd(os.path.join(gc, 'ItemModel.afs'))).files]
    da = [prs.decompress(b) for b in afs.read(rd(os.path.join(dc, 'ITEMMODEL.AFS'))).files]
    D = collections.defaultdict(list)
    for i, b in enumerate(da):
        D[_sig_dc(b)].append(i)
    pairs = []
    for i, b in enumerate(ga):
        if not is_gj(b):
            continue
        s = _sig_gc(gj.read(b))
        if D.get(s):
            pairs.append((i, D[s].pop(0)))
    C = collections.Counter()
    C['entrées GC (GJ)'] = sum(is_gj(b) for b in ga)
    C['entrées DC'] = len(da)
    C['paires'] = len(pairs)
    uv = collections.Counter()
    for gi, di in pairs:
        conv, _ = gj2nj.convert(ga[gi])
        A = [cnk_models(x) for x in njcm_blobs(conv)]
        B = [cnk_models(x) for x in njcm_blobs(da[di])]
        for pa, pb in zip(A, B):
            if len(pa) != len(pb):
                C['parties : nombre de modèles différent'] += 1
                continue
            for (Va, Ta, xa, pla), (Vb, Tb, xb, plb) in zip(pa, pb):
                C['modèles comparés'] += 1
                ta, tb = tri_set(Va, Ta, True, 4), tri_set(Vb, Tb, True, 4)
                ua, ub = tri_set(Va, Ta, False, 4), tri_set(Vb, Tb, False, 4)
                C['triangles DC'] += sum(tb.values())
                C['triangles convertis'] += sum(ta.values())
                C['triangles communs (sans le sens)'] += sum((ua & ub).values())
                C['triangles communs (avec le sens)'] += sum((ta & tb).values())
                C['modèles : mêmes triangles'] += ua == ub
                C['modèles : même boîte englobante'] += _bbox(Va) == _bbox(Vb)
                C['sommets DC'] += len(Vb)
                C['sommets convertis'] += len(Va)
                C['modèles : même nombre de sommets'] += len(Va) == len(Vb)
                ia, ib = _poly_items(xa, pla), _poly_items(xb, plb)
                for kind in ('tiny', 'mat', 'strip'):
                    la = [x for x in ia if x[0] == kind]
                    lb = [x for x in ib if x[0] == kind]
                    if len(la) != len(lb):
                        C[kind + ' : nombre différent'] += 1
                        continue
                    for p, q in zip(la, lb):
                        C[kind + ' comparés'] += 1
                        if kind == 'tiny':
                            C['tiny : mêmes drapeaux et texture'] += p[1:] == q[1:]
                        elif kind == 'mat':
                            C['mat : même mélange'] += p[2] == q[2]
                            C['mat : même diffuse'] += p[3] == q[3]
                            C['mat DC avec ambiante ou spéculaire'] += q[1] != 17
                        else:
                            C['strip : même type'] += p[1] == q[1]
                            C['strip : mêmes drapeaux'] += p[2] == q[2]
                            C['strip : mêmes drapeaux hors 0x10 (double face)'] += (p[2] | 0x10) == (q[2] | 0x10)
                            C['strip DC avec 0x10 (double face)'] += bool(q[2] & 0x10)
                # UV par position (sommets à un seul UV des deux côtés)
                def uvs(V, T):
                    m = {}
                    for t, tri in T:
                        if t in (65, 66):
                            for v in tri:
                                m.setdefault(tuple(round(c, 4) for c in V[v[0]][0]), set()).add(v[1:3])
                    return m
                ma, mb = uvs(Va, Ta), uvs(Vb, Tb)
                for k, s in ma.items():
                    if len(s) == 1 and len(mb.get(k, ())) == 1:
                        uv['comparés'] += 1
                        uv['identiques'] += s == mb[k]
    C.update({'UV ' + k: v for k, v in uv.items()})
    R['ItemModel GC/DC'] = dict(C)
    if png:
        os.makedirs(out, exist_ok=True)
        for gi, di in pairs[:200:40] + [(p, q) for p, q in pairs if p in (45, 112)]:
            g = gj.read(ga[gi])
            conv, _ = gj2nj.convert(ga[gi])
            L = render.gj_world_triangles(g.root)
            M = render.nj_world_triangles(njcm_blobs(conv)[0])
            N = render.nj_world_triangles(njcm_blobs(da[di])[0])
            render.side_by_side(os.path.join(out, 'item%03d_gj_conv.png' % gi), L, M)
            render.side_by_side(os.path.join(out, 'item%03d_conv_dc%03d.png' % (gi, di)), M, N)


def test_png_maps(gc, out):
    """Rendu d'une section de carte GC (n.rel) et de sa conversion."""
    p = os.path.join(gc, 'Scene', 'map_forest01n.rel')
    if not os.path.exists(p):
        return
    r, roots, _ = gj.read_map_nrel(rd(p))
    L, M = [], []
    for sid, kind, k, root in roots:
        if sid != 1 or kind != 'static':
            continue
        L += render.gj_world_triangles(root)
        blob, _ = gj2nj.convert_tree(root)
        M += render.nj_world_triangles(blob)
    render.side_by_side(os.path.join(out, 'forest01_section1_gj_conv.png'), L, M, 480, 480, pitch=50)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    gc, dc, out = sys.argv[1:4]
    maps = '--no-maps' not in sys.argv
    png = '--no-png' not in sys.argv
    os.makedirs(out, exist_ok=True)
    R = {}
    test_read_convert(gc, R, maps)
    test_pairs(gc, dc, R, os.path.join(out, 'png'), png)
    if png and maps:
        test_png_maps(gc, os.path.join(out, 'png'))
    with open(os.path.join(out, 'test_gj.json'), 'w') as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    print(json.dumps(R, ensure_ascii=False, indent=1))
    bad = R['nombre d\'erreurs']
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
