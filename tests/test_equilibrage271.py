"""Phases 271 à 273 et 326 : MST des armes, niveaux max de technique, bonus de technique des armes (ext/equilibrage271,
tools/dc/equilibrage271.py, docs/dc/391 à 393, 445). Liés seulement en --equilibrage gc."""
import functools
import json
import pathlib
import struct
import sys
import tempfile
import types
import unittest

from common import DECOMP, REPO, needs, tool
from test_code_machine import USER, Machine, Script, _run, needs_build, needs_qemu
from test_donnees_lecture import SOURCE, disque
from test_items176 import preparer

GC = REPO / "disc" / "extract" / "files"
EXT = REPO / "ext" / "equilibrage271"
ITEMS = REPO / "ext" / "items176" / "core.json"
TERRAIN = 0x8C02A980                                      # TObjPlayer_is_in_field
DEUX_BONUS = ["002300", "004f00", "005000", "005100", "005300", "005400", "005800"]
f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]
fl = lambda r: struct.unpack("<f", struct.pack("<I", r))[0]


@functools.lru_cache(None)
def mods():
    it = tool("items176")
    return it, it._load("equilibrage271"), it._load("equilibrage")


def manifest():
    return json.loads((EXT / "core.json").read_text(encoding="utf-8"))


class Manifeste(unittest.TestCase):
    def test_detours_et_motifs(self):
        """Quatre fonctions recompilées de leur preuve, chaque motif trouvé une fois, détournées vers leur copie."""
        m = manifest()
        pf = {p["orig"]: p for p in m["proof_functions"]}
        self.assertEqual(sorted(pf), ["8C0ADF80", "8C0B3C58", "8C16380C", "8C1C85FC"])
        self.assertEqual({h["at"]: h["target"] for h in m["hooks"] if h["kind"] == "detour"}, {k: p["label"] for k, p in pf.items()})
        self.assertEqual([h for h in m["hooks"] if h["kind"] != "detour" and not h["target"].startswith(("ext433_", "ext434_", "ext435_"))],
                         [{"kind": "word", "at": "8C047F98", "target": "ext326_set_attacker", "expect": "8C04AE60"}])
        for p in pf.values():
            text = (DECOMP / p["proof"]).read_text()
            for e in p["edits"]:
                self.assertEqual(text.count(e["find"]), 1, e["find"])
                text = text.replace(e["find"], e["replace"])
        self.assertIn("x->s2 += ext271_mst(item_pmt_get_stat_boost(0, i->sub, i->_x));", json.dumps(pf["8C1C85FC"]))
        self.assertIn("ext272_refused(p, d->data1[4], d->data1[2])", json.dumps(pf["8C16380C"]))
        self.assertIn("ext273_power(owner, 9, params.power)", json.dumps(pf["8C0B3C58"]))

    def test_aucun_autre_detour_sur_ces_fonctions(self):
        """Les quatre adresses ne sont détournées par aucun autre manifeste d'ext/."""
        for p in sorted((REPO / "ext").rglob("*.json")):
            if p.parent == EXT:
                continue
            t = p.read_text(encoding="utf-8", errors="replace")
            for a in ("8C1C85FC", "8C16380C", "8C0B3C58", "8C0ADF80", "8C047E80", "8C047F98", "8C0480A0"):
                self.assertNotIn(f'"at": "{a}"', t, p)

    def copie(self, src):
        _it, eq, _e = mods()
        with tempfile.TemporaryDirectory() as d:
            out = eq.items_copy(d, [REPO / "ext/regles250/core.json", src])
            self.assertEqual(out[0], REPO / "ext/regles250/core.json")
            return json.loads(pathlib.Path(out[1]).read_text(encoding="utf-8"))

    def test_copie_d_items176(self):
        """8C1C93B8 : un motif de plus (un seul détour) ; ext183_power -> ext273_power ; le curseur vers ext273."""
        man, orig = self.copie(ITEMS), json.loads(ITEMS.read_text(encoding="utf-8"))
        usage = [f for f in man["proof_functions"] if f["orig"] == "8C1C93B8"][0]
        first = [f for f in orig["proof_functions"] if f["orig"] == "8C1C93B8"][0]["edits"]
        self.assertEqual(usage["edits"][:len(first)], first)
        self.assertEqual(usage["edits"][-2:], mods()[1].USAGE_EDITS)
        text = (DECOMP / usage["proof"]).read_text()
        for e in usage["edits"]:
            self.assertEqual(text.count(e["find"]), 1, e["find"])
            text = text.replace(e["find"], e["replace"])
        self.assertNotIn("lv > 14", text[text.index("_item_test_usage_flags"):])
        self.assertEqual(len([h for h in man["hooks"] if h["at"] == "8C1C93B8"]), 1)
        self.assertNotIn("ext183_power(", json.dumps(man["proof_functions"]))
        self.assertEqual(json.dumps(man["proof_functions"]).count("ext273_power(owner"), 9)
        self.assertEqual([h["target"] for h in man["hooks"] if h["at"] == "8C0DA17C"], ["ext273_lockon_configure"])
        self.assertTrue(all(pathlib.Path(s).is_absolute() and pathlib.Path(s).exists() for s in man["sources"] + man["include"]))
        rest = lambda m: [h for h in m["hooks"] if h["at"] != "8C0DA17C"]
        self.assertEqual(rest(man), rest(orig))

    def test_copie_apres_le_rabarta(self):
        """Après la fusion du Rabarta de Lieux (regles236.merge_rabarta), la copie part de la sienne."""
        r = tool("regles236")
        keep = list(r.zone154.INCLUDES)
        try:
            with tempfile.TemporaryDirectory() as d:
                r.zone154.INCLUDES[:] = [ITEMS]
                r.merge_rabarta(d)
                src = r.zone154.INCLUDES[0]
                self.assertNotEqual(src, ITEMS)
                man = self.copie(src)
        finally:
            r.zone154.INCLUDES[:] = keep
        self.assertTrue(man["name"].endswith("+regle240+equilibrage271"))
        rab = [f for f in man["proof_functions"] if f["orig"] == "8C0B7AF0"][0]
        self.assertIn("ext240_niveau(level, effect_level)", json.dumps(rab["edits"]))
        self.assertIn("ext273_power(owner, 5, params.power)", json.dumps(rab["edits"]))

    def test_ep_rien_gc_tout(self):
        """En ep : ni manifeste ni retouche (image d'aujourd'hui). En gc : les deux, une fois."""
        _it, eq, e = mods()
        keep = e.RAW
        z = types.SimpleNamespace(INCLUDES=[], MANIFEST_EDITS=[])
        try:
            e.set_choice("ep")
            self.assertFalse(eq.configure("/nonexistent", z))
            self.assertEqual((z.INCLUDES, z.MANIFEST_EDITS), ([], []))
            e.set_choice("gc:U")
            self.assertTrue(eq.configure("/nonexistent", z))
            eq.configure("/nonexistent", z)
            self.assertEqual((z.INCLUDES, z.MANIFEST_EDITS), ([eq.CORE], [eq.items_copy]))
        finally:
            e.set_choice(keep)

    def test_branchements(self):
        z216 = (REPO / "tools/dc/zone216.py").read_text(encoding="utf-8")
        self.assertIn("    equilibrage.configure(work)                      # phase 257 : --equilibrage ep|gc|gc:LISTE\n"
                      "    equilibrage271.configure(work, zone154)", z216)
        z154 = (REPO / "tools/dc/zone154.py").read_text(encoding="utf-8")
        self.assertIn("    for edit in MANIFEST_EDITS:\n        includes = edit(work, includes)\n", z154)


class Donnees(unittest.TestCase):
    @needs(GC / "PsoV3.dol")
    def test_tables_du_dol(self):
        """eq326.cpp : coûts et bonus de classe de PsoV3.dol ; hors attaque, le GC ne donne que de la portée et Megid."""
        eq = mods()[1]
        dol = (GC / "PsoV3.dol").read_bytes()
        self.assertIn("conformes", eq.check_dol(dol))
        reste = {(c, t) for c, r in enumerate(eq.dol_class_bonus(dol)) for t, x in enumerate(r) if t >= 10 and x}
        self.assertEqual(reste, {(6, 10), (6, 13), (6, 15), (6, 16), (8, 15), (8, 16), (8, 18), (10, 10), (10, 13)})

    def test_boost_with_mst(self):
        it = mods()[0]
        self.assertEqual(it.boost_with_mst((0, 0, 0, 0), 30), (5, 0, 30, 0))
        self.assertEqual(it.boost_with_mst((3, 0, 40, 0), 30), (3, 5, 40, 30))
        self.assertEqual(it.boost_with_mst((3, 0, 40, 0), 0), (3, 0, 40, 0))
        with self.assertRaises(SystemExit):
            it.boost_with_mst((7, 11, 5, 15), 10)

    @needs(SOURCE, GC)
    def test_tables_du_gc(self):
        """Tables de eq272.cpp et eq273.cpp conformes à l'ItemPMT du GC ; les sept armes à deux bonus gardent leur MST."""
        it, eq, _e = mods()
        sys.path.insert(0, str(REPO / "tools"))
        C = it.w146.converters(REPO)
        gcd = it.w146.GcDisc(str(GC))
        raw = C["prs"].decompress(gcd.read("ItemPMT.prs"))
        gc = C["itempmt"].parse(raw, True)
        read = lambda n: disque().lire(n.rsplit("/", 1)[1])
        old, pr = read("PSO/ITEMPMT.PRS"), [read(f"PSO/TEXTENGLISH.PR{k}") for k in (2, 3)]
        code = it.loot_code_map(C, gc, old, pr, gcd.read("TextEnglish.pr2"))
        self.assertIn("24 armes à bonus de technique", eq.check(C, raw, gc, code))
        self.assertEqual(eq.max_tech(raw)[16][:2], [4, 6])                  # Anti : HUmar 5, HUnewearl 7
        common = it.common_codes(C, gc, old, pr, gcd.read("TextEnglish.pr2"))
        notes = []
        body = it.build_pmt(C, old, gc, common, notes.append)
        self.assertTrue(any(f"MST en seconde case (arme à deux bonus, phase 271) : {DEUX_BONUS}" in n for n in notes), notes)
        P = C["itempmt"]
        m = P.parse(body, False)
        sb, idx = P.blob_elements(m, "stat_boost"), P._code_index(m)
        for k in DEUX_BONUS:
            e = sb[idx[tuple(bytes.fromhex(k))]["stat_boost"]]
            self.assertEqual(e[1], 5, k)
            self.assertEqual(e[3], P._code_index(gc)[tuple(bytes.fromhex(k))]["mst"], k)
        dc = P.parse(C["prs"].decompress(old), False)
        self.assertFalse([e for e in P.blob_elements(dc, "stat_boost") if e[1] == 5])   # le disque : aucune seconde case MST


@functools.lru_cache(None)
def built():
    """ext/items176 (copie de travail retouchée) et ext/equilibrage271 liés ensemble, branchements posés."""
    _it, eq, _e = mods()
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        inc = eq.items_copy(d, [ITEMS])
        core = json.loads(ITEMS.read_text(encoding="utf-8"))
        g = {"name": "t271", "base": core["base"], "limit": core["limit"], "stub_at": core["stub_at"], "sources": [],
             "hooks": [], "include": [str(inc[0]), str(eq.CORE)]}
        (d / "all.json").write_text(json.dumps(g))
        _run(["python3", "-I", str(REPO / "tools/dc/extension.py"), str(d / "all.json"), "--out", str(d / "o")])
        o = d / "o"
        sym = {x.split()[1].lstrip("_"): int(x.split()[0], 16) for x in (o / "ext.map").read_text().splitlines()}
        pk, img = (o / "package.bin").read_bytes(), bytearray((o / "exe.bin").read_bytes())
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk)
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", img, a - 0x8C010000, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}, sym


@needs_qemu
@needs_build
class Extension(unittest.TestCase):
    def test_mst_seconde_case(self):
        """ext271_mst : la seconde case si c'est la MST (5), sinon rien ; la copie de 8C1C85FC l'ajoute à la MST."""
        img, seg, sym = built()
        b = USER + 0x100
        s = Script()
        for e in ((3, 5, 45, 55), (3, 0, 45, 0), (7, 11, 5, 15), (5, 0, 30, 0), (1, 2, 10, 10)):
            s.data(b, struct.pack("<BBHH", *e)).call(sym["ext271_mst"], b)
        s.call(sym["ext271_mst"], 0)
        self.assertEqual(Machine(img, {}, seg).run(s), [55, 0, 0, 0, 0, 0])
        # item_compute_stat_bonuses détourné : arme 00 4F 00, fiche ATP 0, bonus (3, 5, 45, 55) -> EVP +45, MST +55
        self.assertEqual(struct.unpack_from("<4HI", img, 0x8C1C85FC - 0x8C010000)[4], sym["ext271_item_compute_stat_bonuses"])
        item, pmt, boost, a, dd, x = (USER + 0x200 + 0x40 * k for k in range(6))
        m = Machine(img, {0x8C1C7BC0: (pmt, False), 0x8C158BC8: (boost, False), 0x8C021EF8: (USER, False)}, seg)
        s = Script().fill(USER, 0, 0x400).data(item, bytes([0, 0x4F, 0, 0])).data(boost, struct.pack("<BBHH", 3, 5, 45, 55))
        # relais : x et r (0) sur la pile, comme les 5e et 6e arguments
        relais = struct.pack("<12H2I", 0x4F22, 0xE000, 0x2F06, 0xD004, 0x2F06, 0xD104, 0x410B, 0x0009, 0x7F08, 0x4F26,
                             0x000B, 0x0009, x, 0x8C1C85FC)
        for k, (v,) in enumerate(struct.iter_unpack("<I", relais)):
            s.w32(USER + 0x1000 + 4 * k, v)
        r = m.run(s.call(USER + 0x1000, item, USER, a, dd).dump(x, 4).dump(dd, 2))
        self.assertEqual(struct.unpack("<hh", struct.pack("<I", r[1]))[1], 55)                  # x->s2 : MST
        self.assertEqual(struct.unpack("<h", r[2])[0], 45)                   # d->evp

    def test_niveaux_max(self):
        """ext272_refused : la table du GC pour chaque classe et chaque technique (niveau max permis, le suivant refusé)."""
        img, seg, sym = built()
        table = mods()[1].source_max_tech()
        for c in range(12):
            s = Script()
            for t in range(19):
                mx = table[t][c]
                s.call(sym["ext272_refused"], USER, t, 0 if mx == 255 else mx).call(sym["ext272_refused"], USER, t, 0 if mx == 255 else mx + 1)
            r = Machine(img, {0x8C02C320: (c, False)}, seg).run(s)
            want = [x for t in range(19) for x in ((1, 1) if table[t][c] == 255 else (0, 1))]
            self.assertEqual(r, want, c)
        r = Machine(img, {0x8C02C320: (0, False)}, seg).run(Script().call(sym["ext272_refused"], USER, 19, 0))
        self.assertEqual(r, [1])

    def test_cout_en_pt(self):
        """tech_get_level_params détournée : coût du GC aux 30 niveaux, le reste de la fiche inchangé (phase 326)."""
        img, seg, sym = built()
        self.assertEqual(struct.unpack_from("<4HI", img, 0x8C0ADF80 - 0x8C010000)[4], sym["ext326_tech_get_level_params"])
        nu = (REPO / "decomp/build/relink/dp_address.relink.bin").read_bytes()
        for t, (base, pct) in enumerate(mods()[1].source_326()[0]):
            s = Script()
            for lv in range(30):
                s.call(0x8C0ADF80, t, lv, keep=False).dump(0x8C47FCC4, 0x40)
            new, old = Machine(img, {}, seg).run(s), Machine(nu, {}, {}).run(s)
            for lv in range(30):
                a, b = new[lv], old[lv]
                if t not in (14, 17):
                    self.assertEqual(struct.unpack_from("<i", a, 0x10)[0], base + lv * pct // 100, (t, lv))
                else:
                    self.assertEqual(struct.unpack_from("<i", a, 0x10)[0], base, (t, lv))
                self.assertEqual(a[:0x10] + a[0x14:], b[:0x10] + b[0x14:], (t, lv))

    def test_bonus_de_classe(self):
        """ext326_class_gain : la table, 0 hors des techniques d'attaque et pour un monstre ; ajouté dans ext273_power."""
        img, seg, sym = built()
        gains = mods()[1].source_326()[1]
        relais = USER + 0x1F00
        code = struct.pack("<8HI", 0x4F22, 0xD003, 0x400B, 9, 0x4F26, 0xF01D, 0x000B, 0x005A, sym["ext326_class_gain"])
        for c in range(12):
            s = Script().fill(USER, 0, 0x40)
            for k, (v,) in enumerate(struct.iter_unpack("<I", code)):
                s.w32(relais + 4 * k, v)
            for t in range(19):
                s.call(relais, USER, t)
            s.w32(USER + 0x20, 4).call(relais, USER, 0)
            r = [round(fl(x), 4) for x in Machine(img, {0x8C02C320: (c, False), 0x8C021EF8: (USER, False)}, seg).run(s)]
            self.assertEqual(r, [x / 10 for x in gains[c]] + [0.0] * 10, c)

    def degats(self, img, seg, ident, mst, power, kind=1, resist=0):
        """TObjAction_receive_attack entière, cible invulnérable et sans effet : le nombre rendu est celui du coup."""
        cible, att, stats, relais = USER, USER + 0x1000, USER + 0x1E00, USER + 0x1F00
        code = struct.pack("<14HI", 0x4F22, 0x2F76, 0x2F66, 0xE600, 0xD004, 0x400B, 9, 0x7F08, 0x4F26, 0xF01D, 0x000B, 0x005A, 9, 9,
                           0x8C047E80)
        s = Script().fill(USER, 0, 0x2000)
        for k, (v,) in enumerate(struct.iter_unpack("<I", code)):
            s.w32(relais + 4 * k, v)
        s.w32(cible + 0x34, 0x2000000).w32(cible + 0x308, 2).w32(cible + 0x1CA & ~3, resist << 16)
        s.w32(att + 0x20, ident).w32(att + 0x184, stats).w32(stats, (mst & 0xFFFF) << 16)
        r = Machine(img, {}, seg).run(s.call(relais, cible, att, kind, f32(power)))
        return fl(r[0])

    def test_mst_entiere_d_un_joueur(self):
        """Dégâts : puissance + MST pour un joueur (identifiant < 12, comme GC 80013194), + MST / 2 pour un monstre."""
        img, seg, _sym = built()
        nu = (REPO / "decomp/build/relink/dp_address.relink.bin").read_bytes()
        for ident, mst, voulu in ((0, 400, 0.2 * 500), (3, 400, 100.0), (11, 400, 100.0), (12, 400, 60.0), (0x1000, 400, 60.0),
                                  (0, -5, 20.0), (0x1000, 0, 20.0)):
            self.assertAlmostEqual(self.degats(img, seg, ident, mst, 100.0), voulu, 3, (ident, mst))
            self.assertAlmostEqual(self.degats(nu, {}, ident, mst, 100.0), 20.0 + max(mst, 0) * 0.1, 3, (ident, mst))
        self.assertAlmostEqual(self.degats(img, seg, 0, 400, 100.0, resist=50), 50.0, 3)

    def puissance(self, arme, merge, tech, pid=0, classe=0):
        img, seg, sym = built()
        joueur, stats, relais = USER, USER + 0x1E00, USER + 0x1F00
        s = Script()
        o = preparer(s, (3, 0, 0, 0, 0), [(6, arme)] if arme else [], 1)
        s.w32(joueur + 0x20, pid).w32(joueur + 0x184, stats).w32(stats, 400 << 16)
        if merge:
            sh = o + 0x180 * 2
            s.w32(sh + 0x18, USER + 0x1000).w32(sh + 0x138, merge).w32(sh + 0x13C, joueur)
            s.call(sym["ext183_setup"], sh, keep=False).w32(joueur + 0xBCC + 8, sh)
        code = struct.pack("<10HI", 0x4F22, 0x465A, 0xF40D, 0xD003, 0x400B, 9, 0x4F26, 0xF01D, 0x000B, 0x005A, sym["ext273_power"])
        for k, (v,) in enumerate(struct.iter_unpack("<I", code)):
            s.w32(relais + 4 * k, v)
        m = Machine(img, {0x8C021EF8: (joueur, False), 0x8C02C320: (classe, False)}, seg)
        return fl(m.run(s.call(relais, joueur, tech, f32(100.0)))[0])

    def test_gain_de_l_arme(self):
        """Puissance x : 100 + (100 + 400) x gain ; l'arme et le MERGE s'ajoutent, comme GC 8022BE64."""
        agni, bridge, nei = (0, 0x0C, 0x04, 0, 0), (0, 0x0B, 0x07, 0, 0), (0, 0x0D, 0x04, 0, 0)
        cas = [(agni, 0, 0, 200.0), (agni, 0, 2, 200.0), (agni, 0, 3, 100.0), (bridge, 0, 9, 200.0), (bridge, 0, 18, 600.0),
               (nei, 0, 6, 200.0), (nei, 0, 7, 100.0), (None, 0, 0, 100.0), ((0, 0x0C, 0x03, 0, 0), 0, 0, 100.0),
               ((1, 0x0C, 0x04, 0, 0), 0, 0, 100.0), (agni, 0x44, 0, 350.0), (None, 0x44, 0, 250.0), (agni, 0x44, 1, 200.0)]
        for arme, merge, tech, voulu in cas:
            self.assertAlmostEqual(self.puissance(arme, merge, tech), voulu, 3, (arme, merge, tech))
        self.assertEqual(self.puissance(agni, 0, 0, pid=4), 100.0)          # un monstre : rien
        for arme, tech, classe, voulu in ((None, 0, 8, 250.0), (None, 9, 6, 350.0), (agni, 0, 8, 350.0), (None, 1, 8, 100.0)):
            self.assertAlmostEqual(self.puissance(arme, 0, tech, classe=classe), voulu, 3, (tech, classe))   # phase 326

    def cas_433(self, s, arme, classe, r39, r42):
        """Joueur 0 avec cette arme, règles 39 et 42."""
        preparer(s, (3, 0, 0, 0, 0), [(6, arme)] if arme else [], 1)
        return s.w8(0x8C2B7D40 + 39, r39).w8(0x8C2B7D40 + 42, r42)

    RAYON = (((None, 0, 1, 1), 15, 60.0), ((None, 6, 1, 1), 15, 120.0), ((None, 6, 1, 0), 15, 60.0), ((None, 8, 1, 1), 16, 120.0),
             ((None, 8, 1, 1), 13, 60.0), ((None, 10, 1, 1), 10, 120.0), ((None, 10, 1, 1), 15, 60.0),
             (((0, 0x3A, 0, 0, 0), 0, 1, 1), 15, 120.0), (((0, 0x3A, 0, 0, 0), 6, 1, 1), 15, 180.0), (((0, 0x58, 0, 0, 0), 0, 1, 0), 13, 120.0))

    def test_rayon(self):
        """Règles 39 et 42 : 60 x (1 + arme + classe), à tous les niveaux, dans la technique (+0x80) et dans le curseur."""
        img, seg, sym = built()
        joueur, tec, curseur, relais = USER, USER + 0x1A00, USER + 0x1C00, USER + 0x1F00
        for (arme, classe, r39, r42), tech, voulu in self.RAYON:
            for online in (0, 1):
                m = Machine(img, {0x8C021EF8: (joueur, False), 0x8C02C320: (classe, False), 0x8C034CE4: (online, False), 0x8C0D98CC: (0, False)}, seg)
                fn = sym[{10: "ext433_deband_init", 13: "ext433_shifta_init", 15: "ext433_resta_init", 16: "ext433_anti_init"}[tech]]
                for level in (0, 29):
                    s = self.cas_433(Script(), arme, classe, r39, r42)
                    s.fill(tec, 0, 0x100).w32(tec + 0x20, joueur).w32(tec + 0xBC, level << 16 | level).w32(tec + 0x80, f32(7.0))
                    r = fl(m.run(s.call(fn, tec, keep=False).dump(tec + 0x80, 4))[0])
                    if online:
                        self.assertNotEqual(r, voulu)
                    else:
                        self.assertAlmostEqual(r, voulu, 3, (arme, classe, tech, level))
                s = self.cas_433(Script(), arme, classe, r39, r42)
                s.w32(curseur + 0x40 + 2 * 0xFC + 0x2C, f32(481.0)).w32(curseur + 0x40 + 2 * 0xFC + 0x40, f32(5.0))
                for k, (v,) in enumerate(struct.iter_unpack("<I", struct.pack("<10HI", 0x4F22, 0xE000 | tech, 0x2F06, 0xD003, 0x400B,
                                                                              9, 0x7F04, 0x4F26, 0x000B, 9, sym["ext273_lockon_configure"]))):
                    s.w32(relais + 4 * k, v)
                r = fl(m.run(s.call(relais, curseur, joueur, 2, 3, keep=False).dump(curseur + 0x40 + 2 * 0xFC + 0x2C, 4))[0])
                self.assertAlmostEqual(r, 481.0 * (2 if arme else 1) - (5.0 if arme else 0) if online else 5.0 + voulu, 3, (arme, classe, tech, online))

    def test_branchements_433(self):
        """Les sept constructeurs des quatre techniques passent par ext433 ; l'exécutable du disque garde les siens."""
        img, _seg, sym = built()
        for h in manifest()["hooks"]:
            if h["target"].startswith("ext433_"):
                self.assertEqual(struct.unpack_from("<I", img, int(h["at"], 16) - 0x8C010000)[0], sym[h["target"]])

    def megid(self, regle, online=0, classe=0, arme=None, owner=0, cible=0x1000, kind=0, deja=0):
        """Une cible touchée par la vraie TTecMegid_on_hit_target. Rend (Megid détruite, cibles comptées, coups portés)."""
        from test_code_machine import LOG, log_entries
        img, seg, sym = built()
        joueur, tec, p, vt = USER, USER + 0x1A00, USER + 0x2000, USER + 0x2800
        HIT = 0x8C04AE60                                 # une fonction du jeu, remplacée : le coup reçu par la cible
        stubs = {0x8C021EF8: (joueur, False), 0x8C02C320: (classe, False), 0x8C034CE4: (online, False), 0x8C05FF54: (0, False), HIT: (0, False)}
        s = Script()
        preparer(s, (3, 0, 0, 0, 0), [(6, arme)] if arme else [], 1)
        s.fill(tec, 0, 0x200).fill(p, 0, 0x400).w8(0x8C2B7D40 + 41, regle)
        s.w32(tec + 0x20, joueur).w32(tec + 0xD0, owner).w32(tec + 0x150, cible if deja else 0xFFFF).w32(tec + 0x190, deja)
        s.w32(p + 0x18, vt).w32(p + 0x20, cible).w32(p + 0x308, kind).w32(vt + 0x6C, HIT)
        fn = struct.unpack_from("<I", img, 0x8C2715A8 - 0x8C010000)[0]
        self.assertEqual(fn, sym["ext434_megid_hit"])
        flags, n, log = Machine(img, stubs, seg).run(s.call(fn, tec, p, keep=False).dump(tec + 4, 4).dump(tec + 0x190, 4).dump(LOG, 0x100))
        return flags & 1, n, sum(list(stubs)[e[0]] == HIT for e in log_entries(log))

    def test_megid(self):
        """Règle 41 : la première cible touchée arrête Megid ; le coup est porté."""
        self.assertEqual(self.megid(1), (1, 1, 1))
        self.assertEqual(self.megid(0), (0, 1, 1))
        self.assertEqual(self.megid(1, online=1), (0, 1, 1))
        self.assertEqual(self.megid(1, classe=8), (0, 1, 1))                         # FOnewearl
        for arme in ((0, 0x0B, 0x07, 0, 0), (0, 0x57, 0, 0, 0)):                     # DARK BRIDGE, DEMONIC FORK
            self.assertEqual(self.megid(1, arme=arme), (0, 1, 1), arme)
        self.assertEqual(self.megid(1, arme=(0, 0x0C, 0x04, 0, 0)), (1, 1, 1))       # sceptre sans gain de Megid
        self.assertEqual(self.megid(1, owner=0x1000), (0, 1, 1))                     # Megid d'un monstre
        self.assertEqual(self.megid(1, cible=2, kind=3), (0, 1, 0))                  # PNJ allié : pas touché, elle continue
        self.assertEqual(self.megid(1, deja=1), (0, 1, 0))                           # cible déjà touchée

    def lance(self, classe, tech, regle, online=0, kind=1, niveau=9):
        """La vraie player_tech_cast_conditions_met (8C1ECE98) : technique apprise au niveau 10, assez de PT, sur le terrain."""
        img, seg, sym = built()
        p = USER
        stubs = {0x8C02C320: (classe, False), 0x8C034CE4: (online, False), TERRAIN: (1, False), 0x8C029430: (1, False)}
        s = Script().fill(p, 0, 0x900).w8(0x8C2B7D40 + 43, regle).w32(p + 0x308, kind).w32(p + 0x310, 0x11E).w32(p + 0x330, 900 << 16 | 900)
        s.w8(p + 0x3BC, 29)
        for t in range(19):
            s.w8(p + 0x3BC + 0x48 + t, niveau & 0xFF)
        r = Machine(img, stubs, seg).run(s.call(0x8C1ECE98, p, tech).dump(p + 0x3BC, 0x5C))
        self.assertEqual(r[1][0x48:0x5B], bytes([niveau & 0xFF]) * 19)               # la fiche ne change pas
        return r[0]

    def test_techniques_interdites(self):
        """Règle 43 : la table du GC, pour les douze classes et les dix-neuf techniques."""
        refus = [[c for c, v in enumerate(r) if v == 255] for r in mods()[1].source_max_tech()]
        self.assertEqual(refus[13], [0, 2, 4, 5, 9])                                 # Shifta : HUmar et androïdes
        for tech in range(19):
            for classe in range(12):
                self.assertEqual(self.lance(classe, tech, 1), int(classe not in refus[tech]), (tech, classe))
        for tech in (9, 13, 18):
            self.assertEqual([self.lance(0, tech, 0), self.lance(0, tech, 1, online=1), self.lance(0, tech, 1, kind=3)], [1, 1, 1])
        self.assertEqual(self.lance(6, 0, 1, niveau=-1), 0)                          # pas apprise

    def test_absentes_en_ep(self):
        """Règles 39, 41, 42 et 43 : dans ext/equilibrage271 seulement, que --equilibrage ep ne lie pas (configure rend False)."""
        used, bad = tool("regles250").usages()
        self.assertEqual(bad, [])
        for n in (39, 41, 42, 43):
            self.assertEqual({str(pathlib.Path(f).parent) for f in used[n]}, {"ext/equilibrage271"}, n)
        _it, eq, e = mods()
        z = types.SimpleNamespace(INCLUDES=[], MANIFEST_EDITS=[])
        avant = e.RAW
        try:
            e.set_choice("ep")
            self.assertFalse(eq.configure(None, z))
        finally:
            e.set_choice(avant)
        self.assertEqual((z.INCLUDES, z.MANIFEST_EDITS), ([], []))
        self.assertNotIn("equilibrage271", " ".join(tool("regles250").MODULES))

    def test_unites_intactes(self):
        """TItemProUnit relit le niveau pour l'écrire dans la fiche : ses deux lectures restent celles du jeu."""
        img, _seg, sym = built()
        w = lambda a: struct.unpack_from("<I", img, a - 0x8C010000)[0]
        self.assertEqual([w(a) for a in (0x8C17BAD8, 0x8C17BBB4)], [0x8C252C54] * 2)
        self.assertEqual([w(a) for a in (0x8C1ACD14, 0x8C0DB200, 0x8C1ECF6C)], [sym["ext435_technique_level"]] * 3)

    def test_curseur(self):
        """Portée de Resta : 200 + 195 x gain (Madam's Parasol 1,0 ; avec le RESTA MERGE 2,0)."""
        img, seg, sym = built()
        self.assertEqual(struct.unpack_from("<I", img, 0x8C0DA17C - 0x8C010000)[0], sym["ext273_lockon_configure"])
        joueur, curseur, relais = USER, USER + 0x1C00, USER + 0x1F00
        m = Machine(img, {0x8C021EF8: (joueur, False), 0x8C0D98CC: (0, False)}, seg)
        for arme, merge, tech, voulu in (((0, 0x3A, 0, 0, 0), 0, 15, 395.0), ((0, 0x3A, 0, 0, 0), 0x3F, 15, 590.0),
                                         ((0, 0x3A, 0, 0, 0), 0, 13, 200.0), ((0, 0x58, 0, 0, 0), 0, 13, 395.0), (None, 0, 15, 200.0)):
            s = Script()
            o = preparer(s, (3, 0, 0, 0, 0), [(6, arme)] if arme else [], 1)
            if merge:
                sh = o + 0x180 * 2
                s.w32(sh + 0x18, USER + 0x1000).w32(sh + 0x138, merge).w32(sh + 0x13C, joueur)
                s.call(sym["ext183_setup"], sh, keep=False).w32(joueur + 0xBCC + 12, sh)
            s.w32(curseur + 0x40 + 2 * 0xFC + 0x2C, f32(200.0)).w32(curseur + 0x40 + 2 * 0xFC + 0x40, f32(5.0))
            for k, (v,) in enumerate(struct.iter_unpack("<I", struct.pack("<10HI", 0x4F22, 0xE000 | tech, 0x2F06, 0xD003, 0x400B,
                                                                          9, 0x7F04, 0x4F26, 0x000B, 9, sym["ext273_lockon_configure"]))):
                s.w32(relais + 4 * k, v)
            r, = m.run(s.call(relais, curseur, joueur, 2, 3, keep=False).dump(curseur + 0x40 + 2 * 0xFC + 0x2C, 4))
            self.assertEqual(fl(r), voulu, (arme, merge, tech))


if __name__ == "__main__":
    unittest.main()
