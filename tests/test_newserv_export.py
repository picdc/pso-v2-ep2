"""Phase 264 : tools/dc/newserv_export.py (docs/dc/383). Petit GDI fabriqué ici ; l'image réelle si elle est là."""
import hashlib
import json
import os
import pathlib
import struct
import subprocess
import tempfile
import unittest

import numpy as np

from common import REPO, needs, tool

SCRATCH = REPO.parent / "scratch"
GDI_REEL = SCRATCH / "p263" / "gdi" / "disc.gdi"
GDI_EP2 = SCRATCH / "p269" / "gdi" / "disc.gdi"
DATE = bytes(7)


def afs(n, fill):
    """Archive AFS minimale : en-tête, n entrées de 16 octets."""
    head = bytearray(0x800)
    head[:4] = b"AFS\0"
    struct.pack_into("<I", head, 4, n)
    body = b""
    for k in range(n):
        struct.pack_into("<II", head, 8 + 8 * k, 0x800 + 16 * k, 16)
        body += bytes([fill, k & 0xFF]) * 8
    return bytes(head) + body


def fake_gdi(d, files):
    """GDI d'une piste 3 (LBA 45000) avec /PSO/ (et ses sous-dossiers) et les fichiers donnés {"NOM" ou "SOUS/NOM": octets}."""
    g = tool("gdi_build")
    base = g.HD_LBA
    secs = {}
    names = sorted(files)
    subs = sorted({n.split("/")[0] for n in names if "/" in n})
    root, pso = base + 20, base + 21
    sub_lba = {sd: base + 22 + k for k, sd in enumerate(subs)}
    lba = base + 30
    ext = {}
    for nm in names:
        ext[nm] = lba
        lba += max(1, (len(files[nm]) + 2047) // 2048)
    rec = lambda ident, l, s, fl: g.dir_record(ident, l, s, DATE, fl)
    secs[root] = rec(b"\0", root, 2048, 2) + rec(b"\1", root, 2048, 2) + rec(b"PSO", pso, 2048, 2)

    def listing(me, parent, inside):
        return rec(b"\0", me, 2048, 2) + rec(b"\1", parent, 2048, 2) + b"".join(
            rec(sd.encode(), sub_lba[sd], 2048, 2) for sd in (subs if me == pso else [])) + b"".join(
            rec(f"{nm.split('/')[-1]};1".encode(), ext[nm], len(files[nm]), 0) for nm in inside)
    secs[pso] = listing(pso, root, [n for n in names if "/" not in n])
    for sd in subs:
        secs[sub_lba[sd]] = listing(sub_lba[sd], pso, [n for n in names if n.startswith(sd + "/")])
    pvd = bytearray(2048)
    pvd[:6] = b"\x01CD001"
    struct.pack_into("<I", pvd, 80, lba - base)
    pvd[156:190] = rec(b"\0", root, 2048, 2)
    secs[base + 16] = bytes(pvd)
    secs[base + 17] = b"\xffCD001"
    for nm in names:
        b = files[nm]
        for k in range(0, max(1, len(b)), 2048):
            secs[ext[nm] + k // 2048] = b[k:k + 2048]
    n = lba - base
    data = np.zeros((n, 2048), np.uint8)
    for l, b in secs.items():
        data[l - base, :len(b)] = np.frombuffer(b, np.uint8)
    (d / "track03.bin").write_bytes(g.mode1(base, data).tobytes())
    (d / "disc.gdi").write_text("3\n1 0 4 2352 track01.bin 0\n2 450 0 2352 track02.raw 0\n"
                                "3 45000 4 2352 track03.bin 0\n")
    return d / "disc.gdi"


def set_table(floors):
    """Petite SETDATAE2.REL : [étage][variante][jeu] = (objets, ennemis, carte) ; racine au pied, +0x10."""
    out, names = bytearray(), {}
    for n in sorted({n for f in floors for v in f for e in v for n in e}):
        names[n] = len(out)
        out += n.encode() + b"\0" + bytes(-(len(n) + 1) % 4)
    heads = []
    for f in floors:
        lists = []
        for v in f:
            lists.append((len(out), len(v)))
            for e in v:
                out += struct.pack("<3I", *(names[n] for n in e))
        heads.append((len(out), len(f)))
        for a, k in lists:
            out += struct.pack("<2I", a, k)
    root = len(out)
    for a, k in heads:
        out += struct.pack("<2I", a, k)
    top = len(out)
    out += struct.pack("<I", root) + bytes(12)
    return bytes(out) + struct.pack("<8I", 0, 0, 1, 0, top, 0, 0, 0)


def obj(t, p1):
    e = bytearray(0x44)
    struct.pack_into("<H", e, 0, t)
    struct.pack_into("<f", e, 0x28, p1)
    return bytes(e)


class Export(unittest.TestCase):
    def setUp(self):
        self.m = tool("newserv_export")
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="p264-"))
        self.files = {"ITEMPT.AFS": afs(80, 1), "ITEMCT.AFS": afs(40, 2), "ITEMRT.AFS": afs(80, 3),
                      "ITEMPMT.PRS": b"\x55" * 3000}
        self.gdi = fake_gdi(self.tmp, self.files)

    def tearDown(self):
        subprocess.run(["rm", "-rf", str(self.tmp)])

    def test_quatre_fichiers(self):
        (self.tmp / "work").mkdir()
        (self.tmp / "work" / "equilibrage.json").write_text(json.dumps({"option": "gc"}))
        out = self.tmp / "out"
        man = self.m.export(self.gdi, out, self.tmp / "work", say=lambda s: None)
        noms = {"ItemPT-dc-v25.afs": "ITEMPT.AFS", "ItemCT-dc-v25.afs": "ITEMCT.AFS",
                "ItemRT-dc-v25.afs": "ITEMRT.AFS", "ItemPMT-dc-v25.prs": "ITEMPMT.PRS"}
        self.assertEqual(sorted(os.listdir(out)), sorted(list(noms) + ["v25-tables.json"]))
        for dst, src in noms.items():
            self.assertEqual((out / dst).read_bytes(), self.files[src])
            self.assertEqual(man["fichiers"][dst]["sha1"], hashlib.sha1(self.files[src]).hexdigest())
        self.assertEqual(man["fichiers"]["ItemPT-dc-v25.afs"]["entrees"], 80)
        self.assertEqual(man["fichiers"]["ItemRT-dc-v25.afs"]["entrees"], 80)
        self.assertEqual(man["equilibrage"], {"option": "gc"})
        self.assertEqual(json.loads((out / "v25-tables.json").read_text()), man)
        # phase 460 : les tables du serveur et l'image vont ensemble, ou l'écart se voit
        self.assertEqual(self.m.verifier_tables(self.gdi, out), [])
        (out / "ItemRT-dc-v25.afs").write_bytes(self.files["ITEMRT.AFS"][:-1] + b"\xEE")
        (out / "ItemPMT-dc-v25.prs").unlink()
        self.assertEqual(self.m.verifier_tables(self.gdi, out),
                         ["ItemRT-dc-v25.afs : différent", "ItemPMT-dc-v25.prs : absent du serveur"])

    def test_cartes(self):
        floors = [[[("map_city00_00", "map_city00_00", "map_city00_00")]]] + [[] for _ in range(17)]
        floors[1] = [[], [("map_a_00_off", "map_a_00_off", "map_a_00")], [("map_a_01_off", "map_a_01_off", "map_a_01")]]
        floors[5] = [[("map_b_00_off", "map_b_00_off", "map_b_00"), ("map_b_01_off", "map_b_01_off", "map_b_00")]]
        objs = {"MAP_A_00_OFFO.DAT": obj(0x0161, 0.0) + obj(0x0161, 1.0) + obj(0x0002, 0.0),
                "MAP_A_01_OFFO.DAT": obj(0x0161, 0.0), "MAP_B_00_OFFO.DAT": obj(0x0203, 0.0) + obj(0x0203, 0.0),
                "MAP_B_01_OFFO.DAT": obj(0x0092, 2.0)}
        rels = {"MAP_A_00N.REL": b"\1" * 64, "MAP_A_01N.REL": b"\2" * 64, "MAP_B_00N.REL": b"\3" * 64}
        floors[0].append([("map_labo_00", "map_labo_00", "map_labo")])                       # le Labo : sans vagues ni salles
        enes = {"MAP_LABO_00O.DAT": obj(0x0002, 0.0), "MAP_LABO_00E.DAT": b"\4" * 72,
                **{f"MAP_{n}_OFF{x}": bytes([k]) * 8 for k, n in enumerate(("A_00", "A_01", "B_00", "B_01"), 5) for x in ("E.DAT", ".EVT")}}
        self.files.update({"EP2/SETDATAE2.REL": set_table(floors), **{"SET/" + k: v for k, v in {**objs, **enes}.items()},
                           **{"EP2/" + k: v for k, v in rels.items()}})
        gdi = fake_gdi(self.tmp, self.files)
        self.assertEqual(self.m.read_set_table(self.files["EP2/SETDATAE2.REL"]), floors)
        out, maps = self.tmp / "out", self.tmp / "maps"
        man = self.m.export(gdi, out, say=lambda s: None, maps=maps)
        attendus = {"setdatae2.rel", "v25-ep2-maps.json", *(k.lower() for k in objs), *(k.lower() for k in rels), *(k.lower() for k in enes)}
        self.assertEqual(set(os.listdir(maps)), attendus)                   # la ville n'est pas exportée
        for k, v in {**objs, **rels, **enes}.items():
            self.assertEqual((maps / k.lower()).read_bytes(), v)
        mm = json.loads((maps / "v25-ep2-maps.json").read_text())
        self.assertEqual(mm["caisses_fixes"], 4)
        self.assertEqual([(j["etage"], j["variante"], j["jeu"], j["entrees"], j["caisses"], j["fixes"]) for j in mm["jeux"]],
                         [(1, 1, 0, 3, 2, 1), (1, 2, 0, 1, 1, 1), (5, 0, 0, 2, 2, 2), (5, 0, 1, 1, 1, 0)])
        self.assertEqual(man["cartes"]["caisses_fixes"], 4)
        self.assertEqual(mm["fichiers"]["map_a_00_offo.dat"]["source"], "PSO/SET/MAP_A_00_OFFO.DAT")
        # l'image et les cartes du serveur vont ensemble : un enfant de plus dans une fiche se voit, avec son décalage
        self.assertEqual(self.m.verifier(gdi, maps), [])
        e = maps / "map_labo_00e.dat"
        avant = bytearray(e.read_bytes())
        self.assertEqual(self.m.reserves(avant), [(0x0404, 0x405)])
        struct.pack_into("<H", avant, 6, 0x0404 - 28)
        e.write_bytes(avant)
        r = self.m.verifier(gdi, maps)
        self.assertEqual(len(r), 1)
        self.assertIn("étages suivants décalés de 28", r[0])
        e.unlink()
        self.assertEqual(self.m.verifier(gdi, maps), ["map_labo_00e.dat : absent du serveur"])
        with self.assertRaises(SystemExit):                    # cartes dans ce dépôt : refus
            self.m.export(gdi, out, say=lambda s: None, maps=REPO / "x")

    def test_refus_40_entrees(self):
        self.files["ITEMPT.AFS"] = afs(40, 1)
        gdi = fake_gdi(self.tmp, self.files)
        with self.assertRaises(SystemExit):
            self.m.export(gdi, self.tmp / "out", say=lambda s: None)

    def test_refus_depot(self):
        for out in (REPO / "tools" / "x", REPO / "docs", REPO / "decomp" / "x"):
            with self.assertRaises(SystemExit):
                self.m.check_out_dir(out, newserv=True)

    def test_autre_depot(self):
        dep = self.tmp / "ns"
        (dep / "system" / "tables").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(dep)], check=True)
        with self.assertRaises(SystemExit):                    # sans --newserv
            self.m.check_out_dir(dep / "system" / "tables")
        self.m.check_out_dir(dep / "system" / "tables", newserv=True)
        t = dep / "system" / "tables" / "ItemPT-dc-v25.afs"
        t.write_bytes(b"x")
        subprocess.run(["git", "-C", str(dep), "add", "-f", str(t)], check=True)
        with self.assertRaises(SystemExit):                    # nom suivi par git
            self.m.check_out_dir(dep / "system" / "tables", newserv=True)


@needs(GDI_REEL)
class Reel(unittest.TestCase):
    """Image construite par la phase 264 (--equilibrage gc) : 80 entrées, sommes de l'ISO."""

    def test_image(self):
        m = tool("newserv_export")
        iso = tool("gdi_build").GdiIso(str(GDI_REEL))
        with tempfile.TemporaryDirectory(prefix="p264-") as d:
            man = m.export(GDI_REEL, d, say=lambda s: None)
            for src, dst, n in m.FILES:
                self.assertEqual(man["fichiers"][dst]["sha1"], hashlib.sha1(iso.read_file(src)).hexdigest())
                if n:
                    self.assertEqual(man["fichiers"][dst]["entrees"], n)

    @needs(GDI_EP2)
    def test_cartes_ep2(self):
        """Image de la phase 269 : cartes Ep2 telles quelles ; 138 caisses à contenu fixe (doc 388)."""
        m = tool("newserv_export")
        iso = tool("gdi_build").GdiIso(str(GDI_EP2))
        with tempfile.TemporaryDirectory(prefix="p269-") as d:
            mm = m.export_maps(iso, pathlib.Path(d) / "maps", say=lambda s: None)
            for k, e in mm["fichiers"].items():
                self.assertEqual(e["sha1"], hashlib.sha1(iso.read_file(e["source"])).hexdigest())
            self.assertEqual(mm["caisses_fixes"], 138)
            self.assertEqual(len(mm["jeux"]), 32)


if __name__ == "__main__":
    unittest.main()
