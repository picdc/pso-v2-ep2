#!/usr/bin/env python3
"""Compare les blocs pris du tas syMalloc de plusieurs vidages DC : part commune et part propre.

Usage : python3 -I tools/study/dc_heap_diff.py GLOBALS.csv VIDAGE_A.bin VIDAGE_B.bin [...]

Un bloc est « commun » s'il a la même adresse et la même taille dans tous les vidages.
Affiche, par vidage, la somme propre et ses plus gros blocs nommés (globales pointant au début).
"""
import bisect
import csv
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dc_heap  # noqa: E402

D0, D1 = 0x8C28FB30, 0x8C5DDC20


def names(r, G, ga, blocks):
    want = {a + 0x20: a for a, s in blocks}
    out = {}
    for i in range(D0, D1, 4):
        w = r.u32(i)
        if w in want:
            j = bisect.bisect_right(ga, i) - 1
            if j >= 0:
                b, n = G[j]
                out.setdefault(want[w], set()).add(n if b == i else '%s+0x%X' % (n, i - b))
    return out


def main():
    gl, dumps = sys.argv[1], sys.argv[2:]
    G = []
    for row in csv.reader(open(gl, encoding='utf-8')):
        try:
            G.append((int(row[0], 16), row[1]))
        except (ValueError, IndexError):
            pass
    G.sort()
    ga = [a for a, _ in G]
    S = []
    for d in dumps:
        r = dc_heap.Ram(d)
        b, _ = dc_heap.walk(r)
        S.append((d, r, {(a, s) for a, s, f in b if f is False}))
    common = set.intersection(*[x[2] for x in S])
    print('commun : %d blocs, %d octets' % (len(common), sum(s for _, s in common)))
    for d, r, bl in S:
        own = sorted(bl - common, key=lambda x: -x[1])
        nm = names(r, G, ga, own)
        print('== %s : propre %d blocs, %d octets' % (os.path.basename(d), len(own), sum(s for _, s in own)))
        for a, s in own[:25]:
            print('   %08X %9d %s' % (a, s, ' '.join(sorted(nm.get(a, [])))[:120]))


if __name__ == '__main__':
    main()
