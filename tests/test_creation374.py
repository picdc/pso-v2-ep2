"""Phase 374 (docs/dc/474-classes-gc-creation.md) : HUcaseal, FOmar et RAmarl à l'écran de création (tools/dc/creation374.py)."""
import functools
import struct
import unittest

from common import CDI, REPO, needs, tool

GC = REPO / "disc" / "extract" / "files"
RELINK = REPO / "decomp" / "build" / "relink" / "dp_address.relink.bin"
donnees = needs(GC / "PsoV3.dol", GC / "ccconsole_e.GVM", RELINK, CDI)


@functools.lru_cache(None)
def outils():
    return tool("creation374"), RELINK.read_bytes(), (GC / "PsoV3.dol").read_bytes(), tool("cdi_iso").CdiIso(str(CDI))


class Textes(unittest.TestCase):
    def test_descriptions(self):
        """Quatre lignes par classe, codables, pas plus larges que les plus larges du DC (38 ; 40 octets en japonais)."""
        m = tool("creation374")
        for l in m.LANGUES:
            for c, t in m.DESCRIPTIONS[l].items():
                self.assertEqual(len(t), 4)
                self.assertTrue(t[0].startswith(m.NOMS[c]))
                for x in t:
                    b = x.encode("cp932" if l == "Japanese" else "latin-1")
                    self.assertLessEqual(len(b), 40 if l == "Japanese" else 38, x)

    def test_ordre(self):
        """Quatre classes par type, chacune une fois : le type est le rang divisé par quatre."""
        m = tool("creation374")
        self.assertEqual(sorted(m.ORDRE), list(range(12)))
        types = {0: 0, 1: 0, 2: 0, 9: 0, 3: 1, 4: 1, 5: 1, 11: 1, 6: 2, 7: 2, 8: 2, 10: 2}
        self.assertEqual([types[c] for c in m.ORDRE], [r // 4 for r in range(12)])


@donnees
class Fichiers(unittest.TestCase):
    def test_textes(self):
        """Noms 9 à 11 et douze lignes de plus ; toutes les autres entrées relisent les mêmes octets, dans les cinq langues."""
        m, _exe, _dol, iso = outils()
        w = tool("weapon146")
        for l in m.LANGUES:
            v = [iso.read_file(f"/PSO/TEXT{l.upper()}.PR{k}") for k in (2, 3)]
            n = m.textes(*v, l, w)
            a, b = m.text.read_pair(*v)[0], m.text.read_pair(*n)[0]
            self.assertEqual([b.get_bytes(6, c) for c in (9, 10, 11)], [b"HUcaseal", b"FOmar", b"RAmarl"])
            self.assertEqual((b.count(6), b.count(11)), (12, m.NB_LIGNES + 12))
            self.assertEqual(b.get_bytes(11, m.NB_LIGNES)[:8], b"HUcaseal")
            for c in range(a.n):
                for k in range(a.count(c)):
                    if (c, k) == (6, 9):
                        continue
                    self.assertEqual(a.is_ptr[c][k], b.is_ptr[c][k], (l, c, k))
                    if a.is_ptr[c][k] and a.collections[c][k] >= len(a.pool):
                        self.assertTrue(w.same_array_pos(a, b, c, k), (l, c, k))
                    elif a.is_ptr[c][k]:
                        self.assertEqual(a.get_bytes(c, k), b.get_bytes(c, k), (l, c, k))
                    else:
                        self.assertEqual(a.collections[c][k], b.collections[c][k], (l, c, k))

    def test_images(self):
        """Les 14 textures d'avant à l'octet, puis la nôtre ; chaque image neuve est dans la texture et n'est pas vide."""
        m, exe, _dol, iso = outils()
        v = iso.read_file("/PSO/CCCONSOLE.PVM")
        a, b = m.pvr.read_pvm(v), m.pvr.read_pvm(m.console_pvm(exe, v, (GC / "ccconsole_e.GVM").read_bytes()))
        self.assertEqual(b.textures()[:14], a.textures())
        self.assertEqual([e["gbix"] for e in b.entries[:14]], [e["gbix"] for e in a.entries])
        w, h, d = m.pvr.to_rgba(m.pvr.parse_pvrt(b.textures()[14]))
        im = m.Image(w, h, d)
        for s in m.sprites_neufs():
            c = im.coupe(*s[4:8])
            self.assertLessEqual((s[6], s[7]), (256, 256))
            self.assertGreater(sum(c.d[3::4]) / 255 / (c.w * c.h), 0.25, s)

    def test_tables(self):
        m, exe, dol, _iso = outils()
        s = m.source(exe, dol, tool("ply243").dol_read)
        def table(nom):
            return struct.pack(f"<{s.split(f' {nom}[')[1].split(']')[0]}I",
                               *(int(x, 16) for x in s.split(f" {nom}[")[1].split("{\n")[1].split("};")[0].replace("\n", " ").split(",") if x.strip()))
        rd = lambda a, n: exe[a - m.LOAD:a - m.LOAD + n]
        self.assertEqual(table("ext374_camera")[:72], rd(m.CAMERA, 72))
        self.assertEqual([round(x, 2) for x in struct.unpack("<6f", table("ext374_camera")[72:])], [1.08, 1.5, 1.2, 1.7, 1.13, 1.5])
        self.assertEqual(table("ext374_hexagone")[:216], rd(m.STATS, 216))
        self.assertTrue(all(0 <= x <= 5 for x in struct.unpack("<18i", table("ext374_hexagone")[216:])))
        self.assertEqual(table("ext374_sprites")[:20 * m.NB_SPRITES], rd(m.SPRITES, 20 * m.NB_SPRITES))


if __name__ == "__main__":
    unittest.main()
