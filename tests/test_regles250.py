"""Phase 250 : bloc des règles GC (ext/regles250, tools/dc/regles250.py, docs/dc/370)."""
import functools
import json
import os
import pathlib
import re
import struct
import tempfile
import unittest

from common import tool


@functools.lru_cache(None)
def r():
    return tool("regles250")


class Bloc(unittest.TestCase):
    def test_en_tete_et_manifeste(self):
        """48 octets en 8C2B7D40 ; onze mots à 01010101, attendus nuls, dans la zone libre 8C2B7D34..8C2B7E74."""
        addr, n = r().layout()
        self.assertEqual((addr, n), (0x8C2B7D40, 48))
        man = json.loads(r().CORE.read_text(encoding="utf-8"))
        self.assertEqual(man["sources"], [])
        at = sorted(int(h["at"], 16) for h in man["hooks"])
        self.assertEqual(at, [addr + 4 * i for i in range(12) if i != 8])
        self.assertTrue(all(h["kind"] == "word" and h["value"] == "01010101" and h["expect"] == "00000000"
                            for h in man["hooks"]))
        self.assertTrue(0x8C2B7D34 <= addr and addr + n <= 0x8C2B7E74)

    def test_zone_libre_dans_l_image(self):
        """Zone nulle dans l'image relinkée et aucun mot de l'image n'y pointe."""
        img = r().EP2 / "decomp" / "build" / "relink" / "dp_address.relink.bin"
        if not img.exists():
            self.skipTest("relink absent (decomp/tools/relink.sh)")
        d = img.read_bytes()
        addr, n = r().layout()
        lo = addr - 0x8C010000
        self.assertFalse(any(d[lo:lo + n]))
        hits = [i for i in range(0, len(d) - 3, 2) if 0x8C2B7D34 <= struct.unpack_from("<I", d, i)[0] < 0x8C2B7E74]
        self.assertEqual(hits, [])

    def test_regle_off(self):
        """--regle-off N (répétable, aussi --regle-off=N) : retirée de la ligne, octet N à 0 dans la copie de travail."""
        argv = ["zone219.py", "build", "--regle-off", "16", "--work", "w", "--regle-off=3", "--regle-off", "0x11"]
        off = r().take_off(argv)
        self.assertEqual(off, {3, 16, 17})
        self.assertEqual(argv, ["zone219.py", "build", "--work", "w"])
        with tempfile.TemporaryDirectory() as t:
            man = json.loads(r().manifest(t, off).read_text(encoding="utf-8"))
        words = {int(h["at"], 16): int(h["value"], 16) for h in man["hooks"]}
        block = b"".join(struct.pack("<I", words[k]) for k in sorted(words))
        self.assertEqual([i for i, b in enumerate(block) if b == 0], [3, 16, 17])
        self.assertNotIn(0x8C2B7D60, words)                # EXT298_PORTE
        self.assertTrue(all(b in (0, 1) for b in block))

    def test_regle_off_hors_bloc(self):
        for k in (32, 35, 48):
            with self.assertRaises(SystemExit):
                r().values({k})
        with self.assertRaises(SystemExit):
            r().take_off(["--regle-off", "seize"])

    def test_configure(self):
        """configure ajoute la copie de travail et les modules des règles aux manifestes liés, une seule fois."""
        class Z:
            INCLUDES = []
        with tempfile.TemporaryDirectory() as t:
            r().configure(t, Z, ["x", "--regle-off", "20"])
            r().configure(t, Z, ["x"])
            self.assertEqual(Z.INCLUDES, [pathlib.Path(t) / "regles250.json"]
                             + [r().EP2 / "ext" / m / "core.json" for m in r().MODULES])

    def test_tableau_du_doc_370(self):
        """Lignes 0 à 31, puis 36 et suite ; 0 à 15 à Lieux, le reste à Objets."""
        rows = r().table()
        self.assertEqual([k for k in sorted(rows) if k < 32], list(range(32)))
        self.assertTrue(all(36 <= k < 48 for k in rows if k >= 32), sorted(rows))
        self.assertEqual(r().problems(), [])

    def test_usages_dans_ext(self):
        """Chaque regle(N) de ext/ a son octet et une ligne remplie (nom, fonction Ver.2) dans le doc 370."""
        self.assertEqual(r().problems(), [])
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "m" / "a.cpp"
            os.makedirs(p.parent)
            p.write_text("if (regle(31)) x(); if (regle(33)) y(); if (regle(k)) z();\n")
            doc = pathlib.Path(t) / "370.md"              # la même table, ligne 31 rendue libre (prise depuis la phase 403)
            doc.write_text(re.sub(r"(?m)^\| 31 \|.*$", "| 31 | (libre) | Objets | | | |", r().DOC.read_text(encoding="utf-8")), encoding="utf-8")
            err = r().problems(doc=doc, root=pathlib.Path(t))
        self.assertEqual(len(err), 3, err)
        self.assertTrue(any("regle(31)" in e and "pas de ligne" in e for e in err))
        self.assertTrue(any("regle(33)" in e and "hors du bloc" in e for e in err))
        self.assertTrue(any("regle(k)" in e for e in err))


if __name__ == "__main__":
    unittest.main()
