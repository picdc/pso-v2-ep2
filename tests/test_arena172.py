"""Phase 172, décor de l'arène du Gal Gryphon : création, herbe et dalles soufflées, chute d'un pilier, libération."""
import functools
import pathlib
import struct
import tempfile
import unittest

from common import BASE, REPO, needs, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

GC = REPO / "disc" / "extract" / "files"
MALLOC, LOAD, FREE, ALLOC, CTOR, DTOR = 0x8C011ECC, 0x8C03D954, 0x8C03DF84, 0x8C122AC8, 0x8C0330E4, 0x8C03311C
CLEARED, CHAIN, RAND, SOUND, PART, PART_POS = 0x8C09EB18, 0x8C1696A4, 0x8C12BD28, 0x8C05FF54, 0x8C0A74D4, 0x8C0A796C
WIND, FALL, NO_CHILD, HIDDEN = 0x30054, 0x30055, 0x10, 8
MODEL, ENTRY, MOTIONS, MOTION, NODES, GRASS, PIECES, HIT, DESC, OBJ = (USER + k * 0x1000 for k in range(10))
PLACES, TUFTS, STONES, TOP = (NODES + k * 0x400 for k in range(4))
FRAMES = 101


@functools.lru_cache(None)
def built():
    e = extension("arena172")
    return e["exe"], {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(cleared=0):
    """Tous les objets sortent de la même adresse : le dernier créé est le pilier de la démo."""
    stubs = {a: (0, False) for a in (LOAD, FREE, CTOR, DTOR, CHAIN, SOUND, PART, PART_POS)}
    stubs.update({MALLOC: (MODEL, False), ALLOC: (OBJ, False), CLEARED: (cleared, False), RAND: (0, False)})
    img, seg, _ = built()
    return Machine(img, stubs, seg)


def tree(at, places, flags=0x1E):
    """Racine et enfants vides, aux places (x, z)."""
    out = struct.pack("<II3f3i3f2I", 0xF, 0, *[0.0] * 3, 0, 0, 0, 1, 1, 1, at + 0x34 if places else 0, 0)
    for i, (x, z) in enumerate(places):
        out += struct.pack("<II3f3i3f2I", flags, 0, x, 0.0, z, 0, 0, 0, 1, 1, 1, 0,
                           at + 0x34 * (i + 2) if i + 1 < len(places) else 0)
    return out


def names(m, raw):
    return [(m.stubs[e[0]][0],) + e[1:5] for e in log_entries(raw)]


@needs_qemu
@needs_build
class Decor(unittest.TestCase):
    def start(self, variant=6):
        sym, s = built()[2], Script()
        s.data(PLACES, tree(PLACES, [(1000.0, 0.0)]))
        s.data(TUFTS, tree(TUFTS, [(0.0, 0.0), (24.0, 0.0), (26.0, 0.0)]))
        s.data(STONES, tree(STONES, [(59.0, 0.0), (61.0, 0.0)], 0x16))
        s.data(TOP, tree(TOP, [(0.0, 0.0)] * 14))
        for k, o in enumerate((TOP, TOP, PLACES, TOP, TOP, STONES, GRASS, TUFTS)):
            s.w32(ENTRY + 16 * k + 8, o)
        for k in range(4):
            s.w32(MOTIONS + 8 * k + 4, MOTION)
        s.w32(MOTION + 4, FRAMES).w32(GRASS + 4, GRASS + 0x100)
        # TBinModel_load_bml est un talon : le modèle est rempli ensuite, comme si la lecture l'avait fait
        s.w32(sym["ext172_test_variant"], variant)
        return s

    def booted(self, cleared=0):
        """Le talon de chargement laisse entry à 0 : l'initialisation s'arrête ; on la reprend avec un modèle prêt."""
        sym, s = built()[2], self.start()
        s.call(sym["ext172_area_init"], keep=False)
        s.w32(MODEL + 0x42C, ENTRY).w32(MODEL + 0x430, MOTIONS)
        return sym, s.call(sym["ext172_scene_ready"], keep=False).clear_log()

    def test_ailleurs(self):
        """Autre carte de la zone : rien n'est chargé ni branché."""
        sym = built()[2]
        for variant, want in ((5, 0), (6, 1)):
            m = machine()
            s = self.start(variant).clear_log().call(sym["ext172_area_init"], keep=False)
            arena, raw = m.run(s.dump(sym["ext168_arena"], 12).dump(LOG, 1024))
            self.assertEqual(arena, bytes(12))
            self.assertEqual(len([e for e in names(m, raw) if e[0] == LOAD]), want)

    def test_fichier_absent(self):
        """Lecture ratée : pas d'objet, l'arène reste celle de la phase 168."""
        m, sym = machine(), built()[2]
        raw, = m.run(self.start().clear_log().call(sym["ext172_area_init"], keep=False).dump(LOG, 1024))
        self.assertEqual([e for e in names(m, raw) if e[0] == ALLOC], [])

    def test_boss_vaincu(self):
        for cleared in (0, 1):
            sym, s = self.booted()
            s.call(sym["ext172_ctrl_run_task"], OBJ, keep=False).dump(sym["ext168_arena"], 12)
            arena, = machine(cleared).run(s)
            self.assertEqual([v != 0 for v in struct.unpack("<3I", arena)], [not cleared] * 3)

    def test_souffle(self):
        """GC : herbe à moins de rayon + 15, dalles à moins de rayon + 50 ; chaque nœud une seule fois."""
        sym, s = self.booted()
        s.call(sym["ext172_ctrl_run_task"], OBJ, keep=False)
        s.data(HIT, struct.pack("<3f", 0, 0, 0)).data(DESC, struct.pack("<l3fL", 0, 1.0, 10.0, 0.0, 1))
        s.dump(TUFTS, 0x34 * 4).dump(STONES, 0x34 * 3).clear_log()
        for _ in range(2):
            s.call(sym["ext172_push"], HIT, DESC, keep=False)
        s.dump(TUFTS, 0x34 * 4).dump(STONES, 0x34 * 3).dump(LOG, 2048)
        m = machine()
        t0, s0, t1, s1, raw = m.run(s)
        gone = lambda b, f: [bool(struct.unpack_from("<I", b, 0x34 * (i + 1))[0] & f) for i in range(len(b) // 0x34 - 1)]   # noqa: E731
        self.assertEqual((gone(t0, NO_CHILD), gone(s0, HIDDEN)), ([False] * 3, [False] * 2))
        self.assertEqual((gone(t1, NO_CHILD), gone(s1, HIDDEN)), ([True, True, False], [True, False]))
        self.assertTrue(all(gone(t0, HIDDEN)))          # sans modèle : reste caché, sinon le dessin plante
        self.assertEqual(len([e for e in names(m, raw) if e[0] == PART]), 1)            # une poussière, pour la dalle
        self.assertEqual([struct.unpack_from("<I", t0, 0x34 * (i + 1) + 0x2C)[0] for i in range(3)], [GRASS] * 3)

    def fall(self, n):
        sym, s = self.booted()
        s.call(sym["ext172_ctrl_run_task"], OBJ, keep=False).clear_log()
        for _ in range(2):
            s.call(sym["ext172_demo_fall"], keep=False)
        for _ in range(n):
            s.call(sym["ext172_pillar_run_task"], OBJ, keep=False)
        m = machine()
        obj, raw = m.run(s.dump(OBJ + 0x20, 8).dump(LOG, 0x8000))
        state, frame = struct.unpack("<lf", obj)
        return state, frame, names(m, raw)

    def test_chute(self):
        """Pilier de la démo : une demi-image par trame, un seul son, 28 fumées, puis le socle seul."""
        state, frame, log = self.fall(10)
        self.assertEqual((state, frame), (1, 5.0))
        self.assertEqual([e[1] for e in log if e[0] == SOUND], [FALL])
        self.assertEqual(len([e for e in log if e[0] == PART]), 28)
        self.assertEqual(self.fall(199)[:2], (1, 99.5))
        self.assertEqual(self.fall(200)[:2], (2, 100.0))
        self.assertEqual(self.fall(231)[0], 2)
        self.assertEqual(self.fall(232)[0], 3)

    def test_vent(self):
        """Toutes les 90 à 150 trames ; avec un hasard nul, 90."""
        sym = built()[2]
        for n, want in ((91, 0), (92, 1), (183, 2)):
            _sym, s = self.booted()
            for _ in range(n):
                s.call(sym["ext172_ctrl_run_task"], OBJ, keep=False)
            m = machine(1)
            raw, = m.run(s.dump(LOG, 0x8000))
            self.assertEqual([e[1] for e in names(m, raw) if e[0] == SOUND], [WIND] * want, n)

    def test_liberation(self):
        sym, s = self.booted()
        s.call(sym["ext172_ctrl_run_task"], OBJ, keep=False).clear_log().call(sym["ext172_area_release"], keep=False)
        for _ in range(2):
            s.call(sym["ext172_push"], HIT, DESC, keep=False)                       # plus rien à souffler
        m = machine()
        arena, flags, raw = m.run(s.dump(sym["ext168_arena"], 12).dump(OBJ + 4, 4).dump(LOG, 1024))
        self.assertEqual((arena, flags & 1), (bytes(12), 1))
        self.assertEqual([e[1] for e in names(m, raw) if e[0] == FREE], [MODEL])


class Fichier(unittest.TestCase):
    @needs(GC / "bm_obj_boss5_common.bml", GC / "obj_boss5_common.GVM")
    def test_bml(self):
        z = tool("zone172")
        with tempfile.TemporaryDirectory() as d:
            data = z.models(GC, pathlib.Path(d), lambda s: None)[z.OUT]
        from convert import bml
        arc = bml.read(data, False)
        self.assertEqual(len(arc.entries), 12)
        self.assertEqual(arc.entries[0].payload()[:4], b"NJTL")
        self.assertEqual(struct.unpack_from("<H", arc.entries[0].texture(), 10)[0], 7)
        self.assertLessEqual(max(max(e.dsize, e.tex_dsize) for e in arc.entries), z.enemy168.TEX_BUFFER)


if __name__ == "__main__":
    unittest.main()
