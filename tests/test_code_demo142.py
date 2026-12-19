"""Mécanisme d'extension (phase 142) : le vrai talon aux vraies adresses, puis l'effet de demo142 sur le vrai code."""
import random
import struct
import unittest

from common import BASE, exe, u32
from test_code_machine import (LOG, USER, Machine, Script, diff, ext_image, extension, log_entries, needs_build)

BUFFER, EXT_OFF, DECODED = 0x8C800000, 0x409800, 0x409070   # tampon de 1ST_READ ; paquet ; octets décodés (docs/dc/247 §1)
ENTRY_WORD, INIT = 0x8C01002C, 0x8C34D788                   # mot lu par KATSUO.SEA ; _INIT
CCR = 0xFF00001C
AWARD, TITLE_SLOT = 0x8C012884, 0x8C26D0EC                  # enemy_award_experience ; vtable de TAdTitleMenu, render
PLAYER, ENEMY, STATS, VT = (USER + 0x1000 * k for k in range(1, 5))


def decode(jpn):
    """IWASHI.SEA : 0x0010241C mots XOR 0010241C."""
    n = DECODED // 4
    return struct.pack(f"<{n}I", *[w ^ 0x0010241C for w in struct.unpack_from(f"<{n}I", jpn)])


def boot(jpn, zone):
    """Joue le démarrage comme KATSUO.SEA : saut au mot 8C01002C. Rend (journal, exécutable, zone de l'extension, CCR)."""
    img = decode(jpn)[:len(exe())]
    page = 0x8C296000                        # le talon finit en P2 (cache coupé) : même page vue en AC296000
    extra = {BUFFER: jpn, zone[0]: b"\xaa" * zone[1], page | 0x20000000: img[page - BASE:page - BASE + 0x1000],
             CCR & ~0xFFF: bytes(CCR & 0xFFF) + struct.pack("<I", 0x105)}
    m = Machine(img, {INIT: (0xB007, False)}, extra)
    s = Script().call(u32(ENTRY_WORD, img)).dump(LOG, 64).dump(BASE, len(img)).dump(zone[0], zone[1]).dump(CCR, 4)
    r0, log, after, ext, ccr = m.run(s)
    after = bytearray(after)
    after[INIT - BASE:INIT - BASE + 12] = img[INIT - BASE:INIT - BASE + 12]      # notre talon d'arrêt
    return (r0, len(log_entries(log))), bytes(after), ext, ccr


@needs_build
class Talon(unittest.TestCase):
    ZONE = (0x8CF80000, 0x1000)

    def test_demarrage(self):
        for name in ("demo142", "progress155"):
            with self.subTest(name):
                e = extension(name)
                want, seg = ext_image(name)
                want = bytearray(want)
                struct.pack_into("<I", want, ENTRY_WORD - BASE, INIT)            # mot d'entrée rendu au jeu
                done, after, ext, ccr = boot(e["jpn"], self.ZONE)
                self.assertEqual(done, (0xB007, 1), "_INIT atteinte une fois")
                self.assertEqual(diff(after, bytes(want)), [])
                body = seg[e["base"]]
                self.assertEqual(ext, body + b"\xaa" * (self.ZONE[1] - len(body)), "copie, bss à zéro, rien au-delà")
                self.assertEqual(ccr, 0x905, "CCR.ICI posé, reste gardé")

    def test_paquet_abime(self):
        """Magie, version, somme, branchement ou charge faux, ou pas de paquet : rien d'écrit, le jeu démarre."""
        e, rng = extension("demo142"), random.Random(142)
        n = len(e["package"])
        spots = [0, 4, 20] + [32 + rng.randrange(n - 32) for _ in range(4)]
        cases = []
        for o in spots:
            b = bytearray(e["jpn"])
            b[EXT_OFF + o] ^= 0x10
            cases.append((o, bytes(b)))
        cases.append(("absent", e["jpn"][:EXT_OFF] + bytes(n)))
        for what, jpn in cases:
            done, after, ext, ccr = boot(jpn, self.ZONE)
            self.assertEqual((done, diff(after, e["exe"]), set(ext), ccr), ((0xB007, 1), [], {0xAA}, 0x105), what)

    def test_limite_en_tete_hors_somme(self):
        """LIMITE du talon : la somme ne couvre que branchements et charge. Adresse (+8), bss (+16) et nombre de
        branchements (+24) faux ne sont pas vus ; ici un bss plus long de 128 octets est accepté."""
        e = extension("demo142")
        b = bytearray(e["jpn"])
        b[EXT_OFF + 16] ^= 0x80
        _done, after, ext, _ccr = boot(bytes(b), self.ZONE)
        end = len(e["payload"]) + e["bss"]
        self.assertNotEqual(diff(after, e["exe"]), [])
        self.assertEqual(set(ext[end:end + 0x80]), {0})

    def test_fichier(self):
        e = extension("demo142")
        self.assertEqual(diff(decode(e["jpn"])[:len(exe())], e["exe"]), [])
        self.assertEqual(e["jpn"][EXT_OFF:], e["package"])


@needs_build
class Demo142(unittest.TestCase):
    GET_PLAYER, KILLS, SCORE, FONT, HEAP, ADD_EXP = (0x8C021EF8, 0x8C04ACCC, 0x8C02BC00, 0x8C0EE6C8, 0x8C122AC8, 0x8C04AC84)

    def award(self, image, seg, cases):
        """enemy_award_experience sur de faux joueur et ennemi ; add_exp (slot 15) est un talon : r5 = expérience."""
        m = Machine(image, {self.GET_PLAYER: (PLAYER, False), self.KILLS: (0, False), self.SCORE: (0, False),
                            self.FONT: (0, False), self.HEAP: (0, False), self.ADD_EXP: (0, False)}, seg)
        s = Script().fill(PLAYER, 0, 0x1000).fill(ENEMY, 0, 0x1000).fill(STATS, 0, 0x40).w32(ENEMY + 0x184, STATS)
        s.w32(PLAYER + 0x18, VT).w32(VT + 8 + 4 * 15, self.ADD_EXP)
        for c in cases:
            s.w32(STATS + 0x1C, c["exp"]).w32(STATS + 0x20, 1).w32(PLAYER + 0x34, c["flags"])
            s.w32(PLAYER + 0x37C, c["floor"]).w32(0x8C45C904, 3)                             # current_floor
            s.w8(ENEMY + 0x306, c["last"]).w8(ENEMY + 0x1B6, c["killer"]).w8(0x8C42D95C, c["battle"])
            s.w32(0x8C527F40, c["chal"]).w32(0x8C4ED300, c["quest"])
            s.w32(0x8C346BE4, struct.unpack("<I", struct.pack("<f", c["rate"]))[0])          # cmode_stage.exp_rate
            s.clear_log().call(AWARD, ENEMY, keep=False).dump(LOG, 256)
        order = [self.GET_PLAYER, self.KILLS, self.SCORE, self.FONT, self.HEAP, self.ADD_EXP]
        narg = {self.ADD_EXP: 2, self.KILLS: 2, self.SCORE: 3}
        return [[(order[x[0]], *x[1:1 + narg.get(order[x[0]], 1)]) for x in log_entries(raw)] for raw in m.run(s)]

    def test_experience_x10(self):
        """Entrées au hasard (graine fixe) : mêmes appels que l'original, expérience multipliée par 10, rien d'autre."""
        rng = random.Random(10)
        cases = [dict(exp=rng.randrange(0, 20000), flags=rng.choice([0, 0, 0, 0x800]), floor=rng.choice([3, 3, 3, 4]),
                      last=rng.randrange(4), killer=rng.randrange(4), battle=rng.choice([0, 0, 1]),
                      chal=rng.choice([0, 1]), quest=rng.choice([0, 1]), rate=rng.choice([0.5, 1.0, 1.5]))
                 for _ in range(300)]
        base, ours = self.award(exe(), None, cases), self.award(*ext_image("demo142"), cases)
        given = 0
        for c, b, o in zip(cases, base, ours):
            want = [(x[0], x[1], x[2] * 10) if x[0] == self.ADD_EXP else x for x in b]
            self.assertEqual(o, want, c)
            given += any(x[0] == self.ADD_EXP for x in b)
        self.assertTrue(50 < given < 290, given)

    def test_titre(self):
        """Le rendu du menu titre passe par l'extension : rendu d'origine, puis une ligne avec un compteur."""
        render, draw = 0x8C03F718, 0x8C04B58C
        img, seg = ext_image("demo142")
        self.assertEqual(u32(TITLE_SLOT), render)
        m = Machine(img, {render: (0, False), draw: (0, False)}, seg)
        s = Script()
        for _ in range(3):
            s.call(u32(TITLE_SLOT, img), USER, keep=False)
        base, size = 0x8CF80000, len(seg[0x8CF80000])
        log, ext = m.run(s.dump(LOG, 0x200).dump(base, size))
        log = log_entries(log)
        self.assertEqual([e[0] for e in log], [0, 1] * 3)
        self.assertEqual({e[1] for e in log[::2]}, {USER})
        text, color = log[1][1:3]
        self.assertEqual(color, 0xFFFFFF00)
        self.assertEqual(ext[text - base:].split(b"\0")[0], b"\tEPSO EXT 142 : extension OK  3")


if __name__ == "__main__":
    unittest.main()
