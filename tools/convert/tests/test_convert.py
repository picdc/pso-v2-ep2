#!/usr/bin/env python3
"""Conversions GC -> DC comparées aux fichiers DC de même nom.

Usage : python3 -I tools/convert/tests/test_convert.py DOSSIER_DC DOSSIER_GC BROUILLON
  DOSSIER_DC : fichiers extraits de la piste 2 du DC (voir test_roundtrip.py)
  DOSSIER_GC : disc/extract/files du disque GC
  BROUILLON  : dossier hors dépôt pour les PNG et les fichiers convertis
"""
import collections
import glob
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from convert import prs, gsl, bml, nj, njm, gvr, pvr, png, gvm2pvm, itempmt, text, auto  # noqa


def rd(p):
    with open(p, 'rb') as f:
        return f.read()


def by_lower(d, pat):
    return {os.path.basename(p).lower(): p for p in glob.glob(os.path.join(d, pat))}


def njcm(d):
    for tag, p, sz in nj.iff_chunks(d)[0]:
        if tag == 'NJCM':
            return d[p:p + sz]
    return None


def model_triangles(blob, be):
    """Liste par modèle (dans l'ordre de parcours) des triangles des bandes."""
    w = nj.CnkWalker(blob, be)
    w.walk_object(0)
    out = []
    models = sorted(k[1] for k in w.seen if isinstance(k, tuple) and k[0] == 'm')
    for m in models:
        pl = struct.unpack_from(('>' if be else '<') + 'I', blob, m + 4)[0]
        out.append(nj.strip_triangles(blob, be, pl) if pl else [])
    return out


def canon(tri, oriented):
    t, (a, b, c) = tri
    if not oriented:
        return (t,) + tuple(sorted((a, b, c)))
    r = min((a, b, c), (b, c, a), (c, a, b))
    return (t,) + r


def test_nj(dc, gc, R):
    dcf = by_lower(dc, '*.NJ')
    gcf = by_lower(gc, '*.nj')
    c = collections.Counter()
    for k in sorted(set(dcf) & set(gcf)):
        a = rd(dcf[k])
        x, rep = nj.convert(rd(gcf[k]), True)
        c['paires'] += 1
        c['identiques'] += x == a
        if len(x) == len(a):
            c['même taille'] += 1
        ta, tx = njcm(a), njcm(x)
        try:
            ma, mx = model_triangles(ta, False), model_triangles(tx, False)
        except Exception:
            c['triangles illisibles'] += 1
            continue
        if len(ma) != len(mx):
            c['nombre de modèles différent'] += 1
            continue
        c['modèles comparés'] += len(ma)
        for p, q in zip(ma, mx):
            su = collections.Counter(canon(t, False) for t in p)
            sv = collections.Counter(canon(t, False) for t in q)
            so = collections.Counter(canon(t, True) for t in p)
            sw = collections.Counter(canon(t, True) for t in q)
            c['modèles : mêmes triangles (sans le sens)'] += su == sv
            c['modèles : mêmes triangles (avec le sens)'] += so == sw
            c['triangles DC'] += len(p)
            c['triangles convertis communs (sans le sens)'] += sum((su & sv).values())
    R['NJ GC->DC'] = dict(c)


def find_gc_in_gsl(gc, gslname, entry):
    for e in gsl.read(rd(os.path.join(gc, gslname))):
        if e.name == entry:
            return e.payload()
    return None


def test_njm(dc, gc, R):
    gb = find_gc_in_gsl(gc, 'gsl_aforest01.gsl', 'bm_ene_bm3_fly_a.bml')
    db = rd(os.path.join(dc, 'BM_ENE_BM3_FLY_A.BML'))
    ga = bml.read(gb)
    da = {e.name: e for e in bml.read(db).entries}
    c = collections.Counter()
    maxpos = 0.0
    for e in ga.entries:
        if not e.name.endswith('.njm') or e.name not in da:
            continue
        g = e.payload()
        d = da[e.name].payload()
        x, rep = njm.convert(g, True)
        c['mouvements'] += 1
        c['identiques'] += x == d
        c['même taille'] += len(x) == len(d)
        cx = nj.iff_chunks(x)[0][0]
        cd = nj.iff_chunks(d)[0][0]
        mx = njm.parse(x[cx[1]:cx[1] + cx[2]], False, False)
        md = njm.parse(d[cd[1]:cd[1] + cd[2]], False, False)
        for nx, nd in zip(mx.nodes, md.nodes):
            for b in (1, 2):
                kx, kd = nx.get(b) or [], nd.get(b) or []
                if len(kx) != len(kd):
                    c['nœuds : nombre de clés différent'] += 1
                    continue
                for p, q in zip(kx, kd):
                    if b == 2:
                        c['clés d\'angle'] += 1
                        c['clés d\'angle identiques'] += tuple(p) == tuple(q)
                        c['clés d\'angle à ±1'] += max(abs(u - v) for u, v in zip(p[1:], q[1:])) <= 1
                    else:
                        c['clés de position'] += 1
                        maxpos = max(maxpos, max(abs(u - v) for u, v in zip(p[1:], q[1:])))
    c['écart max des positions'] = maxpos
    R['NJM GC->DC (bm_ene_bm3_fly_a)'] = dict(c)


def test_bml(dc, gc, out, R):
    gb = find_gc_in_gsl(gc, 'gsl_aforest01.gsl', 'bm_ene_bm3_fly_a.bml')
    log = []
    t0 = time.time()
    conv = auto.convert_bml(gb, {}, log)
    with open(os.path.join(out, 'BM_ENE_BM3_FLY_A.BML'), 'wb') as f:
        f.write(conv)
    a = bml.read(conv)
    d = bml.read(rd(os.path.join(dc, 'BM_ENE_BM3_FLY_A.BML')))
    R['BML GC->DC (bm_ene_bm3_fly_a)'] = {
        'entrées converties': len(a.entries), 'entrées DC': len(d.entries),
        'mêmes noms': [e.name for e in a.entries] == [e.name for e in d.entries],
        'taille convertie': len(conv), 'taille DC': len(rd(os.path.join(dc, 'BM_ENE_BM3_FLY_A.BML'))),
        'types': dict(collections.Counter(k for _, k, _ in log)), 'durée (s)': round(time.time() - t0, 1)}


def test_textures(dc, gc, out, R):
    res = {}
    for gname, dname in (('biri_ball.GVM', 'BIRI_BALL.PVM'), ('obj_boss2_common.GVM', 'OBJ_BOSS2_COMMON.PVM')):
        gd = rd(os.path.join(gc, gname))
        t0 = time.time()
        pv, reps = gvm2pvm.convert_gvm(gd)
        dt = time.time() - t0
        with open(os.path.join(out, dname), 'wb') as f:
            f.write(pv)
        ga = gvr.read_gvm(gd)
        da = pvr.read_pvm(rd(os.path.join(dc, dname)))
        ca = pvr.read_pvm(pv)
        pc, pd, gdp = [], [], []
        for k, (g, dr, cr) in enumerate(zip(ga.textures, da.textures(), ca.textures())):
            gw, gh, grgba = gvr.to_rgba_levels(g, max_levels=1)[0]
            dw, dh, drgba = pvr.to_rgba(pvr.parse_pvrt(dr))
            cw, ch, crgba = pvr.to_rgba(pvr.parse_pvrt(cr))
            pc.append(png.psnr(crgba, grgba))
            if (gw, gh) == (dw, dh) and reps[k]['alpha'] == 'opaque':
                pd.append(png.psnr(crgba, drgba))
                gdp.append(png.psnr(grgba, drgba))
            if k < 3:
                base = os.path.join(out, 'png', '%s_%d' % (gname[:-4], k))
                os.makedirs(os.path.dirname(base), exist_ok=True)
                png.write_png(base + '_gc.png', gw, gh, grgba)
                png.write_png(base + '_conv.png', cw, ch, crgba)
                png.write_png(base + '_dc.png', dw, dh, drgba)

        def med(v):
            v = sorted(v)
            return round(v[len(v) // 2], 1) if v else None
        res[gname] = {'textures': len(ga.textures), 'GVM octets': len(gd), 'PVM converti': len(pv),
                      'PVM DC': len(rd(os.path.join(dc, dname))), 'durée (s)': round(dt, 1),
                      'PSNR converti/GC médiane': med(pc), 'min': round(min(pc), 1),
                      'PSNR converti/DC médiane (opaques)': med(pd), 'PSNR GC/DC médiane (opaques)': med(gdp),
                      'cibles': dict(collections.Counter(r['dst'] for r in reps))}
    R['Textures GVM->PVM'] = res


def test_itempmt(dc, gc, out, R):
    g = itempmt.parse(prs.decompress(rd(os.path.join(gc, 'ItemPMT.prs'))), True)
    d = itempmt.parse(prs.decompress(rd(os.path.join(dc, 'ITEMPMT.PRS'))), False)
    ts, _ = text.read_pair(rd(os.path.join(dc, 'TEXTENGLISH.PR2')), rd(os.path.join(dc, 'TEXTENGLISH.PR3')))
    dcn = [ts.get_bytes(3, k) for k in range(ts.count(3))]
    gcn = text.gc_collections(text.load(rd(os.path.join(gc, 'TextEnglish.pr2')), True))[0]
    v2, rep = itempmt.convert_v3_to_v2(g, d, True, gcn, dcn)
    body = itempmt.build_v2(v2)
    re = itempmt.parse(body, False)
    cmp_ = itempmt.compare_v2(re, d)
    with open(os.path.join(out, 'ItemPMT.prs'), 'wb') as f:
        f.write(prs.compress(body))
    R['ItemPMT GC->DC'] = {
        'taille V2 (octets)': len(body), 'tampon DC': itempmt.DC_PMT_BUFFER, 'tient': len(body) <= 0x6800,
        'relu et réécrit identique': itempmt.build_v2(re) == body,
        'objets communs (même code)': cmp_['common'], 'communs identiques': cmp_['identical'],
        'champs qui diffèrent (nombre d\'objets)': cmp_['field_diffs'],
        'communs même nom': rep['common_same_name'], 'communs nom différent': len(rep['common_diff_name']),
        'nouveaux ids': len(rep['new_ids']), 'classes retirées (bornes DC)': len(rep['dropped']),
        'objets retirés': sum(n for _, _, n, _ in rep['dropped']),
        'portées de fin égales au DC': rep.get('range_tail_equal_dc'), 'avertissements': rep['warnings']}
    # textes : ajout des noms des nouveaux ids
    for key, gid, nid, name in rep['new_ids']:
        ts.set(3, nid, name or b'???')
    c2, c3 = ts.build()
    p2 = text.save(c2, False, 0x1234)
    ts2 = text.TextSet(text.load(p2, False), 37, text.parse_pr3(c3)[1])
    R['Texte : noms ajoutés'] = {'collection 3 avant': len(dcn), 'après': ts2.count(3),
                                 'relu identique': ts2.build() == (c2, c3),
                                 'exemple': ts2.get(3, rep['new_ids'][0][2]) if rep['new_ids'] else None}


def main():
    dc, gc, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    R = collections.OrderedDict()
    for f, args in ((test_nj, (dc, gc, R)), (test_njm, (dc, gc, R)), (test_bml, (dc, gc, out, R)),
                    (test_textures, (dc, gc, out, R)), (test_itempmt, (dc, gc, out, R))):
        t0 = time.time()
        f(*args)
        print('[%s %.1fs]' % (f.__name__, time.time() - t0), file=sys.stderr)
    for k, v in R.items():
        print('== ' + k)
        if isinstance(v, dict):
            for kk, vv in v.items():
                print('   %-45s %s' % (kk, vv))
        else:
            print('   ', v)


if __name__ == '__main__':
    main()
