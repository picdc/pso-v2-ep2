"""Force des invariants : python3 tests/temoins.py [-j N]

Abîme une à une les instructions des fonctions citées par chaque règle (colonne fonctions de tests/invariants.csv) et
compte les mutations que la règle voit. Remplit les colonnes temoin, mutations, vues."""
import argparse
import csv
import multiprocessing
import struct

import essais as E
import invariants as I
from common import BASE, exe


def candidates(r):
    for n in r["fonctions"].split():
        for a in sorted(E.atteignables(I.noms()[n])):
            o, = struct.unpack_from("<H", exe(), a - BASE)
            if (m := E.mutation(o)) is not None:
                yield a, o, m


def essai(x):
    ident, a, _o, m = x
    return bool(I.verifier(ids={ident}, mutation=(a, struct.pack("<H", m))))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-j", type=int, default=1)
    j = ap.parse_args().j
    reg = I.registre()
    lot = [(i, *c) for i, r in reg.items() if r["fonctions"] for c in candidates(r)]
    with multiprocessing.get_context("fork").Pool(j) as p:
        vu = p.map(essai, lot, chunksize=2)
    for i, r in reg.items():
        l = [(x, v) for x, v in zip(lot, vu) if x[0] == i]
        if l:
            r["mutations"], r["vues"] = len(l), sum(v for _x, v in l)
            r["temoin"] = next((f"{x[1]:08X}:{x[2]:04X}>{x[3]:04X}" for x, v in l if v), "")
            print(i, r["vues"], "/", len(l), "non vues :", " ".join(f"{x[1]:08X}" for x, v in l if not v)[:200])
    with open(I.REGISTRE, "w", newline="") as f:
        w = csv.DictWriter(f, list(next(iter(reg.values()))), lineterminator="\n")
        w.writeheader()
        w.writerows(reg.values())


if __name__ == "__main__":
    main()
