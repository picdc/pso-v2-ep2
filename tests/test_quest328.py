"""Phase 328 : recettes de Montague ajoutées aux quêtes 20 et 21, cinq langues (tools/dc/quest328.py, docs/dc/447)."""
import functools
import unittest

from common import DECOMP, REPO, needs, tool
from test_donnees_lecture import SOURCE, disque

GC = REPO / "disc" / "extract" / "files"
ROM = DECOMP / "build" / "baserom.bin"
NOMS = {(20, x) for x in "EFGJS"} | {(21, x) for x in "EFGJS"}


@functools.lru_cache(None)
def scripts():
    """{(quête, langue): (script d'origine, script étendu)} et la table des opcodes."""
    q = tool("quest328")
    fmts = q.zone144.op_formats(ROM.read_bytes())
    lire = lambda n: disque().lire(n.split("/", 1)[1])                       # noqa: E731
    neufs = q.files(lire, GC, fmts)
    return {(n, x): (q.Bin(lire(f"PSO/QUEST/QUEST{n}_{x}.BIN")), q.Bin(neufs[f"PSO/QUEST/QUEST{n}_{x}.BIN"])) for n, x in NOMS}, fmts


class Joueur:
    """Interprète réduit aux opcodes de la chaîne : sac de codes, étiquette de départ ; note l'arme créée et la dernière fenêtre."""
    def __init__(self, b, fmts, sac):
        q = tool("quest328")
        self.b, self.sac, self.cree, self.fenetre, self.sauts = b, list(sac), None, None, []
        self.prog = {a: (o, x) for a, o, x in q.ops(b, fmts)}
        self.ordre = sorted(self.prog)

    def jouer(self, etiquette, arrets):
        regs, at = {}, self.b.labels[etiquette]
        for _ in range(2000):
            o, x = self.prog[at]
            suite = self.ordre[self.ordre.index(at) + 1] if at != self.ordre[-1] else None
            code = lambda r: tuple(regs[r + i] for i in range(3))              # noqa: E731,B023
            if o == 0x01:
                return None
            if o == 0x09:
                regs[x[0]] = x[1]
            elif o == 0xB7:
                regs[x[1]] = 1 if code(x[0]) in self.sac else 0xFFFFFFFF
            elif o == 0xB6:
                regs[x[1]] = 1
                self.sac.remove(code(x[0]))
            elif o == 0xB4:
                self.cree = code(x[0])
                regs[x[1]] = 1
            elif o == 0x5A:
                self.fenetre = x[0]
            saut = {0x28: x[0] if x else None}.get(o)
            if o == 0x33 and regs[x[0]] != x[1]:                             # jmpi_gt … -1 : l'objet a été trouvé
                saut = x[2]
            if saut is not None:
                if saut in arrets:
                    return saut
                suite = self.b.labels[saut]
            at = suite
        raise AssertionError("boucle")


@needs(GC, SOURCE, ROM)
class Recettes(unittest.TestCase):
    def test_origine_gardee(self):
        """Code et étiquettes d'origine à l'octet, sauf l'étiquette 426."""
        for k, (a, b) in scripts()[0].items():
            self.assertEqual(b.code[:len(a.code)], a.code, k)
            self.assertEqual([i for i, x in enumerate(a.labels) if b.labels[i] != x], [426], k)
            self.assertEqual(b.head[12:], a.head[12:], k)
            self.assertTrue(all(x < len(b.code) for x in b.labels[len(a.labels):]), k)

    def test_vingt_recettes(self):
        """Chacun des 20 matériaux est pris et donne son arme, dans les dix scripts : 8 recettes neuves en anglais, 14 ailleurs, 15 en 21 allemande."""
        q = tool("quest328")
        premieres = [(0, 0x17, 0), (0, 0x18, 0), (0, 0x19, 0), (0, 0x1A, 0), (0, 0x1B, 0), (1, 2, 0x1A)]
        vieilles = [(0, 0x62, 0), (0, 0x60, 0), (0, 0x53, 0), (0, 0x54, 0), (0, 0x67, 0), (0, 0x4D, 0)]
        neuves = [(0, 7, 13), (0, 3, 12), (0, 3, 13), (0, 13, 6), (0, 13, 7), (0, 13, 8), (0, 5, 25), (0, 5, 24)]
        parts = [(3, 13, i) for i in range(6)] + [(3, 14, i) for i in range(6)] + [(3, 13, 9 + i) for i in range(8)]
        noms = (b"BAZOOKA", b"BERILL", b"ASSASSIN", b"BOOMA", b"GOBOOMA", b"GIGOBOOMA", b"GAL WIND", b"RAPPY")
        s, fmts = scripts()
        for k, (a, b) in s.items():
            avant = 12 if k[1] == "E" else 5 if k == (21, "G") else 6            # 21 allemande : 030D05 cassée d'origine
            self.assertEqual(len(q.known(q.ops(a, fmts))), avant, k)
            self.assertEqual(len(b.labels) - len(a.labels), 3 * (20 - avant), k)
            for i, (part, arme) in enumerate(zip(parts, premieres + vieilles + neuves)):
                j = Joueur(b, fmts, [part, (3, 0, 0)])
                j.jouer(420, {414, 427})
                self.assertEqual((j.cree, j.sac), (arme, [(3, 0, 0)]), (k, part))
                if k[1] != "J" and i >= 12:
                    self.assertIn(noms[i - 12], j.fenetre.upper(), k)

    def test_anciennes_recettes(self):
        """C-BRINGER'S RIFLE, première recette : même arme avant et après ; elle passe avant les neuves."""
        s, fmts = scripts()
        for k, (a, b) in s.items():
            for x in (a, b):
                j = Joueur(x, fmts, [(3, 13, 4), (3, 13, 9)])
                j.jouer(420, {414, 427})
                self.assertEqual(j.cree, (0, 27, 0), k)

    def test_sans_materiau(self):
        """Rien dans le sac : le dialogue d'origine (414), rien n'est créé."""
        s, fmts = scripts()
        for k, (a, b) in s.items():
            for x in (a, b):
                j = Joueur(x, fmts, [])
                self.assertEqual((j.jouer(420, {414, 427}), j.cree), (414, None), k)


if __name__ == "__main__":
    unittest.main()
