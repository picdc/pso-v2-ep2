"""Phase 327 : les huit armes de Montague (items176 : MONTAGUE ; ext/items176/montague327.cpp ; docs/dc/446)."""
import struct
import sys
import unittest

from common import REPO, needs, tool
from test_code_machine import LOG, USER, Machine, Script, log_entries, needs_build, needs_qemu
from test_donnees_lecture import SOURCE, afs
from test_donnees_objets import prs
from test_items176 import built, fichiers

GC = REPO / "disc" / "extract" / "files"
DRAW, TRAIL = 0x8C075A8C, 0x8C077324
BLADE, CLAW = 0x8C26E798, 0x8C27BA9C                                       # place 54 des vtables de TItemWpnBlade et TItemWpnClaw


def objets(modele):
    """Centres des modèles de chaque NJCM du fichier : [[(x, y, z, rayon)…]…]"""
    nj = tool("weapon146").converters(REPO)["nj"]
    out = []
    for tag, p, _s in nj.iff_chunks(modele)[0]:
        if tag != "NJCM":
            continue
        vus, pile = [], [0]
        while pile:
            o = pile.pop()
            m, = struct.unpack_from("<I", modele, p + o + 4)
            if m:
                vus.append(struct.unpack_from("<4f", modele, p + m + 8))
            pile += [x for x in reversed(struct.unpack_from("<2I", modele, p + o + 44)) if x]
        out.append(vus)
    return out


@needs(GC, SOURCE)
class Modeles(unittest.TestCase):
    def modele(self, group, variant):
        it, C = tool("items176"), tool("weapon146").converters(REPO)
        gc = C["itempmt"].parse(C["prs"].decompress((GC / "ItemPMT.prs").read_bytes()), True)
        row = next(r for r in it.weapon_table(gc) if r[:2] == (group, variant))
        return prs(afs(fichiers()[0]["ITEMMODEL.AFS"])[row[2]])

    def test_mains(self):
        """S-BERILL'S HANDS : deux objets, le second en miroir du premier (x opposé)."""
        a, b = objets(self.modele(3, 12))
        self.assertEqual(len(a), 2)
        for p, q in zip(a, b):
            self.assertAlmostEqual(p[0], -q[0], 3)
            for k in (1, 2, 3):
                self.assertAlmostEqual(p[k], q[k], 3)

    def test_lances(self):
        """RAPPY'S FAN et GAL WIND : un objet lancé à eux, pas une copie de l'arme tenue."""
        for v in (24, 25):
            m = objets(self.modele(5, v))
            self.assertEqual(len(m), 2)
            self.assertNotEqual(m[0], m[1])

    def test_ids(self):
        """Ids à la suite du rang S ; les anciens ne bougent pas."""
        it = tool("items176")
        self.assertEqual([it.ids()[(0, g, k)] for _c, _v, g, k in it.MONTAGUE], list(range(0x33D, 0x345)))
        self.assertEqual(it.ids()[(0, 0x8D, 0)], 0x33C)


@needs_qemu
@needs_build
class Dessin(unittest.TestCase):
    def dessin(self, vtable, variante, second=0xBBBB0000):
        """[(nœud, modèle au moment du dessin) ou ("traînée", côté)] et le modèle à la fin."""
        img, seg, sym = built()
        m = Machine(img, {DRAW: (1, True), TRAIL: (0, False)}, seg)
        w, sortie = USER, []
        fn = struct.unpack_from("<I", img, vtable - 0x8C010000)[0]
        s = Script().fill(w, 0, 0x240).w32(w + 0x38, 0xAAAA0000).w32(w + 0x1D4, second).w8(w + 0x138, variante).w32(w + 0x13C, w + 0x38)   # porteur : le talon relève le mot qu'il montre, le modèle
        r = m.run(s.clear_log().call(fn, w, keep=False).dump(LOG, 32 * 6).dump(w + 0x38, 4))
        for e in log_entries(r[0]):
            a = m.stubs[e[0]][0]
            self.assertEqual(e[1], w)
            sortie.append(("traînée", e[2]) if a == TRAIL else (e[3], e[5]))
        return sortie, r[1]

    def test_dagues(self):
        """Main droite au nœud 48, gauche au nœud 35 ; seule S-BERILL'S HANDS y prend son second objet, puis rend le premier."""
        A, B = 0xAAAA0000, 0xBBBB0000
        for v, second, gauche in ((0, B, A), (9, B, A), (13, B, A), (12, B, B), (12, 0, A), (14, B, B)):
            self.assertEqual(self.dessin(BLADE, v, second), ([(48, A), ("traînée", 1), (35, gauche), ("traînée", 0)], A), (v, second))

    def test_camouflage(self):
        """S-BERILL'S HANDS #1 (409) : visible pendant l'attaque et trois images après, puis très transparente ; #0 jamais."""
        img, seg, sym = built()
        fondu = 0x8C0755D0
        DRAPEAUX = 0x8C58C910
        self.assertEqual(struct.unpack_from("<I", img, 0x8C075BC0 - 0x8C010000)[0], sym["ext409_fade"])
        f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]
        # à la place du dessin d'un nœud : fr4 = 1.0, puis le crochet du fondu ; à celle du fondu : range fr4
        m = Machine(img, {TRAIL: (0, False)}, seg)
        w, o, res, code = USER, USER + 0x400, USER + 0x600, USER + 0x700
        appel = struct.pack("<8HI", 0x4F22, 0xF49D, 0xD002, 0x400B, 9, 0x4F26, 0x000B, 9, sym["ext409_fade"])
        range_ = struct.pack("<4HI", 0xD001, 0xF04A, 0x000B, 9, res)
        fn, = struct.unpack_from("<I", img, BLADE - 0x8C010000)
        for v, suite in ((14, [1.0] * 4 + [0.2] * 3), (12, [1.0] * 7)):
            s = Script().fill(w, 0, 0x240).fill(o, 0, 0x100).w32(w + 0x38, 1).w8(w + 0x138, v).w32(w + 0x13C, o).w32(o + 0x20, 2).w32(DRAPEAUX, 0)
            for a, b in ((DRAW, appel), (fondu, range_)):
                for k, (x,) in enumerate(struct.iter_unpack("<I", b)):
                    s.w32(a + 4 * k, x)
            for k in range(7):
                s.w32(w + 0x1FC, 0x10 if k == 0 else 0).call(fn, w, keep=False).dump(res, 4).dump(DRAPEAUX, 4).w32(DRAPEAUX, 0)
            r = m.run(s)
            self.assertEqual(r[::2], [f32(x) for x in suite], v)
            self.assertEqual([x & 0x800 for x in r[1::2]], [0x800 * (x < 1) for x in suite], v)          # CNK_CONSTANT_ATTR

    def test_griffes(self):
        """MORNING GLORY (420) et griffes de Booma au nœud de la main ; les autres au nœud 49, comme d'origine."""
        for v in range(10):
            n = 48 if v in (5, 6, 7, 8) else 49
            self.assertEqual(self.dessin(CLAW, v)[0], [(n, 0xAAAA0000), ("traînée", 1), ("traînée", 0)], v)


if __name__ == "__main__":
    unittest.main()
