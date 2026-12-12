#!/usr/bin/env python3
"""Allers-retours des lecteurs et écrivains sur les fichiers du disque DC.

Usage : python3 -I tools/convert/tests/test_roundtrip.py DOSSIER_DC [--quick] [--gc DOSSIER_GC]
DOSSIER_DC : fichiers de la piste 2 du disque DC extraits (dossier qui contient ITEMPMT.PRS,
TEXTENGLISH.PR2, les .AFS, .GSL, .BML, .NJ, .PVM). Aucune donnée n'est écrite.
--gc : ajoute les NJM du disque GC (BML et GSL), relus et réécrits dans leur format.
Chaque famille doit redonner les fichiers à l'octet ; PRS : décompression, recompression,
relecture identique.
"""
import collections
import glob
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from convert import prs, afs, gsl, bml, nj, njm, pvr, text, itempmt  # noqa


def files(d, pat):
    return sorted(glob.glob(os.path.join(d, pat)) + glob.glob(os.path.join(d, pat.lower())))


def rd(p):
    with open(p, 'rb') as f:
        return f.read()


def njm_family(d, be):
    tag, p, sz = nj.iff_chunks(d)[0][0]
    mtype = struct.unpack_from(('>' if be else '<') + 'H', d, p + 8)[0]
    if tag != 'NMDM':
        return tag
    return 'NMDM 0x%x' % mtype if mtype & ~7 else 'NMDM'


def gc_njm(gc, tally):
    """NJM du disque GC (BML seuls et BML des GSL) : relus et réécrits dans leur format."""
    def from_bml(d):
        be = bml.detect_be(d)
        for e in bml.read(d, be).entries:
            if e.name.lower().endswith('.njm'):
                yield e.payload(), be
    for p in files(gc, '*.bml') + files(gc, '*.gsl'):
        d = rd(p)
        if p.lower().endswith('.bml'):
            it = from_bml(d)
        else:
            it = (x for e in gsl.read(d) if e.name.lower().endswith('.bml') for x in from_bml(e.payload()))
        for pl, be in it:
            fam = njm_family(pl, be)
            try:
                tally('GC NJM %s (relu, réécrit)' % fam, njm.roundtrip(pl, be) == pl)
                tally('GC NJM %s : échange d\'octets aller-retour' % fam, njm.swap(njm.swap(pl, be), not be) == pl)
                if be:
                    x, _ = njm.convert(pl, True)
                    tally('GC NJM %s : converti puis relu en DC' % fam, njm.dc_roundtrip(x) == x)
            except njm.NjmError:
                tally('GC NJM non pris en charge', False)


def main():
    dc = sys.argv[1]
    gc = sys.argv[sys.argv.index('--gc') + 1] if '--gc' in sys.argv else None
    quick = '--quick' in sys.argv
    res = collections.OrderedDict()

    def tally(fam, ok):
        r = res.setdefault(fam, [0, 0])
        r[0 if ok else 1] += 1

    # PRS : tous les .PRS, et les entrées des BML (échantillon en mode rapide)
    t0 = time.time()
    ratio = []
    for p in files(dc, '*.PRS'):
        c = rd(p)
        try:
            d = prs.decompress(c)
        except prs.PRSError:
            res.setdefault('PRS illisibles (chiffrés ?)', []).append(os.path.basename(p))
            continue
        c2 = prs.compress(d)
        tally('PRS (fichiers .PRS)', prs.decompress(c2) == d)
        ratio.append(len(c2) / len(c))
    res['PRS taille recompressée / originale (moyenne)'] = round(sum(ratio) / len(ratio), 3)
    # conteneurs
    for p in files(dc, '*.AFS'):
        d = rd(p)
        tally('AFS', afs.write(afs.read(d)) == d)
    for p in files(dc, '*.GSL'):
        d = rd(p)
        tally('GSL', gsl.write(gsl.read(d, False), False) == d)
    nb = 0
    for p in files(dc, '*.BML'):
        d = rd(p)
        arc = bml.read(d, False)
        tally('BML', bml.write(arc, False) == d)
        for e in arc.entries:
            pl = e.payload()
            if e.name.lower().endswith('.njm'):
                fam = njm_family(pl, False)
                try:
                    tally('NJM %s (dans les BML)' % fam, njm.dc_roundtrip(pl) == pl)
                    tally('NJM %s : LE -> BE -> LE' % fam, njm.swap(njm.swap(pl, False), True) == pl)
                except njm.NjmError:
                    tally('NJM non pris en charge', False)
            elif pl[:4] in (b'NJCM', b'NJTL'):
                b, _ = nj.convert(pl, False)
                tally('NJ (dans les BML, LE->BE->LE)', nj.convert(b, True)[0] == pl)
            if e.tex:
                t = e.texture()
                tally('PVM (dans les BML)', pvr.write_pvm(pvr.read_pvm(t)) == t)
            if not quick or nb < 200:
                c2 = prs.compress(pl)
                tally('PRS (entrées BML)', prs.decompress(c2) == pl)
                nb += 1
    # modèles seuls
    for p in files(dc, '*.NJ'):
        d = rd(p)
        b, rep = nj.convert(d, False)
        st = rep.get('NJCM', {})
        tally('NJ (LE->BE->LE)', nj.convert(b, True)[0] == d)
        tally('NJ : pointeurs parcourus == POF0', not st.get('pointers_not_in_pof0') and not st.get('pof0_not_walked'))
    # textures
    fmt = collections.Counter()
    for p in files(dc, '*.PVM'):
        d = rd(p)
        a = pvr.read_pvm(d)
        tally('PVM', pvr.write_pvm(a) == d)
        for raw in a.textures():
            try:
                t = pvr.parse_pvrt(raw)
            except pvr.PvrError:
                fmt['non décodé (PAL4/PAL8)'] += 1
                continue
            fmt[pvr.DATA_NAMES[t.datafmt]] += 1
            tally('PVRT décodé puis réencodé', pvr.build_pvrt(t) == raw)
    res['PVRT par format'] = dict(fmt)
    # textes
    for p in files(dc, '*.PR2'):
        p3 = p[:-1] + ('3' if p.endswith('2') else '3')
        d2 = rd(p)
        d3 = rd(p3) if os.path.exists(p3) else None
        s, seed, body = text.unpack_file(d2, False)
        tally('PR2 (déchiffrement, rechiffrement)', text.pack_file(body, s, seed, False) == d2)
        name = os.path.basename(p).upper()
        if not name.startswith('TEXT'):
            continue
        ts, info = text.read_pair(d2, d3)
        c2, c3 = ts.build()
        tally('PR2 contenu (collections)', c2 == prs.decompress(body, s))
        if d3 is not None:
            tally('PR3 contenu (relocations)', c3 == info['pr3'])
    if gc:
        gc_njm(gc, tally)
    # ItemPMT
    for p in files(dc, 'ITEMPMT.PRS'):
        d = prs.decompress(rd(p))
        tally('ItemPMT V2', itempmt.build_v2(itempmt.parse(d, False)) == d)
    res['durée (s)'] = round(time.time() - t0, 1)
    bad = 0
    for k, v in res.items():
        if isinstance(v, list) and v and isinstance(v[0], str):
            print('%-50s %s' % (k, ', '.join(v)))
        elif isinstance(v, list):
            print('%-50s %5d identiques, %d différents' % (k, v[0], v[1]))
            bad += v[1]
        else:
            print('%-50s %s' % (k, v))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
