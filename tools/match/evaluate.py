"""Control of the GC<->DC matcher with the pso-gc names placed in EU (chantier M2).

python3 -I tools/match/evaluate.py [analysis/gc-dc-match.tsv] [--sample N --seed S]

Truth (partial): analysis/pso-gc-us-vers-eu.tsv, rows placed with the same size.
A pso-gc name is "evaluable" when its class (or, for a free function, its exact name) exists on
the DC side. Rules (inherited methods allowed):
  __ct__<C>         DC name <C>_ctor (same class)
  __dt__<C>         DC name <C>_dtor, or the DC slot 0 of <C>'s vtable
  <C>__vtN          the DC function is one of the slots of <C>'s DC vtable (own or inherited)
  <m>__<C>F...      the DC function belongs to <C>, an ancestor or a descendant of <C>
  free name         same DC name
Prints precision and recall per method, the errors, and an optional random sample (fixed seed)
for the manual review.
"""
import argparse
import collections
import csv
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
AN = os.path.join(ROOT, 'analysis')
DCROOT = os.path.realpath(os.path.join(ROOT, '..', 'pso-v2-decomp'))


def parse_psogc(n):
    m = re.match(r'^__(ct|dt)__(\d+)(\w+)$', n)
    if m:
        k = int(m.group(2))
        return m.group(3)[:k], m.group(1) + 'or'
    m = re.match(r'^(\w+?)__vt(\d+)$', n)
    if m:
        return m.group(1), 'vt%s' % m.group(2)
    m = re.match(r'^(\w+?)__(\d+)(\w+)$', n)
    if m and not m.group(1).startswith('__'):
        k = int(m.group(2))
        return m.group(3)[:k], 'm:' + m.group(1)
    if '__' in n:
        return None, None
    return None, n


def load_dc(exe_u32=None):
    import struct
    with open(os.path.join(DCROOT, 'build/disc/dp_address.dec'), 'rb') as f:
        raw = f.read()

    def u32(a):
        return struct.unpack_from('<I', raw, a - 0x8C010000)[0]

    nm = {}
    with open(os.path.join(DCROOT, 'symbols/vtables.csv')) as f:
        for r in csv.DictReader(f):
            nm[int(r['vtable'], 16)] = int(r['n_methods'])
    cls_vt, parent = {}, {}
    vt_cls = {}
    with open(os.path.join(DCROOT, 'symbols/class-hierarchy.csv')) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        vt_cls[int(r['vtable'], 16)] = r['class']
    for r in rows:
        va = int(r['vtable'], 16)
        c = r['class']
        if c and c not in cls_vt:
            cls_vt[c] = [u32(va + 8 + 4 * k) for k in range(nm.get(va, 0))]
            p = r['parent_vtable']
            parent[c] = vt_cls.get(int(p, 16)) if p else None
    mclass = {}
    with open(os.path.join(DCROOT, 'symbols/method-names.csv')) as f:
        for r in csv.DictReader(f):
            if r['class']:
                mclass[int(r['address'], 16)] = r['class']
    names = {}
    with open(os.path.join(DCROOT, 'symbols/functions.csv')) as f:
        for r in csv.DictReader(f):
            names[int(r['address'], 16)] = r['name']
    return cls_vt, parent, mclass, names


def load_gc_vtables():
    import struct
    with open(os.path.join(ROOT, 'disc/extract/files/PsoV3.dol'), 'rb') as f:
        raw = f.read()
    offs = struct.unpack('>18I', raw[0:72])
    addrs = struct.unpack('>18I', raw[72:144])
    sizes = struct.unpack('>18I', raw[144:216])

    def u32(a):
        for o, b, s in zip(offs, addrs, sizes):
            if s and b <= a < b + s:
                return struct.unpack_from('>I', raw, o + a - b)[0]
        return None
    out = {}
    with open(os.path.join(AN, 'gc-vtables.tsv')) as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['classe']:
                va = int(r['vtable'], 16)
                out.setdefault(r['classe'], set()).update(u32(va + 8 + 4 * k) for k in range(int(r['slots'])))
    return out


def ancestors(c, parent):
    out = []
    while c and c not in out:
        out.append(c)
        c = parent.get(c)
    return out


def dc_class_of(d, name, mclass, classes):
    if d in mclass:
        return mclass[d]
    parts = name.split('_')
    for k in range(len(parts) - 1, 0, -1):
        p = '_'.join(parts[:k])
        if p in classes:
            return p
    return None


def judge(cls, kind, d, cls_vt, parent, mclass, names, in_gc_vtable=True):
    """True / False, or None if not evaluable."""
    dn = names.get(d, '')
    if cls is None:
        if kind is None or kind not in set(names.values()):
            return None
        return dn == kind
    if cls not in cls_vt:
        return None
    if kind == 'ctor':
        return dn == cls + '_ctor'
    if kind == 'dtor':
        return dn == cls + '_dtor' or (cls_vt[cls] and cls_vt[cls][0] == d)
    if kind.startswith('vt'):
        if d in cls_vt[cls]:
            return True
        if in_gc_vtable:
            return False
        # pso-gc also names vtN the pointers of the tables that follow a vtable (states...)
    dc = dc_class_of(d, dn, mclass, cls_vt)
    if dc is None:
        return False
    return cls in ancestors(dc, parent) or dc in ancestors(cls, parent)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('match', nargs='?', default=os.path.join(AN, 'gc-dc-match.tsv'))
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--errors', type=int, default=30)
    a = ap.parse_args()
    cls_vt, parent, mclass, names = load_dc()
    gc_vt = load_gc_vtables()
    truth = {}
    with open(os.path.join(AN, 'pso-gc-us-vers-eu.tsv')) as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['eu_addr'] and ('taille' in r['methode'] and 'differente' not in r['methode']
                                 or r['methode'] == 'identique'):
                truth[int(r['eu_addr'], 16)] = r['name']
    with open(a.match) as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    match = {int(r['gc_addr'], 16): r for r in rows}
    stat = collections.defaultdict(collections.Counter)
    errs = []
    evaluable = 0
    for g, n in truth.items():
        cls, kind = parse_psogc(n)
        # evaluable if some DC function could satisfy the rule
        if cls is None:
            ev = kind is not None and kind in set(names.values())
        else:
            ev = cls in cls_vt
        if not ev:
            continue
        evaluable += 1
        if g not in match:
            stat['(non apparie)']['absent'] += 1
            continue
        r = match[g]
        ok = judge(cls, kind, int(r['dc_addr'], 16), cls_vt, parent, mclass, names,
                   g in gc_vt.get(cls, ()))
        stat[r['methode']][ok] += 1
        stat['total'][ok] += 1
        if ok is False:
            errs.append((r['methode'], r['gc_addr'], n, r['dc_name'], r['score']))
    print('noms pso-gc places (taille egale): %d ; evaluables cote DC: %d' % (len(truth), evaluable))
    for k in sorted(stat):
        c = stat[k]
        if k == '(non apparie)':
            print('  non apparies: %d' % c['absent'])
            continue
        t = c[True] + c[False]
        print('  %-10s justes %5d  fausses %4d  precision %.1f %%' % (k, c[True], c[False], 100 * c[True] / max(1, t)))
    tot = stat['total']
    print('rappel sur les evaluables: %d / %d = %.1f %%' % (tot[True], evaluable, 100 * tot[True] / max(1, evaluable)))
    for e in errs[:a.errors]:
        print('  FAUX', *e)
    named = len(rows)
    print('fonctions GC appariees: %d' % named)
    if a.sample:
        rnd = random.Random(a.seed)
        pick = rnd.sample(sorted(match), a.sample)
        print('echantillon (graine %d):' % a.seed)
        for g in pick:
            r = match[g]
            print('  %s %s %s %s %s %s' % (r['gc_addr'], r['gc_size'], r['dc_addr'], r['dc_size'], r['dc_name'], r['methode']))


if __name__ == '__main__':
    main()
