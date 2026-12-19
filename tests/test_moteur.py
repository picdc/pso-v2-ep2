"""Le moteur de comparaison rend les mêmes résultats que qemu-sh4 : instructions une à une, puis vraies fonctions."""
import concurrent.futures
import random
import struct
import unittest

from banc import FPSCR, STACK, STACK_LO, Banc, dump, ecrits, needs_banc
from common import BASE, exe, functions
from test_code_machine import Machine, Script, needs_qemu

CODE, CTX, DATA = 0x8CA00000, 0x8CB00000, 0x8CC00000        # tas libre du vidage, même place dans les deux bancs
GARDE = 0x8CC80000
WORDS = 36                                                  # fr0..15, mach, macl, fpul, T, fpscr, r0..r14


def modeles():
    """(nom, opcode à n et m près, genre). Genres : a calcul, l lecture par Rm, s écriture par Rn, f flottant."""
    out = []
    for name, w in dict(mul=0x0007, xtrct=0x200D, tst=0x2008, and_=0x2009, xor=0x200A, or_=0x200B, cmpstr=0x200C, muluw=0x200E,
                        mulsw=0x200F, div0s=0x2007, eq=0x3000, hs=0x3002, ge=0x3003, div1=0x3004, dmulu=0x3005, hi=0x3006,
                        gt=0x3007, sub=0x3008, subc=0x300A, subv=0x300B, add=0x300C, dmuls=0x300D, addc=0x300E, addv=0x300F,
                        shad=0x400C, shld=0x400D, mov=0x6003, not_=0x6007, swapb=0x6008, swapw=0x6009, negc=0x600A,
                        neg=0x600B, extub=0x600C, extuw=0x600D, extsb=0x600E, extsw=0x600F).items():
        out.append((name, w, "a"))
    for i in (0x00, 0x10, 0x20, 0x01, 0x11, 0x21, 0x04, 0x05, 0x15, 0x24, 0x25, 0x08, 0x18, 0x28, 0x09, 0x19, 0x29, 0x0A, 0x1A, 0x5A):
        out.append((f"4n{i:02X}", 0x4000 | i, "n"))
    for i in (0x0029, 0x000A, 0x001A, 0x005A):
        out.append((f"0n{i:02X}", i, "n"))
    out += [("div0u", 0x0019, "0"), ("clrt", 0x0008, "0"), ("sett", 0x0018, "0"), ("clrmac", 0x0028, "0"), ("nop", 9, "0")]
    out += [("addi", 0x7000, "i"), ("movi", 0xE000, "i"), ("cmpim", 0x8800, "i0"), ("tsti", 0xC800, "i0"), ("andi", 0xC900, "i0"),
            ("xori", 0xCA00, "i0"), ("ori", 0xCB00, "i0")]
    for i in (0, 1, 2, 4, 5, 6):
        out += [(f"ld{i}", 0x6000 | i, "l"), (f"st{i}", 0x2000 | i, "s")]
    out += [("ldd", 0x5000, "ld"), ("std", 0x1000, "sd"), ("ldrb", 0x000C, "lr"), ("ldrw", 0x000D, "lr"), ("ldrl", 0x000E, "lr"),
            ("strb", 0x0004, "sr"), ("strw", 0x0005, "sr"), ("strl", 0x0006, "sr"), ("ldb0", 0x8400, "l8"), ("ldw0", 0x8500, "l8"),
            ("stb0", 0x8000, "s8"), ("stw0", 0x8100, "s8"), ("macl", 0x000F, "mm"), ("macw", 0x400F, "mm"), ("tas", 0x401B, "t")]
    for i in range(6):
        out.append((f"f{i}", 0xF000 | i, "f"))
    out += [("fmac", 0xF00E, "f"), ("fmov", 0xF00C, "f"), ("fld", 0xF008, "l"), ("fldp", 0xF009, "l"), ("fst", 0xF00A, "s"),
            ("fstp", 0xF00B, "s"), ("fldr", 0xF006, "lr"), ("fstr", 0xF007, "sr")]
    for i in (0, 1, 2, 3, 4, 5, 6, 8, 9):
        out.append((f"fD{i}", 0xF00D | i << 4, "n"))
    out.append(("fipr", 0xF0ED, "n"))
    out += [(f"d{i}", 0xF000 | i, "dd") for i in range(6)] + [(f"dD{i}", 0xF00D | i << 4, "dn") for i in (2, 3, 4, 5, 6, 10, 11)]
    return out


def cas(rng, k, name, w, g):
    """(opcode, contexte, 64 octets de données)."""
    entier = lambda: rng.choice([0, 1, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(8),
                                 -rng.getrandbits(8) & 0xFFFFFFFF])
    reel = lambda: rng.choice([0, 0x80000000, 0x3F800000, 0x7F800000, 0xFF800000, 0x7FBFFFFF, struct.unpack("<I", struct.pack("<f", rng.uniform(-1e3, 1e3)))[0],
                               struct.unpack("<I", struct.pack("<f", rng.uniform(-1, 1) * 10 ** rng.randrange(-30, 30)))[0], rng.getrandbits(31) & 0x7F7FFFFF | 0x800000])
    r, fr = [entier() for _ in range(15)], [reel() for _ in range(16)]
    fpul, fps = (reel() if name == "dD10" else entier()), rng.choice([FPSCR, 0x40001, 0x40000])
    n, m, here = rng.randrange(15), rng.randrange(15), DATA + 64 * k + 32
    op = w | n << 8 | m << 4
    if name == "div1":                                       # écart de qemu si rm = 0, voir Contre_manuel ; n = m : jamais émis
        m = (n + 1) % 15 if n == m else m
        r[m] = r[m] or 3
        op = w | n << 8 | m << 4
    if g == "n" or g == "dn":
        op = w | n << 8
    elif g == "0":
        op = w
    elif g == "i":
        op = w | n << 8 | rng.randrange(256)
    elif g == "i0":
        op = w | rng.randrange(256)
    elif g[0] in "ls" and g != "ld8":
        p = m if g[0] == "l" else n
        r[p] = here + 4 * rng.randrange(-3, 3)
        if g[1:] == "d":
            op = w | n << 8 | m << 4 | rng.randrange(4)
        elif g[1:] == "8":
            p = m
            r[p] = here
            op = w | p << 4 | rng.randrange(8)
        elif g[1:] == "r":
            r[0] = 4 * rng.randrange(-3, 4)
            if p == 0:
                op, p = (w | n << 8 | 1 << 4, 1) if g[0] == "l" else (w | 1 << 8 | m << 4, 1)
            r[p] = here
    elif g == "mm":
        if n == m:                                           # idem
            m = (n + 1) % 15
            op = w | n << 8 | m << 4
        r[n], r[m] = here, here + 8
    elif g == "t":
        r[n], op = here + rng.randrange(8), w | n << 8
    if g[0] == "d":
        fps |= 0x80000
        op &= ~0x0110 if g == "dd" else ~0x0100
        for i in range(0, 16, 2):
            d = rng.choice([0.0, 1.0, -1.5, rng.uniform(-1e6, 1e6), rng.uniform(-1, 1) * 10 ** rng.randrange(-20, 20)])
            fr[i + 1], fr[i] = struct.unpack("<2I", struct.pack("<d", d))
    return op & 0xFFFF, [x & 0xFFFFFFFF for x in (*fr, entier(), entier(), fpul, rng.randrange(2), fps, *r)], rng.randbytes(64)


def bloc(at, op, ctx):
    """Charge tout le contexte, exécute op, le range à la même place."""
    h = [0xDF00] + [0xF0F9 | i << 8 for i in range(16)] + [0x4F06, 0x4F16, 0x4F56, 0x60F6, 0x4001, 0x4F66]
    h += [0x60F6 | i << 8 for i in range(15)] + [op] + [0x2F06 | i << 4 for i in range(14, -1, -1)]
    # puis T, FPSCR, FPUL, MACL, MACH ; FPSCR remis à 0 ; fr15..fr0
    h += [0x0029, 0x4F62, 0x2F06, 0x4F52, 0x4F12, 0x4F02, 0xE100, 0x416A] + [0xFF0B | i << 4 for i in range(15, -1, -1)]
    if len(h) % 2:
        h.append(0x0009)
    h += [0xA002, 0x0009]                                                    # bra après le mot
    pool = at + 2 * len(h)
    h[0] |= (pool - (at & ~3) - 4) // 4
    return struct.pack(f"<{len(h)}HI", *h, ctx)


TETE = 32


def cadre(code):
    """Garde pr, r8..r14 et la pile (les blocs écrasent tout) autour de la suite de blocs."""
    h = [0x4F22] + [0x2F06 | i << 4 for i in range(8, 15)]                   # 8 demi-mots
    h += [0xD101, 0x21F2, 0xA004, 0x0009]                                    # r15 rangé en GARDE ; saut à TETE
    tete = struct.pack("<12HI", *h, GARDE) + bytes(4)
    assert len(tete) == TETE
    fin = [0xD103, 0x6F12] + [0x60F6 | i << 8 for i in range(14, 7, -1)] + [0x4F26, 0x000B, 0x0009]
    assert len(fin) % 2 == 0 and len(code) % 4 == 0
    fin[0] = 0xD100 | (2 * len(fin) - 4) // 4
    return tete + code + struct.pack(f"<{len(fin)}HI", *fin, GARDE)


@needs_banc
@needs_qemu
class Contre_qemu(unittest.TestCase):
    maxDiff = None

    def test_instructions(self):
        rng, code, ctxs, data, qui = random.Random(160), b"", b"", b"", []
        for name, w, g in modeles():
            for _ in range(25):
                op, ctx, dat = cas(rng, len(qui), name, w, g)
                code += bloc(CODE + TETE + len(code), op, CTX + 4 * WORDS * len(qui))
                ctxs += struct.pack(f"<{WORDS}I", *ctx)
                data += dat
                qui.append((name, op, ctx))
        seg = {CODE: cadre(code), CTX: ctxs, DATA: data}
        q = Machine(exe(), extra=seg).run(Script().call(CODE, keep=False).dump(CTX, len(ctxs)).dump(DATA, len(data)))
        b = Banc(segments=seg)
        x = b.run(CODE, pas=10 ** 7, ecrits=False)
        self.assertEqual(x.issue, "retour", hex(x.ou))
        a, d = b.peek(CTX, len(ctxs)), b.peek(DATA, len(data))
        faux = {}
        for k, (name, op, ctx) in enumerate(qui):
            s = slice(4 * WORDS * k, 4 * WORDS * (k + 1))
            u, v = struct.unpack(f"<{WORDS}I", q[0][s]), struct.unpack(f"<{WORDS}I", a[s])
            u, v = list(u), list(v)
            u[20] &= 0x3C0003; v[20] &= 0x3C0003                             # drapeaux d'exception de qemu : non suivis
            if name in ("4n04", "4n05"):
                u[19] = v[19]                                                # idem
            if u != v or q[1][64 * k:64 * k + 64] != d[64 * k:64 * k + 64]:
                i = [j for j in range(WORDS) if u[j] != v[j]]
                faux.setdefault(name, []).append((hex(op), [(j, hex(ctx[j]), hex(u[j]), hex(v[j])) for j in i][:4]))
        self.assertEqual({k: (len(v), v[:2]) for k, v in faux.items()}, {})


@needs_banc
class Contre_manuel(unittest.TestCase):
    """Quatre cas où qemu-sh4 11.1 s'écarte du manuel du SH-4 (pseudo-code ROTL, ROTR, DIV1, MAC.L) : on suit le manuel."""

    def un(self, op, **regs):
        b = Banc(segments={CODE: struct.pack("<4H", op, 0x000B, 0x0029, 0x0009), DATA: struct.pack("<2i", 3, -5)})
        g = [0] * 4
        for k, v in regs.items():
            g[int(k[1:]) - 4] = v
        x = b.run(CODE, g)
        self.assertEqual(x.issue, "retour")
        return x

    def test_rotl(self):
        x = self.un(0x4404, r4=0x80000001)
        self.assertEqual((x.r[4], x.r[0]), (3, 1))

    def test_rotr(self):
        x = self.un(0x4405, r4=3)                            # T = bit sorti ; movt r0 dans le créneau de rts
        self.assertEqual((x.r[4], x.r[0]), (0x80000001, 1))

    def test_div1_zero(self):
        x = self.un(0x3454, r4=5, r5=0)                      # Q = M = 0 : soustrait 0, pas de retenue, T = 1
        self.assertEqual((x.r[4], x.r[0]), (10, 1))

    def test_mac_meme_registre(self):
        b = Banc(segments={CODE: struct.pack("<3H", 0x044F, 0x000B, 0x001A), DATA: struct.pack("<2i", 3, -5)})
        x = b.run(CODE, [DATA])                              # lit @r4+ deux fois : 3 * -5
        self.assertEqual((x.r[4], x.r[0]), (DATA + 8, -15 & 0xFFFFFFFF))


@needs_banc
class Memoire(unittest.TestCase):
    def test_pile_libre(self):
        """La pile des essais est une zone nulle du vidage, donc sans donnée du jeu."""
        self.assertFalse(any(dump()[STACK_LO & 0xFFFFFF:STACK & 0xFFFFFF]))

    def test_issues(self):
        seg = lambda *h: {CODE: struct.pack(f"<{len(h)}H", *h)}
        for code, args, want in (((0x6042, 0x000B, 9), [0x10], "matériel"), ((0x6042, 0x000B, 9), [0x50000000], "faute"), ((0x6042, 0x000B, 9), [0xA05F8000], "matériel"),
                                 ((0xAFFE, 9), [], "limite"), ((0xFFFD,), [], "illégale"), ((0xC300,), [], "trap"),
                                 ((0x6042, 0x000B, 9), [DATA + 2], "faute")):
            self.assertEqual(Banc(segments=seg(*code)).run(CODE, args, pas=1000).issue, want, want)

    def test_retour_a_l_etat_de_depart(self):
        b = Banc()
        u = b.run(0x8C12BC64, [DATA, 0xAB, 300])             # memset
        self.assertEqual(ecrits(u), {a: 0xAB for a in range(DATA, DATA + 300)})
        self.assertEqual(b.run(0x8C12BC64, [DATA, 0xAB, 300]).ecrits, u.ecrits)
        self.assertEqual(b.peek(DATA, 2), b"\xab\xab")
        b.run(0x8C12BC64, [DATA, 0, 0])
        self.assertEqual(b.peek(DATA, 2), dump()[DATA & 0xFFFFFF:][:2])

    def test_talon(self):
        b = Banc()
        b.stubs({0x8C12BC64: 77})
        x = b.run(0x8C12BC64, [1])
        self.assertEqual(x.journal, [])                       # seul un appel depuis du code est remplacé


@needs_banc
@needs_qemu
class Fonctions(unittest.TestCase):
    def test_feuilles_du_jeu(self):
        """300 fonctions du jeu tirées au hasard : r0 et 64 Kio de mémoire d'essai égaux à ceux de qemu-sh4."""
        rng = random.Random(161)
        page = struct.pack("<16384I", *[rng.choice([0, 1, 2, 5, 0x3F800000, 0x41200000, DATA + 4 * rng.randrange(0x3000)])
                                        for _ in range(0x4000)])
        # même mémoire des deux côtés : l'exécutable du disque, le reste à zéro
        b = Banc()
        b.poke(0x8C000000, (bytes(0x10000) + exe()).ljust(DATA & 0xFFFFFF, b"\0") + page.ljust(0x1000000 - (DATA & 0xFFFFFF), b"\0"))
        essais, pool = [], [a for a, (_n, k) in sorted(functions().items()) if BASE <= a < 0x8C26C140 and 24 <= k <= 400]
        while len(essais) < 300:
            a = rng.choice(pool)
            args = [DATA + 4 * rng.randrange(0x400), rng.choice([0, 1, 3, DATA + 0x2000]), rng.randrange(16), rng.randrange(4)]
            x = b.run(a, args, pas=20000, fpscr=0, r0=a, garde=False)
            if x.issue == "retour":
                m = bytearray(page)
                w = ecrits(x)
                for k, v in w.items():
                    if DATA <= k < DATA + 0x10000:
                        m[k - DATA] = v
                essais.append((a, args, [x.r[0], bytes(m)]))
        q = Machine(exe(), extra={DATA: page})

        def lancer(e):
            try:
                return q.run(Script().call(e[0], *e[1]).dump(DATA, 0x10000))
            except RuntimeError:                              # privilégiée, fsca ou mémoire absente : qemu refuse
                return None
        with concurrent.futures.ThreadPoolExecutor(8) as ex:
            got = list(ex.map(lancer, essais))
        self.assertGreaterEqual(sum(g is not None for g in got), 280)
        self.assertEqual([functions()[e[0]][0] for e, g in zip(essais, got) if g is not None and g != e[2]], [])
