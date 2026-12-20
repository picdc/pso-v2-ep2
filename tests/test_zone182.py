"""Phase 182, Vaisseau : porte à quatre lampes, zone (ressources, sons, musique), archive, placements, quête."""
import functools
import struct
import unittest

import test_zone175 as t
from common import BASE, exe, needs, tool
from test_code_machine import LOG, Machine, Script, extension, needs_build, needs_qemu

OBJECT_LIST, BGM = 0x8C2F8B48, 0x8C336860
EXTRA = [(0x8C141914, 0x8C141958), (0x8C14D180, 0x8C14D1E8), (0x8C1A03E4, 0x8C1A0428), (0x8C081CFC, 0x8C081D90),
         (0x8C129E74, 0x8C129F30), (0x8C1E7C88, 0x8C1E7DD8), (0x8C1083A0, 0x8C1083EC), (0x8C059EB8, 0x8C059EF8),
         (0x8C060B80, 0x8C060CCC), (0x8C0BCD04, 0x8C0BCF50), (0x8C0C8DDC, 0x8C0C8F28), (0x8C0CE0CC, 0x8C0CE41C),
         (0x8C108DEC, 0x8C108FA0), (0x8C11AE04, 0x8C11AE8C), (0x8C1A0E00, 0x8C1A0E44), (0x8C0871E0, 0x8C087448)]
SWITCHES = range(100, 111)


def pairs():
    """Ressources d'objets de la zone de duel 1, sans les paires vides (rts) de l'image."""
    rom, k, out = exe(), OBJECT_LIST - BASE, []
    while struct.unpack_from("<I", rom, k)[0]:
        a, b = struct.unpack_from("<2I", rom, k)
        if b"\x0b\x00" not in (rom[a - BASE:a - BASE + 2], rom[b - BASE:b - BASE + 2]):
            out.append((a, b))
        k += 8
    return out


@functools.lru_cache(None)
def built():
    e = extension("zone182")
    code = e["payload"]
    for a, b in t.DRAWS.items():
        code = code.replace(struct.pack("<I", a), struct.pack("<I", b))
    return bytes(e["exe"]), {e["base"]: code + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(on=0, near=1):
    stubs = {a: (0, False) for a in (t.MFREE, t.LOAD, t.RELEASE, t.UNPVM, t.FILE, t.RELOAD, t.COPY, t.OPEN_SE, t.SOUND, t.SET, t.CLEAR,
                                     t.CTOR, t.SPHERES, t.UPDATE, t.REGISTER, t.TEXTURE, *t.DRAWS.values(), *t.QUIET, *t.ZONE)}
    for a, b in pairs() + EXTRA + t.pairs() + t.EXTRA:
        stubs.update({a: (0, False), b: (0, False)})
    stubs.update({t.SWITCH: (on, False), t.NEAR: (near, False), t.RANGE: (1, False), t.VIEW: (1, False), t.ALLOC: (t.P, False),
                  t.MALLOC: (t.MODEL, False), t.PVM: (t.GREEN, False)})
    img, seg, _ = built()
    return Machine(img, stubs, seg)


def scene(params=(100, 2, -1), variant=13):
    """Modèle de la porte : 0 vide -> 1 (cadre), 2 ; 2 -> 3 ; 3 -> 4 à 11, les lampes. Le modèle du nœud k vaut 0x100 + k."""
    sym, s = built()[2], Script()
    s.w32(t.MODEL + 0x42C, t.ENTRY).w32(t.MODEL + 0x430, t.ENTRY + 0x100).w32(t.ENTRY + 8, t.node(0)).w32(t.ENTRY + 12, t.OWN_TEX)
    s.w32(t.ENTRY + 0x104, t.MOTION).w32(t.MOTION + 4, 21)
    for k in range(12):
        s.w32(t.node(k) + 4, 0x100 + k if k else 0).w32(t.node(k) + 0x2C, t.node(k + {0: 1, 2: 1, 3: 1}[k]) if k in (0, 2, 3) else 0)
        s.w32(t.node(k) + 0x30, t.node(k + 1) if k == 1 or 4 <= k < 11 else 0)
    s.w32(sym["ext175_test_variant"], variant).call(sym["ext182_area_init"], keep=False)
    s.fill(t.P, 0, 0x200).data(t.REC, t.record(params, 0x1C0))
    return s.call(sym["ext175_door_create"], t.REC + 4).clear_log()


@needs_qemu
@needs_build
class Porte(unittest.TestCase):
    def drawn(self, params, on, state=0, flags=0):
        m, sym = machine(on), built()[2]
        s = scene(params).w32(t.P + 0xE4, state).w32(t.P + 0x108, flags)
        out, tex = [], None
        for e in t.names(m, m.run(s.call(sym["ext175_door_render"], t.P, keep=False).dump(LOG, 2048))[1]):
            if e[0] == t.TEXTURE:
                tex = e[1]
            elif e[0] in t.DRAWS.values():
                out.append((e[0], e[1], tex))
        return out

    def test_lampes(self):
        """Fermée : cadre et deux pièces, puis quatre lampes recto et verso ; une lampe sans interrupteur est allumée."""
        for n in (1, 2, 4):
            for on in (0, 1):
                lit = [on or k >= n for k in range(4) for _ in range(2)]
                self.assertEqual(self.drawn((100, n, -1), on), [(t.MODEL_DRAW, 0x101 + k, t.OWN_TEX) for k in range(3)]
                                 + [(t.MODEL_DRAW, 0x104 + k, t.GREEN if v else t.OWN_TEX) for k, v in enumerate(lit)])

    def test_animation(self):
        self.assertEqual(self.drawn((100, 2, -1), 1, state=1, flags=1), [(t.MOTION_DRAW, t.node(0), t.GREEN)])
        self.assertEqual(self.drawn((-1, 0, 0), 0), [(t.OBJECT_DRAW, t.node(0), t.GREEN)])

    def test_approche(self):
        """Son du Vaisseau à l'ouverture, aucun à la fermeture."""
        sym = built()[2]
        for fn, state, flags, near, want, se in (("closed", 0, 1, 1, 1, [0x4001D]), ("closed", 0, 0, 1, 0, []), ("open", 2, 1, 0, 3, []),
                                                 ("open", 2, 1, 1, 2, [])):
            m = machine(0, near)
            s = scene().w32(t.P + 0xE4, state).w32(t.P + 0x108, flags).call(sym["ext175_door_update_" + fn], t.P, keep=False)
            _p, got, raw = m.run(s.dump(t.P + 0xE4, 4).dump(LOG, 1024))
            self.assertEqual((got, [e[1] for e in t.names(m, raw) if e[0] == t.SOUND]), (want, se), (fn, state, near))

    def test_temple_apres_vaisseau(self):
        """La porte du Temple revient quand on change de carte."""
        sym, m = built()[2], machine(0, 1)
        s = scene().call(sym["ext182_area_release"], keep=False).w32(sym["ext175_test_variant"], 9)
        s.w32(t.node(1) + 0x2C, t.node(2)).call(sym["ext182_area_init"], keep=False).data(t.REC, t.record((100, 2, -1)))
        s.call(sym["ext175_door_create"], t.REC + 4).w32(t.P + 0x108, 1).w32(t.P + 0xE4, 0).clear_log()
        raw = m.run(s.call(sym["ext175_door_update_closed"], t.P, keep=False).dump(LOG, 1024))[-1]
        self.assertEqual([e[1] for e in t.names(m, raw) if e[0] == t.SOUND], [0x4001B])


@needs_qemu
@needs_build
class Zone(unittest.TestCase):
    def test_ressources(self):
        """Chaque chargeur a sa libération ; l'archive est fermée ; les fiches de l'épisode I reviennent à la sortie."""
        sym, m = built()[2], machine()
        for v in (13, 14, 15, 16):
            s = Script().w32(t.MODEL + 0x42C, 0).w32(sym["ext175_test_variant"], v).call(sym["ext182_area_init"], keep=False)
            s.w32(sym["ext175_test_variant"], 0).call(sym["ext182_area_release"], keep=False)
            raw, other = m.run(s.dump(LOG, 0x4000).dump(sym["ext175_test_calls"], 8))
            calls = [e[0] for e in t.names(m, raw)]
            self.assertEqual(struct.unpack("<2l", other), (0, 0))
            for a, b in pairs() + EXTRA + [(t.OPEN, t.CLOSE), (t.SHARED, t.UNSHARED), (t.FILE, t.RELOAD)]:
                self.assertEqual((calls.count(a), calls.count(b)), (1, 1), (hex(a), hex(b)))
                self.assertLess(calls.index(a), calls.index(b))
            self.assertLess(calls.index(t.FILE), calls.index(0x8C060B80))    # les fiches avant les ennemis

    def test_autres_cartes(self):
        """Temple : la phase 175 le charge ; ailleurs, la phase 174. La libération suit la carte chargée."""
        sym, m = built()[2], machine()
        for v in (0, 5, 8):
            s = Script().w32(sym["ext175_test_variant"], v).call(sym["ext182_area_init"], keep=False)
            s.w32(sym["ext175_test_variant"], 13).call(sym["ext182_area_release"], keep=False)
            raw, other = m.run(s.dump(LOG, 1024).dump(sym["ext175_test_calls"], 8))
            self.assertEqual((t.names(m, raw), struct.unpack("<2l", other)), ([], (1, 1)))

    def test_sons_et_musique(self):
        """Numéros de sons et nom de la musique 7 : changés à l'entrée, remis à la sortie."""
        (img, seg, sym), at = built(), (0x8C061D98, 0x8C0CED70, 0x8C061DA4)
        s = Script().w32(t.MODEL + 0x42C, 0).w32(sym["ext175_test_variant"], 13)
        for fn in ("init", "release"):
            s.call(sym["ext182_area_" + fn], keep=False)
            for a in (*at, BGM):
                s.dump(a, 4)
        got = machine().run(s)
        self.assertEqual(got[:3] + got[4:7], [0x3004A, 0x30055, 0x30021, 0x30020, 0x30005, 0x30021])
        base, data = next(iter(seg.items()))
        self.assertEqual([data[a - base:a - base + 8] for a in (got[3], got[7])], [b"s_n.adx\0", b"r_n.adx\0"])


class Fichiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone182")
        cls.t = cls.z.zone175

    def test_sons(self):
        """Les littéraux sont ceux du code DC, tous ceux de ces classes ; les numéros se suivent dans la banque 3."""
        z, rom = self.z.ME, exe()
        rows = self.t.se_table(rom, z)
        ids = sorted({n for _a, _o, n in rows})
        self.assertEqual((len(rows), ids), (62, list(range(0x30044, 0x30044 + len(ids)))))
        words = {a for a, _o, _n in rows}
        for lo, hi in ((0x8C061000, 0x8C064B00), (0x8C0C8B00, 0x8C0CB400), (0x8C0CEC00, 0x8C0D0600), (0x8C11AE00, 0x8C11D900)):
            found = {a for a in range(lo, hi, 4) if 0x30000 <= struct.unpack_from("<I", rom, a - BASE)[0] < 0x30080}
            self.assertEqual(found - words, set(), hex(lo))
        self.assertTrue(z.SE_SLIM <= set(self.t.se_ids(z)))

    def test_teleporteurs(self):
        """Alpha k -> Beta k -> Gol Dragon ; l'interrupteur du boss est gardé ; les quêtes d'avant gardent leurs règles."""
        z, c = self.z.ME, self.t
        for k in range(2):
            a, b = z.ALPHA[k][0], z.BETA[k][0]
            self.assertTrue(z.BOSS_FLOOR < a < b <= 0x11)
            out = c.convert(t.record((0, 0, 0), 2) + t.record((4, 0, 1), 2, (5, 0, 6)) * 2 + t.record((0, 0, 0), 0x229), a, z)
            self.assertEqual([struct.unpack_from("<i", x, 0x34)[0] for x in out], [0, b, b])
            self.assertEqual(c.end_warp(out, a, z), (0, (5.0, 0.0, 6.0)))
            out = c.convert(t.record((3, 0, 0), 2) + t.record((0, 36, 0), 0x19, (7, 0, 8)), b, z)
            self.assertEqual([struct.unpack_from("<2i", x, 0x34) for x in out], [(a, 0), (4, 36)])
            self.assertEqual(c.end_warp(out, b, z), (0, (7.0, 0.0, 8.0)))
        with self.assertRaises(SystemExit):
            c.convert(t.record((0, 0, 0), c.DOOR), z.ALPHA[0][0], z)         # la porte du Temple n'est pas chargée ici

    def test_fabriques(self):
        """Chaque fabrique et ses rangs réservés viennent d'une table de création du DC."""
        rom = exe()
        known = {struct.unpack_from("<2I", rom, k) + struct.unpack_from("<I", rom, k + 12) for k in range(0x2E0000, 0x2EB000, 4)}
        for row in self.z.CREATE + [(a, f, 0) for a, f in self.z.OBJ_CREATE if isinstance(f, int)]:
            self.assertIn(row, known, hex(row[0]))

    @needs(t.GC / "gsl_set_object.gsl", t.GC / "gsl_set_enemy.gsl")
    def test_placements(self):
        from convert import gsl
        S, z = {}, self.z.ME
        for n in ("object", "enemy"):
            S.update({e.name: e.payload() for e in gsl.read((t.GC / f"gsl_set_{n}.gsl").read_bytes())})
        for floor, _v, _m, name in z.ALPHA + z.BETA:
            objs = self.t.convert(S[name + "o.dat"], floor, z)
            self.t.end_warp(objs, floor, z)
            e = S[name + "e.dat"]
            self.assertFalse({struct.unpack_from("<H", e, i)[0] for i in range(0, len(e) - 0x47, 0x48)} - set(z.TYPES))
            kind = lambda x: struct.unpack_from("<H", x)[0]              # noqa: E731
            doors = [struct.unpack_from("<3i", x, 0x34) for x in objs if kind(x) == z.DOOR]
            self.assertTrue(2 <= len(doors) <= 4 and all(a in SWITCHES and 1 <= n <= 4 and c in (-1, 0) for a, n, c in doors))
            self.assertTrue(all(struct.unpack_from("<i", x, 0x34)[0] < 64 for x in objs if kind(x) in (z.FOG, z.POISON)))

    @needs(t.GC / "gsl_set_enemy.gsl")
    def test_enfants(self):
        """Chaque ennemi réserve dans sa fiche les identifiants de ses enfants : deux plages ne se touchent jamais.

        Sans cela, le jeu lit la table du numéro d'étage : à l'étage 0x11, le Pan Arms et le Chaos Sorcerer de la salle 12
        partageaient les leurs."""
        from convert import gsl
        S = {e.name: e.payload() for e in gsl.read((t.GC / "gsl_set_enemy.gsl").read_bytes())}
        z, c = self.z.ME, self.z.zone154
        old = c.TYPES, c.CREATE
        c.TYPES, c.CREATE = {**c.TYPES, **z.TYPES, **self.t.TYPES}, c.CREATE + z.CREATE + self.t.CREATE
        try:
            kids = {0x65: 2, 0xA1: 2, 0x42: 30}
            for row in z.ALPHA + z.BETA + self.t.ALPHA + self.t.BETA:
                for x in c.convert_enemies(S[row[3] + "e.dat"])[0]:
                    kind, _f, _i, n = struct.unpack_from("<4H", x)
                    self.assertEqual(n, kids.get(kind, 0), (row[3], hex(kind)))
            self.assertEqual((c.children(0xD7, 4), c.children(0xDF, 11), c.children(0x80, 0)), (4, 11, 0))
        finally:
            c.TYPES, c.CREATE = old


if __name__ == "__main__":
    unittest.main()
