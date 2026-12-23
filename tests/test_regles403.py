"""Phase 403 (docs/dc/503-monuments.md) : règle 31, monuments actifs sans attendre Vol Opt."""
import struct
import unittest

from common import BASE, REPO, needs, tool, exe
from test_code_machine import USER, Script, needs_build
from test_regles25x import man, src
from test_regles28x import machine

BLOC = 0x8C2B7D40
ONLINE, GET, TACHE = 0x8C034CE4, 0x8C177D48, 0x8C0F213C
ETAT = 0xE4
DISQUE = REPO / ".." / "scratch" / "p149" / "base" / "disc.gdi"


class Forme(unittest.TestCase):
    def test_un_mot(self):
        h = man("regles403")["hooks"]
        self.assertEqual([(x["kind"], x["at"], x["expect"], x["target"]) for x in h],
                         [("word", "8C0F21B0", "8C177D48", "ext403_monument_ready")])
        self.assertEqual(src("regles403").count("regle(31)"), 1)
        self.assertTrue((REPO / "ext/regles403/include/regles.h").is_symlink())
        self.assertIn("regles403", tool("regles250").MODULES)

    def test_seul_appel(self):
        """Une seule instruction de la tâche lit le mot 8C0F21B0 : mov.l @(d,pc)."""
        lus = []
        for a in range(0x8C0F1C2C, 0x8C0F2364, 2):
            v = struct.unpack_from("<H", exe(), a - BASE)[0]
            if v >> 12 == 0xD and (a & ~3) + 4 + 4 * (v & 0xFF) == 0x8C0F21B0:
                lus.append(a)
        self.assertEqual(len(lus), 1)
        self.assertTrue(TACHE <= lus[0] < TACHE + 110)


@needs_build
class Tache(unittest.TestCase):
    def etat(self, regle, vol_opt, online=0, avant=0):
        """État du monument après une image de sa vraie tâche (pas de particule, pas visible)."""
        m, _sym = machine("regles403", {ONLINE: (online, False), GET: (vol_opt, False)})
        s = Script().w8(BLOC + 31, regle).fill(USER, 0, 0x128).w32(USER + ETAT, avant)
        s.call(TACHE, USER, keep=False).dump(USER + ETAT, 4)
        return m.run(s)[0]

    def test_regle(self):
        self.assertEqual(self.etat(1, 0), 1, "actif sans Vol Opt")
        self.assertEqual(self.etat(1, 1), 1)

    def test_ver2_garde(self):
        """Règle coupée, ou en ligne : Vol Opt décide."""
        for r, o in ((0, 0), (0, 1), (1, 1)):
            self.assertEqual([self.etat(r, v, o) for v in (0, 1)], [0, 1])

    def test_autres_etats(self):
        """Un monument prêt reste prêt."""
        self.assertEqual(self.etat(1, 0, avant=1), 1)


@needs(DISQUE)
class Donnees(unittest.TestCase):
    def test_places(self):
        """Le type 0x0156 n'est posé qu'en Forêt 2, Grottes 2 et Mines 2, un par carte : trois drapeaux, pas d'autre."""
        iso = tool("gdi_build").GdiIso(str(DISQUE))
        vus = {}
        for p in iso.files:
            if p.startswith("/PSO/SET/") and p.endswith("O.DAT"):
                b = iso.read_file(p)
                n = sum(b[i:i + 2] == b"\x56\x01" for i in range(0, len(b), 0x44))
                if n:
                    c = p.split("_")[1]
                    vus[c] = vus.get(c, 0) + 1
                    self.assertEqual(n, 1, p)
        self.assertEqual(vus, {"CAVE02": 6, "FOREST02": 5, "MACHINE02": 6})


if __name__ == "__main__":
    unittest.main()
