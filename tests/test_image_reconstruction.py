"""Reconstruction (PSO_SLOW=1) : chaque GDI de la V2 et de ses patchs sort au même sha1 qu'à la phase qui l'a produit.

Une image de 1,2 Go à la fois, dans PSO_WORK, effacée même en cas d'échec. Les images gardées ne sont pas touchées."""
import os
import shutil
import subprocess
import sys
import unittest

from common import CDI, DECOMP, EXE, REPO, TOOLS, WORK, needs, sha1, slow
from test_image_outils import DEMO142, IMAGES

RELINK = DECOMP / "build" / "relink" / "dp_address.relink.bin"
PREUVES = DECOMP / "tests" / "mwshc"             # non distribuées (docs/dc/625)
CDI_SHA1 = "a1169516"                              # docs/dc/247 §2.2 (début)


@slow
@needs(CDI, EXE, RELINK)
class Reconstruction(unittest.TestCase):
    def construire(self, nom, attendu, outil, *args):
        """Commande de la documentation, {gdi} et {work} remplacés."""
        d = WORK / f"image-{nom}"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        if shutil.disk_usage(d).free < 3 << 30:
            self.skipTest("moins de 3 Gio libres")
        a = [str(x).format(gdi=d / "gdi", work=d / "work") for x in args]
        r = subprocess.run([sys.executable, "-I", str(TOOLS / outil), *a], cwd=REPO, capture_output=True, text=True,
                           env={**os.environ, "TMPDIR": str(d)})
        self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-1500:])
        self.assertEqual(sha1(d / "gdi" / "track03.bin"), attendu)
        for f in ("disc.gdi", "track01.bin", "track02.raw"):   # pistes communes (docs/dc/254 §4)
            self.assertTrue(sha1(d / "gdi" / f).startswith({"disc.gdi": "9d50b816", "track01.bin": "12878ce7",
                                                            "track02.raw": "aa64beff"}[f]), f)

    def test_0_cdi_de_reference(self):
        self.assertTrue(sha1(CDI).startswith(CDI_SHA1))

    def test_base_149(self):
        self.construire("base", IMAGES["base"][1], "gdi_build.py", "build", "--cdi", CDI, "--out", "{gdi}")

    @needs(PREUVES)
    def test_demo_142(self):
        self.construire("demo142", DEMO142, "extension.py", REPO / "ext" / "demo142" / "ext.json", "--out", "{work}",
                        "--cdi", CDI, "--gdi", "{gdi}")

    @needs(PREUVES)
    def test_progression_155(self):
        self.construire("155", IMAGES["155"][1], "progress155.py", "build", "--cdi", CDI, "--gdi", "{gdi}",
                        "--work", "{work}")

    def test_progression_156(self):
        self.construire("156", IMAGES["156"][1], "progress156.py", "build", "--cdi", CDI, "--gdi", "{gdi}",
                        "--work", "{work}")

    def test_connexion_157(self):
        self.construire("157", IMAGES["157"][1], "connect157.py", "build", "--cdi", CDI, "--gdi", "{gdi}",
                        "--work", "{work}", "--with-156")
