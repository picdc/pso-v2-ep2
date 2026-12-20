"""Filet de non-régression des optimisations (phase 180, docs/dc/301) : jumeaux, ombre, budget.

python3 tests/jumeaux.py --image X.bin [--scenes a,b] [--images 600] [--ignorer 8C4800A0-8C480140]

Jumeaux : le jeu d'origine et l'image modifiée jouent la même scène avec la même manette. Après chaque logique et chaque
dessin, la mémoire et les écritures au matériel doivent être les mêmes, sauf le code changé et les plages --ignorer.
Budget : le coût simulé de chaque scène ne doit pas monter de plus de 2 %.
Ombre (fonction ombre, pour les tests) : à chaque vrai appel d'une fonction, sa remplaçante part du même état ; puis les
entrées sont bousculées et on recommence."""
import argparse
import concurrent.futures
import ctypes
import pathlib
import random
import struct
import sys

import profil
from banc import ARENA, Bruit, runs
from common import BASE, exe, functions
from profil import DESSIN, FORK, LOGIQUE, Scene

MANETTE = 0x8C42D6C0
CHAMPS = dict(on=0, off=4, press=8, release=0xC, x=0x14, y=0x16, mag=0x1C, on2=0x34, press2=0x38)      # PadState
A, B, X = 0x4, 0x2, 0x400                                    # boutons du Katana
SEUIL = 1.02
RAISONS = {1: "issue de la fonction", 2: "octet écrit par l'original, pas par la remplaçante (ou autre valeur)",
           3: "octet écrit par la remplaçante seulement", 4: "r0", 5: "fr0", 6: "registre r à préserver",
           7: "registre fr à préserver", 8: "fpscr", 9: "écritures au matériel"}


def manette(graine):
    """Suite de manettes : le stick tourne, des boutons sont pressés. La même pour la même graine."""
    g, tenu, x, y = random.Random(graine), 0, 0, 0
    while True:
        if g.random() < 0.1:
            x, y = g.choice([(0, 0), (0, -110), (110, 0), (-110, 0), (80, 80), (-80, -80), (0, 110)])
        avant, tenu = tenu, (g.choice([A, B, X]) if g.random() < 0.35 else 0)
        oui = tenu & ~avant
        mag = min((x * x + y * y) ** 0.5 / 128, 1.0)
        dirs = (0x200000 if y > 48 else 0x100000 if y < -48 else 0) | (0x800000 if x > 48 else 0x400000 if x < -48 else 0)
        yield tenu, oui, avant & ~tenu, x, y, mag, dirs


def poser(b, m):
    tenu, oui, lache, x, y, mag, dirs = m
    v = dict(on=tenu, off=~tenu, press=oui, release=lache, on2=tenu | dirs, press2=oui)
    for k, w in v.items():
        b.poke(MANETTE + CHAMPS[k], struct.pack("<I", w & 0xFFFFFFFF))
    b.poke(MANETTE + CHAMPS["x"], struct.pack("<h", x))
    b.poke(MANETTE + CHAMPS["y"], struct.pack("<h", y))
    b.poke(MANETTE + CHAMPS["mag"], struct.pack("<f", mag))


def plages(l):
    f = [x for p in l for x in p]
    return (ctypes.c_uint32 * max(len(f), 1))(*f), len(l)


def jumeaux(nom, image, images=120, ignorer=(), graine=1):
    """None si tout est égal ; sinon (trame, phase, [adresses différentes], nombre)."""
    a, b = Scene(nom), Scene(nom, image)
    o = exe()
    ign, n = plages([(BASE + p, BASE + q) for p, q in runs(o, image)] + list(ignorer))
    out = (ctypes.c_uint32 * 8)()
    for k, m in zip(range(images), manette(graine)):
        poser(a, m), poser(b, m)
        for phase in (LOGIQUE, DESSIN):
            quoi = "logique" if phase == LOGIQUE else "dessin"
            x = a.phase(phase)
            try:
                y = b.phase(phase)
            except RuntimeError as e:
                return k, quoi, str(e), 0
            d = a.l.sh4_diff(a.c, b.c, out, 8, ign, n)
            if d:
                return k, quoi, [f"{v:08X}" for v in out[:min(d, 8)]], d
            if x.materiel != y.materiel:
                return k, quoi, "écritures au matériel", abs(x.materiel[0] - y.materiel[0])
    return None


def ombre(nom, fn, code, ret=1, bruit=(), tours=0, images=3, ignorer=(), graine=1):
    """code : octets de la remplaçante, posés dans l'arène (sans appel relatif vers l'extérieur).
    bruit : (registre, décalage, nombre de flottants, amplitude), ou (registre, bits à changer au hasard, 0, 0). Rend (cas joués, écarts, premier écart)."""
    s = Scene(nom)
    s.poke(ARENA, code)
    bs = (Bruit * max(len(bruit), 1))(*[Bruit(*x) for x in bruit])
    ign, n = plages(ignorer)
    s.l.sh4_shadow(s.c, fn, ARENA, ret, tours, graine, bs, len(bruit), ign, n)
    for _k, m in zip(range(images), manette(graine)):
        poser(s, m)
        s.trame()
    r = (ctypes.c_uint32 * 42)()
    s.l.sh4_shadow_result(s.c, r)
    p = r[2:]
    return r[0], r[1], r[1] and f"{RAISONS[p[0]]} ; {p[1]:X} : {p[2]:08X} / {p[3]:08X} ; r4..r7 {' '.join(f'{x:08X}' for x in p[8:12])}"


def copie(fn):
    """Le code d'origine de fn, réserve de constantes comprise, pour le poser ailleurs."""
    n = functions()[fn][1]
    deb = sorted(functions())
    fin = next(a for a in deb if a >= fn + n)
    return exe()[fn - BASE:fin - BASE]


def mutants(fn, executees):
    """(décalage, code abîmé) : une instruction exécutée changée à la fois."""
    c = copie(fn)
    regles = [(0xFF00, 0x8900, 0x8B00), (0xFF00, 0x8B00, 0x8900), (0xFF00, 0x8D00, 0x8F00), (0xFF00, 0x8F00, 0x8D00),   # sauts inversés
              (0xF00F, 0xF000, 0xF001), (0xF00F, 0xF001, 0xF000), (0xF00F, 0xF002, 0xF000), (0xF00F, 0xF003, 0xF002),   # fadd, fsub, fmul, fdiv
              (0xF00F, 0xF005, 0xF004), (0xF00F, 0xF00E, 0xF002), (0xF0FF, 0xF04D, 0x0009), (0xF0FF, 0xF0ED, 0x0009),   # fcmp, fmac, fneg, fipr
              (0xF00F, 0x2009, 0x200B), (0xF00F, 0x300C, 0x3008), (0xF00F, 0x3003, 0x3007), (0xF00F, 0x3007, 0x3003)]   # and, add, cmp
    for d in executees:
        w = struct.unpack_from("<H", c, d)[0]
        for masque, avant, apres in regles:
            if w & masque == avant:
                m = bytearray(c)
                struct.pack_into("<H", m, d, w & ~masque & 0xFFFF | apres)
                yield d, bytes(m)
        if w >> 12 == 7 and w & 0xFF:                        # add #i : constante décalée de 4
            m = bytearray(c)
            struct.pack_into("<H", m, d, w & 0xFF00 | (w + 4 & 0xFF))
            yield d, bytes(m)


def executees(nom, fn, images=2, **k):
    """Décalages des instructions de fn exécutées dans la scène, entrées bousculées comprises."""
    s = Scene(nom)
    s.poke(ARENA, copie(fn))
    bruit = k.get("bruit", ())
    s.l.sh4_shadow(s.c, fn, ARENA, 0, k.get("tours", 0), 1, (Bruit * max(len(bruit), 1))(*[Bruit(*x) for x in bruit]), len(bruit), None, 0)
    for _k, m in zip(range(images), manette(1)):
        poser(s, m)
        s.trame()
    v = s.couverture(fn, functions()[fn][1])
    return [2 * i for i, x in enumerate(v) if x]


def un(nom, image, images, ignorer):
    return nom, jumeaux(nom, image, images, ignorer), profil.cout(nom, image)


def verifier(image, noms, images=120, ignorer=(), j=4, dire=print):
    """Jumeaux et budget sur toutes les scènes. Rend le nombre de fautes."""
    ref, fautes = profil.table(), 0
    with concurrent.futures.ProcessPoolExecutor(j, FORK) as ex:
        for nom, e, (lo, de) in ex.map(un, noms, *[[v] * len(noms) for v in (image, images, ignorer)]):
            avant = int(ref[nom]["logique"]) + int(ref[nom]["dessin"])
            g = (lo + de) / avant
            ok = e is None and g <= SEUIL
            fautes += not ok
            dire(f"{'OK   ' if ok else 'FAUTE'} {nom:22} {100 * g - 100:+6.2f} % de temps  "
                 f"{f'{images} trames égales' if e is None else f'trame {e[0]}, {e[1]} : {e[2]} ({e[3]})'}")
    return fautes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--image", required=True)
    ap.add_argument("--scenes")
    ap.add_argument("--images", type=int, default=120)
    ap.add_argument("--ignorer", default="", help="plages de travail, séparées par des virgules : 8C4800A0-8C480140")
    ap.add_argument("-j", type=int, default=4)
    a = ap.parse_args()
    ign = [tuple(int(x, 16) for x in p.split("-")) for p in a.ignorer.split(",") if p]
    noms = a.scenes.split(",") if a.scenes else profil.presentes()
    f = verifier(pathlib.Path(a.image).read_bytes(), noms, a.images, ign, a.j)
    print(f"{f} faute(s) sur {len(noms)} scènes")
    sys.exit(f > 0)


if __name__ == "__main__":
    main()
