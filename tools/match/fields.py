"""GC<->DC field table (chantier M3). See docs/06-appariement-gc-dc.md.

python3 -I tools/match/fields.py [--match analysis/gc-dc-match.tsv]

For each matched pair (GC function, DC function) whose DC function is a method of a known class
('this' = r3 on GC, r4 on DC), the accesses this+off (load, store, float load/store, address
taken; access size) are listed in instruction order on both sides and aligned (difflib on the
kind+size tokens). Each aligned pair votes gc_off -> dc_off. A vote is credited to the DC class
that owns dc_off (symbols/class-fields.csv, along the DC inheritance chain).

Outputs:
  analysis/gc-dc-fields.tsv          class, gc_off, dc_off, size, dc_name, n_acces, n_fonctions,
                                     part (share of the votes), confiance
  analysis/gc-dc-fields-gc-seuls.tsv GC offsets accessed in the methods of a class, with no DC
                                     counterpart (candidates for fields added on GC)
"""
import argparse
import collections
import csv
import difflib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gcfeat  # noqa: E402
import dcfeat  # noqa: E402
import evaluate  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
AN = os.path.join(ROOT, 'analysis')
DCROOT = evaluate.DCROOT

PRIORITY = ['TObject', 'TObjBase', 'TObjColli', 'TObjMotion', 'TObjAction', 'TObjEnemy',
            'TObjEneDD_ST', 'TObjEneDD_Damage', 'TObjNpcMale', 'TObjEnemyCustom', 'TObjEnePackBase',
            'TWindowBase', 'TWindowSimpleStatus', 'TWindowMessage', 'TWindowMessageQuest',
            'TWindowMeseta', 'TShopWindowBase']


def load_fields():
    fields = collections.defaultdict(list)  # class -> [(off, size, name, type)]
    with open(os.path.join(DCROOT, 'symbols/class-fields.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            try:
                fields[r['class']].append((int(r['offset'], 16), int(r['size'], 16), r['name'], r['type']))
            except ValueError:
                continue
    names = {}
    with open(os.path.join(DCROOT, 'symbols/field-names.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            try:
                names[(r['class'], int(r['offset'], 16))] = r['name']
            except ValueError:
                continue
    return fields, names


def this_class(d, dname, mclass, ctor_of, classes):
    if d in ctor_of:
        return ctor_of[d]
    return evaluate.dc_class_of(d, dname, mclass, classes)


def align(ga, da):
    """Pairs (gc access, dc access) from the aligned kind+size token sequences."""
    gt = ['%s%d' % (k, s) for k, s, o in ga]
    dt = ['%s%d' % (k, s) for k, s, o in da]
    out = []
    sm = difflib.SequenceMatcher(None, gt, dt, autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            out.append((ga[i + k], da[j + k]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--match', default=os.path.join(AN, 'gc-dc-match.tsv'))
    ap.add_argument('--out', default=os.path.join(AN, 'gc-dc-fields.tsv'))
    ap.add_argument('--out-gc', default=os.path.join(AN, 'gc-dc-fields-gc-seuls.tsv'))
    a = ap.parse_args()
    dol, gfuncs, gfe = gcfeat.load(os.path.join(ROOT, 'disc/extract/files/PsoV3.dol'),
                                   os.path.join(AN, 'gc-functions.tsv'))
    exe, dfuncs, dfe = dcfeat.load(os.path.join(DCROOT, 'build/disc/dp_address.dec'),
                                   os.path.join(DCROOT, 'symbols/functions.csv'))
    cls_vt, parent, mclass, dnames = evaluate.load_dc()
    ctor_of = {}
    with open(os.path.join(DCROOT, 'symbols/class-hierarchy.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            for x in (r['ctor'] or '').split(';') + [r['dtor'] or '']:
                if x and r['class']:
                    ctor_of.setdefault(int(x, 16), r['class'])
    fields, fnames = load_fields()

    # first offset of the own fields of each DC class (class-fields.csv)
    start = {c: min(fo for fo, fs, fn, ft in fl) for c, fl in fields.items() if fl}

    def owner(c, off):
        """DC class of the chain of c whose own fields start at or below off (deepest first);
        field (off, size, name) covering off in that class, if any."""
        chain = evaluate.ancestors(c, parent)
        own = chain[-1]
        for x in chain:
            if x in start and start[x] <= off:
                own = x
                break
        for fo, fs, fn, ft in fields.get(own, ()):
            if fo <= off < fo + max(fs, 1):
                return own, (fo, fs, fnames.get((own, fo), fn))
        return own, None

    with open(a.match, encoding='utf-8') as f:
        pairs = [(int(r['gc_addr'], 16), int(r['dc_addr'], 16)) for r in csv.DictReader(f, delimiter='\t')]
    work = []
    for g, d in pairs:
        if g not in gfe or d not in dfe:
            continue
        c = this_class(d, dnames.get(d, ''), mclass, ctor_of, cls_vt)
        if not c:
            continue
        ga = [x for x in gfe[g]['acc'] if 0 <= x[2] < 0x4000]
        da = [x for x in dfe[d]['acc'] if 0 <= x[2] < 0x4000]
        if ga and da:
            work.append((g, d, c, ga, da))

    def predictor(rows):
        known = collections.defaultdict(list)
        for r in rows:
            if r[8] in ('haute', 'moyenne'):
                known[r[0]].append((r[1], r[2]))
        cache = {}

        def table(c):
            if c not in cache:
                t = []
                for x in evaluate.ancestors(c, parent):
                    t += known.get(x, [])
                cache[c] = sorted(t)
            return cache[c]

        def pred(c, go):
            t = table(c)
            best = None
            for g0, d0 in t:
                if g0 <= go:
                    best = (g0, d0)
                else:
                    break
            return None if best is None else best[1] + go - best[0]
        return pred

    def align_dp(c, ga, da, pred):
        n, m = len(ga), len(da)
        if n * m > 60000:
            return align(ga, da)
        pv = [pred(c, o) for k, sz, o in ga]
        F = [[0.0] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            gk, gs, go = ga[i - 1]
            p = pv[i - 1]
            Fi, Fp = F[i], F[i - 1]
            for j in range(1, m + 1):
                dk, ds, do = da[j - 1]
                best = Fp[j] if Fp[j] > Fi[j - 1] else Fi[j - 1]
                if gk == dk and gs == ds:
                    sc = 1.0
                    if p is not None:
                        sc += 2.0 if do == p else (0.3 if abs(do - p) <= 8 else -0.7)
                    if Fp[j - 1] + sc > best:
                        best = Fp[j - 1] + sc
                Fi[j] = best
        out = []
        i, j = n, m
        while i > 0 and j > 0:
            gk, gs, go = ga[i - 1]
            dk, ds, do = da[j - 1]
            if gk == dk and gs == ds:
                p = pv[i - 1]
                sc = 1.0
                if p is not None:
                    sc += 2.0 if do == p else (0.3 if abs(do - p) <= 8 else -0.7)
                if sc > 0 and F[i][j] == F[i - 1][j - 1] + sc:
                    out.append((ga[i - 1], da[j - 1]))
                    i, j = i - 1, j - 1
                    continue
            if F[i][j] == F[i - 1][j]:
                i -= 1
            else:
                j -= 1
        return out[::-1]

    def build(pred):
        votes = collections.defaultdict(collections.Counter)    # (owner, goff) -> Counter(doff)
        funcs = collections.defaultdict(set)
        sizes = collections.defaultdict(collections.Counter)
        for g, d, c, ga, da in work:
            al = align(ga, da) if pred is None else align_dp(c, ga, da, pred)
            for (gk, gs, go), (dk, ds, do) in al:
                if gk == 'A':
                    continue
                own, fld = owner(c, do)
                key = (own, go)
                votes[key][do] += 1
                funcs[key + (do,)].add(g)
                sizes[key + (do,)][gs] += 1
        rows = []
        for (own, go), cnt in votes.items():
            do, n = cnt.most_common(1)[0]
            tot = sum(cnt.values())
            nf = len(funcs[(own, go, do)])
            share = n / tot
            if nf >= 3 and share >= 0.75:
                conf = 'haute'
            elif nf >= 2 and share >= 0.6:
                conf = 'moyenne'
            else:
                conf = 'basse'
            _, fld = owner(own, do)
            name = ''
            if fld:
                fo, fs, fn = fld
                name = fn if fo == do else '%s+0x%X' % (fn, do - fo)
            sz = sizes[(own, go, do)].most_common(1)[0][0]
            rows.append((own, go, do, sz, name, n, nf, share, conf))
        rows.sort(key=lambda r: (r[0], r[1]))
        # coherence: inside one class, the GC -> DC map keeps the order of the fields. The
        # heaviest chain increasing on both offsets (weight: functions x share) is kept; the
        # other rows are marked 'basse (incoherent)'.
        byown = collections.defaultdict(list)
        for k, r in enumerate(rows):
            byown[r[0]].append(k)
        bad = set()
        for own, ks in byown.items():
            ks = sorted(ks, key=lambda k: (rows[k][1], rows[k][2]))
            wt = [rows[k][6] * rows[k][7] for k in ks]
            best = list(wt)
            prev = [-1] * len(ks)
            for i in range(len(ks)):
                ri = rows[ks[i]]
                for j in range(i):
                    rj = rows[ks[j]]
                    if rj[1] < ri[1] and rj[2] < ri[2] and best[j] + wt[i] > best[i]:
                        best[i] = best[j] + wt[i]
                        prev[i] = j
            keep = set()
            if ks:
                i = max(range(len(ks)), key=lambda x: best[x])
                while i >= 0:
                    keep.add(ks[i])
                    i = prev[i]
            bad |= set(ks) - keep
        return [r[:8] + ('basse (incoherent)',) if k in bad else r for k, r in enumerate(rows)]

    # pass 0: plain alignment; passes 1-2: alignment guided by the map of the previous pass
    rows = build(None)
    for it in range(2):
        rows = build(predictor(rows))
    npairs = len(work)
    gc_seen = collections.defaultdict(collections.Counter)  # this class -> goff -> accesses
    gc_size = collections.defaultdict(collections.Counter)
    for g, d, c, ga, da in work:
        for k, sz, o in ga:
            if k != 'A':
                gc_seen[c][o] += 1
                gc_size[o][sz] += 1
    # constant delta: between two confident rows of a class with the same delta, a row with
    # another delta is suspect ('basse (delta)'), and an unmapped GC offset accessed by the
    # methods of the class (or of a descendant) gets the DC field at the same delta, if one
    # starts there ('deduite')
    seen_by_owner = collections.defaultdict(collections.Counter)
    for c, cnt in gc_seen.items():
        for x in evaluate.ancestors(c, parent):
            seen_by_owner[x].update(cnt)
    byown = collections.defaultdict(list)
    for k, r in enumerate(rows):
        byown[r[0]].append(k)
    extra = []
    for own, ks in byown.items():
        # a confident row between two confident rows that share another delta is suspect
        while True:
            ck = sorted((k for k in ks if rows[k][8] in ('haute', 'moyenne')), key=lambda k: rows[k][1])
            hit = None
            for a_, b_, c_ in zip(ck, ck[1:], ck[2:]):
                da_, db_, dc_ = (rows[x][2] - rows[x][1] for x in (a_, b_, c_))
                if da_ == dc_ != db_:
                    hit = b_
                    break
            if hit is None:
                break
            rows[hit] = rows[hit][:8] + ('basse (delta)',)
        conf = sorted((rows[k] for k in ks if rows[k][8] in ('haute', 'moyenne')), key=lambda r: r[1])
        fstart = {fo: (fs, fnames.get((own, fo), fn)) for fo, fs, fn, ft in fields.get(own, ())}
        for r1, r2 in zip(conf, conf[1:]):
            dl = r1[2] - r1[1]
            if r2[2] - r2[1] != dl or r2[1] - r1[1] <= 1:
                continue
            for k in ks:
                r = rows[k]
                if r1[1] < r[1] < r2[1] and r[2] - r[1] != dl and r[8] in ('haute', 'moyenne'):
                    rows[k] = r[:8] + ('basse (delta)',)
            have = {rows[k][1] for k in ks if rows[k][8] in ('haute', 'moyenne')}
            for o, n in seen_by_owner[own].items():
                if r1[1] < o < r2[1] and o not in have and o + dl in fstart:
                    fs, fn = fstart[o + dl]
                    sz = gc_size[o].most_common(1)[0][0]
                    extra.append((own, o, o + dl, sz, fn, n, 0, 0.0, 'deduite'))
    done = {(r[0], r[1]) for r in extra}
    rows = [r for r in rows if (r[0], r[1]) not in done] + extra
    rows.sort(key=lambda r: (r[0], r[1]))

    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('classe\tgc_off\tdc_off\ttaille\tnom_dc\tn_acces\tn_fonctions\tpart\tconfiance\n')
        for own, go, do, sz, name, n, nf, share, conf in rows:
            f.write('%s\t0x%04X\t0x%04X\t%d\t%s\t%d\t%d\t%.2f\t%s\n' % (own, go, do, sz, name, n, nf, share, conf))
    # GC-only candidates: offsets read or written by the matched methods of a priority class,
    # inside the GC range of that class (from its first mapped GC offset), with no confident
    # DC counterpart in the class chain
    mapped = collections.defaultdict(set)
    for own, go, do, sz, name, n, nf, share, conf in rows:
        if conf in ('haute', 'moyenne', 'deduite'):
            mapped[own].add(go)
    with open(a.out_gc, 'w', encoding='utf-8') as f:
        f.write('classe\tgc_off\tn_acces\tremarque\n')
        for c in PRIORITY:
            if not mapped.get(c) or c not in gc_seen:
                continue
            lo = min(mapped[c])
            known = set()
            for x in evaluate.ancestors(c, parent):
                known |= mapped.get(x, set())
            hi_next = max(mapped[c])
            for go, n in sorted(gc_seen[c].items()):
                if go < lo or go in known or n < 2:
                    continue
                where = 'entre deux champs apparies' if go < hi_next else 'apres le dernier champ apparie'
                f.write('%s\t0x%04X\t%d\t%s\n' % (c, go, n, where))
    byc = collections.Counter(r[0] for r in rows)
    byconf = collections.Counter(r[8] for r in rows)
    print('paires avec acces this: %d ; champs: %d (%s) ; classes: %d' % (
        npairs, len(rows), ', '.join('%s %d' % kv for kv in sorted(byconf.items())), len(byc)))
    for c in PRIORITY:
        rs = [r for r in rows if r[0] == c]
        nfield = len(fields.get(c, ()))
        cov = len({r[2] for r in rs if r[8] in ('haute', 'moyenne', 'deduite')})
        print('  %-22s lignes %3d (haute %3d, moyenne %3d, deduite %3d) ; champs DC de la classe %3d, couverts %3d' % (
            c, len(rs), sum(r[8] == 'haute' for r in rs), sum(r[8] == 'moyenne' for r in rs),
            sum(r[8] == 'deduite' for r in rs), nfield, cov))


if __name__ == '__main__':
    main()
