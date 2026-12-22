"""Phase 278 : spéciaux de rang S du GC (data1[2] = 1 à 16) dans la base des armes de rang S (ext/srank278, docs/dc/399)."""
import functools
import json
import pathlib
import re
import struct
import tempfile
import unittest

from common import DECOMP, REPO
from test_code_machine import USER, Machine, Script, _run, log_entries, LOG, needs_build, needs_qemu

CORE = REPO / "ext" / "srank278" / "core.json"
CTOR, V49, V54, V58, APPLY = 0x8C24C67C, 0x8C24C7A4, 0x8C24C710, 0x8C24C8BC, 0x8C24C8EC
BASE_CTOR, BASE_V58, TIMER_CTOR, HEAP_ALLOC = 0x8C0756F4, 0x8C07669C, 0x8C223B64, 0x8C122AC8
HP, TP = 0x8C283F60, 0x8C283F3C
# GC 8012AA5C : spécial ordinaire pour data1[2] = 0 à 16 (0 : inchangé)
GC_SPECIALS = [0, 0x1A, 0x1A, 0, 0, 0x1A, 0x1E, 0x12, 0x16, 0x26, 0x22, 0x0D, 0x0E, 0x28, 0x04, 0x08, 0x0B]


@functools.lru_cache(None)
def built():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        _run(["python3", "-I", str(REPO / "tools/dc/extension.py"), str(CORE), "--out", str(d / "o")])
        o = d / "o"
        sym = {x.split()[1].lstrip("_"): int(x.split()[0], 16) for x in (o / "ext.map").read_text().splitlines()}
        pk, img = (o / "package.bin").read_bytes(), bytearray((o / "exe.bin").read_bytes())
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk)
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", img, a - 0x8C010000, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}, sym


class Manifeste(unittest.TestCase):
    def test_copies(self):
        """Cinq copies de TItemWpnOriginalName.cpp, chaque motif trouvé une fois ; table des spéciaux = celle du GC."""
        m = json.loads(CORE.read_text(encoding="utf-8"))
        self.assertEqual(sorted(p["orig"] for p in m["proof_functions"]), sorted(f"{a:08X}" for a in (CTOR, V49, V54, V58, APPLY)))
        self.assertEqual({h["at"]: h["target"] for h in m["hooks"]}, {p["orig"]: p["label"] for p in m["proof_functions"]})
        for p in m["proof_functions"]:
            text = (DECOMP / p["proof"]).read_text()
            for e in p["edits"]:
                self.assertEqual(text.count(e["find"]), 1, e["find"])
        src = (CORE.parent / "srank278.cpp").read_text(encoding="utf-8")
        body = src[src.index("ext278_specials[17] = {"):]
        body = body[body.index("{") + 1:body.index("};")]
        body = "\n".join(line.split("//")[0] for line in body.splitlines())
        vals = [int(x, 0) for x in re.findall(r"0x[0-9A-F]+|\b\d+\b", body)]
        self.assertEqual(vals, GC_SPECIALS)
        for p in sorted((REPO / "ext").rglob("*.json")):
            if p != CORE:
                t = p.read_text(encoding="utf-8", errors="replace")
                for a in (CTOR, V49, V54, V58, APPLY):
                    self.assertNotIn(f'"at": "{a:08X}"', t, p)


@needs_qemu
@needs_build
class Machine278(unittest.TestCase):
    W, T, O = USER + 0x1000, USER + 0x2000, USER + 0x3000

    def weapon(self, s, k, special=0x05, flags=0):
        s.fill(self.W, 0, 0x240).w8(self.W + 0x138, k).w8(self.W + 0x1E6, special).w32(self.W + 0x1FC, flags)
        s.w32(self.W + 0x13C, self.O).w32(self.W + 0x1BC, USER + 0x5000)
        return s

    def test_constructeur(self):
        """Spécial courant (+0x1E6) et drapeau 0x20 (+0x1FC) selon data1[2] ; 0 et > 16 : comme le Ver.2."""
        img, seg, _sym = built()
        s = Script()
        cas = list(range(18)) + [0x90]
        for k in cas:
            self.weapon(s, k, special=0x85).call(CTOR, self.W, 0, 0, keep=False).dump(self.W + 0x1E6, 1).dump(self.W + 0x1FC, 4)
        r = Machine(img, {BASE_CTOR: (self.W, False)}, seg).run(s)
        for j, k in enumerate(cas):
            sp, fl = r[2 * j][0], r[2 * j + 1]
            gc = 1 <= k <= 16
            self.assertEqual(sp, 0x80 | GC_SPECIALS[k] if gc and GC_SPECIALS[k] else 0x85, k)
            self.assertEqual(fl & 0x22, 0x02 if gc and k >= 3 else 0x22, k)

    def test_touche(self):
        """v58, genre 2 : effet propre (Jellen {11, 16}, Zalure {12, 32}, tirage du Ver.2 pour 0) ; 3 à 16 : la base."""
        img, seg, _sym = built()
        vt, code, dest = USER + 0x4000, USER + 0x7000, USER + 0x7100
        # v25 de la cible : recopie les deux mots de l'effet (passé par la pile) en dest
        sh = struct.pack("<8HI", 0xD103, 0x60F2, 0x2102, 0x50F1, 0x1101, 0x000B, 0x0009, 0x0009, dest)
        m = Machine(img, {BASE_V58: (0, False)}, seg)
        out = {}
        for k in (0, 1, 2, 3, 5, 16):
            s = Script()
            self.weapon(s, k).w32(self.W + 0x214, 1).data(code, sh).fill(dest, 0xFF, 8)
            s.fill(self.T, 0, 0x100).w32(self.T + 0x18, vt).w32(vt + 0x6C, code)
            s.clear_log().call(V58, self.W, 0, self.T, 2, keep=False).dump(LOG, 256).dump(dest, 8)
            raw, eff = m.run(s)
            out[k] = ([e[0] for e in log_entries(raw)], struct.unpack("<If", eff))
        for k in (3, 5, 16):
            self.assertEqual(out[k][0], [0], k)                                # la base (talon 0), aucun effet
            self.assertEqual(out[k][1][0], 0xFFFFFFFF, k)
        for k, eff in ((0, (16, 0.0)), (1, (11, 16.0)), (2, (12, 32.0))):
            self.assertEqual(out[k], ([], eff), k)

    def test_regain(self):
        """v54 : 0 : HP et TP (150, Ver.2) ; 3 : HP seul (90) ; 4 : TP seul (90) ; 1, 5, 16 : aucun."""
        img, seg, _sym = built()
        m = Machine(img, {HEAP_ALLOC: (USER + 0x6000, False), TIMER_CTOR: (USER + 0x6000, False),
                          0x8C077580: (0, False)}, seg)
        got = {}
        for k in (0, 1, 3, 4, 5, 16):
            s = Script()
            self.weapon(s, k).fill(USER + 0x6000, 0, 0x40)
            s.clear_log().call(V54, self.W, keep=False).dump(LOG, 256)
            got[k] = [(e[3] & 0xFFFF, e[4]) for e in log_entries(m.run(s)[0]) if e[0] == 1]
        self.assertEqual(len(got[0]), 2)
        self.assertEqual([t for _i, t in got[0]], [150, 150])
        self.assertEqual([t for _i, t in got[3]], [90])
        self.assertEqual([t for _i, t in got[4]], [90])
        for k in (1, 5, 16):
            self.assertEqual(got[k], [], k)


if __name__ == "__main__":
    unittest.main()
