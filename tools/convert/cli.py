#!/usr/bin/env python3
"""Interface commune des convertisseurs GC -> DC. Lancer avec `python3 -I tools/convert/cli.py ...`.

Commandes :
  prs-d ENTRÉE SORTIE                 décompresse un flux PRS
  prs-c ENTRÉE SORTIE                 compresse en PRS (vérifie la relecture)
  list FICHIER                        liste un AFS, une GSL, un BML, un GVM ou un PVM
  unpack FICHIER DOSSIER              extrait un AFS, une GSL ou un BML (entrées décompressées)
  conv ENTRÉE SORTIE [options]        conversion GC -> DC selon le type (.nj .gj .njm .gvm .gvr .bml
                                      .gsl .afs) ; options : --tex-mode auto|tw|vq, --mips keep|always|never,
                                      --iters N, --log FICHIER.json
  gj2nj ENTRÉE.gj SORTIE.nj           GJ (GC) -> Ninja chunk (DC) ; --uv uvn|uvh, --double-side,
                                      --ambient AARRGGBB, --no-stitch, --png CONTRÔLE.png
  gj-info FICHIER                     arbre, modèles, paramètres et primitives d'un GJ (ou d'un n.rel)
  map SCENE BASE DOSSIER              carte GC complète -> fichiers DC (n.rel, d.rel, c.rel, t.rel, r.rel,
                                      .tam, PVM, ciel) ; BASE ex. map_jungle01_00 ; --budget OCTETS
                                      (tampon d.rel de la zone), --no-direct, --no-tex, --tex-mode,
                                      --max-vertices N, --log FICHIER.json
  tex2png FICHIER DOSSIER             décode GVM/GVR/PVM/PVR (ou PRS de ceux-ci) en PNG
  itempmt GC.prs DC.prs SORTIE.prs    ItemPMT V3 -> V2 (ids, bouche-trous et champs V2 pris au DC) ;
                                      --gc-text TextEnglish.pr2 --dc-text TEXTENGLISH.PR2 (+ .pr3),
                                      --no-bounds, --report FICHIER.json
  text-dump PR2 PR3 [--col N] [--enc latin-1|shift_jis]
  text-set PR2 PR3 SORTIE2 SORTIE3 --col N (--index K | --append) --text TEXTE [--enc ...]
  text-add-names PR2 PR3 SORTIE2 SORTIE3 RAPPORT.json   ajoute les noms des nouveaux ids
                                      (rapport de `itempmt`) à la collection 3
  mlt-list FICHIER.MLT [-v]           unités d'une banque DC ; -v : entrées SOSP (F8)
  mlt-wav FICHIER.MLT DOSSIER [--bank N]   entrées SOSP -> WAV (contrôle)
  musyx-list sound.bin PsoV3.dol [--set N]  groupes, jeux de sons, effets d'un jeu
  musyx-wav sound.bin DOSSIER (--sfx ID,... | --group K)   effets GC -> WAV (contrôle)
  se-add BASE.MLT sound.bin PsoV3.dol SORTIE.MLT --set N --ids 0x4003AD00,... [--bank 3]
                                      [--pitch 0x7800] [--json CORRESPONDANCE.json]
                                      ajoute des effets GC à la fin d'une banque SOSB
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from convert import maps  # noqa
from convert import mlt, musyx, sebank, aica  # noqa
from convert import prs, afs, gsl, bml, nj, njm, gvr, pvr, gvm2pvm, png, itempmt, text, auto, gj, gj2nj  # noqa


def rd(p):
    with open(p, 'rb') as f:
        return f.read()


def wr(p, b):
    d = os.path.dirname(os.path.abspath(p))
    os.makedirs(d, exist_ok=True)
    with open(p, 'wb') as f:
        f.write(b)


def kind_of(path, data):
    ext = os.path.splitext(path)[1].lower()
    if data[:4] == b'AFS\0':
        return 'afs'
    if ext == '.gsl':
        return 'gsl'
    if ext == '.bml':
        return 'bml'
    return auto.sniff(data) or ext.lstrip('.')


def cmd_list(a):
    d = rd(a.file)
    k = kind_of(a.file, d)
    if k == 'afs':
        arc = afs.read(d)
        names = afs.name_list(arc)
        for i, b in enumerate(arc.files):
            print('%4d %8d %s' % (i, len(b), names[i] if names else ''))
    elif k == 'gsl':
        for e in gsl.read(d):
            print('%-32s %8d %d' % (e.name, len(e.data), e.dsize))
    elif k == 'bml':
        arc = bml.read(d)
        for e in arc.entries:
            print('%-32s %7d %7d tex %7d %7d +24=%d' % (e.name, len(e.data), e.dsize, len(e.tex), e.tex_dsize,
                                                        e.unk24))
    elif k == 'gvm':
        arc = gvr.read_gvm(d)
        for e, t in zip(arc.entries, arc.textures):
            print('%-28s %4dx%-4d %-7s mips=%d' % (e.get('name'), t.w, t.h, gvr.FMT_NAMES[t.fmt], t.has_mips))
    elif k == 'pvm':
        arc = pvr.read_pvm(d)
        for e, raw in zip(arc.entries, arc.textures()):
            print('%-28s %4dx%-4d %s/%s' % (e.get('name'), raw[12] | raw[13] << 8, raw[14] | raw[15] << 8,
                                            pvr.PIX_NAMES.get(raw[8]), pvr.DATA_NAMES.get(raw[9])))
    else:
        print('type non reconnu :', k)
        return 1


def cmd_unpack(a):
    d = rd(a.file)
    k = kind_of(a.file, d)
    os.makedirs(a.dir, exist_ok=True)
    if k == 'afs':
        arc = afs.read(d)
        names = afs.name_list(arc)
        for i, b in enumerate(arc.files):
            wr(os.path.join(a.dir, '%04d_%s' % (i, names[i] if names else 'entry')), b)
    elif k == 'gsl':
        for e in gsl.read(d):
            wr(os.path.join(a.dir, e.name), e.payload())
    elif k == 'bml':
        for e in bml.read(d).entries:
            wr(os.path.join(a.dir, e.name), e.payload())
            t = e.texture()
            if t:
                wr(os.path.join(a.dir, e.name + '.tex'), t)


def cmd_conv(a):
    d = rd(a.input)
    k = kind_of(a.input, d)
    opts = {'tex_mode': a.tex_mode, 'mips': a.mips, 'iters': a.iters,
            'double_names': [x for x in a.double_names.split(',') if x]}
    log = []
    if k == 'afs':
        out = auto.convert_afs(d, opts, log)
    elif k == 'gsl':
        out = auto.convert_gsl(d, opts, log)
    elif k == 'bml':
        out = auto.convert_bml(d, opts, log)
    else:
        out, kk, rep = auto.convert_blob(d, opts)
        log.append((os.path.basename(a.input), kk, rep))
    wr(a.output, out)
    kinds = {}
    for n, kk, rep in log:
        kinds[kk] = kinds.get(kk, 0) + 1
    print('%s -> %s : %d octets ; %s' % (a.input, a.output, len(out), kinds))
    if a.log:
        wr(a.log, json.dumps(log, indent=1, default=str).encode())


def _gj_opts(a):
    amb = int(a.ambient, 16) if getattr(a, 'ambient', None) else None
    return gj2nj.Opts(uv=a.uv, ambient=amb, double_side=a.double_side, stitch=not getattr(a, 'no_stitch', False))


def cmd_gj2nj(a):
    d = rd(a.input)
    if auto.sniff(d) != 'gj':
        d = prs.decompress(d)
    out, rep = gj2nj.convert(d, _gj_opts(a))
    nj.convert(out, False)      # relecture de contrôle
    wr(a.output, out)
    for k, p in enumerate(rep['parts']):
        print('bloc %d : %d objets, %d modèles, %d sommets, %d triangles en %d bandes' % (
            k, p.get('objects', 0), p.get('models', 0), p.get('vertices', 0), p.get('triangles', 0),
            p.get('strips', 0)))
    print('%s -> %s : %d octets' % (a.input, a.output, len(out)))
    if a.png:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tests'))
        import render
        g = gj.read(d)
        cn = [(p, s) for t, p, s in nj.iff_chunks(out)[0] if t == 'NJCM'][0]
        render.side_by_side(a.png, render.gj_world_triangles(g.root),
                            render.nj_world_triangles(out[cn[0]:cn[0] + cn[1]]))
        print('rendu :', a.png)


def cmd_gj_info(a):
    d = rd(a.file)
    if d[:4] not in (b'GJCM', b'GJTL') and not a.file.lower().endswith('.rel'):
        d = prs.decompress(d)
    if a.file.lower().endswith('.rel'):
        r, roots, _ = gj.read_map_nrel(d)
        print('%d entrées, %d objets, %d modèles, %d entrées indirectes' % (
            len(roots), len(r.objects), len(r.models), r.stats['map_indirect']))
        parts = []
    else:
        g = gj.read(d)
        print('textures :', g.textures)
        parts = g.parts
    for k, part in enumerate(parts):
        r = part.reader
        print('bloc %d : %d objets, %d modèles' % (k, len(r.objects), len(r.models)))
        for o in gj.walk(part.root):
            md = o.model
            line = '  objet 0x%05x drapeaux 0x%02x' % (o.off, o.flags)
            if md is not None:
                arrs = ' '.join('%s:%d' % (gj.ATTR_NAMES.get(x, x), v.count) for x, v in md.arrays.items())
                line += ' modèle 0x%05x [%s] opaques %d transparents %d rayon %.3f' % (
                    md.off, arrs, len(md.opaque), len(md.trans), md.radius)
            print(line)
            if md is not None and a.verbose:
                for me in md.opaque + md.trans:
                    ps = ' '.join('%s=%x' % (gj.PARAM_NAMES.get(t, t), v) for t, v in me.params)
                    pr = ' '.join('%s:%d' % (gj.PRIM_NAMES[kd], len(vs)) for kd, vs in me.prims)
                    print('    maillage : %s | %s' % (ps, pr))


def _textures_of(d):
    k = auto.sniff(d)
    if k is None:
        try:
            d = prs.decompress(d)
            k = auto.sniff(d)
        except prs.PRSError:
            pass
    if k == 'gvm':
        arc = gvr.read_gvm(d)
        for e, t in zip(arc.entries, arc.textures):
            w, h, rgba = gvr.to_rgba_levels(t, max_levels=1)[0]
            yield e.get('name', 'tex'), w, h, rgba
    elif k == 'gvr':
        t = gvr.read_gvr(d)
        w, h, rgba = gvr.to_rgba_levels(t, max_levels=1)[0]
        yield 'tex', w, h, rgba
    elif k == 'pvm':
        arc = pvr.read_pvm(d)
        for e, raw in zip(arc.entries, arc.textures()):
            try:
                w, h, rgba = pvr.to_rgba(pvr.parse_pvrt(raw))
            except pvr.PvrError as ex:
                print('  %s : %s' % (e.get('name'), ex))
                continue
            yield e.get('name', 'tex'), w, h, rgba
    elif k == 'pvr':
        p = d.find(b'PVRT')
        w, h, rgba = pvr.to_rgba(pvr.parse_pvrt(d[p:]))
        yield 'tex', w, h, rgba
    else:
        raise SystemExit('pas une texture reconnue')


def cmd_map(a):
    o = maps.Opts(direct=not a.no_direct, max_vertices=a.max_vertices,
                  direct_budget=int(a.budget, 0) if a.budget else None,
                  split_floor=[float(x) for x in a.split_floor.split(',')] if a.split_floor else None,
                  share_models=not getattr(a, 'no_share', False),
                  view_max=getattr(a, 'view_max', None),
                  split_big=[int(x) for x in a.split_big.split(',')] if getattr(a, 'split_big', None) else None,
                  split_direct=[int(x) for x in a.split_direct.split(',')] if getattr(a, 'split_direct', None) else None)
    rep = maps.convert_map(a.scene, a.base, a.outdir, opts=o, textures=not a.no_tex, tex_mode=a.tex_mode)
    n = rep.get('n_rel', {})
    print('sections %s, statiques n.rel %s, d.rel %s, animés %s, compilation directe estimée %s octets'
          % (n.get('sections'), n.get('n_statics'), n.get('d_statics'), n.get('anims'),
             n.get('direct_compile_estimate')))
    if a.log:
        with open(a.log, 'w') as f:
            json.dump(rep, f, indent=1, ensure_ascii=False, default=str)


def cmd_tex2png(a):
    os.makedirs(a.dir, exist_ok=True)
    for k, (name, w, h, rgba) in enumerate(_textures_of(rd(a.file))):
        p = os.path.join(a.dir, '%03d_%s.png' % (k, name))
        png.write_png(p, w, h, rgba)
        print(p, w, h)


def _names_dc(pr2, pr3):
    ts, _ = text.read_pair(rd(pr2), rd(pr3) if pr3 else None)
    return [ts.get_bytes(3, k) if ts.is_ptr[3][k] else None for k in range(ts.count(3))]


def cmd_itempmt(a):
    gc = itempmt.parse(prs.decompress(rd(a.gc)), True)
    dc = itempmt.parse(prs.decompress(rd(a.dc)), False)
    gcn = dcn = None
    if a.gc_text:
        gcn = text.gc_collections(text.load(rd(a.gc_text), True))[0]
    if a.dc_text:
        dcn = _names_dc(a.dc_text, a.dc_text[:-1] + ('3' if a.dc_text.endswith('2') else '3'))
    v2, rep = itempmt.convert_v3_to_v2(gc, dc, not a.no_bounds, gcn, dcn)
    body = itempmt.build_v2(v2)
    rep['size'] = len(body)
    rep['buffer'] = itempmt.DC_PMT_BUFFER
    rep['fits_buffer'] = len(body) <= itempmt.DC_PMT_BUFFER
    rep['compare_with_dc'] = itempmt.compare_v2(v2, dc)
    wr(a.output, prs.compress(body))
    print('ItemPMT V2 : %d octets décompressés (tampon DC 0x%X : %s) ; %d nouveaux ids ; %d classes retirées'
          % (len(body), itempmt.DC_PMT_BUFFER, 'tient' if rep['fits_buffer'] else 'NE TIENT PAS',
             len(rep['new_ids']), len(rep['dropped'])))
    for w in rep['warnings']:
        print('  ' + w)
    if a.report:
        def enc(o):
            return o.decode('latin-1') if isinstance(o, bytes) else str(o)
        wr(a.report, json.dumps(rep, indent=1, default=enc).encode())


def cmd_text_dump(a):
    ts, info = text.read_pair(rd(a.pr2), rd(a.pr3) if a.pr3 else None)
    cols = [a.col] if a.col is not None else range(ts.n)
    for c in cols:
        for k in range(ts.count(c)):
            if ts.is_ptr[c][k]:
                print('%d\t%d\t%s' % (c, k, ts.get(c, k, a.enc).replace('\n', '\\n')))
            else:
                print('%d\t%d\t<valeur 0x%X>' % (c, k, ts.collections[c][k]))


def cmd_text_set(a):
    ts, info = text.read_pair(rd(a.pr2), rd(a.pr3))
    if a.append:
        k = ts.append(a.col, a.text, a.enc)
    else:
        k = a.index
        ts.set(a.col, k, a.text, a.enc)
    p2, p3 = text.write_pair(ts, info['seed_pr2'], info['seed_pr3'])
    wr(a.out2, p2)
    wr(a.out3, p3)
    print('collection %d, entrée %d : %r' % (a.col, k, ts.get(a.col, k, a.enc)))


def cmd_text_add_names(a):
    ts, info = text.read_pair(rd(a.pr2), rd(a.pr3))
    rep = json.loads(rd(a.report))
    n = 0
    for key, gid, nid, name in rep['new_ids']:
        ts.set(3, nid, name if name else '???', 'latin-1')
        n += 1
    p2, p3 = text.write_pair(ts, info['seed_pr2'], info['seed_pr3'])
    wr(a.out2, p2)
    wr(a.out3, p3)
    print('%d noms ajoutés ; collection 3 : %d entrées' % (n, ts.count(3)))


def cmd_mlt_list(a):
    m = mlt.parse(rd(a.file))
    for u in m.units:
        extra = ''
        if u.sosb:
            extra = ' entrées %d, échantillons %d' % (len(u.sosb.entries), len(u.sosb.chunks))
        print('%-4s %d  AICA %#08x +%#07x  fichier %#09x +%#07x%s' % (
            u.tag, u.bank, u.aica_addr, u.aica_size, u.file_off & 0xFFFFFFFF, u.file_size & 0xFFFFFFFF,
            extra))
        if a.verbose and u.sosb:
            for i, e in enumerate(u.sosb.entries):
                if e.chunk is None:
                    print('   %#07x  (vide)' % ((u.bank << 16) | i))
                    continue
                print('   %#07x  éch. %3d  %s  %6d éch.  %7.1f Hz  boucle %s' % (
                    (u.bank << 16) | i, e.chunk, ('PCM16', 'PCM8', 'ADPCM', '?')[e.fmt], e.lea, e.rate,
                    '%d-%d' % (e.lsa, e.lea) if e.loop else 'non'))
    print('fin AICA %#x (RAM son : %#x)' % (mlt.aica_end(m), mlt.AICA_RAM))


def cmd_mlt_wav(a):
    m = mlt.parse(rd(a.file))
    os.makedirs(a.dir, exist_ok=True)
    n = 0
    for u in m.units:
        if not u.sosb or (a.bank is not None and u.bank != a.bank):
            continue
        for i, e in enumerate(u.sosb.entries):
            if e.chunk is None:
                continue
            pcm, rate = u.sosb.decode(i)
            aica.write_wav(os.path.join(a.dir, 'b%d_%03d.wav' % (u.bank, i)), pcm, round(rate))
            n += 1
    print('%d WAV' % n)


def cmd_musyx_list(a):
    groups = musyx.read_sound_bin(rd(a.soundbin))
    gt = musyx.GameTables(rd(a.dol))
    if a.set is None:
        for g in groups:
            ids = sorted(g.sfx)
            print('groupe %2d (id %2d) : %3d effets %s, %3d échantillons, %d macros' % (
                g.index, g.id, len(ids), '%d..%d' % (ids[0], ids[-1]) if ids else '', len(g.samples),
                len(g.macros)))
        print('banques fixes :', gt.fixed)
        for i, gl in enumerate(gt.set_groups):
            zones = [z for z, s in enumerate(gt.area_set) if s == i]
            print('jeu %2d : groupes %s, zones %s, banque 3 %s, banque 4 %s' % (
                i, gl, zones, gt.per_set[3][i], gt.per_set[4][i]))
        return
    for bank in (0, 1, 2, 3, 4, 5, 6):
        r = gt.bank_range(bank, a.set)
        if not r:
            continue
        for num in range(r[1] - r[0] + 1):
            sid = r[0] + num
            res = musyx.resolve(groups, sid)
            if not res or not res[2]:
                print('%#07x  MusyX %4d  (sans échantillon)' % ((bank << 16) | num, sid))
                continue
            g, s, samps, ops = res
            sm = g.samples[samps[0]]
            print('%#07x  MusyX %4d  groupe %2d  macro %4d  éch. %4d  %5d Hz  %6d éch. (%.3f s)%s' % (
                (bank << 16) | num, sid, g.index, s.macro, samps[0], sm.rate, sm.nsamples,
                sm.nsamples / sm.rate, '  boucle' if sm.loop_len else ''))


def cmd_musyx_wav(a):
    groups = musyx.read_sound_bin(rd(a.soundbin))
    os.makedirs(a.dir, exist_ok=True)
    if a.sfx:
        ids = [int(x, 0) for x in a.sfx.split(',')]
    else:
        ids = sorted(groups[a.group].sfx)
    n = 0
    for sid in ids:
        try:
            pcm, rate, info = sebank.gc_sfx_pcm(groups, sid)
        except KeyError:
            continue
        aica.write_wav(os.path.join(a.dir, 'sfx_%04d.wav' % sid), pcm, round(rate))
        n += 1
    print('%d WAV' % n)


def cmd_se_add(a):
    m = mlt.parse(rd(a.base))
    groups = musyx.read_sound_bin(rd(a.soundbin))
    gt = musyx.GameTables(rd(a.dol))
    ids = [int(x, 0) for x in a.ids.split(',')]
    rows = sebank.add_gc_sounds(m, a.bank, groups, gt, ids, a.set, pitch=int(a.pitch, 0))
    out = mlt.build(m)
    mlt.parse(out)  # relecture
    wr(a.output, out)
    end = mlt.aica_end(m)
    for r in rows:
        print('GC %s -> MusyX %d -> DC %s  (%d éch. à %.0f Hz, %d octets)' % (
            r['game_id'], r['sfx'], r['dc_id'], r['dc_samples'], r['dc_rate'], r['dc_bytes']))
    print('%s : %d octets ; fin AICA %#x (RAM son %#x : %s)' % (
        a.output, len(out), end, mlt.AICA_RAM, 'tient' if end <= mlt.AICA_RAM else 'DÉPASSE'))
    if a.json:
        wr(a.json, json.dumps({'base': os.path.basename(a.base), 'bank': a.bank, 'set': a.set,
                               'aica_end': end, 'sounds': rows}, indent=1).encode())
    if end > mlt.AICA_RAM:
        raise SystemExit(1)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Convertisseurs PSO GC -> DC')
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('prs-d')
    p.add_argument('input')
    p.add_argument('output')
    p = sp.add_parser('prs-c')
    p.add_argument('input')
    p.add_argument('output')
    p = sp.add_parser('list')
    p.add_argument('file')
    p = sp.add_parser('unpack')
    p.add_argument('file')
    p.add_argument('dir')
    p = sp.add_parser('conv')
    p.add_argument('input')
    p.add_argument('output')
    p.add_argument('--tex-mode', default='auto', choices=['auto', 'tw', 'vq'])
    p.add_argument('--mips', default='keep', choices=['keep', 'always', 'never'])
    p.add_argument('--iters', type=int, default=12)
    p.add_argument('--double-names', default='', help='BML : modèles à deux faces, morceaux de nom séparés par des virgules')
    p.add_argument('--log')
    p = sp.add_parser('gj2nj')
    p.add_argument('input')
    p.add_argument('output')
    p.add_argument('--uv', default='uvn', choices=['uvn', 'uvh'])
    p.add_argument('--double-side', action='store_true')
    p.add_argument('--ambient')
    p.add_argument('--no-stitch', action='store_true')
    p.add_argument('--png')
    p = sp.add_parser('gj-info')
    p.add_argument('file')
    p.add_argument('-v', '--verbose', action='store_true')
    p = sp.add_parser('map')
    p.add_argument('scene')
    p.add_argument('base')
    p.add_argument('outdir')
    p.add_argument('--budget')
    p.add_argument('--no-share', action='store_true', help='un modèle par objet, sans partage (avant la phase 198)')
    p.add_argument('--no-direct', action='store_true')
    p.add_argument('--no-tex', action='store_true')
    p.add_argument('--tex-mode', default='auto')
    p.add_argument('--max-vertices', type=int, default=maps.VERTEX_LIMIT)
    p.add_argument('--split-floor', help='ARÊTE,YBAS,YHAUT : recoupe les grands triangles du sol')
    p.add_argument('--view-max', type=float, help='distance de vue maximale de la carte')
    p.add_argument('--split-direct', help='SEUIL,TAILLE : la même découpe pour les objets compilés de d.rel')
    p.add_argument('--split-big', help='SEUIL,TAILLE : découpe les grands objets fixes de n.rel (points de bande)')
    p.add_argument('--log')
    p = sp.add_parser('tex2png')
    p.add_argument('file')
    p.add_argument('dir')
    p = sp.add_parser('itempmt')
    p.add_argument('gc')
    p.add_argument('dc')
    p.add_argument('output')
    p.add_argument('--gc-text')
    p.add_argument('--dc-text')
    p.add_argument('--no-bounds', action='store_true')
    p.add_argument('--report')
    p = sp.add_parser('text-dump')
    p.add_argument('pr2')
    p.add_argument('pr3', nargs='?')
    p.add_argument('--col', type=int)
    p.add_argument('--enc', default='latin-1')
    p = sp.add_parser('text-set')
    for n in ('pr2', 'pr3', 'out2', 'out3'):
        p.add_argument(n)
    p.add_argument('--col', type=int, required=True)
    p.add_argument('--index', type=int)
    p.add_argument('--append', action='store_true')
    p.add_argument('--text', required=True)
    p.add_argument('--enc', default='latin-1')
    p = sp.add_parser('text-add-names')
    for n in ('pr2', 'pr3', 'out2', 'out3', 'report'):
        p.add_argument(n)
    p = sp.add_parser('mlt-list')
    p.add_argument('file')
    p.add_argument('-v', '--verbose', action='store_true')
    p = sp.add_parser('mlt-wav')
    p.add_argument('file')
    p.add_argument('dir')
    p.add_argument('--bank', type=int)
    p = sp.add_parser('musyx-list')
    p.add_argument('soundbin')
    p.add_argument('dol')
    p.add_argument('--set', type=int)
    p = sp.add_parser('musyx-wav')
    p.add_argument('soundbin')
    p.add_argument('dir')
    p.add_argument('--sfx')
    p.add_argument('--group', type=int)
    p = sp.add_parser('se-add')
    for n in ('base', 'soundbin', 'dol', 'output'):
        p.add_argument(n)
    p.add_argument('--set', type=int, required=True)
    p.add_argument('--ids', required=True)
    p.add_argument('--bank', type=int, default=3)
    p.add_argument('--pitch', default='0x7800')
    p.add_argument('--json')
    a = ap.parse_args(argv)
    if a.cmd == 'prs-d':
        wr(a.output, prs.decompress(rd(a.input)))
    elif a.cmd == 'prs-c':
        src = rd(a.input)
        c = prs.compress(src)
        if prs.decompress(c) != src:
            raise SystemExit('ERREUR : la relecture diffère')
        wr(a.output, c)
        print('%d -> %d octets (relu identique)' % (len(src), len(c)))
    else:
        return {'list': cmd_list, 'unpack': cmd_unpack, 'conv': cmd_conv, 'tex2png': cmd_tex2png,
                'gj2nj': cmd_gj2nj, 'gj-info': cmd_gj_info, 'map': cmd_map,
                'itempmt': cmd_itempmt, 'text-dump': cmd_text_dump, 'text-set': cmd_text_set,
                'text-add-names': cmd_text_add_names, 'mlt-list': cmd_mlt_list, 'mlt-wav': cmd_mlt_wav,
                'musyx-list': cmd_musyx_list, 'musyx-wav': cmd_musyx_wav, 'se-add': cmd_se_add}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main())
