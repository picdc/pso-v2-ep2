"""Phase 293 : règles 17 et 21 sur une vraie mort (ext/regles252 et 255, docs/dc/372 et 375).

17 : 8C1EF6B8 player_mark_dead garde les mésètes quand le tas ne tombe pas. 21 : la réanimation par 6x31 qui suit la
poupée (8C027910 Player_revive) rend PV et PT pleins, une seule fois."""
import struct
import unittest

from test_code_machine import LOG, USER, Script, log_entries, needs_build
from test_regles25x import Base
from test_regles28x import BLOC, machine

SET_HP, REVIVE_HP, BATTLE, RESET = 0x8C04AB34, 0x8C02C998, 0x8C02B2A4, 0x8C020444
P, Q, VT, STATS, OUT = USER, USER + 0x1000, USER + 0x2000, USER + 0x3000, USER + 0x4000


def joueur(s, p):
    return (s.fill(p, 0, 0x900).w32(p + 0x18, VT).w32(VT + 0x108, RESET).w32(p + 0x184, STATS)
            .data(p + 0x198, struct.pack("<hh", 1420, 793)).w32(p + 0x34, 0xE00).w32(p + 0x350, 1))


class Forme(Base):
    def test_appelants(self):
        """8C1EF6B8 : entrée de la mort et 6x4D ; 8C027910 : 6x31 seulement (GC 801B4A54, toujours plein)."""
        self.callers(0x8C1EF6B8, ["player_phase_death_enter", "sub6x4D_handler"])
        self.callers(0x8C027910, ["sub6x31_handler"])


@needs_build
class Mesetas(unittest.TestCase):
    def mort(self, regle, bataille):
        m, sym = machine("regles252", {BATTLE: (bataille, False), RESET: (0, False)})
        s = joueur(Script().w8(BLOC + 17, regle), P).data(P + 0x330, struct.pack("<h", 500)).fill(STATS, 0, 0x40)
        s = s.w32(STATS + 0x20, 999999).call(sym["ext293_mark_dead"], P, keep=False)
        out = m.run(s.dump(STATS + 0x20, 4).dump(P + 0x330, 2).dump(P + 0x34, 4))
        return out[0], struct.unpack("<h", out[1])[0], out[2]

    def test_compte(self):
        for regle, bataille, reste in ((1, 0, 999999), (1, 1, 0), (0, 0, 0), (0, 1, 0)):
            self.assertEqual(self.mort(regle, bataille), (reste, 0, 0xE00 | 0x800), (regle, bataille))


@needs_build
class ScapeDoll(unittest.TestCase):
    def suite(self, regle, poupee, joueurs):
        """Player_revive pour chaque joueur, après la poupée du joueur `poupee` : ("plein" | "Ver.2") et PT."""
        m, sym = machine("regles255", {SET_HP: (0, False), REVIVE_HP: (0, False), RESET: (0, False)})
        s = joueur(joueur(Script().w8(BLOC + 21, regle), P), Q)
        if poupee:
            s = s.call(sym["ext293_doll_used"], poupee, keep=False)
        s = s.clear_log()
        for p in joueurs:
            s = s.call(sym["ext293_revive"], p, keep=False)
        out = m.run(s.dump(LOG, 256).dump(P + 0x332, 2).dump(P + 0x34, 4).dump(P + 0x350, 4))
        noms = {0: "plein", 1: "Ver.2"}                           # numéros des talons
        log = [(noms[e[0]], e[1]) for e in log_entries(out[0]) if e[0] in noms]
        return log, struct.unpack("<h", out[1])[0], (out[2], out[3])

    def test_poupee_puis_6x31(self):
        self.assertEqual(self.suite(1, P, [P]), ([("plein", P)], 793, (0, 0)))

    def test_une_seule_fois(self):
        self.assertEqual(self.suite(1, P, [P, P])[0], [("plein", P), ("Ver.2", P)])

    def test_autre_joueur_et_sans_poupee(self):
        self.assertEqual(self.suite(1, P, [Q, P])[0], [("Ver.2", Q), ("plein", P)])
        self.assertEqual(self.suite(1, 0, [P])[:2], ([("Ver.2", P)], 0))

    def test_sans_la_regle(self):
        self.assertEqual(self.suite(0, P, [P])[:2], ([("Ver.2", P)], 0))


if __name__ == "__main__":
    unittest.main()
