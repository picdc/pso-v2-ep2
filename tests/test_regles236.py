"""Phases 236 à 240 : petites règles GC de Lieux (ext/regle236 à 240, tools/dc/regles236.py, docs/dc/356-regles-lieux.md, doc 370)."""
import functools
import json
import struct
import unittest

from common import REPO, tool
from test_code_machine import LOG, USER, Machine, Script, ext_image, extension, log_entries, needs_build, needs_qemu

REGLES = 0x8C2B7D40                      # bloc de la phase 250
P, Q, T = USER, USER + 0x1000, USER + 0x2000


def f32(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


@functools.lru_cache(None)
def built(name):
    img, seg = ext_image(name)
    return img, seg, extension(name)["sym"]


def run(name, n, on, setup, fn, *args, stubs=None, dump=None):
    img, seg, sym = built(name)
    m = Machine(img, stubs or {}, seg)
    s = Script().w8(REGLES + n, 1 if on else 0)
    setup(s)
    s.call(sym["_" + fn], *args)
    if dump:
        s.dump(*dump)
    return m.run(s)


class Outil(unittest.TestCase):
    def test_numeros(self):
        """Règles 0 à 4, une par phase, dans le doc 370 ; chaque source lit son octet."""
        r = tool("regles236")
        self.assertEqual({p: n for p, (n, _d) in r.RULES.items()}, {236: 0, 237: 1, 238: 2, 239: 3, 240: 4})
        for p, (n, d) in r.RULES.items():
            src = (REPO / "ext" / d / f"{d}.cpp").read_text(encoding="utf-8")
            self.assertIn(f"regle({n})", src)
            self.assertTrue((REPO / "ext" / d / "include" / "regles.h").exists())
        doc = (REPO / "docs" / "dc" / "370-regles-gc.md").read_text(encoding="utf-8")
        for n in range(5):
            line = next(x for x in doc.splitlines() if x.startswith(f"| {n} |"))
            self.assertNotIn("réservé", line)

    def test_rabarta_fusionne(self):
        """La retouche du Rabarta s'ajoute à celle de la phase 187 (même fonction, un seul détour)."""
        r = tool("regles236")
        man = json.loads((REPO / "ext" / "items176" / "core.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(f["orig"] == r.RABARTA for f in man["proof_functions"]), 1)
        own = json.loads((REPO / "ext" / "regle240" / "ext.json").read_text(encoding="utf-8"))
        self.assertEqual([e for f in own["proof_functions"] for e in f["edits"]], r.RABARTA_EDITS)


@needs_qemu
@needs_build
class Regles(unittest.TestCase):
    def test_236_shifta(self):
        """Un Shifta/Deband (ou Jellen/Zalure) plus faible que l'effet en cours ne fait rien ; règle coupée : il remplace."""
        def cas(cur, typ, power, down, on):
            def setup(s):
                s.w32(P, f32(cur)).w32(Q, typ).w32(Q + 4, f32(power))
            return run("regle236", 0, on, setup, "ext236_garde", P, Q, down)[0]
        self.assertEqual(cas(0.3, 9, 1.0, 11, True), 1)          # Shifta 1 (11,3 %) sous un 30 %
        self.assertEqual(cas(0.3, 9, 30.0, 11, True), 0)         # Shifta 30 (49 %) le remplace
        self.assertEqual(cas(0.0, 9, 1.0, 11, True), 0)          # aucun effet en cours
        self.assertEqual(cas(0.3, 11, 5.0, 11, True), 1)         # Jellen 5 (-15 %) sous un 30 %
        self.assertEqual(cas(-0.15, 10, 30.0, 12, True), 0)      # Deband fort sur un Zalure faible
        self.assertEqual(cas(0.3, 9, 1.0, 11, False), 0)         # règle coupée : Ver.2
        e = extension("regle236")
        self.assertIn((0x8C047288 + 8, e["sym"]["_ext236_apply_attack_status"]), e["hooks"])
        self.assertIn((0x8C0473EC + 8, e["sym"]["_ext236_apply_defense_status"]), e["hooks"])

    def test_237_repos(self):
        """Newman : +1 PT toutes les 90 à 11 images ; androïde : +1 PV toutes les 60 à 6 ; humain, salon, règle coupée : rien."""
        img, seg, sym = built("regle237")
        per = lambda race, lvl: run("regle237", 1, True, lambda s: None, "ext237_period", race, lvl)[0]
        self.assertEqual([per(1, 0), per(1, 99), per(1, 150), per(2, 0), per(2, 99)], [90, 11, 11, 60, 6])
        ADD_HP, ADD_TP, LOBBY = 0x8C04AAFC, 0x8C04AC08, 0x8C02C194

        def gains(race, level, frames, on=True, lobby=0):
            m = Machine(img, {ADD_HP: (1, False), ADD_TP: (1, False), LOBBY: (lobby, False)}, seg)
            s = Script().w8(REGLES + 1, 1 if on else 0).w32(P + 0x378, race).w32(P + 0x184, Q).w32(Q + 0x18, level)
            s.w32(P + 0x20, 0).w32(sym["_ext237_count"], 0)
            for _ in range(frames):
                s.call(sym["_ext237_repos"], P, keep=False)
            s.dump(LOG, 0x400)
            stubs = [ADD_HP, ADD_TP, LOBBY]
            return [(stubs[x[0]], x[2]) for x in log_entries(m.run(s)[0]) if stubs[x[0]] != LOBBY]
        self.assertEqual(gains(1, 99, 10), [])
        self.assertEqual(gains(1, 99, 11), [(ADD_TP, 1)])
        self.assertEqual(gains(2, 99, 12), [(ADD_HP, 1), (ADD_HP, 1)])
        self.assertEqual(gains(0, 99, 30), [])
        self.assertEqual(gains(1, 99, 30, lobby=1), [])
        self.assertEqual(gains(1, 99, 30, on=False), [])

    def test_238_pieges(self):
        """Nombre GC par classe et niveau ; recharge et état hors bataille pour un androïde ; sinon la règle du DC (-1)."""
        cnt = lambda c, l, k: run("regle238", 2, True, lambda s: None, "ext238_count", c, l, k)[0]
        self.assertEqual([cnt(5, 0, 0), cnt(5, 199, 0), cnt(2, 50, 0), cnt(2, 50, 1), cnt(4, 99, 3), cnt(5, 99, 2), cnt(0, 99, 0)],
                         [2, 20, 6, 9, 11, 0, 0])
        img, seg, sym = built("regle238")
        BATTLE = 0x8C244718

        def traps(check, cls=4, flags=0x10, battle=0, on=True, ver2=1, have=(0, 0, 0, 0)):
            m = Machine(img, {BATTLE: (battle, False)}, seg)
            s = Script().w8(REGLES + 2, 1 if on else 0).w32(0x8C2EE530, ver2).w32(P + 0x818, flags).w8(P + 0x815, cls)
            for k, v in enumerate(have):
                s.w8(T + k, v)
            s.call(sym["_ext238_traps"], P, T, 99, check).dump(T, 4)
            r, t = m.run(s)
            return (r if r < 0x80000000 else r - (1 << 32)), list(struct.pack("<I", t))
        self.assertEqual(traps(0), (0, [16, 13, 0, 11]))         # RAcast niveau 100 : 100/7+2, 100/9+2, -, 100/11+2
        self.assertEqual(traps(1, have=(16, 13, 0, 11))[0], 2)
        self.assertEqual(traps(1, have=(15, 13, 0, 11))[0], 1)
        self.assertEqual(traps(0, battle=1)[0], -1)
        self.assertEqual(traps(0, flags=0)[0], -1)
        self.assertEqual(traps(0, on=False)[0], -1)
        self.assertEqual(traps(0, ver2=0)[0], -1)

    def test_239_anti(self):
        """Dernier niveau interne sur le lanceur seul : 0 (règle GC), 1 (Ver.2)."""
        self.assertEqual(run("regle239", 3, True, lambda s: None, "ext239_seuil")[0], 0)
        self.assertEqual(run("regle239", 3, False, lambda s: None, "ext239_seuil")[0], 1)

    def test_304_verrouillage_anti(self):
        """Entrée de verrouillage d'Anti, par la vraie fonction (8C0D98CC recompilée) : portée et nombre de cibles."""
        img, seg, sym = built("regle239")
        e = extension("regle239")
        self.assertIn((0x8C0D98CC + 8, e["sym"]["_ext239_lockon_configure"]), e["hooks"])
        cur, relais = USER + 0x1C00, USER + 0x1F00
        ent = cur + 0x40 + 0xFC

        def entree(level, on, tech=16):
            m = Machine(img, {0x8C252C54: (level, False), 0x8C02B2A4: (0, False),
                              0x8C399094: (0, False)}, seg)      # niveau appris ; hors bataille ; njCos (fsca, inconnu de qemu)
            s = Script().w8(REGLES + 3, 1 if on else 0)
            code = struct.pack("<10HI", 0x4F22, 0xE000 | tech, 0x2F06, 0xD003, 0x400B, 9, 0x7F04, 0x4F26, 0x000B, 9,
                               sym["_ext239_lockon_configure"])
            for k, (v,) in enumerate(struct.iter_unpack("<I", code)):
                s.w32(relais + 4 * k, v)
            r = m.run(s.call(relais, cur, P, 1, 3, keep=False).dump(ent, 0x30))[0]
            return struct.unpack_from("<f", r, 0x2C)[0], struct.unpack_from("<h", r, 8)[0]
        self.assertEqual([entree(n, True) for n in (0, 1, 2, 4, 5, 29)],
                         [(0.0, 0), (60.0, 10), (60.0, 10), (60.0, 10), (60.0, 10), (420.0, 10)])
        self.assertEqual([entree(n, False) for n in (0, 1, 2, 5)], [(0.0, 0), (0.0, 0), (15.0, 10), (60.0, 10)])
        self.assertEqual(entree(1, True, 15), entree(1, False, 15))                          # Resta : inchangé

    def test_240_rabarta(self):
        """Champ testé par init_params : le niveau (règle GC), effect_level (Ver.2)."""
        self.assertEqual(run("regle240", 4, True, lambda s: None, "ext240_niveau", 17, 3)[0], 17)
        self.assertEqual(run("regle240", 4, False, lambda s: None, "ext240_niveau", 17, 3)[0], 3)


if __name__ == "__main__":
    unittest.main()
