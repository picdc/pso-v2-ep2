"""Phase 276 : fiches, portées et variante 0 des armes de rang S du GC (tools/dc/srank276.py, ext/srank276, docs/dc/397)."""
import functools
import json
import pathlib
import struct
import sys
import tempfile
import unittest

from common import DECOMP, REPO, needs, tool
from test_code_machine import USER, Machine, Script, _run, needs_build, needs_qemu
from test_donnees_lecture import SOURCE, disque

GC = REPO / "disc" / "extract" / "files"
CORE = REPO / "ext" / "srank276" / "core.json"
PMT_ROOT = 0x8C4EB5A4
GET_WEAPON, STAT_BOOST, RANGE = 0x8C158550, 0x8C158BC8, 0x8C1585BC


@functools.lru_cache(None)
def built():
    """ext/srank276 lié seul, branchements posés."""
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        _run(["python3", "-I", str(REPO / "tools/dc/extension.py"), str(CORE), "--out", str(d / "o")])
        o = d / "o"
        sym = {x.split()[1].lstrip("_"): int(x.split()[0], 16) for x in (o / "ext.map").read_text().splitlines()}
        pk, img = (o / "package.bin").read_bytes(), bytearray((o / "exe.bin").read_bytes())
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk)
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", img, a - 0x8C010000, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}, sym


class Manifeste(unittest.TestCase):
    def test_copies(self):
        """Trois copies de unit_8C15838C.cpp, chaque motif trouvé une fois, détournées ; aucun autre manifeste ne les vise."""
        m = json.loads(CORE.read_text(encoding="utf-8"))
        self.assertEqual(sorted(p["orig"] for p in m["proof_functions"]), ["8C158550", "8C1585BC", "8C158BC8"])
        self.assertEqual({h["at"]: h["target"] for h in m["hooks"]}, {p["orig"]: p["label"] for p in m["proof_functions"]})
        for p in m["proof_functions"]:
            text = (DECOMP / p["proof"]).read_text()
            for e in p["edits"]:
                self.assertEqual(text.count(e["find"]), 1, e["find"])
                text = text.replace(e["find"], e["replace"])
        for p in sorted((REPO / "ext").rglob("*.json")):
            if p != CORE:
                t = p.read_text(encoding="utf-8", errors="replace")
                for a in ("8C158550", "8C158BC8", "8C1585BC"):
                    self.assertNotIn(f'"at": "{a}"', t, p)

    def test_liste(self):
        s = tool("srank276")
        self.assertEqual([(c, g) for c, _v, g, _k in s.WEAPONS], list(zip(range(0xA5, 0xAA), range(0x89, 0x8E))))
        it = tool("items176")
        self.assertEqual([it.ids()[(0, g, 0)] for g in range(0x89, 0x8E)], list(range(0x338, 0x33D)))


@needs_qemu
@needs_build
class Copies(unittest.TestCase):
    def pmt(self, s, root):
        """Faux ItemPMT : 0x8F groupes de 2 fiches de 24 octets ; bonus de la fiche = 1 + 2 x groupe + variante."""
        tables, fiches, boosts, ranges = root + 0x40, root + 0x800, root + 0x3000, root + 0x3800
        s.w32(PMT_ROOT, root).w32(root + 4, tables).w32(root + 0x3C, boosts).w32(root + 0x20, ranges)
        for g in range(0x8F):
            s.w32(tables + 8 * g, 2).w32(tables + 8 * g + 4, fiches + 48 * g)
            for v in range(2):
                s.w8(fiches + 48 * g + 24 * v + 20, (1 + 2 * g + v) & 0xFF)
        return fiches, boosts, ranges

    def test_variante_0(self):
        """Rang S (0x70..0x8D) : variante ramenée à 0 ; autres groupes : variante lue, « ???? » (0x8E) au-delà."""
        img, seg, _sym = built()
        root = USER + 0x8000
        s = Script()
        fiches, boosts, _r = self.pmt(s, root)
        cas = [(0x01, 1), (0x01, 5), (0x6F, 1), (0x70, 1), (0x70, 16), (0x88, 3), (0x89, 7), (0x8D, 16), (0x8E, 0), (0x8F, 0)]
        for g, v in cas:
            s.call(GET_WEAPON, g, v)
        for g, v in ((0x8A, 9), (0x01, 1)):
            s.call(STAT_BOOST, 0, g, v)
        r = Machine(img, {}, seg).run(s)
        want = [fiches + 48 * 1 + 24, fiches + 48 * 0x8E, fiches + 48 * 0x6F + 24, fiches + 48 * 0x70, fiches + 48 * 0x70,
                fiches + 48 * 0x88, fiches + 48 * 0x89, fiches + 48 * 0x8D, fiches + 48 * 0x8E, fiches + 48 * 0x8E]
        self.assertEqual(r[:10], want)
        self.assertEqual(r[10:], [boosts + 6 * ((1 + 2 * 0x8A) & 0xFF), boosts + 6 * (1 + 2 * 1 + 1)])

    def test_portees(self):
        """Groupes 0x89..0x8D : portées 143..147 ; 0x88 : la sienne (mode 0)."""
        img, seg, _sym = built()
        root = USER + 0x8000
        s = Script()
        _f, _b, ranges = self.pmt(s, root)
        for k, g in enumerate((0x88, 0x89, 0x8B, 0x8D)):
            it = USER + 0x400 * (k + 1)
            s.fill(it, 0, 0x140).w8(it + 0x136, g).call(RANGE, it, 0)
        r = Machine(img, {}, seg).run(s)
        self.assertEqual(r, [ranges + 20 * 0x88, ranges + 20 * 143, ranges + 20 * 145, ranges + 20 * 147])

    def test_portees_420(self):
        """Phase 420 : armes portées, leur ligne du GC ; arme du DC, son groupe ; GAL WIND, portée à part au spécial, une fois identifiée."""
        img, seg, _sym = built()
        for identifiee in (0, 1):
            s = Script()
            _f, _b, ranges = self.pmt(s, USER + 0x8000)
            cas = ((7, 8, 0, 152), (7, 13, 2, 163), (5, 8, 0, 153), (5, 0, 0, 5), (3, 13, 0, 151), (0x1F, 0, 2, 137),
                   (5, 25, 0, 158), (5, 25, 2, 137 if identifiee else 158))
            for g, v, mode, _r in cas:
                it = USER + 0x400
                s.fill(it, 0, 0x140).w32(it + 0x18, 0x8C26EF54).w8(it + 0x136, g).w8(it + 0x138, v).call(RANGE, it, mode)
            r = Machine(img, {0x8C077440: (identifiee, False)}, seg).run(s)
            self.assertEqual([(x - ranges) // 20 for x in r], [c[3] for c in cas])


@needs(SOURCE, GC)
class Pmt(unittest.TestCase):
    def test_fiches_du_gc(self):
        """ItemPMT construit (ep) : une fiche par groupe, classe et photon du GC, id à la fin, 12 étoiles ; portées du GC."""
        it = tool("items176")
        sys.path.insert(0, str(REPO / "tools"))
        C = it.w146.converters(REPO)
        P = C["itempmt"]
        gc = P.parse(C["prs"].decompress(it.w146.GcDisc(str(GC)).read("ItemPMT.prs")), True)
        old = disque().lire("ITEMPMT.PRS")
        body = it.build_pmt(C, old, gc, None, lambda *_: None)
        self.assertIn(f"{it.LAST_ID - it.FIRST_ID + 1} nouveaux conformes au GC", it.check_pmt(C, old, body, gc, None))
        b = P.parse(body, False)
        idx, ids = P._code_index(b), it.ids()
        stars, ranges, gr = b.blobs["star_value"], P.blob_elements(b, "weapon_range"), P.blob_elements(gc, "weapon_range")
        for k, (c, v, g, var) in enumerate(tool("srank276").WEAPONS):
            self.assertEqual(b.refs["weapon"][g][0], 1)
            rec, r = idx[(0, g, var)], it.gc_weapon(gc, c, v)
            self.assertEqual(rec["id"], ids[(0, g, var)])
            self.assertEqual({f: rec[f] for f in ("usability", "photon")}, {f: r[f] for f in ("usability", "photon")})
            # stats : celles du Ver.2 en ep (phase 279, tests/test_srank279.py)
            self.assertEqual(stars[rec["id"] - it.w146.STAR_FIRST], 12)
            self.assertEqual(ranges[143 + k], gr[c])
        self.assertEqual(len(ranges), 148 + 18)                             # 420 : portées de visée des armes portées


if __name__ == "__main__":
    unittest.main()
