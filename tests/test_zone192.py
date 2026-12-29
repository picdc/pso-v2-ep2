"""Phase 192, code chargé à la demande : modules de tools/dc/extension.py et chargeur ext/zone192 (sous qemu-sh4)."""
import functools
import pathlib
import struct
import unittest

from common import BASE, REPO
from test_code_machine import LOG, USER, WORK_B, Machine, Script, extension, log_entries, needs_build, needs_qemu

LOAD, MALLOC, FREE = 0x8C1A8B10, 0x8C011ECC, 0x8C011EC0
FILE, BLOCK = USER + 0x10000, 0x8C600000               # fichier rendu par la lecture, bloc rendu par syMalloc_wrap
P2 = BLOCK | 0xA0000000                                # même bloc vu sans cache : à part sous qemu, relu par l'essai
NAME = USER + 0x100
RTS = struct.pack("<HH", 0x000B, 0x0009)


@functools.lru_cache(None)
def built():
    e = extension("zone192")
    exe = bytearray(e["exe"])
    for at, v in e["hooks"]:
        struct.pack_into("<I", exe, at - BASE, v)
    mod = (WORK_B / "zone192" / "modules" / "TEST192.BIN").read_bytes()
    return bytes(exe), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}, mod


def head(mod):
    return dict(zip(("magic", "version", "head", "size", "bss", "nexp", "nrel", "sum"), struct.unpack_from("<8I", mod)))


class Fichier(unittest.TestCase):
    @needs_build
    def test_format(self):
        _img, _seg, sym, mod = built()
        h = head(mod)
        self.assertEqual((h["magic"], h["version"], h["head"] % 32, h["size"] % 32), (0x4D4F5350, 1, 0, 0))
        self.assertEqual(len(mod), h["head"] + h["size"])
        body = mod[32:]
        self.assertEqual(sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF, h["sum"])
        exp = [struct.unpack_from("<II", mod, 32 + 8 * i) for i in range(h["nexp"])]
        rel = [struct.unpack_from("<I", mod, 32 + 8 * h["nexp"] + 4 * i)[0] for i in range(h["nrel"])]
        self.assertEqual([k for k, _o in exp], [0, 1])          # rangs de ext192t_mod_a et _b dans ext_ovl_ptrs
        pay = mod[h["head"]:]
        for o in rel:                                            # mot relogé : décalage dans le module (bss compris)
            self.assertLess(struct.unpack_from("<I", pay, o)[0], h["size"] + h["bss"])
        self.assertGreaterEqual(len(rel), 4)

    @needs_build
    def test_refus(self):
        """Le code résident ne lit pas une donnée d'un module : l'outil refuse."""
        import json, subprocess
        d = WORK_B / "refus192"
        d.mkdir(exist_ok=True)
        (d / "lit.cpp").write_text("// @flags -O4\nextern \"C\" { extern long ext192t_value; long lit(void) { return ext192t_value; } }\n")
        man = json.loads((REPO / "ext" / "zone192" / "ext.json").read_text())
        man["sources"] = [str(REPO / "ext" / "zone192" / s) for s in man["sources"]] + [str(d / "lit.cpp")]
        man["modules"] = {"TEST192": [str(REPO / "ext" / "zone192" / "selftest192_mod.cpp")]}
        (d / "ext.json").write_text(json.dumps(man))
        r = subprocess.run(["python3", "-I", str(REPO / "tools" / "dc" / "extension.py"), str(d / "ext.json"), "--out",
                            str(d / "out")], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("_ext192t_value (TEST192)", r.stdout + r.stderr)


@needs_qemu
@needs_build
class Chargeur(unittest.TestCase):
    def machine(self, mod, load=FILE):
        img, seg, sym, _m = built()
        ici = sym["ext_ici_p2"]                                 # vide le cache (CCR absent sous qemu) : un simple retour
        size = head(mod)["size"] + head(mod)["bss"]
        extra = dict(seg)
        extra[BLOCK] = bytes([0xA5]) * size                     # le bss doit être remis à zéro
        extra[P2] = bytes(size)
        extra[ici & 0xFFFFF000 | 0xA0000000] = bytes(ici & 0xFFF) + RTS
        m = Machine(img, {LOAD: (load, False), MALLOC: (BLOCK, False), FREE: (0, False)}, extra)
        return m

    def script(self, mod):
        s = Script()
        for k in range(0, len(mod), 4):
            s.w32(FILE + k, struct.unpack_from("<I", mod.ljust(len(mod) + 3 & ~3, b"\0"), k)[0])
        for k, v in enumerate(struct.unpack("<4I", b"TEST192.BIN\0".ljust(16, b"\0"))):
            s.w32(NAME + 4 * k, v)
        return s

    def test_charge_appelle_libere(self):
        _img, _seg, sym, mod = built()
        h = head(mod)
        s = self.script(mod).clear_log()
        s.call(sym["ext192t_mod_a"], 7)                          # absent : rend 0
        s.call(sym["ext192_load"], NAME)
        s.call(sym["ext192t_mod_a"], 7).call(sym["ext192t_mod_a"], 1).call(sym["ext192t_mod_b"])
        s.dump(sym["ext_ovl_ptrs"], 8).dump(sym["ext192_block"], 4).dump(sym["ext192_loaded"], 24)
        s.dump(BLOCK, h["size"] + h["bss"]).dump(P2, h["size"])
        s.call(sym["ext192_unload"], keep=False).call(sym["ext192t_mod_b"]).dump(sym["ext192_block"], 4)
        s.dump(LOG, 0x200)
        m = self.machine(mod)
        r = m.run(s)
        absent, ok, a1, a2, b, ptrs, blk, name, mem, p2, b_after, blk_after, log = r
        self.assertEqual((absent, ok), (0, 1))
        self.assertEqual((a1, a2), (2 * 7 + 5, 2 * 1 + 5))
        self.assertEqual(b, 8 + 100 * 2)
        exp = [struct.unpack_from("<II", mod, 32 + 8 * i) for i in range(h["nexp"])]
        self.assertEqual(list(struct.unpack("<2I", ptrs)), [BLOCK + o for _k, o in exp])
        self.assertEqual((blk, name.rstrip(b"\0")), (BLOCK, b"TEST192.BIN"))
        self.assertEqual(mem[:h["size"]], p2)                    # recopié sans cache
        rel = {struct.unpack_from("<I", mod, 32 + 8 * h["nexp"] + 4 * i)[0] for i in range(h["nrel"])}
        pay = mod[h["head"]:]
        for o in range(0, h["size"], 4):                         # charge relogée, le reste tel quel
            want = struct.unpack_from("<I", pay, o)[0] + (BLOCK if o in rel else 0)
            self.assertEqual(struct.unpack_from("<I", mem, o)[0], want, f"+{o:#x}")
        self.assertEqual((b_after, blk_after), (0, 0))
        calls = [(e[0], e[1]) for e in log_entries(log)]
        self.assertEqual(calls, [(0, NAME), (1, h["size"] + h["bss"]), (2, FILE), (2, BLOCK)])

    def test_bss_remis_a_zero(self):
        _img, _seg, sym, mod = built()
        h = head(mod)
        s = self.script(mod)
        s.call(sym["ext192_load"], NAME).dump(BLOCK + h["size"], h["bss"])
        ok, bss = self.machine(mod).run(s)
        self.assertEqual((ok, bss), (1, bytes(h["bss"])))

    def test_fichier_abime(self):
        _img, _seg, sym, mod = built()
        bad = bytearray(mod)
        bad[head(mod)["head"] + 8] ^= 1
        s = self.script(bytes(bad)).clear_log()
        s.call(sym["ext192_load"], NAME).call(sym["ext192t_mod_a"], 3).dump(sym["ext192_block"], 4).dump(LOG, 0x100)
        ok, a, blk, log = self.machine(bytes(bad)).run(s)
        self.assertEqual((ok, a, blk), (0, 0, 0))
        self.assertEqual([(e[0], e[1]) for e in log_entries(log)], [(0, NAME), (2, FILE)])

    def test_fichier_absent(self):
        _img, _seg, sym, mod = built()
        s = self.script(mod).clear_log()
        s.call(sym["ext192_load"], NAME).call(sym["ext192t_mod_b"]).dump(LOG, 0x100)
        ok, b, log = self.machine(mod, load=0).run(s)
        self.assertEqual((ok, b), (0, 0))
        self.assertEqual([(e[0], e[1]) for e in log_entries(log)], [(0, NAME)])


class Zone(unittest.TestCase):
    def test_noms(self):
        """Les noms de fichiers de zone192.cpp sont ceux des modules de tools/dc/zone192.py, dans l'ordre des variantes."""
        import re
        from common import tool
        z = tool("zone192")
        src = (REPO / "ext" / "zone192" / "zone192.cpp").read_text()
        self.assertEqual(re.findall(r'"(ZONE\d+_CODE)\.BIN"', src), list(z.MODULES))
        for k, v in z.MODULES.items():
            for s in v:
                self.assertTrue(s.startswith("gc_data") or (REPO / s).exists(), s)


if __name__ == "__main__":
    unittest.main()
