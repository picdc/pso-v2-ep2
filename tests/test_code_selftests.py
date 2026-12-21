"""Essais qemu-sh4 livrés avec les patchs (155, 156, newserv, 157, talon), avec le compte exact des cas."""
import json
import shutil
import struct
import unittest

from common import BASE, REPO, tool
from test_code_machine import (WORK_B, extension, image156, image157, image_newserv, link156, link157, mod, needs_build,
                               quiet)

ALL155 = list(range(15))                     # ext/progress155/selftest.cpp : cas 0 à 14
SCREENS = ["frais", "avis", "fai", "regles"]
# docs/dc/259 §5 : cas de chaque écran branché / non branché ; 30 = mot de connexion rendu
CASES157 = {"frais": ([1, 2, 3, 4], [20]), "avis": ([5, 6], [21]), "fai": (list(range(7, 17)), [22]),
            "regles": ([17], [23])}


def cases157(screens):
    return sorted(c for k in SCREENS for c in CASES157[k][k not in screens]) + [30]


@needs_build
class Essais(unittest.TestCase):
    def verdict(self, res, want, failing=()):
        """Liste [(cas, réussi)] : tous les cas attendus, une seule fois, et en échec seulement ceux annoncés."""
        self.assertIsInstance(res, list, res)
        self.assertEqual(sorted(c for c, _ok in res), sorted(want))
        self.assertEqual(sorted(c for c, ok in res if not ok), sorted(failing))

    def run155(self, source=None):
        m = tool("progress155")                                  # module à part : EXT peut viser une copie mutée
        if source:
            m.EXT = source
        with quiet():
            return m.selftest(WORK_B / "s155")

    def run156(self, image):
        with quiet():
            return mod("progress156").selftest_image(WORK_B / "s156", image, link156()[1])

    def run157(self, image, screens):
        with quiet():
            return mod("connect157").selftest_image(WORK_B / "s157", image, link157()[1], screens)

    def test_155(self):
        self.verdict(self.run155(), ALL155)

    def test_155_mutations(self):
        """Une ligne changée dans une copie de la source : les cas prévus échouent, et eux seuls."""
        src = REPO / "ext" / "progress155"
        for k, (old, new, failing) in enumerate([
                ("if (!dispatching_local_subcommand) return;", "", [11]),
                ("if (get_current_sequence() != 16) return;", "", [6]),
                ("if (f == 0x20) return 0x21;", "if (f == 0x20) return 0x22;", [1, 14]),
                ("if (cmd->action == 0)", "if (1)", [5]),
                ("f += 0x44 + d * 0x80;", "f += 0x45 + d * 0x80;", [0, 1, 2, 3, 13, 14])]):
            d = WORK_B / f"mut155-{k}"
            shutil.copytree(src, d)
            text = (d / "progress155.cpp").read_text()
            self.assertEqual(text.count(old), 1, old)
            (d / "progress155.cpp").write_text(text.replace(old, new))
            with self.subTest(old):
                self.verdict(self.run155(d), ALL155, failing)

    def test_156_et_newserv(self):
        for image in (image156(), image_newserv(), image157(with156=True)):
            self.verdict(self.run156(image), ALL155)

    def test_156_sans_branchement(self):
        """Code présent, mot de table d'origine : les cas qui attendent une recopie échouent."""
        img = bytearray(image156())
        struct.pack_into("<I", img, 0x8C2F91F0 - BASE, 0x8C1A75E4)
        self.verdict(self.run156(bytes(img)), ALL155, [0, 1, 2, 3, 14])

    def test_chargeur_newserv(self):
        payload, nm = link156()
        res = mod("newserv_patch").selftest(WORK_B / "nsself", hook=(0x8C2F91F0, 0x8C1A75E4, nm["_ext155_sub6x75"]),
                                            payload=payload)
        self.assertEqual([(ok, d.split(",")[0]) for _n, ok, d in res],
                         [(True, f"r0={r}") for r in (1, 1, 2, 3, 4, 1)])

    def test_157(self):
        for conn in (1, 2):
            for screens in (SCREENS, ["fai"], ["frais", "avis"]):
                with self.subTest(conn=conn, screens=screens):
                    self.verdict(self.run157(image157(screens, conn, conn == 2), screens), cases157(screens))

    def test_157_sans_branchement(self):
        bare = image157([])
        self.verdict(self.run157(bare, []), [20, 21, 22, 23, 30])
        self.verdict(self.run157(bare, SCREENS), cases157(SCREENS), [2, 3, 4, 5, 7, 8, 13, 17])

    def test_talon(self):
        """Talon de chargement : 3 cas pour demo142 et pour 155 ; un détour et un mot, ou un mot."""
        for name, hooks in (("demo142", 4), ("progress155", 1)):
            e = extension(name)
            res = mod("extension").stub_selftest(WORK_B / f"talon-{name}", e["package"], len(e["payload"]))
            self.assertEqual([(c, ok) for c, ok, _d in res],
                             [("valide", True), ("somme fausse", True), ("magie fausse", True)])
            self.assertEqual(len(e["hooks"]), hooks)
            man = json.loads((REPO / "ext" / name / "ext.json").read_text())
            self.assertEqual(hooks, sum(3 if h["kind"] == "detour" else 1 for h in man["hooks"]))

    def test_talon_beaucoup_de_mots(self):
        """Phase 234 : plus de 256 mots posés (257, 300, 600) ; les branchements et le reste de la charge restent justes."""
        e = extension("demo142")
        pk = e["package"]
        _m, _v, _l, size, _b, _c, n, _z = struct.unpack_from("<8I", pk, 0)
        body = pk[32 + 8 * n:32 + 8 * n + size]
        for many in (257, 300, 600):
            with self.subTest(mots=many):
                hdr = bytearray(pk[:32])
                struct.pack_into("<I", hdr, 24, many)
                hooks = b"".join(struct.pack("<II", 0x8C010000 + 4 * i, 0xA5000000 + i) for i in range(many))
                big = bytes(hdr) + hooks + body + pk[32 + 8 * n + size:]
                res = mod("extension").stub_selftest(WORK_B / f"talon-{many}", big, len(e["payload"]))
                self.assertEqual([(c, ok) for c, ok, _d in res],
                                 [("valide", True), ("somme fausse", True), ("magie fausse", True)])


if __name__ == "__main__":
    unittest.main()
