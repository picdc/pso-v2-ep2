"""GC<->DC function matcher (chantier M2). See docs/06-appariement-gc-dc.md.

python3 -I tools/match/match.py [--out analysis/gc-dc-match.tsv] [--work DIR]

Inputs (read only):
  disc/extract/files/PsoV3.dol                       GC EU executable (not versioned)
  analysis/gc-functions.tsv, gc-vtables.tsv, gc-tables-creation.tsv
  ../pso-v2-decomp/build/disc/dp_address.dec          DC executable (8C010000)
  ../pso-v2-decomp/symbols/functions.csv, class-hierarchy.csv, vtables.csv, translation-units.csv
The pso-gc names (analysis/pso-gc-us-vers-eu.tsv) are NOT used here: they are the control set
of evaluate.py.

Steps:
  1. anchors: vtable slots of common classes (positions aligned per class by dynamic
     programming), ctors and dtors of common classes, creation tables (zone, type), strings
     cited by one function on each side;
  2. propagation, by rounds: candidates from the neighbours of matched pairs (callees, callers,
     functions sharing a rare string / float / data address) scored by weighted shared
     evidence minus contradictions; best candidate on both sides wins;
  3. order: inside one DC translation unit, CodeWarrior emits the functions in the reverse
     order; unmatched functions between two matched pairs are paired when the counts agree and
     the sizes are plausible;
  2 and 3 alternate until nothing changes.
Output: TSV gc_addr, gc_size, dc_addr, dc_size, dc_name, method, score, round.
"""
import argparse
import collections
import csv
import difflib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gcfeat  # noqa: E402
import dcfeat  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
AN = os.path.join(ROOT, 'analysis')
DCROOT = os.path.realpath(os.path.join(ROOT, '..', 'pso-v2-decomp'))
RATIO = 1.57  # median PPC / SH-4 size ratio (docs/03 §3.3)


def read_tsv(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def read_csv(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def size_ok(gs, ds, lo=0.45, hi=5.0):
    if ds <= 8 or gs <= 8:
        return gs <= 16 and ds <= 12
    r = gs / ds
    return lo <= r <= hi


def size_sim(gs, ds):
    if ds <= 0:
        return 0.0
    r = gs / (ds * RATIO)
    return max(0.0, 1.0 - abs(math.log(r)) / math.log(3.5))


class Side:
    """Functions of one executable with their features, callers and evidence tokens."""

    def __init__(self, funcs, feats, game, strfun):
        self.funcs = funcs
        self.feats = feats
        self.game = sorted(a for a in feats if any(lo <= a < hi for lo, hi in game))
        self.gset = set(self.game)
        self.pos = {a: i for i, a in enumerate(self.game)}
        self.callees = {}
        self.callers = collections.defaultdict(list)
        self.strs = {}
        self.flts = {}
        self.data = {}
        for a in self.game:
            f = feats[a]
            cl = [v for k, v in f['refs'] if k == 'C' and v != a]
            self.callees[a] = cl
            for c in set(cl):
                self.callers[c].append(a)
            ss, fl, da = set(), set(), []
            for k, v in f['refs']:
                if k == 'A':
                    t = strfun(v)
                    if t is not None:
                        ss.add(t)
                    else:
                        da.append(v)
                elif k == 'K':
                    fl.add(v)
            self.strs[a] = ss
            self.flts[a] = fl
            self.data[a] = da
        self.str_idx = collections.defaultdict(set)
        self.flt_idx = collections.defaultdict(set)
        self.data_idx = collections.defaultdict(set)
        for a in self.game:
            for t in self.strs[a]:
                self.str_idx[t].add(a)
            for t in self.flts[a]:
                self.flt_idx[t].add(a)
            for t in set(self.data[a]):
                self.data_idx[t].add(a)

    def size(self, a):
        return self.feats[a]['size']


class Matcher:
    def __init__(self, G, D, dnames):
        self.G, self.D = G, D
        self.dnames = dnames
        self.M = {}   # gc -> dc
        self.R = {}   # dc -> gc
        self.how = {}
        self.score = {}
        self.round = {}
        self.rnd = 0
        self.passe = 1
        self.passes = {}
        self.dmap = {}  # gc data address -> dc data address
        self.av = collections.Counter()
        self.av_by_g = {}
        self.gslot = {}  # gc function -> common classes whose vtable holds it
        self.dslot = {}
        self.gdtor = set()  # slot 0 of every vtable
        self.ddtor = set()
        self.gctor = {}  # gc function -> classes it constructs (gc-vtables.tsv)
        self.dctor = {}

    def add(self, g, d, how, score):
        if g in self.M or d in self.R or g not in self.G.gset or d not in self.D.gset:
            return False
        if how != 'vtable':
            # a slot of a common class matches a slot of the same class
            cg, cd = self.gslot.get(g), self.dslot.get(d)
            if (cg or cd) and not (cg and cd and cg & cd):
                return False
            # a ctor of a class matches a ctor of the same class
            kg, kd = self.gctor.get(g), self.dctor.get(d)
            if (kg or kd) and not (kg and kd and kg & kd):
                return False
            # a destructor (slot 0 of any vtable) matches a destructor
            if (g in self.gdtor) != (d in self.ddtor):
                return False
        self.M[g] = d
        self.R[d] = g
        self.how[g] = how
        self.score[g] = score
        self.round[g] = self.rnd
        self.passes[g] = self.passe
        return True

    # ---- evidence ------------------------------------------------------------------------
    @staticmethod
    def w(df):
        return 1.0 / math.log2(1 + max(1, df))

    def evidence(self, g, d):
        """Weighted shared evidence E and contradictions X between g (GC) and d (DC)."""
        G, D, M, R = self.G, self.D, self.M, self.R
        E = X = 0.0
        dcal = set(D.callees[d])
        gcal = set(G.callees[g])
        for c in gcal:
            if c in M:
                if M[c] in dcal:
                    E += self.w(len(D.callers[M[c]]))
                else:
                    X += 0.5 * self.w(len(D.callers[M[c]]))
        for c in dcal:
            if c in R and R[c] not in gcal:
                X += 0.5 * self.w(len(D.callers[c]))
        dcr = set(D.callers.get(d, ()))
        gcr = set(G.callers.get(g, ()))
        for p in gcr:
            if p in M:
                if M[p] in dcr:
                    E += self.w(len(D.callees[M[p]]))
                else:
                    X += 0.5 * self.w(len(D.callees[M[p]]))
        for p in dcr:
            if p in R and R[p] not in gcr:
                X += 0.5 * self.w(len(D.callees[p]))
        gs, ds = G.strs[g], D.strs[d]
        for t in gs:
            if t in ds:
                E += 1.5 * self.w(len(D.str_idx[t]))
            elif t in D.str_idx:
                X += 0.5 * self.w(len(D.str_idx[t]))
        for t in ds:
            if t not in gs and t in G.str_idx:
                X += 0.5 * self.w(len(D.str_idx[t]))
        gf, df_ = G.flts[g], D.flts[d]
        for t in gf & df_:
            E += 0.7 * self.w(len(D.flt_idx[t]))
        dd = set(D.data[d])
        for a in set(G.data[g]):
            b = self.dmap.get(a)
            if b is not None:
                if b in dd:
                    E += self.w(len(D.data_idx[b]))
                else:
                    X += 0.3 * self.w(len(D.data_idx[b]))
        return E, X

    def full_score(self, g, d):
        E, X = self.evidence(g, d)
        s = E - X
        ss = size_sim(self.G.size(g), self.D.size(d))
        return s + 0.6 * ss, E, X

    # ---- data address map ------------------------------------------------------------------
    def learn_dmap(self):
        votes = collections.defaultdict(collections.Counter)
        for g, d in self.M.items():
            ga, da = self.G.data[g], self.D.data[d]
            if not ga or not da:
                continue
            if len(ga) == len(da):
                for a, b in zip(ga, da):
                    votes[a][b] += 1.0
            else:
                sa, sb = set(ga), set(da)
                wgt = 1.0 / max(len(sa), len(sb))
                for a in sa:
                    for b in sb:
                        votes[a][b] += wgt
        dm = {}
        for a, cnt in votes.items():
            b, n = cnt.most_common(1)[0]
            if n >= 1.5 and n >= 0.6 * sum(cnt.values()):
                dm[a] = b
        # one DC address per GC address and conversely
        inv = collections.Counter(dm.values())
        self.dmap = {a: b for a, b in dm.items() if inv[b] == 1}

    # ---- candidates ------------------------------------------------------------------------
    def candidates(self, g):
        G, D, M = self.G, self.D, self.M
        c = set(self.av_by_g.get(g, ()))
        for x in G.callees[g]:
            if x in M and len(D.callers.get(M[x], ())) <= 40:
                c.update(D.callers.get(M[x], ()))
        for p in G.callers.get(g, ()):
            if p in M and len(D.callees[M[p]]) <= 80:
                c.update(D.callees[M[p]])
        for t in G.strs[g]:
            if len(D.str_idx.get(t, ())) <= 4:
                c.update(D.str_idx.get(t, ()))
        for t in G.flts[g]:
            if len(D.flt_idx.get(t, ())) <= 3:
                c.update(D.flt_idx.get(t, ()))
        for a in set(G.data[g]):
            b = self.dmap.get(a)
            if b is not None and len(D.data_idx.get(b, ())) <= 6:
                c.update(D.data_idx[b])
        return [d for d in c if d in D.gset and d not in self.R]

    def learn_align(self):
        """Votes (g, d) from the callee lists of matched pairs, aligned on matched callees:
        unmatched callees at the same place of an aligned block of equal length."""
        G, D, M, R = self.G, self.D, self.M, self.R
        av = collections.Counter()
        for g, d in M.items():
            gl, dl = G.callees[g], D.callees[d]
            if not gl or not dl:
                continue
            gt = ['D%08X' % M[x] if x in M else 'g%08X' % x for x in gl]
            dt = ['D%08X' % x if x in R else 'd%08X' % x for x in dl]
            sm = difflib.SequenceMatcher(None, gt, dt, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == 'replace' and i2 - i1 == j2 - j1:
                    for k in range(i2 - i1):
                        x, y = gl[i1 + k], dl[j1 + k]
                        if x not in M and y not in R and x in G.gset and y in D.gset:
                            av[(x, y)] += 1
        self.av = av
        self.av_by_g = collections.defaultdict(list)
        for (x, y) in av:
            self.av_by_g[x].append(y)

    def propagate(self, emin=1.4, smin=1.2, margin=0.5):
        G = self.G
        self.learn_align()
        props = []
        best_d = {}
        for g in G.game:
            if g in self.M:
                continue
            cs = self.candidates(g)
            if not cs or len(cs) > 600:
                continue
            sc = []
            for d in cs:
                if not size_ok(G.size(g), self.D.size(d)):
                    continue
                s, E, X = self.full_score(g, d)
                v = self.av.get((g, d), 0)
                E += 0.8 * min(v, 3)
                s += 0.8 * min(v, 3)
                if E >= emin and s >= smin:
                    sc.append((s, d, E, X))
            if not sc:
                continue
            sc.sort(reverse=True)
            if len(sc) > 1 and sc[0][0] - sc[1][0] < margin:
                continue
            s, d, E, X = sc[0]
            props.append((s, g, d))
            if d not in best_d or best_d[d][0] < s:
                if d in best_d and best_d[d][0] > s - margin:
                    best_d[d] = (s, None)
                else:
                    best_d[d] = (s, g)
            elif best_d[d][0] - s < margin:
                best_d[d] = (best_d[d][0], None)
        n = 0
        for s, g, d in sorted(props, reverse=True):
            if best_d.get(d, (0, None))[1] != g:
                continue
            if self.add(g, d, 'graphe', s):
                n += 1
        return n

    # ---- order -----------------------------------------------------------------------------
    def shape_sim(self, a, b):
        """Similarity of two functions without shared evidence: size, number of distinct
        callees, number of this-accesses, float constants. About -2 .. 3."""
        G, D = self.G, self.D
        s = 2.0 * size_sim(G.size(a), D.size(b)) - 1.0
        nc, nd = len(set(G.callees[a])), len(set(D.callees[b]))
        if nc == nd:
            s += 0.5 if nc else 0.2
        elif abs(nc - nd) > max(1, 0.35 * max(nc, nd)):
            s -= 0.7
        fa = len(G.flts[a])
        fb = len(D.flts[b])
        if fa and fb:
            s += 0.3
        elif (fa >= 2) != (fb >= 2):
            s -= 0.3
        ga = sum(1 for k, _, _ in G.feats[a]['acc'] if k != 'A')
        da = sum(1 for k, _, _ in D.feats[b]['acc'] if k != 'A')
        if ga and da and 0.5 <= ga / da <= 2.0:
            s += 0.3
        elif (ga >= 3) != (da >= 3):
            s -= 0.4
        return s

    def order_fill(self, dtu, maxgap=40, maxdist=80, dp=False, near=12, dpmin=1.6):
        """Fill gaps between consecutive matched GC functions whose DC images are close (same DC
        translation unit, or few DC functions apart), in reverse order (CodeWarrior emits the
        functions of a file in reverse order) or in direct order.
        Equal counts: pairs in order if the sizes are plausible and no evidence contradicts.
        dp=True: unequal counts, monotone alignment on shape_sim + evidence."""
        G, D = self.G, self.D
        anchors = [g for g in G.game if g in self.M]
        n = 0
        for g1, g2 in zip(anchors, anchors[1:]):
            d1, d2 = self.M[g1], self.M[g2]
            same = dtu.get(d1) is not None and dtu.get(d1) == dtu.get(d2)
            j1, j2 = sorted((D.pos[d1], D.pos[d2]))
            if not same and j2 - j1 > near:
                continue
            if j2 - j1 > maxdist:
                continue
            i1, i2 = G.pos[g1], G.pos[g2]
            gl = [x for x in G.game[i1 + 1:i2] if x not in self.M]
            dl = [x for x in D.game[j1 + 1:j2] if x not in self.R]
            if d1 > d2:
                dl = dl[::-1]
            if not gl or not dl or len(gl) > maxgap:
                continue
            if len(gl) == len(dl) and not dp:
                pairs = list(zip(gl, dl))
                if not all(size_ok(G.size(a), D.size(b), 0.5, 4.5) for a, b in pairs):
                    continue
                ok = True
                for a, b in pairs:
                    E, X = self.evidence(a, b)
                    if X > E + 0.6 or (len(pairs) > 1 and self.shape_sim(a, b) + E - X < -0.5):
                        ok = False
                        break
                if not ok:
                    continue
                for a, b in pairs:
                    s, E, X = self.full_score(a, b)
                    if self.add(a, b, 'ordre', s):
                        n += 1
            elif dp and len(gl) != len(dl):
                nn, mm = len(gl), len(dl)
                S = [[0.0] * mm for _ in range(nn)]
                for i, a in enumerate(gl):
                    for j, b in enumerate(dl):
                        if not size_ok(G.size(a), D.size(b), 0.6, 4.0):
                            S[i][j] = -9.0
                            continue
                        E, X = self.evidence(a, b)
                        S[i][j] = self.shape_sim(a, b) + E - 1.5 * X
                F = [[0.0] * (mm + 1) for _ in range(nn + 1)]
                for i in range(1, nn + 1):
                    for j in range(1, mm + 1):
                        F[i][j] = max(F[i - 1][j], F[i][j - 1], F[i - 1][j - 1] + S[i - 1][j - 1])
                i, j = nn, mm
                al = []
                while i > 0 and j > 0:
                    if S[i - 1][j - 1] > 0 and F[i][j] == F[i - 1][j - 1] + S[i - 1][j - 1]:
                        al.append((i - 1, j - 1))
                        i, j = i - 1, j - 1
                    elif F[i][j] == F[i - 1][j]:
                        i -= 1
                    else:
                        j -= 1
                for i, j in al:
                    if S[i][j] >= dpmin:
                        a, b = gl[i], dl[j]
                        if self.add(a, b, 'ordre-dp', S[i][j]):
                            n += 1
        return n


    def order_extend(self, dtu, smin=1.3):
        """From each matched pair, extend to the adjacent unmatched GC function and the adjacent
        unmatched DC function of the same DC translation unit, in the direction given by the
        neighbouring pairs (reverse by default). Stops at the first implausible pair."""
        G, D = self.G, self.D
        n = 0
        anchors = [g for g in G.game if g in self.M]
        # direction of each anchor: sign of the DC step to the nearest matched GC neighbour
        direc = {}
        for g1, g2 in zip(anchors, anchors[1:]):
            d1, d2 = self.M[g1], self.M[g2]
            if dtu.get(d1) is not None and dtu.get(d1) == dtu.get(d2):
                st = -1 if d2 < d1 else 1
                direc.setdefault(g1, st)
                direc[g2] = st
        for g in anchors:
            for gstep in (1, -1):
                st = direc.get(g, -1) * gstep
                a, b = g, self.M[g]
                while True:
                    ia, ib = G.pos[a] + gstep, D.pos[b] + st
                    if not (0 <= ia < len(G.game) and 0 <= ib < len(D.game)):
                        break
                    na, nb = G.game[ia], D.game[ib]
                    if na in self.M or nb in self.R or dtu.get(nb) is None or dtu.get(nb) != dtu.get(b):
                        break
                    if not size_ok(G.size(na), D.size(nb), 0.6, 4.0):
                        break
                    E, X = self.evidence(na, nb)
                    sc = self.shape_sim(na, nb) + E - 1.5 * X
                    if sc < smin:
                        break
                    if not self.add(na, nb, 'ordre-ext', sc):
                        break
                    n += 1
                    a, b = na, nb
        return n


# ---- vtables ---------------------------------------------------------------------------------
def gc_vtables(dol):
    out = {}
    for r in read_tsv(os.path.join(AN, 'gc-vtables.tsv')):
        va = int(r['vtable'], 16)
        slots = []
        for k in range(int(r['slots'])):
            f = dol.u32(va + 8 + 4 * k)
            if f is None or not dol.in_text(f):
                break
            slots.append(f)
        out[va] = {'cls': r['classe'], 'parent': int(r['parent_vtable'], 16) if r['parent_vtable'] else None,
                   'slots': slots, 'ctors': [int(x, 16) for x in r['ctors'].replace(',', ' ').split()],
                   'dtor': int(r['dtor'], 16) if r['dtor'] else None}
    return out


def dc_vtables(exe):
    nm = {int(r['vtable'], 16): int(r['n_methods']) for r in read_csv(os.path.join(DCROOT, 'symbols/vtables.csv'))}
    out = {}
    for r in read_csv(os.path.join(DCROOT, 'symbols/class-hierarchy.csv')):
        va = int(r['vtable'], 16)
        slots = [exe.u32(va + 8 + 4 * k) for k in range(nm.get(va, 0))]
        out[va] = {'cls': r['class'], 'parent': int(r['parent_vtable'], 16) if r['parent_vtable'] else None,
                   'slots': slots, 'ctors': [int(x, 16) for x in r['ctor'].split(';') if x],
                   'dtor': int(r['dtor'], 16) if r['dtor'] else None}
    return out


def slot_positions(gvt, dvt, G, D):
    """Per common class: list of (gc slot, dc slot) positions, aligned class by class."""
    gby = {v['cls']: va for va, v in gvt.items() if v['cls']}
    dby = {}
    for va, v in dvt.items():
        if v['cls'] and v['cls'] not in dby:
            dby[v['cls']] = va
    common = sorted(set(gby) & set(dby))
    gpar = {c: gvt[gvt[gby[c]]['parent']]['cls'] if gvt[gby[c]]['parent'] in gvt else None for c in common}
    children = collections.defaultdict(list)
    for c in common:
        if gpar[c] in gby and gpar[c] in dby:
            children[gpar[c]].append(c)

    def desc(c):
        out, st, seen = [], [c], set()
        while st:
            x = st.pop()
            if x in seen:
                continue
            seen.add(x)
            out.append(x)
            st.extend(children[x])
        return out

    def overridden(vt, va, k):
        v = vt[va]
        p = v['parent']
        if p in vt and k < len(vt[p]['slots']):
            return v['slots'][k] != vt[p]['slots'][k]
        return True

    imemo = {}

    def intro(vt, va, k):
        """Name of the class of the chain of va where slot k got its current function."""
        key = (id(vt), va, k)
        if key not in imemo:
            v = vt[va]
            p = v['parent']
            if p in vt and k < len(vt[p]['slots']) and vt[p]['slots'][k] == v['slots'][k] and p != va:
                imemo[key] = intro(vt, p, k)
            else:
                imemo[key] = v['cls'] or ('%08X' % va)
        return imemo[key]

    memo = {}

    def pos(c):
        if c in memo:
            return memo[c]
        memo[c] = []  # guard against parent cycles
        gva, dva = gby[c], dby[c]
        gs, ds = gvt[gva]['slots'], dvt[dva]['slots']
        p = gpar[c]
        dpar = dvt.get(dvt[dva]['parent'], {}).get('cls') if dvt[dva]['parent'] else None
        if p in gby and p in dby and dpar == p:
            base = list(pos(p))
            gi0 = len(gvt[gby[p]]['slots'])
            dj0 = len(dvt[dby[p]]['slots'])
        else:
            base, gi0, dj0 = [], 0, 0
        gi1, dj1 = len(gs), len(ds)
        n, m = gi1 - gi0, dj1 - dj0
        if c == 'TObject':
            # root: slots 0-3 are the same; DC slot 4 (TObject_log) exists only on DC
            memo[c] = [(k, k) for k in range(min(4, gi1, dj1))]
            return memo[c]
        if n > 0 and m > 0:
            ds_ = desc(c)
            # override sets: descendant classes that put their own function in the slot
            Og = [set() for _ in range(n)]
            Od = [set() for _ in range(m)]
            for x in ds_:
                xg, xd = gby[x], dby[x]
                xgs, xds = gvt[xg]['slots'], dvt[xd]['slots']
                for i in range(n):
                    if gi0 + i < len(xgs) and intro(gvt, xg, gi0 + i) == x:
                        Og[i].add(x)
                for j in range(m):
                    if dj0 + j < len(xds) and intro(dvt, xd, dj0 + j) == x:
                        Od[j].add(x)
            S = [[0.0] * m for _ in range(n)]
            for i in range(n):
                a_ = gs[gi0 + i]
                for j in range(m):
                    b_ = ds[dj0 + j]
                    sc = len(Og[i] & Od[j]) - 0.5 * len(Og[i] ^ Od[j])
                    if not Og[i] and not Od[j]:
                        sc = 0.05
                    if a_ in G.feats and b_ in D.feats:
                        sc += 0.3 if size_ok(G.size(a_), D.size(b_), 0.5, 4.5) else -0.3
                    S[i][j] = sc
            # DP (Needleman-Wunsch, gap 0). Two tracebacks: gaps placed as late as possible,
            # then as early as possible; only the pairs present in both are kept (a block where
            # the place of the missing slots is not decided by the evidence gives no pair).
            F = [[0.0] * (m + 1) for _ in range(n + 1)]
            for i in range(1, n + 1):
                for j in range(1, m + 1):
                    F[i][j] = max(F[i - 1][j], F[i][j - 1], F[i - 1][j - 1] + S[i - 1][j - 1])

            def trace(diag_first):
                i, j, al = n, m, set()
                while i > 0 and j > 0:
                    dg = S[i - 1][j - 1] > 0 and abs(F[i][j] - F[i - 1][j - 1] - S[i - 1][j - 1]) < 1e-9
                    if dg and (diag_first or not (F[i][j] == F[i - 1][j] or F[i][j] == F[i][j - 1])):
                        al.add((gi0 + i - 1, dj0 + j - 1))
                        i, j = i - 1, j - 1
                    elif F[i][j] == F[i - 1][j]:
                        i -= 1
                    elif F[i][j] == F[i][j - 1]:
                        j -= 1
                    else:
                        al.add((gi0 + i - 1, dj0 + j - 1))
                        i, j = i - 1, j - 1
                return al
            al = sorted(trace(True) & trace(False), reverse=True)
            base += al[::-1]
        memo[c] = base
        return base

    return {c: (gby[c], dby[c], pos(c)) for c in common}


def dc_tus():
    tus = []
    for r in read_csv(os.path.join(DCROOT, 'symbols/translation-units.csv')):
        tus.append((int(r['start'], 16), int(r['end'], 16), r['name']))
    return tus


def run(args):
    dol, gfuncs, gfe = gcfeat.load(os.path.join(ROOT, 'disc/extract/files/PsoV3.dol'),
                                   os.path.join(AN, 'gc-functions.tsv'))
    exe, dfuncs, dfe = dcfeat.load(os.path.join(DCROOT, 'build/disc/dp_address.dec'),
                                   os.path.join(DCROOT, 'symbols/functions.csv'))

    def gstr(v):
        t = dol.cstr(v)
        if t is None:
            p = dol.u32(v)
            if p and dol.in_data(p):
                t = dol.cstr(p)
        return t if t and len(t) >= 4 else None

    def dstr(v):
        t = exe.cstr(v)
        if t is None:
            p = exe.u32(v)
            if p and exe.in_data(p):
                t = exe.cstr(p)
        return t if t and len(t) >= 4 else None

    G = Side(gfuncs, gfe, [gcfeat.GAME_TEXT], gstr)
    D = Side(dfuncs, dfe, [dcfeat.GAME_TEXT, dcfeat.SINIT_TEXT], dstr)
    dnames = {a: v[1] for a, v in dfuncs.items()}
    m = Matcher(G, D, dnames)
    log = []

    # 1a. vtables
    gvt, dvt = gc_vtables(dol), dc_vtables(exe)
    posmap = slot_positions(gvt, dvt, G, D)
    gslot, dslot = collections.defaultdict(set), collections.defaultdict(set)
    for c, (gva, dva, pl) in posmap.items():
        for f in gvt[gva]['slots']:
            gslot[f].add(c)
        for f in dvt[dva]['slots']:
            dslot[f].add(c)
    m.gslot, m.dslot = dict(gslot), dict(dslot)
    gctor, dctor = collections.defaultdict(set), collections.defaultdict(set)
    for va, v in gvt.items():
        for f in v['ctors']:
            if v['cls']:
                gctor[f].add(v['cls'])
    for va, v in dvt.items():
        for f in v['ctors']:
            if v['cls']:
                dctor[f].add(v['cls'])
    m.gctor, m.dctor = dict(gctor), dict(dctor)
    m.gdtor = {v['slots'][0] for v in gvt.values() if v['slots']} | {v['dtor'] for v in gvt.values() if v['dtor']}
    m.ddtor = {v['slots'][0] for v in dvt.values() if v['slots']} | {v['dtor'] for v in dvt.values() if v['dtor']}
    votes = collections.defaultdict(collections.Counter)
    for c, (gva, dva, pl) in posmap.items():
        gs, ds = gvt[gva]['slots'], dvt[dva]['slots']
        for i, j in pl:
            if i < len(gs) and j < len(ds):
                votes[gs[i]][ds[j]] += 1
    nv = 0
    for g, cnt in sorted(votes.items()):
        d, n = cnt.most_common(1)[0]
        if n > 2 * sum(cnt.values()) / 3 and g in G.gset and d in D.gset:
            if size_ok(G.size(g), D.size(d), 0.3, 8.0) and m.add(g, d, 'vtable', float(n)):
                nv += 1
    log.append('vtable slots: %d (classes communes %d)' % (nv, len(posmap)))
    print(log[-1], flush=True)
    # 1b. ctors and dtors
    nc = 0
    for c, (gva, dva, pl) in posmap.items():
        gv, dv = gvt[gva], dvt[dva]
        if len(gv['ctors']) == 1 and len(dv['ctors']) == 1:
            nc += m.add(gv['ctors'][0], dv['ctors'][0], 'ctor', 5.0)
        if gv['dtor'] and dv['dtor']:
            nc += m.add(gv['dtor'], dv['dtor'], 'ctor', 5.0)
    log.append('ctors/dtors: %d' % nc)
    # 1c. creation tables
    nct = 0
    gtab = collections.defaultdict(list)
    for r in read_tsv(os.path.join(AN, 'gc-tables-creation.tsv')):
        kind = 'E' if r['tableau_zones'] == '804991A8' else 'O'
        gtab[(kind, int(r['zone']), int(r['type'], 16))].append(int(r['fabrique'], 16))
    dtab = collections.defaultdict(list)
    for kind, arr in (('E', 0x8C2FA308), ('O', 0x8C2F7920)):
        for z in range(18):
            t = exe.u32(arr + 4 * z)
            k = 0
            while t and k < 400:
                ty = exe.u16(t + 16 * k)
                if ty == 0xFFFF or ty is None:
                    break
                dtab[(kind, z, ty)].append(exe.u32(t + 16 * k + 4))
                k += 1
    fv = collections.defaultdict(collections.Counter)
    for key, gl in gtab.items():
        dl = dtab.get(key)
        if dl and len(dl) == len(gl):
            for a, b in zip(gl, dl):
                fv[a][b] += 1
    for g, cnt in fv.items():
        d, n = cnt.most_common(1)[0]
        if n == sum(cnt.values()):
            nct += m.add(g, d, 'creation', float(n))
    log.append('tables de creation: %d' % nct)
    # 1d. unique strings
    ns = 0
    for t, gl in G.str_idx.items():
        dl = D.str_idx.get(t)
        if dl and len(gl) == 1 and len(dl) == 1 and len(t) >= 5:
            g, d = next(iter(gl)), next(iter(dl))
            if size_ok(G.size(g), D.size(d), 0.3, 8.0):
                ns += m.add(g, d, 'chaine', 3.0)
    log.append('chaines uniques: %d' % ns)
    print(log[-1], flush=True)

    # 2-3. propagation and order
    tus = dc_tus()
    dtu = {}
    import bisect
    starts = [t[0] for t in tus]
    for d in D.game:
        i = bisect.bisect_right(starts, d) - 1
        if i >= 0 and tus[i][0] <= d < max(tus[i][1], tus[i][0] + 1):
            dtu[d] = i
    # pass 1: strict thresholds; pass 2: relaxed thresholds (same rules), until stable
    PASSES = [
        dict(emin=1.4, smin=1.2, margin=0.5, dpmin=1.6, extmin=1.3, near=12),
        dict(emin=1.0, smin=0.9, margin=0.4, dpmin=1.3, extmin=1.0, near=20),
    ]
    rnd = 0
    for passe, P in enumerate(PASSES, 1):
        m.passe = passe
        while rnd < 300:
            rnd += 1
            m.rnd = rnd
            m.learn_dmap()
            a = m.propagate(P['emin'], P['smin'], P['margin'])
            b = m.order_fill(dtu, near=P['near'])
            if a + b == 0:
                b = m.order_fill(dtu, dp=True, near=P['near'], dpmin=P['dpmin'])
            if a + b == 0:
                b = m.order_extend(dtu, P['extmin'])
            log.append('passe %d tour %d: graphe %d, ordre %d, total %d (adresses de donnees %d)'
                       % (passe, rnd, a, b, len(m.M), len(m.dmap)))
            print(log[-1], flush=True)
            if a + b == 0:
                break
    return m, G, D, dnames, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(AN, 'gc-dc-match.tsv'))
    ap.add_argument('--work', default=os.path.realpath(os.path.join(ROOT, '..', 'scratch', 'p141', 'm2')))
    args = ap.parse_args()
    m, G, D, dnames, log = run(args)
    with open(args.out, 'w', encoding='utf-8') as f:
        f.write('gc_addr\tgc_size\tdc_addr\tdc_size\tdc_name\tmethode\tscore\tpasse\ttour\n')
        for g in sorted(m.M):
            d = m.M[g]
            f.write('%08X\t%d\t%08X\t%d\t%s\t%s\t%.2f\t%d\t%d\n' % (
                g, G.size(g), d, D.size(d), dnames[d], m.how[g], m.score[g], m.passes[g], m.round[g]))
    cnt = collections.Counter(m.how.values())
    print('\n'.join(log))
    print('apparies: %d (%s)' % (len(m.M), ', '.join('%s %d' % kv for kv in sorted(cnt.items()))))
    print('octets GC %d / %d ; DC %d / %d' % (
        sum(G.size(g) for g in m.M), sum(G.size(g) for g in G.game),
        sum(D.size(d) for d in m.R), sum(D.size(d) for d in D.game)))
    os.makedirs(args.work, exist_ok=True)
    with open(os.path.join(args.work, 'match.log'), 'w') as f:
        f.write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
