"""Phase 175, Temple : porte à quatre lampes, zone (ressources, sons, combat), archive, placements, quête."""
import functools
import struct
import unittest

from common import BASE, REPO, exe, needs, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

GC = REPO / "disc" / "extract" / "files"
MALLOC, MFREE, LOAD, RELEASE, ALLOC = 0x8C011ECC, 0x8C011EC0, 0x8C03D954, 0x8C03DF84, 0x8C122AC8
PVM, UNPVM, FILE, RELOAD, COPY = 0x8C1188F0, 0x8C38A474, 0x8C1050C8, 0x8C179A10, 0x8C3958E4
SWITCH, NEAR, RANGE, OPEN_SE, SOUND, SET, CLEAR = 0x8C03D3C4, 0x8C0EEE44, 0x8C0EEEC8, 0x8C0EF594, 0x8C05FF54, 0x8C0545C8, 0x8C0545E8
CTOR, SPHERES, UPDATE, REGISTER, VIEW = 0x8C0EEF58, 0x8C0523F4, 0x8C053FCC, 0x8C054290, 0x8C01D3B0
TEXTURE, WARP = 0x8C38F718, 0x8C034054
# fonctions non alignées sur 4 : le talon prend la place d'une autre fonction
DRAWS = {0x8C3B7642: 0x8C100798, 0x8C3B7656: 0x8C100F14, 0x8C3BAD2A: 0x8C1012A4}
MODEL_DRAW, OBJECT_DRAW, MOTION_DRAW = DRAWS.values()
QUIET = (0x8C397DA8, 0x8C397C50, 0x8C38F980, 0x8C38AED0, 0x8C39EBD4, 0x8C39EC04)
BANK, OPEN, CLOSE, SHARED, UNSHARED = 0x8C05FBD8, 0x8C1A863C, 0x8C1A8708, 0x8C122EC8, 0x8C122F18
ZONE = (BANK, OPEN, CLOSE, SHARED, UNSHARED, 0x8C122F68, 0x8C013FC8, 0x8C100894, 0x8C100998)
OBJECT_LIST, PARAMS, DIFFICULTY = 0x8C2F8C00, 0x8C4EC440, 0x8C4EC454
EXTRA = [(0x8C1A03E4, 0x8C1A0428), (0x8C14D180, 0x8C14D1E8), (0x8C081CFC, 0x8C081D90), (0x8C129E74, 0x8C129F30),
         (0x8C1E7C88, 0x8C1E7DD8), (0x8C1083A0, 0x8C1083EC), (0x8C059EB8, 0x8C059EF8), (0x8C0387FC, 0x8C0389FC),
         (0x8C04CE34, 0x8C04CFF8), (0x8C0548A8, 0x8C054910), (0x8C05028C, 0x8C0503DC), (0x8C057E38, 0x8C057FA0),
         (0x8C05CC54, 0x8C05CD14), (0x8C0E660C, 0x8C0E6860), (0x8C0D1594, 0x8C0D1984), (0x8C0871E0, 0x8C087448)]
P, MODEL, ENTRY, MOTION, NODES, REC, GREEN, BP = (USER + k * 0x1000 for k in range(8))
OWN_TEX = 0x1234
FLOOR_MAPS, MAPS_ACTIVE = 0x8C4F2450, 0x8C527F44          # quest_floor_maps


def pairs():
    """Ressources d'objets de la zone 0x11, sans les paires vides (rts) de l'image."""
    rom, k, out = exe(), OBJECT_LIST - BASE, []
    while struct.unpack_from("<I", rom, k)[0]:
        a, b = struct.unpack_from("<2I", rom, k)
        if b"\x0b\x00" not in (rom[a - BASE:a - BASE + 2], rom[b - BASE:b - BASE + 2]):
            out.append((a, b))
        k += 8
    return out


@functools.lru_cache(None)
def built():
    e = extension("zone175")
    code = e["payload"]
    for a, b in DRAWS.items():
        code = code.replace(struct.pack("<I", a), struct.pack("<I", b))
    return bytes(e["exe"]), {e["base"]: code + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(on=0, near=1, view=1):
    stubs = {a: (0, False) for a in (MFREE, LOAD, RELEASE, UNPVM, FILE, RELOAD, COPY, OPEN_SE, SOUND, SET, CLEAR, CTOR, SPHERES,
                                     UPDATE, REGISTER, TEXTURE, *DRAWS.values(), *QUIET, *ZONE)}
    for a, b in pairs() + EXTRA:
        stubs.update({a: (0, False), b: (0, False)})
    stubs.update({SWITCH: (on, False), NEAR: (near, False), RANGE: (1, False), VIEW: (view, False), ALLOC: (P, False),
                  MALLOC: (MODEL, False), PVM: (GREEN, False), WARP: (P, False)})
    img, seg, _ = built()
    return Machine(img, stubs, seg)


def names(m, raw):
    return [(m.stubs[e[0]][0],) + e[1:5] for e in log_entries(raw)]


def record(params, kind=0x1AB, pos=(0, 0, 0)):
    r = bytearray(0x44)
    struct.pack_into("<H", r, 0, kind)
    struct.pack_into("<3f3i3f3i", r, 0x10, *pos, 0, 0, 0, 1, 1, 1, *params)
    return bytes(r)


def node(k):
    return NODES + 0x40 * k


def scene(params=(100, 2, -1)):
    """Modèle de la porte : 0 -> 1 -> (2, 3, 4, 5), et 6, 7, 8, 9 à la suite de 1 ; le modèle du nœud k vaut 0x100 + k."""
    sym, s = built()[2], Script()
    s.w32(MODEL + 0x42C, ENTRY).w32(MODEL + 0x430, ENTRY + 0x100).w32(ENTRY + 8, node(0)).w32(ENTRY + 12, OWN_TEX)
    s.w32(ENTRY + 0x104, MOTION).w32(MOTION + 4, 21)
    for k in range(10):
        s.w32(node(k) + 4, 0x100 + k).w32(node(k) + 0x2C, {0: node(1), 1: node(2)}.get(k, 0))
        s.w32(node(k) + 0x30, 0 if k in (0, 5, 9) else node(6) if k == 1 else node(k + 1))
    s.w32(sym["ext175_test_variant"], 9).call(sym["ext175_area_init"], keep=False)
    s.fill(P, 0, 0x200).data(REC, record(params))
    return s.call(sym["ext175_door_create"], REC + 4).clear_log()


@needs_qemu
@needs_build
class Noms(unittest.TestCase):
    def test_noms(self):
        """Nom de la zone d'un étage (téléporteur) ou de la zone courante (carte) ; ailleurs, la fonction du jeu."""
        img, seg, sym = built()
        for area, floor, zone, variant, want in ((0x0A, 0, 0x12, 9, "Temple Alpha"), (0x11, 0, 0x12, 12, "Temple Beta"),
                                                 (0x12, 5, 0x12, 7, "Barba Ray"), (0x12, 0x11, 0x12, 0, "Mountain"),
                                                 (0x12, 5, 0x12, 16, "Spaceship Beta"), (0x12, 5, 0x12, 17, "Tower"),
                                                 (0x12, 5, 0x12, 18, "Olga Flow"), (0x12, 5, 0x12, 19, "Seabed Upper"),
                                                 (0x12, 5, 0x12, 21, "Seabed Lower"), (0x12, 5, 0x12, 23, "Temple Alpha"),
                                                 (0x12, 5, 0x12, 26, "Spaceship Beta"), (0x12, 5, 0x12, 27, "Seaside at Night"),
                                                 (0x12, 5, 0x12, 28, "Seabed Upper"),
                                                 (0x12, 5, 0x12, 29, "Seabed Lower"),
                                                 (0x12, 5, 0x12, 30, None),                             # 199, 233, 249, 339, 381
                                                 (3, 3, 3, 0, None), (0, 0, 0, 0, None)):
            m = Machine(img, {0x8C04C9D4: (0x5A5A, False)}, seg)
            f = floor if area == 0x12 else area
            s = Script().w32(MAPS_ACTIVE, 1).w32(0x8C45C904, floor).w32(FLOOR_MAPS + 12 * f, zone).w32(FLOOR_MAPS + 12 * f + 4, variant)
            got = m.run(s.call(sym["ext175_area_name"], area))[0]
            if want is None:
                self.assertEqual(got, 0x5A5A)
            else:
                base, data = next((b, d) for b, d in seg.items() if b <= got < b + len(d))
                self.assertEqual(data[got - base:].split(b"\0")[0].decode(), want)


@needs_qemu
@needs_build
class Porte(unittest.TestCase):
    def lock(self, params, on, flags=0):
        m, sym = machine(on), built()[2]
        s = scene(params).w32(P + 0x108, flags).call(sym["ext175_door_update_lock"], P, keep=False)
        made, now, raw = m.run(s.dump(P + 0x108, 4).dump(LOG, 1024))
        self.assertEqual(made, P)
        return now & 1, [e[1] for e in names(m, raw) if e[0] == SWITCH]

    def test_verrous(self):
        """Les placements du GC : 100 à 107, une ou deux lampes, param6 -1 (reste ouverte) ou 0 (suit les interrupteurs)."""
        self.assertEqual(self.lock((100, 2, -1), 1), (1, [100, 101]))
        self.assertEqual(self.lock((103, 1, 0), 1), (1, [103]))
        self.assertEqual(self.lock((100, 2, -1), 0)[0], 0)
        self.assertEqual(self.lock((103, 1, 0), 0, flags=1)[0], 0)
        self.assertEqual(self.lock((103, 2, -1), 0, flags=1), (1, []))
        self.assertEqual(self.lock((-1, 0, 0), 0)[0], 1)
        self.assertEqual(self.lock((0x200, 0, 0), 1, flags=1)[0], 0)

    def test_approche(self):
        sym = built()[2]
        for fn, state, flags, near, want in (("closed", 0, 1, 1, 1), ("closed", 0, 1, 0, 0), ("closed", 0, 0, 1, 0),
                                             ("open", 2, 1, 1, 2), ("open", 2, 1, 0, 3), ("open", 2, 0, 1, 3)):
            m = machine(0, near)
            s = scene().w32(P + 0xE4, state).w32(P + 0x108, flags).call(sym["ext175_door_update_" + fn], P, keep=False)
            _p, got, raw = m.run(s.dump(P + 0xE4, 4).dump(LOG, 1024))
            log = names(m, raw)
            self.assertEqual(got, want, (fn, state, flags, near))
            self.assertEqual([e[1] for e in log if e[0] == SOUND], [0x4001B] if want != state else [])
            self.assertEqual([e[0] for e in log if e[0] in (SET, CLEAR)], [SET if want == 1 else CLEAR] if want != state else [])

    def drawn(self, params, on, state=0, flags=0, view=1):
        m, sym = machine(on, 1, view), built()[2]
        s = scene(params).w32(P + 0xE4, state).w32(P + 0x108, flags)
        out, tex = [], None
        for e in names(m, m.run(s.call(sym["ext175_door_render"], P, keep=False).dump(LOG, 2048))[1]):
            if e[0] == TEXTURE:
                tex = e[1]
            elif e[0] in DRAWS.values():
                out.append((e[0], e[1], tex))
        return out

    def test_lampes(self):
        """Fermée : les battants, puis chaque lampe recto et verso ; éteinte tant que son interrupteur n'est pas posé."""
        for n in (1, 2):
            for on in (0, 1):
                lit = [on or k >= n for k in range(4) for _ in range(2)]
                self.assertEqual(self.drawn((100, n, -1), on), [(MODEL_DRAW, 0x100, OWN_TEX), (MODEL_DRAW, 0x101, OWN_TEX)]
                                 + [(MODEL_DRAW, 0x102 + k, GREEN if v else OWN_TEX) for k, v in enumerate(lit)])

    def test_animation(self):
        self.assertEqual(self.drawn((100, 2, -1), 1, state=1, flags=1), [(MOTION_DRAW, node(0), GREEN)])
        self.assertEqual(self.drawn((-1, 0, 0), 0), [(OBJECT_DRAW, node(0), GREEN)])
        self.assertEqual(self.drawn((100, 2, -1), 1, view=0), [])
        frames, speed = machine().run(scene().dump(P + 0xEC, 4).dump(P + 0xF0, 4))[1:]
        self.assertEqual([struct.unpack("<f", struct.pack("<I", v))[0] for v in (frames, speed)], [20.0, 0.5])

    def test_table_virtuelle(self):
        """Nos fonctions aux places de TODoorBase : rendu, verrou (+0x48), fermée (+0x4C), ouverte (+0x54)."""
        sym = built()[2]
        for slot, fn in ((2, "render"), (16, "update_lock"), (17, "update_closed"), (19, "update_open")):
            vt, = machine().run(scene().dump(P + 0x18, 4))[1:]
            self.assertEqual(machine().run(scene().dump(vt + 8 + 4 * slot, 4))[1], sym["ext175_door_" + fn], fn)

    def test_sans_modele(self):
        """Modèle illisible : pas de porte, rien à libérer ensuite."""
        sym, m = built()[2], machine()
        s = Script().w32(MODEL + 0x42C, 0).call(sym["ext175_area_init"], keep=False).clear_log().data(REC, record((100, 2, 0)))
        s.call(sym["ext175_door_create"], REC + 4).call(sym["ext175_area_release"], keep=False)
        made, raw = m.run(s.dump(LOG, 2048))
        self.assertEqual((made, [e for e in names(m, raw) if e[0] in (RELEASE, UNPVM)]), (0, []))

    def test_teleporteur_du_boss(self):
        sym = built()[2]
        s = Script().fill(P, 0, 0x100).w32(P + 0x88, 5).w32(P + 0xF0, 11).call(sym["ext175_warpboss_create"], REC)
        self.assertEqual(machine().run(s.dump(P + 0xF0, 4)), [P, 5])


@needs_qemu
@needs_build
class Zone(unittest.TestCase):
    def test_ressources(self):
        """Chaque chargeur a sa libération ; l'archive est fermée ; les fiches de l'épisode I reviennent à la sortie."""
        sym, m = built()[2], machine()
        for v in (9, 10, 11, 12):
            s = Script().w32(MODEL + 0x42C, 0).w32(sym["ext175_test_variant"], v).call(sym["ext175_area_init"], keep=False)
            s.w32(sym["ext175_test_variant"], 0).call(sym["ext175_area_release"], keep=False)
            raw, other = m.run(s.dump(LOG, 0x4000).dump(sym["ext175_test_calls"], 8))
            calls = [e[0] for e in names(m, raw)]
            self.assertEqual(struct.unpack("<2l", other), (0, 0))
            for a, b in pairs() + EXTRA + [(OPEN, CLOSE), (SHARED, UNSHARED), (FILE, RELOAD)]:
                self.assertEqual((calls.count(a), calls.count(b)), (1, 1), (hex(a), hex(b)))
                self.assertLess(calls.index(a), calls.index(b))
            self.assertLess(calls.index(FILE), calls.index(0x8C0387FC))      # les fiches avant les ennemis

    def test_autres_cartes(self):
        """Autre variante : la phase 174 fait tout ; la libération suit la carte chargée."""
        sym, m = built()[2], machine()
        for v in (0, 5, 8, 13):
            s = Script().w32(sym["ext175_test_variant"], v).call(sym["ext175_area_init"], keep=False)
            s.w32(sym["ext175_test_variant"], 9).call(sym["ext175_area_release"], keep=False)
            raw, other = m.run(s.dump(LOG, 1024).dump(sym["ext175_test_calls"], 8))
            self.assertEqual((names(m, raw), struct.unpack("<2l", other)), ([], (1, 1)))

    def test_numeros_de_sons(self):
        """Changés à l'entrée, remis à la sortie ; un mot dont la valeur n'est pas celle attendue n'est pas touché."""
        sym, at = built()[2], (0x8C0506DC, 0x8C050C04, 0x8C0E6E38, 0x8C050FF0)
        s = Script().w32(MODEL + 0x42C, 0).call(sym["ext175_area_init"], keep=False)
        for a in at:
            s.dump(a, 4)
        s.call(sym["ext175_area_release"], keep=False)
        for a in at:
            s.dump(a, 4)
        self.assertEqual(machine().run(s), [0x3004C, 0x30044, 0x30055, 0x30012, 0x30033, 0x3000B, 0x30037, 0x30012])

    def test_fiches(self):
        """Fichier illisible (premier mot inchangé) : rien n'est copié. La copie elle-même est contrôlée dans Flycast (doc 291)."""
        sym = built()[2]
        m = machine()
        s = Script().w32(MODEL + 0x42C, 0).w32(PARAMS, BP).w32(DIFFICULTY, 2).call(sym["ext175_area_init"], keep=False)
        self.assertEqual([e for e in names(m, m.run(s.dump(LOG, 0x4000))[0]) if e[0] == COPY], [])


class Fichiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone175")

    def test_sons(self):
        """Les littéraux sont bien ceux du code DC ; 31 numéros à la suite, dans la banque 3."""
        rows = self.z.se_table(exe())
        self.assertEqual(len(rows), len({a for a, _o, _n in rows}))
        self.assertEqual(sorted({n for _a, _o, n in rows}), list(range(0x30044, 0x30044 + 31)))
        rom = exe()
        old = {o: [a for a, p, _n in rows if p == o] for _a, o, _n in rows}
        for lo, hi in ((0x8C0506A0, 0x8C051C00), (0x8C05D900, 0x8C05E700), (0x8C0E6E00, 0x8C0E7000), (0x8C0D2900, 0x8C0D4000)):
            found = {a for a in range(lo, hi, 4) if 0x30000 <= struct.unpack_from("<I", rom, a - BASE)[0] < 0x30080}
            self.assertEqual(found, {a for v in old.values() for a in v if lo <= a < hi}, hex(lo))

    def test_teleporteurs(self):
        """Alpha 1 -> Beta 1 -> boss ; Alpha 2 -> Beta 2 -> boss ; l'interrupteur du boss est gardé."""
        z = self.z
        for k in range(2):
            a, b = z.ALPHA[k][0], z.BETA[k][0]
            o = record((0, 0, 0), 2) + record((2, 0, 1), 2, (5, 0, 6)) + record((0, 0, 0), 0x229)
            out = z.convert(o, a)
            self.assertEqual([struct.unpack_from("<i", x, 0x34)[0] for x in out], [0, b])
            self.assertEqual(z.end_warp(out, a), (0, (5.0, 0.0, 6.0)))
            out = z.convert(record((1, 0, 0), 2) + record((0, 47, 0), 0x19, (7, 0, 8)), b)
            self.assertEqual([struct.unpack_from("<2i", x, 0x34) for x in out], [(a, 0), (5, 47)])
            self.assertEqual(z.end_warp(out, b), (0, (7.0, 0.0, 8.0)))
        with self.assertRaises(SystemExit):
            z.convert(record((0, 0, 0), 0x202), z.ALPHA[0][0])
        self.assertNotIn(z.DOOR, z.zone152.OBJECTS)

    def test_sens_des_etages(self):
        """Arriver à un étage plus haut donne le départ d'aller ; l'arène, plus basse, a les deux genres de départs."""
        z = self.z
        for a, b in zip(z.ALPHA, z.BETA):
            self.assertTrue(0 < a[0] < b[0] <= 0x11)
            self.assertLess(z.BOSS_FLOOR, b[0])
        objs = [record((0, k, 0), 0, (k, 0, 0)) for k in range(4)] + [record((0, 0, 0), 8)]
        back = z.back_starts(objs)
        self.assertEqual([struct.unpack_from("<2i", x, 0x34) for x in back], [(1, k) for k in range(4)])
        self.assertEqual([x[:0x34] for x in back], [x[:0x34] for x in objs[:4]])
        with self.assertRaises(SystemExit):
            z.back_starts(objs[:3])

    def test_fabriques(self):
        """Chaque fabrique et ses rangs réservés viennent d'une table de création du DC."""
        rom = exe()
        known = {struct.unpack_from("<2I", rom, k) + struct.unpack_from("<I", rom, k + 12) for k in range(0x2F0000 - 0x10000, 0x2FB000 - 0x10000, 4)}
        objs = [(t, f, 0) for t, f in self.z.OBJ_CREATE if isinstance(f, int)]
        for row in self.z.CREATE + objs:
            self.assertIn(row, known, hex(row[0]))

    @needs(GC / "gsl_set_object.gsl", GC / "gsl_set_enemy.gsl")
    def test_placements(self):
        from convert import gsl
        S = {}
        for n in ("object", "enemy"):
            S.update({e.name: e.payload() for e in gsl.read((GC / f"gsl_set_{n}.gsl").read_bytes())})
        for floor, _v, _m, name in self.z.ALPHA + self.z.BETA:
            objs = self.z.convert(S[name + "o.dat"], floor)
            self.z.end_warp(objs, floor)
            e = S[name + "e.dat"]
            self.assertFalse({struct.unpack_from("<H", e, i)[0] for i in range(0, len(e) - 0x47, 0x48)} - set(self.z.TYPES))
            doors = [struct.unpack_from("<3i", x, 0x34) for x in objs if struct.unpack_from("<H", x)[0] == self.z.DOOR]
            self.assertTrue(2 <= len(doors) <= 3 and all(100 <= a <= 107 and 1 <= n <= 2 and c in (-1, 0) for a, n, c in doors))


if __name__ == "__main__":
    unittest.main()
