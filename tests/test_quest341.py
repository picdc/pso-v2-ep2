"""Phase 341 (docs/dc/540-quetes-ep1.md) : quêtes hors ligne 15, 16, 19 et 22 de l'épisode 1, garde du traducteur, déblocage."""
import json
import struct
import unittest

from common import DECOMP, REPO, tool
from test_code_machine import needs_build
from test_quest320 import QUESTS
from test_zone216 import GC, L

DISC = REPO / "disc" / "extract" / "files"
ROM = DECOMP / "build" / "baserom.bin"
needs_disc = unittest.skipUnless((DISC / "Quest" / "quest22_e.bin").exists() and ROM.exists(), "disque GC ou dump absent")


def q():
    return tool("quest216")


class Garde(unittest.TestCase):
    """Un bloc que le traducteur ne sait pas lire n'est recopié que s'il a la forme d'une donnée."""
    def quest(self, block):
        return q().gc_quest(GC().label(0).raw(0x01).label(1).raw(block).bin())

    def test_code_inconnu_refuse(self):
        with self.assertRaises(SystemExit) as e:
            q().decode(self.quest(bytes([0x49]) + L(1) + bytes([0xF9, 0x36, 0x01, 0x01, 0x01])))
        self.assertIn("ni du code connu, ni une donnée reconnue", str(e.exception))

    def test_donnees_gardees(self):
        points = struct.pack("<20f", *[k * 17.25 - 120 for k in range(20)])
        sheet = b"UKON".ljust(16, b"\0") + bytes(range(200, 256)) + bytes(12)
        for kind, b in (("flottants", points), ("fiche", sheet), ("texte", b"Ngh!\0\0\0\0")):
            self.assertEqual(q().data_kind(b), kind)
        d = self.quest(points)
        q().decode(d)
        self.assertEqual(list(d.data.values()), [points])

    def test_donnee_designee(self):
        """Texte visé par npc_text_id (F8DC) : une donnée, quelle que soit sa forme."""
        g = GC().label(0).raw(0xF8, 0xDC, 105, 60, 1, 0, 0x01).label(1).raw(0xF9, 0x36, 0xFE, 0x00).label(2).raw(0x01)
        d = q().gc_quest(g.bin())
        q().decode(d)
        self.assertEqual(list(d.data.values()), [bytes([0xF9, 0x36, 0xFE, 0x00])])

    def test_quetes_integrees(self):
        """Toutes les quêtes de l'épisode 2 déjà dans l'image ou servies passent la garde."""
        n = 0
        for k in [201, 204, 216, 222, 223, 224, 239, *range(421, 439), 494]:
            for f in QUESTS.glob(f"**/q{k}-gc-e.bin"):
                d = q().gc_quest(f.read_bytes())
                q().add_labels(d)
                q().decode(d)
                n += 1
        if not n:
            self.skipTest("quêtes absentes")
        self.assertEqual(n, 26)


@needs_disc
class Quetes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tool("quest341")
        cls.rom = ROM.read_bytes()
        cls.fmts = tool("zone144").op_formats(cls.rom)

    def test_cinq_langues(self):
        """Chaque script se traduit en entier : que des opcodes du DC, sauts vers des étiquettes définies, rien de recopié hors fiches."""
        for n in self.t.QUESTS:
            for lang in "EFGJS":
                _q, t, k = self.t.script(n, lang, self.fmts, DISC)
                self.assertGreater(k, 500)
                self.assertEqual(len(t.data), 2 if n == 22 else 0, (n, lang))
                self.assertIn(self.t.flags(n)[1], self.set_flags(t), (n, lang))

    def set_flags(self, t):
        quest216 = self.t.quest216
        full = dict(self.fmts)
        for op, (_n, f, _h, _d) in quest216.NEW_OPS.items():
            full.setdefault(quest216.dc_index(op), (f, None))
        return {a[0] for _at, op, a in quest216.disasm(bytes(t.code), t.labels, full, t.data) if op == 0x13}

    def test_temoin(self):
        """quest03 japonaise du GC, traduite : le fichier du disque de la Ver.2, à une étiquette et du bourrage près."""
        d = self.t.source(3, "J", DISC)
        t = self.t.quest216.translate(d, self.fmts)
        self.assertEqual(self.t.quest216.check(bytes(t.code), t.labels, self.fmts, t.data), 233)

    def test_classes(self):
        for n in self.t.QUESTS:
            self.assertEqual(self.t.classes(self.t.placements(n, DISC), self.rom), set(), n)


class Deblocage(unittest.TestCase):
    def test_regles(self):
        """Conditions du GC (802199D8) dans ext/quest341."""
        src = (REPO / "ext" / "quest341" / "quest341.cpp").read_text(encoding="utf-8")
        for row in ("{ 0x80, { 0x77, 0x79, 0x7F, 0x85 } }", "{ 0x82, { 0x65, 0x67, 0x6B, 0x21 } }",
                    "{ 0x88, { 0x65, 0x67, 0x6B, 0x30 } }", "{ 0x8E, { 0x8D, 0x91, 0x30, 0 } }"):
            self.assertIn(row, src)

    @needs_build
    def test_preuve(self):
        """Les remplacements s'appliquent une fois au texte de la preuve."""
        ext = json.loads((REPO / "ext" / "quest341" / "ext.json").read_text(encoding="utf-8"))
        self.assertEqual([(h["kind"], h["at"], h["target"]) for h in ext["hooks"]],       # sans détour, la fonction n'est jamais appelée
                         [("detour", p["orig"], p["label"]) for p in ext["proof_functions"]])
        for p in ext["proof_functions"]:
            s = (DECOMP / p["proof"]).read_text(encoding="utf-8")
            for e in p["edits"]:
                self.assertEqual(s.count(e["find"]), 1)


if __name__ == "__main__":
    unittest.main()
