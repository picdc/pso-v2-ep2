"""Phase 449 (docs/dc/621-voiles-de-couleur.md) : voile de couleur plein écran, opcode F8F3 (GC F92D), ext/voile449."""
import json
import pathlib
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import LOG, Machine, Script, log_entries, needs_build, needs_qemu
from test_quest320 import FMTS320, L
from test_zone216 import GC, REGS, REGSP, build

MAN = json.loads((REPO / "ext/voile449/ext.json").read_text(encoding="utf-8"))
FMTS = {**FMTS320, **{k: ("BB", 0) for k in (0x1A, 0x1C, 0x1E)}}
ALLOC, FREE, CTOR, DTOR, DRAW, BLEND = 0x8C122AC8, 0x8C122B3C, 0x8C0330E4, 0x8C03311C, 0x8C39BE6C, 0x8C38D9F8
SAVE, RESTORE, NOFOG, FOG = 0x8C0A3094, 0x8C0A30E4, 0x8C39EBD4, 0x8C39EC04
OBJ = REGS + 0x2000


class Traducteur(unittest.TestCase):
    def code(self, g, servie=True):
        q, s = tool("quest216"), tool("quest452")
        if not servie:
            return bytes(q.translate(q.gc_quest(g.bin(216)), FMTS).code)
        with s.served_exit():
            return bytes(s.quest216.translate(s.quest216.gc_quest(g.bin(216)), FMTS).code)

    def test_immediats(self):
        """Rouge, vert, bleu, alpha, durée : cinq registres empruntés à la pile, puis rendus."""
        c = self.code(GC().label(0).raw(*(x for v in (0, 0, 32, 128, 30) for x in (0x4A, v)), 0xF9, 0x2D, 1))
        self.assertEqual(c, bytes([0xF8, 0xC6, 1]) + L(5) + b"".join(bytes([9, 1 + i]) + L(v) for i, v in enumerate((0, 0, 32, 128, 30)))
                         + bytes([0xF8, 0xF3, 1, 0xF8, 0xC7, 1]) + L(5) + bytes([1]))

    def test_registres(self):
        """Cinq registres à la suite : tels quels. Sinon, les registres empruntés évitent ceux qu'on lit."""
        self.assertEqual(self.code(GC().label(0).raw(*(x for r in range(60, 65) for x in (0x48, r)), 0xF9, 0x2D, 1)), bytes([0xF8, 0xF3, 60, 1]))
        c = self.code(GC().label(0).raw(0x48, 3, 0x4A, 0, 0x4A, 0, 0x4A, 255, 0x4A, 9, 0xF9, 0x2D, 1))
        self.assertEqual(c[:10], bytes([0xF8, 0xC6, 4]) + L(5) + bytes([8, 4, 3]))

    def test_image(self):
        """Hors des quêtes servies, le voile reste retiré : l'image garde ses scripts."""
        self.assertEqual(self.code(GC().label(0).raw(*(x for v in (0, 0, 0, 255, 30) for x in (0x4A, v)), 0xF9, 0x2D, 1), False), bytes([1]))

    def test_manifeste(self):
        a = 0x8C3235C8 + 8 * 0x1F3
        _n, f, han, dec = tool("quest216").NEW_OPS[0xF8F3]
        self.assertEqual({h["at"]: h.get("value", h.get("target")) for h in MAN["hooks"]}, {f"{a:08X}": f"{dec:08X}", f"{a + 4:08X}": han})
        self.assertEqual(f, "B")


@needs_qemu
@needs_build
class Machine449(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            m = pathlib.Path(d) / "essai449.json"
            m.write_text(json.dumps({k: MAN[k] for k in ("base", "limit", "stub_at")} | {
                "name": "essai449", "sources": [], "hooks": [], "include": [str(REPO / "ext/voile449/ext.json")]}))
            cls.img, cls.seg, cls.sym, _h = build(m)

    def depart(self):
        return Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).fill(OBJ, 0, 64).w32(self.sym["ext449_color"], 0)

    def run_(self, s, tas=OBJ):
        stubs = {ALLOC: tas, FREE: 0, CTOR: 0, DTOR: 0, DRAW: 0, BLEND: 0, SAVE: 0, RESTORE: 0, NOFOG: 0, FOG: 0}
        return Machine(self.img, {a: (v, False) for a, v in stubs.items()}, self.seg).run(s)

    def voile(self, s, *v):
        for i, x in enumerate(v):
            s.w32(REGS + 4 * (10 + i), x)
        return s.call(self.sym["ext449_op_veil"], 10, keep=False)

    def methodes(self):
        """(destructeur, marche, dessin) lus dans la table posée par le premier voile."""
        s = self.voile(self.depart(), 0, 0, 0, 0, 0).dump(OBJ + 0x18, 4)
        vt = self.run_(s)[0]
        return struct.unpack("<7I", self.run_(self.voile(self.depart(), 0, 0, 0, 0, 0).dump(vt, 28))[0])[2:5]

    def couleurs(self, *suite):
        """suite : cinq valeurs (un voile) ou un nombre d'images. Rend la couleur ARVB après chaque image."""
        _d, marche, _r = self.methodes()
        s = self.depart()
        for x in suite:
            if isinstance(x, tuple):
                self.voile(s, *x)
            else:
                for _ in range(x):
                    s.call(marche, OBJ, keep=False).dump(self.sym["ext449_color"], 4)
        return self.run_(s)

    def test_pas_a_pas(self):
        """De la couleur actuelle à la nouvelle en n images, puis elle reste."""
        self.assertEqual(self.couleurs((0, 0, 0, 255, 4), 7), [0, 0x3F000000, 0x7F000000, 0xBF000000] + [0xFF000000] * 3)
        self.assertEqual(self.couleurs((0, 0, 32, 128, 0), 2, (255, 0, 0, 0, 2), 4), [0x80000020] * 3 + [0x407F0010] + [0x00FF0000] * 2)

    def test_interrompu(self):
        """Un voile lancé pendant un autre part de la couleur affichée."""
        self.assertEqual(self.couleurs((255, 255, 255, 255, 2), 2, (0, 0, 0, 0, 0), 1), [0, 0x7F7F7F7F, 0])

    def test_un_seul_objet(self):
        """Deux voiles, un objet ; détruit avec l'étage, la couleur repart de zéro et le voile suivant refait un objet."""
        d, marche, _r = self.methodes()
        s = self.voile(self.voile(self.depart(), 1, 2, 3, 4, 0), 5, 6, 7, 8, 0).call(marche, OBJ, keep=False)
        s.call(d, OBJ, 1, keep=False).dump(self.sym["ext449_color"], 4)
        e = self.voile(s, 1, 1, 1, 1, 0).dump(LOG, 512)
        r = self.run_(e)
        self.assertEqual(r[0], 0)
        self.assertEqual([x[0] for x in log_entries(r[1])], [0, 2, 3, 1, 0, 2])          # alloc, ctor, dtor, free, alloc, ctor

    def test_dessin(self):
        """Transparent : rien n'est dessiné. Sinon un polygone de quatre sommets, sans brouillard."""
        _d, marche, dessin = self.methodes()
        for alpha, veut in ((0, []), (1, [6, 8, 5, 5, 4, 9, 7])):
            s = self.voile(self.depart(), 255, 255, 255, alpha, 0).call(marche, OBJ, keep=False).clear_log()
            e = log_entries(self.run_(s.call(dessin, OBJ, keep=False).dump(LOG, 512))[0])
            self.assertEqual([x[0] for x in e], veut)
            if e:
                self.assertEqual(e[4][2:4], (4, 0x62))

    def test_tas_plein(self):
        """Pas de place : pas de voile, pas d'accès au pointeur nul."""
        self.assertEqual(self.run_(self.voile(self.depart(), 1, 1, 1, 255, 0).dump(LOG, 64), 0)[0][0], 0x20 + 0x20)


if __name__ == "__main__":
    unittest.main()
