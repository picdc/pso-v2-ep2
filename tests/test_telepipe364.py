"""Phase 364 (doc 562) : le Telepipe retient l'étage, plus la zone. Vraies fonctions du jeu sous qemu, étage 7 en zone 18 (épisode 2)."""
import json
import struct
import unittest

from common import BASE, REPO, exe
from test_code_machine import LOG, USER, Machine, Script, log_entries, needs_qemu

FLOOR, ACTIVE, MAPS, SLOT = 0x8C45C904, 0x8C527F44, 0x8C4F2450, 0x8C428D48
PLAYER, ALLOC, ROOM, SEND = 0x8C021EF8, 0x8C122AC8, 0x8C01D728, 0x8C0B4C6C
CTOR, OPEN, RESTORE = 0x8C0B415C, 0x8C0B4758, 0x8C0B4D24
CTOR_BASE, SOUND = 0x8C0AD7C0, 0x8C05FF54
PIPE, OWNER = USER + 0x10000, 0x10C00000
STATE = 0x7B8                                               # joueur : propriétaire (u16), étage (u16), salle, position


def image(patched):
    b = bytearray(exe())
    if patched:
        for h in json.loads((REPO / "ext/zone194/core.json").read_text())["hooks"]:
            if CTOR <= int(h["at"], 16) < 0x8C0B4DC4:
                assert struct.unpack_from("<I", b, int(h["at"], 16) - BASE)[0] == int(h["expect"], 16), h["at"]
                struct.pack_into("<I", b, int(h["at"], 16) - BASE, int(h["value"], 16))
    return bytes(b)


def monde(s, floor, active, area):
    return s.w32(FLOOR, floor).w32(ACTIVE, active).w32(MAPS + 12 * floor, area).w32(SLOT, 0)


@needs_qemu
class Telepipe(unittest.TestCase):
    CAS = ((7, 3, 18), (1, 3, 18), (2, 0, 0), (13, 0, 0))   # étage, cartes de quête actives, zone : épisode 2, puis épisode 1

    def ouvrir(self, patched, floor, active, area):
        """TTecLuker_ctor puis TTecLuker_open_telepipe : (étage gardé par l'objet à la création, à l'ouverture, étage du joueur envoyé par 6x68)."""
        joueur = bytearray(0xA00)
        m = Machine(image(patched), {a: (0, False) for a in (CTOR_BASE, SOUND, ALLOC, ROOM, SEND)}, {OWNER: bytes(joueur)})
        s = monde(Script(), floor, active, area).fill(PIPE, 0, 0x200).w32(PIPE + 0x20, OWNER).w32(SLOT, 1)      # à la création, le pipe d'un autre
        s.call(CTOR, PIPE, OWNER, OWNER + 0x3C, OWNER + 0x3C, keep=False).dump(PIPE + 0x10C, 4).w32(SLOT, 0).call(OPEN, PIPE, keep=False)
        s.dump(PIPE + 0x10C, 4).dump(OWNER + STATE, 4).dump(LOG, 0x400)
        a, b, c, log = m.run(s)
        self.assertEqual([x[1] for x in log_entries(log) if x[0] == 4], [OWNER + STATE])         # un seul 6x68, avec l'état du joueur
        return a & 0xFFFF, b & 0xFFFF, c >> 16

    def test_ouverture(self):
        for floor, active, area in self.CAS:
            self.assertEqual(self.ouvrir(True, floor, active, area), (floor,) * 3)
        self.assertEqual(self.ouvrir(False, 7, 3, 18), (18,) * 3)                                 # le défaut
        self.assertEqual(self.ouvrir(False, 2, 0, 0), (2,) * 3)

    def test_retour(self):
        """De retour sur l'étage, le Telepipe est reposé : seulement celui de cet étage, jamais en ville."""
        def poses(floor, garde, active=3, area=18):
            j = bytearray(0xA00)
            struct.pack_into("<H", j, STATE + 2, garde)
            m = Machine(image(True), {PLAYER: (OWNER, False), ALLOC: (PIPE, False), CTOR: (0, False)}, {OWNER: bytes(j)})
            s = monde(Script(), floor, active, area).call(RESTORE, keep=False).dump(LOG, 0x400)
            return [x[1:5] for x in log_entries(m.run(s)[0]) if x[0] == 2]
        self.assertEqual(poses(7, 7), [(PIPE, OWNER, OWNER + 0x3C, OWNER + STATE + 8)] * 4)        # les quatre joueurs rendent le même objet ici
        self.assertEqual(poses(7, 8), [])
        self.assertEqual(poses(7, 18), [])
        self.assertEqual(poses(0, 0, 3, 0), [])
        self.assertEqual(len(poses(2, 2, 0, 0)), 4)


if __name__ == "__main__":
    unittest.main()
