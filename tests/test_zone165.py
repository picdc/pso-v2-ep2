"""Phase 165, rochers de la Montagne : bris par interrupteur, boîte de collision, fabriques sans modèle, réglages."""
import functools
import struct
import unittest

from common import BASE, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

MALLOC, LOAD = 0x8C011ECC, 0x8C03D954
SWITCH, CLEARED, SOUND, ALLOC = 0x8C03D3C4, 0x8C09EA18, 0x8C05FF54, 0x8C122AC8
CTRL = 0x8C4ED0E0                                # map_csn_ctrl
MATRIX = (0x8C397D24, 0x8C397DA8, 0x8C397C50, 0x8C38F980, 0x8C38AED0, 0x8C3CB2CC, 0x8C3CB1C0, 0x8C38F998)  # pile de matrices
DEAD = 1                                         # TObject.flags : destruction demandée


@functools.lru_cache(None)
def built():
    e = extension("zone165")
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


def machine(stubs):
    img, seg, _ = built()
    return Machine(img, stubs, seg)


@needs_qemu
@needs_build
class Rochers(unittest.TestCase):
    def step(self, broken, switch, on):
        """Une trame d'un petit rocher ; rend (état, drapeaux, interrupteur lu, effacé, sons)."""
        sym, p, model, entry = built()[2], USER, USER + 0x400, USER + 0xA00
        m = machine({SWITCH: (on, False), CLEARED: (0, False), SOUND: (0, False), ALLOC: (0, False),
                     MALLOC: (model, False), LOAD: (0, False)})
        s = Script().w32(model + 0x42C, entry).w32(p + 4, 0)
        for k in range(5):
            s.w32(entry + 16 * k + 8, 0x8C200000)                                      # cinq modèles présents
        s.call(sym["ext165_rock_load_assets"], keep=False)
        s.w32(p + 0xEC, broken).w32(p + 0xF0, switch & 0xFFFFFFFF).w32(p + 0xF4, 0).clear_log()
        s.call(sym["ext165_rock_run_task"], p, keep=False).dump(p + 0xEC, 4).dump(p + 4, 4).dump(LOG, 512)
        state, flags, raw = m.run(s)
        log = log_entries(raw)
        return state, flags & DEAD, [e[1] for e in log if e[0] == 0], [e[0] for e in log if e[0]], \
            [e[1] for e in log if e[0] == 2]

    def test_bris(self):
        self.assertEqual(self.step(0, 103, 0), (0, 0, [103], [], []))                  # vague en cours
        self.assertEqual(self.step(0, 103, 1), (1, 0, [103], [2, 3], [0x30075]))       # son, puis débris
        self.assertEqual(self.step(1, 103, 1), (1, DEAD, [], [1], []))                 # retiré à la trame suivante
        self.assertEqual(self.step(0, -1, 1), (0, 0, [], [], []))                      # grand rocher : jamais

    def test_boite(self):
        """La boîte n'est touchée que si son entrée est encore dans la liste des collisions."""
        sym, p, wall, ctrl = built()[2], USER, USER + 0x400, USER + 0x800
        for known, want in ((True, DEAD), (False, 0)):
            s = Script().w32(CTRL, ctrl).w32(p + 0xF8, wall).w32(wall + 4, 0)
            s.w32(ctrl + 0x20, 0x8C123456).w32(ctrl + 0x24, wall + 0x30C if known else 0x8C123460).w32(ctrl + 0x28, 0)
            s.call(sym["ext165_drop_wall"], p, keep=False).dump(wall + 4, 4).dump(p + 0xF8, 4)
            self.assertEqual(machine({}).run(s), [want, 0])
        s = Script().w32(CTRL, 0).w32(p + 0xF8, wall).w32(wall + 4, 0)                 # liste déjà détruite
        s.call(sym["ext165_drop_wall"], p, keep=False).dump(wall + 4, 4)
        self.assertEqual(machine({}).run(s), [0])

    def test_mur(self):
        """Boîte GC 32 x 20 x 12, au même endroit que le rocher. Le jeu passe aux fabriques l'adresse du placement + 4."""
        sym, p, model, entry, obj, rec = built()[2], *(USER + k * 0x1000 for k in range(5))
        m = machine({ALLOC: (p, False), MALLOC: (model, False), LOAD: (0, False), 0x8C0523F4: (0, False),
                     0x8C053FCC: (0, False), 0x8C054290: (0, False), 0x8C052214: (0, False), **{a: (0, False) for a in MATRIX}})
        raw = bytearray(0x44)
        struct.pack_into("<3f3i3f3i", raw, 0x10, 5.0, 6.0, 7.0, 0, 0x4000, 0, 1.0, 1.0, 1.0, 103, 0, 0)
        for n in "sml":
            s = Script().w32(model + 0x42C, entry).w32(obj + 4, obj + 0x100).w32(CTRL, 0)
            for k in range(5):
                s.w32(entry + 16 * k + 8, obj)
            for k, (w,) in enumerate(struct.iter_unpack("<I", bytes(raw))):
                s.w32(rec + 4 * k, w)
            s.call(sym["ext165_rock_load_assets"], keep=False).call(sym[f"ext165_rock_{n}_create"], rec + 4)
            made, scale, pos = m.run(s.dump(p + 0x6C, 12).dump(p + 0x3C, 12))
            self.assertEqual((made, struct.unpack("<3f", scale), struct.unpack("<3f", pos)), (p, (32.0, 20.0, 12.0), (5.0, 6.0, 7.0)))

    def test_sans_modele(self):
        s = Script()
        for n in ("rock_s", "rock_m", "rock_l", "grass"):
            s.call(built()[2][f"ext165_{n}_create"], USER)
        self.assertEqual(machine({}).run(s), [0] * 4)


class Reglages(unittest.TestCase):
    def test_par_defaut(self):
        """Les images 163 et 164 ne changent pas tant que zone165.configure n'est pas appelé."""
        z = tool("zone165").zone163
        self.assertEqual((len(z.SRCS), z.ASSET_TABLE, len(z.OWN_ASSETS)), (1, "ext163_object_assets", 6))


if __name__ == "__main__":
    unittest.main()
