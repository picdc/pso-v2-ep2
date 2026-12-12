"""Gather the known names and function starts of PsoV3.dol (EU) for the Ghidra export.

python3 -I tools/ghidra_gc/prepare_names.py <PsoV3.dol> <analysis dir> <out dir>

Inputs (analysis/, versioned):
  pso-gc-us-vers-eu.tsv            pso-gc names (US) placed in EU
  gc-dc-match.tsv                  GC functions matched to a DC function (M2, tools/match/);
                                   gc-dc-fonctions-correspondance.tsv (M1 prototype) if absent
  gc-vtables.tsv                   vtables, classes, ctors, dtors, parents
  gc-tables-creation.tsv           creation tables (factory of each enemy / object class)
The DOL is read only for the vtable slots (function pointers).

Outputs (out dir, outside the repository):
  names.tsv   addr, kind (function | label), name, provenance, comment
  seeds.txt   function starts to create before auto-analysis (one hex address per line)

One name per address, by priority:
  1. pso-gc        pso-gc name placed with the same size (anchor, block offset, identical)
  2. dc_match      DC name from the M2 matcher, prefixed "dc_" (method in the provenance)
  3. vtable        Class_ctor / Class_dtor (installer of the vtable, gc-vtables.tsv)
  4. creation      Class_create (factory in a creation table)
  5. vtable-slot   Class_vtN: slot N of the vtable of the most basic class that holds it, only if
                   that class is unique (N counts from 0 after the two null words)
Names of lower priority at the same address go into the comment. pso-gc names placed with a
different size are comments only. A name used at several addresses gets the suffix _ADDR.
"""
import collections
import os
import struct
import sys


def read_tsv(path):
    with open(path, encoding='utf-8') as f:
        rows = [l.rstrip('\n').split('\t') for l in f if l.strip()]
    head = rows[0]
    return [dict(zip(head, r + [''] * (len(head) - len(r)))) for r in rows[1:]]


class Dol:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.raw = f.read()
        offs = struct.unpack('>18I', self.raw[0:72])
        addrs = struct.unpack('>18I', self.raw[72:144])
        sizes = struct.unpack('>18I', self.raw[144:216])
        self.secs = [(i < 7, offs[i], addrs[i], sizes[i]) for i in range(18) if sizes[i]]

    def u32(self, addr):
        for _, off, a, s in self.secs:
            if a <= addr and addr + 4 <= a + s:
                k = off + addr - a
                return struct.unpack('>I', self.raw[k:k + 4])[0]
        return None

    def in_text(self, addr):
        return any(t and a <= addr < a + s for t, _, a, s in self.secs)


def clean(name):
    return ''.join('_' if c.isspace() else c for c in name)


def main():
    dol_path, adir, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    d = Dol(dol_path)

    # address -> list of (priority, name, provenance)
    cands = collections.defaultdict(list)
    comments = collections.defaultdict(list)
    seeds = set()
    labels = {}  # addr -> (name, provenance)

    # 1. pso-gc
    for r in read_tsv(os.path.join(adir, 'pso-gc-us-vers-eu.tsv')):
        if not r['eu_addr']:
            continue
        a = int(r['eu_addr'], 16)
        m = r['methode']
        if m.startswith('ancre (taille differente'):
            comments[a].append('pso-gc (taille differente): ' + r['name'])
            continue
        cands[a].append((1, clean(r['name']), 'pso-gc'))
        seeds.add(a)

    # 2. GC<->DC matcher (M2, tools/match/match.py); the M1 prototype table only if absent
    full = os.path.join(adir, 'gc-dc-match.tsv')
    if os.path.exists(full):
        for r in read_tsv(full):
            a = int(r['gc_addr'], 16)
            cands[a].append((2, 'dc_' + clean(r['dc_name']), 'dc_match-' + r['methode']))
            seeds.add(a)
    else:
        for r in read_tsv(os.path.join(adir, 'gc-dc-fonctions-correspondance.tsv')):
            a = int(r['gc_addr'], 16)
            cands[a].append((2, 'dc_' + clean(r['dc_name']), 'apparieur-' + r['methode']))
            seeds.add(a)

    # 3. vtables: labels, ctors, dtors; slots
    vts = read_tsv(os.path.join(adir, 'gc-vtables.tsv'))
    by_vt = {int(r['vtable'], 16): r for r in vts}
    holders = collections.defaultdict(list)  # function -> [(vtable, slot)]
    for r in vts:
        va = int(r['vtable'], 16)
        cls = r['classe']
        if cls:
            labels[va] = ('__vt__' + cls, 'vtable-' + (r['source_nom'] or '?').replace(' ', '-'),
                          int(r['slots']))
        else:
            labels[va] = ('vtable_%08X' % va, 'vtable-sans-nom', int(r['slots']))
        for k in range(int(r['slots'])):
            f = d.u32(va + 8 + 4 * k)
            if f is None or not d.in_text(f):
                break
            seeds.add(f)
            holders[f].append((va, k))
        if cls:
            for c in r['ctors'].replace(',', ' ').split():
                cands[int(c, 16)].append((3, cls + '_ctor', 'vtable'))
                seeds.add(int(c, 16))
            if r['dtor']:
                cands[int(r['dtor'], 16)].append((3, cls + '_dtor', 'vtable'))
                seeds.add(int(r['dtor'], 16))

    def ancestors(va):
        res = set()
        while va in by_vt and by_vt[va]['parent_vtable']:
            va = int(by_vt[va]['parent_vtable'], 16)
            if va in res:
                break
            res.add(va)
        return res

    for f, hs in holders.items():
        vset = {v for v, _ in hs}
        # the holders whose ancestors hold none of the others: the class that introduced f
        base = [(v, k) for v, k in hs if not (ancestors(v) & vset)]
        named = [(v, k) for v, k in base if by_vt[v]['classe']]
        if len(base) == 1 and named:
            v, k = named[0]
            cands[f].append((5, '%s_vt%d' % (by_vt[v]['classe'], k), 'vtable-slot'))

    # 4. creation tables
    fact = collections.defaultdict(set)
    for r in read_tsv(os.path.join(adir, 'gc-tables-creation.tsv')):
        if r['fabrique'] and r['classe']:
            fact[int(r['fabrique'], 16)].add(r['classe'])
    for a, cs in fact.items():
        seeds.add(a)
        if len(cs) == 1:
            cands[a].append((4, cs.pop() + '_create', 'creation'))
        else:
            comments[a].append('fabrique de ' + ', '.join(sorted(cs)))

    # choose one name per address, keep the others as comments
    chosen = {}
    for a, cs in cands.items():
        cs = sorted(set(cs))
        p, n, prov = cs[0]
        chosen[a] = [n, prov]
        for p2, n2, prov2 in cs[1:]:
            if n2 != n:
                comments[a].append('%s: %s' % (prov2, n2))
    # unique names (labels included)
    uses = collections.Counter(v[0] for v in chosen.values())
    uses.update(v[0] for v in labels.values())
    for a, v in chosen.items():
        if uses[v[0]] > 1:
            v[0] = '%s_%08X' % (v[0], a)
    lab = {}
    for a, (n, prov, slots) in labels.items():
        lab[a] = ('%s_%08X' % (n, a) if uses[n] > 1 else n, prov, slots)

    seeds = sorted(a for a in seeds if d.in_text(a) and a % 4 == 0)
    with open(os.path.join(out, 'names.tsv'), 'w', encoding='utf-8') as f:
        f.write('addr\tkind\tname\tprovenance\tcomment\n')
        for a in sorted(set(chosen) | set(lab) | set(comments)):
            if a in lab:
                n, prov, slots = lab[a]
                f.write('%08X\tlabel\t%s\t%s\tslots=%d\n' % (a, n, prov, slots))
            if a in chosen or (a in comments and a not in lab):
                n, prov = chosen.get(a, ('', 'commentaire'))
                f.write('%08X\tfunction\t%s\t%s\t%s\n' % (a, n, prov, ' | '.join(comments.get(a, []))))
    with open(os.path.join(out, 'seeds.txt'), 'w') as f:
        f.writelines('%08X\n' % a for a in seeds)
    byprov = collections.Counter(v[1] for v in chosen.values())
    print('prepare_names: %d function names (%s), %d vtable labels, %d seeds, %d comments'
          % (len(chosen), ', '.join('%s %d' % kv for kv in sorted(byprov.items())), len(lab),
             len(seeds), sum(len(c) for c in comments.values())))


if __name__ == '__main__':
    main()
