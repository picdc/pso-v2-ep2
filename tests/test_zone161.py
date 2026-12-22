"""Phase 161, Montagne corrigée : caisses, étage du joueur, garde-fou du tampon translucide, nom sous le viseur."""
import functools
import struct
import unittest

from common import BASE, exe, tool
from test_code_machine import LOG, USER, Machine, Script, ext_image, log_entries, needs_build, needs_qemu

AREA, MALLOC, NEW = 0x8C032B10, 0x8C011ECC, 0x8C18E3B4
BML, PVM, DRAW, NAME = 0x8C03D954, 0x8C1188F0, 0x8C3B947A, 0x8C04C98C
ASSETS = 0x8C1E42A0
VER2, CHALLENGE, FLOOR, VBUF = 0x8C2EE530, 0x8C527F40, 0x8C45C904, 0x8C58CFFC
EFFECTIVE, UPDATE, IN_AREA = 0x8C02C0C4, 0x8C02C100, 0x8C02C148
BOXES = {0x10: 0x8C337094, 0x11: 0x8C337070, None: 0x8C33704C}      # modèle des caisses par zone


@functools.lru_cache(None)
def image(new):
    return ext_image("zone161") if new else (exe(), {})


def machine(new, stubs):
    img, extra = image(new)
    return Machine(img, stubs, extra)


@needs_qemu
@needs_build
class Corrections(unittest.TestCase):
    def box_model(self, new, area):
        m = machine(new, {AREA: (area, False), MALLOC: (USER, False), NEW: (USER + 0x1000, False), BML: (0, False),
                          PVM: (0, False)})
        raw = m.run(Script().clear_log().call(ASSETS, keep=False).dump(LOG, 1024))[0]
        return [e[3] for e in log_entries(raw) if e[0] == 3]

    def test_caisses(self):
        for area in (1, 0x10, 0x11):
            want = [BOXES.get(area, BOXES[None])]
            self.assertEqual(self.box_model(False, area), want)
            self.assertEqual(self.box_model(True, area), want)
        self.assertEqual(self.box_model(False, 0x12), [BOXES[None]])           # le défaut : fichier absent de la GSL
        self.assertEqual(self.box_model(True, 0x12), [BOXES[0x11]])

    def floors(self, new, area, floor, challenge):
        p = USER
        s = (Script().w32(CHALLENGE, challenge).w32(FLOOR, floor).w32(VER2, 1).call(EFFECTIVE, p)
             .call(UPDATE, p, keep=False).dump(p + 0x37C, 4).call(IN_AREA, p).w32(p + 0x37C, 99).call(IN_AREA, p))
        return machine(new, {AREA: (area, False)}).run(s)

    def test_etage(self):
        for area, floor, ch in ((1, 1, 0), (2, 5, 0), (2, 5, USER), (0xF, 0xF, 0), (0x11, 0x11, 0)):
            self.assertEqual(self.floors(True, area, floor, ch), self.floors(False, area, floor, ch))
        self.assertEqual(self.floors(False, 0x12, 0x11, 0)[:2], [0x12, 0x12])  # le défaut
        self.assertEqual(self.floors(True, 0x12, 0x11, 0), [0x11, 0x11, 1, 0])

    def test_garde_fou(self):
        img, _ = image(True)
        target = struct.unpack_from("<I", img, 0x8C031C88 - BASE)[0]
        start, p = 0x8CE80000, USER + 0x100
        img = bytearray(img)
        struct.pack_into("<H", img, DRAW - BASE, 9)            # nop : un talon demande une adresse multiple de 4
        m = Machine(bytes(img), {DRAW + 2: (0, False)}, image(True)[1])
        for used, want in ((0, 1), (0xCFFE0, 1), (0xD0000, 0), (0xEFFE0, 0)):
            s = (Script().w32(VBUF, p).w32(p - 0x20, start | 0xA0000000).w32(p + 8, start + used).clear_log()
                 .call(target, 0x1234, 0x10100000, keep=False).dump(LOG, 256))
            log = log_entries(m.run(s)[0])
            self.assertEqual(len(log), want, hex(used))
            if want:
                self.assertEqual(log[0][1:3], (0x1234, 0x10100000))

    def test_taille_du_tampon(self):
        img, _ = image(True)
        self.assertEqual(struct.unpack_from("<I", exe(), 0x8C01BF68 - BASE)[0] * 4, 0xB0000)
        self.assertEqual(struct.unpack_from("<I", img, 0x8C01BF68 - BASE)[0] * 4, 0x104000)      # phase 308


class Tables(unittest.TestCase):
    def test_ennemis_retires(self):
        import pathlib
        import tempfile
        z = tool("zone161")
        with tempfile.TemporaryDirectory() as d:
            z.core_manifest(pathlib.Path(d))
            s = (pathlib.Path(d) / "zone154_tables.cpp").read_text()
        rows = [l.split(",")[0].strip(" {") for l in s.splitlines() if l.startswith("    { ")]
        self.assertEqual(rows[:3], ["0x82", "0xA0", "0xD4"])
        self.assertFalse(set(z.DROP_CREATE + z.DROP_ASSETS) & set(rows))


if __name__ == "__main__":
    unittest.main()
