"""Phase 486 (docs/dc/632-cache-instructions.md) : vidage du cache d'instructions avant d'exécuter un module."""
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from common import REPO, tool

NOP, RTS = 0x0009, 0x000B


@unittest.skipUnless(shutil.which("sh-elf-as"), "sh-elf-as absent")
class VidageDuCache(unittest.TestCase):
    def test_huit_instructions(self):
        """Au moins huit instructions entre l'écriture de CCR et le retour vers P1 (manuel du SH-4)."""
        x = tool("extension")
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "a.s").write_text(x.ICI_P2)
            subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "-o", d / "a.o", d / "a.s"], check=True)
            subprocess.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text.icip2", d / "a.o", d / "a.bin"], check=True)
            b = (d / "a.bin").read_bytes()
        w = [int.from_bytes(b[i:i + 2], "little") for i in range(0, len(b), 2)]
        store = w.index(0x2302)                         # mov.l r0,@r3
        ret = w.index(RTS)
        self.assertGreaterEqual(ret - store - 1, 8)
        self.assertEqual(set(w[store + 1:ret]) | {w[ret + 1]}, {NOP})
        self.assertIn((0xFF00001C).to_bytes(4, "little"), b)

    def test_chargeur(self):
        src = (REPO / "ext/zone192/modules192.cpp").read_text()
        self.assertIn("(unsigned long)ext_ici_p2 | 0xA0000000", src)
        self.assertNotIn("syCacheICI_P2_", src)


if __name__ == "__main__":
    unittest.main()
