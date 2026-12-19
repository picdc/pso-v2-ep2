"""Recensement des fonctions du jeu (phase 160, lot 1) : python3 tests/recensement.py [-j N] [--sans-mutations]

Essaie chaque fonction du code du jeu et la classe. Écrit tests/recensement.csv (adresses et chiffres seulement)."""
import argparse
import collections
import csv
import multiprocessing
import pathlib
import struct
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import essais as E  # noqa: E402
from banc import Banc, lib  # noqa: E402
from common import BASE, exe, functions  # noqa: E402

SORTIE = pathlib.Path(__file__).resolve().parent / "recensement.csv"
CHAMPS = ["adresse", "nom", "instructions", "essais", "couvertes", "mutations", "vues", "classe", "raison", "variantes"]
PROFOND = 0.8
SOCLE, GARDES = 24, 60                               # essais gardés d'office, et au plus


def classe(essais, couv, mut, vues):
    if not essais:
        return "a_preparer"
    if couv >= PROFOND and (mut == 0 or vues / mut >= PROFOND):
        return "testee"
    return "partielle"


def lot(args, detail=None):
    """detail : dictionnaire rempli avec {(fonction, adresse): vu} pour chaque mutation."""
    fns, muter = args
    b = E.regler(Banc())
    etat = {f: dict(issues=collections.Counter(), ou={}, couv=set(), ok=[], abi=set()) for f in fns}
    corps = {f: sorted(E.atteignables(f)) for f in fns}
    vides = {f: 0 for f in fns}
    for v in sorted(range(E.VARIANTES), key=lambda v: (v // (2 * E.ARENES), v % E.ARENES, v)):
        E.preparer(b, v)
        for f in fns:
            s = etat[f]
            # arrêt : tout est couvert, ou 100 essais de suite sans rien de neuf
            if len(s["ok"]) >= SOCLE and (len(s["couv"]) == len(corps[f]) or vides[f] > 100) or len(s["ok"]) >= GARDES:
                continue
            e = E.arguments(f, v)
            E.poser(b, e, v)
            lo, hi = corps[f][0], corps[f][-1] + 2
            b.couverture_zero(lo & ~1, hi - lo)
            x = E.jouer(b, f, e)
            s["issues"][x.issue] += 1
            vides[f] += 1
            if x.issue == "retour":
                c = b.couverture(lo, hi - lo)
                fait = {a for a in corps[f] if c[(a - lo) >> 1]}
                s["abi"].update(E.conserve(x))
                if fait - s["couv"]:
                    vides[f] = 0
                elif len(s["ok"]) >= SOCLE:
                    continue
                s["couv"] |= fait
                s["ok"].append((v, fait, E.vu(f, x)))
    mut = {f: [0, 0] for f in fns}
    if muter:
        # par variante, pour ne poser l'arène qu'une fois ; un mutant vu n'est plus essayé
        img, reste = exe(), {}
        for f in fns:
            for a in corps[f]:
                if a in etat[f]["couv"]:
                    m = E.mutation(struct.unpack_from("<H", img, a - BASE)[0])
                    if m is not None:
                        mut[f][0] += 1
                        reste[f, a] = m
        par_v = {}
        for f in fns:
            for v, fait, vu in etat[f]["ok"]:
                par_v.setdefault(v, []).append((f, fait, vu))
        for v in sorted(par_v, key=lambda v: (v % E.ARENES, v)):
            E.preparer(b, v)
            for f, fait, vu in par_v[v]:
                e = E.arguments(f, v)
                E.poser(b, e, v)
                for a in fait:
                    m = reste.get((f, a))
                    if m is None:
                        continue
                    lib().sh4_reset(b.c)
                    b.poke(a, struct.pack("<H", m))
                    if E.vu(f, E.jouer(b, f, e)) != vu:
                        mut[f][1] += 1
                        del reste[f, a]
                    lib().sh4_reset(b.c)
                    b.poke(a, img[a - BASE:a - BASE + 2])
        if detail is not None:
            for f in fns:
                for a in corps[f]:
                    if E.mutation(struct.unpack_from("<H", img, a - BASE)[0]) is not None:
                        detail[f, a] = a in etat[f]["couv"] and (f, a) not in reste
    out = []
    for f in fns:
        s, n = etat[f], len(corps[f])
        k = len(s["ok"])
        raison = "" if k else s["issues"].most_common(1)[0][0]
        if s["abi"]:
            raison = "registres changés : " + " ".join(sorted(s["abi"]))
        out.append([f"{f:08X}", functions()[f][0], n, k, len(s["couv"]), *mut[f], classe(k, len(s["couv"]) / n, *mut[f]), raison,
                    " ".join(str(v) for v, _f, _v in s["ok"])])
    return out


def recenser(fns, j=1, muter=True):
    E.vtables(), E.vivants(), E.signatures(), functions(), E.sauts(), lib()      # partagés par fork
    for v in range(E.ARENES):
        E.arene(v)
    paquets = [(fns[i:i + 60], muter) for i in range(0, len(fns), 60)]
    if j < 2:
        res = map(lot, paquets)
        return [r for x in res for r in x]
    with multiprocessing.get_context("fork").Pool(j) as p:
        return [r for x in p.imap(lot, paquets) for r in x]


def resume(rows):
    c = collections.Counter(r[7] for r in rows)
    n, k, m, v = (sum(int(r[i]) for r in rows) for i in (2, 4, 5, 6))
    print(f"{len(rows)} fonctions : " + ", ".join(f"{x} {y} ({100 * y / len(rows):.1f} %)" for x, y in c.most_common()))
    print(f"instructions exécutées : {k} / {n} ({100 * k / n:.1f} %)")
    if m:
        print(f"mutations vues : {v} / {m} ({100 * v / m:.1f} %)")
    print("à préparer, par raison :", dict(collections.Counter(r[8] for r in rows if r[7] == "a_preparer")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-j", type=int, default=12)
    ap.add_argument("--sans-mutations", action="store_true")
    ap.add_argument("--un-sur", type=int, default=1, help="n'essaie qu'une fonction sur N, sans écrire le CSV")
    a = ap.parse_args()
    t = time.time()
    r = recenser(E.fonctions_du_jeu()[::a.un_sur], a.j, not a.sans_mutations)
    resume(r)
    if a.un_sur == 1:
        with open(SORTIE, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([CHAMPS, *r])
    print(f"{time.time() - t:.0f} s")
