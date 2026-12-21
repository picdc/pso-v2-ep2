"""Phase 285 : EF (sync_register2) du GC traduit en D9 (sync_register) quand la valeur empilée est immédiate (docs/dc/396).
Seules ces instructions changent : on compare, instruction par instruction, les scripts DC des 18 quêtes du Labo produits
avec et sans la correction (sans : D9 rendu en EF à l'émission ; aucun autre D9 n'est émis par le traducteur)."""
import functools
import unittest
import unittest.mock

from common import DECOMP, needs, tool

SETS = DECOMP / "tools" / "external" / "pso-solo-enhancement" / "newserv" / "system" / "quests" / "government-console-ep2"
ROM = DECOMP / "build" / "baserom.bin"
QUESTS = range(421, 439)
CHANGED = {424: 30, 427: 4, 429: 30}               # quêtes et nombre d'instructions EF -> D9 (relevé, docs/dc/396)


@functools.lru_cache(None)
def q():
    return tool("quest216")


@functools.lru_cache(None)
def fmts():
    return tool("zone144").op_formats(ROM.read_bytes())


def dc(n, fixed):
    """Script DC désassemblé de la quête n, avec ou sans la correction."""
    Q = q()
    orig = Q.Translation.emit

    def emit(self, op, *args):
        return orig(self, 0xEF if op == 0xD9 else op, *args)
    with unittest.mock.patch.object(Q.Translation, "emit", orig if fixed else emit):
        t = Q.translate(Q.gc_quest((SETS / f"q{n}-gc-e.bin").read_bytes()), fmts(), Q.end_flag(n))
    full = dict(fmts())
    for op, (_n, f, _h, _d) in Q.NEW_OPS.items():                     # opcodes neufs (comme quest216.check)
        full.setdefault(Q.dc_index(op), (f, None))
    return Q.disasm(bytes(t.code), t.labels, full), t.labels


@needs(SETS, ROM)
class Ef285(unittest.TestCase):
    def test_formats(self):
        """D9 et EF ont le même format DC (L L) : même taille, étiquettes inchangées."""
        self.assertEqual(fmts()[0xD9][0], "LL")
        self.assertEqual(fmts()[0xEF][0], "LL")

    def test_seules_les_instructions_ef_changent(self):
        changed = {}
        for n in QUESTS:
            (a, la), (b, lb) = dc(n, False), dc(n, True)
            self.assertEqual(la, lb, n)
            self.assertEqual(len(a), len(b), n)
            k = 0
            for x, y in zip(a, b):
                if x == y:
                    continue
                self.assertEqual((x[0], x[1], x[2]), (y[0], 0xEF, y[2]), n)     # même offset, mêmes arguments
                self.assertEqual(y[1], 0xD9, n)
                self.assertIn(y[2][1], (0, 1), n)                           # valeur immédiate du GC
                k += 1
            self.assertFalse(any(op == 0xEF for _o, op, _a in b), n)       # plus aucun EF (aucun registre empilé)
            if k:
                changed[n] = k
        self.assertEqual(changed, CHANGED)


if __name__ == "__main__":
    unittest.main()
