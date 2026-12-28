"""Phase 249 (docs/dc/364-cote-de-nuit.md) : Côte de nuit (variante 27) et q201 « Dream Messenger » dans l'image."""
import struct
import unittest

from common import DECOMP, REPO, tool

EVENTS = DECOMP / "tools" / "external" / "pso-solo-enhancement" / "newserv" / "system" / "quests" / "events"
ROM = DECOMP / "build" / "baserom.bin"
HAS_Q201 = (EVENTS / "q201-gc-e.bin").exists() and (EVENTS / "q201-gc.dat").exists() and ROM.exists()


def z():
    return tool("zone249")


class Reglages(unittest.TestCase):
    def test_constantes(self):
        m = z()
        self.assertEqual((m.VARIANT, m.LIGHT, m.FLOOR, m.RULE), (27, 0x22, 0x10, 9))
        self.assertEqual(m.MAP, ("map_jungle06", "map_jungle06_00"))
        self.assertEqual(m.name(), "event201")

    def test_regle_d_etage(self):
        r = z().rule_floor(lambda floor, var: floor)
        self.assertEqual(r(0x10, 27), 9)
        self.assertEqual(r(0x10, 8), 0x10)
        self.assertEqual(r(5, 28), 10)                       # phase 339 : règles des Fonds marins haut
        self.assertEqual(r(5, 29), 11)                       # phase 381 : règles des Fonds marins bas
        self.assertEqual((r(3, 3), r(5, 3)), (5, 5))         # q500 : CCA à l'étage 3
        self.assertEqual(r(3, 9), 3)

    def test_sources_ext(self):
        """Variante 27 : ressources de la Côte (zone167) et nom (zone175)."""
        s167 = (REPO / "ext" / "zone167" / "zone167.cpp").read_text(encoding="utf-8")
        self.assertIn("#define VAR_NIGHT_COAST 27", s167)
        self.assertIn("ext166_variant() == VAR_NIGHT_COAST", s167)
        s175 = (REPO / "ext" / "zone175" / "zone175.cpp").read_text(encoding="utf-8")
        self.assertIn("#define VAR_NAMES 30", s175)
        self.assertIn('"Seaside at Night",', s175)

    def test_designation_avec_opcodes_neufs(self):
        """zone216.designated lit un script qui contient F8BD..F8C4 et des blocs de données."""
        zone216 = z().zone216
        self.assertIn("NEW_OPS", zone216.designated.__code__.co_names)


@unittest.skipUnless(HAS_Q201, "q201 ou baserom absents (copie locale de newserv)")
class Quete(unittest.TestCase):
    def setUp(self):
        self.m = z()
        self.q, self.blocks = self.m.zone216.source(201, EVENTS)
        self.fmts = self.m.zone144.op_formats(ROM.read_bytes())

    def test_etages(self):
        m, zone217 = self.m, self.m.zone217
        old = dict(zone217.MAPS)
        zone217.MAPS[m.VARIANT] = m.MAP[1]
        try:
            t, floors = zone217.script(201, self.q, self.fmts, lambda s: None)
        finally:
            zone217.MAPS.clear()
            zone217.MAPS.update(old)
        self.assertEqual(floors, {0: 1, 0x10: 27})
        self.assertEqual(len(t.data), 6)

    def test_pnj_du_labo(self):
        """Le garçon (GC 0x09, salle 30) devient le MaleChild du DC et garde sa parole (talk 101, étiquette 200)."""
        m = self.m
        old = dict(m.zone216.NPC_TYPES)
        m.zone216.NPC_TYPES.setdefault(m.BOY, 0x09)
        try:
            out, talk = m.zone216.labo_npcs(self.blocks[(2, 0)])
        finally:
            m.zone216.NPC_TYPES.clear()
            m.zone216.NPC_TYPES.update(old)
        self.assertIn((0x09, 101, 200), talk)
        self.assertEqual(len(out), 19)
        self.assertEqual(sum(struct.unpack_from("<H", x)[0] == 0x09 for x in out), 2)

    def test_cote_de_nuit(self):
        """Étage GC 16 : 5 clés 0xC0 (gardées) et 2 TObjNpcEnemy 0x33 (gardés depuis la phase 280)."""
        o, e = self.blocks[(1, 16)], self.blocks[(2, 16)]
        self.assertEqual(sum(struct.unpack_from("<H", o, i)[0] == self.m.KEY for i in range(0, len(o), 0x44)), 5)
        self.assertEqual(sum(struct.unpack_from("<H", e, i)[0] == self.m.NPC_ENEMY for i in range(0, len(e), 0x48)), 2)


if __name__ == "__main__":
    unittest.main()
