"""Phases 243 et 244 : tables des joueurs du GC (tools/dc/ply243.py) et données écrites dans l'exécutable (exe_data de
tools/dc/extension.py, docs/dc/358)."""
import hashlib
import json
import random
import struct
import subprocess
import tempfile
import pathlib
import unittest

from common import EXE, REPO, TOOLS, exe, needs, tool
from test_code_machine import needs_build

GC = REPO / "disc" / "extract" / "files"


class Chiffre(unittest.TestCase):
    def test_aller_retour(self):
        """Un .cpt fabriqué (PRS, chiffre, en-tête) se relit à l'identique ; mauvaise taille refusée."""
        p = tool("ply243")
        from convert import prs
        data = bytes(random.Random(243).randrange(4) for _ in range(3001))
        comp = prs.compress(data)
        n = (len(comp) + 3) // 4
        c = p.Cipher(0x12345678)
        w = struct.unpack(f">{n}I", comp + bytes(n * 4 - len(comp)))
        enc = struct.pack(f">{n}I", *[x ^ c.next() for x in w])[:len(comp)]
        self.assertEqual(p.prc_decode(struct.pack(">II", len(data), 0x12345678) + enc), data)
        with self.assertRaises(ValueError):
            p.prc_decode(struct.pack(">II", len(data) + 1, 0x12345678) + enc)

    def test_flux(self):
        """Mêmes mots que PSOV2Encryption_next du DC (8C038194) : quatre mélanges, index 55 puis 1."""
        p = tool("ply243")
        c = p.Cipher(0)
        a = [c.next() for _ in range(60)]
        d = p.Cipher(0)
        self.assertEqual(d.i, 55)
        d.mix()
        self.assertEqual(a[:55], d.s[1:56])


@needs(EXE, GC / "PlyLevelTbl.cpt", GC / "PsoV3.dol")
class Tables(unittest.TestCase):
    def test_tables_gc(self):
        """Lues au disque GC, égales à la lecture Dolphin (doc 357) : RAcaseal (1, 5, 730), EXP du niveau 200 83 227 800."""
        p = tool("ply243")
        e = exe()
        raw, dol = (GC / "PlyLevelTbl.cpt").read_bytes(), (GC / "PsoV3.dol").read_bytes()
        t = dict((a, b) for a, b, _o, _w in p.tables(e, raw, dol))
        self.assertEqual(struct.unpack_from("<3h", t[p.ATTACK], 5 * 0x30), (1, 5, 730))
        self.assertEqual(struct.unpack_from("<3h", t[p.ATTACK], 6 * 0x30), (1, 3, 620))
        d = t[p.DELTAS]
        self.assertEqual(struct.unpack_from("<I", d, 199 * 12 + 8)[0], 83227800)
        self.assertEqual(sum(d[k * 12 + 5] for k in range(200)), 1068)          # HUmar, somme des gains d'ATA
        self.assertEqual(len(d), 21600)
        # 243 sans 244 : la courbe d'EXP du DC reste
        g = dict((a, b) for a, b, _o, _w in p.tables(e, raw, dol, exp=False))[p.DELTAS]
        self.assertEqual(struct.unpack_from("<I", g, 199 * 12 + 8)[0], 96349180)
        self.assertEqual(g[5::12], d[5::12])
        self.assertEqual(p.tables(e, raw, dol, gains=False, exp=False, attack=False, caps=False), [])


@needs(EXE)
class ExeData(unittest.TestCase):
    def build(self, entries):
        d = pathlib.Path(tempfile.mkdtemp())
        man = json.loads((REPO / "ext" / "regle239" / "ext.json").read_text())
        man["sources"] = [str(REPO / "ext" / "regle239" / s) for s in man["sources"]]
        man["exe_data"] = entries
        (d / "ext.json").write_text(json.dumps(man))
        r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(d / "ext.json"), "--out", str(d / "out")],
                           capture_output=True, text=True)
        return r, d

    @needs_build
    def test_donnees(self):
        """Écrites dans exe.bin, admises par le contrôle ; refusées si les octets en place ne sont pas ceux attendus."""
        e = exe()
        at, new = 0x8C2937F0, bytes(range(16))
        old = e[at - 0x8C010000:at - 0x8C010000 + 16]
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t) / "x.bin"
            f.write_bytes(new)
            r, d = self.build([{"at": f"{at:08X}", "file": str(f), "orig_sha1": hashlib.sha1(old).hexdigest(), "what": "essai"}])
            self.assertEqual(r.returncode, 0, r.stderr[-400:])
            self.assertIn("données : 8C2937F0..8C293800", r.stdout)
            out = (d / "out" / "exe.bin").read_bytes()
            self.assertEqual(out[at - 0x8C010000:at - 0x8C010000 + 16], new)
            r, _d = self.build([{"at": f"{at:08X}", "file": str(f), "orig_sha1": "0" * 40}])
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("octets en place inattendus", r.stdout + r.stderr)
            r, _d = self.build([{"at": "8C0AC898", "file": str(f), "orig_sha1": hashlib.sha1(e[0x9C898:0x9C8A8]).hexdigest()}])
            self.assertIn("chevauchent un branchement", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
