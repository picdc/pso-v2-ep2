"""Phase 215 : Sinow Zoa / Zele et Deldepth dans les Fonds marins (tools/dc/zone215.py, ext/zone215, docs/dc/333)."""
import functools
import pathlib
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import Machine, Script, extension, needs_build, needs_qemu

GC = REPO / "disc" / "extract" / "files"


@functools.lru_cache(None)
def z():
    return tool("zone215")


def enemy(t, kids=0, room=0, wave=0, p6=0):
    x = bytearray(0x48)
    struct.pack_into("<HHHH", x, 0, t, 0, 0, kids)
    struct.pack_into("<HH", x, 0xC, room, wave)
    struct.pack_into("<h", x, 0x40, p6)
    return bytes(x)


class Outil(unittest.TestCase):
    def test_vivants(self):
        """Deldepth et Sinow Zoa passent dans LIVE ; Dolmolm et Morfos restent retirés."""
        z199 = z().zone199
        live, later = dict(z199.LIVE), dict(z199.LATER)
        try:
            z().live()
            e = b"".join(enemy(t) for t in (0xDB, 0xDC, 0xDD, 0xDE, 0xDF, 0xE0))
            kept = z199.live_only(e)
            self.assertEqual([struct.unpack_from("<H", kept, i)[0] for i in range(0, len(kept), 0x48)], [0xDB, 0xDC, 0xDF, 0xE0])
            self.assertEqual(set(z199.LATER), {0xDD, 0xDE})
        finally:
            z199.LIVE.clear(), z199.LIVE.update(live), z199.LATER.clear(), z199.LATER.update(later)

    def test_enfants(self):
        """Fiches des Fonds marins : Sinow Zoa à 0 enfant (zone154.children y mettait 4, ceux de l'Epsilon) ; GC à enfants : arrêt."""
        gc = enemy(0xE0) + enemy(0xDB)
        out = z().no_children([enemy(0xE0, 4), enemy(0xDB, 0), enemy(0xDC, 0)], gc, "essai")
        self.assertEqual([struct.unpack_from("<H", x, 6)[0] for x in out], [0, 0, 0])
        with self.assertRaises(SystemExit):
            z().no_children([], enemy(0xE0, 2), "essai")

    def test_description(self):
        d = z().describe([enemy(0xE0, room=3, wave=1), enemy(0xE0, room=4, wave=2, p6=1), enemy(0xDB, room=7), enemy(0xDC)])
        self.assertEqual(sorted(d), [0xDB, 0xE0])
        self.assertEqual([(r[0], r[1], r[4]) for r in d[0xE0]], [(3, 1, 0), (4, 2, 1)])

    def test_sons(self):
        """Partage de SE_TOWER.MLT : Zoa 0x30050..0x30056 (muettes laissées aux Fonds marins), Deldepth en banque 4,
        0x40024..0x40027 (à la suite, sous 0x7F) ; ni la Tour, ni Dolmolm (0x60..0x65), ni Morfos (0x66..0x6F)."""
        lots = z().se_lots()
        self.assertEqual([(n, b, len(ids)) for n, b, ids in lots], [("Sinow Zoa", 0x30050, 7), ("Deldepth", 0x40024, 4)])
        zoa = {(0x30050 & 0xFFFF) + i for i in range(7)}
        self.assertLessEqual(zoa, set(z().zone184.SE_MUTE))
        self.assertFalse(zoa & set(range(0x60, 0x70)))
        self.assertEqual(z().zone230.SE_FIRST, 0x60)

    def test_sources_copiees(self):
        """Copies de zoa.cpp et deldepth.cpp : SE_BASE défini avant les en-têtes ; en-têtes par lien vers ext/enemy21x/include."""
        with tempfile.TemporaryDirectory() as d:
            for p, se, h in ((z().deldepth_source(pathlib.Path(d)), "0x40024", "deldepth.h"),
                             (z().zoa_source(pathlib.Path(d)), "0x30050", "zoa.h")):
                text = p.read_text(encoding="utf-8")
                self.assertTrue(text.startswith(f"#define SE_BASE {se}"), p)
                self.assertLess(text.index("#define SE_BASE"), text.index(f'#include "include/{h}"'))
                self.assertTrue((p.parent / "include" / h).exists())

    def test_module(self):
        """Le module porte les deux classes et leurs fiches ; rien d'autre."""
        with tempfile.TemporaryDirectory() as d:
            srcs = z().module_sources(pathlib.Path(d), None)
        self.assertEqual([pathlib.Path(s).name for s in srcs],
                         ["zoa.cpp", "bp213.cpp", "gc_none.cpp", "deldepth.cpp", "bp214.cpp", "gc_none.cpp"])

    def test_table(self):
        """Table de création : Deldepth ajouté ; la ligne 0xE0 (Epsilon, 4 enfants) vise l'aiguillage, enfants inchangés."""
        z154 = z().zone154
        old = list(z154.CREATE)
        src = ("struct CE154 {\n};\nconst CE154 ext154_enemy_create[ENE_TEMPLE + 2] = {\n"
               "    { 0xdc, (unsigned long)ext184a_delbiter_create, 250000.0f, 0 },\n"
               "    { 0xe0, (unsigned long)ext184c_epsilon_create, 250000.0f, 4 },\n"
               "    { 0xFFFF, 0, 250000.0f, 0 },\n};\n")
        try:
            z154.CREATE = [(0xDC, "ext184a_delbiter_create", 0), (0xE0, "ext184c_epsilon_create", 4)]
            with tempfile.TemporaryDirectory() as d:
                (pathlib.Path(d) / "zone154_tables.cpp").write_text(src, encoding="utf-8")
                z().enemy_table(pathlib.Path(d))
                s = (pathlib.Path(d) / "zone154_tables.cpp").read_text(encoding="utf-8")
            self.assertIn("{ 0xe0, (unsigned long)ext215_e0_create, 250000.0f, 4 },", s)
            self.assertIn("{ 0xdb, (unsigned long)ext214_deldepth_create, 250000.0f, 0 },", s)
            self.assertIn("ENE_TEMPLE + 3]", s)
            self.assertIn("void *ext215_e0_create(void *rec);", s)
            self.assertEqual(z154.CREATE, [(0xDC, "ext184a_delbiter_create", 0), (0xE0, "ext215_e0_create", 4),
                                           (0xDB, "ext214_deldepth_create", 0)])
            self.assertEqual(z154.children(0xE0, 0), 4)                    # quêtes de la Tour : 4 dans la fiche
        finally:
            z154.CREATE = old

    def test_extension(self):
        s = (REPO / "ext" / "zone215" / "zone215.cpp").read_text(encoding="utf-8")
        for k in ('"ZONE215_CODE.BIN"', "#define VAR_UPPER 19", "#define VAR_LAST 22", "ext230_area_init();", "ext192_unload();"):
            self.assertIn(k, s)
        self.assertEqual(z().MODULE + ".BIN", "ZONE215_CODE.BIN")


@functools.lru_cache(None)
def built():
    e = extension("zone215")
    return bytes(e["exe"]), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@needs_qemu
@needs_build
class Aiguillage(unittest.TestCase):
    """zone215.cpp lié avec des doublures (selftest215.cpp), sous qemu-sh4."""

    def run_at(self, variant, calls):
        img, seg, sym = built()
        s = Script().w32(sym["ext215t_variant"], variant).w32(sym["ext215t_n"], 0)
        for name, arg in calls:
            s.call(sym[name], arg)
        s.dump(sym["ext215t_log"], 64).dump(sym["ext215t_n"], 4).dump(sym["ext215_on"], 4)
        out = Machine(img, {}, seg).run(s)
        log, n = out[-3], out[-2]                                  # relevé de 4 octets : rendu en mot
        return out[:-3], list(struct.unpack(f"<{n}I", log[:4 * n])), out[-1]

    def test_creation(self):
        """0xE0 : Sinow Zoa aux variantes 19 à 22, l'Epsilon ailleurs (Tour : 17)."""
        rec = 0x8C700000
        for v, want in ((17, 0x184C), (18, 0x184C), (19, 0x213), (22, 0x213), (23, 0x184C), (0, 0x184C), (28, 0x213), (29, 0x213)):
            r, log, _on = self.run_at(v, [("ext215_e0_create", rec)])
            self.assertEqual((r[0] - rec, log), (want, [want]), v)

    def test_fonds_marins(self):
        """Fonds marins : module chargé, init de la 230 (puis 199), modèles ; à la sortie : modèles, libération de la 230, module.
        Deldepth en haut (19, 20, 28) et sur la carte _02 du bas (29)."""
        for v, want in ((19, [1, 3, 5, 7, 8, 6, 4, 2]), (28, [1, 3, 5, 7, 8, 6, 4, 2]), (20, [1, 3, 5, 7, 8, 6, 4, 2]), (21, [1, 3, 5, 6, 4, 2]), (29, [1, 3, 5, 7, 8, 6, 4, 2]),
                        (22, [1, 3, 5, 6, 4, 2])):
            (_a, _b), log, on = self.run_at(v, [("ext215_area_init", 0), ("ext215_area_release", 0)])
            self.assertEqual((log, on), (want, 0), v)

    def test_ailleurs(self):
        """Ailleurs (Tour, jungle) : seulement la 230 (qui passe à la 199, puis à la 193) ; ni module, ni modèles."""
        for v in (17, 8, 0):
            _r, log, on = self.run_at(v, [("ext215_area_init", 0), ("ext215_area_release", 0)])
            self.assertEqual((log, on), ([3, 4], 0), v)


@unittest.skipUnless((GC / "gsl_seabed01.gsl").exists(), "disque GC absent")
class Donnees(unittest.TestCase):
    def test_sons_gc(self):
        """Les onze sons sont du jeu GC des Fonds marins."""
        import sys
        sys.path.insert(0, str(REPO / "tools"))
        from convert import musyx
        gt = musyx.GameTables((GC / "PsoV3.dol").read_bytes())
        sset = gt.area_set[z().SE_AREA]
        self.assertEqual(gt.area_set[z().SE_AREA + 1], sset)
        for _n, _b, ids in z().se_lots():
            for g in ids:
                self.assertIsNotNone(gt.sfx_id(g, sset), hex(g))


if __name__ == "__main__":
    unittest.main()
