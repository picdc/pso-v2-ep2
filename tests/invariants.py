"""Invariants du jeu (phase 160) : ce qui doit rester vrai sur l'original et sur toute image modifiée.

Chaque règle est une fonction banc -> liste de fautes (vide si elle tient). Son énoncé, sa preuve dans le code et sa
mutation témoin (un changement qui doit la faire échouer) sont dans tests/invariants.csv.
Ajouter une règle : la fonction ici, la ligne là-bas ; tests/test_invariants.py refuse une règle sans témoin."""
import collections
import csv
import functools
import pathlib
import random
import struct
import zlib

import essais as E
from banc import ARENA, Banc, en_flottant
from common import functions

REGISTRE = pathlib.Path(__file__).resolve().parent / "invariants.csv"
REGLES = collections.OrderedDict()
OBJ, STATS, TAMPON, SPHERES = ARENA + 0x1000, ARENA + 0x2000, ARENA + 0x3000, ARENA + 0x5000
HP, MAX_HP, TP = OBJ + 0x330, OBJ + 0x198, OBJ + 0x332
PART2P, DRAPEAUX = 0x8C4EC4E4, 0x8C4EC1E0
VALEURS = (0, 1, 2, 7, 50, 999, 1000, 9999)


@functools.lru_cache(None)
def noms():
    d = {}
    for a, (n, _k) in functions().items():
        d.setdefault(n, a)
    return d


def regle(ident):
    def deco(f):
        REGLES[ident] = f
        return f
    return deco


def registre():
    with open(REGISTRE, newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


class Appel:
    """Appelle les fonctions par leur nom ; une fonction qui ne rend pas la main ou perd un registre est une faute."""

    def __init__(self, banc, neuf=(), neuve=None):
        self.b, self.neuf, self.fautes, self._neuve = banc, neuf, [], neuve

    def neuve(self):
        """Autre console, dans l'état de départ, avec la même image ; ses fautes sont aussi les nôtres."""
        k = Appel(self._neuve(), self.neuf, self._neuve)
        k.fautes = self.fautes
        return k

    def __call__(self, nom, *args, fargs=(), suite=False, pas=200000):
        x = self.b.run(noms()[nom], args, fargs, pas=pas, r15=E.SP, suite=suite)
        if x.issue != "retour":
            self.fautes.append(f"{nom} : {x.issue} en {x.ou:08X}")
        elif E.conserve(x):
            self.fautes.append(f"{nom} : registres perdus {E.conserve(x)}")
        return x

    def s16(self, a):
        return struct.unpack("<h", self.b.peek(a, 2))[0]

    def p16(self, a, v):
        self.b.poke(a, struct.pack("<H", v & 0xFFFF))

    def faux(self, d):
        """Remplace des fonctions par une valeur rendue (en plus des appels au BIOS)."""
        self.b.stubs(dict.fromkeys(E.BIOS, 0) | {noms()[n]: v for n, v in d.items()})


# ---- points de vie, meseta, expérience -------------------------------------------------------------------------
@regle("PV-1")
def pv_retrait(j):
    for hp in VALEURS:
        for n in (-1, *VALEURS):                     # un retrait négatif est refusé
            j.p16(HP, hp), j.p16(MAX_HP, 9999)
            x = j("entity_subtract_hp", OBJ, n)
            if j.s16(HP) != max(0, hp - max(n, 0)) or x.r[0] != (0 <= n <= hp):
                yield f"{hp} - {n} donne {j.s16(HP)}, rend {x.r[0]}"


@regle("PV-2")
def pv_ajout(j):
    for hp in VALEURS:
        for n in (-1, *VALEURS):
            for m in (hp, hp + 1, 9999):
                j.p16(HP, hp), j.p16(MAX_HP, m)
                x = j("entity_add_hp", OBJ, n)
                if j.s16(HP) != min(m, hp + max(n, 0)) or x.r[0] != (n >= 0 and hp + n <= m):
                    yield f"{hp} + {n}, plafond {m} : {j.s16(HP)}"


@regle("PV-3")
def pv_pose(j):
    for m in VALEURS:
        for hp in (-32768, -1, *VALEURS, 32767):
            j.p16(HP, 5), j.p16(MAX_HP, m)
            j("entity_set_hp_clamped", OBJ, hp)
            if j.s16(HP) != min(m, max(0, hp)):
                yield f"pose {hp}, plafond {m} : {j.s16(HP)}"


@regle("PT-1")
def pt_retrait(j):
    for tp in VALEURS:
        for n in VALEURS:
            j.p16(TP, tp)
            x = j("entity_subtract_tp", OBJ, n)
            if j.s16(TP) != max(0, tp - n) or x.r[0] != (tp >= n):
                yield f"{tp} - {n} donne {j.s16(TP)}"


@regle("MES-1")
def meseta(j):
    j.b.w32(OBJ + 0x184, STATS)
    for a in (0, 1, 500000, 999998, 999999):
        for n in (0, 1, 2, 499999, 500000, 999999):
            j.b.w32(STATS + 0x20, a)
            x = j("player_add_meseta", OBJ, n)
            if j.b.r32(STATS + 0x20) != min(999999, a + n) or x.r[0] != (a + n <= 999999):
                yield f"{a} + {n} : {j.b.r32(STATS + 0x20)}"


@regle("EXP-1")
def exp_plafond(j):
    j.b.w32(OBJ + 0x184, STATS)
    for a in (0, 1, 99999998, 99999999):
        for n in (0, 1, 2, 5000):
            j.b.w32(STATS + 0x1C, a)
            x = j("TObjAction_add_exp", OBJ, n)
            if j.b.r32(STATS + 0x1C) != min(99999999, a + n) or x.r[0] != (a + n <= 99999999):
                yield f"{a} + {n} : {j.b.r32(STATS + 0x1C)}"


@regle("EXP-2")
def exp_joueur(j):
    j.b.w32(OBJ + 0x184, STATS)
    for zone in (0, 1):
        for classe in (0, 4, 8):
            j.faux({"is_current_area_field": zone, "TObjPlayer_get_class": classe})
            m = j("player_get_max_level_exp", OBJ).r[0]
            for a in (0, 1000, m - 1, m):
                for n in (0, 1, 2, 5000):
                    j.b.w32(STATS + 0x1C, a)
                    j("TObjPlayer_add_exp", OBJ, n)
                    if j.b.r32(STATS + 0x1C) != (min(m, a + n) if zone else a):
                        yield f"zone {zone}, {a} + {n}, plafond {m} : {j.b.r32(STATS + 0x1C)}"


@regle("NIV-1")
def niveaux_croissants(j):
    for c in range(9):
        e = [j.b.r32(j("player_get_level_delta", c, n).r[0] + 8) for n in range(200)]
        if e[0] != 0 or any(p >= q for p, q in zip(e, e[1:])):
            yield f"classe {c} : seuils d'expérience non croissants"
        for n, v in ((-5, e[0]), (200, e[199]), (9999, e[199])):
            if j.b.r32(j("player_get_level_delta", c, n).r[0] + 8) != v:
                yield f"classe {c}, niveau {n} : hors de la table"


@regle("NIV-2")
def stats_plafonnees(j):
    for c in range(9):
        m = struct.unpack("<6h", j.b.peek(j("class_get_max_stats", c).r[0], 12))
        avant = (0,) * 6
        for n in (0, 1, 2, 10, 50, 99, 150, 199):
            j("class_stats_add_level_gains", c, n, TAMPON)
            s = struct.unpack("<6h", j.b.peek(TAMPON, 12))
            if any(not p <= v <= w for p, v, w in zip(avant, s, m)):
                yield f"classe {c}, niveau {n} : {s}, plafond {m}"
            avant = s


# ---- combat ----------------------------------------------------------------------------------------------------

@regle("ALEA-1")
def alea(j):
    for seq in (0xF, 0x10):
        j.faux({"get_current_sequence": seq})
        for graine in range(40):
            j("PSOV2Encryption_init", OBJ + 0x1D4, graine)
            etat = j.b.peek(OBJ + 0x1D4, 0xE8)
            for _ in range(3):
                f = en_flottant(j("entity_rand_float", OBJ, suite=True).f[0])
                if not 0.0 <= f < 1.0:
                    yield f"suite {seq:X}, graine {graine} : {f}"
            if (j.b.peek(OBJ + 0x1D4, 0xE8) != etat) != (seq != 0xF):
                yield f"suite {seq:X} : générateur de l'entité {'non avancé' if seq != 0xF else 'avancé'}"


# ---- réseau, sauvegarde ----------------------------------------------------------------------------------------
@regle("CHIF-1")
def chiffrement(j):
    rng = random.Random(1)
    for graine in (0, 1, 0x12345678, 0xFFFFFFFF):
        clair = bytes(rng.randrange(256) for _ in range(0x200))
        j.b.poke(TAMPON, clair)
        j("PSOV2Encryption_init", OBJ, graine)
        j("PSOV2Encryption_encrypt", OBJ, TAMPON, 0x200, suite=True)
        code = j.b.peek(TAMPON, 0x200)
        j("PSOV2Encryption_init", OBJ, graine, suite=True)
        suite = [j("PSOV2Encryption_next", OBJ, suite=True).r[0] for _ in range(0x80)]
        if struct.pack("<128I", *suite) != bytes(a ^ b for a, b in zip(clair, code)):
            yield f"graine {graine:X} : le flux n'est pas celui de PSOV2Encryption_next"
        j("PSOV2Encryption_init", OBJ, graine, suite=True)
        j("PSOV2Encryption_encrypt", OBJ, TAMPON, 0x200, suite=True)
        if code == clair or j.b.peek(TAMPON, 0x200) != clair:
            yield f"graine {graine:X} : deux passages ne rendent pas le texte clair"


@regle("CRC-1")
def crc(j):
    rng = random.Random(2)
    for n in (0, 1, 3, 4, 77, 1000):
        d = bytes(rng.randrange(256) for _ in range(n))
        j.b.poke(TAMPON, d)
        if (r := j("crc32_compute", TAMPON, n).r[0]) != zlib.crc32(d):
            yield f"{n} octets : {r:08X}"


@regle("SAUV-1")
def drapeaux_sauves(j):
    src = bytes(random.Random(3).randrange(256) for _ in range(0x200))
    for seq in (0xF, 0x10):
        j.faux({"get_current_sequence": seq, "quest_run_exit_thread": 0})
        j.b.w32(PART2P, TAMPON)
        j.b.poke(TAMPON, b"\xA5" * 0x400), j.b.poke(DRAPEAUX, src)
        j("quest_flags_save_to_char_file")
        want = b"\xA5" * 0x44 + (src if seq != 0x10 else b"\xA5" * 0x200) + b"\xA5" * 0x1BC
        if j.b.peek(TAMPON, 0x400) != want:
            yield f"suite {seq:X} : fiche fausse ou débordement"


# ---- objets ----------------------------------------------------------------------------------------------------
@regle("OBJET-1")
def objet_aller_retour(j):
    rng = random.Random(4)
    for t in range(4):
        for k in range(0x63 if t == 2 else 0xC0):        # au-delà, l'octet de niveau qui porte le type de mag déborde
            d = bytearray(rng.randrange(1, 100) for _ in range(20))
            d[0], d[1] = t, k
            if t == 0:
                d[5] = 0
            elif t == 2:
                d[2] = 200
            else:
                d[1], d[2], d[3] = rng.randrange(1, 4), k, 0
            j.b.poke(TAMPON, bytes(d))
            j("item_encode_v2_data", TAMPON)
            j("item_decode_v2_data", TAMPON, suite=True)
            if (g := j.b.peek(TAMPON, 20)) != d:
                yield f"{bytes(d).hex()} devient {g.hex()}"


# ---- structure de l'image --------------------------------------------------------------------------------------
def valable(j, a):
    """Une entrée de table mène au début d'une fonction du jeu, ou dans du code ajouté déclaré."""
    return a in functions() or a % 2 == 0 and any(p <= a < q for p, q in j.neuf)


@regle("TABLE-1")
def tables_virtuelles(j):
    for r in E._csv("vtables.csv"):
        v = int(r["vtable"], 16)
        if v < E.TEXTE[0] + 0x2F0000:                # la vtable en .bss n'est pas dans l'image
            for k in range(int(r["n_methods"])):
                if not valable(j, a := j.b.r32(v + 8 + 4 * k)):
                    yield f"vtable {v:08X}, méthode {k} : {a:08X}"


@regle("TABLE-2")
def tables_reseau_quetes(j):
    from test_code_image import OPCODES, SUB_TABLE
    vus, a = set(), SUB_TABLE
    while (n := struct.unpack("<HHI", j.b.peek(a, 8)))[0] and len(vus) < 1000:
        if n[0] in vus or not 1 <= n[1] <= 7 or not valable(j, n[2]):
            yield f"sous-commande 6x{n[0]:02X} : drapeaux {n[1]:X}, {n[2]:08X}"
        vus.add(n[0])
        a += 8
    for i in range(512):
        d, h = j.b.r32(OPCODES + 8 * i), j.b.r32(OPCODES + 8 * i + 4)
        if (d or h) and not (valable(j, d) and valable(j, h)):
            yield f"opcode de quête {i:03X} : {d:08X}, {h:08X}"


PERMIS = []


def verifier(image=None, segments=None, neuf=(), ids=None, mutation=None, assez=6, permis=()):
    """{id: [fautes]} des règles qui ne tiennent pas. mutation = (adresse, octets) posée avant chaque règle.
    permis : [(début, fin)] de la mémoire où l'image peut écrire autre chose que l'original (tests/comparer.py)."""
    out = {}
    PERMIS[:] = permis
    for ident, f in REGLES.items():
        if ids and ident not in ids:
            continue
        def neuve():
            b = E.regler(Banc(image, segments))
            E.preparer(b, 0)
            if mutation:
                b.poke(*mutation)
            return b
        j, fautes = Appel(neuve(), neuf, neuve), []
        for x in f(j):
            fautes.append(x)
            if len(fautes) + len(j.fautes) >= assez:
                break
        if fautes + j.fautes:
            out[ident] = (fautes + j.fautes)[:assez]
    return out


import invariants_sauvegarde  # noqa: E402,F401 (ajoute ses règles à REGLES)
import invariants_combat  # noqa: E402,F401
import invariants_objets  # noqa: E402,F401
import invariants_reseau  # noqa: E402,F401
import invariants_quetes  # noqa: E402,F401
import invariants_moteur  # noqa: E402,F401
import invariants_menus  # noqa: E402,F401
