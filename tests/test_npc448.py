"""Phase 448 (docs/dc/615-pnj-a-modele.md) : PNJ à modèle de q207 (pâtissières, 0xFD) et de q127 (modèle d'ennemi en Forêt 2)."""
import json
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_npc280 import TABLES, fake_zone154

SRC = (REPO / "ext" / "npc448" / "npc448.cpp").read_text(encoding="utf-8")
MAN = json.loads((REPO / "ext" / "npc448" / "ext.json").read_text(encoding="utf-8"))
RAM = REPO / "decomp" / "tools" / "external" / "pso-solo-enhancement" / "dumps" / "pso-ram.bin"


def fiche(t, rank=0, p6=0, p7=0):
    b = bytearray(0x48)
    struct.pack_into("<H", b, 0, t)
    struct.pack_into("<i", b, 0x20, rank)
    struct.pack_into("<2h", b, 0x40, p6, p7)
    return bytes(b)


class Traduction(unittest.TestCase):
    def test_rangs(self):
        """Rang du GC -> modèle de l'extension ; un rang hors de la table n'a pas de modèle ; le reste ne bouge pas."""
        n = tool("npc448")
        for rank, want in ((1, 2), (2, 3), (3, 4), (4, 0), (5, 1), (7, 5), (8, 6), (10, 7), (12, 9), (13, 10), (-1, 10)):
            d = n.enemies(fiche(0x41, 9) + fiche(0x33, rank))
            self.assertEqual(d[:0x48], fiche(0x41, 9))
            self.assertEqual(d[0x48:], fiche(0x45, 0, 0, n.TAG + want), rank)

    def test_refus(self):
        n = tool("npc448")
        for x in (fiche(0x33, 0), fiche(0x33, 6), fiche(0x33, 9), fiche(0x33, 4, 0, 1)):     # caisse, Mothmant, 0xB, paramètre 7 pris
            with self.assertRaises(SystemExit):
                n.enemies(x)

    def test_seule_foret2(self):
        """quest452.npc_models ne touche que les ennemis de l'étage 2."""
        q = tool("quest452")
        bloc = lambda k, f, d: struct.pack("<4I", k, 16 + len(d), f, len(d)) + d  # noqa: E731
        a = bloc(2, 1, fiche(0x33, 4)) + bloc(1, 2, bytes(0x44)) + bloc(2, 2, fiche(0x33, 4)) + bytes(16)
        b = q.npc_models(a)
        self.assertEqual(len(a), len(b))
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        debut = 16 + 0x48 + 16 + 0x44 + 16
        self.assertTrue(diff and all(debut <= i < debut + 0x48 for i in diff))


class Extension(unittest.TestCase):
    def test_modeles(self):
        """Les numéros écrits par l'outil sont ceux de l'extension."""
        n = tool("npc448")
        e = dict((k, int(v)) for k, v in re.findall(r"(NPC_\w+) = (\d+)", SRC))
        self.assertEqual((e["NPC_RAPPY"], e["NPC_RAPPY_RARE"], e["NPC_BEAST"], e["NPC_WOLF"], e["NPC_MOJA"], e["NPC_NONE"]),
                         (n.KINDS[5], n.KINDS[6], n.KINDS[2], n.KINDS[9], n.KINDS[50], n.NONE))
        self.assertIn(f"#define TAG {n.TAG:#x}", SRC)

    def test_crochet(self):
        """Un seul mot du jeu : la fabrique de 0x45 dans la table de la Forêt 2."""
        self.assertEqual([(h["at"], h["expect"], h["target"]) for h in MAN["hooks"]], [("8C2F9D1C", "8C15DE84", "ext448_npc_enemy_create")])
        if RAM.exists():
            b = RAM.read_bytes()
            t, f = struct.unpack_from("<2I", b, 0x2F9D18)
            self.assertEqual((t, f), (0x45, 0x8C15DE84))
            self.assertEqual(struct.unpack_from("<I", b, 0x2FA310)[0], 0x8C2F9CC8)          # zone 2 de la table des zones

    def test_patissiere_en_quete_seulement(self):
        self.assertIn("lady_on = ext167_quest_uses(0xFD);", SRC)

    def test_configure(self):
        z, n = fake_zone154(), tool("npc448")
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "zone154_tables.cpp").write_text(TABLES, encoding="utf-8")
            n.configure(z, d)
            s = (pathlib.Path(d) / "zone154_tables.cpp").read_text(encoding="utf-8")
            with self.assertRaises(SystemExit):
                n.configure(z, d)
        self.assertEqual(z.CREATE[-1], (0xFD, "ext448_lady_create", 0))
        self.assertEqual(z.ASSETS[-1], "ext448_lady")
        self.assertIn("{ 0xfd, (unsigned long)ext448_lady_create, 250000.0f, 0 }", s)


if __name__ == "__main__":
    unittest.main()
