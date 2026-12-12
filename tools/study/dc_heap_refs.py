#!/usr/bin/env python3
"""Nomme les blocs du tas syMalloc d'un vidage DC par les globales qui pointent dessus.

Usage : python3 -I tools/study/dc_heap_refs.py VIDAGE.bin GLOBALS.csv [--min OCTETS] [--tsv]

Pour chaque bloc pris de taille >= --min (défaut 16384), cherche les mots de la zone
data/bss (8C28FB30..8C5DDC20) qui pointent dans [données, fin[ du bloc, et les nomme par
symbols/globals.csv de pso-v2-decomp (globale qui contient le mot, avec décalage).
Cherche aussi un pointeur dans les autres blocs (chaîne : « via bloc X »).
"""
import bisect
import csv
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dc_heap  # noqa: E402

BASE = 0x8C000000
D0, D1 = 0x8C28FB30, 0x8C5DDC20


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    mn = 16384
    if '--min' in sys.argv:
        mn = int(sys.argv[sys.argv.index('--min') + 1], 0)
        args = [a for a in args if a != sys.argv[sys.argv.index('--min') + 1]]
    dump, gl = args[:2]
    r = dc_heap.Ram(dump)
    G = []
    for row in csv.reader(open(gl, encoding='utf-8')):
        try:
            G.append((int(row[0], 16), row[1]))
        except (ValueError, IndexError):
            pass
    G.sort()
    ga = [a for a, _ in G]

    def gname(a):
        i = bisect.bisect_right(ga, a) - 1
        if i < 0:
            return '?'
        b, n = G[i]
        return n if a == b else '%s+0x%X' % (n, a - b)

    blocks, _ = dc_heap.walk(r)
    taken = [(a, s) for a, s, f in blocks if f is False]
    starts = sorted(a for a, _ in taken)
    words = struct.unpack_from('<%dI' % (0x1000000 // 4), r.b, 0)
    # index : mot -> adresses
    def owner(addr):
        i = bisect.bisect_right(starts, addr) - 1
        return starts[i] if i >= 0 else None
    size = dict(taken)
    refs = {}
    for i, w in enumerate(words):
        if not (BASE <= w < BASE + 0x1000000):
            continue
        o = owner(w)
        if o is None or w >= o + size[o] or w < o + 0x20:
            continue
        refs.setdefault(o, []).append((BASE + 4 * i, w - o - 0x20))
    tsv = '--tsv' in sys.argv
    if tsv:
        print('bloc\ttaille\tglobales\tvia_blocs')
    for a, s in sorted(taken, key=lambda x: -x[1]):
        if s < mn:
            continue
        R = refs.get(a, [])
        g0 = sorted({gname(x) for x, d in R if D0 <= x < D1 and d == 0})[:6]
        g = g0 or sorted({'%s(+0x%X)' % (gname(x), d) for x, d in R if D0 <= x < D1 and d < 0x100})[:4]
        v = sorted({'%08X' % owner(x) for x, d in R if not (D0 <= x < D1) and owner(x) is not None
                    and x < owner(x) + size.get(owner(x), 0)})[:4]
        if tsv:
            print('%08X\t%d\t%s\t%s' % (a, s, ' '.join(g), ' '.join(v)))
        else:
            print('%08X %9d  %s  %s' % (a, s, ', '.join(g) or '-', ('via ' + ' '.join(v)) if v else ''))


if __name__ == '__main__':
    main()
