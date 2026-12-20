"""Banc de comparaison (phase 160) : l'interpréteur SH-4 tests/moteur/sh4.c, par ctypes.

L'état de départ est pso-ram.bin (jeu hors ligne, en ville ; seul vidage au code vierge). Une image modifiée y est
posée par ses différences avec l'original : les données vivantes du vidage restent. Voir docs/dc/262."""
import ctypes
import functools
import hashlib
import os
import pathlib
import shutil
import struct
import subprocess
import unittest

from common import BASE, DECOMP, EXE, exe

SRC = pathlib.Path(__file__).resolve().parent / "moteur" / "sh4.c"
DUMP = DECOMP / "dumps" / "pso-ram.bin"
CACHE = pathlib.Path(os.environ.get("PSO_CACHE", DECOMP.parent / "scratch" / "p160" / "cache"))
CC = shutil.which("gcc") or shutil.which("clang")
needs_banc = unittest.skipUnless(CC and DUMP.exists() and EXE.exists(), "absent : gcc, pso-ram.bin ou dp_address.dec")

RAM, ARENA, ARENA_SIZE = 0x8C000000, 0x8E000000, 0x40000
FPSCR = 0x00040000                                   # valeur du jeu (decomp/docs/arch/40 §4 : DN = 1, au plus proche)
STACK_LO, STACK = 0x8CFE0000, 0x8CFEF000             # pile des essais ; contrôlée libre par test_banc
ISSUES = ("retour", "faute", "matériel", "illégale", "limite", "trap")
REGS = ctypes.c_uint32 * 64
GARDE = [0x5AFE0000 + 0x101 * i for i in range(8, 15)]        # r8..r14 à l'entrée : une fonction doit les rendre


class Bruit(ctypes.Structure):
    _fields_ = [("reg", ctypes.c_uint32), ("off", ctypes.c_uint32), ("n", ctypes.c_uint32), ("amp", ctypes.c_float)]


@functools.lru_cache(None)
def lib(profil=False):
    flags = ["-O2", "-frounding-math", "-fno-strict-aliasing", "-ffp-contract=off", "-shared", "-fPIC"]
    if " fma" in pathlib.Path("/proc/cpuinfo").read_text():
        flags.append("-mfma")
    if profil:
        flags.append("-DPROFIL")
    h = hashlib.sha1(SRC.read_bytes() + " ".join(flags).encode()).hexdigest()[:12]
    so = CACHE / f"sh4-{h}.so"
    if not so.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = so.with_suffix(f".{os.getpid()}")
        subprocess.run([CC, *flags, "-o", str(tmp), str(SRC), "-lm"], check=True)
        tmp.replace(so)                              # plusieurs processus à la fois : remplacement atomique
    so = ctypes.CDLL(str(so))
    P, U = ctypes.c_void_p, ctypes.c_uint32
    so.sh4_new.restype, so.sh4_new.argtypes = P, [ctypes.c_char_p]
    so.sh4_free.argtypes = so.sh4_reset.argtypes = so.sh4_keep.argtypes = [P]
    so.sh4_poke.argtypes = so.sh4_peek.argtypes = [P, U, ctypes.c_char_p, U]
    so.sh4_stubs.argtypes = [P, P, P, U]
    so.sh4_watch.argtypes = [P, U]
    so.sh4_hardware.argtypes = so.sh4_approx.argtypes = [P, U]
    so.sh4_mark.argtypes = [P, U, U, U]
    so.sh4_seen.restype, so.sh4_seen.argtypes = P, [P]
    so.sh4_run.argtypes = [P, U, P, U, ctypes.c_int]
    so.sh4_writes.restype, so.sh4_writes.argtypes = U, [P, P, U, U, U]
    so.sh4_log.restype, so.sh4_log.argtypes = ctypes.POINTER(ctypes.c_uint32), [P]
    so.sh4_cover.restype, so.sh4_cover.argtypes = P, [P]
    so.sh4_cover_clear.argtypes = [P, U, U]
    so.sh4_shadow.argtypes = [P, U, U, U, U, U, P, U, P, U]
    so.sh4_shadow_result.argtypes = [P, P]
    so.sh4_diff.restype, so.sh4_diff.argtypes = U, [P, P, P, U, P, U]
    if profil:
        so.sh4_cost.restype, so.sh4_cost.argtypes = ctypes.c_uint64, [P]
        so.sh4_prof_clear.argtypes = [P]
        so.sh4_prof.argtypes = [P, P]
    return so


@functools.lru_cache(None)
def dump():
    return DUMP.read_bytes()


def runs(a, b):
    """Plages [(début, fin)] d'octets qui diffèrent, en décalages."""
    assert len(a) == len(b), "les images n'ont pas la même taille"
    out = []
    for p in range(0, len(a), 4096):
        if a[p:p + 4096] == b[p:p + 4096]:
            continue
        for i in range(p, min(p + 4096, len(a))):
            if a[i] != b[i]:
                if out and out[-1][1] == i:
                    out[-1][1] = i + 1
                else:
                    out.append([i, i + 1])
    return [tuple(x) for x in out]


class Resultat:
    __slots__ = ("issue", "ou", "pas", "r", "f", "ecrits", "n_ecrits", "suivis", "journal", "materiel")


class Banc:
    """image : exécutable (4 Mo, en 8C010000) ; segments : {adresse: octets} ajoutés (extension) ; ram : autre vidage."""

    def __init__(self, image=None, segments=None, ram=None, profil=False):
        self.l = lib(profil)
        self.c = self.l.sh4_new(ram or dump())
        self.image = image if image is not None else exe()
        if image is not None and image != exe():
            for a, b in runs(exe(), image):
                self.poke(BASE + a, image[a:b])
        for a, b in (segments or {}).items():
            self.poke(a, b)
        self._w = (ctypes.c_uint32 * 0x8000)()
        self._stubs = {}

    def __del__(self):
        if getattr(self, "c", None):
            self.l.sh4_free(self.c)
            self.c = None

    def poke(self, a, b):
        """Change l'état de départ (gardé par reset)."""
        if not self.l.sh4_poke(self.c, a, bytes(b), len(b)):
            raise ValueError(f"{a:08X} hors de la mémoire du banc")

    def figer(self):
        """L'état laissé par les run précédents devient l'état de départ."""
        self.l.sh4_keep(self.c)

    def peek(self, a, n):
        b = ctypes.create_string_buffer(n)
        if not self.l.sh4_peek(self.c, a, b, n):
            raise ValueError(f"{a:08X} hors de la mémoire du banc")
        return b.raw

    def w32(self, a, *v):
        self.poke(a, struct.pack(f"<{len(v)}I", *[x & 0xFFFFFFFF for x in v]))

    def r32(self, a):
        return struct.unpack("<I", self.peek(a, 4))[0]

    def stubs(self, d):
        """{adresse: valeur rendue} : fonctions remplacées ; leurs appels sont dans Resultat.journal."""
        self._stubs = dict(d)
        a = (ctypes.c_uint32 * (len(d) + 1))(*d)
        b = (ctypes.c_uint32 * (len(d) + 1))(*[v & 0xFFFFFFFF for v in d.values()])
        self.l.sh4_stubs(self.c, a, b, len(d))

    def materiel_factice(self, oui=True):
        """Lectures du matériel à 0, écritures notées ; sinon un accès arrête l'essai (issue « matériel »)."""
        self.l.sh4_hardware(self.c, int(oui))

    def suivre(self, a):
        """Compte les appels à une fonction (Resultat.suivis)."""
        self.l.sh4_watch(self.c, a)

    def marquer(self, a, n, ident):
        """Note des octets changés ; vus() dit lesquels le dernier run a lus ou exécutés."""
        self.l.sh4_mark(self.c, a, n, ident)

    def vus(self):
        b = ctypes.string_at(self.l.sh4_seen(self.c), 256)
        return {i for i in range(1, 256) if b[i]}

    def run(self, fn, args=(), fargs=(), pas=200000, suite=False, ecrits=True, r15=STACK, fpscr=FPSCR, r0=0, garde=True):
        """Appelle fn. args : r4.. ; fargs : bits de fr4... suite=True garde la mémoire du run précédent."""
        if not suite:
            self.l.sh4_reset(self.c)
        g = REGS()
        g[0] = r0
        if garde:
            g[8:15] = GARDE
        for i, v in enumerate(args):
            g[4 + i] = v & 0xFFFFFFFF
        for i, v in enumerate(fargs):
            g[20 + i] = v
        g[15], g[32] = r15, fpscr
        self.l.sh4_run(self.c, fn, g, pas, int(suite))
        x = Resultat()
        x.issue, x.ou, x.pas, x.suivis = ISSUES[g[33]], g[34], g[35], g[36]
        x.r, x.f = list(g[:16]), list(g[16:32])
        x.materiel = (g[59], g[60])                  # accès au matériel factice : nombre, hachage des écritures
        x.journal = []
        if g[37]:
            lg, names = self.l.sh4_log(self.c), list(self._stubs)
            x.journal = [(names[lg[5 * k]], *lg[5 * k + 1:5 * k + 5]) for k in range(min(g[37], 256))]
        x.ecrits, x.n_ecrits = b"", 0
        if ecrits:
            n = self.l.sh4_writes(self.c, self._w, 0x4000, STACK_LO, STACK)
            x.n_ecrits, x.ecrits = n, bytes(memoryview(self._w).cast("B")[:8 * min(n, 0x4000)])
        return x

    def couverture(self, a, n):
        """Un octet par demi-mot : exécuté ou non, depuis couverture_zero."""
        return ctypes.string_at(self.l.sh4_cover(self.c) + ((a - RAM) >> 1), n >> 1)

    def couverture_zero(self, a=RAM, n=0x1000000):
        self.l.sh4_cover_clear(self.c, a, n)


def ecrits(res):
    """{adresse: octet} des octets changés."""
    v = struct.unpack(f"<{len(res.ecrits) // 4}I", res.ecrits)
    return dict(zip(v[::2], v[1::2]))


def flottant(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def en_flottant(i):
    return struct.unpack("<f", struct.pack("<I", i))[0]
