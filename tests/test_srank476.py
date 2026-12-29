"""Phase 476 : menu de prix de rang S à 30 types et KNUCKLE à mains nues (tools/dc/srank476.py, ext/srank476, docs/dc/623)."""
import functools
import json
import pathlib
import struct
import tempfile
import types
import unittest

from common import REPO, tool
from test_code_machine import LOG, RELINK, USER, Machine, Script, _run, log_entries, needs_build, needs_qemu

LOAD = 0x8C010000
CORE = REPO / "ext" / "srank476" / "core.json"
BASE_VT, HAND_NODES, ALLOC, CTOR, SPARK = 0x8C288070, 0x8C3250F8, 0x8C122AC8, 0x8C24C67C, 0x8C0A7AE0
BODY_KIND, COMBO = 0x8C026554, 0x8C1AB064
NODE = 0x8C026C00                                  # adresse d'emprunt : méthode 78 du joueur (point d'un nœud)


@functools.lru_cache(None)
def built():
    """ext/srank476 lié seul."""
    with tempfile.TemporaryDirectory() as d:
        o = pathlib.Path(d) / "o"
        _run(["python3", "-I", str(REPO / "tools/dc/extension.py"), str(CORE), "--out", str(o)])
        sym = {x.split()[1].lstrip("_"): int(x.split()[0], 16) for x in (o / "ext.map").read_text().splitlines()}
        pk = (o / "package.bin").read_bytes()
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk)
    return {base: pk[32 + 8 * n:] + bytes(bss)}, sym


class Module(unittest.TestCase):
    def test_configure(self):
        """srank275.configure appelle la phase 476 une seule fois ; aucun branchement dans son manifeste."""
        s, z = tool("srank476"), types.SimpleNamespace(INCLUDES=[], EDITS=[], TABLES=[])
        self.assertIn("srank476", tool("srank275").LATER)
        s.configure(None, z)
        s.configure(None, z)
        self.assertEqual((z.INCLUDES, z.EDITS, z.TABLES), ([s.CORE], s.EDITS, [s.TABLE]))
        self.assertEqual(json.loads(CORE.read_text(encoding="utf-8"))["hooks"], [])

    def test_stats_rang_s(self):
        """Les cinq types gardent en « ep » les stats d'une arme de rang S du Ver.2, KNUCKLE compris (doc 399 : 0x84)."""
        self.assertEqual([tool("srank279").base_group(g) for g in range(0x89, 0x8E)], [0x72, 0x76, 0x74, 0x84, 0x70])

    def test_textes(self):
        """Les cinq entrées neuves : numéros de fiche des phases 276 et 176, dans l'ordre de srank_weapon_build."""
        s, it = tool("srank476"), tool("items176")
        ids = [int.from_bytes(bytes.fromhex(s.TABLE["entries"][str(k)]["hex"]), "little") for k in range(26, 31)]
        self.assertEqual(ids, [it.ids()[(0, g, 0)] for g in range(0x89, 0x8E)])


@needs_build
class Menu(unittest.TestCase):
    def test_table(self):
        """Trois mots de pool visent la table ; les 26 entrées d'origine restent ; la borne vaut 31."""
        r, s, img = tool("relocate"), tool("srank476"), RELINK.read_bytes()
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "m.json"
            p.write_text(json.dumps({"tables": [s.TABLE], "edits": s.EDITS}))
            man = r.load_manifest(p)
        man["_path"] = REPO / "x.json"
        plan = r.plan(man, say=lambda *_: None)
        self.assertEqual(sorted(a for _t, a, *_ in plan["refs"]), [0x8C174770, 0x8C1748BC, 0x8C174A90])
        v = struct.unpack("<31I", r.table_bytes(man["tables"][0], img))
        self.assertEqual(v[:26], struct.unpack_from("<26I", img, 0x8C291B88 - LOAD))
        self.assertEqual(v[:2] + v[25:], (312, 287, 311, 0x338, 0x339, 0x33A, 0x33B, 0x33C))


    def test_capacite(self):
        """Le menu a autant de places que de lignes (à l'origine : 25 places, 26 lignes) ; les deux mots d'origine sont ceux attendus."""
        img, mots = RELINK.read_bytes(), {}
        for e in tool("srank476").EDITS:
            a = int(e["at"], 16) - LOAD
            self.assertEqual(img[a:a + 2], struct.pack("<H", int(e["expect"], 16)), e)
            mots[e["at"]] = int(e["value"], 16)
        self.assertEqual(mots, {"8C17466A": 0xE500 | 31, "8C1746CE": 0xE000 | 31})


@needs_qemu
@needs_build
class Knuckle(unittest.TestCase):
    def test_fabrique(self):
        """Objet de 0x234 octets, vtable propre : dessin, équipement, retrait et coup remplacés, le reste de TItemWpnOriginalName."""
        seg, sym = built()
        w, o, jvt = USER + 0x4000, USER + 0x5000, USER + 0x6000
        stubs = {ALLOC: (w, False), CTOR: (w, False), BODY_KIND: (1, False), COMBO: (2, False), SPARK: (0, False), NODE: (0, False)}
        f = sym["ext476_knuckle_create"]
        s = Script().fill(w, 0, 0x234).w32(w + 0x1FC, 0x22).w32(w + 0x13C, o).w32(o + 0x18, jvt).w32(jvt + 4 * 78, NODE)
        s.call(f, 0).call(f, USER + 0x100).dump(w + 0x18, 4).dump(w + 0x1FC, 4)
        m = Machine(RELINK.read_bytes(), stubs, seg)
        r = m.run(s)
        self.assertEqual(r[:2], [0, w])
        self.assertEqual(r[3], 0x23)                                              # sans modèle, et les drapeaux du rang S
        vt = r[2]
        s.dump(vt, 4 * 62)
        v = struct.unpack("<62I", m.run(s)[4])
        base = struct.unpack_from("<62I", RELINK.read_bytes(), BASE_VT - LOAD)
        self.assertEqual([k for k in range(62) if v[k] != base[k]], [54, 56, 57, 61])
        s.call(v[54], w, keep=False).call(v[56], w, keep=False).dump(o + 0x75C, 4)
        s.call(v[57], w, keep=False).dump(o + 0x75C, 4).call(v[61], w, keep=False).dump(LOG, 0x400)
        r = m.run(s)
        self.assertEqual([round(struct.unpack("<f", struct.pack("<I", x))[0], 4) for x in r[5:7]], [1.2, 1.0])
        log = log_entries(r[7])
        ordre = list(stubs)
        self.assertEqual([ordre[c[0]] for c in log[:2]], [ALLOC, CTOR])
        self.assertEqual(log[1][3], USER + 0x100)                                 # l'objet passe au constructeur
        self.assertEqual({ordre[c[0]] for c in log[2:4]}, {COMBO, BODY_KIND})
        self.assertEqual([ordre[c[0]] for c in log[4:]], [NODE, SPARK])
        node = struct.unpack_from("<I", RELINK.read_bytes(), HAND_NODES - LOAD + 4 * (2 + 3))[0]
        self.assertEqual(log[4][1:4], (o, node, -1))                              # point rangé sur la pile
        self.assertEqual(log[5][1:3], (-1, 0x1D0))


if __name__ == "__main__":
    unittest.main()
