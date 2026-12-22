"""Phases 288 à 291 : règles GC 22 à 27, règles mineures des objets (ext/regles288 à 291, docs/dc/400 à 403).

Deux sortes de tests : la forme (fonctions recompilées de leur preuve, détours, appelants) et le comportement (les
fonctions de l'extension exécutées sous qemu-sh4, règle à 1 puis à 0, appelés remplacés par des talons)."""
import functools
import struct
import subprocess
import unittest

from common import BASE, REPO, TOOLS
from test_code_machine import LOG, USER, WORK_B, Machine, Script, log_entries, needs_build
from test_regles25x import Base, R, man, src

BLOC = 0x8C2B7D40
DIFF = 0x8C480EC0
ADD_HP, ADD_TP = 0x8C04AAFC, 0x8C04AC08
RAND, GRIND, BONUS, UNID = 0x8C219CC8, 0x8C21943C, 0x8C219488, 0x8C219594
NOT_CHAL, RARE, PRICE = 0x8C21A2D4, 0x8C1C8564, 0x8C1C8370
OBJ, OWNER, ITEM, TAB = USER, USER + 0x1000, USER + 0x2000, USER + 0x3000


@functools.lru_cache(None)
def ext(name):
    """Extension du seul module ext/NAME (core.json) : (exécutable branché, segments, symboles)."""
    out = WORK_B / name
    r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(REPO / "ext" / name / "core.json"),
                        "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:])
    sym = {l.split()[1].lstrip("_"): int(l.split()[0], 16) for l in (out / "ext.map").read_text().splitlines()
           if not l.endswith("(jeu)")}
    pk = (out / "package.bin").read_bytes()
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    img = bytearray((out / "exe.bin").read_bytes())
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}, sym


def machine(name, stubs=None):
    img, extra, sym = ext(name)
    return Machine(img, stubs, extra), sym


def s16(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


# ---- forme ---------------------------------------------------------------------------------------------------
class Soins(Base):
    def test_deux_fonctions(self):
        pf = self.detours("regles288", ["8C2584D8", "8C258958"])
        for orig, call, fn in (("8C2584D8", "ext288_hp", "FUN_8c04aafc"), ("8C258958", "ext288_tp", "FUN_8c04ac08")):
            self.assertIn(f"long n = {call}(k, f_0140);\n    if (k != 2 && n >= 0) {{\n        {fn}(owner, n);",
                          pf[orig]["edits"][1]["replace"])
        s = src("regles288")
        self.assertIn("return (short)(a + (short)difficulty * (short)(a >> 1));", s)
        self.assertIn("return (short)(a + (short)difficulty * (k == 0 ? 25 : 50));", s)
        self.assertEqual(s.count("if (!regle(22))"), 2)


class RaresTrouves(Base):
    def test_grind_et_identification(self):
        pf = self.detours("regles289", ["8C219200", "8C219594"])
        self.assertIn("if (ext289_rare_grind())\n                    item_drop_generate_weapon_grind(",
                      pf["8C219200"]["edits"][1]["replace"])
        self.assertIn("if (item[1] > 12 || ext289_rare_unidentified())", pf["8C219594"]["edits"][1]["replace"])
        s = src("regles289")
        self.assertIn("return !regle(23);", s)
        self.assertIn("return regle(24);", s)

    def test_appelants(self):
        """8C219200 : coffres et ennemis (les copies de l'extension passent par l'adresse) ; 8C219594 : rares et
        armes communes."""
        self.callers(0x8C219200, ["item_drop_generate_box_item", "item_drop_generate_enemy_item"])
        self.callers(0x8C219594, ["item_drop_create_rare_item", "item_drop_generate_weapon"])


class Prix(Base):
    def test_vente_seule(self):
        pf = self.detours("regles290", ["8C164128"])
        self.assertEqual(pf["8C164128"]["edits"][1]["replace"], "        return ext290_sale_price(&item);\n")
        s = src("regles290")
        self.assertIn("if (regle(25)) {", s)
        self.assertNotIn("8C1C8370", [h["at"] for n in R.MODULES + ["items176"] for h in man(n)["hooks"]])

    def test_appelants(self):
        """8C164128 n'est appelée que par la liste de vente ; 8C1C8370 sert aussi aux trois listes d'achat."""
        self.callers(0x8C164128, ["TShopEquipmentSellWindow_build_list"])
        self.callers(0x8C1C8370, ["TShopArmorListWindow_build_list", "TShopEquipmentListWindow_build_list",
                                  "TShopItemListWindow_build_list", "entity_item_get_price", "item_object_compute_price"])


class Mags(Base):
    def test_deux_fonctions(self):
        pf = self.detours("regles291", ["8C07DD04", "8C07E398"])
        self.assertIn("if (m->invincibility_frames > cap)\n        m->invincibility_frames = cap;",
                      pf["8C07DD04"]["edits"][1]["replace"])
        self.assertIn("long low = ext291_low_hp(m, hp, max_hp);\n        if (hp > 0) {\n            if (low) {",
                      pf["8C07E398"]["edits"][1]["replace"])
        s = src("regles291")
        self.assertIn("return regle(26) ? 900 : 0x7FFFFFFF;", s)
        self.assertIn("return hp * 10 < max_hp && max_hp <= hit * 5;", s)
        self.assertIn("return max_hp / hp > 10;", s)

    def test_appelants(self):
        self.callers(0x8C07DD04, ["mag_effect_invincibility"])
        self.callers(0x8C07E398, ["TItemMag_update_equipped"])


class Table(unittest.TestCase):
    def test_regles_22_a_27(self):
        used, _b = R.usages()
        self.assertEqual(sorted(k for k in used if 22 <= k < 32), [22, 23, 24, 25, 26, 27])
        for k in range(22, 28):
            self.assertTrue(R.table()[k]["etat"].startswith("faite"), k)
        self.assertEqual(R.problems(), [])


# ---- comportement, sous qemu-sh4 ---------------------------------------------------------------------------------
@needs_build
class SoinsQemu(unittest.TestCase):
    def soin(self, name, label, fn, kmax_off, regle, diff, k, a):
        m, sym = machine(name, {fn: (0, False)})
        s = (Script().w8(BLOC + 22, regle).w32(DIFF, diff).fill(OBJ, 0, 0x200).fill(OWNER, 0, 0x200)
             .w8(OBJ + 0x138, k).w32(OBJ + 0x13C, OWNER).w8(OBJ + 0x140, a)
             .data(OWNER + kmax_off, struct.pack("<h", 1234)).clear_log()
             .call(sym[label], OBJ, keep=False).dump(LOG, 64))
        log = log_entries(m.run(s)[0])
        self.assertEqual(len(log), 1)
        self.assertEqual(log[0][1], OWNER)
        return s16(log[0][2])

    def test_pv(self):
        """Monomate 80 et Dimate 200 (fiches du GC) : a + d * (a >> 1) ; Trimate : PV max. Sans la règle : Ver.2."""
        for d in range(4):
            self.assertEqual(self.soin("regles288", "ext288_hp_use", ADD_HP, 0x198, 1, d, 0, 80), 80 + d * 40)
            self.assertEqual(self.soin("regles288", "ext288_hp_use", ADD_HP, 0x198, 1, d, 1, 200), 200 + d * 100)
            self.assertEqual(self.soin("regles288", "ext288_hp_use", ADD_HP, 0x198, 1, d, 2, 200), 1234)
            self.assertEqual(self.soin("regles288", "ext288_hp_use", ADD_HP, 0x198, 0, d, 0, 70), 200 if d == 3 else 70)
            self.assertEqual(self.soin("regles288", "ext288_hp_use", ADD_HP, 0x198, 0, d, 1, 200), 400 if d == 3 else 200)

    def test_pt(self):
        """Monofluid a + 25 d, Difluid a + 50 d ; Trifluid : PT max. Sans la règle : Ver.2 (150 / 350 en Ultimate)."""
        for d in range(4):
            self.assertEqual(self.soin("regles288", "ext288_tp_use", ADD_TP, 0x19A, 1, d, 0, 75), 75 + 25 * d)
            self.assertEqual(self.soin("regles288", "ext288_tp_use", ADD_TP, 0x19A, 1, d, 1, 200), 200 + 50 * d)
            self.assertEqual(self.soin("regles288", "ext288_tp_use", ADD_TP, 0x19A, 1, d, 2, 200), 1234)
            self.assertEqual(self.soin("regles288", "ext288_tp_use", ADD_TP, 0x19A, 0, d, 0, 70), 150 if d == 3 else 70)
            self.assertEqual(self.soin("regles288", "ext288_tp_use", ADD_TP, 0x19A, 0, d, 1, 200), 350 if d == 3 else 200)


@needs_build
class RaresQemu(unittest.TestCase):
    def test_pas_de_grind(self):
        """Arme rare : règle à 1, ni tirage ni grind (tirages : le rare, puis les %) ; à 0, tirage et grind d'abord."""
        stubs = {RAND: (0, False), GRIND: (0, False), BONUS: (0, False), UNID: (0, False)}
        for regle, want in ((1, [RAND, RAND, BONUS, UNID]), (0, [RAND, RAND, GRIND, RAND, BONUS, UNID])):
            m, sym = machine("regles289", stubs)
            s = (Script().w8(BLOC + 23, regle).fill(ITEM, 0, 0x40).data(TAB, bytes([0xFF, 0, 5, 0])).clear_log()
                 .call(sym["ext289_create_rare_item"], OBJ, TAB, ITEM).dump(LOG, 256).dump(ITEM, 8))
            r, raw, item = m.run(s)
            self.assertEqual(r, 1)
            self.assertEqual(item[:3], bytes([0, 5, 0]))
            self.assertEqual([list(stubs)[e[0]] for e in log_entries(raw)], want, regle)

    def test_non_identifiee(self):
        """Arme rare d'un groupe de 1 à 12 : bit 0x80 de data1[4] avec la règle ; groupe 13 : toujours."""
        for regle, group, want in ((1, 5, 0x80), (0, 5, 0), (0, 13, 0x80), (1, 13, 0x80)):
            m, sym = machine("regles289", {NOT_CHAL: (1, False), RARE: (1, False)})
            s = (Script().w8(BLOC + 24, regle).fill(ITEM, 0, 0x40).data(ITEM, bytes([0, group, 0]))
                 .call(sym["ext289_set_unidentified_flag"], OBJ, ITEM, keep=False).dump(ITEM, 8))
            self.assertEqual(m.run(s)[0][4], want, (regle, group))


@needs_build
class PrixQemu(unittest.TestCase):
    def test_prix_de_vente(self):
        """Règle à 1 : non identifiée 8, rare 80 (armes, armures, boucliers, unités) ; le reste et la règle à 0 : prix
        de 8C1C8370."""
        cases = [((0, 5, 0, 0, 0x80), 0, 1, 8), ((0, 5, 0, 0, 0), 1, 1, 80), ((1, 2, 0, 0, 0), 1, 1, 80),
                 ((1, 3, 0, 0, 0), 1, 1, 80), ((0, 5, 0, 0, 0), 0, 1, 5000), ((2, 5, 0, 0, 0), 1, 1, 5000),
                 ((3, 0, 0, 0, 0), 1, 1, 5000), ((0, 5, 0, 0, 0x80), 1, 0, 5000), ((0, 5, 0, 0, 0), 1, 0, 5000)]
        for data, rare, regle, want in cases:
            m, sym = machine("regles290", {PRICE: (5000, False), RARE: (rare, False)})
            s = (Script().w8(BLOC + 25, regle).fill(ITEM, 0, 0x40).data(ITEM, bytes(data))
                 .call(sym["ext290_sale_price"], ITEM))
            self.assertEqual(m.run(s)[0], want, (data, rare, regle))


@needs_build
class MagsQemu(unittest.TestCase):
    def test_invincibilite(self):
        for regle, sync, iq, want in ((1, 120, 200, 900), (0, 120, 200, 4380), (1, 0, 0, 900), (0, 0, 0, 1200)):
            m, sym = machine("regles291")
            s = (Script().w8(BLOC + 26, regle).fill(OBJ, 0, 0x240).data(OBJ + 0x1E4, struct.pack("<hh", iq, sync))
                 .call(sym["ext291_invincibility_start"], OBJ, keep=False).dump(OBJ + 0x21C, 4))
            self.assertEqual(m.run(s)[0], want, (regle, sync, iq))      # relevé de 4 octets : un mot

    def test_pv_bas(self):
        """Suite de PV (PV max 1000) : règle à 1, PV < 100 et baisse >= 200 depuis le passage précédent ; à 0, 1000 / PV
        > 10. Une case par mag : un autre mag ne compte pas."""
        seq = [(OBJ, 1000), (OBJ, 50), (OBJ, 50), (OBJ, 300), (OBJ, 99), (OBJ, 95), (OBJ + 8, 40), (OBJ, 0),
               (OBJ, 91), (OBJ, 90)]
        want = {1: [0, 1, 0, 0, 1, 0, 0, 0, 0, 0], 0: [0, 1, 1, 0, 0, 0, 1, 0, 0, 1]}
        for regle in (1, 0):
            m, sym = machine("regles291")
            s = Script().w8(BLOC + 27, regle)
            for mag, hp in seq:
                s.call(sym["ext291_low_hp"], mag, hp, 1000)
            self.assertEqual(m.run(s), want[regle], regle)


if __name__ == "__main__":
    unittest.main()
