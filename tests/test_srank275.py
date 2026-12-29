"""Phase 275 : groupes d'arme 0x89..0x8D pour les armes de rang S du GC (tools/dc/srank275.py, docs/dc/395).
Bornes changées par des mots (aucun détour), weapon_create_funcs copiée, aller-retour de l'encodage v2 du jeu."""
import functools
import json
import pathlib
import struct
import sys
import tempfile
import unittest

from common import REPO, needs, tool
from test_code_machine import RELINK, USER, Machine, Script, needs_build, needs_qemu
from test_donnees_lecture import SOURCE, disque

GC = REPO / "disc" / "extract" / "files"
LOAD = 0x8C010000
ENC, DEC = 0x8C1C9980, 0x8C1C9C98
GET_WEAPON, GET_KIND, STAT_BOOST, ICON = 0x8C158550, 0x8C158810, 0x8C158BC8, 0x8C1CA1A0
SRANK, SRANK_BUILD, CREATE = 0x8C1C9EE0, 0x8C1C9FDC, 0x8C16351C
PMT_ROOT, CREATE_POOL, V2_FUNCS = 0x8C4EB5A4, 0x8C163570, 0x8C322CF4


@functools.lru_cache(None)
def sr():
    return tool("srank275")


@functools.lru_cache(None)
def table():
    """La table telle que relocate.py la copie (load_manifest, table_bytes)."""
    r = tool("relocate")
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "m.json"
        p.write_text(json.dumps({"tables": [sr().TABLE], "edits": sr().EDITS}))
        man = r.load_manifest(p)
    return r, man


def patched(img):
    """Image avec les mots de la phase (comme le talon les écrit au démarrage)."""
    img = bytearray(img)
    for e in sr().EDITS:
        a = int(e["at"], 16) - LOAD
        assert img[a:a + 2] == struct.pack("<H", int(e["expect"], 16)), e
        struct.pack_into("<H", img, a, int(e["value"], 16))
    return img


class Manifeste(unittest.TestCase):
    def test_groupes(self):
        """Cinq groupes contigus après le dernier du Ver.2 ; chacun copie un groupe de rang S du Ver.2."""
        s = sr()
        self.assertEqual([g for g, *_ in s.NEW], list(range(0x89, 0x8E)))
        self.assertEqual([gc for _g, _n, gc, _b in s.NEW], list(range(0xA5, 0xAA)))
        self.assertTrue(all(0x70 <= b <= 0x88 for g, *_x, b in s.NEW if g != 0x8C))
        self.assertEqual(s.TABLE["entries"], {str(g): {"copy": b} if g != 0x8C else {"words": {"0": "&ext476_knuckle_create"}}
                                              for g, _n, _gc, b in s.NEW})             # KNUCKLE : phase 476
        self.assertEqual((s.TABLE["count"], s.TABLE["new_count"]), (0x89, 0x8E))

    def test_codage_v2_inchange(self):
        """Ni mot ni détour dans l'encodage et le décodage v2, ni dans TItemWeapon::get_item_data."""
        spans = [(ENC, 724), (DEC, 534), (0x8C075F48, 184)]
        for e in sr().EDITS:
            a = int(e["at"], 16)
            self.assertFalse(any(s <= a < s + n for s, n in spans), e)
        for p in sorted((REPO / "ext").rglob("*.json")):
            t = p.read_text(encoding="utf-8", errors="replace")
            for a in ("8C1C9980", "8C1C9C98", "8C075F48"):
                self.assertNotIn(f'"at": "{a}"', t, p)


@needs_build
class Image(unittest.TestCase):
    def test_mots_lus_une_seule_fois(self):
        """Chaque mot de pool changé n'est lu que par une instruction (celle de la fonction visée)."""
        img = RELINK.read_bytes()
        readers = {}
        for i in range(0, 0x2B0000, 2):
            w = struct.unpack_from("<H", img, i)[0]
            a = LOAD + i
            if w >> 12 == 0xD:
                readers.setdefault((a & ~3) + 4 + (w & 0xFF) * 4, []).append(a)
            elif w >> 12 == 0x9:
                readers.setdefault(a + 4 + (w & 0xFF) * 2, []).append(a)
        for e in sr().EDITS:
            a = int(e["at"], 16)
            if e["expect"].startswith("E0"):                     # instruction mov #imm
                continue
            self.assertEqual(len(readers.get(a, [])), 1, e)
            self.assertEqual(img[a - LOAD + 2:a - LOAD + 4], b"\0\0", e)

    def test_une_reference_a_la_table(self):
        """relocate.plan : un seul mot vise weapon_create_funcs (8C163570) ; la fin (8C163578) est l'autre table."""
        r, man = table()
        man["_path"] = REPO / "x.json"
        p = r.plan(man, say=lambda *_: None)
        self.assertEqual([(a, v) for _t, a, v, _o, _n in p["refs"]], [(CREATE_POOL, 0x8C322AD0)])
        self.assertEqual([x[1] for x in p["ignored"]], [0x8C163578])


@needs_qemu
@needs_build
class Machine275(unittest.TestCase):
    def test_aller_retour_v2(self):
        """8C1C9980 puis 8C1C9C98 (non changés) : l'objet revient à l'octet près ; forme encodée : data1[1] = genre
        rangé en data1[5] (ou 15), data1[5] = groupe ; c'est la voie « >= 0x89 » du Ver.2 et de newserv."""
        cas = [bytes([0, g, v, 7, 0x80 * (v == 5), d5, 0x91, 0x23, 0x84, 0x45, 0xA2, 0x10])
               for g in range(0x89, 0x8E) for d5 in (0, 1, 3, 5, 8, 14) for v in (0, 1, 5)]
        s = Script()
        for k, x in enumerate(cas):
            a = USER + 0x40 * k
            s.data(a, x + bytes(8)).call(ENC, a, keep=False).dump(a, 12).call(DEC, a, keep=False).dump(a, 12)
        for img in (RELINK.read_bytes(), bytes(patched(RELINK.read_bytes()))):
            r = Machine(img, {}, {}).run(s)
            for k, x in enumerate(cas):
                self.assertEqual(r[2 * k], bytes([0, x[5] or 15, x[2], x[3], x[4], x[1]]) + x[6:], x.hex())
                self.assertEqual(r[2 * k + 1], x, x.hex())

    def pmt(self, s, root):
        """Faux ItemPMT : 0x8F groupes de 1 fiche (24 octets), sauf 0x89..0x8D vides ; genres = groupe & 15."""
        tables, fiches, kinds = root + 0x40, root + 0x800, root + 0x3000
        s.w32(PMT_ROOT, root).w32(root + 4, tables).w32(root + 0x18, kinds)
        for g in range(0x8F):
            s.w32(tables + 8 * g, 0 if 0x89 <= g <= 0x8D else 1).w32(tables + 8 * g + 4, fiches + 24 * g)
            s.w8(kinds + g, g & 15)
        return fiches

    def test_bornes(self):
        """Fiche, genre, bonus, icône jusqu'à 0x8D ; « ???? » en 0x8E ; avant la phase, 0x89 était « ???? »."""
        root = USER + 0x4000
        for img, fb in ((patched(RELINK.read_bytes()), 0x8E), (RELINK.read_bytes(), 0x89)):
            s = Script()
            fiches = self.pmt(s, root)
            for g in (0x01, 0x88, 0x89, 0x8D, 0x8E, 0x8F):
                s.call(GET_WEAPON, g, 0)
            for g in (0x88, 0x8A, 0x8D, 0x8E):
                s.call(GET_KIND, g)
            boosts = root + 0x3800                     # bonus : 2 pour « ???? » d'après la phase, 3 pour celle d'avant
            s.w32(root + 0x3C, boosts).w8(fiches + 24 * 0x8E + 20, 2).w8(fiches + 24 * 0x89 + 20, 3)
            for g in (0x8A, 0x8E):
                s.call(STAT_BOOST, 0, g, 0)
            r = Machine(bytes(img), {}, {}).run(s)
            want = [fiches + 24 * 0x01, fiches + 24 * 0x88] + [fiches + 24 * fb] * 4
            self.assertEqual(r[:6], want)
            self.assertEqual(r[6:10], [8, 10, 13, 0] if fb == 0x8E else [8, 0, 0, 0])
            self.assertEqual(r[10:], [boosts + 6 * (2 if fb == 0x8E else 3)] * 2)

    def test_icone(self):
        """item_get_icon_index : genre du groupe (avant : data1[5], absent d'un objet neuf)."""
        root = USER + 0x4000
        s = Script()
        self.pmt(s, root)
        for g in (0x89, 0x8A, 0x8B):                   # genres 9, 10, 11 du faux PMT : icônes 3, 2, 2
            s.data(USER + 0x100 * g, bytes([0, g, 0, 0, 0, 0]) + bytes(14)).call(ICON, USER + 0x100 * g)
        self.assertEqual(Machine(bytes(patched(RELINK.read_bytes())), {}, {}).run(s), [3, 2, 2])

    def test_rang_s(self):
        """item_is_srank_weapon : 0x70..0x8D ; srank_weapon_build : genre 26..30 -> 0x89..0x8D, 31 refusé."""
        img = bytes(patched(RELINK.read_bytes()))
        s = Script()
        for g in (0x6F, 0x70, 0x88, 0x89, 0x8D, 0x8E):
            s.data(USER, bytes([0, g]) + bytes(18)).call(SRANK, USER)
        s.data(USER + 0x80, b"ABCDEFGH\0")
        for k in (1, 25, 26, 30, 31):
            a = USER + 0x100 + 0x40 * k
            s.fill(a, 0x55, 0x20).call(SRANK_BUILD, a, USER + 0x80, k, keep=False).dump(a, 12)
        r = Machine(img, {}, {}).run(s)
        self.assertEqual(r[:6], [0, 1, 1, 1, 1, 0])
        self.assertEqual([x[1] for x in r[6:]], [0x70, 0x88, 0x89, 0x8D, 0])
        self.assertEqual(r[8][6:], r[6][6:])                         # même nom codé
        self.assertTrue(r[8][6] & 0x80)

    def test_fabrique(self):
        """item_create_weapon_by_code : la copie de la table (relocate.table_bytes) pour 0x89..0x8D ; un Ver.2 non
        patché crée weapon_v2_create_funcs[data1[5]] (le genre rangé par get_item_data) : « ???? » de ce genre."""
        r, man = table()
        t = man["tables"][0]
        orig = RELINK.read_bytes()
        copy = r.table_bytes(t, orig, {"ext476_knuckle_create": 0x8C17A218})
        funcs = struct.unpack(f"<{0x8E}I", copy)
        self.assertEqual(funcs[:0x89], struct.unpack_from(f"<{0x89}I", orig, 0x8C322AD0 - LOAD))
        base = {g: g if g == 0x8C else b for g, _n, _gc, b in sr().NEW}
        self.assertEqual(funcs[0x8C], 0x8C17A218)                    # adresse d'emprunt : la vraie est dans l'extension
        stubs = {f: (k + 1, False) for k, f in enumerate(sorted({funcs[b] for b in base.values()}))}
        v2 = struct.unpack_from("<15I", orig, V2_FUNCS - LOAD)
        stubs.update({v2[k]: (0x100 + k, False) for k in (1, 3, 5, 7, 8)})
        img = patched(orig)
        struct.pack_into("<I", img, CREATE_POOL - LOAD, USER + 0x3000)
        s = Script().data(USER + 0x3000, copy)
        for g in range(0x89, 0x8E):
            s.data(USER + 0x40 * (g - 0x80), bytes([0, g, 0, 0, 0, 3]) + bytes(14)).call(CREATE, USER + 0x40 * (g - 0x80))
        got = Machine(bytes(img), stubs, {}).run(s)
        self.assertEqual(got, [stubs[funcs[base[g]]][0] for g in range(0x89, 0x8E)])
        s = Script()
        for g, kind in zip(range(0x89, 0x8E), (3, 7, 5, 8, 1)):               # 8 : KNUCKLE d'avant la phase 476
            s.data(USER + 0x40 * (g - 0x80), bytes([0, g, 0, 0, 0, kind]) + bytes(14)).call(CREATE, USER + 0x40 * (g - 0x80))
        self.assertEqual(Machine(orig, stubs, {}).run(s), [0x103, 0x107, 0x105, 0x108, 0x101])


@needs(SOURCE, GC)
class Pmt(unittest.TestCase):
    def test_ajout_et_controle(self):
        """add_groups sur l'ItemPMT du disque : 0x8F groupes, cinq vides vers « ???? » ; strip_groups le défait."""
        it = tool("items176")
        sys.path.insert(0, str(REPO / "tools"))
        C = it.w146.converters(REPO)
        P = C["itempmt"]
        raw = C["prs"].decompress(disque().lire("ITEMPMT.PRS"))
        a, m = P.parse(raw, False), P.parse(raw, False)
        self.assertIn("0x89..0x8d", sr().add_groups(P, m))
        b = P.parse(P.build_v2(m), False)
        refs = b.refs["weapon"]
        self.assertEqual(len(refs), 0x8F)
        self.assertEqual({c for c, _s in refs[0x89:0x8E]}, {0})
        self.assertEqual(b.pools["weapon"][refs[0x8E][1]], a.pools["weapon"][a.refs["weapon"][0x89][1]])
        kinds = P.blob_elements(b, "weapon_kind")
        self.assertEqual([kinds[g][0] for g in range(0x89, 0x8E)], [3, 7, 5, 0, 1])
        self.assertEqual(len(b.blobs["weapon_effect"]), 32 * 0x8E)
        c = sr().strip_groups(P, a, b)
        self.assertEqual(c.refs["weapon"], a.refs["weapon"])
        self.assertEqual(c.blobs, a.blobs)
        bad = P.parse(P.build_v2(m), False)
        bad.blobs["weapon_kind"] = bad.blobs["weapon_kind"][:0x8A] + b"\x09" + bad.blobs["weapon_kind"][0x8B:]
        with self.assertRaises(SystemExit):
            sr().strip_groups(P, a, bad)


if __name__ == "__main__":
    unittest.main()
