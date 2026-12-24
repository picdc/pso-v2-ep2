"""Phase 416 (docs/dc/516) : compteurs de quête (F8E1, F8E2) et q223 « The East Tower » servie par newserv."""
import json
import pathlib
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import Machine, Script, needs_build, needs_qemu
from test_quest320 import FMTS320, QUESTS, ROM, translate
from test_zone216 import GC, L, REGSP, REGS, build

BACK = QUESTS / "tower" / "q223-gc-e.bin"
RESERVE = 0xD3C                                          # Ext296.compteurs


def q():
    return tool("quest216")


def compter(g, n=479):
    t = q().translate(q().gc_quest(g.bin(n)), FMTS320)
    q().check(bytes(t.code), t.labels, FMTS320, t.data)
    return t


class Traducteur(unittest.TestCase):
    def test_registre(self):
        """Numéro et valeur dans des registres : passés tels quels."""
        g = GC().label(0).raw(0x48, 1, 0x4A, 3, 0xF9, 0x25, 0x48, 1, 0x48, 3, 0xF9, 0x26, 0x01)
        self.assertEqual(bytes(compter(g).code), bytes([0xF8, 0xE1, 1, 3, 0xF8, 0xE2, 1, 3, 0x01]))

    def test_immediat(self):
        """Numéro et valeur immédiats : posés d'abord dans des registres libres."""
        g = GC().label(0).raw(0x49, L(2), 0x4A, 3, 0xF9, 0x25, 0x49, L(2), 0x49, L(9), 0xF9, 0x26, 0x01)
        c = bytes(compter(g).code)
        a, b = c[1], c[17]
        self.assertNotIn(3, (a, b))
        self.assertEqual(c, bytes([9, a]) + L(2) + bytes([0xF8, 0xE1, a, 3, 9, a]) + L(2) + bytes([9, b]) + L(9)
                         + bytes([0xF8, 0xE2, a, b, 1]))

    def test_autres_quetes(self):
        """Une quête hors de COUNTERS garde l'ancienne traduction : lecture 0, écriture retirée."""
        g = GC().label(0).raw(0x48, 1, 0x4A, 3, 0xF9, 0x25, 0x48, 1, 0x48, 3, 0xF9, 0x26, 0x01)
        self.assertEqual(bytes(translate(g).code), bytes([9, 3]) + L(0) + bytes([1]))

    def test_valeur_lue(self):
        """Un registre lu dans un compteur n'est plus une constante : sa valeur de départ ne le remplace pas."""
        g = GC().label(0).raw(9, 3, L(5), 0x48, 1, 0x4A, 3, 0xF9, 0x25, 0x48, 3, 0x48, 3, 0xB0, 0x01)
        self.assertEqual(bytes(compter(g).code)[-5:], bytes([0xF8, 0xD5, 3, 3, 1]))

    def test_tour_ouest(self):
        """Phase 418 : q224, étage 10 = variante 28, clé gardée à cet étage pour q224 seulement."""
        c = tool("quest416")
        Z, z217, z190 = c.zone249, c.zone217, c.zone190
        self.assertEqual(c.LIST[224][2], {0: 1, 10: Z.SEABED_VARIANT, 17: 17})
        maps, rules = z217.MAPS, z190.rules
        with c.seabed(224):
            self.assertEqual(z217.MAPS[28], "map_seabed01_02")
            self.assertEqual(z190.rules(10)[Z.KEY], (Z.KEY, "keep"))
        self.assertIs(z217.MAPS, maps)
        self.assertIs(z190.rules, rules)
        with c.seabed(223):
            self.assertIs(z217.MAPS, maps)

    def test_manifeste(self):
        hooks = {h["at"]: h.get("value", h.get("target")) for h in json.loads((REPO / "ext/quest416/ext.json").read_text())["hooks"]}
        self.assertEqual(len(hooks), 4)
        for op in (0xF8E1, 0xF8E2):
            _n, _f, han, dec = q().NEW_OPS[op]
            a = 0x8C3235C8 + 8 * (0x100 + (op & 0xFF))
            self.assertEqual((hooks[f"{a:08X}"], hooks[f"{a + 4:08X}"]), (f"{dec:08X}", han))


@needs_qemu
@needs_build
class Compteurs(unittest.TestCase):
    def test_lecture_ecriture(self):
        with tempfile.TemporaryDirectory() as d:
            m = pathlib.Path(d) / "essai416.json"
            base = json.loads((REPO / "ext/quest416/ext.json").read_text())
            m.write_text(json.dumps({k: base[k] for k in ("base", "limit", "stub_at")} | {
                "name": "essai416", "sources": [], "hooks": [],
                "include": [str(REPO / "ext/sauve296/ext.json"), str(REPO / "ext/quest416/ext.json")]}))
            img, seg, sym, _h = build(m)
        vif = sym["ext296_vif"]
        s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).fill(vif, 0xEE, 0xE84).fill(vif + RESERVE, 0, 64)
        for i, v in ((0, 5), (2, 0x20), (15, 0xFFFFFFFF), (16, 7), (0xFFFFFFFF, 7)):
            s.w32(REGS + 4, i).w32(REGS + 12, v).call(sym["ext416_op_set"], 1, 3, keep=False)
        for k, i in enumerate((0, 2, 15, 16, 0xFFFFFFFF, 1)):
            s.w32(REGS + 4, i).w32(REGS + 4 * (20 + k), 99).call(sym["ext416_op_get"], 1, 20 + k, keep=False)
        regs, bloc = Machine(img, {}, seg).run(s.dump(REGS + 80, 24).dump(vif, 0xE84))
        self.assertEqual(struct.unpack("<6I", regs), (5, 0x20, 0xFFFFFFFF, 0, 0, 0))
        self.assertEqual(struct.unpack_from("<16I", bloc, RESERVE), (5, 0, 0x20) + (0,) * 12 + (0xFFFFFFFF,))
        self.assertEqual(set(bloc[:RESERVE] + bloc[RESERVE + 64:]), {0xEE})      # rien d'autre n'a bougé


@unittest.skipUnless(BACK.exists() and ROM.exists(), "quêtes newserv ou image absentes")
class Quete(unittest.TestCase):
    def test_q223(self):
        z = tool("zone218")
        Q, fmts = z.quest216, tool("zone144").op_formats(ROM.read_bytes())
        g = Q.gc_quest(BACK.read_bytes())
        t = Q.translate(g, fmts)
        self.assertEqual((g.number, g.number in Q.COUNTERS), (479, True))
        self.assertGreater(Q.check(bytes(t.code), t.labels, fmts, t.data), 1200)
        self.assertEqual((t.report["neufs"]["read_counter"], t.report["neufs"]["write_counter"]), (3, 2))

    def test_seule(self):
        """Les quêtes de l'image n'ont pas de compteurs : leurs fichiers ne changent pas."""
        self.assertEqual(q().COUNTERS, {479, 480, 459})
        c = tool("quest416")
        self.assertEqual({n: c.SERVED + n for n in c.LIST}, {223: 9223, 204: 9204, 224: 9224})
        self.assertFalse(set(c.LIST) & set(tool("quest320").LIST))


if __name__ == "__main__":
    unittest.main()
