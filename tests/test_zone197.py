"""Phase 197 (docs/dc/317-ressources-par-etage.md) : ennemis de l'épisode 1 chargés seulement aux étages qui en ont."""
import functools
import re
import struct
import unittest

from common import BASE, REPO, u32
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

LOAD, RELEASE = 0x8C03C730, 0x8C03C758                   # area_load/release_enemy_assets
SEQ, DEMO_INIT, DEMO_RELEASE, DEMO = 0x8C01C25C, 0x8C09CE50, 0x8C09CE98, 0x8C47F720   # levier D
WORDS = {0x8C03C70C: (LOAD, "_ext197_load"), 0x8C03C72C: (RELEASE, "_ext197_release"),
         0x8C313C90: (DEMO_INIT, "_ext197_demo_init"), 0x8C313C94: (DEMO_RELEASE, "_ext197_demo_release")}
ACTIVE, FLOOR, SETS, COUNTS = 0x8C527F44, 0x8C45C904, 0x8C47F754, 0x8C47F7A0
COMMON = (0x8C1083A0, 0x8C1083EC)                        # enemy_common_load/release_assets : toujours gardé
EP1 = [(0x8C0387FC, 0x8C0389FC), (0x8C04CE34, 0x8C04CFF8), (0x8C0548A8, 0x8C054910), (0x8C03769C, 0x8C0378B8),
       (0x8C0D46F4, 0x8C0D4B30), (0x8C0BCD04, 0x8C0BCF50), (0x8C0F491C, 0x8C0F4C2C)]
OURS = (0x8C1A9EF0, 0x8C1738E4)                          # deux fonctions du jeu sans rapport : « nos » classes, pour le journal
PAIRS = [COMMON] + EP1 + [OURS]
ORDER = [LOAD, RELEASE] + [a for p in PAIRS for a in p] + [SEQ, DEMO_INIT, DEMO_RELEASE]
P = USER + 0x1000


@functools.lru_cache(None)
def built():
    e = extension("zone197")
    exe = bytearray(e["exe"])
    for at, v in e["hooks"]:
        struct.pack_into("<I", exe, at - BASE, v)
    return bytes(exe), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}, e


def machine(seq=15):
    img, seg, _sym, _e = built()
    return Machine(img, {a: (seq if a == SEQ else 0, False) for a in ORDER}, seg)


def script(floor, types_by_floor, active=3):
    """Liste de la zone 0x12 (doublure) et placements : {étage: [types]}."""
    sym = built()[2]
    s = Script().w32(ACTIVE, active).w32(FLOOR, floor).w32(SETS, P)
    for i, (a, b) in enumerate(PAIRS + [(0, 0)]):
        s.w32(sym["ext154_enemy_assets"] + 8 * i, a).w32(sym["ext154_enemy_assets"] + 8 * i + 4, b)
    k = 0
    for f in range(18):
        t = types_by_floor.get(f, [])
        s.w32(COUNTS + 4 * f, len(t))
        for x in t:
            s.w32(P + 0x48 * k, x)
            k += 1
    return s


def run(floor, types, active=3, area=0x12):
    sym = built()[2]
    s = script(floor, types, active).call(sym["ext197_load"], area, keep=False).call(sym["ext197_release"], area, keep=False)
    log, = machine().run(s.dump(LOG, 0x400))
    return [ORDER[x[0]] for x in log_entries(log)]


@needs_build
class Liaison(unittest.TestCase):
    def test_mots(self):
        e = built()[3]
        self.assertEqual(dict(e["hooks"]), {a: e["sym"][s] for a, (_v, s) in WORDS.items()})
        for a, (v, _s) in WORDS.items():
            self.assertEqual(u32(a), v, hex(a))
        self.assertLess(len(e["payload"]), 0x400)


class SinowBerill(unittest.TestCase):
    """Phase 343 (doc 542) : pourquoi Sinow Berill se passe des ressources de Sinow Beat."""
    UNITE = range(0x8C0D46F4, 0x8C0D7F50)                    # code de TObjEneMe3Shinowa

    def test_aucune_methode_de_sinow_beat(self):
        """Chaque slot de la vtable copiée qui mène au code de Sinow Beat est remplacé par Sinow Berill."""
        src = (REPO / "ext" / "enemy154b" / "berill.cpp").read_text(encoding="utf-8")
        siens = {int(n) for n in re.findall(r"ber_vt\[2 \+ (\d+)\] = ", src)}
        beat = {i for i in range(124) if u32(0x8C272A00 + 4 * (2 + i)) in self.UNITE}
        self.assertEqual(len(beat), 25)
        self.assertLessEqual(beat, siens)

    def test_donnees_lues_par_sinow_beat_seul(self):
        """Modèle, textures, paramètres et tables (8C480894..E3) : aucune adresse hors du code de Sinow Beat."""
        for a in range(0x8C010000, 0x8C400000, 4):
            if 0x8C480894 <= u32(a) < 0x8C4808E4:
                self.assertIn(a, self.UNITE, hex(a))


@needs_qemu
@needs_build
class Chargement(unittest.TestCase):
    def test_aucun_ennemi_ep1(self):
        """Étage sans ennemi de l'épisode 1 : les paires communes et les nôtres, déchargées dans l'ordre inverse."""
        got = run(7, {7: [0xD5, 0xD9], 6: [0x40, 0x82]})
        self.assertEqual(got, [COMMON[0], OURS[0], OURS[1], COMMON[1]])

    def test_sinow_berill_sans_sinow_beat(self):
        """Phase 343 (doc 542) : Sinow Berill seul ne garde plus Sinow Beat ; un vrai Sinow Beat au même étage, si."""
        self.assertEqual(run(5, {5: [0xD4, 0xD5]}), [COMMON[0], OURS[0], OURS[1], COMMON[1]])
        self.assertEqual(run(5, {4: [0x82], 5: [0xD4]}), [COMMON[0], OURS[0], OURS[1], COMMON[1]])
        self.assertEqual(run(5, {5: [0xD4, 0x82]}), [COMMON[0], EP1[4][0], OURS[0], OURS[1], EP1[4][1], COMMON[1]])
        self.assertEqual(run(6, {5: [0xD4], 6: [0x82]}), [COMMON[0], EP1[4][0], OURS[0], OURS[1], EP1[4][1], COMMON[1]])

    def test_chaque_type(self):
        """0x40, 0x60 (avec son ombre), 0x63, 0x82, 0xA0, 0xA4 : leur classe et rien d'autre."""
        for t, idx in ((0x40, [0]), (0x60, [1, 2]), (0x63, [3]), (0x82, [4]), (0xA0, [5]), (0xA4, [6])):
            got = run(9, {8: [0x40, 0x60], 9: [t]})
            loads = [COMMON[0]] + [EP1[i][0] for i in idx] + [OURS[0]]
            self.assertEqual(got[:len(loads)], loads, hex(t))
            self.assertEqual(len(got), 2 * len(loads), hex(t))

    def test_ailleurs_le_jeu(self):
        """Épisode 1, défi, autre zone : la fonction du jeu (chargement et libération)."""
        for active, area in ((0, 0x12), (1, 0x12), (3, 0x11), (2, 0x11)):
            self.assertEqual(run(7, {}, active, area), [LOAD, RELEASE], (active, area))

    def test_quete_ep2(self):
        """Phase 315 (doc 435) : quête de l'épisode 2 (quest_floor_maps_active 2), mêmes règles que le jeu libre."""
        self.assertEqual(run(7, {7: [0xD5, 0xD9], 6: [0x40, 0x82]}, 2), [COMMON[0], OURS[0], OURS[1], COMMON[1]])
        self.assertEqual(run(5, {4: [0x60], 5: [0xD4, 0xD5]}, 2), [COMMON[0], OURS[0], OURS[1], COMMON[1]])
        got = run(5, {4: [0x60], 5: [0x82, 0xD5]}, 2)
        self.assertEqual(got, [COMMON[0], EP1[4][0], OURS[0], OURS[1], EP1[4][1], COMMON[1]])


@needs_qemu
@needs_build
class Demo(unittest.TestCase):
    def test_hors_ligne_sans_tampon(self):
        """Séquence 15 : ni allocation ni libération ; tampon et état à zéro. Séquence 16 : les fonctions du jeu."""
        sym = built()[2]
        for seq, want, buf in ((15, [SEQ], 0), (16, [SEQ, DEMO_INIT, DEMO_RELEASE], 0)):
            s = Script().fill(DEMO, 0x55, 16).call(sym["ext197_demo_init"], keep=False).dump(DEMO, 16)
            s.w32(DEMO, 0x8C800000 if seq == 16 else 0).call(sym["ext197_demo_release"], keep=False).dump(DEMO, 4)
            st, after, log = machine(seq).run(s.dump(LOG, 0x200))
            got = [ORDER[x[0]] for x in log_entries(log)]
            self.assertEqual(got, want, seq)
            if seq == 15:
                self.assertEqual(st, bytes(16))
            self.assertEqual(int.from_bytes(after, "little") if isinstance(after, bytes) else after, buf, seq)


if __name__ == "__main__":
    unittest.main()
