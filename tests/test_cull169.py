"""Phase 169 : le décor hors de l'écran n'est plus dessiné (cull169.cpp, tools/convert/cull.py)."""
import functools
import math
import random
import struct
import unittest

from common import BASE, REPO, exe, needs, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

STATIC, MOTION = 0x8C031A68, 0x8C031B80
SCREEN, ASPECT = 0x8C58C8C8, 0x8C58C8FC
SCROLL, FOG_OFF, FOG_ON, POINT = 0x8C0344F0, 0x8C39EBD4, 0x8C39EC04, 0x8C3CB1C0
DRAWS = [0x8C3B6376, 0x8C3B638A, 0x8C3B7656, 0x8C3B6B52, 0x8C3B947A, 0x8C3BAD2A, 0x8C3B9CD8]
SEC, ROWS, OBJ, MODEL = USER, USER + 0x100, USER + 0x2000, USER + 0x3000
SCENE = REPO / "disc" / "extract" / "files" / "Scene"


@functools.lru_cache(None)
def images():
    """Les fonctions de dessin ne sont pas alignées : leurs adresses sont remplacées par celles de vraies fonctions alignées."""
    from test_code_machine import functions
    free = [a for a, b in zip(sorted(functions()), sorted(functions())[1:]) if a % 4 == 0 and b - a >= 16
            and 0x8C0F0000 < a < 0x8C100000][:len(DRAWS) + 3]
    swap = dict(zip(DRAWS + [SCROLL, FOG_OFF, FOG_ON], free))
    e = extension("zone169")

    def change(b, lo, hi):
        b = bytearray(b)
        for i in range(lo, hi, 4):
            v = struct.unpack_from("<I", b, i)[0]
            if v in swap:
                struct.pack_into("<I", b, i, swap[v])
        return bytes(b)
    old = change(exe(), STATIC - BASE & ~3, 0x8C031C98 - BASE)
    code = change(e["payload"], 0, len(e["payload"]) & ~3)
    sym = {k.lstrip("_"): v for k, v in e["sym"].items()}
    return old, {e["base"]: code + bytes(e["bss"])}, sym, {v: k for k, v in swap.items()}


def flt(*v):
    return struct.unpack(f"<{len(v)}I", struct.pack(f"<{len(v)}f", *v))


@needs_qemu
@needs_build
class Dessin(unittest.TestCase):
    def calls(self, new, kind, rows, clip):
        """Appels faits pour une salle ; rows : (drapeaux, objet présent, modèle présent)."""
        old, seg, sym, back = images()
        stubs = {a: (0, False) for a in back}
        m = Machine(old, stubs, seg)
        size, at, fl = (0x30, 0x2C, 0x2C) if kind == "s" else (0x3C, 0x34, 0x38)
        s = Script()
        for k in range(0, 0x3C, 4):
            s.w32(SEC + k, 0)
        s.w32(SEC + (0x20 if kind == "s" else 0x28), ROWS).w32(SEC + at, len(rows))
        for i, (flags, has_obj, has_model) in enumerate(rows):
            q, o = ROWS + size * i, OBJ + 0x40 * i
            for k in range(0, size, 4):
                s.w32(q + k, 0)
            uv = 8 if kind == "s" else 0x14
            s.w32(q, o if has_obj else 0).w32(q + uv, 0x00050001).w32(q + uv + 4, 0x00070003 + i).w32(q + fl, flags)
            if kind == "m":
                s.w32(q + 4, 0x8C200000 + 16 * i if flags & 0x10000 == 0 else 0).w32(q + 12, flt(i + 0.5)[0])
            s.w32(o + 4, MODEL if has_model else 0)
        s.w32(MODEL + 4, 0x8C300000).clear_log()
        fn = (sym["ext169_draw_static_objects"] if kind == "s" else sym["ext169_draw_motion_objects"]) if new else \
            (STATIC if kind == "s" else MOTION)
        raw = m.run(s.call(fn, 0, SEC, clip, keep=False).dump(LOG, 4096))[0]
        order = [back[a] for a in stubs]
        args = {SCROLL: 5, FOG_OFF: 1, FOG_ON: 1, DRAWS[4]: 3, DRAWS[5]: 3, DRAWS[6]: 3}
        return [(hex(order[e[0]]), *e[1:args.get(order[e[0]], 2)]) for e in log_entries(raw)]

    def test_memes_appels(self):
        """Rayon 0 : même suite d'appels que le jeu, pour toutes les combinaisons de drapeaux."""
        rnd = random.Random(169)
        for kind in "sm":
            for clip in (0, 1):
                for _ in range(4):
                    rows = [(rnd.choice([0, 1, 2, 4, 3, 0x80]) | rnd.choice([0, 0x10]) | rnd.choice([0, 0x400])
                             | rnd.choice([0, 0x1000]) | rnd.choice([0, 0, 0x10000]), rnd.random() < .85, rnd.random() < .85
                             ) for _ in range(12)]
                    rows = [(f & ~0x80 if not m else f, o, m) for f, o, m in rows]
                    want = self.calls(False, kind, rows, clip)
                    self.assertEqual(self.calls(True, kind, rows, clip), want)
                    self.assertTrue(want)

    def test_jamais_trop(self):
        """Une sphère qui touche l'écran est toujours gardée ; une sphère loin du champ est sautée."""
        old, seg, sym, _ = images()
        m = Machine(old, {}, seg)
        dist, w, h, ay = 500.0, 640.0, 480.0, 0.85
        rnd, s, cases = random.Random(7), Script(), []
        for k, v in enumerate(flt(dist, w, h, 320.0, 240.0)):
            s.w32(SCREEN + 4 * k, v)
        s.w32(ASPECT, flt(1.0)[0]).w32(ASPECT + 4, flt(ay)[0])
        s.call(0x8C391484, USER + 0x800, 0x10, 0, keep=False)              # njInitMatrix : l'identité, donc repère de la caméra
        for _ in range(300):
            c = [rnd.uniform(-900, 900), rnd.uniform(-900, 900), rnd.uniform(-400, 1500)]
            r = rnd.choice([0.0, 20.0, 150.0, 600.0])
            for k, v in enumerate(flt(*c)):
                s.w32(USER + 4 * k, v)
            s.w32(USER + 0x40, flt(r)[0])
            cases.append((c, r))
            s.call(sym["ext169_test_in_view"], USER, USER + 0x40)
        got = m.run(s)
        saved = 0
        for (c, r), g in zip(cases, got):
            hit = r == 0.0
            for _ in range(60 if r else 0):
                d = [rnd.gauss(0, 1) for _ in range(3)]
                n = math.hypot(*d)
                x, y, z = (a + b / n * r * rnd.random() for a, b in zip(c, d))
                hit |= z > 1 and abs(x) * dist / z <= w / 2 and abs(y) * dist * ay / z <= h / 2
            if hit:
                self.assertTrue(g, (c, r))
            saved += not g
        self.assertGreater(saved, 60)


class Rayons(unittest.TestCase):
    @needs(*[SCENE / f"map_jungle0{n}n.rel" for n in ("3_00", "5_00")])
    def test_tout_le_mouvement(self):
        """Chaque sommet, à chaque clé de position et sous toute rotation, reste dans la sphère."""
        tool("zone168")
        from convert import cull, maps
        size = {34: 3, 35: 4, 41: 6, 42: 7}
        for n in ("3_00", "5_00"):
            src = maps.convert_nrel((SCENE / f"map_jungle0{n}n.rel").read_bytes())[0]
            d, count = cull.add_radii(src)
            self.assertEqual(cull.add_radii(d)[1], 0)                      # déjà remplis : rien ne change
            self.assertEqual(len(d), len(src))
            seen = 0
            root = struct.unpack_from("<I", d, len(d) - 16)[0]
            rooms, _view, secs = struct.unpack_from("<hxxfI", d, root)
            for i in range(rooms):
                mo, _ns, _nd, nm = struct.unpack_from("<4I", d, secs + 0x3C * i + 0x28)
                for q in range(mo, mo + 0x3C * nm, 0x3C):
                    obj, mot, r = struct.unpack_from("<2If", d, q)
                    md, *pos = struct.unpack_from("<I3f", d, obj + 4)
                    if not md or struct.unpack_from("<2I", d, obj + 0x2C) != (0, 0):
                        continue
                    self.assertGreater(r, 0)
                    vl, far = struct.unpack_from("<I", d, md)[0], 0.0
                    while d[vl] != 0xFF:
                        head, cnt = struct.unpack_from("<2I", d, vl)
                        for k in range(cnt >> 16):
                            far = max(far, math.hypot(*struct.unpack_from("<3f", d, vl + 8 + 4 * size[head & 0xFF] * k)))
                        vl += 4 + 4 * (head >> 16)
                    tab = struct.unpack_from("<I", d, mot)[0]
                    p, _a, np_ = struct.unpack_from("<3I", d, tab)
                    keys = [struct.unpack_from("<3f", d, p + 16 * i + 4) for i in range(np_ if p else 0)] or [pos]
                    self.assertLessEqual(max(math.dist(k, pos) for k in keys) + far, r, (n, hex(obj)))
                    seen += 1
            self.assertGreater(seen, 100)


if __name__ == "__main__":
    unittest.main()
