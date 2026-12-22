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
    """GDI d'une piste 3 (LBA 45000) avec /PSO/ et les fichiers donnés {nom: octets}."""
    g = tool("gdi_build")
    base = g.HD_LBA
    secs = {}
    names = sorted(files)
    lba = base + 30
    ext = {}
    for nm in names:
        ext[nm] = lba
        lba += max(1, (len(files[nm]) + 2047) // 2048)
    root, pso = base + 20, base + 21
    rec = lambda ident, l, s, fl: g.dir_record(ident, l, s, DATE, fl)
    secs[root] = rec(b"\0", root, 2048, 2) + rec(b"\1", root, 2048, 2) + rec(b"PSO", pso, 2048, 2)
    secs[pso] = rec(b"\0", pso, 2048, 2) + rec(b"\1", root, 2048, 2) + b"".join(
        rec(f"{nm};1".encode(), ext[nm], len(files[nm]), 0) for nm in names)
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


if __name__ == "__main__":
    unittest.main()
