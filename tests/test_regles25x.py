"""Phases 252 à 255 : règles GC 17 à 21 (ext/regles252 à 255, docs/dc/372 à 375)."""
import bisect
import csv
import functools
import json
import struct
import unittest

from common import tool

R = tool("regles250")
DEC = R.EP2 / "decomp"


def man(n):
    return json.loads((R.EP2 / "ext" / n / "core.json").read_text(encoding="utf-8"))


def src(n):
    return (R.EP2 / "ext" / n / f"{n}.cpp").read_text(encoding="utf-8")


@functools.lru_cache(None)
def refs():
    """Mot de 32 bits -> fonctions de l'image qui le portent (pool)."""
    img = DEC / "build" / "relink" / "dp_address.relink.bin"
    if not img.exists():
        return None
    d = img.read_bytes()
    f = sorted((int(x["address"], 16), int(x["size"]), x["name"]) for x in csv.DictReader(open(DEC / "symbols" / "functions.csv")))
    st = [a for a, _s, _n in f]
    out = {}
    for i in range(0, len(d) - 3, 4):
        v = struct.unpack_from("<I", d, i)[0]
        if 0x8C010000 <= v < 0x8C420000:
            a, s, n = f[bisect.bisect_right(st, 0x8C010000 + i) - 1]
            out.setdefault(v, set()).add(n if 0x8C010000 + i < a + s + 0x80 else "?")
    return out


class Base(unittest.TestCase):
    def detours(self, name, origs):
        """Fonctions recompilées de leur preuve (chaque motif trouvé une fois), détournées vers leur copie."""
        m = man(name)
        pf = {p["orig"]: p for p in m.get("proof_functions", [])}
        self.assertEqual(sorted(pf), sorted(origs))
        self.assertEqual({h["at"]: h["target"] for h in m["hooks"] if h["kind"] == "detour"},
                         {k: p["label"] for k, p in pf.items()})
        for p in pf.values():
            text = (DEC / p["proof"]).read_text()
            for e in p["edits"]:
                self.assertEqual(text.count(e["find"]), 1, e["find"])
        self.assertIn(name, R.MODULES)
        self.assertTrue((R.EP2 / "ext" / name / "include" / "regles.h").resolve() == R.HEADER.resolve())
        return pf

    def callers(self, addr, want):
        r = refs()
        if r is None:
            self.skipTest("relink absent (decomp/tools/relink.sh)")
        self.assertEqual(sorted(r.get(addr, ())), want)


class Mesetas(Base):
    def test_tas_en_bataille_seulement(self):
        pf = self.detours("regles252", ["8C023950", "8C1EF6B8"])
        self.assertIn("&& ext252_drop_meseta()) {", pf["8C023950"]["edits"][1]["replace"])
        self.assertIn("return !regle(17) || is_battle_mode();", src("regles252"))

    def test_un_seul_tas_a_la_mort(self):
        """8C023950 : un appelant ; item_make_meseta : la mort et le lâcher volontaire seulement."""
        self.callers(0x8C023950, ["player_die_and_send_6x89_6x4D"])
        self.callers(0x8C1C7A68, ["player_drop_items_on_death", "player_drop_meseta"])


class Tekker(Base):
    def test_plafond_et_grind(self):
        pf = self.detours("regles253", ["8C19D198", "8C19D2DC"])
        bon = "".join(e["replace"] for e in pf["8C19D2DC"]["edits"])
        self.assertEqual(bon.count("> cap)"), 3)
        self.assertNotIn("> 60", bon)
        self.assertIn("if (ext253_keep_grind(item))\n        return;\n    BAG_FILL_DRAW", pf["8C19D198"]["edits"][1]["replace"])
        s = src("regles253")
        self.assertIn("return regle(18) ? 100 : 60;", s)
        self.assertIn("return regle(19) && item_is_rare(item);", s)

    def test_un_seul_appelant(self):
        self.callers(0x8C19D198, ["tekker_judge_weapon"])
        self.callers(0x8C19D2DC, ["tekker_judge_weapon"])


class Antidote(Base):
    def test_cas_6_dans_la_copie_179(self):
        """Le cas 6 est dans la copie de 8C1C93B8 de la phase 179 (un seul détour pour 8C1C93B8)."""
        m = man("items176")
        p = [x for x in m["proof_functions"] if x["orig"] == "8C1C93B8"]
        self.assertEqual(len(p), 1)
        rep = "".join(e["replace"] for e in p[0]["edits"])
        self.assertIn("        case 6:\n            if (ext254_cure_refused((const char *)p, d->data1[2]))\n                f |= 1;\n", rep)
        text = (DEC / p[0]["proof"]).read_text()
        self.assertNotIn("\n        case 6:\n", text[text.index("// @addr 8C1C93B8"):text.index("// @addr 8C1C97AC")])
        s = src("regles254")
        self.assertIn("if (!regle(20) || kind > 1)", s)
        self.assertIn("*(const long *)(player + 0x2C0)", s)
        self.assertIn("state != (kind == 0 ? 15 : 16)", s)
        self.assertFalse([h for h in man("regles254")["hooks"]])


class ScapeDoll(Base):
    def test_pv_et_pt_pleins(self):
        pf = self.detours("regles255", ["8C02AD64", "8C027910"])
        rep = pf["8C02AD64"]["edits"][1]["replace"]
        self.assertIn("entity_set_hp_clamped(p, p->max_hp);\n            p->current_tp = p->max_tp;", rep)
        self.assertIn("player_revive_restore_hp(p);", rep)
        self.assertIn("return regle(21);", src("regles255"))

    def test_seule_la_poupee(self):
        """8C02AD64 n'a qu'un appelant ; 8C02C998 (les autres réanimations) n'est détournée que par la règle 29 (doc 444)."""
        self.callers(0x8C02AD64, ["LocalPlayer_death_update"])
        self.assertEqual([n for n in R.MODULES for h in man(n)["hooks"] if h["at"] == "8C02C998"], ["regles325"])


class Table(unittest.TestCase):
    def test_regles_16_a_21(self):
        used, _b = R.usages()
        self.assertEqual(sorted(k for k in used if 16 <= k < 22), [16, 17, 18, 19, 20, 21])   # 22 et suite : test_regles28x
        self.assertEqual(R.problems(), [])


if __name__ == "__main__":
    unittest.main()
