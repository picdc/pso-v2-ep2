"""Scènes de référence et profil par fonction (phase 180, docs/dc/301).

python3 tests/profil.py                          coût de chaque scène : logique, dessin (cycles simulés)
python3 tests/profil.py zone4-foule-3pnj [-n 30] fonctions les plus chères de cette scène
--image X.bin                                    la même chose avec un exécutable modifié

Une scène est une copie de la mémoire prise en jeu (tests/jeu/scenes.py), avec le code d'origine. Elle reste hors du
dépôt : dossier PSO_SCENES, sommes dans tests/scenes.csv. Une image = la logique (TMainTask_run_task) puis le dessin
(TMainTask_render). Ni son, ni réseau, ni interruptions, ni puce graphique."""
import argparse
import bisect
import collections
import concurrent.futures
import csv
import ctypes
import functools
import hashlib
import multiprocessing
import os
import pathlib

from banc import Banc
from common import DECOMP, exe, functions

SCENES = pathlib.Path(os.environ.get("PSO_SCENES", DECOMP.parent / "scratch" / "p180" / "scenes"))
TABLE = pathlib.Path(__file__).resolve().parent / "scenes.csv"
LOGIQUE, DESSIN, TACHE = 0x8C03373C, 0x8C0337CC, 0x8C45C9C8
PILE = 0x8E03F000                                            # dans l'arène : le tas d'une scène va plus haut que celui de la ville
TALONS = {0x8C3BEE38: 1,                                     # kmiQueryFinishDMA : transfert fini
          0x8C37B636: 0, 0x8C37B640: 0, 0x8C37B67A: 0}       # l'horloge ne tourne pas : mêmes octets à chaque essai
MHZ = 200
N = 0x800000
FORK = multiprocessing.get_context("fork")                    # les vidages déjà lus sont partagés


def table():
    if not TABLE.exists():
        return {}
    with open(TABLE, newline="") as f:
        return {r["scene"]: r for r in csv.DictReader(f)}


@functools.lru_cache(2)
def lire(nom):
    b = (SCENES / f"{nom}.bin").read_bytes()
    r = table().get(nom)
    if r and hashlib.sha1(b).hexdigest() != r["sha1"]:
        raise SystemExit(f"{nom} : ce n'est pas la scène de tests/scenes.csv")
    return b


def presentes():
    return [n for n in table() if (SCENES / f"{n}.bin").exists()]


class Scene(Banc):
    def __init__(self, nom, image=None, profil=False):
        super().__init__(image, ram=lire(nom), profil=profil)
        self.nom = nom
        self.materiel_factice()
        self.l.sh4_approx(self.c, 1)
        self.stubs(TALONS)

    def phase(self, fn):
        x = self.run(fn, (TACHE,), pas=3 * 10**7, suite=True, ecrits=False, r15=PILE)
        if x.issue != "retour":
            raise RuntimeError(f"{self.nom} : {x.issue} en {x.ou:08X} pendant {'la logique' if fn == LOGIQUE else 'le dessin'}")
        return x

    def trame(self):
        self.phase(LOGIQUE)
        return self.phase(DESSIN)


def cout(nom, image=None, images=4, detail=False):
    """(cycles de logique, cycles de dessin) par image ; detail : [(propre, cumulé, instructions, défauts, appels)] par fonction."""
    s = Scene(nom, image, profil=True)
    for _ in range(2):                                       # caches et tampons remplis
        s.trame()
    r = []
    for fn in (LOGIQUE, DESSIN):
        s.l.sh4_prof_clear(s.c)
        for _ in range(images):
            s.phase(fn)
        t = round(s.l.sh4_cost(s.c) / images)
        r.append((t, par_fonction(s, images)) if detail else t)
    return r


def par_fonction(s, images):
    p = (ctypes.c_void_p * 5)()
    s.l.sh4_prof(s.c, p)
    t = [(ty * N).from_address(a) for a, ty in zip(p, [ctypes.c_uint64] * 2 + [ctypes.c_uint32] * 3)]
    deb = sorted(functions())
    r = collections.defaultdict(lambda: [0] * 5)
    vu = memoryview(t[2]).cast("B").cast("I")
    for k in range(0x8000, 0x250000):
        if vu[k]:
            f = r[deb[bisect.bisect_right(deb, 0x8C000000 + 2 * k) - 1]]
            f[0] += t[0][k]
            f[2] += t[2][k]
            f[3] += t[3][k]
    for a in deb:
        k = (a - 0x8C000000) >> 1
        if 0 <= k < N and t[4][k]:
            r[a][1], r[a][4] = t[1][k], t[4][k]
    return {a: [x / images for x in v] for a, v in r.items()}


def mesurer(nom, image=None):
    return nom, cout(nom, image)


def toutes(noms, image=None, j=4):
    with concurrent.futures.ProcessPoolExecutor(j, FORK) as ex:
        return dict(ex.map(mesurer, noms, [image] * len(noms)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", nargs="*")
    ap.add_argument("--image")
    ap.add_argument("-n", type=int, default=20, help="fonctions montrées")
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--noter", action="store_true", help="refait tests/scenes.csv à partir du dossier des scènes")
    a = ap.parse_args()
    img = pathlib.Path(a.image).read_bytes() if a.image else None
    ms = lambda c: f"{c / MHZ / 1000:5.1f} ms"
    if a.noter:
        TABLE.unlink(missing_ok=True)
        noms = sorted(f.stem for f in SCENES.glob("*.bin"))
        r = toutes(noms, None, a.j)
        with open(TABLE, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["scene", "sha1", "logique", "dessin"])
            w.writerows([n, hashlib.sha1(lire(n)).hexdigest(), *r[n]] for n in noms)
    if not a.scene:
        noms = presentes()
        print(f"{'scène':22} logique    dessin     total     (cycles simulés, {MHZ} MHz)")
        ref = table()
        for n, (lo, de) in toutes(noms, img, a.j).items():
            g = f"   {100 * (lo + de) / (int(ref[n]['logique']) + int(ref[n]['dessin'])) - 100:+.1f} %" if img else ""
            print(f"{n:22} {ms(lo)}   {ms(de)}   {ms(lo + de)}{g}")
        return
    for n in a.scene:
        for quoi, (t, f) in zip(("logique", "dessin"), cout(n, img, detail=True)):
            print(f"\n=== {n}, {quoi} : {ms(t)} par image\n propre  cumulé  instructions  défauts  appels")
            for ad, v in sorted(f.items(), key=lambda x: -x[1][0])[:a.n]:
                print(f" {100 * v[0] / t:5.1f} % {100 * v[1] / t:5.1f} % {v[2]:12.0f} {v[3]:8.0f} {v[4]:7.1f}  {ad:08X} {functions()[ad][0]}")


if __name__ == "__main__":
    main()
