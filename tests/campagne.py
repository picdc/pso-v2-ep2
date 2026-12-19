"""Campagne de mutations (phase 160, lot 10) : python3 tests/campagne.py [-j N] [--un-sur K] [domaine...]

Abîme une à une toutes les instructions des fonctions citées par les règles (tests/invariants.csv), et cherche qui le voit :
une règle qui cite la fonction, la comparaison automatique avec l'original (tests/recensement.py), ou personne. Chaque
instruction ne compte qu'une fois. Écrit tests/campagne.csv, une ligne par fonction, avec les adresses que rien ne voit."""
import argparse
import collections
import csv
import multiprocessing
import pathlib
import struct
import time

import essais as E
import invariants as I
import recensement as R
from common import BASE, exe, functions

SORTIE = pathlib.Path(__file__).resolve().parent / "campagne.csv"
CHAMPS = ["adresse", "nom", "domaines", "mutations", "vues_regles", "vues_comparaison", "vues", "jamais_vues"]


def domaine(ident):
    m = I.REGLES[ident]
    while hasattr(m, "__wrapped__"):
        m = m.__wrapped__
    return m.__module__.replace("invariants_", "").replace("invariants", "socle")


def citations():
    """{fonction: [règles]}, les règles rapides à voir d'abord (fort taux de mutations vues)."""
    d = collections.defaultdict(list)
    for i, r in I.registre().items():
        force = int(r["vues"] or 0) / max(1, int(r["mutations"] or 0))
        for n in r["fonctions"].split():
            d[I.noms()[n]].append((-force, i))
    return {f: [i for _x, i in sorted(v)] for f, v in d.items()}


def par_regles(x):
    _f, a, m, regles = x
    mut = a, struct.pack("<H", m)
    return any(I.verifier(ids={i}, mutation=mut, assez=1) for i in regles)


def par_comparaison(fns):
    d = {}
    R.lot((fns, True), d)
    return d


def campagne(j, doms=(), un_sur=1):
    cit = citations()
    dom = {f: sorted({domaine(i) for i in v}) for f, v in cit.items()}
    fns = sorted(f for f in cit if not doms or set(doms) & set(dom[f]))
    lot = []
    for f in fns:
        for a in sorted(E.atteignables(f)):
            m = E.mutation(struct.unpack_from("<H", exe(), a - BASE)[0])
            if m is not None:
                lot.append((f, a, m, cit[f]))
    lot = lot[::un_sur]
    I.verifier()                                     # remplit les caches avant le partage entre processus
    E.vtables(), E.vivants(), E.signatures(), functions(), E.sauts()
    for v in range(E.ARENES):
        E.arene(v)
    with multiprocessing.get_context("fork").Pool(j) as p:
        vu = p.map(par_regles, lot, chunksize=4)
        comp = {}
        for d in p.imap_unordered(par_comparaison, [fns[i:i + 8] for i in range(0, len(fns), 8)]):
            comp.update(d)
    out = {f: [0, 0, 0, 0, []] for f in fns}
    for (f, a, _m, _r), v in zip(lot, vu):
        c, o = comp.get((f, a), False), out[f]
        for k, oui in enumerate((True, v, c, v or c)):
            o[k] += oui
        if not (v or c):
            o[4].append(f"{a:08X}")
    return [[f"{f:08X}", functions()[f][0], " ".join(dom[f]), *o[:4], " ".join(o[4])] for f, o in out.items()]


def resume(rows):
    t = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for r in rows:
        for d in [*r[2].split(), "total"]:
            for k, x in enumerate((1, *r[3:7])):
                t[d][k] += int(x)
    print(f"{'domaine':12} {'fonctions':>9} {'mutations':>9} {'règles':>7} {'compar.':>7} {'ensemble':>8}")
    for d, (n, m, a, b, c) in sorted(t.items(), key=lambda x: (x[0] == "total", x[0])):
        print(f"{d:12} {n:9} {m:9} {100 * a / max(m, 1):6.1f}% {100 * b / max(m, 1):6.1f}% {100 * c / max(m, 1):7.1f}%")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-j", type=int, default=1)
    ap.add_argument("--un-sur", type=int, default=1, help="n'essaie qu'une mutation sur K, sans écrire le CSV")
    ap.add_argument("--resume", action="store_true", help="relit seulement tests/campagne.csv")
    ap.add_argument("domaines", nargs="*", help="tous si absent")
    a = ap.parse_args()
    if a.resume:
        with open(SORTIE, newline="") as f:
            resume(list(csv.reader(f))[1:])
    else:
        t = time.time()
        rows = campagne(a.j, a.domaines, a.un_sur)
        resume(rows)
        if a.un_sur == 1 and not a.domaines:
            with open(SORTIE, "w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows([CHAMPS, *rows])
        print(f"{time.time() - t:.0f} s")
