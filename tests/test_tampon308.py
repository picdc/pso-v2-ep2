"""Phase 308, tampon de sommets : aucune bande ne sort de la liste translucide (docs/dc/428-tampon-sommets.md)."""
import functools
import re
import struct
import subprocess
import tempfile
import unittest

from common import BASE, exe
from test_code_machine import LOG, USER, Machine, Script, ext_image, log_entries, needs_build, needs_qemu

END_VERTEX, LISTTYPE, SQ_BASE, VBUF, TRANS = 0x8C387FB0, 0x8C5848A0, 0x8C58489C, 0x8C58CFFC, 0x8C58488C
OPAQUE = 0x8C584888
N_REL = 0x8C45C90C
AREA = 0x8C032B10
EMIT = {0x8C3CEFA0: (0x8C39A068, 64, 56, 1), 0x8C3CEFB0: (0x8C39A252, 32, 24, 1), 0x8C3CF070: (0x8C39A252, 32, 24, 1),
        0x8C3CF068: (0x8C39A2C0, 64, 56, 6), 0x8C3CF06C: (0x8C39A522, 32, 24, 6)}
SECTIONS = {0x8C031788: 0x8C031790, 0x8C03178C: 0x8C0318C0}
SIZE, SPARE, SCENE_SPARE = 0x104000, 0x14000, 0x24000
START = 0x0CDB8680
END = START + SIZE + 0x120                                      # marge de Ninja entre les deux listes
SQ = 0xE0000000


@functools.lru_cache(None)
def image():
    return ext_image("zone161")


def word(at, img=None):
    return struct.unpack_from("<I", img or image()[0], at - BASE)[0]


def low(a):
    return a & 0x3FFFFFF


def setup(s):
    v = USER + 0x100
    return s.w32(VBUF, v).w32(v - 0x20, START | 0xA0000000).w32(v - 0x18, END | 0xA0000000)


@needs_qemu
@needs_build
class Tampon(unittest.TestCase):
    def test_tailles(self):
        old = [word(a, exe()) * 4 for a in (0x8C01BF68, 0x8C01BF64)]
        new = [word(a) * 4 for a in (0x8C01BF68, 0x8C01BF64)]
        self.assertEqual(old, [0xB0000, 0x1C000])
        self.assertEqual(new, [SIZE, 0x8000])
        self.assertEqual(sum(new), 0xF0000 + 0x1C000)          # même bloc que depuis la phase 161

    def end(self, lst, before, cursor, img=None):
        m = Machine(*((exe(), {}, {}) if img else (image()[0], {}, image()[1])))
        s = setup(Script()).w32(N_REL, 0).w32(LISTTYPE, lst).w32(SQ_BASE, 0xAC000000).w32(lst, before)
        if not img:
            s.call(word(0x8C031788), 0, keep=False)            # aucune carte chargée : pose seulement la limite
        return m.run(s.call(END_VERTEX, cursor, keep=False).dump(lst, 4))[0]

    def test_fin_de_bande(self):
        limit = END - SPARE
        for lst, before, cur in ((TRANS, 0xACDB8680, SQ | low(START + 0x200)), (TRANS, 0xACDB8680, SQ | low(limit)),
                                 (OPAQUE, 0xAC001000, SQ | 0x35E40), (OPAQUE, 0xAC001000, SQ | low(END + 0x100))):
            self.assertEqual(self.end(lst, before, cur), self.end(lst, before, cur, "origine"))
        for cur in (limit + 32, END, END + 0x4000):
            at = 0xAC000000 | low(limit - 64)
            self.assertEqual(self.end(TRANS, at, SQ | low(cur)), at, hex(cur))

    def test_registres(self):
        """njEndVertex d'origine ne touche que r0 à r4 : ses 21 appelants peuvent garder r5 à r7."""
        self.assertEqual(high_registers(), [])

    def model(self, head, count, strips):
        b = b""
        for n in strips:
            h = bytearray(head)
            struct.pack_into("<I", h, count, n)
            b += bytes(h) + bytes(32 * n)
        return b

    def test_decor_compile(self):
        img, extra = image()
        for at, (orig, head, count, grow) in EMIT.items():
            self.assertEqual(word(at, exe()), orig)
            im, pad = bytearray(img), orig % 4                 # nop : un talon demande une adresse multiple de 4
            struct.pack_into("<H", im, orig - BASE, 9)
            m = Machine(bytes(im), {orig + pad: (0x77, False), AREA: (0, False)}, extra)
            data = self.model(head, count, (3, 40, 7))
            src, ptr = USER + 0x400, USER + 0x200
            top = min(END - SPARE - len(data), END - grow * len(data))
            cases = [(0x35E40, 1), (low(START), 1), (low(top) & ~31, 1), ((low(top) & ~31) + 32, 0), (low(END), 0)]
            for cur, want in cases:
                s = setup(Script()).w32(N_REL, 0).data(src, data).w32(ptr, src).call(word(0x8C031788), 0, keep=False)
                s.clear_log()
                r = m.run(s.call(word(at), 0x1234, ptr, SQ | cur, 3).dump(LOG, 256))
                log = log_entries(r[1])
                self.assertEqual(len(log), want, (hex(at), hex(cur)))
                self.assertEqual(r[0], 0x77 if want else SQ | cur)
                if want:
                    self.assertEqual(log[0][1:5], (0x1234, ptr, SQ | cur, 3))

    def test_limite_pendant_le_decor(self):
        """Pendant TScene_draw_sections la limite baisse de 64 Kio, puis revient."""
        img, extra = image()
        for at, orig in SECTIONS.items():
            self.assertEqual(word(at, exe()), orig)
            # dessin remplacé par une bande : saute vers njEndVertex avec r4 = scène = curseur
            code = struct.pack("<4HI", 0xD001, 0x402B, 9, 9, END_VERTEX)
            im = bytearray(img)
            im[orig - BASE:orig - BASE + 12] = code
            m = Machine(bytes(im), {}, extra)
            for cur, inside in ((END - SCENE_SPARE, True), (END - SCENE_SPARE + 32, False)):
                s = setup(Script()).w32(LISTTYPE, TRANS).w32(SQ_BASE, 0xAC000000).w32(TRANS, 0xACDB8680)
                s.call(word(at), SQ | low(cur), keep=False).dump(TRANS, 4)
                s.call(END_VERTEX, SQ | low(cur), keep=False).dump(TRANS, 4)
                a, b = m.run(s)
                self.assertEqual(a, 0xAC000000 | low(cur) if inside else 0xACDB8680)
                self.assertEqual(b, 0xAC000000 | low(cur))


def high_registers():
    """Instructions de la fonction visée par le détour qui citent un registre r5 à r15."""
    target = word(END_VERTEX + 8)
    code = next(d[target - a:target - a + 0x80] for a, d in image()[1].items() if a <= target < a + len(d))
    with tempfile.NamedTemporaryFile() as f:
        f.write(code)
        f.flush()
        t = subprocess.run(["sh-elf-objdump", "-D", "-b", "binary", "-m", "sh4", "-EL", f.name], capture_output=True,
                           text=True, check=True).stdout.splitlines()
    ops = [ln.split("\t", 2)[2] for ln in t if ln.count("\t") >= 2]
    last = max(i for i, o in enumerate(ops[:next(k for k, o in enumerate(ops) if "0x" in o and o.startswith(".word"))])
               if o.startswith("rts"))
    return [o for o in ops[:last + 2] if re.search(r"\br([5-9]|1[0-5])\b", o)]


if __name__ == "__main__":
    unittest.main()
