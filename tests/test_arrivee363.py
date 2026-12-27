"""Phase 363 (doc 561), un joueur rejoint une partie : les objets au sol envoyés sans second bloc de 32 Ko. Vraies fonctions du jeu sous qemu."""
import json
import random
import struct
import unittest

from common import BASE, REPO, exe
from test_code_machine import LOG, USER, Machine, Script, log_entries, needs_qemu

NEW, FREE, MALLOC, SYFREE, SEND, SPRINTF = 0x8C18E3B4, 0x8C18E370, 0x8C011ECC, 0x8C011ED8, 0x8C036D04, 0x8C12B410
ORDER = [NEW, FREE, MALLOC, SYFREE, SEND, SPRINTF]
SEND_ITEMS, EXPORT, DECODE = 0x8C01AC30, 0x8C192CCC, 0x8C206CE0
LISTS, COUNTS, FREE_IDS, COUNTERS = 0x8C4ECDC4, 0x8C4ECDC8, 0x8C4ECDD4, 0x8C4ECE48
OUT, WORK, WANT, GOT = (USER + 0x10000 * k for k in (1, 3, 5, 7))
DATA = 0x10C00000
GUARD = 64


def image(patched):
    b = bytearray(exe())
    for a in (0x8C37B636, 0x8C37B640, 0x8C37B646):                 # minuteries du SH-4 : absentes de qemu ; rts, nop
        struct.pack_into("<2H", b, a - BASE, 0x000B, 0x0009)
    if patched:
        for h in json.loads((REPO / "ext/zone190/core.json").read_text())["hooks"]:
            if "phase 363" in h.get("comment", "") or 0x8C01AC30 <= int(h["at"], 16) < 0x8C01ACFC or h["at"] == "8C02F1E0":
                assert struct.unpack_from("<I", b, int(h["at"], 16) - BASE)[0] == int(h["expect"], 16), h["at"]
                struct.pack_into("<I", b, int(h["at"], 16) - BASE, int(h["value"], 16))
    return bytes(b)


@needs_qemu
class Arrivee(unittest.TestCase):
    def run_send(self, counts, malloc=WORK):
        rng = random.Random(sum(counts))
        s = Script().w32(LISTS, DATA).w32(COUNTS, DATA + 0x80).w32(FREE_IDS, DATA + 0x100).w32(COUNTERS, DATA + 0x140)
        lists = [DATA + 0x200 + 36 * sum(counts[:i]) for i in range(15)]
        data = struct.pack("<15I", *lists).ljust(0x80, b"\0") + struct.pack("<15I", *counts).ljust(0x180, b"\0")
        for _ in range(sum(counts)):                                # du hasard, le pire cas de la compression ; type d'objet valide en +0x10
            data += rng.randbytes(16) + b"\3\0" + rng.randbytes(18)
        m = Machine(image(True), {a: ({NEW: OUT, MALLOC: malloc}.get(a, 0), False) for a in ORDER}, {DATA: data})
        s.fill(OUT, 0x5A, 0x8000 + GUARD).fill(WANT, 0, 0x8000)
        size = 0x8C + 36 * sum(counts)
        s.call(EXPORT, WANT).dump(WANT, size).call(SEND_ITEMS, 1, keep=False).dump(OUT, 0x8000 + GUARD).dump(LOG, 0x400)
        s.call(DECODE, WORK, OUT + 8, 0x7FF0, GOT, keep=False) if malloc else s.fill(GOT, 0, 4)
        s.dump(GOT, size)
        n, want, sent, log, got = m.run(s)
        self.assertEqual(n, size)
        self.assertEqual(sent[0x8000:], b"\x5A" * GUARD)                      # rien au-delà du bloc
        return want, sent, [(ORDER[x[0]], *x[1:3]) for x in log_entries(log)], got

    def test_aller_retour(self):
        """Vide, ordinaire, et 50 objets sur chacun des 15 étages (la limite du jeu), au hasard : relu à l'identique, un seul bloc de 32 Ko."""
        for counts in ([0] * 15, [3, 0, 12] + [0] * 12, [50] * 15):
            want, sent, log, got = self.run_send(counts)
            kind, size, raw, packed = struct.unpack_from("<4I", sent)
            self.assertEqual((kind, raw), (0x6D, len(want)))
            self.assertTrue(packed <= size - 16 < packed + 4 and size < 0x8000, (size, packed))
            self.assertEqual(got, want)
            self.assertEqual([x[0] for x in log if x[0] != SPRINTF], [NEW, MALLOC, SYFREE, SEND, FREE])
            self.assertIn((SEND, OUT, 1), log)

    def test_tas_plein(self):
        """Le tas refuse la zone de travail : rien n'est envoyé (avant : une taille prise dans un registre au hasard), et le bloc est rendu."""
        log = self.run_send([1] * 15, malloc=0)[2]
        self.assertEqual([x[0] for x in log if x[0] != SPRINTF], [NEW, MALLOC, FREE])

    def test_tampon_envoi(self):
        """send_pso_data_long2 demande n + 4 octets : mov r9,r4 puis add #4,r4 dans le délai de l'appel."""
        b = image(True)
        self.assertEqual(struct.unpack_from("<4H", b, 0x8C02F1DA - BASE), (0x6493, 0xD026, 0x400B, 0x7404))

    def test_tampon_de_chargement(self):
        """Paquets gardés pendant un chargement : 40 Ko (phase 372), rien au-delà ; ce qui ne tient pas est laissé, le reste est rejoué dans l'ordre."""
        init, start, record, replay, handle, buf = 0x8C09CE50, 0x8C09CEAC, 0x8C09CEE8, 0x8C09CF30, 0x8C02D368, 0x8C47F720
        size, order = 0xA000, [NEW, handle]
        m = Machine(image(True), {NEW: (OUT, False), handle: (0, True)})
        s = Script().fill(OUT, 0x5A, size + GUARD).call(init, keep=False).dump(OUT, size + GUARD).call(start, keep=False)
        n = size // 0x700 + 3                                                 # trois paquets de trop
        for i in range(n):
            s.w32(GOT, 0x07000060 | i << 8).call(record, GOT, keep=False)     # commande 60, longueur 0x700
        s.dump(OUT, size + GUARD).dump(buf + 4, 4).call(replay, keep=False).dump(LOG, 0x800)
        zero, full, used, log = m.run(s)
        self.assertEqual(zero, bytes(size) + b"\x5A" * GUARD)
        self.assertEqual((full[size:], used), (b"\x5A" * GUARD, size // 0x700 * 0x700))
        log = [(order[x[0]], *x[1:]) for x in log_entries(log)]
        self.assertEqual(log[0][:2], (NEW, size))
        self.assertEqual([x[5] >> 8 & 0xFF for x in log[1:]], list(range(size // 0x700)))


if __name__ == "__main__":
    unittest.main()
