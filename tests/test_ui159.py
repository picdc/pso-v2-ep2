"""Phase 159, cadres arrondis : planche composée, palette, et banque posée par la vraie fonction du jeu."""
import functools
import struct
import unittest

from common import BASE, CDI, REPO, exe, needs
from test_code_machine import LOG, Machine, Script, diff, log_entries, mod, needs_qemu

GC = REPO / "disc" / "extract" / "files"
LOAD_TEX, BANK_NUM = 0x8C0DB3A0, 0x8C3978C4
# appels remplacés : tampon, palettes, textures, njSetTexture. njSetPaletteMode (8C397922) tourne : seul son accès au
# matériel (8C3C42A0) est remplacé, un talon demande une adresse multiple de 4
CALLS = [BANK_NUM, 0x8C03F054, 0x8C03F0B4, 0x8C397A4C, 0x8C3C42A0, 0x8C39799C, 0x8C033D18, 0x8C38F718]


@functools.lru_cache(None)
def parts():
    ui = mod("ui159")
    _ext, _gb, src, _dec, frame = ui.sources(CDI, GC)
    old = (src[ui.SHEET], src[ui.MAIN_PVP], src[ui.SHOP_PVP])
    return ui, old, frame, ui.compose(*old, frame)


def banks(image, mode):
    s = Script().clear_log().call(LOAD_TEX, mode, keep=False).dump(LOG, 2048)
    log = log_entries(Machine(image, {a: (0, False) for a in CALLS}).run(s)[0])
    return {e[1]: e[2] for e in log if e[0] == 0}


@needs(CDI, GC / "f256_hyouji.prs")
class Planche(unittest.TestCase):
    def test_pixels(self):
        ui, old, frame, (sheet, pvp, used) = parts()
        self.assertEqual(ui.verify(*old, sheet, pvp, frame), [])
        self.assertLessEqual(used, 256)

    def test_mutations_vues(self):
        ui, old, frame, (sheet, pvp, _used) = parts()
        self.assertTrue(ui.verify(*old, old[0], pvp, frame))                          # planche d'origine
        bad = bytearray(pvp)
        bad[16 + 2 * 20] ^= 0x0F                                                        # une couleur
        self.assertTrue(ui.verify(*old, sheet, bytes(bad), frame))

    def test_coins_arrondis(self):
        # les quatre coins du cadre sont transparents, le milieu non
        _ui, _old, frame, _new = parts()
        self.assertEqual([frame[y][x] >> 12 for y in (0, 95) for x in (0, 95)], [0] * 4)
        self.assertTrue(frame[48][48] >> 12)


class Banque(unittest.TestCase):
    def test_un_seul_mot(self):
        ui = mod("ui159")
        new = ui.patch_exe(exe())
        self.assertEqual(diff(exe(), new), [ui.BANK_AT])
        self.assertEqual(struct.unpack_from("<H", new, ui.BANK_AT - BASE)[0], 0xE530)

    @needs_qemu
    def test_banques_posees_par_le_jeu(self):
        new = mod("ui159").patch_exe(exe())
        want = {0: 16, 1: 16, 2: 16, 3: 16, 4: 16, 5: 16, 6: 0, 7: 0, 8: 0, 9: 0, 10: 48}
        self.assertEqual(banks(exe(), 0), want)
        self.assertEqual(banks(new, 0), {**want, 1: 48})
        self.assertEqual(banks(new, 1), {0: 16})                                       # création de personnage


if __name__ == "__main__":
    unittest.main()
