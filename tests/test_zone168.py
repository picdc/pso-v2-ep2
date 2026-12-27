"""Phase 168, arène du Gal Gryphon : menu, script d'arrivée, placements, caméras, chargement et table de répertoire."""
import functools
import struct
import unittest
from unittest import mock

from common import BASE, REPO, exe, needs, tool, u32
from test_code_machine import LOG, USER, Machine, Script, log_entries, extension, needs_build, needs_qemu
import test_zone164

GC = REPO / "disc" / "extract" / "files"
SETS = [GC / ("map_boss05jm" + n) for n in ("o.dat", "e.dat", ".evt")]
CAMS = [GC / "Bo05OpCam.rel", GC / "Bo05EnCam.rel"]
DEMO = 0x8C47FBC8                                        # demo_camera_models


class Quete(unittest.TestCase):
    run_label = test_zone164.Parcours.run_label

    @classmethod
    def setUpClass(cls):
        cls.z = z = tool("zone168")
        z4, z7 = z.zone164, z.zone167
        cls.z144 = z.zone144
        cls.z144.OPS.update({**z4.OPS, **z.OPS})
        cls.rom = bytes(0x10000) + exe()
        with mock.patch.object(z7, "COAST", z7.COAST + z.BOSS), mock.patch.dict(z4.HANDLERS, {z.FLOOR: z.handler}), \
                mock.patch.object(z7, "AREAS", z7.AREAS + [("Gal Gryphon", 1)]), z7.Second(), \
                mock.patch.object(z4, "guide", z.zone166.guide):
            cls.code, cls.table = z4.script([(100 * k, -5, 7) for k in range(7)])
        cls.labels = {i: v for i, (v,) in enumerate(struct.iter_unpack("<I", cls.table)) if v != 0xFFFFFFFF}
        cls.choices = 3

    def floor(self, picks):
        out, _regs = self.run_label(110, picks)
        return next((v for n, v in out if n == "étage"), None)

    def test_menu(self):
        self.assertEqual(self.floor([2]), self.z.FLOOR)                             # une zone d'un seul parcours : pas de 2e liste
        self.assertIsNone(self.floor([3]))
        self.assertEqual(self.floor([1, 2]), self.z.zone167.COAST[2][0])

    def test_sortie_apres_la_mort(self):
        """Le script d'arrivée attend que la salle 1 soit nettoyée avant de poser la sortie ; il ne lance pas de musique."""
        names, sizes = {v[0]: (n, v[1]) for n, v in self.z144.OPS.items()}, {"B": 1, "W": 2, "L": 4}
        pc, out = self.labels[self.z.WAIT], []
        while not out or out[-1][0] != "ret":
            name, fmt = names[self.code[pc]]
            args, pc = [], pc + 1
            for f in fmt:
                args.append(int.from_bytes(self.code[pc:pc + sizes[f]], "little"))
                pc += sizes[f]
            out.append((name, args))
        r = self.z.R_CLEAR
        self.assertEqual(out[:2], [("leti", [r, self.z.FLOOR]), ("leti", [r + 1, 1])])
        self.assertEqual(out[2:5], [("sync", []), ("if_zone_clear", [r + 2, r]), ("jmpi_ne", [r + 2, 1, self.z.WAIT])])
        self.assertEqual(out[-2:], [("at_coords_call", [20]), ("ret", [])])
        self.assertNotIn("create_bgmctrl", [n for n, _a in out])

    def test_opcodes_du_jeu(self):
        fmts = self.z144.op_formats(self.rom)
        for name, (i, f, h) in self.z.OPS.items():
            self.assertEqual(fmts[i], (f, h), name)

    @needs(*SETS)
    def test_placements(self):
        z = self.z
        S = {p.name: p.read_bytes() for p in SETS}
        z154 = z.zone154
        with mock.patch.object(z.zone164, "ROUTES", z.BOSS), mock.patch.object(z, "ground", return_value=1.0), \
                mock.patch.dict(z154.TYPES, {0xC0: "x"}), mock.patch.dict(z154.VARIANTS, {(0xC0, 0): "x"}):
            objs, enes, evt, trigger = z.route(S, None, 0, lambda s: None)
        warp = [o for o in objs if struct.unpack_from("<H", o)[0] == 2]
        self.assertEqual(len(warp), 1)
        self.assertEqual(struct.unpack_from("<2H", warp[0], 0xA), (z.EXIT_GROUP, 1))    # créé par l'événement de fin
        self.assertEqual([struct.unpack_from("<H", e)[0] for e in enes], [0xC0])
        self.assertEqual((evt, trigger), (S["map_boss05jm.evt"], (0, 1, 60)))

    @needs(*CAMS)
    def test_cameras(self):
        from convert import njm
        for p, n, count in zip(CAMS, (500, 150), ([499, 498, 2, 2], [150, 114, 2, 2])):
            data, node = self.z.camera_njm(p.read_bytes(), n)
            self.assertEqual([len(v) for v in node.values()], count)
            size = struct.unpack_from("<I", data, 4)[0]
            m = njm.parse(data[8:8 + size], False)
            self.assertEqual((data[:4], m.nframes, m.mtype, m.inp), (b"NCAM", n, 0x1C1, 4))
            self.assertEqual({k: list(v) for k, v in m.nodes[0].items() if v}, {k: list(v) for k, v in node.items()})

    def test_repertoires(self):
        z = self.z.zone154
        files = [f"/PSO/F{k}" for k in range(709)] + ["/PSO/A/x", "/PSO/B/x", "/PSO/C/x"]
        self.assertEqual(z.dir_counts(files)["/PSO"], 714)
        self.assertEqual(z.DIR_MAX, 0x2C8)                                          # réglage d'origine, rendu
        self.assertFalse(z.check_dirs(files, lambda s: None))
        self.assertTrue(z.check_dirs(files[2:], lambda s: None))
        self.assertEqual(u32(0x8C030848), 0x2C8)                                    # system_init du jeu


@functools.lru_cache(None)
def built():
    e = extension("zone168")
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@needs_qemu
@needs_build
class Arene(unittest.TestCase):
    STUBS = {"snd_load_se_bank_file": 0x8C05FBD8, "area_load_shared_assets": 0x8C122EC8, "area_create_common_objects": 0x8C122F68,
             "area_release_shared_assets": 0x8C122F18, "versus2_release": 0x8C256A78, "snd_play_bgm": 0x8C100798,
             "snd_stop_bgm": 0x8C100894, "snd_stop_se_streams": 0x8C100998, "light": 0x8C013FC8, "warp": 0x8C0888CC,
             "warp_r": 0x8C08892C, "terminal": 0x8C086184, "terminal_r": 0x8C0861E0, "common": 0x8C1083A0, "common_r": 0x8C1083EC, "probe": 0x8C059EB8, "probe_r": 0x8C059EF8,
             "look": 0x8C0871E0, "look_r": 0x8C087448, "bml": 0x8C03D954}

    def machine(self):
        img, seg, sym = built()
        stubs = {a: (0, False) for a in self.STUBS.values()}
        stubs[0x8C011ECC] = (USER, False)                                           # syMalloc
        return Machine(img, stubs, seg), sym

    def test_chargement_et_liberation(self):
        for variant, after in ((6, 0), (0, 6), (5, 5)):
            m, sym = self.machine()
            s = Script().w32(sym["ext168_test_variant"], variant)
            for k in range(3):
                s.w32(sym["ext168_test_calls"] + 4 * k, 0)
            s.w32(DEMO + 4, 0).w32(DEMO + 8, 0)
            s.call(sym["ext168_area_init"], keep=False).dump(DEMO, 12)
            s.w32(sym["ext168_test_variant"], after)                                # la carte change avant la libération
            s.call(sym["ext168_area_release"], keep=False).dump(sym["ext168_test_calls"], 12)
            demo, calls = m.run(s)
            boss = variant == 6
            self.assertEqual(struct.unpack("<3I", demo)[1:], (USER, USER) if boss else (0, 0))
            self.assertEqual(struct.unpack("<3i", calls), (0, 1, 1) if boss else (1, 0, 0))

    def test_zone_de_boss(self):
        """is_boss_area : zones 0x0B à 0x0E comme dans le jeu, plus les variantes 6 à 8 et 18 (Olga Flow) de la zone 0x12 ; pas les autres."""
        img, seg, sym = built()
        for zone in range(0x13):
            for variant in range(26):
                m = Machine(img, {0x8C032B10: (zone, False)}, seg)
                got = m.run(Script().w32(sym["ext168_test_variant"], variant).call(0x8C032B3C))
                self.assertEqual(bool(got[0]), 0xB <= zone <= 0xE or (zone == 0x12 and variant in (6, 7, 8, 18)), (zone, variant))

    def test_zone_des_regles(self):
        """Phase 369 : zone 0x0B dans une arène de l'épisode 2, 0x10 ailleurs dans la zone 0x12 ; les autres zones telles quelles."""
        img, seg, sym = built()
        for zone in (0, 1, 10, 11, 14, 15, 16, 17):
            m = Machine(img, {0x8C032B10: (zone, False)}, seg)
            self.assertEqual(m.run(Script().w32(sym["ext168_test_variant"], 6).call(sym["ext168_area"]))[0], zone)
        m = Machine(img, {0x8C032B10: (0x12, False)}, seg)
        for variant in range(26):
            got = m.run(Script().w32(sym["ext168_test_variant"], variant).call(sym["ext168_area"]))[0]
            self.assertEqual(got, 0x0B if variant in (6, 7, 8, 18) else 0x10, variant)

    def test_sons_des_pieges(self):
        """Phase 369 : vraies fonctions 8C0FDD24 et 8C0FDE04. Sons 7 et 8 en épisode 2 (GC : 0x4BC07, 0x4B908), l'épisode 1 inchangé."""
        img, seg, sym = built()
        for zone, variant, want in ((1, 0, [0x40012, 0x40013]), (4, 0, [0x40011, 0x40012]), (0x12, 0, [0x40007, 0x40008]),
                                    (0x12, 10, [0x40007, 0x40008]), (0x12, 6, [])):
            m = Machine(img, {0x8C032B10: (zone, False), 0x8C05FF54: (0, False)}, seg)
            s = Script().w32(sym["ext168_test_variant"], variant)
            for fn in (0x8C0FDD24, 0x8C0FDE04):
                s.call(fn, USER, keep=False)
            log = m.run(s.dump(LOG, 0x400))[0]
            self.assertEqual([e[1] for e in log_entries(log) if e[0] == 1], want, (zone, variant))

    def test_drapeaux_et_table(self):
        img, seg, sym = built()
        base, data = next(iter(seg.items()))
        rows = [struct.unpack_from("<2I", data, sym["ext168_demo_entries"] - base + 8 * k) for k in range(3)]
        self.assertEqual([f for _d, f in rows], [0x0C, 0x0C, 0x48])                 # GC 80488F20
        w = lambda a: struct.unpack_from("<I", img, a - BASE)[0]
        self.assertEqual((w(0x8C030844), w(0x8C030848)), (0x8C43BA80, 712))          # table de répertoire du jeu (phase 191)


if __name__ == "__main__":
    unittest.main()
